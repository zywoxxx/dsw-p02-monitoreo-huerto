"""
generar_presentacion_p08.py - Presentacion de la demostracion de P08 (docs/entrega/P08_EQUIPO_01_presentacion.pptx).
Doce laminas, 16:9, con los diagramas de docs/p08/diagramas y capturas de la evidencia. Requiere python-pptx.
Uso: python scripts/generar_presentacion_p08.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
DIAG = ROOT / "docs" / "p08" / "diagramas"
EVID = ROOT / "docs" / "p08" / "evidencia"
OUT = ROOT / "docs" / "entrega" / "P08_EQUIPO_01_presentacion.pptx"
VERDE = RGBColor(0x2E, 0x6B, 0x3A)
GRIS = RGBColor(0x44, 0x44, 0x44)
GRIS_CLARO = RGBColor(0x88, 0x88, 0x88)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
ANCHO, ALTO = Cm(33.867), Cm(19.05)

prs = Presentation()
prs.slide_width, prs.slide_height = ANCHO, ALTO
EN_BLANCO = prs.slide_layouts[6]


def texto(slide, x, y, w, h, lineas, tam=16, color=GRIS, negrita=False, alinear=PP_ALIGN.LEFT, vinetas=False):
    cuadro = slide.shapes.add_textbox(x, y, w, h)
    tf = cuadro.text_frame
    tf.word_wrap = True
    for i, linea in enumerate(lineas):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinear
        r = p.add_run()
        r.text = ("•  " + linea) if vinetas and linea else linea
        r.font.size = Pt(tam)
        r.font.bold = negrita
        r.font.color.rgb = color
        r.font.name = "Calibri"
        p.space_after = Pt(6)
    return cuadro


def lamina(titulo, subtitulo=None):
    s = prs.slides.add_slide(EN_BLANCO)
    banda = s.shapes.add_shape(1, 0, 0, ANCHO, Cm(2.3))
    banda.fill.solid()
    banda.fill.fore_color.rgb = VERDE
    banda.line.fill.background()
    texto(s, Cm(1), Cm(0.35), Cm(30), Cm(1.6), [titulo], tam=24, color=BLANCO, negrita=True)
    if subtitulo:
        texto(s, Cm(1), Cm(2.5), Cm(31), Cm(1), [subtitulo], tam=13, color=GRIS_CLARO)
    texto(s, Cm(1), Cm(18.2), Cm(31), Cm(0.7), ["DSW-19559 · Equipo DSW-E01 · PR09 Monitoreo de huerto o ambiente · P08 · Datos ficticios de laboratorio"], tam=9, color=GRIS_CLARO)
    return s


def imagen(slide, ruta, x, y, w=None, h=None):
    if Path(ruta).exists():
        if w is not None:
            slide.shapes.add_picture(str(ruta), x, y, width=w)
        else:
            slide.shapes.add_picture(str(ruta), x, y, height=h)
    else:
        texto(slide, x, y, Cm(10), Cm(1), [f"[falta {Path(ruta).name}]"], tam=11, color=GRIS_CLARO)


def leer(ruta, filtro=None, max_lineas=None):
    p = EVID / ruta
    if not p.exists():
        return [f"[sin evidencia: {ruta}]"]
    lineas = [l.rstrip() for l in p.read_text(encoding="utf-8", errors="replace").splitlines()]
    if filtro:
        lineas = [l for l in lineas if filtro(l)]
    return lineas[:max_lineas] if max_lineas else lineas


# 1. Portada
s = prs.slides.add_slide(EN_BLANCO)
fondo = s.shapes.add_shape(1, 0, 0, ANCHO, ALTO)
fondo.fill.solid(); fondo.fill.fore_color.rgb = VERDE; fondo.line.fill.background()
texto(s, Cm(2), Cm(4), Cm(30), Cm(2), ["Universidad Veracruzana · Desarrollo de Sistemas Web (DSW-19559)"], tam=16, color=BLANCO)
texto(s, Cm(2), Cm(6), Cm(30), Cm(3), ["PR09 · Monitoreo de huerto o ambiente"], tam=40, color=BLANCO, negrita=True)
texto(s, Cm(2), Cm(9), Cm(30), Cm(2), ["P08 · Proyecto integrador final y defensa · Release 1.0.0"], tam=22, color=BLANCO)
texto(s, Cm(2), Cm(12), Cm(30), Cm(4), ["Equipo DSW-E01: Alejandro Pacheco Luna · Juan Pablo Kuri Ricardez · Ariadna Trejo Alvarez · Pedro Garcia Padilla",
                                        "Facilitador: Dr. Gabriel Rodriguez Vasquez · Region Orizaba-Cordoba · 2 de diciembre de 2026",
                                        "github.com/zywoxxx/dsw-p02-monitoreo-huerto · etiqueta v1.0.0"], tam=14, color=BLANCO)

# 2. Problema y alcance
s = lamina("1. Problema, usuarios y alcance", "Ficha PR09 (C11); acta del proyecto; seleccion F02")
texto(s, Cm(1), Cm(3.8), Cm(15.5), Cm(13), [
    "Problema: las observaciones ambientales de un huerto escolar no se conservan con contexto (instante, unidad, procedencia) ni permiten reconocer tendencias y alertas basicas.",
    "Usuarios: observador (captura y anota), responsable (atiende alertas y anota), coordinacion (consulta y anota).",
    "Entregado: lecturas con instante, unidad y procedencia; alerta automatica al salir del umbral; anotaciones por rol; fuente IoT simulada por MQTT con dashboard.",
    "Fuera del alcance (ficha): riego real, recomendaciones agronomicas, hardware, alta de zonas y sensores desde la interfaz.",
], tam=15, vinetas=True)
texto(s, Cm(17.5), Cm(3.8), Cm(15), Cm(13), [
    "Requisitos RF01 a RF09: los nueve VERIFICADO en la corrida de cierre.",
    "Criterios CA01 a CA06: VERIFICADO; CA05 PENDIENTE por otro integrante en maquina limpia.",
    "Extensiones declaradas: entidad sensor (P02) y tabla evento_iot (P06).",
    "Riesgo principal de F02: presentar simulacion como medicion real. Control: lectura.origen con CHECK desde P02, visible en cada vista; lo anomalo se rechaza con motivo.",
    "Pendiente: confirmacion del facilitador en F02 (no se afirma).",
], tam=15, vinetas=True)

# 3. Evolucion
s = lamina("2. Seis incrementos sobre el mismo modelo", "Cada incremento parte del commit de cierre del anterior")
imagen(s, DIAG / "02_evolucion.png", Cm(0.8), Cm(3.6), w=Cm(32))

# 4. Arquitectura
s = lamina("3. Arquitectura de la release 1.0.0", "Seis contenedores en la red Docker; una sola entrada (nginx :80); WARs historicos sobre la misma base")
imagen(s, DIAG / "01_arquitectura_final.png", Cm(0.8), Cm(3.4), w=Cm(32))

# 5. Modelo de datos
s = lamina("4. Modelo de datos", "8 tablas con CHECK, FK y UNIQUE; migraciones aditivas e idempotentes (sql/04, sql/05)")
imagen(s, ROOT / "docs" / "evidencia" / "img" / "00_modelo_er.png", Cm(0.8), Cm(4.2), w=Cm(19))
texto(s, Cm(20.5), Cm(3.8), Cm(12.5), Cm(13), [
    "zona, variable, sensor, umbral, lectura, alerta, anotacion (P02) + evento_iot (P06).",
    "lectura.origen = 'manual' | 'simulado' con CHECK: la procedencia esta en la base, no en la vista.",
    "alerta en la misma transaccion que la lectura; atendida_en / atendida_por desde P05 con UPDATE condicional (409 si se repite).",
    "evento_iot: todo mensaje IoT, aceptado o rechazado con motivo, y las desconexiones.",
    "Rollback de codigo, no de esquema: la version anterior corre sobre el esquema nuevo; los datos se restauran de respaldo.",
], tam=14, vinetas=True)

# 6. Flujo principal
s = lamina("5. Recorrido extremo a extremo", "docs/p08/demostracion.md, seccion 1: lo que se muestra en vivo")
imagen(s, EVID / "p07" / "img" / "12_alerta_atendida.png", Cm(0.8), Cm(3.5), w=Cm(16))
texto(s, Cm(17.5), Cm(3.8), Cm(15.5), Cm(13), [
    "observador: 25.5 -> 201 sin alerta; 38 -> 201 con alerta ALTA en la misma transaccion.",
    "abc -> 400; 150 -> 422 (rango fisico); 24.555 -> 422 (dos decimales); la base no cambia.",
    "coordinacion: no ve el formulario; por curl la API responde 403 (permiso en el servidor).",
    "responsable: marca atendida la alerta (200, atendidaPor/atendidaEn); reabrir la devuelve; repetir -> 409.",
    "anotacion por zona: el rol sale del token, nunca del formulario.",
    "Comprobacion en la base: sql/03_consultas_verificacion.sql antes y despues.",
], tam=14, vinetas=True)

# 7. IoT
s = lamina("6. Fuente IoT simulada (Web 4.0)", "Simulador -> Mosquitto -> API -> PostgreSQL -> dashboard; anomalias registradas con motivo")
imagen(s, EVID / "img" / "06_dashboard_por_nginx.png", Cm(0.8), Cm(3.5), h=Cm(14))
texto(s, Cm(16.5), Cm(3.8), Cm(16.5), Cm(13), [
    "JSON de cinco campos: dispositivo, instante, variable, unidad, valor; el mismo por MQTT y por HTTP.",
    "El tema MQTT manda sobre el cuerpo: un dispositivo no publica a nombre de otro.",
    "Rechazos con motivo: no numerico, mas de dos decimales, instante futuro o viejo, dispositivo no registrado, variable ajena, duplicado (reenvio QoS 1), fuera del rango fisico.",
    "Desconexion: ultima voluntad del broker -> DESCONECTADO; silencio > 15 s -> SIN_SENAL; broker caido -> la API sigue y reconecta.",
    "Dashboard: consulta cada 5 s con el token de la persona; grafica con umbral; bitacora con filtros.",
], tam=14, vinetas=True)

# 8. Seguridad
s = lamina("7. Seguridad (OWASP Top 10 aplicada en P07)", "46 controles automatizados en revisar_seguridad.sh; 7 hallazgos corregidos; riesgos declarados")
texto(s, Cm(1), Cm(3.8), Cm(15.5), Cm(13), [
    "Token HS256 propio, secreto de 32+ obligatorio; roles comprobados en el servidor; CORS de un origen.",
    "PBKDF2 con sal; comparaciones en tiempo constante; SQL parametrizado; errores sin trazas.",
    "Corregido en P07: 429 tras 5 intentos (H1); cabeceras en API (H2) y nginx + CSP (H3); JWT_SECRET e IOT_CLAVE obligatorios (H4); limites de tamano (H5); swagger apagable (H6); CSS critico inline (H7).",
    "Secretos solo en docker/.env (no versionado); evidencia anonimizada; release sin secretos.",
    "Declarado: sin TLS (localhost); token sin revocacion; usuarios en archivo; Dependency-Check pendiente.",
], tam=14, vinetas=True)
texto(s, Cm(17.5), Cm(3.8), Cm(15.5), Cm(13), leer("p07/txt/15_revision_seguridad.txt", filtro=lambda l: l.startswith("==") or "PENDIENTE" in l or l.startswith("Fallos"), max_lineas=16), tam=10, color=GRIS)

# 9. Pruebas
s = lamina("8. Pruebas: ocho niveles sobre el mismo commit", "Positiva: 38 C -> 201 + alerta atendida con 200. Negativa: abc/150/24.555/rol -> 400/422/422/403 sin tocar la base")
texto(s, Cm(1), Cm(3.8), Cm(31), Cm(13), [
    "JUnit 5: 21 (Web 2.0) + 58 (API: reglas, token, ingesta, limite de intentos, cabeceras, controladores).",
    "Karma + Jasmine: 11 (cliente).",
    "Contrato contra la API en marcha: 84 casos (33 positivos, 51 negativos), cada respuesta validada contra el esquema OpenAPI 0.6.0 y conteos en la base.",
    "Navegador real (Playwright): 26 casos en Angular y 26 en JSF, con capturas; errores visibles, tres roles, dashboard.",
    "Protocolo HTTP de Web 1.0: 18 comprobaciones sobre el WAR de P02 reconstruido desde el commit 832f377.",
    "Seguridad: 46 controles (45 VERIFICADO, 1 PENDIENTE declarado).",
    "Release en Docker y recuperacion: base detenida -> 503 (no 500) -> base arriba -> 200 sin reiniciar la API.",
    "Defectos encontrados por las pruebas: 53 entradas en la bitacora; los de P06 a P08 (46, 48, 49, 51, 52) se corrigieron y se repitio la verificacion completa.",
], tam=14, vinetas=True)

# 10. Verificacion integral
s = lamina("9. Verificacion integral: verify-module.sh ALL", "Resultado por modulo en docs/p08/evidencia/txt/13_resumen.txt")
texto(s, Cm(1), Cm(3.6), Cm(31.5), Cm(14), leer("txt/13_resumen.txt", max_lineas=18), tam=11, color=GRIS)

# 11. Despliegue y recuperacion
s = lamina("10. Despliegue, release y recuperacion", "docs/p07/despliegue.md; scripts/release.sh; docs/p08/demostracion.md seccion 3")
texto(s, Cm(1), Cm(3.8), Cm(15.5), Cm(13), [
    "cp docker/.env.example docker/.env (JWT_SECRET, IOT_CLAVE, MQTT_*, POSTGRES_*); sin .env la API no arranca.",
    "docker compose --profile app --profile iot up -d --build: db -> api -> web; mqtt -> simulador. Un puerto publicado: 80.",
    "Release 1.0.0: huerto-1.0.0.zip con api-spring.jar, web2.war, cliente compilado, sql, docker, scripts, guias y SHA256SUMS.txt; etiqueta v1.0.0 y GitHub Releases.",
    "Rollback: git checkout del commit anterior + up --build; la base no se revierte (migraciones aditivas); respaldo con pg_dump antes de actualizar.",
    "Disparadores: api no healthy en 60 s; 503 con la base sana; recorrido del verificador falla; 500 en el registro.",
], tam=14, vinetas=True)
texto(s, Cm(17.5), Cm(3.8), Cm(15.5), Cm(13), leer("txt/07_recuperacion.txt", max_lineas=14), tam=10, color=GRIS)

# 12. Contribuciones, limites y mejoras
s = lamina("11. Contribuciones, limites y mejoras", "Trazabilidad: commits, bitacora y registros individuales P04, P07 y P08")
texto(s, Cm(1), Cm(3.8), Cm(15.5), Cm(13), [
    "Alejandro Pacheco Luna: evidencia y documentacion; integracion (36 commits), verificadores, release.",
    "Juan Pablo Kuri Ricardez: desarrollo web (JSP, JSF, Angular, nginx, CSP).",
    "Pedro Garcia Padilla: datos (modelo, migraciones, respaldo y rollback).",
    "Ariadna Trejo Alvarez: evidencia y documentacion (acta, F02, trazabilidad, lista OWASP, indices).",
    "Limite declarado: los commits estan a nombre de la cuenta integradora; la contribucion individual se documenta en los registros y la bitacora.",
], tam=14, vinetas=True)
texto(s, Cm(17.5), Cm(3.8), Cm(15.5), Cm(13), [
    "No verificado: TLS; Linux/macOS; concurrencia y carga; caducidad real del token.",
    "Pendiente: reproduccion por otro integrante en maquina limpia; Dependency-Check; confirmacion de F02.",
    "Mejoras, en orden: tabla de usuarios con alta por coordinacion; TLS en nginx y broker; retencion de evento_iot; limite de intentos compartido si hay varias instancias; Dependency-Check en el verificador; verify ALL en maquina limpia.",
    "Lo que aprendimos: el mismo flujo en Web 1.0 a 4.0 cambia de vista, no de reglas; contrato antes que codigo; evidencia como salida de un script; declarar lo pendiente sin maquillarlo.",
], tam=14, vinetas=True)

prs.save(OUT)
print("presentacion generada en", OUT)
