# P06 - Modelo de datos: la bitacora IoT y el historial temporal

El modelo de siete tablas de P02 a P05 no cambia. P06 agrega una tabla de bitacora y usa por primera vez la columna
`lectura.origen = 'simulado'` que existia desde P02 justo para esto.

## 1. Tabla nueva: `evento_iot`

| Columna | Tipo | Para que |
|---|---|---|
| `id` | `BIGINT IDENTITY` | clave |
| `dispositivo` | `VARCHAR(40) NOT NULL` | codigo que envio el mensaje, aunque no exista como sensor |
| `sensor_id` | `BIGINT` FK a `sensor`, `ON DELETE SET NULL` | sensor resuelto por el codigo; `NULL` si el dispositivo no esta registrado |
| `lectura_id` | `BIGINT` FK a `lectura`, `ON DELETE SET NULL` | solo si el evento se acepto |
| `transporte` | `VARCHAR(10)`, `CHECK IN ('mqtt','http','sistema')` | por donde llego; `sistema` para los eventos de la propia API (broker caido) |
| `estado` | `VARCHAR(12)`, `CHECK IN ('aceptado','rechazado','desconexion')` | resultado del tratamiento |
| `motivo` | `VARCHAR(200)` | por que se rechazo, o "alerta ALTA" si la lectura aceptada genero alerta |
| `variable`, `unidad` | `VARCHAR` | lo que declaro el mensaje (para ver el error aunque no coincida con el sensor) |
| `valor_recibido` | `VARCHAR(40)` | el valor tal cual llego, aunque no sea numerico |
| `instante_dispositivo` | `TIMESTAMPTZ` | reloj del dispositivo |
| `recibido_en` | `TIMESTAMPTZ NOT NULL DEFAULT now()` | reloj del servidor |

Indices: `(dispositivo, recibido_en DESC)` para el estado por dispositivo y `(estado, recibido_en DESC)` para la
bitacora filtrada.

Por que `valor_recibido` es texto y no `NUMERIC`: el objetivo de la bitacora es conservar el dato anomalo como
llego ("error", "24.375"); si fuera numerico, justamente los casos que interesan no cabrian.

## 2. Lo que no cambia y como se usa

| Tabla | Uso en P06 |
|---|---|
| `sensor` | registro de dispositivos: `codigo` identifica al dispositivo; `activo` decide si se le acepta telemetria |
| `variable` | rango fisico `[valor_minimo, valor_maximo]` contra el que se rechaza; nombre y unidad que el mensaje debe repetir |
| `umbral` | umbral operativo: fuera de el, la lectura se acepta y genera alerta |
| `lectura` | cada mensaje aceptado es una fila con `origen = 'simulado'`, `registrado_en = instante del dispositivo` y `observacion = '[iot] <transporte> <dispositivo>'` |
| `alerta` | igual que para la captura manual; el responsable la atiende o reabre desde P05 |

## 3. Migracion

`sql/05_p06_evento_iot.sql` crea la tabla y los indices con `IF NOT EXISTS`; se puede ejecutar varias veces y no
toca ninguna fila existente. `01_schema.sql` la incluye para instalaciones limpias. `verify-module.sh P06` la aplica
dos veces seguidas y comprueba la tabla en `information_schema` (`evidencia/txt/08c_migracion_p06.txt`).

## 4. Consultas temporales del dashboard

| Consulta | SQL (resumen) | Endpoint |
|---|---|---|
| Estado por dispositivo | `sensor` con dos `LEFT JOIN LATERAL` a `evento_iot`: el ultimo aceptado (valor e instante) y el ultimo de cualquier tipo (para saber si avisó desconexion); subconsultas de conteo de aceptados, rechazados y alertas pendientes | `GET /api/telemetria/dispositivos` |
| Bitacora | `evento_iot LEFT JOIN alerta` por `lectura_id`, filtros opcionales por dispositivo y estado, `ORDER BY recibido_en DESC, id DESC` con `LIMIT/OFFSET` | `GET /api/telemetria/eventos` |
| Serie temporal | `lectura LEFT JOIN alerta` de un sensor entre `desde` y `hasta` (una hora por omision), los ultimos N por instante y devueltos en orden cronologico | `GET /api/telemetria/serie` |

El estado `EN_LINEA` / `SIN_SENAL` no se guarda: se calcula al consultar con `now() - recibido_en` del ultimo evento
contra el plazo configurado. Asi no hay un proceso que tenga que "marcar" dispositivos y el dato nunca queda viejo.

## 5. Limpieza

`sql/99_cleanup.sql` borra toda la bitacora `evento_iot` y las lecturas simuladas que creo la fuente (observacion
`[iot]%`) con sus alertas. Las dos lecturas simuladas de la semilla, que no tienen esa observacion, se conservan.

## 6. Comprobacion

`sql/03_consultas_verificacion.sql` tiene ahora la seccion (g): ultimos eventos y resumen por dispositivo y estado.
El verificador la ejecuta antes y despues (`08_postgres_antes.txt`, `12_postgres_despues.txt`).
