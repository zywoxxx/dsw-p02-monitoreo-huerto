"""
generar_entrega_p07.py - Arma los documentos de entrega de P07:
  docs/entrega/P07_EQUIPO_01.docx          (equipo: lista OWASP, pruebas, despliegue)
  docs/entrega/P07_PACHECO_ALEJANDRO.docx  (evidencia individual)
con la evidencia de docs/p07/evidencia/. Reutiliza el formato de generar_entrega_p04.py.
Uso: python scripts/generar_entrega_p07.py
"""
from pathlib import Path

import generar_entrega_p04 as base
from generar_entrega_p04 import Doc

ROOT = Path(__file__).resolve().parent.parent
ENTREGA = ROOT / "docs" / "entrega"
IMG = ROOT / "docs" / "p07" / "evidencia" / "img"

INTEGRANTES = (
    "Alejandro Pacheco Luna (zs23020602)",
    "Juan Pablo Kuri Ricardez (zs23004690)",
    "Ariadna Trejo Alvarez",
    "Pedro Garcia Padilla (zs23004733)",
)

base.TXT = ROOT / "docs" / "p07" / "evidencia" / "txt"
base.FECHA = "Region Orizaba-Cordoba, Orizaba, Ver., 27 de noviembre de 2026"


def revision(filtro):
    return base.Doc.leer(None, "15_revision_seguridad.txt", filtro=filtro)


def equipo():
    d = Doc("DSW-19559 · P07 · Equipo DSW-E01 · PR09 Monitoreo de huerto o ambiente")
    d.portada("P07. Seguridad básica, pruebas y despliegue",
              "Sexto incremento del proyecto PR09",
              INTEGRANTES)

    d.h("Contenido")
    for linea in ("1. Qué entregamos", "2. De dónde partimos", "3. Lista de comprobación de seguridad (OWASP Top 10)",
                  "4. Hallazgos corregidos", "5. Riesgos declarados y no corregidos", "6. Validación de entradas y datos sensibles",
                  "7. Pruebas funcionales", "8. Defectos y correcciones", "9. Guía de despliegue y rollback",
                  "10. Evidencia individual", "11. Relación con la rúbrica R07", "12. Limitaciones y pendientes", "Anexo. Comandos"):
        d.p(linea, despues=1)
    d.salto()

    d.h("1. Qué entregamos")
    d.p("Este documento acompaña al repositorio del equipo y cierra el PR09 con lo que pide P07: revisar la seguridad "
        "básica del sistema con una lista de comprobación, corregir lo que faltaba, dejar las pruebas formalizadas con "
        "sus resultados, entregar una guía de despliegue reproducible sin credenciales reales y registrar la contribución "
        "individual. No se agregó ninguna función nueva: todo lo de P07 es revisar, endurecer, probar y documentar lo que "
        "ya existía desde P02 hasta P06.")
    d.tabla(["Entregable de la consigna", "Dónde está"], [
        ("Lista de comprobación de seguridad aplicada y hallazgos corregidos", "docs/p07/lista-owasp.md; scripts/revisar_seguridad.sh; evidencia/txt/15_revision_seguridad.txt"),
        ("Pruebas funcionales con resultados y evidencia de casos positivos y negativos", "docs/p07/pruebas.md; evidencia/txt/pruebas_api.txt, recorrido_angular.txt, 02_pruebas_api_unitarias.txt"),
        ("Guía reproducible de despliegue y configuración sin credenciales reales", "docs/p07/despliegue.md; docker/.env.example"),
        ("Evidencia individual (commits, bitácora, defensa breve)", "docs/p07/individual/; git log; docs/bitacora.md"),
        ("Índice de evidencia frente a R07", "docs/p07/evidencia/INDICE.md"),
    ], anchos=[7, 9.5])

    d.h("2. De dónde partimos")
    d.p("El commit de partida es el cierre de P06 (fuente IoT por MQTT, bitácora y dashboard). En ese punto el sistema ya "
        "tenía bastante seguridad hecha en los incrementos anteriores: contraseñas con PBKDF2, token firmado con secreto "
        "mínimo de 32 caracteres, autorización por rol en el servidor, SQL parametrizado, validación en el servidor, "
        "errores sin trazas, CORS de un solo origen, contenedores sin root, broker sin anónimos. Lo que hicimos en P07 fue "
        "pasar la lista OWASP Top 10 categoría por categoría para encontrar lo que faltaba, y automatizar la revisión para "
        "que corra con el verificador.")

    d.h("3. Lista de comprobación de seguridad (OWASP Top 10)")
    d.p("La lista completa, con cada control, dónde está y cómo se comprobó, es docs/p07/lista-owasp.md. Resumen por "
        "categoría:")
    d.tabla(["Categoría", "Controles presentes", "Estado"], [
        ("A01 Control de acceso", "Token en toda /api; permisos por rol en el servidor; rol desde el token; tema MQTT manda sobre el cuerpo; CORS de un origen", "VERIFICADO"),
        ("A02 Criptografía", "PBKDF2 con sal; HMAC-SHA256 con secreto ≥ 32; comparaciones en tiempo constante; JWT_SECRET obligatorio en Docker", "VERIFICADO; secreto obligatorio CORREGIDO; TLS DECLARADO"),
        ("A03 Inyección", "SQL con parámetros con nombre; validación de forma en tres servicios; sin innerHTML; límites de tamaño", "VERIFICADO; límites CORREGIDOS"),
        ("A04 Diseño", "Reglas en servidor y en la base; transacciones; datos anómalos registrados; límite de intentos", "VERIFICADO; límite CORREGIDO"),
        ("A05 Configuración", "Errores sin trazas; cabeceras de seguridad en API y nginx; CSP; server_tokens off; sin actuator; broker con credenciales; swagger con interruptor", "cabeceras y CSP CORREGIDOS; swagger DECLARADO"),
        ("A06 Componentes", "Versiones fijas; árbol de dependencias guardado; Spring Boot 2.7 y Angular 16 fijados por la EE", "DECLARADO; Dependency-Check PENDIENTE"),
        ("A07 Autenticación", "Mismo mensaje para usuario inexistente y contraseña incorrecta; 429 tras 5 fallos; token con caducidad", "429 CORREGIDO; revocación DECLARADA"),
        ("A08 Integridad", "Imágenes en dos etapas desde el código; usuarios sin privilegios; migraciones idempotentes; duplicados IoT detectados", "VERIFICADO"),
        ("A09 Registro", "Rechazos, desconexiones y fallos de acceso registrados; sin contraseñas ni tokens en el registro", "VERIFICADO"),
        ("A10 SSRF", "La API no hace peticiones a URL del usuario", "NO APLICA"),
    ], anchos=[3.2, 9.8, 3.5], tam=9)
    d.p("La parte automatizable corre con scripts/revisar_seguridad.sh dentro de verify-module.sh P07: revisa el "
        "repositorio (secretos versionados, .gitignore, propiedades, Dockerfiles, compose, nginx, broker) y después la "
        "API en marcha (cabeceras, errores sin detalles, roles, validación, CORS, límite de intentos). Resultado de la "
        "corrida final:")
    d.codigo(revision(lambda l: l.startswith("==") or "NO_VERIFICADO" in l or "PENDIENTE" in l or l.startswith("Fallos") or l.startswith("RESULTADO")), tam=8)
    d.p("Los controles marcados VERIFICADO en la corrida son " + str(sum(1 for l in revision(lambda l: True).splitlines() if "VERIFICADO    |" in l)) + "; el único PENDIENTE es el de versiones fuera de soporte, que se declara en la sección 5.")

    d.h("4. Hallazgos corregidos")
    d.tabla(["#", "Hallazgo", "Riesgo", "Corrección", "Comprobación"], [
        ("H1", "Sin límite de intentos de acceso", "Fuerza bruta contra tres usuarios conocidos", "LimiteIntentos: 5 fallos por minuto desde un origen → 429 con Retry-After; un acceso correcto limpia; otro origen no se afecta", "JUnit LimiteIntentosTest y SeguridadHttpTest; revisar_seguridad.sh (6 fallos → 429)"),
        ("H2", "La API no enviaba cabeceras de seguridad", "Sniffing de tipos, clickjacking, cacheo de respuestas con datos de sesión", "CabecerasSeguridadFilter: X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cache-Control: no-store y CSP cerrada en /api", "SeguridadHttpTest; revisar_seguridad.sh contra la API"),
        ("H3", "nginx publicaba su versión y no enviaba cabeceras ni CSP", "Huella del servidor; sin defensa en profundidad contra XSS", "server_tokens off; cabeceras; CSP del cliente (scripts propios, estilos propios e inline por Angular, frame-ancestors 'none'); client_max_body_size 64k", "curl -I en la pila Docker (16_cabeceras_nginx.txt)"),
        ("H4", "JWT_SECRET e IOT_CLAVE con valor vacío por omisión en compose", "La API arrancaba con un secreto al azar (sesiones perdidas en cada reinicio) y con la ingesta cerrada sin que nadie lo notara", ":? en compose: sin docker/.env no arranca; .env.example con instrucciones para generar el secreto", "revisar_seguridad.sh; primera corrida del verificador (ver defecto 49)"),
        ("H5", "Sin límite de tamaño de cabeceras ni de cuerpo", "Cuerpos desmedidos hacia la API", "server.max-http-header-size=16KB, max-swallow-size=64KB, client_max_body_size 64k", "revisar_seguridad.sh (observación de 5000 caracteres → 400)"),
        ("H6", "Swagger no se podía apagar", "Documentación expuesta fuera del laboratorio", "SWAGGER_HABILITADO=false apaga swagger-ui y api-docs", "application.properties"),
        ("H7", "Al activar la CSP, el cliente compilado traía un manejador en línea (onload=\"this.media='all'\") que el CLI de Angular agrega al incrustar el CSS crítico; la CSP lo bloqueaba y la hoja de estilos global no cargaba", "Lo encontró la propia comprobación de la CSP en la pila Docker", "inlineCritical: false en angular.json (producción)", "recorrido por nginx sin errores de consola (16_cabeceras_nginx.txt)"),
    ], anchos=[0.8, 3.2, 3.6, 5.4, 3.5], tam=8.5)

    d.h("5. Riesgos declarados y no corregidos")
    d.tabla(["Riesgo", "Motivo", "Mitigación"], [
        ("Sin TLS (HTTP y MQTT en claro)", "Todo corre en localhost o en la red Docker; sin dominio ni certificados", "nginx como única entrada; primer paso documentado para un despliegue real"),
        ("Spring Boot 2.7 y Angular 16 fuera de soporte", "Versiones fijadas por la experiencia educativa (Java 11)", "Sin actuator, validación propia, red cerrada, versiones fijas, árbol de dependencias guardado"),
        ("Token sin revocación", "Diseño sin estado elegido en P04", "Caducidad de 30 minutos; sessionStorage"),
        ("Usuarios en un archivo dentro del jar", "Alcance del acta (sin tabla de usuarios)", "Hashes PBKDF2"),
        ("Límite de intentos en memoria", "Una sola instancia de la API", "Con varias instancias haría falta un almacén compartido"),
        ("OWASP Dependency-Check no ejecutado", "Necesita descargar la base NVD; la EE pide no depender de servicios externos", "Árbol de dependencias para revisión manual"),
    ], anchos=[5, 5.5, 6], tam=9)

    d.h("6. Validación de entradas y datos sensibles")
    d.p("Validación: toda entrada se valida en el servidor (ReglasLectura, ReglasAnotacion, ReglasTelemetria y los tipos "
        "estrictos de Jackson) y lo que la base puede garantizar está también en la base (CHECK, FK, UNIQUE). El cliente "
        "solo ayuda; por eso en el recorrido de navegador se ven los 400, 404 y 422 que vienen de la API. Datos "
        "sensibles: docker/.env no se versiona; application.properties solo tiene referencias ${...}; usuarios.properties "
        "guarda hashes con sal; el broker genera su archivo de contraseñas al arrancar; las pruebas recortan los tokens "
        "en la evidencia y nunca imprimen contraseñas; el anonimizador quita rutas, nombre del equipo y usuario del "
        "sistema de los archivos de evidencia.")
    d.codigo(revision(lambda l: "Secretos" in l or "docker/.env" in l or "setenv" in l or "application.properties" in l or "usuarios.properties" in l or "secretos literales" in l or "observacion de 5000" in l or "no numerico: 400" in l or "rango fisico: 422" in l), tam=8)

    d.h("7. Pruebas funcionales")
    d.p("La consigna pide dos pruebas positivas, dos negativas y una extremo a extremo. Estas son las representativas; el "
        "inventario completo (58 JUnit, 11 Karma, 84 casos de contrato, 26 de navegador, 46 controles) está en "
        "docs/p07/pruebas.md.")
    d.tabla(["Id", "Tipo", "Qué se prueba", "Entrada", "Esperado", "Resultado"], [
        ("P1", "Positiva", "Acceso del observador y registro de una lectura válida", "observador + contraseña; POST /api/lecturas {sensorId: 2, valor: 25.5}", "200 con token y rol; 201 con Location, origen manual, +1 lectura, sin alerta", "VERIFICADO (contrato 02, 12)"),
        ("P2", "Positiva", "Cambio de estado de una alerta por el responsable", "PATCH /api/alertas/{id} {atendida: true} y luego false", "200 con atendidaPor y atendidaEn; columnas en PostgreSQL; al reabrir vuelven a NULL", "VERIFICADO (contrato 41, 47)"),
        ("N1", "Negativa", "Valor imposible y valor no numérico", "valor 150; valor \"abc\"", "422 REGLA_DE_NEGOCIO; 400 VALIDACION; base sin cambio", "VERIFICADO (contrato 23, 17)"),
        ("N2", "Negativa", "Rol sin permiso y límite de intentos", "COORDINACION registra lectura; OBSERVADOR atiende alerta; 6 fallos de acceso seguidos", "403 sin cambios; 403; el sexto intento 429 con Retry-After y otro origen entra", "VERIFICADO (contrato 27, 39, 40; revisión)"),
        ("E2E", "Extremo a extremo", "Simulador → broker MQTT → API → PostgreSQL → dashboard, con un dato fuera del umbral que genera alerta y el responsable que la atiende", "simulador 11 s con 30 % de anomalías; sesión de RESPONSABLE", "mensajes reales en el broker; lecturas simuladas en la base; tarjetas y gráfica con alerta; bitácora con rechazos; alerta atendida (200) reflejada en la base", "VERIFICADO (verificador; navegador 12, 13, 22 a 24)"),
    ], anchos=[0.9, 1.8, 3.6, 3.6, 3.9, 2.7], tam=8)
    d.codigo(d.leer("13_resumen.txt"), tam=8)
    d.figura(IMG / "21_dashboard.png", "Prueba extremo a extremo: el dashboard tras el recorrido del verificador (telemetría real del simulador por MQTT).")
    d.figura(IMG / "12_alerta_atendida.png", "El responsable atiende una alerta en el navegador; el cambio queda en PostgreSQL.")

    d.h("8. Defectos y correcciones")
    d.p("La bitácora (docs/bitacora.md) tiene todos los fallos con hora, comando y resultado tal cual salió. Los de P06 y "
        "P07, más los de incrementos anteriores que siguen siendo relevantes:")
    d.tabla(["Bitácora", "Defecto", "Encontrado por", "Corrección"], [
        ("28", "Login sin contraseña respondía 401; el contrato dice 400", "contrato 04", "validar campos antes de comparar"),
        ("32", "Con la base detenida, POST /api/lecturas daba 500 y no 503", "prueba_base_detenida.sh", "el manejador atiende TransactionException"),
        ("38", "Carrera al atender una alerta", "revisión de código", "UPDATE condicional; 0 filas → 409"),
        ("41", "nginx unhealthy en Docker aunque servía", "docker compose ps", "listen [::]:80 y chequeo a 127.0.0.1"),
        ("44", "IngestaService con dos constructores; SpEL en .properties", "primer arranque de P06", "@Autowired; @ConditionalOnExpression"),
        ("46", "Dos pruebas mal planteadas (duplicado; gráfica equivocada)", "verify P06, primera corrida", "pruebas corregidas; 84/84 y 26/26"),
        ("48", "H1 a H6 de la lista OWASP", "revisión OWASP", "ver sección 4"),
        ("48", "Dos falsos positivos de revisar_seguridad.sh", "primera corrida estática", "leer solo líneas de código; reconocer el formato de usuarios.properties"),
        ("49", "La primera corrida de verify P07 no levantó el broker: un docker/.env anterior a P07 no tenía JWT_SECRET y compose valida todas las variables", "08d_broker_mqtt.txt", "el verificador completa un .env viejo con las variables nuevas"),
        ("51", "Con la CSP activa el cliente traía onload inline (CSS crítico del CLI) y la hoja global no cargaba (H7)", "recorrido por nginx (errores de consola)", "inlineCritical: false"),
        ("52", "La API en Docker perdía la suscripción MQTT: clientId fijo con sesión persistente (dos instancias se expulsaban) y suscripción bloqueante en el callback", "recorrido por nginx (0 de 5 en línea)", "cleanSession=true, id por instancia, suscripción en hilo aparte; 5 de 5 en línea"),
    ], anchos=[1.5, 6, 3.5, 5.5], tam=8.5)

    d.h("9. Guía de despliegue y rollback")
    d.p("La guía completa es docs/p07/despliegue.md. En resumen: clonar, copiar docker/.env.example a docker/.env y "
        "reemplazar los valores (JWT_SECRET, IOT_CLAVE, MQTT_* son obligatorios; el repositorio no tiene ningún secreto), "
        "docker compose --profile app --profile iot up -d --build, y comprobar /api/health y las cabeceras. Las "
        "imágenes llevan la versión en la etiqueta (0.5.0, 0.6.0); volver atrás es git checkout del commit anterior y "
        "up -d --no-build con las imágenes que ya están en el equipo. La base no se revierte porque las migraciones son "
        "aditivas e idempotentes; si hiciera falta volver atrás los datos, se restaura el respaldo con pg_restore. La "
        "guía fija los disparadores de rollback: api que no llega a healthy, 503 con la base sana, fallo del recorrido.")
    d.codigo(d.leer("16_cabeceras_nginx.txt"), tam=8)

    d.h("10. Evidencia individual")
    d.p("P07 es de equipo con evidencia individual. Cada integrante entrega su archivo P07_APELLIDO_NOMBRE con lo que "
        "hizo, el lugar del repositorio donde se ve y una decisión técnica defendida; nadie escribe el de otro. Los "
        "commits de P06 y P07 están a nombre de la cuenta que hizo la integración (zywoxxx) y la bitácora registra cada "
        "paso con hora. El reparto acordado en el acta sigue siendo el mismo: desarrollo web (Juan Pablo Kuri Ricardez), "
        "datos (Pedro García Padilla), evidencia y documentación (Alejandro Pacheco Luna y Ariadna Trejo Álvarez).")

    d.h("11. Relación con la rúbrica R07")
    d.tabla(["Criterio", "Pts", "Dónde está"], [
        ("Lista OWASP aplicada: controles revisados y resultado", "2", "Secciones 3 a 5; docs/p07/lista-owasp.md; 15_revision_seguridad.txt"),
        ("Validación y datos sensibles: entradas controladas y secretos excluidos", "2", "Sección 6; casos 400/422 del contrato; revisar_seguridad.sh (secretos, .env, propiedades)"),
        ("Pruebas funcionales: casos, resultados y correcciones", "2", "Secciones 7 y 8; docs/p07/pruebas.md; pruebas_api_resultados.txt; recorrido_angular.txt; 02_pruebas_api_unitarias.txt"),
        ("Guía de despliegue: pasos completos y reproducibles", "2", "Sección 9; docs/p07/despliegue.md; 16_cabeceras_nginx.txt"),
        ("Evidencia individual: contribución técnica identificable", "2", "Sección 10; docs/p07/individual/; git log; bitácora"),
    ], anchos=[6, 1.2, 9.3], tam=9)

    d.h("12. Limitaciones y pendientes")
    d.tabla(["Asunto", "Estado", "Nota"], [
        ("TLS en nginx y en el broker", "DECLARADO", "Laboratorio en localhost"),
        ("OWASP Dependency-Check", "PENDIENTE", "Descarga de la base NVD"),
        ("Pruebas de concurrencia y de carga", "NO_VERIFICADO", "Protección por construcción en el cambio de estado"),
        ("Despliegue en Linux/macOS", "NO_VERIFICADO", "Solo Windows 11"),
        ("Reproducción por otro integrante en máquina limpia", "PENDIENTE", ""),
        ("Confirmación del facilitador en F02", "PENDIENTE", "No se afirma que esté confirmada"),
    ], anchos=[6.5, 3, 7], tam=9)

    d.h("Anexo. Comandos")
    d.codigo("cp docker/.env.example docker/.env            # y reemplazar JWT_SECRET, IOT_CLAVE, MQTT_* y las de PostgreSQL\n"
             "docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build\n"
             "curl -s http://localhost/api/health; curl -s -I http://localhost/ | grep -i -E 'x-frame|content-security|server'\n"
             "./scripts/verify-module.sh P07              # con la pila Docker detenida: todo lo de P06 + lista de seguridad\n"
             "API_URL=http://localhost:8081 ./scripts/revisar_seguridad.sh\n"
             "docker exec dsw-p02-huerto-db pg_dump -U huerto_app -d huerto_db -F c -f /tmp/huerto.dump    # respaldo\n"
             "git checkout 2f3f8a7 && docker compose -f docker/docker-compose.yml --profile app up -d --no-build   # rollback a 0.5.0")
    d.guardar(ENTREGA / "P07_EQUIPO_01.docx")


def individual():
    d = Doc("DSW-19559 · P07 · Evidencia individual · Alejandro Pacheco Luna")
    d.portada("P07. Evidencia individual de contribución", "Sexto incremento del proyecto PR09", ("Alejandro Pacheco Luna (zs23020602, zywoxxx)",))

    d.h("1. Datos")
    d.tabla(["", ""], [
        ("Estudiante", "Alejandro Pacheco Luna"), ("Matrícula", "zs23020602"), ("Cuenta de GitHub", "zywoxxx"), ("Equipo", "DSW-E01"),
        ("Proyecto", "PR09 - Monitoreo de huerto o ambiente"),
        ("Actividad", "P07 - Seguridad básica, pruebas y despliegue (rúbrica R07, evidencia individual)"),
        ("Responsabilidad en el acta", "Evidencia y documentación"),
        ("Repositorio", "github.com/zywoxxx/dsw-p02-monitoreo-huerto"),
    ], anchos=[5, 11.5])

    d.h("2. Qué hice en P07 (y en P06, que fue el mismo día)")
    d.p("Mi parte en el acta es evidencia y documentación; en estos dos incrementos además hice la integración en el "
        "repositorio. Todo lo que sigue se puede ver en los commits de P06 y P07, que están a nombre de mi cuenta, y en "
        "la bitácora (entradas 43 a 50).")
    d.tabla(["Aportación", "Dónde se ve"], [
        ("Lista de comprobación OWASP aplicada al proyecto, con lo corregido y lo declarado", "docs/p07/lista-owasp.md"),
        ("Script que automatiza la lista (repositorio y API en marcha) y corre dentro del verificador", "scripts/revisar_seguridad.sh, scripts/verify-p07.sh"),
        ("Límite de intentos de acceso (429 con Retry-After) y sus pruebas", "LimiteIntentos, AuthController, LimiteIntentosTest, SeguridadHttpTest"),
        ("Cabeceras de seguridad en la API y en nginx; CSP del cliente; server_tokens off; límites de tamaño", "CabecerasSeguridadFilter, frontend-angular/nginx.conf, application.properties"),
        ("Secretos fuera del repositorio: JWT_SECRET e IOT_CLAVE obligatorios en Docker; archivo de contraseñas del broker generado al arrancar", "docker/docker-compose.yml, docker/.env.example, docker/mosquitto/entrypoint.sh"),
        ("Reporte de pruebas con las cinco de la consigna y la tabla de defectos", "docs/p07/pruebas.md"),
        ("Guía de despliegue con respaldo y rollback", "docs/p07/despliegue.md"),
        ("En P06: fuente IoT (simulador, broker, ingesta, dashboard) y su verificación", "docs/p06/, scripts/simulador_iot.py, api-spring/.../telemetria"),
    ], anchos=[9.5, 7])

    d.h("3. Una decisión técnica que defiendo: dónde poner el límite de intentos")
    d.p("Había tres sitios posibles: en nginx (limit_req), en un filtro antes de todo, o en el controlador de acceso. Lo "
        "puse en el controlador, en memoria, por origen, contando solo fallos.")
    d.vinetas([
        "En nginx no sirve en desarrollo (el cliente usa ng serve con proxy y no pasa por nginx) y además nginx no sabe si el acceso fue correcto o no.",
        "Un filtro genérico frenaría también a quien consulta mucho el dashboard, que es legítimo.",
        "Contar solo fallos y limpiar al primer acierto significa que un usuario que se equivoca una vez no se bloquea, y que quien prueba contraseñas recibe 429 al sexto intento.",
        "El costo: el contador vive en una instancia. Con varias copias de la API habría que llevarlo a la base o a Redis. Con una sola, que es nuestro caso, no vale la pena.",
    ])
    d.p("Lo probé de dos formas: con reloj fijo en JUnit (LimiteIntentosTest: el quinto fallo bloquea el resto del minuto "
        "y otro origen no se afecta) y contra la API real desde el verificador (seis fallos seguidos con X-Forwarded-For "
        "fijo: el sexto responde 429 y un origen distinto entra con 200).")
    d.codigo(revision(lambda l: "429" in l or "otro origen" in l), tam=8)

    d.h("4. Un defecto que encontré con mis propias pruebas")
    d.p("La primera vez que corrí verify-module.sh P07, el paso del broker falló: docker compose se negaba a interpolar "
        "JWT_SECRET aunque solo pedía el servicio mqtt. La causa era mi propio cambio: al hacer obligatorio JWT_SECRET en "
        "compose, un docker/.env creado antes de P07 ya no servía, y el verificador solo copiaba el ejemplo cuando el "
        "archivo no existía. Lo corregí haciendo que el verificador complete un .env viejo con las variables nuevas del "
        "ejemplo (sin tocar las que ya tiene), y lo dejé en la tabla de defectos porque es justo lo que le pasaría a otro "
        "integrante al actualizar.")
    d.codigo(d.leer("08d_broker_mqtt.txt", max_lineas=3), tam=8)

    d.h("5. Lo que no hice o queda pendiente")
    d.vinetas([
        "No ejecuté OWASP Dependency-Check (necesita descargar la base NVD).",
        "No probé el despliegue en Linux ni con TLS.",
        "Este registro es solo mío; los demás integrantes escriben el suyo.",
    ])
    d.guardar(ENTREGA / "P07_PACHECO_ALEJANDRO.docx")


def individual_ariadna():
    """Borrador para Ariadna: datos del acta y del repositorio; lo que hizo lo escribe ella (marcado con [completar])."""
    d = Doc("DSW-19559 · P07 · Evidencia individual · Ariadna Trejo Alvarez")
    d.portada("P07. Evidencia individual de contribución", "Sexto incremento del proyecto PR09", ("Ariadna Trejo Alvarez",))

    d.h("1. Datos")
    d.tabla(["", ""], [
        ("Estudiante", "Ariadna Trejo Alvarez"), ("Matrícula", "[completar]"), ("Cuenta de GitHub", "ariadna-19"), ("Equipo", "DSW-E01"),
        ("Proyecto", "PR09 - Monitoreo de huerto o ambiente"),
        ("Actividad", "P07 - Seguridad básica, pruebas y despliegue (rúbrica R07, evidencia individual)"),
        ("Responsabilidad en el acta", "Evidencia y documentación"),
        ("Repositorio", "github.com/zywoxxx/dsw-p02-monitoreo-huerto"),
    ], anchos=[5, 11.5])

    d.h("2. Qué hice en P07")
    d.p("Mi parte en el acta de constitución es evidencia y documentación, junto con Alejandro Pacheco Luna. En P07 el "
        "equipo revisó la seguridad del sistema con la lista OWASP Top 10, corrigió siete hallazgos, formalizó las pruebas y "
        "escribió la guía de despliegue (docs/p07/). Lo que hice yo en concreto:")
    d.tabla(["Aportación", "Dónde se ve"], [
        ("[completar: por ejemplo, revisión de la lista OWASP contra el código, o lectura y corrección de la guía de despliegue]", "[completar: archivo, sección o commit]"),
        ("[completar]", "[completar]"),
        ("[completar]", "[completar]"),
    ], anchos=[9.5, 7])

    d.h("3. Una decisión técnica que defiendo")
    d.p("[completar: una decisión de P07 que puedas explicar con tus palabras. Las del equipo están en la sección 4 de "
        "P07_EQUIPO_01 (H1 a H7) y en docs/p07/lista-owasp.md; por ejemplo, por qué el límite de intentos de acceso vive en "
        "el controlador y no en nginx, o por qué se rechazan los datos anómalos en lugar de corregirlos.]")

    d.h("4. Un defecto que encontré o revisé")
    d.p("[completar: un fallo de la tabla de defectos de docs/p07/pruebas.md que hayas reproducido o revisado, con el "
        "comando y lo que salió.]")

    d.h("5. Lo que no hice o queda pendiente")
    d.vinetas([
        "[completar]",
        "Este registro es solo mío; los demás integrantes escriben el suyo.",
    ])
    d.guardar(ENTREGA / "P07_TREJO_ARIADNA.docx")


if __name__ == "__main__":
    equipo()
    individual()
    individual_ariadna()
