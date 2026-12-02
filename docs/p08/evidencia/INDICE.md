# P08 - Indice de evidencia frente a R08 (14 puntos)

Producto de equipo DSW-E01 con defensa individual: en Eminus va `P08_EQUIPO_01` (informe tecnico, presentacion y
release) y `P08_APELLIDO_NOMBRE` (defensa y reflexion de cada integrante). Toda la evidencia de esta carpeta la
produce `./scripts/verify-module.sh ALL` (`scripts/verify-all.sh`) en una sola corrida sobre el commit congelado;
rutas, equipo y usuario del sistema se sustituyen por `<REPO>`, `<HOME>`, `<EQUIPO>` y `<USUARIO>`, los tokens se
recortan y las contrasenas no se imprimen.

Evidencias minimas de la guia: **Release** (`release/huerto-1.0.0.zip`, etiqueta `v1.0.0`, GitHub Releases),
**Dossier** (`../informe-tecnico.md`, `docs/entrega/P08_EQUIPO_01.pdf`), **Pruebas** (`txt/13_resumen.txt` y las
carpetas `m02/`, `m03/`, `m05/`, `p07/`), **Demostracion y defensa** (`../demostracion.md`,
`docs/entrega/P08_EQUIPO_01_presentacion.pptx`, `../individual/`).

## R08.1 Integracion del proyecto: componentes conectados y alcance cumplido (3 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Resumen de la corrida integral con el RESULTADO de cada modulo (M02, M03, M05, P07, pila Docker, recuperacion) | los seis incrementos funcionan sobre el mismo commit y la misma base | `txt/13_resumen.txt` | VERIFICADO |
| Pila Docker: seis contenedores sanos, cabeceras, salud por nginx, dashboard con telemetria real bajo la CSP | cliente, API, base, broker y simulador conectados | `txt/06_pila_docker.txt`, `img/06_dashboard_por_nginx.png` | VERIFICADO |
| Trazabilidad RF01 a RF09 y CA01 a CA06 con el caso que verifica cada uno | alcance del acta y de la ficha cumplido; extensiones declaradas | `../informe-tecnico.md` seccion 3 | VERIFICADO (CA05 PENDIENTE por otro integrante) |
| Estado inicial: commit, arbol limpio, versiones | la evidencia corresponde a un commit congelado | `txt/00_estado_inicial.txt` | VERIFICADO |

## R08.2 Funcionamiento tecnico: recorrido reproducible y manejo de errores (3 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Contrato: 84 casos (33 positivos, 51 negativos) validados contra el esquema | 2xx/4xx segun contrato; la base no cambia en los negativos | `p07/txt/pruebas_api_resultados.txt`, `p07/txt/pruebas_api.txt` | VERIFICADO |
| Navegador Angular: 26 casos con capturas | recorrido con los tres roles, errores visibles, atencion de alertas, dashboard | `p07/txt/recorrido_angular.txt`, `p07/img/` | VERIFICADO |
| Navegador JSF: 26 casos con capturas | el mismo flujo en Web 2.0, incluida la base no disponible | `m03/txt/pruebas_jsf_resultados.txt`, `m03/img/` | VERIFICADO |
| Protocolo HTTP de Web 1.0 reconstruido desde el commit `832f377` | el incremento inicial sigue ejecutable | `m02/txt/16_resumen.txt`, `txt/01_m02.log` | VERIFICADO |
| Recuperacion: base detenida -> 503 (no 500), POST 503, base arriba -> 200 sin reiniciar | manejo de errores de infraestructura | `txt/07_recuperacion.txt` | VERIFICADO |
| Broker detenido y reconexion | la API sigue sirviendo sin MQTT | `docs/p06/evidencia/txt/14_broker_detenido.txt` | VERIFICADO (P06) |
| Guion de demostracion con comandos | el recorrido se repite sin capturas | `../demostracion.md` | VERIFICADO |

## R08.3 Documentacion, repositorio y trazabilidad: README, informe y commits (2 pts)

| Evidencia | Archivo | Estado |
|---|---|---|
| README con requisitos, estructura, ejecucion por incremento, verificacion y equipo | `README.md` | VERIFICADO |
| Informe tecnico: alcance, arquitectura, requisitos, pruebas, seguridad, despliegue, contribuciones, conclusiones | `../informe-tecnico.md` | VERIFICADO |
| Guia de despliegue sin credenciales reales, con respaldo y rollback | `docs/p07/despliegue.md` | VERIFICADO |
| Historial: 36 commits del 2026-09-11 al 2026-12-02, un commit de cierre por incremento, etiqueta `v1.0.0` | `git log --oneline`, `git tag` | VERIFICADO |
| Bitacora con 53 entradas (hora, comando, resultado), incluidos los fallos | `docs/bitacora.md` | VERIFICADO |
| Acta, F02, modelo de datos, trazabilidad por incremento | `docs/acta-proyecto.md`, `docs/F02-seleccion-proyecto.md`, `docs/modelo-datos.md`, `docs/p0x/trazabilidad-*.md` | VERIFICADO; confirmacion de F02 PENDIENTE |

## R08.4 Informe y presentacion: sintesis tecnica y demostracion (2 pts)

| Evidencia | Archivo | Estado |
|---|---|---|
| Informe de equipo | `docs/entrega/P08_EQUIPO_01.pdf` | ENTREGADO |
| Presentacion de la demostracion (12 laminas) | `docs/entrega/P08_EQUIPO_01_presentacion.pptx` | ENTREGADO |
| Diagramas de arquitectura final y evolucion | `../diagramas/01_arquitectura_final.png`, `02_evolucion.png` | VERIFICADO |
| Release liberable con sumas SHA-256 | `release/huerto-1.0.0.zip`, GitHub Releases `v1.0.0` | VERIFICADO |

## R08.5 Defensa individual: explicacion y resolucion de preguntas (3 pts)

| Evidencia | Archivo | Estado |
|---|---|---|
| Defensa de Alejandro Pacheco Luna: aportaciones, tres decisiones, un error resuelto, preguntas esperadas | `../individual/P08_PACHECO_ALEJANDRO.md`, `docs/entrega/P08_PACHECO_ALEJANDRO.pdf` | ENTREGADO |
| Defensas de Juan Pablo Kuri Ricardez, Pedro Garcia Padilla y Ariadna Trejo Alvarez, segun su responsabilidad en el acta | `docs/entrega/P08_KURI_JUANPABLO.pdf`, `P08_GARCIA_PEDRO.pdf`, `P08_TREJO_ARIADNA.pdf` | ENTREGADO |
| Preguntas preparadas con su respuesta y el archivo que la sostiene | `../demostracion.md` seccion 5 | VERIFICADO |

## R08.6 Reflexion final: aprendizajes, limites y mejoras (1 pt)

| Evidencia | Archivo | Estado |
|---|---|---|
| Reflexion individual (aprendizajes, limites, mejoras propuestas) | `../individual/P08_PACHECO_ALEJANDRO.md` seccion 5 y los registros de los demas integrantes | ENTREGADO |
| Conclusiones del equipo | `../informe-tecnico.md` seccion 8 | VERIFICADO |

## Declaracion de estados al cierre

- **VERIFICADO**: todo lo de las tablas anteriores con archivo en esta carpeta, en la corrida del 2026-12-02.
- **NO_VERIFICADO**: TLS; despliegue en Linux/macOS; concurrencia y carga; caducidad real del token (probada con reloj fijo).
- **PENDIENTE**: reproduccion por otro integrante en maquina limpia (CA05); OWASP Dependency-Check; confirmacion del facilitador en F02.
