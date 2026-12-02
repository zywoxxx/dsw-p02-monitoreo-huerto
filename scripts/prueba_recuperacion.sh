#!/usr/bin/env bash
# ============================================================================
#  prueba_recuperacion.sh  -  Recuperacion de la pila Docker ante la base detenida (P08, demostracion seccion 3.1)
#
#  Con la pila arriba (docker compose --profile app --profile iot up -d):
#    1. salud 200 por nginx; sesion de observador para tener un token
#    2. docker stop db  -> /api/health 503 y POST /api/lecturas (con token) 503, nunca 500; la API no se reinicia
#    3. docker start db -> /api/health 200 sin reiniciar la API
#  Uso: ./scripts/prueba_recuperacion.sh [salida]   (por omision docs/p08/evidencia/txt/07_recuperacion.txt)
#  Variables: BASE (http://localhost), USUARIO (observador), CONTRASENA (Observador#2026), DB (dsw-p02-huerto-db)
#  Termina con 1 si no se observo 503 con la base detenida o 200 al volver.
# ============================================================================
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SALIDA="${1:-$ROOT/docs/p08/evidencia/txt/07_recuperacion.txt}"
BASE="${BASE:-http://localhost}"
USUARIO="${USUARIO:-observador}"
CONTRASENA="${CONTRASENA:-Observador#2026}"
DB="${DB:-dsw-p02-huerto-db}"
[ -d "/c/Program Files/Docker/Docker/resources/bin" ] && export PATH="$PATH:/c/Program Files/Docker/Docker/resources/bin"
mkdir -p "$(dirname "$SALIDA")"

salud() { curl -s -o /dev/null -w '%{http_code}' "$BASE/api/health"; }
{
  echo "prueba de recuperacion - $(date -Iseconds) - commit $(git -C "$ROOT" rev-parse --short HEAD)"
  echo "== 1. salud con todo arriba"
  curl -s -i "$BASE/api/health" | head -1; curl -s "$BASE/api/health"; echo
  TOKEN=$(curl -s -X POST "$BASE/api/auth/login" -H 'Content-Type: application/json' \
          -d "{\"usuario\":\"$USUARIO\",\"contrasena\":\"$CONTRASENA\"}" | python -c "import sys,json; print(json.load(sys.stdin).get('token',''))" 2>/dev/null)
  [ -n "$TOKEN" ] && echo "sesion de $USUARIO iniciada (token recortado: ${TOKEN:0:12}...)" || echo "AVISO: no se obtuvo token"
  API_PID_ANTES=$(docker inspect -f '{{.State.StartedAt}}' dsw-p02-huerto-api 2>/dev/null)
  docker stop "$DB" >/dev/null; sleep 6
  echo "== 2. base detenida (docker stop $DB)"
  curl -s -i "$BASE/api/health" | head -1; curl -s "$BASE/api/health"; echo
  echo "== 2b. registrar una lectura con la base detenida (con token)"
  curl -s -o /tmp/rec_post.txt -w 'POST /api/lecturas -> %{http_code}\n' -X POST -H 'Content-Type: application/json' \
       -H "Authorization: Bearer $TOKEN" -d '{"sensorId":1,"valor":25.5}' "$BASE/api/lecturas"
  head -c 300 /tmp/rec_post.txt; echo
  docker start "$DB" >/dev/null
  for i in $(seq 1 30); do [ "$(salud)" = "200" ] && break; sleep 2; done
  echo "== 3. base de nuevo arriba (docker start) tras $((i*2)) s"
  curl -s -i "$BASE/api/health" | head -1; curl -s "$BASE/api/health"; echo
  API_PID_DESPUES=$(docker inspect -f '{{.State.StartedAt}}' dsw-p02-huerto-api 2>/dev/null)
  [ "$API_PID_ANTES" = "$API_PID_DESPUES" ] && echo "la API no se reinicio (mismo arranque del contenedor: $API_PID_ANTES)" || echo "AVISO: la API se reinicio"
} | tee "$SALIDA"
grep -q "HTTP/1.1 503" "$SALIDA" && grep -q "POST /api/lecturas -> 503" "$SALIDA" && [ "$(grep -c 'HTTP/1.1 200' "$SALIDA")" -ge 2 ] \
  && { echo "RESULTADO: VERIFICADO"; exit 0; } || { echo "RESULTADO: NO_VERIFICADO"; exit 1; }
