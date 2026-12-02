"""
diagramas_p08.py - Diagramas del cierre (P08) en docs/p08/diagramas/:
  01_arquitectura_final.png   todas las piezas del PR09 como quedan en la release 1.0.0
  02_evolucion.png            los seis incrementos (P02 a P07) sobre la misma base y el mismo modelo
Reutiliza los trazos de diagramas_p04.py. Requiere Pillow.
"""
from pathlib import Path

from diagramas_p04 import (AMBAR, AZUL, BLANCO, F_CAJA, F_MIN, F_MINB, GRIS, GRIS_CLARO, GRIS_MEDIO, ROJO, VERDE,
                           VERDE_CLARO, caja, etiqueta, flecha, lienzo)

OUT = Path(__file__).resolve().parent.parent / "docs" / "p08" / "diagramas"
OUT.mkdir(parents=True, exist_ok=True)
MORADO = (106, 27, 154)


def arquitectura_final():
    img, d = lienzo(1900, 1000, "PR09 Monitoreo de huerto o ambiente: arquitectura de la release 1.0.0 (P08)",
                    "Seis contenedores en la red Docker 'huerto'; una sola entrada (nginx, puerto 80). Datos ficticios; lo simulado viaja etiquetado.")
    nav = caja(d, 50, 150, 300, "Navegador", ["observador / responsable /", "coordinacion", "token en sessionStorage", "CSP del cliente"], GRIS_MEDIO, BLANCO)
    web = caja(d, 450, 150, 380, "web: nginx + Angular 16  (huerto-web:0.6.0)",
               ["ng build servido como estaticos", "/api/* -> api:8081 (proxy)", "server_tokens off; cabeceras; CSP",
                "client_max_body_size 64k", "unico puerto publicado: 80"], AZUL, BLANCO)
    api = caja(d, 930, 150, 440, "api: Spring Boot 2.7 / Java 11  (huerto-api:0.6.0)",
               ["18 operaciones del contrato OpenAPI 0.6.0", "token HS256 propio; roles en el servidor", "ReglasLectura / ReglasAnotacion / ReglasTelemetria",
                "429 por intentos; cabeceras; sin trazas", "MqttSuscriptor (Paho) + POST /api/telemetria", "sin puerto publicado"], VERDE, BLANCO)
    db = caja(d, 1480, 150, 370, "db: PostgreSQL 16",
              ["8 tablas: zona, variable, sensor, umbral,", "  lectura, alerta, anotacion, evento_iot", "CHECK / FK / UNIQUE; TIMESTAMPTZ",
               "migraciones aditivas e idempotentes", "puerto 5436 solo para herramientas"], AMBAR, BLANCO)
    y = 215
    flecha(d, (nav[2], y), (web[0], y), GRIS, 3, doble=True)
    etiqueta(d, nav[2] + 10, 104, ["HTTP :80"], GRIS, BLANCO, F_MINB, GRIS_MEDIO)
    flecha(d, (web[2], y), (api[0], y), AZUL, 3, doble=True)
    etiqueta(d, web[2] + 8, 86, ["/api/*", "Bearer"], AZUL, BLANCO, F_MINB, AZUL)
    flecha(d, (api[2], y), (db[0], y), GRIS, 3, doble=True)
    etiqueta(d, api[2] + 6, 86, ["JDBC", "parametrizado"], GRIS, BLANCO, F_MINB, GRIS_MEDIO)

    mq = caja(d, 930, 470, 440, "mqtt: Mosquitto 2",
              ["puerto 1883; sin acceso anonimo", "archivo de contrasenas generado al arrancar", "ultima voluntad por dispositivo",
               "limite de 4 KB por mensaje"], AMBAR, BLANCO)
    sim = caja(d, 450, 470, 380, "simulador: Python + paho-mqtt  (0.6.0)",
               ["5 dispositivos = sensores registrados", "una ronda cada IOT_INTERVALO s", "anomalias con probabilidad IOT_ANOMALIAS",
                "huerto/telemetria/<dispositivo>, QoS 1", "modo alterno: POST con X-Clave-Dispositivo"], MORADO, BLANCO)
    flecha(d, (sim[2], 530), (mq[0], 530), MORADO, 3)
    etiqueta(d, sim[2] + 30, 482, ["publish"], MORADO, BLANCO, F_MINB, MORADO)
    flecha(d, (1150, mq[1]), (1150, api[3]), MORADO, 3)
    etiqueta(d, 1162, api[3] + 30, ["subscribe", "huerto/telemetria/+", "huerto/estado/+"], MORADO, BLANCO, F_MINB, MORADO)

    tom = caja(d, 50, 470, 300, "Historial: Tomcat 9 (sin Docker)",
               ["web1.war  P02  JSP/Servlet", "web2.war  P03  JSF + PrimeFaces", "mismo modelo y misma base", "se reconstruyen con el verificador"], GRIS_MEDIO, BLANCO)
    flecha(d, (200, tom[1]), (200, nav[3]), GRIS, 2, punteada=True)
    d.line([(350, 560), (400, 560), (400, 455), (1480 + 185, 455), (1480 + 185, db[3])], fill=GRIS, width=2)
    etiqueta(d, 410, 424, ["JDBC a la misma base (puerto 5436)"], GRIS, BLANCO, F_MINB, GRIS_MEDIO)

    d.rectangle([50, 700, 1850, 950], fill=VERDE_CLARO, outline=VERDE, width=2)
    d.text((66, 710), "Operacion y verificacion (lo que se demuestra en P08)", font=F_CAJA, fill=VERDE)
    cols = [("Arranque", ["cp docker/.env.example docker/.env  (JWT_SECRET,", "  IOT_CLAVE y MQTT_* obligatorios)",
                          "docker compose --profile app --profile iot", "  up -d --build", "db -> api -> web ; mqtt -> simulador"]),
            ("Verificacion integral", ["./scripts/verify-module.sh ALL", "M02 (historial) + M03 + M05 + P07", "+ pila Docker + recuperacion",
                                       "RESULTADO por modulo en", "  docs/p08/evidencia/txt/13_resumen.txt"]),
            ("Recuperacion", ["base detenida -> /api/health 503,", "  POST /api/lecturas 503, sin 500",
                              "base arriba -> 200 sin reiniciar la API", "broker caido -> la API sigue; reconecta", "rollback: commit anterior + up --build"]),
            ("Release", ["etiqueta git v1.0.0", "huerto-1.0.0.zip: jar, wars, cliente,", "  sql, docker, guias, sumas SHA-256",
                         "scripts/release.sh la reconstruye", "GitHub Releases"])]
    for i, (t, ls) in enumerate(cols):
        x = 66 + i * 445
        d.text((x, 746), t, font=F_MINB, fill=VERDE)
        for j, l in enumerate(ls):
            d.text((x, 772 + 24 * j), l, font=F_MIN, fill=GRIS)
    img.save(OUT / "01_arquitectura_final.png")


def evolucion():
    img, d = lienzo(1900, 760, "Evolucion del PR09: seis incrementos sobre el mismo modelo de datos y la misma base",
                    "Cada incremento parte del commit de cierre del anterior; el modelo de siete entidades de P02 solo crecio con evento_iot en P06.")
    pasos = [
        ("P02  Web 1.0", "2026-09-11", "JSP / Servlet 4.0", ["web1.war en Tomcat 9", "flujo lecturas-alerta-anotacion", "7 tablas, verify M02", "18 comprobaciones"], GRIS_MEDIO),
        ("P03  Web 2.0", "2026-09-25", "JSF 2.3 + PrimeFaces 12", ["web2.war; AJAX, sesion,", "roles en el servidor", "26 casos en navegador", "21 JUnit"], AZUL),
        ("P04  Web 3.0", "2026-10-09", "Angular 16 + Spring Boot", ["contrato OpenAPI primero", "token HS256, roles", "30 casos del contrato", "12 en navegador"], VERDE),
        ("P05  integracion", "2026-10-21", "contrato 0.5.0 completo", ["zonas, PATCH alertas,", "anotaciones paginadas", "Docker + nginx (10-28)", "64 contrato, 23 navegador"], VERDE),
        ("P06  Web 4.0", "2026-11-27", "MQTT + simulador + dashboard", ["Mosquitto, Paho, evento_iot", "datos anomalos y desconexion", "84 contrato, 26 navegador", "54 JUnit, 11 Karma"], MORADO),
        ("P07  seguridad", "2026-11-27", "OWASP + pruebas + despliegue", ["7 hallazgos corregidos", "429, cabeceras, CSP, secretos", "46 controles automatizados", "58 JUnit"], ROJO),
    ]
    x0, y0, w, gap = 50, 150, 280, 24
    for i, (t, f, s, ls, c) in enumerate(pasos):
        x = x0 + i * (w + gap)
        caja(d, x, y0, w, t, [f, s, ""] + ls, c, BLANCO)
        if i < len(pasos) - 1:
            flecha(d, (x + w, y0 + 60), (x + w + gap, y0 + 60), GRIS, 3)
    d.rectangle([50, 420, 1850, 710], fill=GRIS_CLARO, outline=GRIS_MEDIO, width=2)
    d.text((66, 430), "Lo que no cambio en ningun incremento", font=F_CAJA, fill=GRIS)
    for j, l in enumerate(["Reglas del huerto: valor numerico con maximo dos decimales, dentro del rango fisico de la variable; fuera del umbral operativo -> alerta en la misma transaccion; nunca se redondea ni se corrige en silencio.",
                           "Procedencia explicita: lectura.origen = 'manual' | 'simulado' con CHECK desde P02; el riesgo declarado en F02 (presentar simulacion como medicion real) se controla por construccion.",
                           "Tres roles funcionales (observador, responsable, coordinacion) con permisos comprobados en el servidor; usuarios ficticios con hash PBKDF2, sin tabla de usuarios (alcance del acta).",
                           "Credenciales solo por entorno; evidencia anonimizada; cada incremento con verify-module.sh, cleanup.sh, bitacora de fallos y documento de entrega por equipo.",
                           "Lo pendiente se declara: F02 sin confirmacion registrada, reproduccion por otro integrante en maquina limpia, TLS, Dependency-Check."]):
        d.text((66, 466 + 26 * j), l, font=F_MIN, fill=GRIS)
    d.text((66, 640), "Commits: 36 entre 2026-09-11 y 2026-12-02; etiquetas de imagen 0.5.0 (P05) y 0.6.0 (P06/P07); release v1.0.0 en P08.", font=F_MINB, fill=GRIS)
    img.save(OUT / "02_evolucion.png")


if __name__ == "__main__":
    arquitectura_final()
    evolucion()
    print("Diagramas en", OUT.relative_to(OUT.parent.parent.parent))
