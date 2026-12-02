#!/usr/bin/env bash
# ============================================================================
#  release.sh  -  Construye la version liberable del PR09 (P08) en release/huerto-<version>/ y la comprime.
#
#  Uso:  ./scripts/release.sh [version]        (por omision 1.0.0)
#  Produce:
#    release/huerto-<version>/
#      README.md, LICENSE-NOTA.txt, docs/ (guia de despliegue, informe, demostracion, modelo de datos)
#      api-spring/api-spring.jar           API Spring Boot (java -jar)
#      web2.war                            Web 2.0 (JSF) para Tomcat 9; web1.war si existe en el historial
#      frontend-angular/dist/              cliente compilado (ng build --configuration production)
#      sql/, docker/, scripts/simulador_iot.py, scripts/verify-*.sh ...
#      SHA256SUMS.txt
#    release/huerto-<version>.zip
#  No incluye docker/.env ni ningun secreto. Requiere Java 11, Maven, Node 18 y zip (o Python).
# ============================================================================
set -eu
VERSION="${1:-1.0.0}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/release/huerto-$VERSION"
[ -d /c/Tools/node-v18.20.8-win-x64 ] && export PATH="/c/Tools/node-v18.20.8-win-x64:$PATH"
cd "$ROOT"

echo "== 1. Construyendo la API (mvn -f api-spring/pom.xml clean package) =="
mvn -B -q -f api-spring/pom.xml clean package
echo "== 2. Construyendo web2.war (mvn clean package) =="
mvn -B -q clean package
echo "== 3. Construyendo el cliente (ng build --configuration production) =="
( cd frontend-angular && [ -d node_modules ] || npm ci --silent; npx ng build --configuration production > /dev/null )

echo "== 4. Armando $DEST =="
rm -rf "$DEST" "$DEST.zip"
mkdir -p "$DEST/api-spring" "$DEST/frontend-angular" "$DEST/docs" "$DEST/scripts"
cp api-spring/target/api-spring.jar "$DEST/api-spring/"
cp target/web2.war "$DEST/"
cp -r frontend-angular/dist "$DEST/frontend-angular/"
cp frontend-angular/nginx.conf frontend-angular/Dockerfile "$DEST/frontend-angular/"
cp api-spring/Dockerfile "$DEST/api-spring/"
cp -r sql docker "$DEST/"
rm -f "$DEST/docker/.env"
cp README.md docs/modelo-datos.md docs/p07/despliegue.md docs/p08/informe-tecnico.md docs/p08/demostracion.md "$DEST/docs/" 2>/dev/null || true
mv "$DEST/docs/README.md" "$DEST/README.md"
cp scripts/simulador_iot.py scripts/cleanup.sh scripts/verify-module.sh scripts/verify-all.sh scripts/verify-m04.sh scripts/verify-m05.sh \
   scripts/verify-p06.sh scripts/verify-p07.sh scripts/revisar_seguridad.sh scripts/comprobar_pila_docker.py scripts/pruebas_api.py \
   scripts/recorrido_angular.py scripts/pruebas_jsf.py scripts/redeploy-tomcat.sh scripts/anonimizar_evidencia.py \
   scripts/setenv.bat.example scripts/setenv.sh.example "$DEST/scripts/"
cat > "$DEST/VERSION.txt" <<EOF
PR09 Monitoreo de huerto o ambiente - release $VERSION
commit: $(git rev-parse HEAD)
fecha: $(date -Iseconds)
equipo: DSW-E01 (DSW-19559, Universidad Veracruzana, region Orizaba-Cordoba)
contenido: api-spring.jar (Spring Boot 2.7.18, Java 11), web2.war (JSF 2.3, Tomcat 9), cliente Angular 16 compilado,
           sql/ (esquema, semilla, migraciones idempotentes), docker/ (compose, Dockerfiles, mosquitto, simulador),
           scripts de verificacion y limpieza, guias (docs/).
sin secretos: docker/.env no se incluye; copie docker/.env.example y defina JWT_SECRET, IOT_CLAVE, MQTT_* y POSTGRES_*.
EOF
cat > "$DEST/LICENSE-NOTA.txt" <<EOF
Proyecto academico (Desarrollo de Sistemas Web, DSW-19559). Datos ficticios de laboratorio. Las dependencias de
terceros conservan sus licencias (Spring Boot, Angular, PrimeFaces, Mojarra, Weld, Eclipse Paho, Mosquitto, PostgreSQL).
EOF
( cd "$DEST" && find . -type f ! -name SHA256SUMS.txt -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS.txt )

echo "== 5. Comprimiendo =="
if command -v zip >/dev/null 2>&1; then ( cd "$ROOT/release" && zip -qr "huerto-$VERSION.zip" "huerto-$VERSION" )
else python -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', sys.argv[2], sys.argv[3])" "$ROOT/release/huerto-$VERSION" "$ROOT/release" "huerto-$VERSION"; fi
ls -la "$ROOT/release/huerto-$VERSION.zip"
echo "archivos: $(find "$DEST" -type f | wc -l); sha256 del zip: $(sha256sum "$ROOT/release/huerto-$VERSION.zip" | cut -c1-64)"
echo "Listo: release/huerto-$VERSION.zip"
