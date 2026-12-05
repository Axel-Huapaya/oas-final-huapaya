# Costos y registro de créditos

## Estimación 24/7 (us-east-1, 730 h)
Cálculo propio con precios de lista aproximados. **Verificar en AWS Pricing Calculator y pegar la captura.**

| Recurso | USD/mes |
|---|---|
| EKS (plano de control) | 73.00 |
| 3 nodos t3.small | 45.55 |
| NAT Gateway (sin tráfico) | 32.85 |
| ALB (base + uso mínimo) | 22.00 |
| RDS db.t4g.micro + 20 GB | 14.00 |
| IPv4 públicas (3) | 10.95 |
| Discos EBS (3 x 20 GB) | 4.80 |
| Secrets Manager, alarmas y otros | 1.00 |
| **Total aproximado** | **204** |

Equivale a unos 6.7 USD por día, o cerca de 1.1 USD por sesión de 4 horas.
Se usan 3 nodos y no 2 porque t3.small admite 11 pods y el HPA se quedaría sin espacio.

## Registro de sesiones
| Fecha | Hora inicio | Horas encendido | Créditos al inicio | Créditos al final |
|---|---|---|---|---|
| | | | | |
