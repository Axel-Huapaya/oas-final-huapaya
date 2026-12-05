# ADR 002: Base de datos y reparto de los datos
**Contexto.** Datos relacionales pequeños y presupuesto de créditos limitado.
**Opciones.** (a) Una instancia RDS por servicio. (b) Una instancia con un esquema y un usuario por servicio. (c) DynamoDB.
**Decisión.** (b) RDS PostgreSQL db.t4g.micro, Single-AZ, 20 GB gp3, privada. Cada usuario solo accede a su esquema.
**Consecuencias.** El aislamiento lo impone la base: `ordenes` recibe "permission denied" si lee el esquema de repuestos. Los tres comparten capacidad y un punto de falla; sin Multi-AZ no hay conmutación automática.
**Costo.** Aproximadamente 14 USD/mes frente a unos 42 USD/mes con tres instancias.
