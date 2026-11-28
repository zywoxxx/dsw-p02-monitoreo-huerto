# P06 - Web 4.0: fuente IoT simulada, ingesta, persistencia y dashboard

Equipo DSW-E01. Commit de partida: `b74d5d5` (cierre de P05 con la pila en Docker). El proyecto sigue siendo el PR09
y lo que se agrega en P06 es justo lo que la ficha dejaba para Web 4.0 (RF09): una fuente IoT **simulada** que
publica lecturas periodicas etiquetadas como `simulado`, con dispositivo, instante, variable, unidad y valor. No hay
hardware ni servicios externos; todo corre en el equipo o en la red Docker del proyecto.

## 1. Que se agrego

![Flujo IoT](diagramas/01_flujo_iot.png)

| Pieza | Que es | Donde |
|---|---|---|
| Simulador | Script Python con `paho-mqtt`: una ronda por dispositivo cada N segundos, paseo aleatorio alrededor de un valor tipico y, con probabilidad configurable, datos anomalos (fuera de umbral, fuera de rango fisico, tres decimales, instante futuro, dispositivo desconocido, texto en vez de numero). Publica por MQTT o, con `--modo http`, hace POST a la API. | `scripts/simulador_iot.py`; contenedor `simulador` (perfil `iot`) |
| Broker MQTT | Mosquitto 2 en Docker, sin acceso anonimo; usuario y contrasena de `docker/.env`; el archivo de contrasenas se genera al arrancar, asi que el repositorio no guarda ni la contrasena ni su hash. | `docker/mosquitto/`, servicio `mqtt` (perfil `iot`) |
| Recepcion en la API | `MqttSuscriptor` (cliente Paho) suscrito a `huerto/telemetria/+` y `huerto/estado/+`; reconecta solo. `POST /api/telemetria` para dispositivos que no hablan MQTT, con clave propia en la cabecera `X-Clave-Dispositivo`. | `api-spring/.../telemetria/` |
| Tratamiento | `IngestaService`: la misma cadena de comprobaciones venga por donde venga; cada mensaje deja un renglon en la bitacora `evento_iot`, aceptado o rechazado con su motivo. Las lecturas aceptadas van a `lectura` con `origen = 'simulado'` y la alerta a `alerta` con las reglas de siempre. | `IngestaService`, `ReglasTelemetria` |
| Consultas del dashboard | `GET /api/telemetria/estado`, `/dispositivos`, `/eventos`, `/serie`. | `TelemetriaController`, `TelemetriaService`, `TelemetriaRepository` |
| Dashboard | Ruta `/dashboard` en Angular: estado de la fuente, una tarjeta por dispositivo con su ultimo valor y estado, grafica de la serie temporal con el umbral, bitacora con filtros (aceptados, rechazados, desconexiones). Se refresca cada 5 s. | `frontend-angular/src/app/dashboard/` |
| Base | Tabla `evento_iot` nueva (migracion `sql/05`, no destructiva). `lectura` y `alerta` no cambian. | `sql/05_p06_evento_iot.sql` |
| Contrato | `openapi.yaml` 0.6.0: 18 operaciones, 24 esquemas; `MensajeTelemetria` es el mismo esquema que viaja por MQTT. | `docs/p04/openapi.yaml` |

## 2. Esquema de telemetria

Es un JSON de cinco campos, el mismo por MQTT (tema `huerto/telemetria/<dispositivo>`) y por HTTP:

```json
{ "dispositivo": "SEN-A-TEMP-01", "instante": "2026-11-20T11:59:50Z",
  "variable": "Temperatura ambiente", "unidad": "C", "valor": "24.37" }
```

- `dispositivo` es el `codigo` de la tabla `sensor`: el registro de dispositivos ya existia desde P02 y no hizo
  falta otra tabla. Por MQTT, el nombre del tema manda sobre el cuerpo: un dispositivo no puede publicar a nombre de
  otro aunque lo escriba en el JSON.
- `instante` es el reloj del dispositivo (ISO-8601, UTC). Se guarda en `lectura.registrado_en`; el instante en que la
  API lo recibio queda en `evento_iot.recibido_en`. Las dos cosas se ven en el dashboard.
- `valor` viaja como texto para que la API decida: "24.375" se rechaza por tener tres decimales en lugar de
  redondearse en silencio, igual que en la captura manual de P02 a P05.

## 3. Tratamiento: frecuencia, datos anomalos, desconexion y seguridad

![Tratamiento](diagramas/02_tratamiento.png)

**Frecuencia.** El simulador publica una ronda (un mensaje por dispositivo) cada `IOT_INTERVALO` segundos, 5 por
omision. La API conoce ese intervalo y marca un dispositivo como `SIN_SENAL` cuando pasan mas de `tolerancia x
intervalo` segundos (3 x 5 = 15) sin un mensaje suyo. El dashboard consulta a la API cada 5 segundos. Con esos
numeros, una caida se ve en pantalla en menos de 20 segundos.

**Datos anomalos.** La consigna pide documentarlos; nosotros ademas los conservamos. Un mensaje que no pasa la
validacion no se descarta: queda en `evento_iot` con `estado = 'rechazado'`, el valor tal como llego y el motivo.
Los motivos posibles son: campo ausente, valor no numerico o con mas de dos decimales, instante que no es ISO-8601,
instante mas de 5 minutos en el futuro (reloj mal puesto), instante de hace mas de 24 horas (ya no es telemetria en
vivo), dispositivo no registrado, sensor inactivo, variable o unidad que no son las del sensor, duplicado (mismo
dispositivo e instante que uno ya aceptado, que es lo que pasa con un reenvio QoS 1) y valor fuera del rango fisico
de la variable. Un valor fuera del **umbral operativo** no es anomalo: es una lectura valida que genera alerta, como
desde P02.

**Desconexion.** Hay tres casos y los tres quedan registrados: (1) el dispositivo se corta sin despedirse: cada
cliente del simulador deja en el broker una *ultima voluntad* (`huerto/estado/<dispositivo>`) que Mosquitto publica
cuando pierde la conexion; la API la recibe y el dashboard muestra `DESCONECTADO`; (2) el dispositivo deja de enviar
sin que el broker lo note: la API lo detecta por tiempo y lo marca `SIN_SENAL`; (3) el broker se cae o no estaba al
arrancar: la API sigue sirviendo todo lo demas, reconecta sola y registra el hueco como evento del sistema.

**Seguridad.** El broker no admite conexiones anonimas (el verificador lo comprueba intentando publicar sin
credenciales). La ingesta por HTTP no acepta el token de una persona: exige una clave de dispositivo distinta
(`IOT_CLAVE`), comparada en tiempo constante, y si la clave no esta configurada la ruta queda cerrada. El tema MQTT
manda sobre el cuerpo. Los mensajes de mas de 2 KB se descartan y se anotan. Todo el SQL es parametrizado. Y la
procedencia `simulado` se guarda en la base y se muestra en todas las pantallas: ese era el riesgo principal que
declaramos en F02 (presentar simulacion como medicion real).

## 4. Decisiones y alternativas

Siguen la numeracion de P04 y P05 (D1 a D17).

| # | Decision | Alternativas que revisamos | Por que elegimos esta |
|---|---|---|---|
| D18 | **MQTT con broker local** como canal principal, mas ingesta HTTP | Solo HTTP (el simulador hace POST); lectura periodica desde el cliente; WebSocket | MQTT es el protocolo que usan los dispositivos IoT de verdad y es lo que el modulo M05 pide entender: publicacion/suscripcion, QoS y ultima voluntad. Con un broker local no hay infraestructura de terceros. Dejamos tambien el POST porque un dispositivo sencillo puede no hablar MQTT y porque permite probar la validacion con `curl`; la validacion es la misma. La "lectura periodica" la hace el dashboard, no la fuente. |
| D19 | **Cliente MQTT dentro de la API** (Paho) en lugar de un servicio aparte | Un "puente" independiente que consuma MQTT y llame a la API por HTTP; Spring Integration MQTT | El puente obliga a un cuarto proceso y a que la API le de una credencial; Spring Integration agrega una abstraccion grande para un solo tema. Paho son 100 lineas que se leen completas, reconecta solo y la API sigue funcionando sin broker (`MQTT_URL` vacio). |
| D19b | **Sesion MQTT limpia e identificador por instancia** | Sesion persistente (`cleanSession=false`) con id fijo para no perder mensajes mientras la API esta caida | Con sesion persistente y el mismo id, dos instancias (la de Docker y una local de pruebas) se expulsaban entre si y la suscripcion quedaba colgada (bitacora 52). Con sesion limpia, lo publicado durante una caida de la API se pierde, pero el dashboard lo muestra como `SIN_SENAL` y la fuente sigue publicando; es el comportamiento honesto para un laboratorio. |
| D20 | **Tabla `evento_iot`** aparte de `lectura` | Guardar solo las lecturas aceptadas; una columna `rechazado` en `lectura` | Las lecturas aceptadas van a `lectura` porque son lecturas; lo rechazado no es una lectura y no debe mezclarse con el historial ni con las alertas. La bitacora permite mostrar los datos anomalos y las desconexiones, que es lo que pide la consigna. Es una tabla mas que las siete del acta de P02; lo declaramos como extension de Web 4.0, igual que el acta ya anunciaba `sensor` como futura fuente IoT. |
| D21 | **El dispositivo es `sensor.codigo`** | Tabla `dispositivo` nueva con su clave propia | `sensor` ya tenia codigo, zona, variable y estado activo; duplicarlo en otra tabla era repetir datos. La identidad del dispositivo la da el tema MQTT o la clave de ingesta, no el cuerpo. |
| D22 | **Rechazar en lugar de corregir** los datos anomalos | Redondear decimales, recortar al rango, ajustar el reloj | Corregir en silencio esconde el problema del dispositivo. Rechazar con motivo y mostrarlo deja ver que sensor falla y como. Es la misma regla que aplicamos a la captura manual desde P02. |
| D23 | **Duplicado por (dispositivo, instante)** | Aceptar repetidos; identificador de mensaje | Con QoS 1 el broker puede reenviar; sin control habria lecturas dobles y alertas dobles. El par dispositivo-instante ya viene en el mensaje y basta para la frecuencia que manejamos. |
| D24 | **Dashboard por consulta periodica** (cada 5 s) y no por WebSocket | WebSocket/SSE desde la API; MQTT sobre WebSocket directo al navegador | Con 5 dispositivos y un dato cada 5 s, consultar cada 5 s es suficiente y usa el mismo token y los mismos endpoints que el resto del cliente. Conectar el navegador al broker implicaria darle credenciales del broker, que no queremos en el cliente. |
| D25 | **Grafica SVG propia** en lugar de una libreria | Chart.js, ng2-charts | Una linea con puntos y dos lineas de umbral son 60 lineas de plantilla; una libreria agrega 200 KB al cliente y una dependencia mas que mantener. Si la grafica creciera (varias series, zoom) cambiariamos. |

## 5. Despliegue

Con todo en Docker: `docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build` levanta
PostgreSQL, la API, nginx con el cliente, el broker y el simulador (seis contenedores). Para desarrollo basta
`--profile iot up -d mqtt` y correr la API y el simulador en el equipo con `MQTT_URL=tcp://localhost:1883`.

Variables nuevas (todas con valor de laboratorio en `docker/.env.example`): `MQTT_URL`, `MQTT_USER`,
`MQTT_PASSWORD`, `MQTT_PORT`, `IOT_CLAVE`, `IOT_INTERVALO`, `IOT_ANOMALIAS`. Sin `MQTT_URL` la API no intenta
conectar; sin `IOT_CLAVE` la ingesta HTTP queda deshabilitada (503). Los comandos completos estan en el README,
seccion 10.

## 6. Que queda fuera

Alta de dispositivos desde la interfaz (siguen viniendo de `sql/02_seed.sql`), mas de una fuente, TLS en el broker
(todo es `localhost`), retencion o borrado automatico de la bitacora, y cualquier accion automatica sobre el huerto
(riego) que la ficha excluye.
