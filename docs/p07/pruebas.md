# P07 - Reporte de pruebas funcionales: positivas, negativas, extremo a extremo y defectos

Todas las pruebas de este reporte corren con `./scripts/verify-module.sh P07` y dejan su salida en
`evidencia/txt`. Las unitarias son JUnit 5 + MockMvc (backend) y Karma + Jasmine (cliente); las de contrato pegan
a la API en marcha y cuentan filas en PostgreSQL; las de recorrido usan un navegador real (Playwright) contra el
cliente Angular servido con el proxy. Ultima corrida completa: 2026-11-27 (ver `verificacion.md`).

## 1. Las cinco pruebas que pide la consigna

La consigna pide al menos dos positivas, dos negativas y una extremo a extremo. Estas son las que elegimos como
representativas del flujo principal y de los controles de seguridad de P07; el resto del inventario esta en la
seccion 2.

| Id | Tipo | Que se prueba | Donde | Entrada | Resultado esperado | Resultado |
|---|---|---|---|---|---|---|
| P1 | Positiva | Acceso correcto y registro de una lectura valida por el observador | contrato 02 y 12 | `observador` + contrasena; `POST /api/lecturas {sensorId: 2, valor: 25.5}` | 200 con token y rol; 201 con `Location`, `origen = manual`, +1 en `lectura`, sin alerta | VERIFICADO |
| P2 | Positiva | Cambio de estado de una alerta por el responsable | contrato 41 y 47 | `PATCH /api/alertas/{id} {atendida: true}` y luego `false` | 200 con `atendidaPor = RESPONSABLE` e instante; columnas actualizadas en PostgreSQL; al reabrir vuelven a NULL | VERIFICADO |
| N1 | Negativa | Valor fisicamente imposible y valor no numerico | contrato 23 y 17 | `valor: 150` y `valor: "abc"` | 422 `REGLA_DE_NEGOCIO` y 400 `VALIDACION`; la base no cambia | VERIFICADO |
| N2 | Negativa | Autorizacion por rol y limite de intentos de acceso | contrato 27, 39, 40; `revisar_seguridad.sh`; JUnit `SeguridadHttpTest` | COORDINACION registra lectura; OBSERVADOR atiende alerta; 6 accesos fallidos seguidos desde un origen | 403 `ROL_SIN_PERMISO` sin cambios; 403; el sexto intento responde 429 con `Retry-After` y otro origen entra | VERIFICADO |
| E2E | Extremo a extremo | Telemetria del simulador -> broker MQTT -> API -> PostgreSQL -> dashboard en el navegador, con un dato fuera del umbral que genera alerta y el responsable que la atiende en pantalla | verificador (simulador, mensajes del broker) + navegador 22 a 24 (dashboard) + navegador 12 y 13 (atencion) | simulador 11 s con 30 % de anomalias; sesion de RESPONSABLE | mensajes reales en el broker; lecturas `simulado` en la base; tarjetas con estado y alerta; grafica con puntos rojos; bitacora con rechazos; alerta atendida con 200 y reflejada en la base | VERIFICADO |

## 2. Inventario de pruebas automatizadas

| Conjunto | Cuantas | Que cubren | Evidencia |
|---|---|---|---|
| JUnit backend | 58 | reglas de lecturas, anotaciones y telemetria; token (emision, caducidad, firma, secreto corto); limite de intentos; cabeceras de seguridad; controladores con MockMvc (401, 403, 400, 404, 409, 422, 503, 429); ingesta IoT con repositorios simulados | `txt/01_build_api.txt`, `txt/02_pruebas_api_unitarias.txt` |
| Karma cliente | 11 | sesion por rol, sesion caducada, cuerpos y parametros que envia `ApiService` (lecturas, alertas, anotaciones, telemetria), traduccion de errores | `txt/06_pruebas_frontend.txt` |
| Contrato contra la API | 84 | las 18 operaciones de `openapi.yaml` con sus 2xx y 4xx; cada cuerpo validado contra su esquema; conteos en PostgreSQL antes y despues; CORS; springdoc frente al contrato; canal MQTT | `txt/pruebas_api.txt`, `txt/pruebas_api_resultados.txt` |
| Recorrido en navegador | 26 | acceso, captura, alertas, anotaciones, dashboard, roles, token alterado, Swagger; con capturas | `txt/recorrido_angular.txt`, `img/` |
| Lista de seguridad | 46 controles | repositorio (secretos, configuracion, contenedores) y API en marcha (cabeceras, errores, roles, validacion, CORS, 429) | `txt/15_revision_seguridad.txt` |
| Base detenida / broker detenido | 2 guiones | 503 en todas las rutas con PostgreSQL detenido y recuperacion; API en pie con el broker detenido y reconexion | `docs/p05/evidencia/txt/14_base_detenida.txt`, `docs/p06/evidencia/txt/14_broker_detenido.txt` |

Distribucion por tipo en el contrato: 33 casos positivos (2xx) y 51 negativos (4xx). En JUnit, cada clase lleva al
menos una prueba con `DisplayName` "Positiva" y una "Negativa".

## 3. Defectos encontrados y corregidos (todo el proyecto, con enfasis en P06 y P07)

Los numeros remiten a `docs/bitacora.md`. "Encontrado por" dice que prueba lo destapo; ninguno se corrigio
"a ojo".

| # | Defecto | Encontrado por | Correccion | Comprobacion de la correccion |
|---|---|---|---|---|
| 28 | Login sin contrasena respondia 401; el contrato dice 400 | contrato 04 | `AuthController` valida los campos antes de comparar | contrato 04 en verde desde P04 |
| 32 | Con la base detenida, `POST /api/lecturas` daba 500 en lugar de 503 | `prueba_base_detenida.sh` | `ApiExceptionHandler` atiende `TransactionException` | JUnit `baseNoDisponible`; `14_base_detenida.txt` |
| 38 | Condicion de carrera al atender una alerta (dos peticiones podian atender la misma) | revision de codigo | `UPDATE ... WHERE atendida = NOT :atendida`; 0 filas -> 409 | contrato 42 |
| 41 | nginx `unhealthy` en Docker aunque servia (healthcheck a `localhost` -> `::1`) | `docker compose ps` | `listen [::]:80` y chequeo a `127.0.0.1` | pila Docker `healthy` |
| 44 | `IngestaService` con dos constructores: la API no arrancaba; `huerto.mqtt.url` con SpEL en `.properties` | primer arranque de P06 | `@Autowired`; `@ConditionalOnExpression` | arranque con y sin `MQTT_URL` |
| 46 | Caso "duplicado" del contrato no era duplicado; el recorrido contaba la grafica equivocada | `verify-module.sh P06` (primera corrida) | pruebas corregidas | segunda corrida 84/84 y 26/26 |
| 48 | Sin limite de intentos de acceso (H1) | revision OWASP | `LimiteIntentos` + 429 | `SeguridadHttpTest`, `revisar_seguridad.sh` |
| 48 | Sin cabeceras de seguridad en la API (H2) ni en nginx (H3) | revision OWASP | `CabecerasSeguridadFilter`, `nginx.conf` | `SeguridadHttpTest`, `curl -I` |
| 48 | `JWT_SECRET` e `IOT_CLAVE` con valor vacio por omision en compose (H4) | revision OWASP | `:?` en compose | `revisar_seguridad.sh` |
| 49 | La primera corrida de `verify-module.sh P07` no pudo levantar el broker: `docker/.env` venia de antes de P07 y no tenia `JWT_SECRET`, y compose valida todas las variables aunque solo se pida un servicio | `08d_broker_mqtt.txt` | el verificador completa un `.env` viejo con las variables nuevas del ejemplo | segunda corrida en verde |
| 51 | Con la CSP activa, el cliente compilado traia `onload="this.media='all'"` (CSS critico incrustado por el CLI de Angular); la CSP lo bloqueaba y los estilos globales no se aplicaban | recorrido por nginx con Playwright (errores de consola) | `inlineCritical: false` en `angular.json` | recorrido por nginx sin errores (`16_cabeceras_nginx.txt`) |
| 52 | La API en Docker perdia la suscripcion MQTT: `clientId` fijo con sesion persistente (dos instancias se expulsaban) y suscripcion bloqueante dentro del callback de conexion | comprobacion de la pila Docker por nginx (0 de 5 en linea) | `cleanSession=true`, id por instancia, suscripcion en hilo aparte | pila Docker con 5 de 5 en linea (`16_cabeceras_nginx.txt`) |
| 48 | Dos falsos positivos del propio `revisar_seguridad.sh` (comodin de CORS en un comentario; formato de `usuarios.properties`) | primera corrida estatica | el script lee solo lineas de codigo y reconoce `rol:iteraciones:sal:hash` | `15_revision_seguridad.txt` |

## 4. Como repetir

```bash
./scripts/verify-module.sh P07               # todo; unos 9 minutos
mvn -f api-spring/pom.xml test               # solo JUnit
cd frontend-angular && npx ng test --watch=false --browsers=ChromeHeadless    # solo Karma (CHROME_BIN a chrome-headless-shell)
API_URL=http://localhost:8081 python scripts/pruebas_api.py                   # solo el contrato, con la API en marcha
API_URL=http://localhost:8081 ./scripts/revisar_seguridad.sh                  # solo la lista de seguridad
```

## 5. Lo que no se probo

- Carga o concurrencia (varias peticiones simultaneas al cambio de estado): la proteccion existe por construccion,
  sin prueba automatica.
- Pruebas en Linux/macOS; solo Windows 11 con Git Bash.
- Pruebas de penetracion con herramientas externas (ZAP, sqlmap): fuera del alcance y de las restricciones de la EE.
