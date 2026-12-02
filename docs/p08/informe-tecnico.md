# P08 - Informe tecnico del PR09 Monitoreo de huerto o ambiente (release 1.0.0)

Equipo DSW-E01 (Desarrollo de Sistemas Web, DSW-19559, Universidad Veracruzana, region Orizaba-Cordoba).
Cierre del proyecto integrador: 2026-12-02. Repositorio: `github.com/zywoxxx/dsw-p02-monitoreo-huerto`,
etiqueta `v1.0.0`. Este informe resume lo que se construyo entre P02 y P07 y como se verifico al cierre; el detalle
de cada incremento esta en `docs/p03` a `docs/p07`, y el informe no agrega nada que no este en el repositorio.

Estados usados en todo el documento: **VERIFICADO** (se ejecuto y hay evidencia en `docs/p08/evidencia/`),
**NO_VERIFICADO** (existe pero no se probo), **PENDIENTE** (planeado o a cargo de otra persona), **DECLARADO**
(riesgo o limite conocido que no se corrige, con motivo).

## 1. Alcance

**Problema (ficha PR09, C11).** Las observaciones ambientales de un huerto escolar no se conservan con contexto
(instante, unidad, procedencia) ni permiten reconocer tendencias y alertas basicas.

**Lo que se entrego.** Un sistema web que registra lecturas de sensores (temperatura, humedad, luz) con su instante,
unidad y procedencia, avisa cuando una lectura sale del umbral operativo, permite anotaciones por rol y recibe
telemetria de una fuente IoT simulada por MQTT. Tres roles funcionales: observador (captura y anota), responsable
(atiende alertas y anota) y coordinacion (consulta y anota). Todos los datos son ficticios.

**Alcance aprobado y cambios.** El alcance es el del acta (`docs/acta-proyecto.md`) y de la seleccion F02
(`docs/F02-seleccion-proyecto.md`). No se agrego ningun requisito. Hubo dos extensiones justificadas en su momento y
declaradas en el foro del equipo: la entidad `sensor` desde P02 (la ficha exige identificar el dispositivo) y la tabla
`evento_iot` en P06 (bitacora de la fuente IoT, necesaria para mostrar datos anomalos y desconexiones). Fuera del
alcance, como fijaba la ficha: riego automatico real, recomendaciones agronomicas, hardware, alta de zonas y sensores
desde la interfaz.

**Lo que sigue pendiente de confirmacion.** La respuesta del facilitador en F02 no esta registrada en el repositorio.
No se afirma que este confirmada.

## 2. Arquitectura

![Arquitectura final](diagramas/01_arquitectura_final.png)

| Pieza | Tecnologia | Responsabilidad | Desde |
|---|---|---|---|
| Cliente | Angular 16.2 (NgModule), servido por nginx | acceso, lecturas con filtros y paginacion, alertas con cambio de estado, anotaciones, dashboard IoT; no contiene reglas | P04, P05, P06 |
| API | Spring Boot 2.7.18 sobre Java 11, Spring JDBC | 18 operaciones del contrato OpenAPI 0.6.0; token HS256 propio; roles en el servidor; reglas del huerto; ingesta MQTT y HTTP | P04 a P07 |
| Base | PostgreSQL 16 | 8 tablas con CHECK, FK y UNIQUE; migraciones aditivas e idempotentes | P02 (7 tablas), P05 (columnas), P06 (`evento_iot`) |
| Broker | Mosquitto 2 | MQTT con usuario y contrasena, ultima voluntad, limite por mensaje | P06 |
| Simulador | Python 3.12 + paho-mqtt | fuente IoT simulada: 5 dispositivos, ritmo e indice de anomalias configurables | P06 |
| Entrada | nginx | unico puerto publicado (80), proxy a la API, cabeceras de seguridad y CSP | P05 (Docker), P07 (endurecido) |
| Historial | Tomcat 9 con `web1.war` (JSP) y `web2.war` (JSF + PrimeFaces) | Web 1.0 y 2.0 del mismo flujo sobre la misma base; se reconstruyen con el verificador | P02, P03 |

![Evolucion](diagramas/02_evolucion.png)

Las decisiones de diseno estan numeradas en los documentos de arquitectura de cada incremento (D01 a D25). Las que
sostienen el resultado final:

| Decision | Alternativa descartada | Por que | Donde |
|---|---|---|---|
| Contrato OpenAPI antes del codigo (D-P04) | escribir la API y documentar despues | el cliente y la API se construyeron contra el mismo contrato; las pruebas validan cada respuesta contra el esquema | `docs/p04/openapi.yaml`, `scripts/pruebas_api.py` |
| Reglas del huerto en el servidor y en la base, nunca en el cliente | validar en Angular | el cliente solo ayuda; el servidor rechaza 24.555, 150 C, sensor inactivo; la base tiene CHECK y FK por si algo se salta la API | `ReglasLectura`, `sql/01_schema.sql` |
| Token HS256 propio, sin Spring Security (D-P04) | Spring Security + JWT | una clase de 120 lineas que se lee completa frente a una cadena de filtros dificil de explicar; sin estado, caducidad de 30 min; se declara que no hay revocacion | `TokenService`, `TokenFilter` |
| Rechazar datos anomalos en vez de corregirlos (D22) | redondear, recortar al rango | corregir en silencio esconde el problema del dispositivo; cada rechazo queda con motivo en `evento_iot` | `IngestaService`, `ReglasTelemetria` |
| MQTT con broker local y cliente dentro de la API (D18, D19) | solo HTTP; puente aparte; Spring Integration | es lo que usan los dispositivos reales; sin infraestructura de terceros; Paho reconecta solo y la API funciona sin broker | `MqttSuscriptor`, `docker/mosquitto` |
| Migraciones aditivas e idempotentes; rollback de codigo, no de esquema | migraciones inversas | la version anterior corre sobre el esquema nuevo; revertir datos destruiria informacion; se restaura respaldo | `sql/04`, `sql/05`, `docs/p07/despliegue.md` |
| Limite de intentos en el controlador de acceso, en memoria (H1) | nginx `limit_req`; filtro generico | solo cuenta fallos, no frena consultas legitimas; sirve tambien en desarrollo sin nginx; con varias instancias haria falta un almacen compartido (declarado) | `LimiteIntentos` |
| CSP sin `unsafe-inline` para scripts (H3, H7) | `unsafe-inline` y listo | con `unsafe-inline` la CSP no protege contra XSS; costo: el CSS critico del CLI de Angular se desactivo | `frontend-angular/nginx.conf`, `angular.json` |

## 3. Requisitos y trazabilidad

Requisitos de la ficha PR09 (RF01 a RF09) y criterios de aceptacion C11 (CA01 a CA06). "Contrato NN" es un caso de
`scripts/pruebas_api.py`; "navegador NN", de `scripts/recorrido_angular.py`; la evidencia es la de
`docs/p08/evidencia/` (corrida integral del 2026-12-02).

| RF | Requisito | Donde se cumple (release 1.0.0) | Como se verifico | Estado |
|---|---|---|---|---|
| RF01 | Zonas | `GET /api/zonas`; zona en sensores, lecturas y anotaciones | contrato 30, 31; navegador 17, 18 | VERIFICADO |
| RF02 | Variables con unidad y rango fisico | `GET /api/sensores`; tabla `variable` con CHECK | contrato 07; navegador 03 | VERIFICADO |
| RF03 | Lecturas con instante, valor y procedencia | `POST /api/lecturas`; `ReglasLectura`; `lectura.origen` | contrato 12, 17 a 26; navegador 04, 06, 07; JUnit | VERIFICADO |
| RF04 | Umbrales por sensor | `umbral`; `ReglasLectura.nivelAlerta` | contrato 07, 16; JUnit limites | VERIFICADO |
| RF05 | Historial consultable en el tiempo | `GET /api/lecturas` con filtros y paginacion; `GET /api/telemetria/serie` | contrato 09 a 13, 28, serie; navegador 08, 23 | VERIFICADO |
| RF06 | Alertas automaticas, su atencion y anotaciones por rol | alerta en la misma transaccion; `PATCH /api/alertas/{id}` (409 si se repite); `POST /api/anotaciones` con rol del token | contrato 14 a 16, 39 a 50; navegador 12, 13, 19, 20 | VERIFICADO |
| RF07 | Modelo relacionado | 8 tablas con FK, UNIQUE y CHECK; consultas de verificacion antes y despues | paso PostgreSQL de cada modulo; migraciones idempotentes | VERIFICADO |
| RF08 | API Web 3.0 documentada | 18 operaciones de `openapi.yaml` 0.6.0; springdoc coincide con el contrato | contrato 84 casos (33 positivos, 51 negativos) | VERIFICADO |
| RF09 | Fuente IoT simulada (dispositivo, instante, variable, unidad, valor) | simulador por MQTT y HTTP; `evento_iot`; dashboard | mensajes reales en el broker (`10b`), contrato 65 a 84, navegador 22 a 24, pila Docker | VERIFICADO |

| CA | Criterio C11 | Como se demuestra | Estado |
|---|---|---|---|
| CA01 | Flujo principal completo con cambio persistido | registrar 25.5 y 38 -> historial, alerta, atencion, anotacion; `psql` antes y despues | VERIFICADO (M03, M05, P07) |
| CA02 | Caso invalido rechazado con mensaje y sin alterar datos | 400/422 por no numerico, decimales, rango fisico, sensor inexistente, rol sin permiso; conteos iguales | VERIFICADO |
| CA03 | API responde 2xx/4xx segun contrato | 84 casos validados contra el esquema; 401/403/404/409/415/422/429 | VERIFICADO |
| CA04 | Evento IoT simulado recibido, tratado y visible | simulador -> broker -> API -> PostgreSQL -> dashboard; anomalias con motivo; desconexion por ultima voluntad | VERIFICADO |
| CA05 | Otra persona puede preparar, ejecutar, probar y limpiar con el README | `docs/p07/despliegue.md`, `verify-module.sh ALL`, `cleanup.sh`; release con sumas SHA-256 | VERIFICADO en la maquina de desarrollo; PENDIENTE por otro integrante en maquina limpia |
| CA06 | Autoria, contribucion individual, limites y cambios de alcance | commits, bitacora (53 entradas), registros individuales de P04, P07 y P08, pendientes declarados en cada incremento | VERIFICADO |

Requisitos no funcionales que se mantuvieron en todos los incrementos: ruta de salud (`/api/health` con `db` y
`mqtt`), credenciales solo por entorno, errores sin trazas, evidencia anonimizada, datos ficticios etiquetados.

## 4. Pruebas

Cada incremento dejo un verificador reproducible; P08 los encadena sobre el mismo commit con
`./scripts/verify-module.sh ALL` (`scripts/verify-all.sh`), que ademas levanta la release en Docker y prueba la
recuperacion. Resultado de la corrida del cierre en `docs/p08/evidencia/txt/13_resumen.txt`.

| Nivel | Que cubre | Cuantas | Evidencia (P08) |
|---|---|---|---|
| Unitarias, Web 2.0 (JUnit 5) | validadores, limites de umbral, permisos | 21 | `m03/txt/01_build.txt` |
| Unitarias y de contexto, API (JUnit 5, Mockito, MockMvc) | reglas de lectura, anotacion y telemetria; token; ingesta; limite de intentos; cabeceras; controladores | 58 | `p07/txt/01_build_api.txt`, `02_pruebas_api_unitarias.txt` |
| Cliente (Karma + Jasmine) | servicio de API, interceptor, parametros de consulta | 11 | `p07/txt/06_pruebas_frontend.txt` |
| Contrato contra la API en marcha (`pruebas_api.py`) | cada respuesta validada contra el esquema del contrato; conteos en la base | 84 (33 positivos, 51 negativos) | `p07/txt/pruebas_api_resultados.txt` |
| Navegador real (Playwright) | recorrido con los tres roles, errores visibles, alertas, anotaciones, dashboard | 26 (Angular) + 26 (JSF) | `p07/txt/recorrido_angular.txt`, `m03/txt/pruebas_jsf_resultados.txt` |
| Protocolo HTTP de Web 1.0 (`curl`) | flujo principal y validaciones del WAR de P02 reconstruido desde el historial | 18 comprobaciones | `m02/txt/16_resumen.txt` |
| Seguridad (`revisar_seguridad.sh`) | 46 controles sobre el repositorio y la API en marcha | 45 VERIFICADO, 1 PENDIENTE declarado | `p07/txt/15_revision_seguridad.txt` |
| Release y recuperacion | seis contenedores, cabeceras de nginx, dashboard bajo la CSP, base detenida -> 503 -> 200 | 2 | `txt/06_pila_docker.txt`, `txt/07_recuperacion.txt` |

Comprobacion positiva y negativa exigidas por la guia, en un solo lugar: positiva, registrar 38 C como observador
produce 201, una fila `manual` y una alerta ALTA que el responsable atiende con 200 (contrato 12 a 16, 41);
negativa, registrar `abc`, `150`, `24.555` o con rol COORDINACION produce 400, 422, 422 y 403 sin tocar la base
(contrato 17, 23, 22, 27).

**Defectos encontrados por las pruebas y corregidos.** La bitacora (`docs/bitacora.md`) tiene 53 entradas con hora,
comando y salida. Los que mas pesaron: login sin contrasena devolvia 401 en lugar de 400 (28); 500 en vez de 503 con
la base detenida (32); carrera al atender una alerta (38, UPDATE condicional); nginx `unhealthy` por IPv6 (41);
caso de duplicado mal planteado (46); falsos positivos del script de seguridad (48); `.env` viejo sin `JWT_SECRET`
(49); CSS critico inline bloqueado por la CSP (51); dos instancias de la API expulsandose del broker por `clientId`
fijo (52). En todos los casos se corrigio la causa y se repitio la verificacion completa.

## 5. Seguridad

Lista OWASP Top 10:2021 aplicada en P07 (`docs/p07/lista-owasp.md`); resumen de lo que queda en la release:

| Categoria | Controles en la release | Estado |
|---|---|---|
| A01 Control de acceso | token en toda `/api`; permisos por rol en el servidor; rol desde el token; tema MQTT manda sobre el cuerpo; CORS de un origen | VERIFICADO |
| A02 Criptografia | PBKDF2 con sal para usuarios; HMAC-SHA256 con secreto de 32+ caracteres obligatorio; comparaciones en tiempo constante | VERIFICADO; TLS DECLARADO |
| A03 Inyeccion | SQL con parametros con nombre; validacion de forma en el servidor; sin `innerHTML`; limites de tamano | VERIFICADO |
| A04 Diseno inseguro | reglas en servidor y base; transacciones; datos anomalos registrados; limite de intentos (429) | VERIFICADO |
| A05 Configuracion | errores sin trazas; cabeceras y CSP en API y nginx; `server_tokens off`; sin actuator; broker con credenciales; swagger apagable; secretos obligatorios en compose | VERIFICADO |
| A06 Componentes | versiones fijas; arbol de dependencias guardado; Spring Boot 2.7 y Angular 16 fijados por la EE | DECLARADO; Dependency-Check PENDIENTE |
| A07 Autenticacion | mismo mensaje para usuario inexistente y contrasena mala; 429 tras 5 fallos; caducidad 30 min | VERIFICADO; revocacion DECLARADA |
| A08 Integridad | imagenes en dos etapas desde el codigo; usuarios sin privilegios; migraciones idempotentes; duplicados IoT detectados; sumas SHA-256 en la release | VERIFICADO |
| A09 Registro | rechazos, desconexiones y fallos de acceso registrados; sin contrasenas ni tokens en el registro | VERIFICADO |
| A10 SSRF | la API no hace peticiones a URL del usuario | NO APLICA |

Manejo de datos: no hay datos personales reales; los usuarios son ficticios con hash; `docker/.env` no se versiona;
la evidencia se anonimiza (rutas, equipo, usuario del sistema) y los tokens se recortan; la release no incluye
secretos.

## 6. Despliegue y release

- **Guia**: `docs/p07/despliegue.md` (requisitos, configuracion sin credenciales reales, arranque, comprobacion,
  operacion, respaldo, actualizacion y rollback con disparadores). Comprobada en Windows 11 con Docker Desktop;
  Linux y macOS NO_VERIFICADO.
- **Version liberable**: etiqueta `v1.0.0`; `scripts/release.sh` construye `release/huerto-1.0.0.zip` con la API
  (`api-spring.jar`), `web2.war`, el cliente compilado, `sql/`, `docker/`, scripts de verificacion, guias y
  `SHA256SUMS.txt`. Publicada en GitHub Releases con las mismas sumas.
- **Datos de prueba**: `sql/02_seed.sql` (2 zonas, 4 variables, 5 sensores con umbral, 2 lecturas, 1 anotacion) y el
  simulador para telemetria continua. `scripts/cleanup.sh` borra solo lo creado por las pruebas.
- **Recuperacion comprobada**: base detenida -> 503 (no 500) y 200 al volver sin reiniciar la API; broker caido ->
  la API sigue y reconecta; rollback a 0.5.0 sobre el mismo esquema.

## 7. Trazabilidad de contribuciones

| Integrante | Responsabilidad (acta) | Donde se ve |
|---|---|---|
| Alejandro Pacheco Luna (`zywoxxx`) | evidencia y documentacion; integracion en el repositorio | 36 commits (todos a nombre de la cuenta integradora), bitacora, verificadores, documentos de entrega, `docs/p0x/individual/` |
| Juan Pablo Kuri Ricardez (`juankuri`) | desarrollo web | cliente Angular y nginx; registro `P07_KURI_JUANPABLO`, `P08_KURI_JUANPABLO` |
| Pedro Garcia Padilla (`pedro-gar-pad`) | datos | esquema, migraciones, respaldo y rollback; registros `P07_GARCIA_PEDRO`, `P08_GARCIA_PEDRO` |
| Ariadna Trejo Alvarez (`ariadna-19`) | evidencia y documentacion | lista OWASP, tabla de defectos, indices de evidencia; registros `P07_TREJO_ARIADNA`, `P08_TREJO_ARIADNA` |

Limite declarado: los commits del repositorio estan a nombre de una sola cuenta porque la integracion se hizo desde
una maquina; la contribucion de cada integrante se documenta en sus registros individuales y en la bitacora, no en el
historial de git.

## 8. Conclusiones

- **Lo que funciono.** Construir cada incremento sobre el commit de cierre del anterior, con el mismo modelo y la
  misma base, hizo que la evolucion Web 1.0 a 4.0 fuera acumulativa y no cuatro proyectos distintos. El contrato
  OpenAPI primero evito discusiones entre cliente y API. Tener un verificador por incremento, y uno integral al
  cierre, convirtio "funciona en mi maquina" en una corrida con resultado por modulo.
- **Lo que costo.** Los dos defectos que solo aparecieron al desplegar en Docker (CSP y `clientId` MQTT) muestran que
  la verificacion con la API suelta no sustituye a la de la pila completa; por eso P08 incluye las dos. Windows
  anadio friccion (Tomcat bloquea jars, Karma necesita el navegador de Playwright).
- **Limites.** Sin TLS; token sin revocacion; usuarios en archivo; limite de intentos en memoria; sin pruebas de
  carga ni de concurrencia; Dependency-Check no ejecutado; reproduccion por otro integrante pendiente; F02 sin
  confirmacion registrada.
- **Mejoras propuestas, en orden.** Tabla de usuarios con alta por coordinacion; TLS en nginx y en el broker;
  retencion de `evento_iot`; limite de intentos compartido (Redis) si hubiera varias instancias; Dependency-Check en
  el verificador; correr `verify-module.sh ALL` en una maquina limpia de otro integrante.

## Anexo. Comandos

```bash
git clone https://github.com/zywoxxx/dsw-p02-monitoreo-huerto.git && cd dsw-p02-monitoreo-huerto && git checkout v1.0.0
cp docker/.env.example docker/.env            # y reemplazar los valores
docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build      # http://localhost
./scripts/verify-module.sh ALL                # verificacion integral (30 a 45 min)
./scripts/release.sh 1.0.0                    # reconstruye release/huerto-1.0.0.zip
./scripts/cleanup.sh
```
