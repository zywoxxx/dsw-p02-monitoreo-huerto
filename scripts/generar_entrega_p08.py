"""
generar_entrega_p08.py - Arma los documentos de entrega de P08 en docs/entrega/:
  P08_EQUIPO_01.docx            informe tecnico del equipo (dossier) con indice frente a R08
  P08_PACHECO_ALEJANDRO.docx    defensa individual y reflexion final (y los de los otros tres integrantes)
Lee la evidencia de docs/p08/evidencia/ y reutiliza el formato de generar_entrega_p04.py.
Uso: python scripts/generar_entrega_p08.py
"""
from pathlib import Path

import generar_entrega_p04 as base
from generar_entrega_p04 import Doc

ROOT = Path(__file__).resolve().parent.parent
ENTREGA = ROOT / "docs" / "entrega"
DIAG = ROOT / "docs" / "p08" / "diagramas"
EVID = ROOT / "docs" / "p08" / "evidencia"
INTEGRANTES = (
    "Alejandro Pacheco Luna (zs23020602)",
    "Juan Pablo Kuri Ricardez (zs23004690)",
    "Ariadna Trejo Alvarez (zs23004746)",
    "Pedro Garcia Padilla (zs23004733)",
)

base.TXT = EVID / "txt"
base.FECHA = "Region Orizaba-Cordoba, Orizaba, Ver., 2 de diciembre de 2026"


def leer_rel(ruta, filtro=None, max_lineas=None):
    """Lee un archivo de evidencia por ruta relativa a docs/p08/evidencia (acepta subcarpetas)."""
    p = EVID / ruta
    if not p.exists():
        return f"[sin evidencia: {ruta}]"
    lineas = [l.rstrip() for l in p.read_text(encoding="utf-8", errors="replace").splitlines()]
    if filtro:
        lineas = [l for l in lineas if filtro(l)]
    if max_lineas:
        lineas = lineas[:max_lineas]
    return "\n".join(lineas)


def equipo():
    d = Doc("DSW-19559 · P08 · Equipo DSW-E01 · PR09 Monitoreo de huerto o ambiente")
    d.portada("P08. Proyecto integrador final: informe técnico", "Release 1.0.0 del proyecto PR09", INTEGRANTES)

    d.h("Contenido")
    for linea in ("1. Qué entregamos", "2. Alcance", "3. Arquitectura", "4. Requisitos y trazabilidad", "5. Pruebas y verificación integral",
                  "6. Seguridad", "7. Despliegue, release y recuperación", "8. Trazabilidad de contribuciones", "9. Relación con la rúbrica R08",
                  "10. Lo que no está verificado o queda pendiente", "11. Conclusiones", "Anexo. Comandos"):
        d.p(linea, despues=1)
    d.salto()

    d.h("1. Qué entregamos")
    d.p("Este informe cierra el proyecto integrador PR09 del equipo DSW-E01. Es la síntesis de seis incrementos (P02 a P07) "
        "construidos sobre el mismo problema, el mismo modelo de datos y la misma base, y de la verificación integral que "
        "se corrió al cierre sobre el commit congelado. No agrega nada que no esté en el repositorio; cada afirmación "
        "remite a un archivo de evidencia o de código.")
    d.tabla(["Entregable de la consigna", "Dónde está"], [
        ("Repositorio final ejecutable, datos de prueba y guía de instalación y despliegue", "github.com/zywoxxx/dsw-p02-monitoreo-huerto, etiqueta v1.0.0; sql/02_seed.sql y simulador; docs/p07/despliegue.md; README"),
        ("Versión liberable", "release/huerto-1.0.0.zip (jar, wars, cliente compilado, sql, docker, scripts, guías, SHA256SUMS.txt); GitHub Releases v1.0.0; scripts/release.sh la reconstruye"),
        ("Informe técnico", "este documento; docs/p08/informe-tecnico.md"),
        ("Presentación o demostración", "P08_EQUIPO_01_presentacion.pptx; docs/p08/demostracion.md (guion con comandos)"),
        ("Trazabilidad de contribuciones", "sección 8; docs/p08/individual/; bitácora; git log"),
        ("Defensa individual", "P08_APELLIDO_NOMBRE de cada integrante"),
        ("Índice de evidencia frente a R08", "docs/p08/evidencia/INDICE.md"),
    ], anchos=[6.5, 10])

    d.h("2. Alcance")
    d.p("Problema (ficha PR09): las observaciones ambientales de un huerto escolar no se conservan con contexto (instante, "
        "unidad, procedencia) ni permiten reconocer tendencias y alertas básicas. Lo que se entregó: un sistema web que "
        "registra lecturas de sensores con su instante, unidad y procedencia, avisa cuando una lectura sale del umbral "
        "operativo, permite anotaciones por rol y recibe telemetría de una fuente IoT simulada por MQTT. Tres roles: "
        "observador, responsable y coordinación. Todos los datos son ficticios.")
    d.p("El alcance es el del acta y de la selección F02; no se agregó ningún requisito. Dos extensiones declaradas en su "
        "momento: la entidad sensor desde P02 (la ficha exige identificar el dispositivo) y la tabla evento_iot en P06 "
        "(bitácora de la fuente IoT). Fuera del alcance, como fijaba la ficha: riego automático real, recomendaciones "
        "agronómicas, hardware y alta de zonas o sensores desde la interfaz. La respuesta del facilitador en F02 no está "
        "registrada en el repositorio y no se afirma que esté confirmada.")

    d.h("3. Arquitectura")
    d.figura_apaisada(DIAG / "01_arquitectura_final.png", "Arquitectura de la release 1.0.0: seis contenedores detrás de nginx y los WAR históricos sobre la misma base.")
    d.figura_apaisada(DIAG / "02_evolucion.png", "Seis incrementos sobre el mismo modelo; lo que no cambió en ninguno.")
    d.tabla(["Pieza", "Tecnología", "Responsabilidad", "Desde"], [
        ("Cliente", "Angular 16.2 servido por nginx", "acceso, lecturas, alertas con cambio de estado, anotaciones, dashboard IoT; sin reglas", "P04 a P06"),
        ("API", "Spring Boot 2.7.18, Java 11, Spring JDBC", "18 operaciones del contrato 0.6.0; token HS256; roles en el servidor; reglas; ingesta MQTT y HTTP", "P04 a P07"),
        ("Base", "PostgreSQL 16", "8 tablas con CHECK, FK y UNIQUE; migraciones aditivas e idempotentes", "P02, P05, P06"),
        ("Broker", "Mosquitto 2", "MQTT con credenciales, última voluntad, límite por mensaje", "P06"),
        ("Simulador", "Python 3.12 + paho-mqtt", "5 dispositivos, ritmo e índice de anomalías configurables", "P06"),
        ("Entrada", "nginx", "único puerto publicado; proxy a la API; cabeceras y CSP", "P05, P07"),
        ("Historial", "Tomcat 9: web1.war (JSP), web2.war (JSF)", "Web 1.0 y 2.0 del mismo flujo; se reconstruyen con el verificador", "P02, P03"),
    ], anchos=[2.2, 4, 8, 2.3], tam=9)
    d.h("3.1 Decisiones que sostienen el resultado", 2)
    d.tabla(["Decisión", "Alternativa descartada", "Por qué"], [
        ("Contrato OpenAPI antes del código", "escribir la API y documentar después", "cliente y API contra el mismo contrato; cada respuesta se valida contra el esquema"),
        ("Reglas en el servidor y en la base, nunca en el cliente", "validar en Angular", "el cliente ayuda; el servidor rechaza 24.555, 150 C, sensor inactivo; la base tiene CHECK y FK"),
        ("Token HS256 propio, sin Spring Security", "Spring Security + JWT", "200 líneas que se explican completas; sin estado; la falta de revocación se declara"),
        ("Rechazar datos anómalos en vez de corregirlos", "redondear, recortar al rango", "corregir en silencio esconde el sensor que falla; el rechazo queda con motivo"),
        ("MQTT con broker local y cliente Paho dentro de la API", "solo HTTP; puente aparte", "lo que usan los dispositivos reales; sin terceros; la API funciona sin broker"),
        ("Migraciones aditivas; rollback de código, no de esquema", "migraciones inversas", "la versión anterior corre sobre el esquema nuevo; los datos se restauran de respaldo"),
        ("Límite de intentos en el controlador, en memoria", "nginx limit_req; filtro genérico", "solo cuenta fallos; sirve sin nginx; con varias instancias haría falta un almacén compartido"),
        ("CSP sin unsafe-inline para scripts", "unsafe-inline", "con unsafe-inline la CSP no protege; costó desactivar el CSS crítico del CLI (H7)"),
    ], anchos=[5, 4, 7.5], tam=9)

    d.h("4. Requisitos y trazabilidad")
    d.tabla(["RF", "Requisito (ficha PR09)", "Dónde se cumple", "Cómo se verificó", "Estado"], [
        ("RF01", "Zonas", "GET /api/zonas; zona en sensores, lecturas y anotaciones", "contrato 30, 31; navegador 17, 18", "VERIFICADO"),
        ("RF02", "Variables con unidad y rango físico", "GET /api/sensores; tabla variable con CHECK", "contrato 07; navegador 03", "VERIFICADO"),
        ("RF03", "Lecturas con instante, valor y procedencia", "POST /api/lecturas; ReglasLectura; lectura.origen", "contrato 12, 17 a 26; navegador 04, 06, 07; JUnit", "VERIFICADO"),
        ("RF04", "Umbrales por sensor", "umbral; ReglasLectura.nivelAlerta", "contrato 07, 16; JUnit de límites", "VERIFICADO"),
        ("RF05", "Historial", "GET /api/lecturas con filtros y paginación; GET /api/telemetria/serie", "contrato 09 a 13, 28; navegador 08, 23", "VERIFICADO"),
        ("RF06", "Alertas, su atención y anotaciones por rol", "alerta en la misma transacción; PATCH /api/alertas/{id}; POST /api/anotaciones con rol del token", "contrato 14 a 16, 39 a 50; navegador 12, 13, 19, 20", "VERIFICADO"),
        ("RF07", "Modelo relacionado", "8 tablas con FK, UNIQUE y CHECK", "consultas antes y después; migraciones idempotentes", "VERIFICADO"),
        ("RF08", "API Web 3.0 documentada", "18 operaciones de openapi.yaml 0.6.0", "84 casos del contrato", "VERIFICADO"),
        ("RF09", "Fuente IoT simulada", "simulador por MQTT y HTTP; evento_iot; dashboard", "mensajes reales en el broker; contrato 65 a 84; navegador 22 a 24; pila Docker", "VERIFICADO"),
    ], anchos=[1.1, 3.4, 5, 4.6, 2.4], tam=8.5)
    d.tabla(["CA", "Criterio C11", "Cómo se demuestra", "Estado"], [
        ("CA01", "Flujo principal completo con cambio persistido", "registrar 25.5 y 38; historial, alerta, atención, anotación; psql antes y después", "VERIFICADO"),
        ("CA02", "Caso inválido rechazado sin alterar datos", "400/422 por no numérico, decimales, rango físico, sensor inexistente; 403 por rol; conteos iguales", "VERIFICADO"),
        ("CA03", "API responde 2xx/4xx según contrato", "84 casos validados contra el esquema", "VERIFICADO"),
        ("CA04", "Evento IoT simulado recibido, tratado y visible", "simulador, broker, API, PostgreSQL, dashboard; anomalías con motivo; desconexión", "VERIFICADO"),
        ("CA05", "Otra persona puede preparar, ejecutar, probar y limpiar", "guía, verify ALL, cleanup, release con sumas", "VERIFICADO en la máquina de desarrollo; PENDIENTE por otro integrante"),
        ("CA06", "Autoría, contribución, límites y cambios de alcance", "commits, bitácora (53 entradas), registros individuales, pendientes declarados", "VERIFICADO"),
    ], anchos=[1.1, 4.5, 7.4, 3.5], tam=8.5)

    d.h("5. Pruebas y verificación integral")
    d.p("Cada incremento dejó un verificador reproducible. En P08 los encadenamos sobre el mismo commit con "
        "./scripts/verify-module.sh ALL: reconstruye P02 desde el commit 832f377 con git worktree y corre su propio "
        "verificador, luego P03 en Tomcat, P05 y P07 con la API y el cliente sueltos, levanta la release en Docker, "
        "comprueba cabeceras y dashboard bajo la CSP, y prueba la recuperación con la base detenida. Resumen de la corrida "
        "del cierre:")
    d.codigo(leer_rel("txt/13_resumen.txt"), tam=8)
    d.tabla(["Nivel", "Qué cubre", "Cuántas", "Evidencia"], [
        ("JUnit 5, Web 2.0", "validadores, límites, permisos", "21", "m03/txt/01_build.txt"),
        ("JUnit 5 + Mockito + MockMvc, API", "reglas, token, ingesta, límite de intentos, cabeceras, controladores", "58", "p07/txt/02_pruebas_api_unitarias.txt"),
        ("Karma + Jasmine, cliente", "servicio de API, interceptor, parámetros", "11", "p07/txt/06_pruebas_frontend.txt"),
        ("Contrato contra la API en marcha", "cada respuesta contra el esquema; conteos en la base", "84 (33 positivos, 51 negativos)", "p07/txt/pruebas_api_resultados.txt"),
        ("Navegador real (Playwright)", "tres roles, errores visibles, alertas, anotaciones, dashboard", "26 Angular + 26 JSF", "p07/txt/recorrido_angular.txt; m03/txt/pruebas_jsf_resultados.txt"),
        ("Protocolo HTTP de Web 1.0 (curl)", "flujo y validaciones del WAR de P02 reconstruido", "18", "m02/txt/16_resumen.txt"),
        ("Seguridad (revisar_seguridad.sh)", "controles sobre el repositorio y la API", "45 VERIFICADO, 1 PENDIENTE", "p07/txt/15_revision_seguridad.txt"),
        ("Release y recuperación", "contenedores, cabeceras, dashboard, base detenida", "2", "txt/06_pila_docker.txt, txt/07_recuperacion.txt"),
    ], anchos=[4, 5.5, 3, 4], tam=8.5)
    d.p("Comprobación positiva y negativa, en un solo lugar: registrar 38 C como observador produce 201, una fila manual y "
        "una alerta ALTA que el responsable atiende con 200; registrar abc, 150, 24.555 o con rol COORDINACION produce "
        "400, 422, 422 y 403 sin tocar la base.")
    d.codigo(leer_rel("p07/txt/pruebas_api_resultados.txt", filtro=lambda l: l[:2] in ("12", "14", "17", "22", "23", "27", "41") or l.startswith("Casos")), tam=7.5)
    d.h("5.1 Recuperación", 2)
    d.codigo(leer_rel("txt/07_recuperacion.txt"), tam=8)
    d.figura(EVID / "img" / "06_dashboard_por_nginx.png", "La release en Docker: dashboard servido por nginx bajo la CSP, con el simulador del contenedor publicando.")
    d.h("5.2 Defectos que encontraron las pruebas", 2)
    d.p("La bitácora tiene 53 entradas con hora, comando y salida. Los que más pesaron, y en todos se corrigió la causa y se "
        "repitió la verificación completa:")
    d.tabla(["Bitácora", "Defecto", "Corrección"], [
        ("28", "Login sin contraseña respondía 401; el contrato dice 400", "validar campos antes de comparar"),
        ("32", "Con la base detenida, POST daba 500 y no 503", "el manejador atiende la excepción de transacción"),
        ("38", "Carrera al atender una alerta", "UPDATE condicional; 0 filas → 409"),
        ("41", "nginx unhealthy aunque servía", "listen [::]:80 y chequeo a 127.0.0.1"),
        ("46", "Caso de duplicado mal planteado; gráfica equivocada en el recorrido", "pruebas corregidas"),
        ("48", "Falsos positivos del script de seguridad", "leer solo líneas de código; reconocer el formato de usuarios"),
        ("49", "docker/.env viejo sin JWT_SECRET rompía el verificador", "el verificador completa el .env"),
        ("51", "CSS crítico inline bloqueado por la CSP", "inlineCritical: false"),
        ("52", "Dos instancias de la API se expulsaban del broker (clientId fijo)", "sesión limpia, id por instancia, suscripción en hilo aparte"),
    ], anchos=[1.6, 8.4, 6.5], tam=8.5)

    d.h("6. Seguridad")
    d.tabla(["Categoría OWASP", "Controles en la release", "Estado"], [
        ("A01 Control de acceso", "token en toda /api; permisos por rol en el servidor; rol desde el token; tema MQTT manda sobre el cuerpo; CORS de un origen", "VERIFICADO"),
        ("A02 Criptografía", "PBKDF2 con sal; HMAC-SHA256 con secreto obligatorio de 32+; comparaciones en tiempo constante", "VERIFICADO; TLS DECLARADO"),
        ("A03 Inyección", "SQL con parámetros con nombre; validación de forma; sin innerHTML; límites de tamaño", "VERIFICADO"),
        ("A04 Diseño", "reglas en servidor y base; transacciones; anomalías registradas; 429 por intentos", "VERIFICADO"),
        ("A05 Configuración", "sin trazas; cabeceras y CSP; server_tokens off; sin actuator; broker con credenciales; secretos obligatorios", "VERIFICADO"),
        ("A06 Componentes", "versiones fijas; árbol de dependencias; Spring Boot 2.7 y Angular 16 fijados por la EE", "DECLARADO; Dependency-Check PENDIENTE"),
        ("A07 Autenticación", "mismo mensaje para usuario y contraseña incorrectos; 429 tras 5 fallos; caducidad 30 min", "VERIFICADO; revocación DECLARADA"),
        ("A08 Integridad", "imágenes desde el código; usuarios sin privilegios; migraciones idempotentes; duplicados IoT; SHA-256 en la release", "VERIFICADO"),
        ("A09 Registro", "rechazos, desconexiones y fallos de acceso registrados sin secretos", "VERIFICADO"),
        ("A10 SSRF", "la API no hace peticiones a URL del usuario", "NO APLICA"),
    ], anchos=[3.2, 9.8, 3.5], tam=8.5)
    d.codigo(leer_rel("p07/txt/15_revision_seguridad.txt", filtro=lambda l: l.startswith("==") or "PENDIENTE" in l or l.startswith("Fallos")), tam=8)
    d.codigo(leer_rel("txt/06_pila_docker.txt", filtro=lambda l: l.startswith(("Server:", "X-", "Content-Security", "Referrer", "Cache-Control", "tarjetas", "errores de consola"))), tam=7.5)

    d.h("7. Despliegue, release y recuperación")
    d.p("La guía completa es docs/p07/despliegue.md: requisitos, configuración sin credenciales reales (docker/.env no se "
        "versiona; JWT_SECRET, IOT_CLAVE y MQTT_* son obligatorios), arranque, comprobación, operación, respaldo, "
        "actualización y rollback con disparadores. Comprobada en Windows 11 con Docker Desktop; Linux y macOS "
        "NO_VERIFICADO. La release 1.0.0 la construye scripts/release.sh: la API (api-spring.jar), web2.war, el cliente "
        "compilado, sql/, docker/, los scripts de verificación, las guías y SHA256SUMS.txt; está publicada en GitHub "
        "Releases con la etiqueta v1.0.0 y las mismas sumas. Los datos de prueba son la semilla sql/02_seed.sql y el "
        "simulador; cleanup.sh borra solo lo que crean las pruebas.")
    d.codigo(leer_rel("txt/08_release.txt"), tam=8)

    d.h("8. Trazabilidad de contribuciones")
    d.tabla(["Integrante", "Responsabilidad (acta)", "Dónde se ve"], [
        ("Alejandro Pacheco Luna (zywoxxx)", "evidencia y documentación; integración en el repositorio", "36 commits a nombre de la cuenta integradora, bitácora, verificadores, documentos de entrega, registros individuales"),
        ("Juan Pablo Kuri Ricardez (juankuri)", "desarrollo web", "cliente Angular y nginx; P07_KURI_JUANPABLO, P08_KURI_JUANPABLO"),
        ("Pedro García Padilla (pedro-gar-pad)", "datos", "esquema, migraciones, respaldo y rollback; P07_GARCIA_PEDRO, P08_GARCIA_PEDRO"),
        ("Ariadna Trejo Alvarez (ariadna-19)", "evidencia y documentación", "lista OWASP, tabla de defectos, índices; P07_TREJO_ARIADNA, P08_TREJO_ARIADNA"),
    ], anchos=[4.5, 4.5, 7.5], tam=9)
    d.p("Límite declarado: los commits están a nombre de una sola cuenta porque la integración se hizo desde una máquina; "
        "la contribución de cada integrante se documenta en sus registros individuales y en la bitácora, no en el "
        "historial de git.")

    d.h("9. Relación con la rúbrica R08")
    d.tabla(["Criterio", "Pts", "Dónde está"], [
        ("Integración del proyecto: componentes conectados y alcance cumplido", "3", "secciones 2 a 4; txt/13_resumen.txt; txt/06_pila_docker.txt"),
        ("Funcionamiento técnico: recorrido reproducible y manejo de errores", "3", "sección 5; docs/p08/demostracion.md; txt/07_recuperacion.txt; p07/txt/pruebas_api_resultados.txt"),
        ("Documentación, repositorio y trazabilidad: README, informe y commits", "2", "README; este informe; git log; bitácora; INDICE.md"),
        ("Informe y presentación: síntesis técnica y demostración", "2", "este documento; P08_EQUIPO_01_presentacion.pptx; guion de demostración"),
        ("Defensa individual: explicación y resolución de preguntas", "3", "P08_APELLIDO_NOMBRE de cada integrante; preguntas preparadas en demostracion.md"),
        ("Reflexión final: aprendizajes, límites y mejoras", "1", "sección 11; sección 5 de cada registro individual"),
    ], anchos=[7.5, 1.2, 7.8], tam=9)

    d.h("10. Lo que no está verificado o queda pendiente")
    d.tabla(["Asunto", "Estado", "Nota"], [
        ("TLS en nginx y en el broker", "DECLARADO", "laboratorio en localhost"),
        ("Despliegue en Linux/macOS", "NO_VERIFICADO", "solo Windows 11"),
        ("Concurrencia y carga", "NO_VERIFICADO", "protección por construcción en el cambio de estado"),
        ("Caducidad real del token", "NO_VERIFICADO", "probada con reloj fijo en JUnit"),
        ("OWASP Dependency-Check", "PENDIENTE", "necesita descargar la base NVD"),
        ("Reproducción por otro integrante en máquina limpia (CA05)", "PENDIENTE", ""),
        ("Confirmación del facilitador en F02", "PENDIENTE", "no se afirma que esté confirmada"),
    ], anchos=[7, 3, 6.5], tam=9)

    d.h("11. Conclusiones")
    d.vinetas([
        "Lo que funcionó: construir cada incremento sobre el commit de cierre del anterior, con el mismo modelo y la misma base, hizo que la evolución Web 1.0 a 4.0 fuera acumulativa y no cuatro proyectos. El contrato primero evitó discusiones entre cliente y API. Un verificador por incremento y uno integral al cierre convirtieron 'funciona en mi máquina' en una corrida con resultado por módulo.",
        "Lo que costó: los dos defectos que solo aparecieron al desplegar en Docker (CSP y clientId MQTT) muestran que verificar la API suelta no sustituye a verificar la pila completa; por eso P08 incluye las dos. Windows añadió fricción (Tomcat bloquea jars; Karma necesita el navegador de Playwright).",
        "Límites: sin TLS; token sin revocación; usuarios en archivo; límite de intentos en memoria; sin pruebas de carga; Dependency-Check no ejecutado; reproducción por otro integrante pendiente; F02 sin confirmación registrada.",
        "Mejoras propuestas, en orden: tabla de usuarios con alta por coordinación; TLS en nginx y broker; retención de evento_iot; límite de intentos compartido si hubiera varias instancias; Dependency-Check en el verificador; correr verify ALL en una máquina limpia de otro integrante.",
    ])

    d.h("Anexo. Comandos")
    d.codigo("git clone https://github.com/zywoxxx/dsw-p02-monitoreo-huerto.git && cd dsw-p02-monitoreo-huerto && git checkout v1.0.0\n"
             "cp docker/.env.example docker/.env            # y reemplazar los valores\n"
             "docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build      # http://localhost\n"
             "./scripts/verify-module.sh ALL                # verificacion integral (30 a 45 min)\n"
             "./scripts/release.sh 1.0.0                    # reconstruye release/huerto-1.0.0.zip\n"
             "./scripts/cleanup.sh")
    d.guardar(ENTREGA / "P08_EQUIPO_01.docx")


def _portada_individual(d, nombre, matricula, cuenta, rol):
    d.portada("P08. Defensa individual y reflexión final", "Proyecto integrador PR09, release 1.0.0", (nombre,))
    d.h("1. Datos")
    d.tabla(["", ""], [
        ("Estudiante", nombre), ("Matrícula", matricula), ("Cuenta de GitHub", cuenta), ("Equipo", "DSW-E01"),
        ("Proyecto", "PR09 - Monitoreo de huerto o ambiente, release 1.0.0"),
        ("Actividad", "P08 - Proyecto integrador final y defensa (R08: defensa individual 3 pts, reflexión 1 pt)"),
        ("Responsabilidad en el acta", rol),
        ("Repositorio", "github.com/zywoxxx/dsw-p02-monitoreo-huerto"),
    ], anchos=[5, 11.5])


def _nota_commits(d):
    d.p("Los commits del repositorio están a nombre de la cuenta que integró (zywoxxx, Alejandro Pacheco Luna); mi "
        "contribución se ve en los archivos que indico, en la bitácora y en mis registros de P07 y P08. Este registro es "
        "solo mío.")


def individual_alejandro():
    d = Doc("DSW-19559 · P08 · Defensa individual · Alejandro Pacheco Luna")
    _portada_individual(d, "Alejandro Pacheco Luna", "zs23020602", "zywoxxx", "Evidencia y documentación; integración en el repositorio")
    d.h("2. Qué hice en el proyecto")
    d.tabla(["Incremento", "Mi parte", "Dónde se ve"], [
        ("P02 a P03", "estructura del repositorio, verificadores M02 y M03, evidencia anonimizada, documentos de entrega", "scripts/verify-module.sh, docs/evidencia, docs/p03"),
        ("P04 a P05", "contrato OpenAPI, pruebas del contrato y del navegador, pila Docker con nginx", "docs/p04/openapi.yaml, scripts/verify-m04.sh, docker/"),
        ("P06", "integración de la fuente IoT (simulador, broker, ingesta, dashboard) y su verificación", "api-spring/.../telemetria, scripts/simulador_iot.py, docs/p06"),
        ("P07", "lista OWASP, límite de intentos, cabeceras y CSP, secretos obligatorios, guía de despliegue", "docs/p07, scripts/revisar_seguridad.sh"),
        ("P08", "verificador integral ALL, release 1.0.0, informe técnico, guion de demostración", "scripts/verify-all.sh, scripts/release.sh, docs/p08"),
    ], anchos=[2.2, 8.3, 6], tam=9)
    d.h("3. Tres decisiones que defiendo")
    d.p("Verificar el historial, no solo el estado final. P02 ya no está en el árbol actual porque P03 sustituyó el WAR en "
        "el mismo pom. Para que la trazabilidad fuera de verdad desde la delimitación hasta la liberación, el verificador "
        "integral reconstruye P02 desde el commit 832f377 con git worktree y corre su propio verify-module.sh M02 contra la "
        "base actual. La alternativa era declararlo como evidencia conservada; preferí ejecutarlo, porque la guía pide que "
        "el producto se reconstruya con los comandos declarados.")
    d.p("Rechazar en lugar de corregir. Desde P02, 24.555 se rechaza en vez de redondearse; en P06 lo mismo con la "
        "telemetría, y el rechazo queda con motivo en evento_iot. Redondear o recortar produce datos limpios que esconden "
        "un sensor mal calibrado. Lo defiendo con el riesgo principal de F02: presentar simulación como medición real; "
        "corregir en silencio es una forma de eso.")
    d.p("Rollback de código, no de esquema. Las migraciones agregan y son idempotentes; la versión anterior corre sobre el "
        "esquema nuevo. Volver atrás es git checkout del commit anterior y reconstruir imágenes; los datos se restauran de "
        "un respaldo solo si hace falta. Una migración inversa que borre evento_iot destruiría datos por un problema de "
        "código.")
    d.h("4. Un error que encontré con mis pruebas")
    d.p("Al comprobar la release en Docker, el dashboard mostraba 0 de 5 dispositivos en línea aunque el simulador "
        "publicaba. El registro de la API decía 'Timed out as no activity' y luego 'No fue posible suscribirse'. Dos causas: "
        "el cliente MQTT usaba un identificador fijo con sesión persistente, así que la API de Docker y la de las pruebas "
        "locales se expulsaban entre sí en el broker; y la suscripción se hacía dentro del callback de conexión, que espera "
        "el SUBACK por el mismo hilo y se bloquea. Corrección: sesión limpia, identificador por instancia y suscripción en "
        "un hilo aparte (bitácora 52). No se había visto porque el verificador de P06 levanta una sola instancia. Por eso "
        "el verificador integral incluye la pila completa.")
    d.codigo(leer_rel("txt/13_resumen.txt"), tam=8)
    d.h("5. Preguntas que espero")
    d.vinetas([
        "Por qué no usaron Spring Security: el acta fija tres roles y un token sin estado; TokenService y TokenFilter se explican línea por línea; lo que se pierde (revocación) está declarado.",
        "Qué pasa si se cae la base: 503, no 500; la API no se reinicia; al volver responde 200 en segundos (txt/07_recuperacion.txt).",
        "Cómo saben que la evidencia corresponde al código: cada resumen lleva el commit; el verificador integral exige árbol limpio; la release lleva sumas SHA-256.",
        "Qué no está verificado: TLS, Dependency-Check, concurrencia, Linux, reproducción por otro integrante, F02.",
    ])
    d.h("6. Reflexión final")
    d.p("Aprendizajes: la evolución Web 1.0 a 4.0 se entiende mejor construyéndola sobre el mismo problema; el flujo "
        "registrar-alertar-anotar es el mismo en JSP, JSF, Angular y MQTT, y lo que cambia es dónde vive el estado y quién "
        "valida. Aprendí a escribir el contrato antes que el código, a tratar la evidencia como salida de un script y no "
        "como capturas, y a declarar lo pendiente sin maquillarlo.")
    d.p("Límites: el proyecto corre en una sola máquina, sin TLS, con usuarios en un archivo y sin pruebas de carga. La "
        "integración la hice yo desde mi cuenta, lo que deja la contribución de los demás fuera del historial de git. P06 "
        "y P07 se hicieron el mismo día, con P06 fuera de plazo; está en la bitácora y no lo oculto.")
    d.p("Mejoras: tabla de usuarios con alta por coordinación; TLS en nginx y en el broker; que cada integrante haga "
        "commits desde su cuenta y corra verify ALL en su máquina; Dependency-Check en el verificador; retención para "
        "evento_iot.")
    _nota_commits(d)
    d.guardar(ENTREGA / "P08_PACHECO_ALEJANDRO.docx")


def individual_juan_pablo():
    d = Doc("DSW-19559 · P08 · Defensa individual · Juan Pablo Kuri Ricardez")
    _portada_individual(d, "Juan Pablo Kuri Ricardez", "zs23004690", "juankuri", "Desarrollo web")
    d.h("2. Qué hice en el proyecto")
    d.tabla(["Incremento", "Mi parte", "Dónde se ve"], [
        ("P02 y P03", "vistas JSP y luego Facelets con PrimeFaces: formulario de lectura con AJAX, mensajes sin redondeo, tablas con filtros y paginación", "src/main/webapp; docs/p03/arquitectura.md"),
        ("P04 y P05", "cliente Angular: acceso, lecturas con filtros, alertas con botones de atender y reabrir, anotaciones con contador; servicio de API e interceptor del token", "frontend-angular/src/app"),
        ("P06", "dashboard IoT: tarjetas por dispositivo con estado en palabras, gráfica SVG con umbral, bitácora con filtros; consulta cada 5 s", "frontend-angular/src/app/dashboard"),
        ("P07 y P08", "nginx: server_tokens off, cabeceras, CSP sin unsafe-inline para scripts; comprobación del cliente bajo la CSP en la pila Docker", "frontend-angular/nginx.conf; txt/06_pila_docker.txt"),
    ], anchos=[2.2, 8.3, 6], tam=9)
    d.h("3. Decisiones que defiendo")
    d.p("El cliente no valida reglas del huerto; solo ayuda. Cada 400, 404 y 422 que ve el usuario viene de la API, y el "
        "recorrido en navegador lo comprueba. Si el cliente validara, tendríamos dos copias de las reglas que se "
        "desincronizan; además, cualquiera puede saltarse el cliente con curl.")
    d.p("Dashboard por consulta periódica y no por WebSocket ni MQTT en el navegador. Con cinco dispositivos y un dato cada "
        "5 s, pedir el estado a la API cada 5 s basta y usa el mismo token y los mismos endpoints que el resto; conectar "
        "el navegador al broker habría obligado a darle credenciales del broker.")
    d.p("CSP con script-src 'self' y sin unsafe-inline. Angular compilado no necesita scripts en línea; sí necesita estilos "
        "en línea, por eso style-src lleva unsafe-inline y script-src no. El costo fue el hallazgo H7: el CLI incrusta el "
        "CSS crítico con un onload en línea; se desactivó inlineCritical en vez de relajar la política.")
    d.h("4. Un error que encontramos al probar")
    d.p("Con la CSP activa, la consola marcaba 'Executing inline event handler violates the following Content Security "
        "Policy directive' y la hoja de estilos global no cargaba. El index.html compilado traía onload=\"this.media='all'\". "
        "Corrección en angular.json (producción): inlineCritical: false. Se reconstruyó la imagen y el recorrido por nginx "
        "terminó sin errores de consola (bitácora 51).")
    d.codigo(leer_rel("txt/06_pila_docker.txt", filtro=lambda l: l.startswith(("Server:", "Content-Security", "X-Frame", "tarjetas", "errores de consola"))), tam=7.5)
    d.h("5. Preguntas que espero")
    d.vinetas([
        "Por qué Angular con NgModule y no standalone: Angular 16 fijado por la EE; NgModule es lo que la bibliografía del curso explica y lo que el equipo conocía.",
        "Por qué el token va en sessionStorage: se pierde al cerrar la pestaña; el cliente no lo expone en la URL; la CSP y el escape de Angular reducen el XSS que podría leerlo.",
        "Qué pasa si la API no responde: el cliente muestra un mensaje de servicio no disponible y no deja datos a medias.",
    ])
    d.h("6. Reflexión final")
    d.p("Aprendizajes: hacer el mismo formulario en JSP, JSF y Angular me enseñó que la vista cambia mucho y las reglas "
        "nada; lo valioso es que las reglas vivan en un solo lugar. Aprendí a leer una CSP y a probar el cliente como lo ve "
        "el usuario, con el navegador real, en vez de confiar en ng serve.")
    d.p("Límites: no hice pruebas de accesibilidad ni de rendimiento del cliente; la gráfica es SVG propia y no escala a "
        "miles de puntos; no probé con otro origen para la API.")
    d.p("Mejoras: componentes standalone y signals si se actualiza Angular; WebSocket para el dashboard si creciera el "
        "número de dispositivos; pruebas de accesibilidad con axe.")
    _nota_commits(d)
    d.guardar(ENTREGA / "P08_KURI_JUANPABLO.docx")


def individual_pedro():
    d = Doc("DSW-19559 · P08 · Defensa individual · Pedro Garcia Padilla")
    _portada_individual(d, "Pedro Garcia Padilla", "zs23004733", "pedro-gar-pad", "Datos")
    d.h("2. Qué hice en el proyecto")
    d.tabla(["Incremento", "Mi parte", "Dónde se ve"], [
        ("P02", "modelo de siete entidades con CHECK, FK y UNIQUE; semilla ficticia; consultas de verificación; limpieza selectiva", "sql/01_schema.sql, 02_seed.sql, 03_consultas_verificacion.sql, 99_cleanup.sql; docs/modelo-datos.md"),
        ("P04 y P05", "repositorios con SQL parametrizado; migración sql/04 (atendida_en, atendida_por) idempotente; UPDATE condicional para el cambio de estado", "api-spring/.../*Repository.java; sql/04"),
        ("P06", "tabla evento_iot con FK a sensor y lectura, índices por dispositivo y estado; migración sql/05; detección de duplicados", "sql/05_p06_evento_iot.sql"),
        ("P07 y P08", "respaldo y rollback en la guía; comprobación de que los casos negativos no cambian la base; prueba de recuperación con la base detenida", "docs/p07/despliegue.md; txt/07_recuperacion.txt"),
    ], anchos=[2.2, 8.3, 6], tam=9)
    d.h("3. Decisiones que defiendo")
    d.p("Restricciones en la base y no solo en la API. CHECK en origen, nivel, transporte y estado, FK en todas las "
        "relaciones y UNIQUE donde aplica. Si algún día otra aplicación escribe en la misma base, las reglas mínimas "
        "siguen valiendo; y en las pruebas, los conteos antes y después demuestran que un 400 no deja rastro.")
    d.p("Migraciones aditivas e idempotentes con IF NOT EXISTS. Se pueden correr varias veces, el verificador las aplica "
        "dos veces seguidas, y la versión anterior del código funciona sobre el esquema nuevo. Por eso el rollback es de "
        "código: una migración inversa destruiría evento_iot o la atención de alertas por un problema de software.")
    d.p("El dispositivo IoT es sensor.codigo. Ya teníamos código, zona, variable y estado; otra tabla habría duplicado "
        "datos y obligado a mantener dos registros.")
    d.h("4. Un defecto que revisé")
    d.p("Con QoS 1 el broker puede entregar el mismo mensaje dos veces; sin control serían lecturas y alertas dobles. La "
        "ingesta busca un evento aceptado con el mismo dispositivo e instante antes de insertar, y el contrato tiene un "
        "caso que reenvía el mismo mensaje y espera 422 'duplicado'. En la primera corrida de P06 ese caso estaba mal "
        "planteado y se aceptaba; se corrigió la prueba, no el código, y ahora falla si alguien quita la comprobación.")
    d.codigo(leer_rel("txt/07_recuperacion.txt"), tam=8)
    d.h("5. Preguntas que espero")
    d.vinetas([
        "Por qué TIMESTAMPTZ: el instante del dispositivo llega en UTC y el servidor puede estar en otra zona; sin zona horaria los datos se desfasan.",
        "Por qué no hay tabla de usuarios: el acta limita el modelo a siete entidades; los usuarios ficticios viven en un archivo con hash; es la primera mejora propuesta.",
        "Qué pasa si se cae la base: 503, no 500, y al volver la API responde sin reiniciar; las transacciones no dejan lecturas sin su alerta.",
    ])
    d.h("6. Reflexión final")
    d.p("Aprendizajes: diseñar el modelo una sola vez y hacerlo crecer solo con migraciones aditivas fue lo que permitió "
        "que seis incrementos usaran la misma base. Aprendí que una prueba de persistencia vale más que una captura: el "
        "conteo antes y después dice si la regla se cumplió.")
    d.p("Límites: no hice pruebas de concurrencia ni de carga; no hay política de retención para evento_iot; el respaldo "
        "es manual.")
    d.p("Mejoras: tabla de usuarios; particionar lectura y evento_iot por mes si el volumen crece; respaldo automático "
        "con pg_dump programado; pruebas de concurrencia sobre el cambio de estado.")
    _nota_commits(d)
    d.guardar(ENTREGA / "P08_GARCIA_PEDRO.docx")


def individual_ariadna():
    d = Doc("DSW-19559 · P08 · Defensa individual · Ariadna Trejo Alvarez")
    _portada_individual(d, "Ariadna Trejo Alvarez", "zs23004746", "ariadna-19", "Evidencia y documentación")
    d.h("2. Qué hice en el proyecto")
    d.tabla(["Incremento", "Mi parte", "Dónde se ve"], [
        ("P02 a P05", "acta del proyecto y selección F02; matrices de trazabilidad por incremento; índices de evidencia frente a cada rúbrica; revisión de los documentos de entrega", "docs/acta-proyecto.md, docs/F02-seleccion-proyecto.md, docs/p0x/trazabilidad-*.md, docs/p0x/evidencia/INDICE.md"),
        ("P06", "trazabilidad R06 y verificación: estados VERIFICADO, NO_VERIFICADO y PENDIENTE declarados por separado", "docs/p06/trazabilidad-r06.md, docs/p06/verificacion.md"),
        ("P07", "revisión de la lista OWASP contra el código, tabla de defectos, índice R07, revisión de la evidencia anonimizada", "docs/p07/lista-owasp.md, pruebas.md, evidencia/INDICE.md"),
        ("P08", "índice de evidencia frente a R08; revisión de que el informe no afirme nada sin archivo que lo respalde; guion de demostración", "docs/p08/evidencia/INDICE.md; docs/p08/demostracion.md"),
    ], anchos=[2.2, 8.3, 6], tam=9)
    d.h("3. Decisiones que defiendo")
    d.p("Declarar por separado lo verificado, lo no verificado y lo pendiente. En cada incremento hay una sección con lo "
        "que no se probó y por qué. Es más trabajo que escribir 'todo funciona', pero es lo único que permite que otra "
        "persona sepa qué puede confiar y qué tiene que repetir; la guía de la EE lo exige y la rúbrica lo premia.")
    d.p("Evidencia regenerable y anonimizada, no capturas sueltas. Toda la evidencia la produce el verificador y un script "
        "la anonimiza antes de versionarla. Una captura a mano no se puede repetir; con el verificador la carpeta se "
        "regenera completa y lleva el commit al que corresponde.")
    d.p("Un índice por rúbrica. Cada criterio de R02 a R08 tiene su tabla con la evidencia, el archivo y el estado. Es lo "
        "que hace que quien evalúa no tenga que buscar.")
    d.h("4. Un defecto que revisé")
    d.p("Al pasar la lista de seguridad por primera vez, el script marcó dos fallos que no eran: un comodín de CORS en un "
        "comentario y el formato del archivo de usuarios. Lo importante fue no tocar el código para callar al script, "
        "sino corregir el script para que leyera solo líneas de código y reconociera el formato real. Quedó en la tabla "
        "de defectos (bitácora 48).")
    d.codigo(leer_rel("p07/txt/15_revision_seguridad.txt", filtro=lambda l: "CORS" in l or "usuarios.properties" in l or l.startswith("Fallos")), tam=8)
    d.h("5. Preguntas que espero")
    d.vinetas([
        "Cómo se sabe que la evidencia es de este código: cada resumen lleva el commit y la fecha; el verificador integral exige árbol limpio.",
        "Qué se hizo con el riesgo principal de F02: la procedencia está en la base con CHECK desde P02, visible en cada vista, y los datos anómalos se rechazan con motivo en vez de corregirse.",
        "Por qué P06 se entregó fuera de plazo: se hizo el 27 de noviembre, una semana después del cierre; está en la bitácora y en el documento de P06; se entregó por recuperación.",
    ])
    d.h("6. Reflexión final")
    d.p("Aprendizajes: documentar no es describir lo que ya funciona, es comprobar que lo que se afirma tiene un archivo "
        "detrás. Aprendí a leer una rúbrica como una lista de evidencia que hay que producir, y a escribir lo pendiente "
        "con la misma claridad que lo logrado.")
    d.p("Límites: no reproduje el proyecto en una máquina limpia; es justo el pendiente CA05 que aparece en todos los "
        "incrementos y que debí cerrar yo. No escribí código.")
    d.p("Mejoras: que la reproducción en máquina limpia sea parte del cierre de cada incremento y no un pendiente; "
        "registrar la confirmación de F02 en cuanto llegue; que cada integrante haga sus commits desde su cuenta para que "
        "la contribución se vea también en el historial.")
    _nota_commits(d)
    d.guardar(ENTREGA / "P08_TREJO_ARIADNA.docx")


if __name__ == "__main__":
    equipo()
    individual_alejandro()
    individual_juan_pablo()
    individual_pedro()
    individual_ariadna()
