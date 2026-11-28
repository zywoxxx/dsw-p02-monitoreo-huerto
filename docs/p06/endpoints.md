# P06 - Operaciones nuevas del contrato (0.6.0)

Las 13 operaciones de P05 no cambian (`docs/p05/endpoints.md`). P06 agrega cinco bajo `/api/telemetria`. Los
ejemplos son respuestas reales de `evidencia/txt/pruebas_api.txt`.

| # | Metodo y ruta | Para que | Quien | Exito | Errores |
|---|---|---|---|---|---|
| 14 | `POST /api/telemetria` | Ingesta de un mensaje por HTTP | dispositivo con `X-Clave-Dispositivo` | 201 | 400, 401, 422, 503 |
| 15 | `GET /api/telemetria/estado` | Estado de la fuente: broker, ingesta HTTP, intervalo, plazo sin senal | los 3 roles | 200 | 401 |
| 16 | `GET /api/telemetria/dispositivos` | Estado por dispositivo para las tarjetas | los 3 roles | 200 | 401 |
| 17 | `GET /api/telemetria/eventos` | Bitacora paginada; filtros `dispositivo`, `estado` | los 3 roles | 200 | 400, 401 |
| 18 | `GET /api/telemetria/serie` | Serie temporal de un sensor: `sensorId`, `desde`, `hasta`, `limite` | los 3 roles | 200 | 400, 401 |

## POST /api/telemetria

No usa token de persona. La cabecera `X-Clave-Dispositivo` debe coincidir con `IOT_CLAVE`; si la API no tiene clave
configurada responde 503 `INGESTA_DESHABILITADA`. El cuerpo es `MensajeTelemetria` (los cinco campos como texto).

```json
> POST /api/telemetria   X-Clave-Dispositivo: <clave>
  {"dispositivo": "SEN-A-TEMP-01", "instante": "2026-11-28T03:18:40Z", "variable": "Temperatura ambiente", "unidad": "C", "valor": "38"}
< 201 Created   Location: /api/lecturas/177
  {"id":92,"dispositivo":"SEN-A-TEMP-01","sensorId":2,"lecturaId":177,"transporte":"http","estado":"aceptado","motivo":"alerta ALTA",
   "variable":"Temperatura ambiente","unidad":"C","valorRecibido":"38","instanteDispositivo":"2026-11-28T03:18:40Z","recibidoEn":"...","alerta":"ALTA"}

> POST /api/telemetria   {"dispositivo": "SEN-A-TEMP-01", ..., "valor": "150"}
< 422 Unprocessable Entity
  {"id":93,"dispositivo":"SEN-A-TEMP-01","sensorId":2,"transporte":"http","estado":"rechazado",
   "motivo":"fuera del rango fisico [-10.00, 60.00] C","valorRecibido":"150", ...}
```

| Entrada | Respuesta | Base |
|---|---|---|
| mensaje valido dentro del umbral | 201, `estado: aceptado`, `Location` a la lectura | +1 `lectura` (`origen = simulado`), +1 `evento_iot` |
| valido fuera del umbral | 201, `alerta: ALTA` o `BAJA` | +1 `lectura`, +1 `alerta`, +1 `evento_iot` |
| 150 (fuera del rango fisico), "error", 24.375, instante futuro o de hace > 24 h, dispositivo desconocido, unidad ajena, duplicado | 422, `estado: rechazado`, `motivo` | +1 `evento_iot`; nada mas |
| JSON mal formado | 400 `VALIDACION` | ninguno |
| sin clave, clave incorrecta o token de persona en lugar de clave | 401 `NO_AUTENTICADO` | ninguno |

Por MQTT el tratamiento es el mismo, pero no hay respuesta HTTP: el resultado se ve en la bitacora.

## GET /api/telemetria/estado

```json
{"intervaloSegundos":5,"plazoSinSenalSegundos":15,"ingestaHttp":"HABILITADA","mqtt":"CONECTADO",
 "mqttUrl":"tcp://localhost:1883","mqttMensajes":32,"mqttUltimoMensaje":"2026-11-27T21:18:21-06:00"}
```

`mqtt` es `DESHABILITADO` cuando la API arranca sin `MQTT_URL` y `DESCONECTADO` mientras reintenta.

## GET /api/telemetria/dispositivos

Un `EstadoDispositivo` por sensor. `estado` lo calcula la API: `EN_LINEA` si el ultimo mensaje aceptado tiene menos de
`plazoSinSenalSegundos`; `SIN_SENAL` si tiene mas; `DESCONECTADO` si el ultimo evento del dispositivo es una ultima
voluntad; `SIN_DATOS` si nunca envio; `INACTIVO` si el sensor esta dado de baja. `ultimoValor`, `ultimoInstante` y
`ultimaAlerta` vienen del ultimo mensaje aceptado; `eventosAceptados`, `eventosRechazados` y `alertasPendientes` son
conteos.

```json
[{"sensorId":2,"codigo":"SEN-A-TEMP-01","activo":true,"zona":"Cama A","variable":"Temperatura ambiente","unidad":"C",
  "umbralMinimo":15.00,"umbralMaximo":32.00,"estado":"EN_LINEA","ultimoValor":38,"ultimoInstante":"2026-11-28T03:18:40Z",
  "ultimoEvento":"2026-11-28T03:18:41.2Z","segundosSinSenal":3,"ultimaAlerta":"ALTA","eventosAceptados":9,"eventosRechazados":4,"alertasPendientes":2}, ...]
```

## GET /api/telemetria/eventos

Pagina de `EventoIot` del mas reciente al mas antiguo. `estado` admite `aceptado`, `rechazado` o `desconexion`; otro
valor responde 400. `tamano` de 1 a 100 (20 por omision).

## GET /api/telemetria/serie

Puntos `{lecturaId, instante, valor, origen, alerta?}` del sensor entre `desde` y `hasta` (por omision la ultima
hora), los ultimos `limite` (120 por omision, maximo 500) devueltos en orden cronologico. Incluye lecturas manuales y
simuladas; el cliente las pinta distinto. `limite` fuera de 1..500 o `desde` posterior a `hasta` responden 400; sin
`sensorId`, 400.
