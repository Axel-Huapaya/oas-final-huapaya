#!/usr/bin/env bash
# Recorre los casos de uso. Uso: BASE_URL=http://localhost:8080 bash scripts/casos-uso.sh
set -euo pipefail
B=${BASE_URL:-http://localhost:8080}
call() { curl -fsS -X "$1" "$B$2" -H 'Content-Type: application/json' ${3:+-d "$3"}; }
id() { sed -E 's/^\{"id":([0-9]+).*/\1/'; }

echo "CU1 Registrar repuesto"
R=$(call POST /api/repuestos '{"nombre":"Pantalla A54","precio":180,"stock":5}'); echo "$R"; RID=$(echo "$R" | id)
echo "CU2 Recibir equipo"
O=$(call POST /api/ordenes '{"cliente":"Rosa Diaz","equipo":"Samsung A54","falla":"pantalla rota","mano_obra":40}'); echo "$O"; OID=$(echo "$O" | id)
echo "CU3 Usar repuesto (ordenes -> repuestos)"
call POST "/api/ordenes/$OID/repuestos" "{\"repuesto_id\":$RID,\"cantidad\":1}"; echo
echo "CU4 Cambiar estado y avisar (ordenes -> notificaciones)"
call PATCH "/api/ordenes/$OID/estado" '{"estado":"en_reparacion"}'; echo
call PATCH "/api/ordenes/$OID/estado" '{"estado":"listo"}'; echo
echo "CU5 Consultar avisos"
for _ in $(seq 15); do A=$(call GET "/api/notificaciones/$OID"); [[ $A == *listo* ]] && break; sleep 2; done
echo "$A"; [[ $A == *listo* ]]
echo "Control: sin stock debe responder 409"
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$B/api/ordenes/$(call POST /api/ordenes '{"cliente":"Luis","equipo":"Moto G","falla":"bateria","mano_obra":20}' | id)/repuestos" -H 'Content-Type: application/json' -d "{\"repuesto_id\":$RID,\"cantidad\":99}")
echo "$code"; [[ $code == 409 ]]
echo "TODOS LOS CASOS OK"
