#!/bin/sh
psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v pw_repuestos="$POSTGRES_PASSWORD" -v pw_ordenes="$POSTGRES_PASSWORD" -v pw_notificaciones="$POSTGRES_PASSWORD" -f /sql/init.sql
