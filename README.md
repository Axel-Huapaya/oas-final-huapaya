# FixCel — S13 · AP10 (OAS)

**Autor:** Axel Victor Huapaya Huari · **Video:** [Ver en YouTube](https://youtu.be/Ib3fjTQe-6Y)

Taller de reparación de celulares con 3 microservicios (FastAPI), RDS PostgreSQL, EKS, SQS, S3 + CloudFront y Terraform.

[Caso](docs/caso.md) · [Diagrama](docs/arquitectura.png) ([draw.io](docs/arquitectura.drawio)) · [ADR](docs/adr) · [Costos](docs/costos.md) · [Informe](docs/informe.pdf)

> Región `us-east-2`: una política de la organización (SCP) bloquea `us-east-1` en esta cuenta.

## Probar en local
```bash
cp .env.example .env                  # pon una clave de prueba
docker compose up -d --build          # http://localhost:8080
bash scripts/casos-uso.sh
docker compose ps
docker compose down -v
bash scripts/kind.sh                  # mismos manifiestos base en kind
```

## Crear en AWS
Requisitos: AWS CLI v2 autenticado, Terraform >= 1.10, kubectl, Docker y Bash (Git Bash en Windows).
```bash
cp infra/main/terraform.tfvars.example infra/main/terraform.tfvars   # correo y repositorio
bash scripts/up.sh
```
Después:
1. Confirma el correo de suscripción de SNS.
2. En GitHub: Settings > Secrets and variables > Actions > Variables, crea `AWS_ROLE_ARN` con el valor que imprime el script.
3. Ejecuta `BASE_URL=https://XXXX.cloudfront.net bash scripts/casos-uso.sh`.

Si la cuenta ya tiene el proveedor OIDC de GitHub, agrega `crear_oidc = false` en terraform.tfvars.

## Demostraciones
```bash
kubectl -n fixcel get hpa -w                                   # terminal 1
k6 run -e BASE_URL=https://XXXX.cloudfront.net load-test/carga.js   # terminal 2
bash scripts/pruebas-aws.sh alarma                             # correo de alarma (DLQ)
bash scripts/pruebas-aws.sh drain                              # PodDisruptionBudget
```
Pipeline: cambia `"Version inicial"` en `services/ordenes/main.py`, haz commit y push a `main`.

## Borrar todo
```bash
bash scripts/down.sh
```
Revisa también en la consola y borra la variable `AWS_ROLE_ARN`.