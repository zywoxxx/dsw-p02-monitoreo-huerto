#!/usr/bin/env python3
"""
simulador_iot.py - Fuente IoT simulada del PR09 (P06). No hay hardware: genera lecturas ficticias de los
sensores registrados y las publica con el esquema de telemetria del proyecto:

    {"dispositivo": "SEN-A-TEMP-01", "instante": "2026-11-27T15:04:05Z",
     "variable": "Temperatura ambiente", "unidad": "C", "valor": "24.37"}

Transporte MQTT (por omision): publica en huerto/telemetria/<dispositivo> con QoS 1 y registra una ultima
voluntad en huerto/estado/<dispositivo> para que la API sepa cuando el simulador se desconecta sin avisar.
Transporte HTTP (--modo http): POST /api/telemetria con la cabecera X-Clave-Dispositivo.

Comportamiento: un paseo aleatorio alrededor de un valor tipico por variable; de vez en cuando (--anomalias)
emite un valor fuera del umbral operativo (la API genera alerta) o un dato anomalo que la API debe rechazar
(fuera del rango fisico, tres decimales, instante en el futuro, dispositivo desconocido). Asi se prueba el
tratamiento de datos malos sin tocar la API.

Uso:
  python scripts/simulador_iot.py                       # MQTT a localhost:1883, 5 s, todos los sensores, hasta Ctrl+C
  python scripts/simulador_iot.py --duracion 60 --intervalo 2 --anomalias 0.2
  python scripts/simulador_iot.py --modo http --api http://localhost:8081 --clave <IOT_CLAVE>
  python scripts/simulador_iot.py --desconectar-tras 20   # se corta de golpe a los 20 s (prueba de desconexion)

Variables de entorno equivalentes: MQTT_URL (tcp://host:puerto), MQTT_USER, MQTT_PASSWORD, API_URL, IOT_CLAVE.
Todos los datos son ficticios y se etiquetan como simulados; nunca se presentan como mediciones reales.
"""
import argparse
import json
import os
import random
import signal
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

# Dispositivos de la semilla (sql/02_seed.sql) con su variable, unidad, valor tipico y paso del paseo aleatorio.
DISPOSITIVOS = {
    "SEN-A-TEMP-01":  ("Temperatura ambiente", "C",   24.0,  0.6),
    "SEN-A-HSUE-01":  ("Humedad de suelo",     "%",   58.0,  1.5),
    "SEN-I1-TEMP-01": ("Temperatura ambiente", "C",   23.0,  0.5),
    "SEN-I1-HAIR-01": ("Humedad relativa",     "%",   66.0,  1.2),
    "SEN-I1-LUZ-01":  ("Luminosidad",          "lux", 18000, 900),
}
# Umbral operativo (tabla umbral) para fabricar valores que lo rebasen; rango fisico (tabla variable) para los anomalos
UMBRAL = {"SEN-A-TEMP-01": (15, 32), "SEN-A-HSUE-01": (40, 80), "SEN-I1-TEMP-01": (18, 30),
          "SEN-I1-HAIR-01": (50, 85), "SEN-I1-LUZ-01": (2000, 60000)}
RANGO_FISICO = {"C": (-10, 60), "%": (0, 100), "lux": (0, 100000)}

ANOMALIAS = ("fuera_umbral", "fuera_rango_fisico", "tres_decimales", "instante_futuro", "dispositivo_desconocido", "no_numerico")


def ahora_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class Simulador:
    def __init__(self, dispositivos, anomalias, semilla):
        self.rng = random.Random(semilla)
        self.valores = {d: DISPOSITIVOS[d][2] for d in dispositivos}
        self.anomalias = anomalias
        self.contador = 0

    def siguiente(self, dispositivo):
        """Mensaje siguiente del dispositivo y la etiqueta de lo que se simulo (normal o tipo de anomalia)."""
        variable, unidad, _, paso = DISPOSITIVOS[dispositivo]
        actual = self.valores[dispositivo]
        actual += self.rng.uniform(-paso, paso)
        minimo, maximo = UMBRAL[dispositivo]
        # el paseo tiende a quedarse dentro del umbral para que la mayoria de las lecturas sean normales
        actual = max(minimo + paso, min(maximo - paso, actual))
        self.valores[dispositivo] = actual
        mensaje = {"dispositivo": dispositivo, "instante": ahora_iso(), "variable": variable, "unidad": unidad,
                   "valor": f"{actual:.2f}"}
        if self.rng.random() >= self.anomalias:
            return mensaje, "normal"
        tipo = self.rng.choice(ANOMALIAS)
        if tipo == "fuera_umbral":
            # valido pero fuera del umbral operativo: la API lo acepta y genera alerta BAJA o ALTA
            fuera = maximo + abs(paso) * 4 if self.rng.random() < 0.5 else minimo - abs(paso) * 4
            bajo, alto = RANGO_FISICO[unidad]
            mensaje["valor"] = f"{max(bajo, min(alto, fuera)):.2f}"
        elif tipo == "fuera_rango_fisico":
            bajo, alto = RANGO_FISICO[unidad]
            mensaje["valor"] = f"{alto * 2 + 10:.2f}"
        elif tipo == "tres_decimales":
            mensaje["valor"] = f"{actual:.3f}"
        elif tipo == "instante_futuro":
            futuro = datetime.now(timezone.utc) + timedelta(hours=2)
            mensaje["instante"] = futuro.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        elif tipo == "dispositivo_desconocido":
            mensaje["dispositivo"] = "SEN-X-FALSO-99"
        elif tipo == "no_numerico":
            mensaje["valor"] = "error"
        return mensaje, tipo


class SalidaMqtt:
    def __init__(self, url, usuario, contrasena, cliente_id):
        import paho.mqtt.client as mqtt  # se importa aqui para que --modo http no requiera paho
        host, puerto = self._host_puerto(url)
        self.cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cliente_id, clean_session=True)
        if usuario:
            self.cliente.username_pw_set(usuario, contrasena)
        self.dispositivos_avisados = set()
        self.cliente.connect(host, puerto, keepalive=10)
        self.cliente.loop_start()
        print(f"[simulador] MQTT conectado a {host}:{puerto} como {cliente_id}")

    @staticmethod
    def _host_puerto(url):
        sin_esquema = url.split("://", 1)[-1]
        host, _, puerto = sin_esquema.partition(":")
        return host, int(puerto or 1883)

    def enviar(self, mensaje):
        tema = "huerto/telemetria/" + mensaje["dispositivo"]
        info = self.cliente.publish(tema, json.dumps(mensaje), qos=1)
        info.wait_for_publish(timeout=5)
        return "publicado" if info.is_published() else "sin confirmar"

    def cerrar(self, ordenado=True):
        self.cliente.loop_stop()
        self.cliente.disconnect()


class SalidaHttp:
    def __init__(self, api, clave):
        self.url = api.rstrip("/") + "/api/telemetria"
        self.clave = clave
        print(f"[simulador] HTTP hacia {self.url}")

    def enviar(self, mensaje):
        datos = json.dumps(mensaje).encode("utf-8")
        peticion = urllib.request.Request(self.url, data=datos, method="POST", headers={
            "Content-Type": "application/json", "X-Clave-Dispositivo": self.clave})
        try:
            with urllib.request.urlopen(peticion, timeout=10) as r:
                return f"{r.status}"
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode("utf-8", "replace")
            try:
                motivo = json.loads(cuerpo).get("motivo") or json.loads(cuerpo).get("mensaje")
            except ValueError:
                motivo = cuerpo[:80]
            return f"{e.code} {motivo}"
        except urllib.error.URLError as e:
            return f"sin conexion ({e.reason})"

    def cerrar(self, ordenado=True):
        pass


def ultima_voluntad_mqtt(url, usuario, contrasena, dispositivos):
    """Un cliente MQTT por dispositivo, conectado solo para dejar su ultima voluntad y cortarse con el principal."""
    import paho.mqtt.client as mqtt
    host, puerto = SalidaMqtt._host_puerto(url)
    testigos = []
    for d in dispositivos:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"sim-{d}", clean_session=True)
        if usuario:
            c.username_pw_set(usuario, contrasena)
        c.will_set("huerto/estado/" + d, json.dumps({"dispositivo": d, "estado": "desconectado", "instante": ahora_iso()}), qos=1)
        c.connect(host, puerto, keepalive=10)
        c.loop_start()
        testigos.append(c)
    return testigos


def main():
    p = argparse.ArgumentParser(description="Fuente IoT simulada del PR09 (datos ficticios)")
    p.add_argument("--modo", choices=("mqtt", "http"), default="mqtt")
    p.add_argument("--broker", default=os.environ.get("MQTT_URL", "tcp://localhost:1883"))
    p.add_argument("--usuario", default=os.environ.get("MQTT_USER", ""))
    p.add_argument("--contrasena", default=os.environ.get("MQTT_PASSWORD", ""))
    p.add_argument("--api", default=os.environ.get("API_URL", "http://localhost:8081"))
    p.add_argument("--clave", default=os.environ.get("IOT_CLAVE", ""))
    p.add_argument("--dispositivos", default=",".join(DISPOSITIVOS), help="codigos separados por coma")
    p.add_argument("--intervalo", type=float, default=float(os.environ.get("IOT_INTERVALO", "5")), help="segundos entre rondas")
    p.add_argument("--duracion", type=float, default=0, help="segundos totales; 0 = hasta Ctrl+C")
    p.add_argument("--anomalias", type=float, default=0.15, help="probabilidad de emitir un dato anomalo (0 a 1)")
    p.add_argument("--desconectar-tras", type=float, default=0, help="segundos tras los cuales se corta sin avisar (0 = no)")
    p.add_argument("--semilla", type=int, default=None, help="semilla del generador para repetir una corrida")
    p.add_argument("--silencioso", action="store_true")
    a = p.parse_args()

    dispositivos = [d.strip() for d in a.dispositivos.split(",") if d.strip() in DISPOSITIVOS]
    if not dispositivos:
        print("No hay dispositivos validos; opciones:", ", ".join(DISPOSITIVOS))
        return 2
    if a.modo == "http" and not a.clave:
        print("El modo http necesita --clave (o IOT_CLAVE): la misma que tiene la API")
        return 2

    testigos = []
    if a.modo == "mqtt":
        testigos = ultima_voluntad_mqtt(a.broker, a.usuario, a.contrasena, dispositivos)
        salida = SalidaMqtt(a.broker, a.usuario, a.contrasena, "sim-huerto")
    else:
        salida = SalidaHttp(a.api, a.clave)
    sim = Simulador(dispositivos, a.anomalias, a.semilla)

    detener = {"si": False}
    signal.signal(signal.SIGINT, lambda *_: detener.__setitem__("si", True))
    inicio = time.monotonic()
    rondas = enviados = 0
    print(f"[simulador] {len(dispositivos)} dispositivos, cada {a.intervalo} s, anomalias {a.anomalias:.0%}"
          + (f", duracion {a.duracion} s" if a.duracion else ", hasta Ctrl+C")
          + (f", corte brusco a los {a.desconectar_tras} s" if a.desconectar_tras else ""))
    try:
        while not detener["si"]:
            transcurrido = time.monotonic() - inicio
            if a.duracion and transcurrido >= a.duracion:
                break
            if a.desconectar_tras and transcurrido >= a.desconectar_tras:
                print(f"[simulador] corte brusco a los {transcurrido:.0f} s: el proceso termina sin DISCONNECT, "
                      "asi que el broker publica la ultima voluntad de cada dispositivo", flush=True)
                os._exit(0)
            rondas += 1
            for d in dispositivos:
                mensaje, tipo = sim.siguiente(d)
                resultado = salida.enviar(mensaje)
                enviados += 1
                if not a.silencioso:
                    marca = "" if tipo == "normal" else f"  <- simulado: {tipo}"
                    print(f"[{mensaje['instante']}] {mensaje['dispositivo']:<15} {mensaje['valor']:>10} {mensaje['unidad']:<4} -> {resultado}{marca}")
            time.sleep(a.intervalo)
    finally:
        salida.cerrar(ordenado=True)
        for t in testigos:
            t.loop_stop()
            t.disconnect()
        print(f"[simulador] fin: {rondas} rondas, {enviados} mensajes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
