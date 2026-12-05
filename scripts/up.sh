#!/usr/bin/env bash
# Crea todo en AWS (us-east-1). Requiere aws, terraform, kubectl, docker.
set -euo pipefail
cd "$(dirname "$0")/.."
export AWS_REGION=us-east-1
[ -f infra/main/terraform.tfvars ] || { echo "Falta infra/main/terraform.tfvars"; exit 1; }
inicio=$(date +%s)

terraform -chdir=infra/bootstrap init -input=false
terraform -chdir=infra/bootstrap apply -auto-approve
BUCKET=$(terraform -chdir=infra/bootstrap output -raw bucket)
init() { terraform -chdir="$1" init -input=false -reconfigure -backend-config="bucket=$BUCKET" -backend-config="region=$AWS_REGION"; }

init infra/main
terraform -chdir=infra/main apply -auto-approve
out() { terraform -chdir=infra/main output -raw "$1"; }
REGISTRO=$(out registro); DB_HOST=$(out db_host); QUEUE_URL=$(out queue_url)
aws eks update-kubeconfig --name "$(out cluster)" --region "$AWS_REGION"

TAG="v1.0.0-$(date +%H%M%S)"
aws ecr get-login-password | docker login --username AWS --password-stdin "$REGISTRO"
for s in repuestos ordenes notificaciones; do
  docker build --platform linux/amd64 --provenance=false --build-arg APP_VERSION="$TAG" -t "$REGISTRO/fixcel-$s:$TAG" services/$s
  docker push "$REGISTRO/fixcel-$s:$TAG"
done

kubectl create namespace fixcel --dry-run=client -o yaml | kubectl apply -f -
kubectl -n fixcel create configmap db-init --from-file=db/init.sql --dry-run=client -o yaml | kubectl apply -f -
kubectl -n fixcel delete job db-init --ignore-not-found
kubectl kustomize k8s/overlays/eks \
  | sed -e "s#__REGISTRO__#$REGISTRO#g" -e "s#__TAG__#$TAG#g" -e "s#__DB_HOST__#$DB_HOST#g" -e "s#__QUEUE_URL__#$QUEUE_URL#g" \
  | kubectl apply -f -
kubectl -n fixcel wait --for=condition=complete job/db-init --timeout=300s
for s in repuestos ordenes notificaciones; do kubectl -n fixcel rollout status deploy/$s --timeout=300s; done

echo "Esperando el ALB..."
for _ in $(seq 60); do
  estado=$(aws elbv2 describe-load-balancers --names fixcel-alb --query 'LoadBalancers[0].State.Code' --output text 2>/dev/null || true)
  [ "$estado" = active ] && break; sleep 10
done
init infra/edge
terraform -chdir=infra/edge apply -auto-approve -var "sns_arn=$(out sns_arn)"

echo "URL: $(terraform -chdir=infra/edge output -raw url)"
echo "Variable de GitHub AWS_ROLE_ARN: $(out github_role_arn)"
echo "Minutos: $(( ($(date +%s) - inicio) / 60 ))"
echo "Confirma el correo de suscripcion de SNS."
