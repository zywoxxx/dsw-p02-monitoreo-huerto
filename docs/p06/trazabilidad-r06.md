# P06 - Trazabilidad: requisito -> componente -> prueba -> evidencia -> criterio R06

"Contrato NN" es el caso NN de `scripts/pruebas_api.py` (`evidencia/txt/pruebas_api_resultados.txt`); "navegador NN"
el de `scripts/recorrido_angular.py` (`evidencia/txt/recorrido_angular.txt`); "JUnit" las pruebas de
`api-spring/src/test/.../telemetria`; "verificador" los pasos de `verify-module.sh P06` (`evidencia/txt/13_resumen.txt`).
Los numeros de caso son los de la corrida final; ver `verificacion.md`.

Estados: **VERIFICADO**, **NO_VERIFICADO**, **PENDIENTE**.

## 1. Requisitos de la ficha PR09 que cubre P06

| RF / CA | Requisito | Componentes | Prueba | Estado |
|---|---|---|---|---|
| RF09 | Fuente IoT simulada que registre dispositivo, instante, variable, unidad y valor | `simulador_iot.py`; broker Mosquitto; `MqttSuscriptor`, `TelemetriaController.ingresar`, `IngestaService`; `lectura.origen = 'simulado'`, `evento_iot` | verificador (simulador, mensajes del broker), contrato de telemetria, JUnit `IngestaServiceTest`, `ReglasTelemetriaTest` | VERIFICADO |
| RF03 / RF06 | Las lecturas simuladas siguen las reglas del huerto (rango fisico, umbral, alerta en la misma transaccion) | `IngestaService` reutiliza `ReglasLectura` y `LecturaRepository.insertarAlerta` | contrato "valor 38" y "valor 150"; JUnit | VERIFICADO |
| RF05 | Historial temporal consultable | `TelemetriaRepository.serie`, `GET /api/telemetria/serie`; grafica del dashboard | contrato "serie"; navegador "serie temporal" | VERIFICADO |
| RF07 | Persistencia relacionada | `evento_iot` con FK a `sensor` y `lectura`; migracion `sql/05` | verificador (migracion idempotente), `08_postgres_antes` / `12_postgres_despues` | VERIFICADO |
| RF08 | API documentada | `openapi.yaml` 0.6.0 (18 operaciones) | contrato "springdoc frente al contrato" | VERIFICADO |
| CA04 | Evento IoT simulado de punta a punta con cambio persistido visible | simulador -> broker -> API -> PostgreSQL -> dashboard | verificador + navegador "dashboard" | VERIFICADO |
| CA02 | Lo invalido se rechaza sin alterar datos y con mensaje comprensible | `ReglasTelemetria`, `IngestaService.rechazar`, bitacora con motivo | contrato (8 rechazos), navegador "bitacora filtrada a rechazados" | VERIFICADO |
| Riesgo F02 | No presentar simulacion como medicion real | `origen = 'simulado'` en la base; etiqueta `simulado` en lecturas, serie y dashboard | navegador "dashboard" (texto fijo y etiquetas) | VERIFICADO |

## 2. Lo que pide la consigna, donde esta y como se comprobo

| Consigna | Donde | Comprobacion |
|---|---|---|
| Una sola fuente IoT simulada o controlada | el simulador (un solo programa) que representa los cinco sensores de la semilla | `10c_simulador.txt` |
| Registrar dispositivo, fecha-hora, variable, unidad y valor en PostgreSQL | `evento_iot` (los cinco campos tal cual llegaron) y `lectura` (valor, instante del dispositivo, sensor -> variable y unidad) | `12_postgres_despues.txt` seccion (g); contrato "telemetria valida" comprueba `origen = 'simulado'` en la base |
| Dashboard | `/dashboard`: fuente, dispositivos, serie, bitacora | `img/21_dashboard.png`, `img/22_dashboard_rechazados.png`, `img/23_dashboard_desconexiones.png` |
| Frecuencia | `IOT_INTERVALO` (5 s) en simulador y API; `plazoSinSenalSegundos` = 15; dashboard cada 5 s | `GET /api/telemetria/estado` (contrato "estado de la fuente") |
| Datos anomalos | 10 motivos de rechazo; se conservan con el valor recibido | contrato (8 casos de 422), navegador "bitacora filtrada", `10b_mensajes_mqtt.txt` muestra lo que el simulador mando |
| Desconexion | ultima voluntad MQTT -> `DESCONECTADO`; silencio -> `SIN_SENAL`; broker caido -> evento del sistema | verificador ("el broker publico la ultima voluntad"), contrato "canal MQTT" (hay desconexiones), `img/23` |
| Control de seguridad | broker sin anonimos; clave de dispositivo para HTTP; tema manda sobre cuerpo; limite de tamano | verificador ("el broker rechaza publicaciones sin credenciales"), contrato "sin clave ... 401" |
| Simulador o fuente, API, persistencia, evidencia reproducible | `scripts/simulador_iot.py`, `api-spring`, `sql/05`, `verify-module.sh P06` | `13_resumen.txt` |

## 3. Criterios de R06

| Criterio | Pts | Que lo demuestra | Evidencia |
|---|---|---|---|
| Integracion IoT: origen, recepcion y tratamiento de datos | 3 | simulador (origen) -> mensajes reales en el broker (recepcion) -> `IngestaService` con 10 motivos de rechazo y alerta (tratamiento) | `txt/10c_simulador.txt`, `txt/10b_mensajes_mqtt.txt`, `txt/pruebas_api.txt` (telemetria), `txt/02_pruebas_api_unitarias.txt` |
| Dashboard: visualizacion funcional y estados comprensibles | 3 | tarjetas con `en linea / sin senal / desconectado / sin datos / inactivo`, grafica con umbral y puntos con alerta, bitacora con motivos legibles, refresco cada 5 s | `img/21`, `img/22`, `img/23`, `txt/recorrido_angular.txt` |
| Historial PostgreSQL: persistencia y consulta temporal | 2 | `lectura` con instante del dispositivo, `evento_iot` con los dos relojes; `GET /api/telemetria/serie` con ventana `desde`/`hasta`; estado antes/despues | `txt/08_postgres_antes.txt`, `txt/12_postgres_despues.txt`, `txt/08c_migracion_p06.txt`, contrato "serie" |
| Eventos, MQTT o lectura periodica: mecanismo reproducible y justificado | 2 | Mosquitto en Docker con credenciales, QoS 1, ultima voluntad; simulador con semilla repetible; justificacion D18, D19, D24 | `txt/08d_broker_mqtt.txt`, `txt/10b_mensajes_mqtt.txt`, `arquitectura.md` |
| Analisis y alertas: reglas, interpretacion y respuesta visible | 2 | las reglas de umbral generan alertas sobre la telemetria; la tarjeta muestra la ultima alerta y las pendientes; la serie marca los puntos con alerta; el responsable las atiende en `/alertas` | contrato "valor 38", navegador "serie temporal", `img/21` |

## 4. De componente a requisito

| Componente nuevo | Atiende |
|---|---|
| `scripts/simulador_iot.py`, `docker/simulador/Dockerfile` | RF09, CA04 |
| `docker/mosquitto/*`, servicio `mqtt` | RF09 (mecanismo MQTT), seguridad |
| `MqttSuscriptor` | recepcion MQTT, desconexion, reconexion |
| `TelemetriaController` | ingesta HTTP (clave de dispositivo), consultas del dashboard |
| `IngestaService`, `ReglasTelemetria` | tratamiento, datos anomalos, duplicados, alertas (CA02, RF06) |
| `TelemetriaService`, `TelemetriaRepository` | estado por dispositivo (frecuencia, sin senal), bitacora, serie (RF05) |
| `sql/05_p06_evento_iot.sql`, `evento_iot` | RF07 |
| `DashboardComponent` | dashboard, estados comprensibles, analisis visible |
| `ApiService.estadoTelemetria/dispositivos/eventos/serie`, `modelos.ts` | RF08 |
| `verify-p06.sh`, casos de telemetria en `pruebas_api.py` y `recorrido_angular.py` | evidencia reproducible |

## 5. Continuidad

| Aspecto | P02-P03 | P04-P05 | P06 |
|---|---|---|---|
| `lectura.origen = 'simulado'` | existia; solo la semilla lo usaba | igual | lo escribe la fuente IoT en cada mensaje aceptado |
| Reglas de la lectura | `LecturaValidator` | `ReglasLectura` | las mismas, aplicadas a la telemetria por `IngestaService` |
| Alertas | generadas por la captura manual | mas atencion por el responsable | tambien generadas por la telemetria; el flujo de atencion no cambia |
| Fuentes de datos | formulario | formulario + API | formulario + API + simulador por MQTT/HTTP |
