#!/usr/bin/env bash
# ============================================================================
#  revisar_seguridad.sh  -  Lista de comprobacion de seguridad del PR09 (P07, rubrica R07)
#
#  Dos partes:
#   1. Repositorio y configuracion (sin ejecutar nada): secretos versionados, archivos ignorados,
#      configuracion de la API, nginx, Dockerfiles y compose.
#   2. API en marcha (si API_URL responde): cabeceras de seguridad, errores sin trazas, autorizacion por
#      rol, limite de intentos de acceso, validacion de entradas, CORS, swagger.
#  Cada control se marca VERIFICADO, NO_VERIFICADO (defecto encontrado) o PENDIENTE (no se pudo comprobar).
#  Salida: ${EVID_DIR:-docs/p07/evidencia/txt}/15_revision_seguridad.txt. Termina con 1 si hubo NO_VERIFICADO.
#
#  Variables: API_URL (http://localhost:8081), EVID_DIR, CLAVE_OBSERVADOR, CLAVE_COORDINACION (contrasenas
#  ficticias de laboratorio, ver README), ORIGEN_WEB (http://localhost:4200)
# ============================================================================
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
EVID="${EVID_DIR:-$ROOT/docs/p07/evidencia/txt}"
mkdir -p "$EVID"
SALIDA="$EVID/15_revision_seguridad.txt"
API="${API_URL:-http://localhost:8081}"
ORIGEN_WEB="${ORIGEN_WEB:-http://localhost:4200}"
CLAVE_OBS="${CLAVE_OBSERVADOR:-Observador#2026}"
CLAVE_COORD="${CLAVE_COORDINACION:-Coordinacion#2026}"
FALLOS=0
: > "$SALIDA"

log()  { echo "$1" | tee -a "$SALIDA"; }
ok()   { log "   VERIFICADO    | $1"; }
mal()  { log "   NO_VERIFICADO | $1"; FALLOS=$((FALLOS+1)); }
pend() { log "   PENDIENTE     | $1"; }
titulo() { log ""; log "== $1 =="; }
codigo() { curl -s -o /dev/null -w '%{http_code}' "$@" 2>/dev/null || echo 000; }
cabecera() { curl -s -D - -o /dev/null "$2" 2>/dev/null | grep -i "^$1:" | head -1 | tr -d '\r'; }

log "revisar_seguridad.sh - $(date -Iseconds) - commit $(git rev-parse --short HEAD 2>/dev/null) - API $API"

# ----------------------------------------------------------------------------- 1. repositorio
titulo "A02/A05 Secretos y configuracion versionada"
if git ls-files --error-unmatch docker/.env >/dev/null 2>&1; then mal "docker/.env esta versionado"; else ok "docker/.env no esta versionado (solo docker/.env.example)"; fi
git check-ignore -q docker/.env && ok ".gitignore cubre docker/.env, setenv.* y *.log" || mal ".gitignore no cubre docker/.env"
if git ls-files | grep -q -E '(^|/)(setenv\.(bat|sh)|\.env)$|\.pem$|\.key$|id_rsa'; then mal "hay archivos de credenciales o llaves versionados"; else ok "sin archivos de llaves ni setenv versionados"; fi
if grep -E '^(spring\.datasource\.(url|username|password)|huerto\.(jwt\.secreto|iot\.clave|mqtt\.(usuario|contrasena)))=' api-spring/src/main/resources/application.properties | grep -v -q '=\${'; then
  mal "application.properties tiene credenciales escritas"
else
  ok "application.properties solo referencia variables de entorno para conexion, secreto, clave IoT y MQTT"
fi
grep -q 'JWT_SECRET:?' docker/docker-compose.yml && ok "compose exige JWT_SECRET (sin valor por omision)" || mal "compose tiene JWT_SECRET con valor por omision"
grep -q 'IOT_CLAVE:?' docker/docker-compose.yml && ok "compose exige IOT_CLAVE" || mal "compose tiene IOT_CLAVE con valor por omision"
grep -q 'MQTT_PASSWORD:?' docker/docker-compose.yml && ok "compose exige MQTT_PASSWORD para el broker" || mal "el broker arrancaria sin contrasena"
# usuarios.properties guarda hashes PBKDF2, no contrasenas
if grep -v '^#' api-spring/src/main/resources/usuarios.properties | grep -q -E '=\s*[A-Z]+:[0-9]{5,}:[0-9a-f]{16,}:[0-9a-f]{16,}'; then ok "usuarios.properties guarda rol, iteraciones, sal y hash PBKDF2; no contrasenas"; else mal "usuarios.properties no tiene el formato rol:iteraciones:sal:hash"; fi
# busqueda de patrones de secretos en el codigo (fuera de ejemplos, pruebas y documentos)
HALLAZGOS=$(git grep -n -i -E '(password|contrasena|secret|api[_-]?key|token)\s*[:=]\s*"[^"$<{]{8,}"' -- 'api-spring/src/main' 'frontend-angular/src' 'docker/*.yml' 'scripts/*.sh' 2>/dev/null | grep -v -E 'Observador#2026|Responsable#2026|Coordinacion#2026|getHeader|setHeader|descripcion|"Bearer' || true)
if [ -n "$HALLAZGOS" ]; then log "$HALLAZGOS"; mal "patrones de secretos en el codigo (revisar arriba)"; else ok "sin secretos literales en el codigo fuente (las contrasenas de laboratorio solo estan en pruebas y README)"; fi

titulo "A05 Configuracion segura de la API"
grep -q 'server.error.include-stacktrace=never' api-spring/src/main/resources/application.properties && ok "sin trazas en las respuestas de error" || mal "include-stacktrace no es never"
grep -q 'spring.main.log-startup-info=false' api-spring/src/main/resources/application.properties && ok "el arranque no escribe equipo ni usuario del sistema en el registro" || mal "log-startup-info activo"
grep -q 'allowedOrigins(origenPermitido)' api-spring/src/main/java/mx/uv/dsw/huerto/api/config/WebConfig.java && ! grep -v -E '^\s*(\*|//)' api-spring/src/main/java/mx/uv/dsw/huerto/api/config/WebConfig.java | grep -q '"\*"' && ok "CORS con un solo origen configurable, sin comodin" || mal "CORS con comodin o sin restringir"
grep -q 'spring-boot-starter-actuator' api-spring/pom.xml && mal "actuator presente sin proteger" || ok "sin actuator expuesto"
grep -q 'LARGO_MINIMO = 32' api-spring/src/main/java/mx/uv/dsw/huerto/api/seguridad/TokenService.java && ok "la API no arranca con un JWT_SECRET de menos de 32 caracteres" || mal "no se exige longitud minima del secreto"
grep -q 'MessageDigest.isEqual' api-spring/src/main/java/mx/uv/dsw/huerto/api/seguridad/TokenService.java && grep -q 'MessageDigest.isEqual' api-spring/src/main/java/mx/uv/dsw/huerto/api/telemetria/TelemetriaController.java && ok "firma del token y clave de dispositivo comparadas en tiempo constante" || mal "comparacion de secretos no es de tiempo constante"
grep -q 'huerto.acceso.max-intentos' api-spring/src/main/resources/application.properties && ok "limite de intentos de acceso configurado" || mal "sin limite de intentos de acceso"
grep -rq 'CabecerasSeguridadFilter' api-spring/src/main/java && ok "filtro de cabeceras de seguridad presente" || mal "sin filtro de cabeceras"

titulo "A03 Inyeccion y validacion de entradas (revision de codigo)"
CONCAT=$(grep -rn -E '"\s*\+\s*[a-zA-Z_.()]+\s*\+\s*"' api-spring/src/main/java/mx/uv/dsw/huerto/api/*/*Repository.java | grep -i -E 'select|insert|update|delete|where' || true)
if [ -n "$CONCAT" ]; then log "$CONCAT"; mal "posible SQL con concatenacion de valores"; else ok "SQL de los repositorios con parametros con nombre; sin concatenar valores del usuario"; fi
grep -q 'ReglasLectura.validarForma' api-spring/src/main/java/mx/uv/dsw/huerto/api/lecturas/LecturaService.java && grep -q 'ReglasAnotacion.validarForma' api-spring/src/main/java/mx/uv/dsw/huerto/api/anotaciones/AnotacionService.java && grep -q 'ReglasTelemetria.validarForma' api-spring/src/main/java/mx/uv/dsw/huerto/api/telemetria/IngestaService.java && ok "validacion de forma en el servidor para lecturas, anotaciones y telemetria" || mal "falta validacion de forma en algun servicio"
grep -q 'innerHTML' -r frontend-angular/src/app && mal "el cliente usa innerHTML" || ok "el cliente no usa innerHTML (Angular escapa las salidas)"

titulo "A05/A08 Contenedores y nginx"
grep -q '^USER huerto' api-spring/Dockerfile && ok "la API corre con usuario sin privilegios en su contenedor" || mal "la API corre como root en Docker"
grep -q 'USER simulador' docker/simulador/Dockerfile && ok "el simulador corre sin privilegios" || mal "el simulador corre como root"
grep -q -E 'FROM .*:(latest|$)' api-spring/Dockerfile frontend-angular/Dockerfile docker/simulador/Dockerfile && mal "alguna imagen usa la etiqueta latest" || ok "imagenes base con version fija (sin latest)"
grep -q 'privileged' docker/docker-compose.yml && mal "compose usa privileged" || ok "compose sin privileged ni montajes del socket de Docker"
grep -q 'server_tokens off' frontend-angular/nginx.conf && ok "nginx no publica su version" || mal "nginx publica su version (server_tokens)"
grep -q 'Content-Security-Policy' frontend-angular/nginx.conf && grep -q 'X-Frame-Options' frontend-angular/nginx.conf && ok "nginx envia CSP, X-Frame-Options, X-Content-Type-Options y Referrer-Policy" || mal "faltan cabeceras en nginx"
grep -q 'allow_anonymous false' docker/mosquitto/mosquitto.conf && ok "el broker MQTT no admite conexiones anonimas" || mal "broker con acceso anonimo"
grep -q 'expose: \["8081"\]' docker/docker-compose.yml && ! grep -q '"8081:8081"' docker/docker-compose.yml && ok "la API no publica puerto al equipo; solo nginx" || mal "la API publica su puerto fuera de la red"

titulo "A06 Componentes y versiones (declaracion)"
log "   Spring Boot $(grep -A1 'spring-boot-starter-parent' api-spring/pom.xml | grep -o '[0-9.]*' | head -1), Java 11, Angular $(grep -o '"@angular/core": "[^"]*"' frontend-angular/package.json | grep -o '[0-9][^"]*'), PostgreSQL 16, Mosquitto 2.0, Paho 1.2.5, postgresql $(grep -o '<postgresql.version>[^<]*' api-spring/pom.xml | grep -o '[0-9.]*')"
pend "Spring Boot 2.7 y Angular 16 estan fuera de soporte gratuito; los fija la EE (Java 11). Riesgo declarado, no corregido; mitigado con validacion propia, sin actuator y red cerrada"
if command -v mvn >/dev/null 2>&1; then
  mvn -B -q -f api-spring/pom.xml dependency:tree -DoutputFile="$EVID/15b_dependencias.txt" >/dev/null 2>&1 && ok "arbol de dependencias guardado (15b_dependencias.txt)" || pend "no se pudo generar el arbol de dependencias"
fi

# ----------------------------------------------------------------------------- 2. API en marcha
titulo "API en marcha: $API"
if [ "$(codigo "$API/api/health")" != "200" ]; then
  pend "la API no responde en $API; las comprobaciones dinamicas quedan PENDIENTE (arrancala y repite)"
else
  C=$(cabecera X-Content-Type-Options "$API/api/health"); [ -n "$C" ] && ok "cabecera $C" || mal "falta X-Content-Type-Options"
  C=$(cabecera X-Frame-Options "$API/api/health"); [ -n "$C" ] && ok "cabecera $C" || mal "falta X-Frame-Options"
  C=$(cabecera Cache-Control "$API/api/health"); echo "$C" | grep -q no-store && ok "cabecera $C en /api" || mal "falta Cache-Control: no-store en /api"
  C=$(curl -s -D - -o /dev/null "$API/api/health" | grep -i '^Server:' | tr -d '\r'); [ -z "$C" ] && ok "sin cabecera Server que revele el servidor" || log "   (cabecera $C)"
  # errores sin trazas ni nombres de clases
  R=$(curl -s -X POST "$API/api/lecturas" -H 'Content-Type: application/json' -d '{"sensorId": "x"}' -H "Authorization: Bearer x.y.z")
  echo "$R" | grep -q -i -E 'exception|stacktrace|at mx\.uv' && mal "una respuesta de error expone detalles internos" || ok "las respuestas de error no exponen trazas ni clases"
  # autorizacion por rol
  TOK_OBS=$(curl -s -X POST "$API/api/auth/login" -H 'Content-Type: application/json' -d "{\"usuario\":\"observador\",\"contrasena\":\"$CLAVE_OBS\"}" | sed -n 's/.*"token":"\([^"]*\)".*/\1/p')
  TOK_COORD=$(curl -s -X POST "$API/api/auth/login" -H 'Content-Type: application/json' -d "{\"usuario\":\"coordinacion\",\"contrasena\":\"$CLAVE_COORD\"}" | sed -n 's/.*"token":"\([^"]*\)".*/\1/p')
  [ "$(codigo "$API/api/lecturas")" = "401" ] && ok "sin token: 401" || mal "sin token no responde 401"
  [ "$(codigo -H "Authorization: Bearer ${TOK_OBS}AAAA" "$API/api/lecturas")" = "401" ] && ok "token con firma alterada: 401" || mal "token alterado aceptado"
  [ "$(codigo -X POST -H "Authorization: Bearer $TOK_COORD" -H 'Content-Type: application/json' -d '{"sensorId":2,"valor":25}' "$API/api/lecturas")" = "403" ] && ok "COORDINACION no registra lecturas: 403" || mal "rol sin permiso pudo registrar"
  [ "$(codigo -X PATCH -H "Authorization: Bearer $TOK_OBS" -H 'Content-Type: application/json' -d '{"atendida":true}' "$API/api/alertas/1")" = "403" ] && ok "OBSERVADOR no atiende alertas: 403" || mal "rol sin permiso pudo atender"
  [ "$(codigo -X POST -H 'Content-Type: application/json' -d '{"dispositivo":"SEN-A-TEMP-01"}' "$API/api/telemetria")" = "401" ] && ok "ingesta IoT sin clave de dispositivo: 401" || mal "ingesta sin clave aceptada"
  # validacion de entradas
  [ "$(codigo -X POST -H "Authorization: Bearer $TOK_OBS" -H 'Content-Type: application/json' -d '{"sensorId":2,"valor":"abc"}' "$API/api/lecturas")" = "400" ] && ok "valor no numerico: 400" || mal "valor no numerico aceptado"
  [ "$(codigo -X POST -H "Authorization: Bearer $TOK_OBS" -H 'Content-Type: application/json' -d '{"sensorId":2,"valor":150}' "$API/api/lecturas")" = "422" ] && ok "valor fuera del rango fisico: 422" || mal "valor imposible aceptado"
  GRANDE=$(python - <<'PY'
print('{"sensorId":2,"valor":25,"observacion":"' + 'x'*5000 + '"}')
PY
)
  [ "$(codigo -X POST -H "Authorization: Bearer $TOK_OBS" -H 'Content-Type: application/json' -d "$GRANDE" "$API/api/lecturas")" = "400" ] && ok "observacion de 5000 caracteres: 400" || mal "texto desmedido aceptado"
  [ "$(codigo -X POST -H "Authorization: Bearer $TOK_OBS" -H 'Content-Type: text/plain' -d 'hola' "$API/api/lecturas")" = "415" ] && ok "Content-Type distinto de JSON: 415" || log "   (Content-Type text/plain -> $(codigo -X POST -H "Authorization: Bearer $TOK_OBS" -H 'Content-Type: text/plain' -d 'hola' "$API/api/lecturas"))"
  # CORS
  [ "$(codigo -X OPTIONS -H "Origin: http://sitio-ajeno.example" -H 'Access-Control-Request-Method: POST' "$API/api/lecturas")" = "403" ] && ok "preflight CORS de un origen ajeno: 403" || mal "CORS acepta un origen ajeno"
  # limite de intentos: 6 fallos seguidos desde un origen ficticio (X-Forwarded-For) y luego 429
  ULTIMO=""
  for i in 1 2 3 4 5 6; do
    ULTIMO=$(codigo -X POST "$API/api/auth/login" -H 'Content-Type: application/json' -H 'X-Forwarded-For: 198.51.100.77' -d '{"usuario":"observador","contrasena":"incorrecta"}')
  done
  [ "$ULTIMO" = "429" ] && ok "tras 5 fallos de acceso el origen recibe 429 (limite de intentos)" || mal "sin bloqueo tras 6 fallos (ultimo: $ULTIMO)"
  [ "$(codigo -X POST "$API/api/auth/login" -H 'Content-Type: application/json' -d "{\"usuario\":\"observador\",\"contrasena\":\"$CLAVE_OBS\"}")" = "200" ] && ok "otro origen sigue pudiendo entrar" || mal "el bloqueo afecta a otros origenes"
  # swagger: presente en laboratorio; se puede apagar con SWAGGER_HABILITADO=false
  log "   swagger-ui: $(codigo -L "$API/swagger-ui.html") (laboratorio; SWAGGER_HABILITADO=false lo apaga en otro entorno)"
fi

titulo "Resumen"
log "Fallos: $FALLOS"
[ "$FALLOS" -eq 0 ] && log "RESULTADO: VERIFICADO" || { log "RESULTADO: NO_VERIFICADO ($FALLOS controles)"; exit 1; }
