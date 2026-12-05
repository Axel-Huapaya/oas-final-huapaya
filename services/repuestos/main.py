"""Microservicio repuestos: catalogo y stock del taller."""
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

import db

db.init("""CREATE TABLE IF NOT EXISTS repuesto (
    id SERIAL PRIMARY KEY, nombre TEXT NOT NULL, precio NUMERIC(10,2) NOT NULL CHECK (precio > 0),
    stock INT NOT NULL CHECK (stock >= 0))""")

app = FastAPI(title="repuestos")


class Repuesto(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    precio: float = Field(gt=0, le=100000)
    stock: int = Field(ge=0, le=100000)


class Cantidad(BaseModel):
    cantidad: int = Field(gt=0, le=100)


@app.get("/health")
def health():
    return {"estado": "ok", "version": os.getenv("APP_VERSION", "local")}


@app.get("/ready")
def ready():
    db.query("SELECT 1")
    return {"estado": "listo"}


@app.get("/api/repuestos")
def listar():
    return db.query("SELECT id, nombre, precio::float, stock FROM repuesto ORDER BY id")


@app.post("/api/repuestos", status_code=201)
def crear(r: Repuesto):
    return db.query("INSERT INTO repuesto (nombre, precio, stock) VALUES (%s, %s, %s) "
                    "RETURNING id, nombre, precio::float, stock", (r.nombre, r.precio, r.stock))[0]


# Ruta interna: el Ingress no la publica; solo la usa el servicio ordenes.
@app.post("/interno/repuestos/{rid}/descontar")
def descontar(rid: int, c: Cantidad):
    filas = db.query("UPDATE repuesto SET stock = stock - %s WHERE id = %s AND stock >= %s "
                     "RETURNING id, nombre, precio::float, stock", (c.cantidad, rid, c.cantidad))
    if filas:
        return filas[0]
    if db.query("SELECT 1 FROM repuesto WHERE id = %s", (rid,)):
        raise HTTPException(409, "stock insuficiente")
    raise HTTPException(404, "el repuesto no existe")
