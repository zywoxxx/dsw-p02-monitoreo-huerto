# P07 - Lista de comprobacion de seguridad aplicada al PR09 (OWASP Top 10:2021)

Equipo DSW-E01. Revision hecha el 2026-11-27 sobre el estado del repositorio al cierre de P06 (commit de partida
`b74d5d5` mas los cambios de P06). Lo que se corrigio esta en la seccion 2; lo que se declara y no se corrige, con
el motivo, en la seccion 3. La parte automatizable de esta lista es `scripts/revisar_seguridad.sh`, que corre dentro
de `verify-module.sh P07` y deja su salida en `evidencia/txt/15_revision_seguridad.txt`.

Estados: **VERIFICADO** (control presente y comprobado), **CORREGIDO** (no estaba y se agrego en P07),
**DECLARADO** (riesgo conocido que no se corrige, con motivo), **NO APLICA**.

## 1. Lista por categoria

### A01 Perdida de control de acceso

| Control | Donde | Como se comprobo | Estado |
|---|---|---|---|
| Toda ruta de `/api/**` exige token, salvo salud, acceso e ingesta IoT (que exige su propia clave) | `TokenFilter` | contrato: 401 sin token en lecturas, alertas, anotaciones, telemetria; `revisar_seguridad.sh` | VERIFICADO |
| Autorizacion por rol en el servidor, no solo en el cliente | `Permisos`, `UsuarioAutenticado.exigir` en cada controlador | contrato: 403 COORDINACION registra lectura, 403 OBSERVADOR atiende alerta; JUnit de controladores | VERIFICADO |
| El rol que firma anotaciones y atenciones sale del token, nunca del cuerpo | `AnotacionController`, `AlertaController` | contrato 50, 41 | VERIFICADO |
| Un dispositivo no puede publicar a nombre de otro por MQTT | `MqttSuscriptor` (el tema manda sobre el cuerpo) | revision de codigo; JUnit `IngestaServiceTest` | VERIFICADO |
| CORS con un solo origen, sin comodin | `WebConfig` | contrato 29 (preflight de origen ajeno: 403) | VERIFICADO |

### A02 Fallos criptograficos

| Control | Donde | Como se comprobo | Estado |
|---|---|---|---|
| Contrasenas de usuarios como hash PBKDF2-HMAC-SHA256 con sal y 120 000 iteraciones; comparacion en tiempo constante | `CredencialesService`, `usuarios.properties` | `revisar_seguridad.sh` (formato rol:iteraciones:sal:hash) | VERIFICADO |
| Token firmado HMAC-SHA256 con secreto de 32 caracteres o mas; la API no arranca con uno mas corto; firma comparada en tiempo constante | `TokenService` | JUnit `TokenServiceTest`; contrato 06 (firma alterada: 401) | VERIFICADO |
| Clave de dispositivo comparada en tiempo constante | `TelemetriaController` | revision de codigo | VERIFICADO |
| Secreto del token obligatorio en Docker (antes tenia valor vacio y la API generaba uno al azar, lo que invalidaba sesiones en cada reinicio y dejaba al operador sin darse cuenta) | `docker-compose.yml` (`JWT_SECRET:?`) | `revisar_seguridad.sh` | CORREGIDO |
| TLS | - | Todo corre en `localhost` o en la red Docker; no hay HTTPS ni MQTT sobre TLS | DECLARADO |

### A03 Inyeccion

| Control | Donde | Como se comprobo | Estado |
|---|---|---|---|
| Todo el SQL con parametros con nombre; sin concatenar valores | repositorios JDBC | `revisar_seguridad.sh` (busca concatenaciones en `*Repository.java`) | VERIFICADO |
| Validacion de forma en el servidor para lecturas, anotaciones y telemetria; tipos estrictos (BigDecimal, Boolean) | `ReglasLectura`, `ReglasAnotacion`, `ReglasTelemetria`, Jackson | contrato: 400 por "abc", 24.555, textos largos, JSON roto; 422 por reglas del dominio | VERIFICADO |
| Sin `innerHTML` en el cliente; Angular escapa las salidas | cliente | `revisar_seguridad.sh` | VERIFICADO |
| Tamanos maximos de peticion (cabeceras 16 KB; cuerpo 64 KB en nginx; mensajes MQTT 4 KB en el broker y 2 KB en la API) | `application.properties`, `nginx.conf`, `mosquitto.conf`, `MqttSuscriptor` | `revisar_seguridad.sh` (observacion de 5000 caracteres: 400) | CORREGIDO (los limites de nginx y cabeceras son de P07) |

### A04 Diseno inseguro

| Control | Donde | Estado |
|---|---|---|
| Reglas del dominio en el servidor y, las que se pueden, tambien en la base (`CHECK`, FK, UNIQUE) | servicios y `sql/01_schema.sql` | VERIFICADO |
| Escrituras en transaccion (lectura + alerta; cambio de estado con condicion contra carreras) | `LecturaService`, `AlertaService`, `IngestaService` | VERIFICADO |
| Datos anomalos de la fuente IoT se registran y se muestran, no se corrigen en silencio | `IngestaService` | VERIFICADO |
| Limite de intentos de acceso por origen (5 fallos por minuto -> 429 con `Retry-After`) | `LimiteIntentos`, `AuthController` | CORREGIDO |

### A05 Configuracion de seguridad incorrecta

| Control | Donde | Como se comprobo | Estado |
|---|---|---|---|
| Respuestas de error sin trazas ni nombres de clases; mismo cuerpo `Error` siempre | `ApiExceptionHandler`, `server.error.include-*=never` | `revisar_seguridad.sh` | VERIFICADO |
| Cabeceras de seguridad en la API: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, `Cache-Control: no-store` y CSP cerrada en `/api` | `CabecerasSeguridadFilter` | JUnit `SeguridadHttpTest`; `revisar_seguridad.sh` contra la API en marcha | CORREGIDO |
| Cabeceras en nginx, `server_tokens off`, CSP del cliente (`default-src 'self'`, scripts propios, estilos propios e inline por Angular) | `frontend-angular/nginx.conf` | `revisar_seguridad.sh`; comprobacion con `curl -I http://localhost/` en la pila Docker (`evidencia/txt/16_cabeceras_nginx.txt`) | CORREGIDO |
| Sin actuator ni consolas de administracion | `pom.xml` | `revisar_seguridad.sh` | VERIFICADO |
| Swagger UI y `/v3/api-docs` publicos | `springdoc` | Es documentacion del contrato en un laboratorio; se puede apagar con `SWAGGER_HABILITADO=false` | DECLARADO (con interruptor agregado en P07) |
| El registro de arranque no escribe equipo ni usuario del sistema | `spring.main.log-startup-info=false` | `revisar_seguridad.sh` | VERIFICADO |
| Broker MQTT sin acceso anonimo; archivo de contrasenas generado al arrancar, no versionado | `docker/mosquitto/` | `verify-module.sh P06/P07` (publicacion anonima rechazada) | VERIFICADO |

### A06 Componentes vulnerables y desactualizados

| Control | Estado |
|---|---|
| Versiones fijas en `pom.xml`, `package-lock.json` y Dockerfiles (sin `latest`) | VERIFICADO |
| Arbol de dependencias guardado (`evidencia/txt/15b_dependencias.txt`) para poder revisarlo | VERIFICADO |
| Spring Boot 2.7.18 y Angular 16 estan fuera de soporte gratuito. Los fija la experiencia educativa (Java 11, Angular 16). Riesgo conocido; mitigado con validacion propia de entradas, sin actuator, red cerrada y sin exposicion a internet | DECLARADO |
| Analisis automatico de CVE (OWASP Dependency-Check) | No se ejecuto: necesita descargar la base NVD y la EE pide no depender de servicios externos | PENDIENTE |

### A07 Fallos de identificacion y autenticacion

| Control | Donde | Como se comprobo | Estado |
|---|---|---|---|
| Mismo mensaje para usuario inexistente y contrasena incorrecta | `AuthController` | `prueba_base_detenida.sh` (P05) | VERIFICADO |
| Limite de intentos: tras 5 fallos desde un origen, 429 durante el resto del minuto; un acceso correcto limpia; otro origen no se afecta | `LimiteIntentos` | JUnit `LimiteIntentosTest`, `SeguridadHttpTest`; `revisar_seguridad.sh` (6 fallos -> 429) | CORREGIDO |
| Token con caducidad (30 min) y sin estado en el servidor; el cliente lo guarda en `sessionStorage` y lo descarta al caducar | `TokenService`, `SesionService` | JUnit, navegador (token alterado -> 401 y regreso al acceso) | VERIFICADO |
| Revocacion de un token antes de su caducidad | - | No hay lista de revocados; el token dura 30 min | DECLARADO |
| Sin registro publico ni recuperacion de contrasena; tres usuarios ficticios fijos | diseno | - | VERIFICADO (alcance del acta) |

### A08 Fallos de integridad del software y de los datos

| Control | Estado |
|---|---|
| Imagenes construidas en dos etapas desde el codigo del repositorio; usuarios sin privilegios en API y simulador; nginx con su usuario de trabajo por omision | VERIFICADO |
| Migraciones versionadas e idempotentes (`sql/04`, `sql/05`); sin `ddl-auto` | VERIFICADO |
| Duplicados de telemetria detectados (reenvio QoS 1) | VERIFICADO |
| Firma de imagenes o de artefactos | NO APLICA en el laboratorio |

### A09 Fallos de registro y monitoreo

| Control | Estado |
|---|---|
| Rechazos de telemetria, desconexiones y fallos de acceso quedan registrados (bitacora `evento_iot`, registro de la API) | VERIFICADO |
| No se registran contrasenas ni tokens; las pruebas recortan los tokens en la evidencia | VERIFICADO |
| Bitacora de atencion de alertas con rol e instante | VERIFICADO |
| Centralizacion de registros y alertas de seguridad | NO APLICA en el laboratorio |

### A10 Falsificacion de peticiones del lado del servidor (SSRF)

| Control | Estado |
|---|---|
| La API no hace peticiones a URL que vengan del usuario; la unica conexion saliente es al broker configurado por el operador | NO APLICA |

## 2. Hallazgos corregidos en P07

| # | Hallazgo | Riesgo | Correccion | Comprobacion |
|---|---|---|---|---|
| H1 | Sin limite de intentos de acceso: se podian probar contrasenas sin freno | fuerza bruta contra tres usuarios conocidos | `LimiteIntentos` + 429 con `Retry-After` en `AuthController` | `SeguridadHttpTest`, `revisar_seguridad.sh` |
| H2 | La API no enviaba cabeceras de seguridad | *sniffing* de tipos, *clickjacking*, cacheo de respuestas con datos de sesion | `CabecerasSeguridadFilter` | `SeguridadHttpTest`, `revisar_seguridad.sh` |
| H3 | nginx publicaba su version y no enviaba cabeceras ni CSP | huella del servidor; sin defensa en profundidad contra XSS | `server_tokens off`, cabeceras y CSP en `nginx.conf`, `client_max_body_size` | `curl -I` en la pila Docker |
| H4 | `JWT_SECRET` e `IOT_CLAVE` con valor por omision vacio en `docker-compose.yml` | la API arrancaba con un secreto al azar (sesiones perdidas en cada reinicio) y con la ingesta cerrada sin que nadie lo notara | `:?` en compose: sin `docker/.env` no arranca | `revisar_seguridad.sh` |
| H5 | Sin limite de tamano de cabeceras ni de cuerpo en nginx | cuerpos desmedidos hacia la API | `server.max-http-header-size`, `max-swallow-size`, `client_max_body_size 64k` | `revisar_seguridad.sh` (observacion de 5000 caracteres) |
| H6 | Swagger no se podia apagar | documentacion expuesta en un entorno que no sea el laboratorio | `SWAGGER_HABILITADO` | revision de `application.properties` |
| H7 | Al activar la CSP, el cliente compilado traia un manejador en linea (`onload="this.media='all'"`) que el CLI de Angular agrega al incrustar el CSS critico; la CSP lo bloqueaba y la hoja de estilos global quedaba sin aplicar | encontrado por la propia comprobacion de la CSP en la pila Docker (`16_cabeceras_nginx.txt`) | `inlineCritical: false` en `angular.json` (produccion): el CSS se carga como archivo propio, sin manejadores en linea | recorrido por nginx sin errores de consola |

## 3. Riesgos declarados y no corregidos

| Riesgo | Motivo | Mitigacion |
|---|---|---|
| Sin TLS (HTTP, MQTT en claro) | Todo corre en `localhost` o en la red Docker del proyecto; no hay dominio ni certificados en el laboratorio | nginx es la unica entrada; se documenta como primer paso para un despliegue real |
| Spring Boot 2.7 y Angular 16 fuera de soporte | Versiones fijadas por la EE | sin actuator, validacion propia, sin exposicion a internet |
| Token sin revocacion | Diseno sin estado elegido en P04 | caducidad de 30 minutos; `sessionStorage` |
| Usuarios en un archivo dentro del jar | Alcance del acta (sin tabla de usuarios) | hashes PBKDF2; cambiar una contrasena implica reconstruir |
| Limite de intentos en memoria | Una sola instancia de la API | si hubiera varias instancias haria falta un almacen compartido |
| Dependency-Check no ejecutado | Necesita descargar la base NVD | arbol de dependencias guardado para revision manual |
