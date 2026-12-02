# P08 - Guion de demostracion: recorrido y recuperacion

Equipo DSW-E01. Dura entre 10 y 15 minutos con la pila en Docker. Todo lo que se muestra se puede repetir con los
comandos de este guion; nada depende de capturas. Usuarios de laboratorio: `observador`, `responsable`,
`coordinacion` (contrasenas en el README, seccion 3.5; son ficticias).

## 0. Antes de empezar (2 min)

```bash
git log --oneline -1                     # el commit congelado de la release (etiqueta v1.0.0)
cp docker/.env.example docker/.env       # solo la primera vez; reemplazar JWT_SECRET, IOT_CLAVE, MQTT_*, POSTGRES_*
docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build
docker compose -f docker/docker-compose.yml --profile app --profile iot ps     # seis contenedores healthy / running
curl -s http://localhost/api/health      # {"status":"UP","db":"UP","mqtt":"UP",...}
```

Que decir: un solo puerto publicado (80, nginx); la API y el simulador no se exponen; sin `docker/.env` la API no
arranca (secretos obligatorios desde P07).

## 1. Recorrido del flujo principal, extremo a extremo (5 min)

| Paso | Que se hace | Que se ve | Donde esta la regla |
|---|---|---|---|
| 1.1 | `http://localhost/acceso`, entrar como `observador` | lecturas con zona, variable, unidad, umbral y procedencia; filtro por procedencia | `LecturasComponent`; `GET /api/sensores`, `GET /api/lecturas` |
| 1.2 | Registrar `SEN-A-TEMP-01` con `25.5` | 201, fila nueva `manual`, sin alerta | `ReglasLectura`, `LecturaService` |
| 1.3 | Registrar `38` | 201 con alerta ALTA en la misma transaccion; aviso en pantalla | `LecturaRepository.insertarAlerta` |
| 1.4 | Registrar `abc`, luego `150`, luego `24.555` | 400 no numerico; 422 fuera del rango fisico; 422 mas de dos decimales; la base no cambia | servidor, nunca el cliente |
| 1.5 | Salir y entrar como `coordinacion`; intentar registrar | el formulario no aparece; por `curl` con su token la API responde 403 | `Permisos`, `UsuarioAutenticado.exigir` |
| 1.6 | Entrar como `responsable`, Alertas, "Marcar atendida" la ALTA de 1.3 | 200 con `atendidaPor` y `atendidaEn`; "Reabrir" la devuelve | `PATCH /api/alertas/{id}`; UPDATE condicional, 409 si se repite |
| 1.7 | Anotaciones: anotar la zona Cama A | 201; el rol sale del token, no del formulario | `AnotacionController` |
| 1.8 | Dashboard IoT | cinco dispositivos en linea, ultimo valor, grafica con umbral, bitacora con rechazos y motivos | `TelemetriaService`; `evento_iot` |

Comprobacion en la base, para que no quede en capturas:

```bash
docker exec -i dsw-p02-huerto-db psql -U huerto_app -d huerto_db < sql/03_consultas_verificacion.sql
```

## 2. La fuente IoT y los datos anomalos (3 min)

```bash
docker compose -f docker/docker-compose.yml --profile iot logs --tail 12 simulador     # publicando; algunas filas "<- simulado: ..."
docker compose -f docker/docker-compose.yml --profile app logs --tail 8 api | grep rechazada
curl -s -X POST http://localhost/api/telemetria -H 'Content-Type: application/json' -H "X-Clave-Dispositivo: $IOT_CLAVE" \
     -d '{"dispositivo":"SEN-A-TEMP-01","instante":"2026-12-02T12:00:00Z","variable":"Temperatura ambiente","unidad":"C","valor":"24.375"}'
# -> 422, motivo "mas de dos decimales"; queda en la bitacora del dashboard como rechazado
```

Que decir: lo anomalo no se corrige ni se descarta, se registra con motivo; el nombre del tema MQTT manda sobre el
cuerpo; un reenvio QoS 1 se detecta como duplicado; todo lo simulado se guarda como `simulado` (riesgo de F02).

## 3. Recuperacion (3 min)

**3.1 Base de datos detenida.** La API no se cae ni devuelve 500:

```bash
docker stop dsw-p02-huerto-db
curl -s -i http://localhost/api/health | head -1            # HTTP/1.1 503
curl -s -o /dev/null -w '%{http_code}\n' -X POST http://localhost/api/lecturas -H 'Content-Type: application/json' -d '{"sensorId":1,"valor":25.5}'   # 503 (no 500)
docker start dsw-p02-huerto-db
curl -s http://localhost/api/health                          # 200 en menos de 30 s, sin reiniciar la API
```

**3.2 Broker caido.** El sistema sigue sirviendo y reconecta solo:

```bash
docker stop dsw-p02-huerto-mqtt      # /api/health -> "mqtt":"DOWN"; el dashboard marca la fuente DESCONECTADO y los dispositivos SIN_SENAL
docker start dsw-p02-huerto-mqtt     # en ~10 s "mqtt":"UP" y los dispositivos vuelven a EN_LINEA
```

**3.3 Volver a la version anterior (rollback).** Codigo atras, datos intactos:

```bash
docker exec dsw-p02-huerto-db pg_dump -U huerto_app -d huerto_db -F c -f /tmp/huerto.dump   # respaldo antes de tocar nada
git checkout 2f3f8a7 && docker compose -f docker/docker-compose.yml --profile app up -d --build   # 0.5.0 sobre el mismo esquema
git checkout main                                                                                # y de regreso
```

Que decir: las migraciones son aditivas e idempotentes, por eso la version anterior corre sobre el esquema nuevo; si
hubiera que revertir datos, se restaura el respaldo con `pg_restore`. Los disparadores de rollback estan en
`docs/p07/despliegue.md`, seccion 6.

## 4. Verificacion y evidencia (2 min)

```bash
./scripts/verify-module.sh ALL          # 30 a 45 min: M02 (historial), M03, M05, P07, pila Docker y recuperacion
cat docs/p08/evidencia/txt/13_resumen.txt
./scripts/cleanup.sh
```

Que decir: la evidencia la produce el verificador y se anonimiza antes de versionarse; los resultados se declaran
por separado como VERIFICADO, NO_VERIFICADO o PENDIENTE (`docs/p08/evidencia/INDICE.md`).

## 5. Preguntas que conviene tener preparadas

- Por que no se redondea 24.555: porque la regla del huerto es rechazar, y corregir en silencio esconde el problema del dispositivo (D22).
- Por que el token no se revoca: diseno sin estado elegido en P04; caducidad de 30 minutos; se declara.
- Por que una tabla `evento_iot` y no solo lecturas: lo rechazado no es una lectura; sin bitacora no se pueden mostrar datos anomalos ni desconexiones (D20).
- Por que la ingesta HTTP usa una clave de dispositivo y no el token: un dispositivo no es una persona; comparar en tiempo constante.
- Por que las migraciones no se revierten: son aditivas; revertir destruiria datos por un problema de codigo; se restaura el respaldo.
- Que no esta verificado: TLS, Dependency-Check, concurrencia, Linux, reproduccion por otro integrante, confirmacion de F02.
