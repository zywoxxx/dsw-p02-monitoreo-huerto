# P06 - Verificacion, fallos encontrados, limitaciones y pendientes

Verificacion completa el 2026-11-27 en el equipo de desarrollo: Windows 11, Java 11.0.32, Maven 3.9.9, Node 18.20.8,
PostgreSQL 16.15 y Mosquitto 2.0 en Docker, Python 3.11 con paho-mqtt 2.2. Commit de partida: `b74d5d5` (cierre de
P05). La evidencia de `evidencia/txt` e `evidencia/img` es de la corrida final (21:19, hora local).

Declaracion de fechas: P06 cerro en Eminus el 2026-11-20 y este trabajo se termino el 2026-11-27, asi que la entrega
entra por la via de recuperacion que fija la politica del curso. No se altero ninguna fecha ni evidencia para
aparentar otra cosa.

## Como se verifico

```bash
./scripts/verify-module.sh P06        # todo lo de la tabla 1; levanta el broker y corre el simulador
./scripts/cleanup.sh                  # retira la bitacora, las lecturas simuladas de la fuente y los datos de prueba
```

La guia pide `./scripts/verify-module.sh M05`; en este repositorio `M05` ya era la verificacion de P05, por eso el
modulo de P06 se llama `P06` (hace todo lo de `M05` y ademas lo de la fuente IoT).

## 1. Resultado de `verify-module.sh P06` (22 pasos, 0 fallos)

| # | Paso | Resultado | Evidencia |
|---|---|---|---|
| 1 | Java 11 y Node 18 disponibles | VERIFICADO | `txt/00_versiones.txt` |
| 2 | `api-spring` compila; **54 pruebas** JUnit en verde (37 de P04-P05 + 17 de P06: reglas de telemetria, ingesta, controlador) | VERIFICADO | `txt/01_build_api.txt`, `txt/02_pruebas_api_unitarias.txt` |
| 3 | El jar contiene `TelemetriaController` y `MqttSuscriptor` ademas de lo anterior | VERIFICADO | `txt/03_jar_contenido.txt` |
| 4 | `application.properties` sin credenciales escritas | VERIFICADO | salida del script |
| 5 | `frontend-angular` compila con el dashboard | VERIFICADO | `txt/05_build_frontend.txt` |
| 6 | Pruebas del cliente: **11 de 11** (9 + 2 de P06) | VERIFICADO | `txt/06_pruebas_frontend.txt` |
| 7 | `openapi.yaml` 0.6.0 valido: 18 operaciones, 24 esquemas | VERIFICADO | `txt/07_openapi_validacion.txt` |
| 8 | PostgreSQL responde; modelo presente | VERIFICADO | `txt/08_postgres_antes.txt` |
| 9 | Migracion de P05 aplicada (idempotente) | VERIFICADO | `txt/08b_migracion_p05.txt` |
| 10 | Migracion de P06 aplicada **dos veces seguidas** sin error; `evento_iot` existe | VERIFICADO | `txt/08c_migracion_p06.txt` |
| 11 | Mosquitto en marcha con autenticacion; una publicacion anonima es rechazada | VERIFICADO | `txt/08d_broker_mqtt.txt` |
| 12 | La API arranca conectada al broker; `/api/health` 200 con `mqtt: UP` | VERIFICADO | `txt/09_api_arranque.txt`, `txt/10_health.txt` |
| 13 | Simulador por MQTT 11 s con 30 % de anomalias; segunda corrida con corte brusco a los 3 s | VERIFICADO | `txt/10c_simulador.txt` |
| 14 | **32 mensajes reales** capturados en el broker con `mosquitto_sub` y **1 aviso de ultima voluntad** | VERIFICADO | `txt/10b_mensajes_mqtt.txt` |
| 15 | Contrato contra la API en marcha: **84 de 84** casos (64 de P04-P05 + 20 de telemetria) | VERIFICADO | `txt/pruebas_api.txt`, `txt/pruebas_api_resultados.txt` |
| 16 | Recorrido en navegador: **26 de 26** casos, incluido el dashboard | VERIFICADO | `txt/recorrido_angular.txt`, `img/01` a `img/25` |
| 17 | Las lecturas simuladas y la bitacora existen en PostgreSQL | VERIFICADO | `txt/12_postgres_despues.txt` |
| 18 | La API se detiene y libera el puerto | VERIFICADO | `txt/13_resumen.txt` |

Los 20 casos de telemetria del contrato (65 a 84): estado de la fuente; 401 sin token y sin clave de dispositivo
(ni con token de persona); telemetria valida (201, `origen = 'simulado'` comprobado en la base); fuera del umbral
(201 + alerta ALTA); ocho datos anomalos rechazados con 422 y motivo (150 °C, "error", tres decimales, instante
futuro, instante de hace dos dias, dispositivo desconocido, unidad ajena, duplicado), cada uno sin lectura y con un
renglon nuevo en la bitacora; JSON roto (400); estado por dispositivo (EN_LINEA, ultimo valor 38 con alerta);
bitacora de rechazos; estado desconocido (400); serie temporal ordenada con la lectura IoT; parametros invalidos de
la serie (400); y el canal MQTT (mensajes aceptados y rechazados del simulador y la desconexion por ultima voluntad).

## 2. Lo que no cabe en un script y se comprobo a mano (2026-11-27)

| Caso | Resultado |
|---|---|
| Dashboard en el navegador con el simulador en marcha: tarjetas `en linea`, valores cambiando cada 5 s, grafica avanzando | VERIFICADO (captura `img/21_dashboard.png` de la corrida; ademas revisado a ojo) |
| Al detener el simulador, las cinco tarjetas pasan a `sin senal (N s)` en menos de 20 s | VERIFICADO a mano (es lo que muestra `img/21`: la corrida del verificador detiene el simulador antes del recorrido) |
| Broker detenido con la API en marcha: `/api/health` sigue 200 con `mqtt: DOWN`, `/api/telemetria/estado` dice `DESCONECTADO`, `GET /api/sensores` responde 200, queda el evento `desconexion` de `broker` (transporte `sistema`); al volver el broker, `mqtt: UP` a los 10 s y resuscripcion en el registro | VERIFICADO con `docker stop/start dsw-p02-huerto-mqtt` y una API aparte en el 8091 (`txt/14_broker_detenido.txt`) |
| Ingesta HTTP con `curl` (201, 422, 401) | VERIFICADO; mismos casos automatizados en el contrato |

## 3. Fallos que encontramos al probar

| Fallo | Como aparecio | Correccion |
|---|---|---|
| `IngestaService` tenia dos constructores (uno con reloj para pruebas) y Spring no sabia cual usar; la API no arrancaba | primer arranque con la telemetria | `@Autowired` en el constructor publico, igual que en `TokenService` |
| La propiedad `huerto.mqtt.url=${MQTT_URL:#{null}}` no deja vacia la propiedad (SpEL no se evalua en `.properties`) y el suscriptor se habria creado sin broker | revision de codigo antes de probar | `@ConditionalOnExpression` sobre la cadena vacia |
| Primera corrida del verificador: el caso "duplicado" del contrato no era un duplicado (volvia a pedir la hora y el instante cambiaba) y por eso el ultimo valor del dispositivo no era 38 | `pruebas_api_resultados.txt`, casos 76 y 78 | El caso reutiliza exactamente el mensaje aceptado antes |
| Primera corrida: el recorrido contaba los puntos de la grafica del dispositivo anterior, no del elegido | caso 23 del navegador | Se espera a que el encabezado muestre el sensor elegido y a que aparezca el punto con alerta |
| El `HEALTHCHECK` de nginx y el `listen [::]:80` de P05 siguen vigentes | - | sin cambio |

Ninguno de los cuatro primeros estaba en el producto final: los dos primeros se corrigieron antes de la primera
corrida completa y los otros dos eran defectos de las pruebas, no de la aplicacion.

## 4. Lo que no esta verificado o queda pendiente

| Asunto | Estado | Nota |
|---|---|---|
| Fuente con hardware real o con un broker remoto | NO APLICA | La consigna admite fuente simulada; no hay infraestructura de terceros |
| MQTT con TLS y con listas de control de acceso por tema | NO_VERIFICADO | El broker es local y solo lo usan la API y el simulador; queda como mejora |
| Varias instancias de la API suscritas al mismo broker | NO_VERIFICADO | Con `cleanSession=false` y el mismo `clientId` solo una recibiria; no es el caso del laboratorio |
| Retencion de la bitacora (`evento_iot` crece sin limite) | PENDIENTE | `cleanup.sh` la vacia; en un despliegue real haria falta una politica de retencion |
| Reproduccion por otro integrante en una maquina limpia | PENDIENTE | |
| Confirmacion del facilitador en F02 | PENDIENTE | Sigue sin registrarse |

## 5. Limitaciones conocidas

- El dashboard consulta cada 5 s; con muchos mas dispositivos o lectores habria que pasar a eventos del servidor.
- La deteccion de `SIN_SENAL` depende del reloj del servidor y del intervalo configurado; si se cambia
  `IOT_INTERVALO` en el simulador pero no en la API, los estados se desfasan.
- El duplicado se detecta por (dispositivo, instante) con resolucion de un segundo: dos lecturas legitimas del mismo
  sensor en el mismo segundo se tomarian por repetidas. Con un dato cada 5 s no ocurre.
- La ultima voluntad la deja un cliente MQTT auxiliar por dispositivo dentro del simulador; un dispositivo real la
  registraria el mismo.

## 6. Diferencias entre la consigna y lo entregado

- "Dashboard que reciba o simule datos IoT mediante API REST, MQTT o lectura periodica": el dashboard **consulta**
  la API periodicamente; quien recibe MQTT es la API. Lo entendemos como lo correcto: el navegador no debe tener
  credenciales del broker.
- "Una sola fuente": el simulador es un solo programa aunque represente cinco dispositivos (los cinco sensores de la
  semilla). Con `--dispositivos` se puede reducir a uno.
- Se entregan dos transportes (MQTT y HTTP) con la misma validacion; el principal y el que ejercita el verificador
  es MQTT.

## 7. Contribuciones del equipo en P06

P06 es de equipo. Las contribuciones de cada integrante las registra quien las hizo; no se inventan. Los commits de
P06 en este repositorio estan a nombre de la cuenta que hizo la integracion (`zywoxxx`).
