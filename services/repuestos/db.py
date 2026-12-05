"""Acceso a PostgreSQL. La conexion llega por variables PG* (PGHOST, PGUSER, ...)."""
import time

import psycopg
from psycopg.rows import dict_row


def query(sql, params=()):
    """Ejecuta una sentencia en su propia transaccion y devuelve las filas."""
    with psycopg.connect(row_factory=dict_row, connect_timeout=5) as conn:
        cur = conn.execute(sql, params)
        return cur.fetchall() if cur.description else []


def init(ddl):
    for intento in range(30):
        try:
            query(ddl)
            return
        except psycopg.OperationalError:
            if intento == 29:
                raise
            time.sleep(2)
