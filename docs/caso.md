# Caso: FixCel, taller de reparación de celulares

## Problema y usuarios
FixCel es un taller (negocio ficticio) que repara celulares. Los equipos se anotan en un cuaderno y los repuestos se cuentan a mano: se ofrecen piezas que ya no hay, no se sabe cuánto cobrar y los clientes llaman a cada rato para preguntar si su equipo está listo.

- **Recepcionista:** registra el equipo, la falla y la mano de obra.
- **Técnico:** descuenta los repuestos que usa y cambia el estado de la orden.
- **Cliente:** recibe un aviso (simulado) cuando cambia el estado.

El sistema debe mantener el stock correcto, calcular el total de cada orden y avisar sin que la reparación dependa de que el envío funcione.

## Casos de uso
| N.º | Caso de uso | Microservicios |
|---|---|---|
| CU1 | Registrar un repuesto con precio y stock | repuestos |
| CU2 | Recibir un equipo (crear orden) | ordenes |
| CU3 | Usar un repuesto: descuenta stock y suma al total | ordenes → repuestos |
| CU4 | Cambiar el estado y avisar al cliente | ordenes → SQS → notificaciones |
| CU5 | Consultar órdenes y avisos | ordenes, notificaciones |

## Microservicios
| Nombre | Responsabilidad | Endpoints | Datos (esquema propio) |
|---|---|---|---|
| repuestos | Catálogo y stock | GET/POST /api/repuestos · POST /interno/repuestos/{id}/descontar · /health | repuesto |
| ordenes | Órdenes y estados | GET/POST /api/ordenes · GET /api/ordenes/{id} · POST /api/ordenes/{id}/repuestos · PATCH /api/ordenes/{id}/estado · /health | orden, detalle |
| notificaciones | Avisos al cliente | GET /api/notificaciones · GET /api/notificaciones/{orden_id} · /health | aviso |

Las rutas `/interno/*` no se publican en el Ingress.
