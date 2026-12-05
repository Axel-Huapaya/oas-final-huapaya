# ADR 001: Fronteras de los microservicios
**Contexto.** El taller maneja stock, reparaciones y avisos, que cambian por motivos distintos.
**Opciones.** (a) Un monolito. (b) Dos servicios: taller y avisos. (c) Tres: repuestos, ordenes y notificaciones.
**Decisión.** (c). Cada uno tiene una responsabilidad y es dueño de sus datos. El stock solo lo modifica repuestos, con una actualización atómica.
**Consecuencias.** Despliegue y escalado independientes (solo ordenes tiene HPA). A cambio, hay llamadas por red y no existe una transacción única: si repuestos descuenta y luego ordenes falla al guardar, el stock queda descontado y se corrige a mano. Con más tiempo se añadiría una compensación.
**Costo.** Más pods que un monolito (6 como mínimo), que influyen en tener 3 nodos.
