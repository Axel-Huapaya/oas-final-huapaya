-- Un esquema y un usuario por microservicio: ninguno puede leer datos de otro.
\set ON_ERROR_STOP on
SELECT format('CREATE ROLE %I LOGIN', u) FROM unnest(ARRAY['repuestos','ordenes','notificaciones']) u
 WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = u) \gexec
ALTER ROLE repuestos PASSWORD :'pw_repuestos';
ALTER ROLE ordenes PASSWORD :'pw_ordenes';
ALTER ROLE notificaciones PASSWORD :'pw_notificaciones';
GRANT repuestos, ordenes, notificaciones TO CURRENT_USER;
CREATE SCHEMA IF NOT EXISTS repuestos AUTHORIZATION repuestos;
CREATE SCHEMA IF NOT EXISTS ordenes AUTHORIZATION ordenes;
CREATE SCHEMA IF NOT EXISTS notificaciones AUTHORIZATION notificaciones;
