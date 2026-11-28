# P07 - Verificacion, estados y limitaciones

Verificacion completa el 2026-11-27 en el equipo de desarrollo: Windows 11, Java 11.0.32, Maven 3.9.9, Node 18.20.8,
PostgreSQL 16.15 y Mosquitto 2.0 en Docker. Commit de partida: cierre de P06 (mismo dia). La evidencia de
`evidencia/txt` e `evidencia/img` es de la corrida final.

## Como se verifico

```bash
./scripts/verify-module.sh P07        # tabla 1: todo lo de P06 mas la lista de seguridad contra la API en marcha
docker compose -f docker/docker-compose.yml --profile app --profile iot up -d --build   # tabla 2: la pila Docker
./scripts/cleanup.sh
```

La guia pide `./scripts/verify-module.sh M05`; aqui `M05` ya era la verificacion de P05 y por eso el modulo se llama
`P07` (ver README, seccion 10.5).

## 1. Resultado de `verify-module.sh P07`

| # | Paso | Resultado | Evidencia |
|---|---|---|---|
| 1-10 | Versiones, compilacion de la API con **58 pruebas** JUnit (54 de P06 + 4 de P07), jar, propiedades sin credenciales, cliente (11 specs), contrato 0.6.0, PostgreSQL y migraciones | VERIFICADO | `txt/00` a `txt/08c` |
| 11 | Broker con autenticacion; publicacion anonima rechazada | VERIFICADO | `txt/08d_broker_mqtt.txt` |
| 12 | API arriba con MQTT; salud 200 | VERIFICADO | `txt/09`, `txt/10` |
| 13 | Simulador por MQTT y corte brusco; mensajes reales y ultima voluntad en el broker | VERIFICADO | `txt/10b`, `txt/10c` |
| 14 | **Lista de seguridad**: 46 controles, `Fallos: 0`, un PENDIENTE declarado | VERIFICADO | `txt/15_revision_seguridad.txt`, `txt/15b_dependencias.txt` |
| 15 | Contrato: **84 de 84** | VERIFICADO | `txt/pruebas_api_resultados.txt` |
| 16 | Navegador: **26 de 26** | VERIFICADO | `txt/recorrido_angular.txt`, `img/` |
| 17 | Persistencia y apagado | VERIFICADO | `txt/12`, `txt/13_resumen.txt` |

## 2. La pila Docker con el endurecimiento de P07

| Caso | Resultado | Evidencia |
|---|---|---|
| Sin `JWT_SECRET` en `docker/.env`, `docker compose up` se niega a arrancar la API (mensaje claro) | VERIFICADO | primera corrida de P07 (`txt/08d_broker_mqtt.txt` de esa corrida; bitacora 49) |
| Con `docker/.env` completo: seis contenedores sanos, imagenes `0.6.0` | VERIFICADO | `txt/16_cabeceras_nginx.txt` |
| `curl -I http://localhost/`: sin version de nginx; `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Content-Security-Policy`; en `/api` ademas `Cache-Control: no-store` | VERIFICADO | `txt/16_cabeceras_nginx.txt` |
| El cliente carga y funciona con la CSP, sin errores de consola, y el dashboard muestra los 5 dispositivos en linea con el simulador del contenedor | VERIFICADO (a la tercera: ver fallos H7 y bitacora 52) | `txt/16_cabeceras_nginx.txt`, `img/26_dashboard_por_nginx.png` |

## 3. Fallos que encontramos al probar

| Fallo | Como aparecio | Correccion |
|---|---|---|
| Primera corrida de `verify-module.sh P07`: el paso del broker fallo porque `docker/.env` venia de antes de P07 sin `JWT_SECRET` y compose valida todas las variables aunque solo se pida `mqtt` | `txt/08d_broker_mqtt.txt` | El verificador completa un `.env` viejo con las variables nuevas del ejemplo |
| Dos falsos positivos de `revisar_seguridad.sh` (comodin de CORS en un comentario; formato de `usuarios.properties`) | primera corrida estatica | El script lee solo lineas de codigo y reconoce `rol:iteraciones:sal:hash` |
| Con la CSP activa, el cliente compilado traia `onload="this.media='all'"` (CSS critico incrustado por el CLI de Angular) y la hoja global no cargaba (H7) | recorrido por nginx con Playwright (errores de consola) | `inlineCritical: false` en `angular.json` |
| La API en Docker perdia la suscripcion MQTT (0 de 5 en linea): `clientId` fijo con sesion persistente, dos instancias se expulsaban; suscripcion bloqueante en el callback | recorrido por nginx (bitacora 52) | `cleanSession=true`, id por instancia (`MQTT_CLIENT_ID`), suscripcion en hilo aparte |

## 4. Lo que no esta verificado o queda pendiente

| Asunto | Estado | Nota |
|---|---|---|
| TLS en nginx y en el broker | DECLARADO | laboratorio en `localhost` |
| OWASP Dependency-Check | PENDIENTE | necesita descargar la base NVD |
| Concurrencia y carga | NO_VERIFICADO | proteccion por construccion en el cambio de estado |
| Despliegue en Linux/macOS | NO_VERIFICADO | solo Windows 11 |
| Reproduccion por otro integrante en maquina limpia | PENDIENTE | |
| Registros individuales de los otros integrantes | PENDIENTE | cada quien entrega el suyo |
| Confirmacion del facilitador en F02 | PENDIENTE | no se afirma que este confirmada |

## 5. Contribuciones del equipo en P07

Las registra cada integrante en `docs/p07/individual/`. Los commits de P06 y P07 estan a nombre de la cuenta que hizo
la integracion (`zywoxxx`).
