#!/usr/bin/env bash
# Uso: bash scripts/pruebas-aws.sh alarma | drain
set -euo pipefail
case "${1:-}" in
  alarma) # un mensaje invalido falla 5 veces, cae en la DLQ y dispara el correo (tarda unos minutos)
    URL=$(terraform -chdir=infra/main output -raw queue_url)
    aws sqs send-message --region us-east-1 --queue-url "$URL" --message-body 'mensaje-invalido' ;;
  drain) # saca un nodo; el PodDisruptionBudget mantiene el servicio
    NODO=$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')
    kubectl drain "$NODO" --ignore-daemonsets --delete-emptydir-data --timeout=300s
    kubectl -n fixcel get pods -o wide
    kubectl uncordon "$NODO" ;;
  *) echo "uso: $0 alarma|drain"; exit 1 ;;
esac
