"""
generar_entrega_p06.py - Arma el documento de entrega de P06 (docs/entrega/P06_EQUIPO_01.docx) con los diagramas
de docs/p06/diagramas/ y la evidencia de docs/p06/evidencia/. Reutiliza el formato de generar_entrega_p04.py.
Uso: python scripts/generar_entrega_p06.py
"""
from pathlib import Path

import generar_entrega_p04 as base
from generar_entrega_p04 import Doc

ROOT = Path(__file__).resolve().parent.parent
DIAG = ROOT / "docs" / "p06" / "diagramas"
IMG = ROOT / "docs" / "p06" / "evidencia" / "img"
ENTREGA = ROOT / "docs" / "entrega"

base.TXT = ROOT / "docs" / "p06" / "evidencia" / "txt"
base.FECHA = "Orizaba, Ver., 27 de noviembre de 2026"


def equipo():
    d = Doc("DSW-19559 · P06 · Equipo DSW-E01 · PR09 Monitoreo de huerto o ambiente")
    d.portada("P06. Web 4.0: IoT simulado, dashboard y datos",
              "Quinto incremento del proyecto PR09",
              ("Alejandro Pacheco Luna", "Juan Pablo Kuri Ricardez", "Ariadna Trejo Álvarez", "Pedro García Padilla"))

    d.h("Contenido")
    for linea in ("1. Qué entregamos", "2. De dónde partimos", "3. La fuente IoT simulada", "4. Esquema de telemetría",
                  "5. Frecuencia, datos anómalos, desconexión y seguridad", "6. Persistencia: qué se guarda y dónde",
                  "7. Dashboard", "8. Decisiones del equipo y alternativas", "9. Despliegue", "10. Pruebas y evidencia",
                  "11. Problemas que tuvimos", "12. Relación con la rúbrica R06", "13. Limitaciones y pendientes", "Anexo. Comandos"):
        d.p(linea, despues=1)
    d.salto()

    d.h("1. Qué entregamos")
    d.p("Este documento acompaña al repositorio del equipo y describe el quinto incremento del PR09, el de Web 4.0. La "
        "ficha dejaba para esta etapa el RF09: una fuente IoT simulada que publique lecturas periódicas etiquetadas como "
        "simuladas, con dispositivo, instante, variable, unidad y valor. Eso es lo que hay: un simulador que publica por "
        "MQTT a un broker local, una API que recibe, valida y guarda en PostgreSQL, y un dashboard en Angular que muestra "
        "el estado de cada dispositivo, la serie temporal y la bitácora de lo que llegó, se aceptó o se rechazó.")
    d.p("Declaramos de entrada una cosa sobre las fechas: P06 cerró en Eminus el 20 de noviembre y este trabajo se "
        "terminó el 27. Se entrega por la vía de recuperación que fija la política del curso; no se alteró ninguna fecha "
        "ni evidencia.")
    d.tabla(["Elemento", "Dónde está"], [
        ("Simulador o fuente", "scripts/simulador_iot.py; contenedor simulador (perfil iot de docker-compose)"),
        ("Broker MQTT local con autenticación", "docker/mosquitto/ (servicio mqtt)"),
        ("API: recepción MQTT, ingesta HTTP, tratamiento, consultas del dashboard", "api-spring/src/main/java/.../telemetria/"),
        ("Persistencia: lecturas simuladas, alertas y bitácora evento_iot", "sql/05_p06_evento_iot.sql, sql/01_schema.sql"),
        ("Dashboard Angular", "frontend-angular/src/app/dashboard/"),
        ("Contrato OpenAPI 0.6.0 (18 operaciones) y catálogo", "docs/p04/openapi.yaml, docs/p06/endpoints.md"),
        ("Diagrama, arquitectura y registro de decisiones", "docs/p06/arquitectura.md, docs/p06/diagramas/"),
        ("Evidencia reproducible e índice frente a R06", "docs/p06/evidencia/, verify-module.sh P06"),
        ("README y bitácora", "README.md sección 10; docs/bitacora.md entradas 43 a 47"),
    ], anchos=[8.5, 8])

    d.h("2. De dónde partimos")
    d.p("El commit de partida es b74d5d5, el cierre de P05 con la pila completa en Docker. No cambiamos nada de lo que "
        "había: las siete tablas, las reglas del huerto, los tres roles, el token, las 13 operaciones del contrato ni las "
        "vistas. Todo lo de P06 es añadido. Las lecturas que llegan de la fuente se guardan con origen = 'simulado', una "
        "columna que existe desde P02 precisamente para esto y que hasta ahora solo usaba la semilla.")

    d.h("3. La fuente IoT simulada")
    d.figura_apaisada(DIAG / "01_flujo_iot.png", "Del simulador al dashboard: broker, API, PostgreSQL y cliente.")
    d.tabla(["Pieza", "Qué hace"], [
        ("Simulador (Python, paho-mqtt)", "Una ronda por dispositivo cada N segundos (5 por omisión); paseo aleatorio alrededor de un valor típico por variable; con probabilidad configurable emite datos anómalos (fuera del umbral, fuera del rango físico, tres decimales, instante futuro, dispositivo desconocido, texto en vez de número). Publica en huerto/telemetria/<dispositivo> con QoS 1 y deja una última voluntad en huerto/estado/<dispositivo>. Con --modo http hace POST a la API"),
        ("Broker (Mosquitto 2 en Docker)", "Sin acceso anónimo; usuario y contraseña de docker/.env; el archivo de contraseñas se genera al arrancar, así que el repositorio no guarda ni la contraseña ni su hash; límite de 4 KB por mensaje"),
        ("MqttSuscriptor (Paho dentro de la API)", "Suscrito a huerto/telemetria/+ y huerto/estado/+; reconecta solo; si no hay broker la API sigue sirviendo y lo registra"),
        ("POST /api/telemetria", "Misma validación que MQTT para dispositivos que no hablan MQTT; se autentica con la cabecera X-Clave-Dispositivo, no con el token de una persona"),
        ("IngestaService", "Forma → dispositivo registrado y activo → variable y unidad del sensor → duplicado → rango físico → lectura simulada + alerta si sale del umbral. Todo queda en evento_iot"),
        ("TelemetriaService", "Estado por dispositivo (en línea, sin señal, desconectado), bitácora paginada y serie temporal"),
    ], anchos=[4.5, 12], tam=9)

    d.h("4. Esquema de telemetría")
    d.codigo('{ "dispositivo": "SEN-A-TEMP-01",          codigo del sensor registrado (tabla sensor)\n'
             '  "instante":    "2026-11-20T11:59:50Z",   reloj del dispositivo, ISO-8601 UTC\n'
             '  "variable":    "Temperatura ambiente",   debe ser la del sensor\n'
             '  "unidad":      "C",                      debe ser la del sensor\n'
             '  "valor":       "24.37" }                 texto numerico, maximo 2 decimales (no se redondea)')
    d.p("Es el mismo JSON por MQTT y por HTTP. El dispositivo es el código del sensor: el registro de dispositivos ya "
        "existía desde P02 y no hizo falta otra tabla. Por MQTT el nombre del tema manda sobre el cuerpo, así que un "
        "dispositivo no puede publicar a nombre de otro. El instante del dispositivo se guarda como instante de la "
        "lectura; el del servidor queda en la bitácora. El valor viaja como texto para que la API decida: 24.375 se "
        "rechaza por tener tres decimales, igual que en la captura manual.")

    d.h("5. Frecuencia, datos anómalos, desconexión y seguridad")
    d.figura_apaisada(DIAG / "02_tratamiento.png", "Tratamiento de un mensaje: el orden de las comprobaciones y a dónde va cada resultado.")
    d.tabla(["Tema", "Cómo lo resolvimos", "Cómo se comprobó"], [
        ("Frecuencia", "El simulador publica cada IOT_INTERVALO s (5). La API conoce ese intervalo y marca SIN_SENAL al pasar 3 × intervalo (15 s) sin mensaje. El dashboard consulta cada 5 s. Una caída se ve en pantalla en menos de 20 s", "GET /api/telemetria/estado; captura del dashboard con el simulador detenido"),
        ("Datos anómalos", "No se descartan: quedan en evento_iot como rechazados con el valor tal cual y el motivo. Diez motivos: campo ausente, no numérico, más de dos decimales, instante no ISO, instante futuro (> 5 min), instante de hace > 24 h, dispositivo no registrado, sensor inactivo, variable o unidad ajena, duplicado, fuera del rango físico. Fuera del umbral no es anómalo: es válido y genera alerta", "8 casos de 422 del contrato; bitácora filtrada en el dashboard"),
        ("Desconexión", "Tres casos: el dispositivo se corta sin despedirse (el broker publica su última voluntad → DESCONECTADO); deja de enviar (SIN_SENAL por tiempo); el broker se cae (la API sigue, reconecta sola y registra un evento del sistema)", "última voluntad capturada en el broker; prueba con docker stop/start del broker"),
        ("Seguridad", "Broker sin anónimos; clave de dispositivo distinta del token para HTTP, comparada en tiempo constante; tema manda sobre cuerpo; mensajes de más de 2 KB descartados; SQL parametrizado; origen simulado visible siempre (el riesgo declarado en F02)", "publicación anónima rechazada; 401 sin clave; contrato"),
    ], anchos=[2.6, 9, 4.9], tam=9)

    d.h("6. Persistencia: qué se guarda y dónde")
    d.tabla(["Tabla", "Uso en P06"], [
        ("evento_iot (nueva)", "Un renglón por mensaje recibido: dispositivo, transporte (mqtt, http, sistema), estado (aceptado, rechazado, desconexion), motivo, variable, unidad, valor recibido tal cual, instante del dispositivo y del servidor; FK a sensor y a lectura"),
        ("lectura", "Cada mensaje aceptado: origen = 'simulado', registrado_en = instante del dispositivo, observación '[iot] <transporte> <dispositivo>'"),
        ("alerta", "Igual que para la captura manual; el responsable la atiende desde P05"),
        ("sensor, variable, umbral", "Registro de dispositivos, rango físico y umbral operativo; sin cambios"),
    ], anchos=[3.5, 13], tam=9)
    d.p("La migración sql/05 crea la tabla con IF NOT EXISTS, se puede correr varias veces y no toca filas; el "
        "verificador la aplica dos veces seguidas y comprueba la tabla en information_schema. El estado EN_LINEA / "
        "SIN_SENAL no se guarda: se calcula al consultar con el reloj del servidor, así nunca queda viejo.")

    d.h("7. Dashboard")
    d.figura(IMG / "21_dashboard.png", "Dashboard con el simulador recién detenido: estado de la fuente, tarjetas por dispositivo (sin señal), serie con umbral y bitácora.")
    d.figura(IMG / "22_dashboard_rechazados.png", "Bitácora filtrada a rechazados: cada dato anómalo con su valor y el motivo.")
    d.figura(IMG / "23_dashboard_desconexiones.png", "Bitácora filtrada a desconexiones: la última voluntad publicada por el broker.")
    d.p("El dashboard no recibe MQTT: cada 5 s pide a la API el estado de la fuente, los dispositivos, la bitácora y la "
        "serie del sensor elegido, con el mismo token y los mismos endpoints que el resto del cliente. Los estados son "
        "cinco y se muestran en palabras: en línea, sin señal (con los segundos), desconectado, sin datos, inactivo. La "
        "gráfica es SVG propio: línea, puntos (verde en rango, rojo con alerta, azul captura manual) y las dos líneas "
        "del umbral.")

    d.h("8. Decisiones del equipo y alternativas")
    d.tabla(["#", "Decisión", "Alternativas", "Por qué"], [
        ("D18", "MQTT con broker local como canal principal, más ingesta HTTP", "Solo HTTP; lectura periódica desde el cliente; WebSocket", "MQTT es lo que usan los dispositivos reales y lo que el módulo pide entender (publicación/suscripción, QoS, última voluntad). Sin infraestructura de terceros. El POST queda para dispositivos sencillos y para probar con curl; la validación es la misma"),
        ("D19", "Cliente MQTT dentro de la API (Paho)", "Un puente aparte; Spring Integration MQTT", "El puente obliga a un cuarto proceso y una credencial más; Spring Integration es mucha abstracción para un tema. Paho son 100 líneas, reconecta solo y la API funciona sin broker"),
        ("D20", "Tabla evento_iot aparte de lectura", "Guardar solo lo aceptado; una columna 'rechazado' en lectura", "Lo rechazado no es una lectura y no debe mezclarse con el historial ni con las alertas; la bitácora es lo que permite mostrar datos anómalos y desconexiones. Es una tabla más que las siete del acta; la declaramos como extensión de Web 4.0"),
        ("D21", "El dispositivo es sensor.codigo", "Tabla dispositivo nueva", "sensor ya tenía código, zona, variable y estado; duplicarlo era repetir datos"),
        ("D22", "Rechazar en lugar de corregir los datos anómalos", "Redondear, recortar al rango, ajustar el reloj", "Corregir en silencio esconde el problema del dispositivo; rechazar con motivo deja ver qué sensor falla. Misma regla que la captura manual desde P02"),
        ("D23", "Duplicado por (dispositivo, instante)", "Aceptar repetidos; identificador de mensaje", "Con QoS 1 el broker puede reenviar; sin control habría lecturas y alertas dobles"),
        ("D24", "Dashboard por consulta periódica (5 s)", "WebSocket/SSE; MQTT sobre WebSocket al navegador", "Con 5 dispositivos y un dato cada 5 s basta; conectar el navegador al broker implicaría darle credenciales del broker"),
        ("D25", "Gráfica SVG propia", "Chart.js, ng2-charts", "60 líneas de plantilla frente a 200 KB y una dependencia más"),
    ], anchos=[0.9, 3.6, 3.8, 8.2], tam=8.5)

    d.h("9. Despliegue")
    d.p("Con todo en Docker, docker compose --profile app --profile iot up -d --build levanta seis contenedores: "
        "PostgreSQL, API, nginx con el cliente, broker y simulador. Para desarrollo basta el broker en Docker y correr la "
        "API y el simulador en el equipo con MQTT_URL=tcp://localhost:1883. Variables nuevas: MQTT_URL, MQTT_USER, "
        "MQTT_PASSWORD, IOT_CLAVE, IOT_INTERVALO, IOT_ANOMALIAS, todas con valor de laboratorio en docker/.env.example. "
        "Sin MQTT_URL la API no intenta conectar; sin IOT_CLAVE la ingesta HTTP queda cerrada.")

    d.h("10. Pruebas y evidencia")
    d.p("Todo se regenera con ./scripts/verify-module.sh P06: compila la API y el cliente, corre sus pruebas, valida el "
        "contrato, aplica las migraciones, levanta el broker y comprueba que rechaza publicaciones anónimas, arranca la "
        "API conectada al broker, corre el simulador 11 s por MQTT y una segunda vez con corte brusco mientras "
        "mosquitto_sub captura lo que pasa por el broker, ejecuta los 84 casos del contrato, sirve el cliente y hace el "
        "recorrido en navegador con el dashboard, consulta PostgreSQL antes y después, y apaga todo. La corrida final "
        "del 27 de noviembre terminó con RESULTADO: VERIFICADO.")
    d.codigo(d.leer("13_resumen.txt"))
    d.h("10.1 Mensajes reales en el broker", 2)
    d.p("Lo que mosquitto_sub vio durante la corrida (primeras líneas y la última voluntad):")
    lineas = d.leer("10b_mensajes_mqtt.txt").splitlines()
    muestra = lineas[:6] + ["..."] + [l for l in lineas if l.startswith("huerto/estado/")][:2]
    d.codigo("\n".join(l[:150] for l in muestra), tam=7.5)
    d.h("10.2 Casos de telemetría del contrato", 2)
    d.codigo(d.leer("pruebas_api_resultados.txt", filtro=lambda l: l[:2].isdigit() and int(l[:2]) >= 65 or l.startswith("Casos")), tam=7.5)
    d.h("10.3 Recorrido en navegador", 2)
    d.codigo(d.leer("recorrido_angular.txt", filtro=lambda l: l[:2].isdigit() and int(l[:2]) >= 22 or l.startswith("RESUMEN")), tam=8)
    d.h("10.4 Broker detenido", 2)
    d.p("Con el broker detenido la API sigue respondiendo, la salud dice mqtt: DOWN, el estado de la fuente dice "
        "DESCONECTADO y queda un evento del sistema; al volver el broker reconecta sola en unos 10 s:")
    d.codigo(d.leer("14_broker_detenido.txt", filtro=lambda l: l.startswith("==") or l.startswith("{") or l.startswith("salud") or l.startswith("broker") or "MQTT" in l), tam=7.5)

    d.h("11. Problemas que tuvimos")
    d.tabla(["Qué pasó", "Cómo apareció", "Qué hicimos"], [
        ("IngestaService tenía dos constructores y Spring no sabía cuál usar; la API no arrancaba", "primer arranque con MQTT", "@Autowired en el público, como en TokenService"),
        ("huerto.mqtt.url=${MQTT_URL:#{null}} no deja la propiedad vacía: SpEL no se evalúa en .properties", "revisión antes de probar", "@ConditionalOnExpression sobre la cadena vacía"),
        ("El caso 'duplicado' del contrato volvía a pedir la hora, así que no era duplicado y se aceptaba", "primera corrida del verificador", "El caso reutiliza exactamente el mensaje aceptado"),
        ("El recorrido contaba los puntos de la gráfica del dispositivo anterior, no del elegido", "primera corrida del verificador", "Esperar el encabezado del sensor elegido y el punto con alerta"),
    ], anchos=[6, 3.5, 7], tam=9)

    d.h("12. Relación con la rúbrica R06")
    d.tabla(["Criterio", "Pts", "Dónde está"], [
        ("Integración IoT: origen, recepción y tratamiento", "3", "Secciones 3 a 5; 10c_simulador.txt (origen), 10b_mensajes_mqtt.txt (recepción), casos 65 a 84 del contrato y 17 pruebas JUnit (tratamiento)"),
        ("Dashboard: visualización funcional y estados comprensibles", "3", "Sección 7 y figuras 3 a 5; recorrido en navegador casos 22 a 24"),
        ("Historial PostgreSQL: persistencia y consulta temporal", "2", "Sección 6; 08c_migracion_p06.txt, 12_postgres_despues.txt; caso 'serie temporal' del contrato"),
        ("Eventos, MQTT o lectura periódica: mecanismo reproducible y justificado", "2", "Secciones 3 y 8 (D18, D19, D23, D24); 08d_broker_mqtt.txt; última voluntad en 10b"),
        ("Análisis y alertas: reglas, interpretación y respuesta visible", "2", "Sección 5 y 7; caso 'valor 38' del contrato; alerta en la tarjeta y en la gráfica; atención en /alertas"),
    ], anchos=[5.5, 1.2, 9.8], tam=9)
    d.p("El índice que relaciona cada archivo de evidencia con su criterio está en docs/p06/evidencia/INDICE.md.")

    d.h("13. Limitaciones y pendientes")
    d.tabla(["Asunto", "Estado", "Nota"], [
        ("MQTT con TLS y listas de control de acceso por tema", "NO_VERIFICADO", "Broker local usado solo por la API y el simulador"),
        ("Varias instancias de la API en el mismo broker", "NO_VERIFICADO", "No es el caso del laboratorio"),
        ("Retención de la bitácora evento_iot", "PENDIENTE", "cleanup.sh la vacía; haría falta una política"),
        ("Reproducción por otro integrante en máquina limpia", "PENDIENTE", ""),
        ("Confirmación del facilitador en F02", "PENDIENTE", "No se afirma que esté confirmada"),
    ], anchos=[6.5, 3, 7], tam=9)
    d.p("Otras limitaciones: el duplicado se detecta con resolución de un segundo; si se cambia IOT_INTERVALO en el "
        "simulador y no en la API los estados se desfasan; la última voluntad la deja un cliente auxiliar por dispositivo "
        "dentro del simulador.")

    d.h("Anexo. Comandos")
    d.codigo("cp docker/.env.example docker/.env\n"
             "docker compose -f docker/docker-compose.yml --profile iot up -d mqtt      # base + broker\n"
             "docker exec -i dsw-p02-huerto-db psql -U huerto_app -d huerto_db -v ON_ERROR_STOP=1 < sql/05_p06_evento_iot.sql\n"
             "python -m pip install paho-mqtt\n"
             "export MQTT_URL=tcp://localhost:1883 MQTT_USER=huerto_iot MQTT_PASSWORD=huerto_iot_dev IOT_CLAVE=clave-dispositivo-de-laboratorio\n"
             "java -jar api-spring/target/api-spring.jar                                 # terminal 1\n"
             "python scripts/simulador_iot.py --usuario huerto_iot --contrasena huerto_iot_dev   # terminal 2\n"
             "cd frontend-angular && npx ng serve                                        # terminal 3: http://localhost:4200/dashboard\n"
             "\n"
             "docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build   # o todo en Docker: http://localhost/dashboard\n"
             "./scripts/verify-module.sh P06 && ./scripts/cleanup.sh")
    d.guardar(ENTREGA / "P06_EQUIPO_01.docx")


if __name__ == "__main__":
    equipo()
