# P06 - Indice de evidencia frente a R06

Producto de equipo DSW-E01: entrega en Eminus como `P06_EQUIPO_01`. Toda la evidencia la genera
`./scripts/verify-module.sh P06`. Las rutas locales, el nombre del equipo y el usuario del sistema se sustituyen por
`<REPO>`, `<HOME>`, `<EQUIPO>` y `<USUARIO>`; los tokens se recortan y las contrasenas no se imprimen.

Evidencias minimas de la guia: **Simulador** (`txt/10c_simulador.txt`, `scripts/simulador_iot.py`), **Mensajes MQTT**
(`txt/10b_mensajes_mqtt.txt`), **Datos persistidos** (`txt/12_postgres_despues.txt`), **Dashboard** (`img/21` a `img/23`).

## R06.1 Integracion IoT: origen, recepcion y tratamiento de datos (3 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Salida del simulador | Origen: que publico, cuando y que anomalias simulo; segunda corrida con corte brusco | `txt/10c_simulador.txt` | VERIFICADO |
| Mensajes reales en el broker | Recepcion: 32 mensajes en `huerto/telemetria/+` y la ultima voluntad en `huerto/estado/+`, capturados con `mosquitto_sub` | `txt/10b_mensajes_mqtt.txt` | VERIFICADO |
| Arranque de la API conectada al broker | `MQTT conectado`, suscripcion a los dos temas | `txt/09_api_arranque.txt` | VERIFICADO |
| Tratamiento | Casos 65 a 84 del contrato: aceptados, ocho motivos de rechazo con la base sin cambio, duplicado, alerta | `txt/pruebas_api.txt`, `txt/pruebas_api_resultados.txt` | VERIFICADO |
| Pruebas unitarias del tratamiento | `ReglasTelemetriaTest` (5), `IngestaServiceTest` (7), `TelemetriaControllerTest` (5) | `txt/02_pruebas_api_unitarias.txt` | VERIFICADO |
| Esquema de telemetria y codigo | `MensajeTelemetria`, `ReglasTelemetria`, `IngestaService`, `MqttSuscriptor`, `TelemetriaController` | repositorio; `../arquitectura.md` seccion 2 y 3 | VERIFICADO |

## R06.2 Dashboard: visualizacion funcional y estados comprensibles (3 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Dashboard completo | Estado de la fuente (broker, ingesta, frecuencia), tarjetas por dispositivo con ultimo valor y estado `sin senal (N s)`, grafica con umbral, bitacora con motivos legibles | `img/21_dashboard.png` | VERIFICADO |
| Bitacora filtrada a rechazados | Cada dato anomalo con su valor y el motivo en texto | `img/22_dashboard_rechazados.png` | VERIFICADO |
| Desconexiones | Eventos de ultima voluntad en la bitacora | `img/23_dashboard_desconexiones.png` | VERIFICADO |
| Recorrido en navegador | Casos 22 a 24: tarjetas, grafica del sensor elegido con puntos de alerta, filtro de rechazos | `txt/recorrido_angular.txt` | VERIFICADO |
| Pruebas del cliente | 11 specs, 2 de P06 (parametros de serie y de eventos) | `txt/06_pruebas_frontend.txt` | VERIFICADO |
| Codigo | `DashboardComponent`, estilos de estado | `frontend-angular/src/app/dashboard/` | repositorio |

## R06.3 Historial PostgreSQL: persistencia y consulta temporal (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Migracion | `sql/05` aplicada dos veces sin error; `evento_iot` existe | `txt/08c_migracion_p06.txt` | VERIFICADO |
| Estado antes y despues | Conteos; ultimas lecturas con `origen = simulado`; seccion (g) con la bitacora por dispositivo y estado | `txt/08_postgres_antes.txt`, `txt/12_postgres_despues.txt` | VERIFICADO |
| Consulta temporal | Caso "serie temporal" del contrato: puntos ordenados por instante dentro de la ventana, con origen y alerta | `txt/pruebas_api.txt` | VERIFICADO |
| Modelo | `evento_iot`, dos relojes (dispositivo y servidor), indices, consultas laterales | `../modelo-datos.md` | VERIFICADO |

## R06.4 Eventos, MQTT o lectura periodica: mecanismo reproducible y justificado (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Broker en marcha con autenticacion; publicacion anonima rechazada | Mecanismo reproducible con un comando y con control de acceso | `txt/08d_broker_mqtt.txt` | VERIFICADO |
| Ultima voluntad | El broker publico `huerto/estado/SEN-A-TEMP-01` al corte brusco del simulador | `txt/10b_mensajes_mqtt.txt`, caso 84 del contrato | VERIFICADO |
| Justificacion | Decisiones D18 (MQTT + HTTP), D19 (Paho dentro de la API), D23 (duplicados por QoS 1), D24 (dashboard por consulta periodica) | `../arquitectura.md` seccion 4 | VERIFICADO |
| Reproducibilidad | `docker/docker-compose.yml` perfil `iot`, `docker/mosquitto/`, `docker/simulador/Dockerfile`, semilla del simulador | repositorio; `txt/13_resumen.txt` | VERIFICADO |

## R06.5 Analisis y alertas: reglas, interpretacion y respuesta visible (2 pts)

| Evidencia | Que demuestra | Archivo | Estado |
|---|---|---|---|
| Telemetria fuera del umbral genera alerta | Caso "valor 38" del contrato: 201 con `alerta: ALTA`, `+1` en `alerta` | `txt/pruebas_api.txt` | VERIFICADO |
| Interpretacion en el dashboard | Tarjeta con etiqueta ALTA junto al ultimo valor y conteo de alertas pendientes; puntos rojos en la grafica; bitacora con "alerta ALTA" | `img/21_dashboard.png` | VERIFICADO |
| Respuesta | El responsable atiende la alerta generada por la fuente igual que las manuales (`/alertas`, P05) | `txt/recorrido_angular.txt` casos 12 y 13 | VERIFICADO |
| Reglas | `ReglasLectura.nivelAlerta` reutilizada; limites inclusivos; rango fisico antes del umbral | `txt/02_pruebas_api_unitarias.txt` | VERIFICADO |

## Capturas nuevas de P06

| Archivo | Contenido |
|---|---|
| `img/21_dashboard.png` | Dashboard completo con el simulador recien detenido: tarjetas `sin senal`, grafica y bitacora |
| `img/22_dashboard_rechazados.png` | Bitacora filtrada: valores anomalos con su motivo |
| `img/23_dashboard_desconexiones.png` | Bitacora filtrada: ultima voluntad del dispositivo |
| `img/24_token_invalido.png`, `img/25_swagger_ui.png` | Igual que en P05, renumeradas; Swagger ahora con 18 operaciones |

Las capturas 01 a 20 son las del recorrido de P05 y se conservan porque el recorrido completo se repite en cada
verificacion.
