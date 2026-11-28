# P07 - Guia de despliegue y configuracion (reproducible, sin credenciales reales)

Despliegue local del PR09 completo en Docker: PostgreSQL, API Spring Boot, cliente Angular detras de nginx, broker
MQTT y simulador. Los pasos se comprobaron el 2026-11-27 en Windows 11 con Docker Desktop; los comandos son los mismos
en Linux y macOS con Docker Engine y `docker compose` v2.

## 1. Requisitos

| Componente | Version | Para que |
|---|---|---|
| Docker Engine + Compose v2 | Docker Desktop 4.x o Engine 24+ | todos los contenedores |
| Git | cualquiera | obtener el repositorio |
| Puertos libres en el equipo | 80 (nginx), 5436 (PostgreSQL para herramientas), 1883 (broker para herramientas) | cambiables en `docker/.env` |

No hace falta Java, Maven ni Node en el equipo: las imagenes se construyen en dos etapas dentro de Docker.

## 2. Configuracion (secretos fuera del repositorio)

```bash
git clone https://github.com/zywoxxx/dsw-p02-monitoreo-huerto.git
cd dsw-p02-monitoreo-huerto
cp docker/.env.example docker/.env
```

Edita `docker/.env`. Es el unico lugar con secretos y **no se versiona** (`.gitignore`). Valores:

| Variable | Que es | Obligatoria |
|---|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | credenciales de la base (crean el rol la primera vez) | con valor de laboratorio por omision; cambialas |
| `POSTGRES_PORT` | puerto al equipo para `psql` y scripts | 5436 |
| `WEB_PORT` | puerto de nginx en el equipo | 80 |
| `JWT_SECRET` | secreto de firma del token, 32 caracteres o mas. Genera uno: `python -c "import secrets; print(secrets.token_urlsafe(48))"` | **si**; compose no arranca la API sin el |
| `CORS_ORIGIN` | origen del cliente si no es nginx | `http://localhost` |
| `MQTT_USER`, `MQTT_PASSWORD`, `MQTT_PORT` | credenciales del broker (el archivo de contrasenas se genera al arrancar) | **si** para el perfil `iot` |
| `IOT_CLAVE` | clave que presentan los dispositivos que publican por HTTP | **si**; compose no arranca la API sin ella |
| `IOT_INTERVALO`, `IOT_ANOMALIAS` | ritmo del simulador y proporcion de datos anomalos | 5, 0.15 |
| `SWAGGER_HABILITADO` | `false` apaga `/swagger-ui.html` y `/v3/api-docs` | `true` en laboratorio |

Los valores de `docker/.env.example` son ficticios y sirven para el laboratorio; en cualquier otro entorno se
reemplazan todos.

## 3. Arrancar

```bash
docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build
docker compose -f docker/docker-compose.yml --profile app --profile iot ps      # los seis deben quedar healthy / running
```

Orden de arranque (lo gobierna `depends_on` con `condition: service_healthy`): `db` -> `api` -> `web`; `mqtt` ->
`simulador`. La API reconecta sola al broker si este arranca despues.

| Contenedor | Imagen | Puerto en el equipo |
|---|---|---|
| `dsw-p02-huerto-db` | `postgres:16` | 5436 |
| `dsw-p02-huerto-api` | `huerto-api:0.6.0` (construida) | ninguno (solo red interna) |
| `dsw-p02-huerto-web` | `huerto-web:0.6.0` (construida: nginx + `ng build`) | 80 |
| `dsw-p02-huerto-mqtt` | `eclipse-mosquitto:2.0` | 1883 |
| `dsw-p02-huerto-simulador` | `huerto-simulador:0.6.0` (construida) | ninguno |

Una base nueva se crea con `sql/01_schema.sql` y `sql/02_seed.sql` (incluyen ya las columnas de P05 y la tabla de P06).
Una base que venga de P04 o P05 necesita las migraciones, que son idempotentes:

```bash
docker exec -i dsw-p02-huerto-db psql -U huerto_app -d huerto_db -v ON_ERROR_STOP=1 < sql/04_p05_atencion_alerta.sql
docker exec -i dsw-p02-huerto-db psql -U huerto_app -d huerto_db -v ON_ERROR_STOP=1 < sql/05_p06_evento_iot.sql
```

## 4. Comprobar

```bash
curl -s http://localhost/api/health            # {"status":"UP","db":"UP","mqtt":"UP",...}
curl -s -I http://localhost/ | grep -i -E 'x-frame|content-security|server'   # cabeceras; sin version de nginx
docker compose -f docker/docker-compose.yml --profile iot logs --tail 5 simulador   # publicando
```

Abre `http://localhost` y entra con un usuario de laboratorio (`observador`, `responsable` o `coordinacion`;
contrasenas en el README, seccion 3.5). En **Dashboard IoT** se ven los dispositivos en linea. Verificacion completa:
`./scripts/verify-module.sh P07` (requiere Java, Maven, Node y Python en el equipo; levanta su propia API en el 8081,
asi que detiene antes la pila Docker con `down` o cambia `WEB_PORT`).

## 5. Operar

```bash
docker compose -f docker/docker-compose.yml --profile app --profile iot logs -f api      # registro de la API
docker compose -f docker/docker-compose.yml --profile app --profile iot stop              # detener sin borrar
docker compose -f docker/docker-compose.yml --profile app --profile iot start
docker compose -f docker/docker-compose.yml --profile app --profile iot down              # quitar contenedores; los volumenes quedan
```

Respaldo de la base (antes de cualquier cambio):

```bash
docker exec dsw-p02-huerto-db pg_dump -U huerto_app -d huerto_db -F c -f /tmp/huerto.dump
docker cp dsw-p02-huerto-db:/tmp/huerto.dump ./huerto-$(date +%Y%m%d).dump
```

## 6. Actualizar y volver atras (rollback)

Cada version del codigo produce imagenes con su etiqueta (`huerto-api:0.6.0`, `huerto-web:0.6.0`,
`huerto-simulador:0.6.0`); las de la version anterior (`0.5.0`) siguen en el equipo si no se borraron.

**Actualizar**: `git pull`, revisar `docker/.env.example` por variables nuevas, respaldar la base, aplicar las
migraciones nuevas de `sql/` (siempre son aditivas e idempotentes), `up -d --build`.

**Volver a la version anterior** (por ejemplo, de 0.6.0 a 0.5.0):

```bash
git checkout 2f3f8a7            # ultimo commit de P05 (etiquetas 0.5.0 en docker-compose.yml)
docker compose -f docker/docker-compose.yml --profile app up -d --build        # reconstruye 0.5.0 desde ese commit
```

Si las imagenes `huerto-api:0.5.0` y `huerto-web:0.5.0` siguen en el equipo, `--no-build` las reutiliza y el cambio
tarda segundos; reconstruir siempre funciona porque el repositorio tiene todo lo necesario. Despues de volver atras,
`git checkout main` deja el codigo en la version actual sin tocar los contenedores.

La base **no** se revierte: las migraciones solo agregan columnas y tablas, y la version anterior las ignora. Si
hiciera falta volver a un estado anterior de los datos, se restaura el respaldo:

```bash
docker cp ./huerto-AAAAMMDD.dump dsw-p02-huerto-db:/tmp/huerto.dump
docker exec dsw-p02-huerto-db pg_restore -U huerto_app -d huerto_db --clean --if-exists /tmp/huerto.dump
```

**Disparadores para volver atras**: `api` no llega a `healthy` en 60 s; `/api/health` responde 503 con la base sana;
el recorrido de `verify-module.sh` falla en el flujo principal; errores 500 en el registro de la API.

## 7. Que no cubre esta guia

Dominio y certificados TLS, respaldos automaticos, varias instancias de la API, observabilidad centralizada.
Todo esta fuera del alcance del laboratorio y se declara en `lista-owasp.md`, seccion 3.
