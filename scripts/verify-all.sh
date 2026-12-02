#!/usr/bin/env bash
# ============================================================================
#  verify-all.sh  -  M06 / ALL: verificacion integral del PR09 para el cierre (P08)
#
#  Lo invoca  ./scripts/verify-module.sh ALL   (o M06, como lo llama la guia de la EE)
#
#  Corre, en secuencia y sobre el mismo commit, la verificacion de cada incremento y deja toda la evidencia
#  en docs/p08/evidencia/ sin tocar la evidencia entregada en P02 a P07:
#    1. Estado inicial (commit congelado, arbol limpio, versiones, contenedores).
#    2. M02 - Web 1.0 (JSP/Servlet, web1.war). El codigo de P02 ya no esta en el arbol actual (P03 lo
#       sustituyo en el mismo pom); se reconstruye desde el commit 832f377 con `git worktree` y se ejecuta
#       su propio verify-module.sh M02 contra la base actual.                       -> m02/txt
#    3. M03 - Web 2.0 (JSF/PrimeFaces, web2.war) en Tomcat 9.                        -> m03/{txt,img}
#    4. M05 - Web 3.0 (Angular + API Spring Boot + PostgreSQL), contrato 0.6.0.      -> m05/{txt,img}
#    5. P07 - Web 4.0 (MQTT, simulador, dashboard) + lista de seguridad.             -> p07/{txt,img}
#    6. Release en Docker: seis contenedores, cabeceras de nginx, dashboard con telemetria real,
#       y prueba de recuperacion (base detenida -> 503 -> base arriba -> 200).       -> txt/06_*, txt/07_*
#    7. Resumen con el RESULTADO de cada modulo.                                      -> txt/13_resumen.txt
#
#  Requisitos: los de cada modulo (Java 11, Maven, Node 18, Python + Playwright + paho-mqtt, Docker,
#  Tomcat 9 en CATALINA_HOME). Puertos 8080, 8081, 4200 y 80 libres. Tarda entre 30 y 45 minutos.
#  Variables opcionales: CATALINA_HOME (por omision /c/Tools/apache-tomcat-9.0.115 si existe), PSQL_CMD,
#  SKIP_M02=1 (omite la reconstruccion desde el historial), SKIP_DOCKER=1 (omite el paso 6).
# ============================================================================
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EVID="$ROOT/docs/p08/evidencia"
TXT="$EVID/txt"
mkdir -p "$TXT"
cd "$ROOT"

COMMIT_P02="832f377"
PSQL_CMD="${PSQL_CMD:-docker exec -i dsw-p02-huerto-db psql -U huerto_app -d huerto_db}"
[ -z "${CATALINA_HOME:-}" ] && [ -d /c/Tools/apache-tomcat-9.0.115 ] && export CATALINA_HOME=/c/Tools/apache-tomcat-9.0.115
[ -d /c/Tools/node-v18.20.8-win-x64 ] && export PATH="/c/Tools/node-v18.20.8-win-x64:$PATH"
[ -d "/c/Program Files/Docker/Docker/resources/bin" ] && export PATH="$PATH:/c/Program Files/Docker/Docker/resources/bin"
COMPOSE="docker compose -f docker/docker-compose.yml --profile app --profile iot"

FALLOS=0
RESUMEN=()
paso() { printf '\n\n######## [ALL] %s ########\n' "$1"; }
ok()   { echo "   VERIFICADO: $1";    RESUMEN+=("VERIFICADO    | $1"); }
falla(){ echo "   NO_VERIFICADO: $1"; RESUMEN+=("NO_VERIFICADO | $1"); FALLOS=$((FALLOS+1)); }
modulo_resultado() { # modulo_resultado <etiqueta> <log> <carpeta de evidencia>
  local res; res=$(grep -E "^RESULTADO:" "$2" | tail -1)
  if echo "$res" | grep -q "RESULTADO: VERIFICADO"; then ok "$1 -> $res (evidencia en $3)"; else falla "$1 -> ${res:-sin resultado} (ver $2)"; fi
}
puerto_libre() { ! netstat -ano 2>/dev/null | grep -q ":$1 .*LISTEN"; }

# ----------------------------------------------------------------------------------------------------
paso "1. Estado inicial: commit congelado, versiones y contenedores"
{
  echo "fecha: $(date -Iseconds)"
  echo "commit: $(git rev-parse --short HEAD) ($(git log -1 --format='%s'))"
  echo "etiquetas: $(git tag --points-at HEAD | tr '\n' ' ')"
  echo "arbol de trabajo: $( [ -z "$(git status --porcelain --untracked-files=no)" ] && echo limpio || echo 'con cambios sin confirmar' )"
  java -version 2>&1 | head -1; mvn -version 2>&1 | head -1; node --version 2>&1; python --version 2>&1; docker --version 2>&1
  echo "CATALINA_HOME: ${CATALINA_HOME:-<no definido>}"
} | tee "$TXT/00_estado_inicial.txt"
[ -z "$(git status --porcelain --untracked-files=no)" ] && ok "El arbol de trabajo esta limpio: la evidencia corresponde al commit $(git rev-parse --short HEAD)" \
  || falla "Hay cambios sin confirmar; la evidencia no corresponde a un commit congelado"

echo "-- Infraestructura: base y broker arriba; API, cliente y simulador de Docker detenidos (no deben competir con los verificadores)"
$COMPOSE stop api web simulador >/dev/null 2>&1 || true
$COMPOSE up -d db mqtt > "$TXT/00b_infraestructura.txt" 2>&1
for i in $(seq 1 30); do [ "$(docker inspect -f '{{.State.Health.Status}}' dsw-p02-huerto-db 2>/dev/null)" = "healthy" ] && break; sleep 2; done
docker ps --format '{{.Names}} {{.Status}}' | grep huerto | tee -a "$TXT/00b_infraestructura.txt"
[ "$(docker inspect -f '{{.State.Health.Status}}' dsw-p02-huerto-db 2>/dev/null)" = "healthy" ] && ok "PostgreSQL en Docker responde (healthy)" || falla "PostgreSQL no esta sano"
LIBRES=1; for p in 8081 4200 80; do puerto_libre "$p" || { echo "   puerto $p ocupado"; LIBRES=0; }; done
[ "$LIBRES" = 1 ] && ok "Puertos 8081, 4200 y 80 libres" || falla "Hay puertos ocupados por otro proceso"
./scripts/cleanup.sh > "$TXT/00c_limpieza_inicial.txt" 2>&1 || true

# ----------------------------------------------------------------------------------------------------
paso "2. M02 - Web 1.0 (JSP/Servlet) reconstruido desde el commit $COMMIT_P02"
if [ "${SKIP_M02:-0}" = "1" ]; then
  echo "   SKIP_M02=1"; RESUMEN+=("PENDIENTE     | M02 omitido por SKIP_M02=1")
elif [ -z "${CATALINA_HOME:-}" ]; then
  falla "M02 necesita CATALINA_HOME (Tomcat 9) para desplegar web1.war"
else
  WT="$ROOT/.worktree-p02"
  git worktree remove --force "$WT" >/dev/null 2>&1 || true
  if git worktree add --detach "$WT" "$COMMIT_P02" > "$TXT/01_m02_worktree.txt" 2>&1; then
    echo "   codigo de P02 en $WT ($(git -C "$WT" log -1 --format='%h %s'))"
    ( cd "$WT" && CATALINA_HOME="$CATALINA_HOME" PSQL_CMD="$PSQL_CMD" bash ./scripts/verify-module.sh M02 ) > "$TXT/01_m02.log" 2>&1
    mkdir -p "$EVID/m02/txt"; cp -r "$WT/docs/evidencia/txt/." "$EVID/m02/txt/" 2>/dev/null
    modulo_resultado "M02 (web1.war desde $COMMIT_P02)" "$TXT/01_m02.log" "m02/txt"
    git worktree remove --force "$WT" >/dev/null 2>&1 || true
    git worktree prune
  else
    cat "$TXT/01_m02_worktree.txt"; falla "No fue posible reconstruir P02 desde el historial"
  fi
  ./scripts/cleanup.sh > /dev/null 2>&1 || true
fi

# ----------------------------------------------------------------------------------------------------
paso "3. M03 - Web 2.0 (JSF/PrimeFaces, web2.war en Tomcat 9)"
mkdir -p "$EVID/m03/txt" "$EVID/m03/img"
EVID_OVERRIDE="$EVID/m03/txt" IMG_DIR="$EVID/m03/img" CATALINA_HOME="${CATALINA_HOME:-}" PSQL_CMD="$PSQL_CMD" \
  bash ./scripts/verify-module.sh M03 > "$TXT/02_m03.log" 2>&1
modulo_resultado "M03 (web2.war)" "$TXT/02_m03.log" "m03/"
if [ -n "${CATALINA_HOME:-}" ]; then
  cmd //c "$(cygpath -w "$CATALINA_HOME/bin/shutdown.bat")" >/dev/null 2>&1 || "$CATALINA_HOME/bin/shutdown.sh" >/dev/null 2>&1 || true
fi
./scripts/cleanup.sh > /dev/null 2>&1 || true

# ----------------------------------------------------------------------------------------------------
paso "4. M05 - Web 3.0 (Angular + API Spring Boot + PostgreSQL)"
MODULO=M05 EVID="$EVID/m05/txt" IMG="$EVID/m05/img" PSQL_CMD="$PSQL_CMD" bash ./scripts/verify-m04.sh > "$TXT/03_m05.log" 2>&1
modulo_resultado "M05 (contrato, navegador, JUnit, Karma)" "$TXT/03_m05.log" "m05/"
./scripts/cleanup.sh > /dev/null 2>&1 || true

# ----------------------------------------------------------------------------------------------------
paso "5. P07 - Web 4.0 (MQTT, simulador, dashboard) + lista de seguridad"
MODULO=P07 EVID="$EVID/p07/txt" IMG="$EVID/p07/img" PSQL_CMD="$PSQL_CMD" bash ./scripts/verify-m04.sh > "$TXT/04_p07.log" 2>&1
modulo_resultado "P07 (telemetria, seguridad)" "$TXT/04_p07.log" "p07/"
./scripts/cleanup.sh > /dev/null 2>&1 || true

# ----------------------------------------------------------------------------------------------------
paso "6. Release en Docker: seis contenedores, cabeceras, dashboard y recuperacion"
if [ "${SKIP_DOCKER:-0}" = "1" ]; then
  echo "   SKIP_DOCKER=1"; RESUMEN+=("PENDIENTE     | Pila Docker omitida por SKIP_DOCKER=1")
else
  $COMPOSE up -d --build > "$TXT/05_docker_build.log" 2>&1 && echo "   imagenes construidas y contenedores arriba" || { tail -5 "$TXT/05_docker_build.log"; falla "docker compose up --build"; }
  for i in $(seq 1 60); do
    [ "$(docker inspect -f '{{.State.Health.Status}}' dsw-p02-huerto-web 2>/dev/null)" = "healthy" ] && [ "$(docker inspect -f '{{.State.Health.Status}}' dsw-p02-huerto-api 2>/dev/null)" = "healthy" ] && break; sleep 3
  done
  if OUT="$TXT/06_pila_docker.txt" IMG_OUT="$EVID/img/06_dashboard_por_nginx.png" PYTHONIOENCODING=utf-8 python scripts/comprobar_pila_docker.py > "$TXT/06_pila_docker_salida.txt" 2>&1; then
    ok "Pila Docker: seis contenedores sanos, cabeceras de nginx, dashboard con telemetria y sin errores de consola"
  else
    tail -5 "$TXT/06_pila_docker_salida.txt"; falla "Pila Docker (ver 06_pila_docker_salida.txt)"
  fi

  echo "-- Recuperacion: base detenida -> la API responde 503 por nginx -> base arriba -> 200"
  {
    echo "prueba de recuperacion - $(date -Iseconds)"
    echo "== 1. salud con todo arriba"; curl -s -i http://localhost/api/health | head -1; curl -s http://localhost/api/health; echo
    docker stop dsw-p02-huerto-db >/dev/null; sleep 6
    echo "== 2. base detenida (docker stop dsw-p02-huerto-db)"; curl -s -i http://localhost/api/health | head -1; curl -s http://localhost/api/health; echo
    echo "== 2b. registrar una lectura con la base detenida"; curl -s -o /dev/null -w 'POST /api/lecturas -> %{http_code}\n' -X POST -H 'Content-Type: application/json' -d '{"sensorId":1,"valor":25.5}' http://localhost/api/lecturas
    docker start dsw-p02-huerto-db >/dev/null
    for i in $(seq 1 30); do [ "$(curl -s -o /dev/null -w '%{http_code}' http://localhost/api/health)" = "200" ] && break; sleep 2; done
    echo "== 3. base de nuevo arriba (docker start) tras $((i*2)) s"; curl -s -i http://localhost/api/health | head -1; curl -s http://localhost/api/health; echo
  } | tee "$TXT/07_recuperacion.txt"
  grep -q "503" "$TXT/07_recuperacion.txt" && grep -c "HTTP/1.1 200" "$TXT/07_recuperacion.txt" | grep -q "2" \
    && ok "Recuperacion: 503 con la base detenida y 200 al volver, sin reiniciar la API" || falla "Recuperacion (ver 07_recuperacion.txt)"
  $COMPOSE stop api web simulador > /dev/null 2>&1
fi

# ----------------------------------------------------------------------------------------------------
paso "7. Anonimizacion y resumen"
for d in "$TXT" "$EVID/m02/txt" "$EVID/m03/txt" "$EVID/m05/txt" "$EVID/p07/txt"; do
  [ -d "$d" ] && EVID_DIR="$d" python scripts/anonimizar_evidencia.py >/dev/null 2>&1
done
{
  echo "verify-module.sh ALL (M06) - $(date -Iseconds) - commit $(git rev-parse --short HEAD)"
  printf '%s\n' "${RESUMEN[@]}"
  echo "Fallos: $FALLOS"
} | tee "$TXT/13_resumen.txt"
[ "$FALLOS" -eq 0 ] && echo "RESULTADO: VERIFICADO" || { echo "RESULTADO: NO_VERIFICADO ($FALLOS fallos)"; exit 1; }
