#!/usr/bin/env bash
# Prueba los mismos manifiestos en kind
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; . ./.env; set +a
kind get clusters | grep -qx fixcel || kind create cluster --name fixcel
for s in repuestos ordenes notificaciones; do
  docker build -t fixcel-$s:local services/$s
  kind load docker-image fixcel-$s:local --name fixcel
done
kubectl create namespace fixcel --dry-run=client -o yaml | kubectl apply -f -
kubectl -n fixcel create configmap db-init --from-file=db/init.sql --from-file=db/init-local.sh --dry-run=client -o yaml | kubectl apply -f -
kubectl -n fixcel create secret generic db-secret --from-literal=repuestos="$DB_PASSWORD" --from-literal=ordenes="$DB_PASSWORD" --from-literal=notificaciones="$DB_PASSWORD" --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -k k8s/overlays/local
kubectl -n fixcel rollout status deploy/db --timeout=180s
for s in repuestos ordenes notificaciones; do kubectl -n fixcel rollout status deploy/$s --timeout=240s; done
kubectl -n fixcel get all
echo "En otra terminal: kubectl -n fixcel port-forward svc/<servicio> <puerto>:8000"
