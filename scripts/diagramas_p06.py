"""
diagramas_p06.py - Diagramas de P06 (Web 4.0, fuente IoT simulada) en docs/p06/diagramas/:
  01_flujo_iot.png      del simulador al dashboard: broker, API, PostgreSQL, cliente
  02_tratamiento.png    orden de las comprobaciones de un mensaje y a donde va cada resultado
Reutiliza los trazos de diagramas_p04.py. Requiere Pillow.
"""
from pathlib import Path

from diagramas_p04 import (AMBAR, AZUL, BLANCO, F_CAJA, F_MIN, F_MINB, F_MONO, GRIS, GRIS_CLARO, GRIS_MEDIO,
                           ROJO, VERDE, VERDE_CLARO, caja, capa, etiqueta, flecha, lienzo)

OUT = Path(__file__).resolve().parent.parent / "docs" / "p06" / "diagramas"
OUT.mkdir(parents=True, exist_ok=True)
MORADO = (106, 27, 154)


def flujo_iot():
    img, d = lienzo(1900, 1060, "Fuente IoT simulada del PR09 (P06): del simulador al dashboard",
                    "Todo corre en localhost o en la red Docker 'huerto'. Los datos son ficticios y viajan etiquetados como simulados.")
    s1 = caja(d, 50, 150, 400, "Simulador  (scripts/simulador_iot.py)",
              ["Python 3, paho-mqtt; sin hardware", "paseo aleatorio por sensor + anomalias", "cada IOT_INTERVALO s (5 por omision)",
               "publica en huerto/telemetria/<dispositivo>", "QoS 1; ultima voluntad en huerto/estado/<dispositivo>",
               "modo alterno: POST /api/telemetria (clave)"], MORADO, BLANCO)
    b = caja(d, 560, 150, 360, "Broker MQTT  (Mosquitto 2, Docker)",
             ["puerto 1883; sin acceso anonimo", "usuario y contrasena de docker/.env", "archivo de contrasenas generado al arrancar",
              "limite de 4 KB por mensaje", "publica la ultima voluntad si un cliente", "   se corta sin despedirse"], AMBAR, BLANCO)
    a = caja(d, 1030, 150, 420, "API Spring Boot  (api-spring/telemetria)",
             ["MqttSuscriptor: huerto/telemetria/+ y huerto/estado/+", "   reconecta sola; registra caidas del broker",
              "TelemetriaController: POST /api/telemetria", "   (cabecera X-Clave-Dispositivo)",
              "IngestaService: forma -> sensor -> duplicado", "   -> rango fisico -> lectura + alerta",
              "TelemetriaService: estado, eventos, serie"], VERDE, BLANCO)
    p = caja(d, 1560, 150, 300, "PostgreSQL 16",
             ["lectura (origen = 'simulado')", "alerta (BAJA / ALTA)", "evento_iot: todo mensaje,", "   aceptado o rechazado,",
              "   y las desconexiones", "sensor = registro de dispositivos"], AMBAR, BLANCO)
    y = 240
    flecha(d, (s1[2], y), (b[0], y), MORADO, 3)
    etiqueta(d, s1[2] + 8, 96, ["MQTT publish", "JSON de 5 campos"], GRIS, BLANCO, F_MINB, GRIS_MEDIO)
    flecha(d, (b[2], y), (a[0], y), MORADO, 3)
    etiqueta(d, b[2] + 2, 96, ["MQTT subscribe"], GRIS, BLANCO, F_MINB, GRIS_MEDIO)
    flecha(d, (a[2], y), (p[0], y), GRIS, 3, doble=True)
    etiqueta(d, a[2] + 22, 96, ["JDBC"], GRIS, BLANCO, F_MINB, GRIS_MEDIO)
    # camino HTTP alterno
    d.line([(250, s1[3]), (250, 460), (1240, 460), (1240, a[3])], fill=AZUL, width=2)
    flecha(d, (1240, 470), (1240, a[3]), AZUL, 2)
    etiqueta(d, 600, 436, ["alterno: POST /api/telemetria con X-Clave-Dispositivo (misma validacion)"], AZUL, BLANCO, F_MINB, AZUL)

    # esquema de telemetria
    d.rectangle([50, 520, 920, 700], fill=GRIS_CLARO, outline=MORADO, width=2)
    d.text((66, 530), "Esquema de telemetria (igual por MQTT y por HTTP)", font=F_CAJA, fill=MORADO)
    for i, l in enumerate(['{ "dispositivo": "SEN-A-TEMP-01",          codigo del sensor registrado (tabla sensor)',
                           '  "instante":    "2026-11-20T11:59:50Z",   reloj del dispositivo, ISO-8601 UTC',
                           '  "variable":    "Temperatura ambiente",   debe ser la del sensor',
                           '  "unidad":      "C",                      debe ser la del sensor',
                           '  "valor":       "24.37" }                 texto numerico, maximo 2 decimales']):
        d.text((66, 564 + 24 * i), l, font=F_MONO, fill=GRIS)

    # dashboard
    w = caja(d, 1030, 540, 420, "Cliente Angular  (/dashboard)",
             ["cada 5 s pide a la API (token de persona):", "  /api/telemetria/estado, /dispositivos,", "  /eventos, /serie?sensorId=&desde=",
              "tarjetas: ultimo valor, EN_LINEA / SIN_SENAL /", "  DESCONECTADO / SIN_DATOS / INACTIVO", "grafica SVG con umbral; bitacora con motivos"], AZUL, BLANCO)
    flecha(d, (1240, w[1]), (1240, a[3] + 60), AZUL, 2)
    d.line([(1240, a[3]), (1240, a[3] + 60)], fill=AZUL, width=2)
    etiqueta(d, 1256, a[3] + 14, ["GET cada 5 s", "Bearer token"], AZUL, BLANCO, F_MINB, AZUL)
    n = caja(d, 1560, 540, 300, "Navegador", ["observador, responsable", "o coordinacion", "solo consulta; no recibe MQTT"], GRIS_MEDIO, BLANCO)
    flecha(d, (w[2], 600), (n[0], 600), GRIS, 3, doble=True)

    # frecuencia / desconexion / seguridad
    d.rectangle([50, 760, 1860, 1010], fill=VERDE_CLARO, outline=VERDE, width=2)
    d.text((66, 770), "Frecuencia, datos anomalos, desconexion y seguridad (lo que pide la consigna)", font=F_CAJA, fill=VERDE)
    cols = [
        ("Frecuencia", ["simulador: una ronda por dispositivo", "cada IOT_INTERVALO s (5)", "API: SIN_SENAL si pasan mas de", "3 x intervalo (15 s) sin mensaje", "dashboard: se refresca cada 5 s"]),
        ("Datos anomalos", ["no numerico, >2 decimales, instante", "futuro o de hace >24 h, dispositivo", "no registrado, variable/unidad ajena,", "duplicado, fuera del rango fisico", "-> evento rechazado con motivo"]),
        ("Desconexion", ["cliente cortado sin DISCONNECT ->", "el broker publica su ultima voluntad", "-> evento 'desconexion' -> DESCONECTADO", "broker caido -> la API reconecta sola", "y lo registra como evento del sistema"]),
        ("Seguridad", ["broker sin anonimos (usuario/contrasena)", "HTTP: clave de dispositivo, no token", "el tema manda sobre el cuerpo", "limite de tamano; sin SQL concatenado", "origen = 'simulado' siempre visible"]),
    ]
    for i, (t, ls) in enumerate(cols):
        x = 66 + i * 450
        d.text((x, 806), t, font=F_MINB, fill=GRIS)
        for j, l in enumerate(ls):
            d.text((x, 832 + 24 * j), l, font=F_MIN, fill=GRIS)
    img.save(OUT / "01_flujo_iot.png")


def tratamiento():
    img, d = lienzo(1700, 900, "Tratamiento de un mensaje de telemetria (IngestaService.procesar)",
                    "Cada salida deja un renglon en evento_iot; solo el camino verde escribe en lectura (y en alerta si hace falta).")
    pasos = [
        ("1. Forma", "los cinco campos presentes; valor numerico con <= 2 decimales; instante ISO-8601 que no sea|futuro (mas de 5 min) ni de hace mas de 24 h"),
        ("2. Dispositivo", "sensor.codigo = dispositivo (tabla sensor); debe existir y estar activo"),
        ("3. Coincidencia", "variable y unidad del mensaje = las del sensor (sin distinguir mayusculas)"),
        ("4. Duplicado", "ya hay un evento aceptado del mismo dispositivo con el mismo instante (reenvio QoS 1)"),
        ("5. Rango fisico", "valor dentro de [valor_minimo, valor_maximo] de la variable"),
    ]
    y = 120
    for titulo, detalle in pasos:
        d.rounded_rectangle([60, y, 760, y + 86], radius=10, fill=BLANCO, outline=VERDE, width=2)
        d.text((76, y + 10), titulo, font=F_CAJA, fill=VERDE)
        for k, parte in enumerate(detalle.split("|")):
            d.text((76, y + 42 + 20 * k), parte, font=F_MIN, fill=GRIS)
        flecha(d, (760, y + 43), (900, y + 43), ROJO, 2)
        d.text((770, y + 14), "no cumple", font=F_MIN, fill=ROJO)
        if titulo != pasos[-1][0]:
            flecha(d, (410, y + 86), (410, y + 112), VERDE, 2)
            d.text((420, y + 88), "cumple", font=F_MIN, fill=VERDE)
        y += 112
    d.rounded_rectangle([900, 120, 1640, 660], radius=10, fill=(251, 233, 231), outline=ROJO, width=2)
    d.text((916, 132), "evento_iot: estado = rechazado", font=F_CAJA, fill=ROJO)
    for i, l in enumerate(["motivo con el detalle (texto que llego,", "limite que no se cumplio)", "valor_recibido tal cual, aunque no sea numero",
                           "sensor_id si el dispositivo existe", "sin lectura_id: no se guarda lectura", "",
                           "HTTP responde 422 con el evento;", "MQTT solo lo registra (no hay a quien", "responder) y lo muestra el dashboard"]):
        d.text((916, 170 + 24 * i), l, font=F_MIN, fill=GRIS)
    flecha(d, (410, y), (410, y + 30), VERDE, 2)
    d.text((420, y + 2), "cumple", font=F_MIN, fill=VERDE)
    d.rounded_rectangle([60, y + 30, 760, y + 150], radius=10, fill=VERDE_CLARO, outline=VERDE, width=2)
    d.text((76, y + 40), "Aceptado (una transaccion)", font=F_CAJA, fill=VERDE)
    for i, l in enumerate(["INSERT lectura (origen = 'simulado', registrado_en = instante del dispositivo)",
                           "si sale del umbral operativo: INSERT alerta BAJA o ALTA (limites incluidos no alertan)",
                           "INSERT evento_iot (estado = aceptado, lectura_id, motivo = 'alerta X' si la hubo)"]):
        d.text((76, y + 72 + 24 * i), l, font=F_MIN, fill=GRIS)
    d.text((900, 700), "Ademas, sin mensaje de por medio:", font=F_MINB, fill=GRIS)
    for i, l in enumerate(["huerto/estado/<dispositivo> (ultima voluntad) -> evento 'desconexion' del dispositivo",
                           "conexion al broker perdida o ausente al arrancar -> evento 'desconexion' de 'broker' (transporte sistema)",
                           "mensaje de mas de 2 KB -> se descarta y queda como evento del dispositivo con el motivo"]):
        d.text((900, 726 + 24 * i), l, font=F_MIN, fill=GRIS)
    img.save(OUT / "02_tratamiento.png")


if __name__ == "__main__":
    flujo_iot()
    tratamiento()
    print("Diagramas en", OUT.relative_to(OUT.parent.parent.parent))
