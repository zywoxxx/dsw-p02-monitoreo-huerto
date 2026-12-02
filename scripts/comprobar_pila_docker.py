"""
comprobar_pila_docker.py - Comprueba la pila completa en Docker a traves de nginx (release de P07/P08):
contenedores, cabeceras de seguridad, salud de la API por nginx, y el dashboard con una sesion real bajo la CSP
(sin errores de consola, dispositivos en linea con el simulador del contenedor).

Uso (con la pila arriba):  python scripts/comprobar_pila_docker.py
Variables: BASE (http://localhost), OUT (archivo de texto), IMG_OUT (captura PNG), USUARIO/CONTRASENA (responsable).
Termina con codigo 1 si falta alguna cabecera, hay errores de consola o ningun dispositivo esta en linea.
"""
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
BASE = os.environ.get("BASE", "http://localhost")
OUT = Path(os.environ.get("OUT", RAIZ / "docs" / "p08" / "evidencia" / "txt" / "06_pila_docker.txt"))
IMG_OUT = Path(os.environ.get("IMG_OUT", RAIZ / "docs" / "p08" / "evidencia" / "img" / "06_dashboard_por_nginx.png"))
USUARIO = os.environ.get("USUARIO", "responsable")
CONTRASENA = os.environ.get("CONTRASENA", "Responsable#2026")
CABECERAS = ("X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Content-Security-Policy")
lineas = []
fallos = []


def log(texto=""):
    print(texto)
    lineas.append(texto)


def esperar_salud():
    for _ in range(60):
        try:
            if urllib.request.urlopen(f"{BASE}/api/health", timeout=3).status == 200:
                return True
        except Exception:
            time.sleep(2)
    return False


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    IMG_OUT.parent.mkdir(parents=True, exist_ok=True)
    if not esperar_salud():
        fallos.append("la API no respondio 200 por nginx")
    log("pila Docker por nginx - " + time.strftime("%Y-%m-%dT%H:%M:%S"))
    log("")
    log("== docker compose ps")
    ps = subprocess.run(["docker", "compose", "-f", "docker/docker-compose.yml", "--profile", "app", "--profile", "iot",
                         "ps", "--format", "{{.Name}} {{.Image}} {{.Status}} {{.Ports}}"],
                        capture_output=True, text=True, cwd=RAIZ).stdout
    log(ps.strip())
    sanos = sum(1 for l in ps.splitlines() if "healthy" in l or "simulador" in l)
    if sanos < 5:
        fallos.append(f"solo {sanos} contenedores sanos")
    log("")
    log(f"== curl -I {BASE}/ (cabeceras de nginx)")
    r = urllib.request.urlopen(f"{BASE}/", timeout=10)
    for k in ("Server",) + CABECERAS + ("Permissions-Policy", "Cache-Control"):
        log(f"{k}: {r.headers.get(k)}")
    for k in CABECERAS:
        if not r.headers.get(k):
            fallos.append(f"falta la cabecera {k} en nginx")
    if r.headers.get("Server", "") not in ("nginx", None, ""):
        fallos.append("nginx publica su version")
    log("")
    log(f"== {BASE}/api/health (cabeceras de la API a traves de nginx)")
    r = urllib.request.urlopen(f"{BASE}/api/health", timeout=10)
    log(r.read().decode())
    for k in ("X-Content-Type-Options", "X-Frame-Options", "Cache-Control", "Content-Security-Policy"):
        log(f"{k}: {r.headers.get(k)}")
    if r.headers.get("Cache-Control") != "no-store":
        fallos.append("la API no envia Cache-Control: no-store")

    time.sleep(12)  # que el simulador del contenedor publique un par de rondas
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        page = navegador.new_context(viewport={"width": 1280, "height": 900}).new_page()
        errores = []
        page.on("console", lambda m: errores.append(m.text[:160]) if m.type == "error" else None)
        page.goto(f"{BASE}/acceso")
        page.fill("#usuario", USUARIO)
        page.fill("#contrasena", CONTRASENA)
        page.click("#btn-entrar")
        page.wait_for_selector("#tabla-lecturas", timeout=20000)
        page.goto(f"{BASE}/dashboard")
        page.wait_for_selector("#dispositivos .dispositivo", timeout=20000)
        page.wait_for_selector("#grafica", timeout=20000)
        time.sleep(1)
        page.screenshot(path=str(IMG_OUT), full_page=True)
        total = page.locator("#dispositivos .dispositivo").count()
        en_linea = page.locator("#dispositivos .dispositivo.estado-EN_LINEA").count()
        eventos = page.locator("#tabla-eventos tbody tr").count()
        broker = page.inner_text("#estado-mqtt")
        navegador.close()
    log("")
    log("== recorrido por nginx con la CSP activa (Playwright, sesion de responsable)")
    log(f"tarjetas en linea: {en_linea} de {total}; eventos en la bitacora: {eventos}; broker: {broker}")
    log(f"errores de consola (CSP u otros): {errores if errores else 'ninguno'}")
    log(f"captura: {IMG_OUT.name}")
    if errores:
        fallos.append("errores de consola en el cliente")
    if en_linea == 0:
        fallos.append("ningun dispositivo en linea")
    log("")
    log("RESULTADO: " + ("VERIFICADO" if not fallos else "NO_VERIFICADO (" + "; ".join(fallos) + ")"))
    OUT.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return 0 if not fallos else 1


if __name__ == "__main__":
    sys.exit(main())
