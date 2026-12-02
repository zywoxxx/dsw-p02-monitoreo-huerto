# P08 - Defensa individual y reflexion final

| | |
|---|---|
| Estudiante | Alejandro Pacheco Luna |
| Matricula | zs23020602 |
| Cuenta de GitHub | `zywoxxx` |
| Equipo | DSW-E01 |
| Proyecto | PR09 - Monitoreo de huerto o ambiente, release 1.0.0 |
| Actividad | P08 - Proyecto integrador final y defensa (R08: defensa individual 3 pts, reflexion 1 pt) |
| Responsabilidad en el acta | Evidencia y documentacion; integracion en el repositorio |
| Fecha | 2026-12-02 |

## 1. Que hice en el proyecto

| Incremento | Mi parte | Donde se ve |
|---|---|---|
| P02 a P03 | estructura del repositorio, verificadores `M02` y `M03`, evidencia anonimizada, documentos de entrega | `scripts/verify-module.sh`, `docs/evidencia`, `docs/p03` |
| P04 a P05 | contrato OpenAPI, pruebas del contrato (`pruebas_api.py`) y del navegador (`recorrido_angular.py`), pila Docker con nginx | `docs/p04/openapi.yaml`, `scripts/verify-m04.sh`, `docker/` |
| P06 | integracion de la fuente IoT (simulador, broker, ingesta, dashboard) y su verificacion | `api-spring/.../telemetria`, `scripts/simulador_iot.py`, `docs/p06` |
| P07 | lista OWASP, limite de intentos, cabeceras y CSP, secretos obligatorios, guia de despliegue | `docs/p07`, `scripts/revisar_seguridad.sh` |
| P08 | verificador integral `ALL` (M02 desde el historial, M03, M05, P07, pila Docker, recuperacion), release 1.0.0, informe tecnico, guion de demostracion | `scripts/verify-all.sh`, `scripts/release.sh`, `docs/p08` |

Los commits estan a nombre de mi cuenta porque hice la integracion; la bitacora (53 entradas) registra cada corrida
con hora, comando y resultado, incluidas las que fallaron.

## 2. Tres decisiones que defiendo

**Verificar el historial, no solo el estado final.** P02 ya no esta en el arbol actual: P03 sustituyo el WAR en el
mismo `pom`. Para que la trazabilidad fuera "desde la delimitacion hasta la liberacion", el verificador integral
reconstruye P02 desde el commit `832f377` con `git worktree` y corre su propio `verify-module.sh M02` contra la base
actual. Alternativa: declararlo como evidencia conservada. Preferi ejecutarlo: la guia pide que el producto se pueda
reconstruir con los comandos declarados, y asi el informe no depende de evidencia de septiembre.

**Rechazar en lugar de corregir.** Desde P02, 24.555 se rechaza en lugar de redondearse; en P06 lo mismo con la
telemetria, y ademas el rechazo queda con motivo en `evento_iot`. La alternativa (redondear, recortar al rango)
produce datos "limpios" que esconden un sensor mal calibrado. Lo defiendo con el riesgo principal de F02: presentar
simulacion como medicion real. Corregir en silencio es una forma de eso.

**Rollback de codigo, no de esquema.** Todas las migraciones agregan y son idempotentes; la version anterior corre
sobre el esquema nuevo. Volver atras es `git checkout` del commit anterior y reconstruir las imagenes; los datos se
restauran de un respaldo solo si hace falta. Una migracion inversa que borre `evento_iot` destruiria datos por un
problema de codigo. Lo probe en la demostracion (seccion 3.3 de `docs/p08/demostracion.md`).

## 3. Un error que encontre con mis pruebas y como lo resolvi

Al comprobar la release en Docker, el dashboard mostraba 0 de 5 dispositivos en linea aunque el simulador publicaba.
El registro de la API decia `Timed out as no activity` y despues `No fue posible suscribirse`. Dos causas: el
cliente MQTT usaba un identificador fijo con sesion persistente, asi que la API de Docker y la de las pruebas locales
se expulsaban entre si en el broker; y la suscripcion se hacia dentro del callback de conexion, que espera el SUBACK
por el mismo hilo y se bloqueaba. Correccion: sesion limpia, identificador por instancia y suscripcion en un hilo
aparte (bitacora 52, decision D19b). No se habia visto antes porque el verificador de P06 levanta una sola instancia.
Lo que aprendi: la verificacion de la pila completa no es opcional; por eso el verificador integral la incluye.

## 4. Preguntas que espero y como las respondo

- *Por que no usaron Spring Security.* Porque el acta fija tres roles y un token sin estado; `TokenService` y
  `TokenFilter` son 200 lineas que puedo explicar linea por linea. Lo que se pierde (revocacion, integraciones) esta
  declarado.
- *Que pasa si se cae la base.* 503, no 500; la API no se reinicia; al volver la base responde 200 en segundos.
  Esta en `docs/p08/evidencia/txt/07_recuperacion.txt`.
- *Como saben que la evidencia corresponde al codigo.* Cada resumen lleva el commit; el verificador integral exige
  arbol limpio; la release lleva sumas SHA-256.
- *Que no esta verificado.* TLS, Dependency-Check, concurrencia, Linux, reproduccion por otro integrante, F02.

## 5. Reflexion final

**Aprendizajes.** La evolucion Web 1.0 a 4.0 se entiende mejor construyendola sobre el mismo problema: el flujo
registrar-alertar-anotar es el mismo en JSP, JSF, Angular y MQTT, y lo que cambia es donde vive el estado y quien
valida. Aprendi a escribir un contrato antes que el codigo y a dejar que las pruebas lo defiendan; a tratar la
evidencia como salida de un script y no como capturas; y a declarar lo pendiente sin maquillarlo, porque un
NO_VERIFICADO honesto vale mas que un VERIFICADO que nadie puede repetir.

**Limites.** El proyecto corre en una sola maquina, sin TLS, con usuarios en un archivo y sin pruebas de carga. La
integracion la hice yo desde mi cuenta, lo que deja la contribucion de los demas fuera del historial de git. Dos
incrementos (P06 y P07) se hicieron el mismo dia, con P06 fuera de plazo; eso se nota en la bitacora y no lo oculto.

**Mejoras que propondria.** Una tabla de usuarios con alta por coordinacion; TLS en nginx y en el broker; que cada
integrante haga commits desde su cuenta y corra `verify-module.sh ALL` en su maquina; Dependency-Check dentro del
verificador; y una politica de retencion para `evento_iot`, que hoy solo se vacia con `cleanup.sh`.
