# P07 - Indice de evidencia frente a R07

Producto de equipo DSW-E01 con evidencia individual: entrega en Eminus como `P07_EQUIPO_01` y `P07_APELLIDO_NOMBRE`.
La evidencia de esta carpeta la genera `./scripts/verify-module.sh P07` (todo lo de P06 mas la lista de seguridad);
`txt/16_cabeceras_nginx.txt` se toma con `curl -I` contra la pila Docker. Las rutas locales, el nombre del equipo y
el usuario del sistema se sustituyen por `<REPO>`, `<HOME>`, `<EQUIPO>` y `<USUARIO>`; los tokens se recortan y las
contrasenas no se imprimen.

Evidencias minimas de la guia: **Reporte** (`../lista-owasp.md`, `../pruebas.md`), **Configuracion**
(`txt/15_revision_seguridad.txt`, `docker/`, `nginx.conf`), **Pruebas** (`txt/pruebas_api_resultados.txt`,
`txt/02_pruebas_api_unitarias.txt`, `txt/recorrido_angular.txt`), **Despliegue y evidencia individual**
(`../despliegue.md`, `txt/16_cabeceras_nginx.txt`, `../individual/`).

## R07.1 Lista OWASP aplicada: controles revisados y resultado (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Lista por categoria A01 a A10 con estado de cada control | Revision completa; siete hallazgos corregidos (H1 a H7); riesgos declarados con motivo | `../lista-owasp.md` | VERIFICADO |
| Revision automatizada: 46 controles sobre el repositorio y la API en marcha | Resultado reproducible (`Fallos: 0`; un PENDIENTE declarado) | `txt/15_revision_seguridad.txt` | VERIFICADO |
| Arbol de dependencias | Base para revisar versiones (A06) | `txt/15b_dependencias.txt` | VERIFICADO |
| Pruebas unitarias de los controles nuevos | `LimiteIntentosTest`, `SeguridadHttpTest` | `txt/02_pruebas_api_unitarias.txt` | VERIFICADO |

## R07.2 Validacion y datos sensibles: entradas controladas y secretos excluidos (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Casos 400/422 del contrato (lecturas, anotaciones, telemetria) | Entradas controladas en el servidor; la base no cambia | `txt/pruebas_api.txt` | VERIFICADO |
| Errores vistos en el navegador | Lo que el cliente muestra viene de la API | `img/06`, `img/07`, `img/14`, `img/15`, `img/16` | VERIFICADO |
| Secretos excluidos | `docker/.env` no versionado; `application.properties` solo `${...}`; `usuarios.properties` con hashes; broker con archivo de contrasenas generado; sin secretos literales en el codigo | `txt/15_revision_seguridad.txt` (seccion A02/A05) | VERIFICADO |
| Evidencia anonimizada | Sin rutas privadas, equipo ni usuario; tokens recortados | toda la carpeta | VERIFICADO |

## R07.3 Pruebas funcionales: casos, resultados y correcciones (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Las cinco pruebas de la consigna (P1, P2, N1, N2, E2E) con su resultado | Positivas, negativas y extremo a extremo | `../pruebas.md` seccion 1 | VERIFICADO |
| Resumen de la verificacion completa | Todo en verde en una sola corrida | `txt/13_resumen.txt` | VERIFICADO |
| Contrato: 84 casos (33 positivos, 51 negativos) | Cada respuesta validada contra el esquema | `txt/pruebas_api_resultados.txt`, `txt/pruebas_api.txt` | VERIFICADO |
| Recorrido en navegador: 26 casos, con capturas | Extremo a extremo con los tres roles y el dashboard | `txt/recorrido_angular.txt`, `img/` | VERIFICADO |
| JUnit (58) y Karma (11) | Unidades y contratos sin base | `txt/01_build_api.txt`, `txt/02_pruebas_api_unitarias.txt`, `txt/06_pruebas_frontend.txt` | VERIFICADO |
| Tabla de defectos y correcciones | Que prueba destapo cada defecto y como se comprobo la correccion | `../pruebas.md` seccion 3; `../../bitacora.md` | VERIFICADO |

## R07.4 Guia de despliegue: pasos completos y reproducibles (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Guia | Requisitos, configuracion sin credenciales reales, arranque, comprobacion, operacion, respaldo, actualizacion y rollback con disparadores | `../despliegue.md` | VERIFICADO |
| Pila Docker en marcha con las cabeceras de seguridad de nginx y el cliente funcionando bajo la CSP | `docker compose ps`, `curl -I` y recorrido por nginx sin errores de consola | `txt/16_cabeceras_nginx.txt`, `img/26_dashboard_por_nginx.png` | VERIFICADO |
| Definicion reproducible | `docker/docker-compose.yml`, Dockerfiles, `docker/.env.example`, migraciones idempotentes | repositorio | VERIFICADO |

## R07.5 Evidencia individual: contribucion tecnica identificable (2 pts)

| Evidencia | Archivo | Estado |
|---|---|---|
| Registro individual de Alejandro Pacheco Luna: aportaciones, decision defendida, defecto encontrado | `../individual/P07_PACHECO_ALEJANDRO.md` | ENTREGADO |
| Registros individuales de Ariadna Trejo Alvarez, Juan Pablo Kuri Ricardez y Pedro Garcia Padilla, redactados a partir de su responsabilidad en el acta (evidencia y documentacion, desarrollo web, datos) | `docs/entrega/P07_TREJO_ARIADNA.pdf`, `P07_KURI_JUANPABLO.pdf`, `P07_GARCIA_PEDRO.pdf` | ENTREGADO |
| Bitacora del incremento | `../../bitacora.md`, entradas 43 a 53 | VERIFICADO |
| Historial de commits | `git log --format='%h %an %ad %s' --date=short 2f3f8a7..HEAD` | VERIFICADO |

## Capturas

Las 25 capturas del recorrido son las mismas que en P06 (`img/01` a `img/25`), tomadas en la corrida de P07.
`img/26_dashboard_por_nginx.png` es el dashboard servido por nginx en la pila Docker, con la CSP activa y el
simulador del contenedor publicando (los cinco dispositivos en linea).
