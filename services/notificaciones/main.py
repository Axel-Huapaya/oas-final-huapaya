"""Microservicio notificaciones: registra los avisos al cliente (envio simulado)."""
import json
import logging
import os
import threading
import time

from fastapi import FastAPI
from pydantic import BaseModel

import db

QUEUE_URL = os.getenv("QUEUE_URL", "")

db.init("""CREATE TABLE IF NOT EXISTS aviso (
    id SERIAL PRIMARY KEY, orden_id INT NOT NULL, cliente TEXT NOT NULL, mensaje TEXT NOT NULL,
    creado TIMESTAMPTZ NOT NULL DEFAULT now(), UNIQUE (orden_id, mensaje))""")


class Evento(BaseModel):
    orden_id: int
    cliente: str
    mensaje: str


def guardar(e: Evento):
    # SQS puede entregar un mensaje dos veces: la restriccion UNIQUE evita duplicados.
    db.query("INSERT INTO aviso (orden_id, cliente, mensaje) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
             (e.orden_id, e.cliente, e.mensaje))


def consumir():
    import boto3
    sqs = boto3.client("sqs")
    while True:
        try:
            res = sqs.receive_message(QueueUrl=QUEUE_URL, WaitTimeSeconds=20, MaxNumberOfMessages=10)
            for m in res.get("Messages", []):
                guardar(Evento(**json.loads(m["Body"])))
                sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=m["ReceiptHandle"])
        except Exception:
            logging.exception("error leyendo la cola")
            time.sleep(5)


app = FastAPI(title="notificaciones")
if QUEUE_URL:
    threading.Thread(target=consumir, daemon=True).start()


@app.get("/health")
def health():
    return {"estado": "ok", "version": os.getenv("APP_VERSION", "local")}


@app.get("/ready")
def ready():
    db.query("SELECT 1")
    return {"estado": "listo"}


@app.get("/api/notificaciones")
def listar():
    return db.query("SELECT id, orden_id, cliente, mensaje, creado FROM aviso ORDER BY id DESC LIMIT 50")


@app.get("/api/notificaciones/{orden_id}")
def por_orden(orden_id: int):
    return db.query("SELECT id, mensaje, creado FROM aviso WHERE orden_id = %s ORDER BY id", (orden_id,))


# Solo para pruebas locales (en AWS los avisos llegan por SQS). No se publica en el Ingress.
@app.post("/interno/notificaciones", status_code=201)
def recibir(e: Evento):
    guardar(e)
    return {"ok": True}
