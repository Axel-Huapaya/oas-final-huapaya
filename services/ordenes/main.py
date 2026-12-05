"""Microservicio ordenes: ordenes de reparacion y su estado."""
import json
import logging
import os
import urllib.error
import urllib.request
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import db

REPUESTOS_URL = os.environ["REPUESTOS_URL"]
QUEUE_URL = os.getenv("QUEUE_URL", "")                  # AWS: cola SQS
NOTIFICACIONES_URL = os.getenv("NOTIFICACIONES_URL", "")  # local: llamada HTTP
SIGUIENTE = {"recibido": "en_reparacion", "en_reparacion": "listo", "listo": "entregado"}

db.init("""CREATE TABLE IF NOT EXISTS orden (
    id SERIAL PRIMARY KEY, cliente TEXT NOT NULL, equipo TEXT NOT NULL, falla TEXT NOT NULL,
    mano_obra NUMERIC(10,2) NOT NULL, total NUMERIC(10,2) NOT NULL,
    estado TEXT NOT NULL DEFAULT 'recibido', creada TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS detalle (
    id SERIAL PRIMARY KEY, orden_id INT NOT NULL REFERENCES orden(id),
    repuesto_id INT NOT NULL, nombre TEXT NOT NULL, precio NUMERIC(10,2) NOT NULL, cantidad INT NOT NULL)""")

app = FastAPI(title="ordenes")
COLS = "id, cliente, equipo, falla, mano_obra::float, total::float, estado"


class Orden(BaseModel):
    cliente: str = Field(min_length=2, max_length=80)
    equipo: str = Field(min_length=2, max_length=80)
    falla: str = Field(min_length=3, max_length=200)
    mano_obra: float = Field(ge=0, le=10000)


class Uso(BaseModel):
    repuesto_id: int = Field(gt=0)
    cantidad: int = Field(gt=0, le=100)


class Estado(BaseModel):
    estado: Literal["en_reparacion", "listo", "entregado"]


def post_json(url, data):
    req = urllib.request.Request(url, json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as res:
        return json.load(res)


def buscar(oid):
    filas = db.query(f"SELECT {COLS} FROM orden WHERE id = %s", (oid,))
    if not filas:
        raise HTTPException(404, "la orden no existe")
    return filas[0]


def avisar(orden):
    evento = {"orden_id": orden["id"], "cliente": orden["cliente"],
              "mensaje": f"Su equipo {orden['equipo']} esta: {orden['estado']}"}
    try:
        if QUEUE_URL:
            import boto3
            boto3.client("sqs").send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps(evento))
        elif NOTIFICACIONES_URL:
            post_json(f"{NOTIFICACIONES_URL}/interno/notificaciones", evento)
    except Exception:  # el aviso no debe impedir el cambio de estado
        logging.exception("no se pudo enviar el aviso de la orden %s", orden["id"])


@app.get("/health")
def health():
    return {"estado": "ok", "version": os.getenv("APP_VERSION", "local")}


@app.get("/ready")
def ready():
    db.query("SELECT 1")
    return {"estado": "listo"}


@app.get("/api/ordenes")
def listar():
    return db.query(f"SELECT {COLS} FROM orden ORDER BY id DESC LIMIT 50")


# Cambia este texto en el video para demostrar el pipeline.
@app.get("/api/ordenes/version")
def version():
    return {"mensaje": "Version 2 - pipeline", "version": os.getenv("APP_VERSION", "local")}


@app.get("/api/ordenes/{oid}")
def ver(oid: int):
    detalle = db.query("SELECT nombre, precio::float, cantidad FROM detalle WHERE orden_id = %s ORDER BY id", (oid,))
    return {**buscar(oid), "repuestos": detalle}


@app.post("/api/ordenes", status_code=201)
def crear(o: Orden):
    return db.query(f"INSERT INTO orden (cliente, equipo, falla, mano_obra, total) VALUES (%s, %s, %s, %s, %s) "
                    f"RETURNING {COLS}", (o.cliente, o.equipo, o.falla, o.mano_obra, o.mano_obra))[0]


@app.post("/api/ordenes/{oid}/repuestos")
def usar_repuesto(oid: int, uso: Uso):
    if buscar(oid)["estado"] not in ("recibido", "en_reparacion"):
        raise HTTPException(409, "la orden ya no admite repuestos")
    try:
        r = post_json(f"{REPUESTOS_URL}/interno/repuestos/{uso.repuesto_id}/descontar", {"cantidad": uso.cantidad})
    except urllib.error.HTTPError as e:
        raise HTTPException(e.code, json.load(e).get("detail", "error en repuestos"))
    except OSError:
        raise HTTPException(503, "repuestos no responde")
    db.query("""WITH d AS (INSERT INTO detalle (orden_id, repuesto_id, nombre, precio, cantidad)
                           VALUES (%s, %s, %s, %s, %s) RETURNING precio * cantidad AS importe)
                UPDATE orden SET total = total + (SELECT importe FROM d) WHERE id = %s""",
             (oid, r["id"], r["nombre"], r["precio"], uso.cantidad, oid))
    return ver(oid)


@app.patch("/api/ordenes/{oid}/estado")
def cambiar_estado(oid: int, e: Estado):
    actual = buscar(oid)["estado"]
    if SIGUIENTE.get(actual) != e.estado:
        raise HTTPException(409, f"no se puede pasar de {actual} a {e.estado}")
    filas = db.query(f"UPDATE orden SET estado = %s WHERE id = %s AND estado = %s RETURNING {COLS}",
                     (e.estado, oid, actual))
    if not filas:
        raise HTTPException(409, "la orden cambio mientras se actualizaba")
    avisar(filas[0])
    return filas[0]
