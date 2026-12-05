# ADR 003: Comunicación para los avisos
**Contexto.** Cambiar el estado de una orden no debe fallar porque notificaciones esté caído.
**Opciones.** (a) REST síncrono. (b) Cola SQS. (c) SNS directo al cliente.
**Decisión.** (b) para avisos, con cola de errores (DLQ) tras 5 intentos. Se mantiene REST para descontar stock, porque ahí se necesita la respuesta inmediata.
**Consecuencias.** Los servicios quedan desacoplados. La entrega puede repetirse, por eso la tabla aviso tiene una restricción única. Si publicar en la cola falla, el aviso se registra en el log y se pierde (no hay outbox). En local no hay SQS y se usa una llamada HTTP.
**Costo.** Dentro del primer millón de solicitudes mensuales gratuitas para este volumen.
