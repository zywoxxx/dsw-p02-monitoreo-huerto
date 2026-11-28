# P07 - Evidencia individual de contribucion

| | |
|---|---|
| Estudiante | Alejandro Pacheco Luna |
| Cuenta de GitHub | `zywoxxx` |
| Equipo | DSW-E01 |
| Proyecto | PR09 - Monitoreo de huerto o ambiente |
| Actividad | P07 - Seguridad basica, pruebas y despliegue (R07, criterio de evidencia individual) |
| Responsabilidad en el acta | Evidencia y documentacion |
| Fecha | 2026-11-27 |

## 1. Que hice en P07 (y en P06, que fue el mismo dia)

Mi parte en el acta es evidencia y documentacion; en estos dos incrementos ademas hice la integracion en el
repositorio. Todo lo que sigue se puede ver en los commits de P06 y P07, que estan a nombre de mi cuenta, y en la
bitacora (entradas 43 a 50).

| Aportacion | Donde se ve |
|---|---|
| Lista de comprobacion OWASP aplicada al proyecto, con lo corregido y lo declarado | `docs/p07/lista-owasp.md` |
| Script que automatiza la lista (repositorio y API en marcha) y corre dentro del verificador | `scripts/revisar_seguridad.sh`, `scripts/verify-p07.sh` |
| Limite de intentos de acceso (429 con `Retry-After`) y sus pruebas | `LimiteIntentos`, `AuthController`, `LimiteIntentosTest`, `SeguridadHttpTest` |
| Cabeceras de seguridad en la API y en nginx; CSP del cliente; `server_tokens off`; limites de tamano | `CabecerasSeguridadFilter`, `frontend-angular/nginx.conf`, `application.properties` |
| Secretos fuera del repositorio: `JWT_SECRET` e `IOT_CLAVE` obligatorios en Docker; archivo de contrasenas del broker generado al arrancar | `docker/docker-compose.yml`, `docker/.env.example`, `docker/mosquitto/entrypoint.sh` |
| Reporte de pruebas con las cinco que pide la consigna y la tabla de defectos | `docs/p07/pruebas.md` |
| Guia de despliegue con rollback y respaldo | `docs/p07/despliegue.md` |
| En P06: fuente IoT (simulador, broker, ingesta, dashboard) y su verificacion | `docs/p06/`, `scripts/simulador_iot.py`, `api-spring/.../telemetria` |

## 2. Una decision tecnica que defiendo: donde poner el limite de intentos

Habia tres sitios posibles: en nginx (`limit_req`), en un filtro antes de todo, o en el controlador de acceso.

Lo puse en el controlador, en memoria, por origen, contando solo fallos. En nginx no sirve en desarrollo (el cliente
usa `ng serve` con proxy y no pasa por nginx) y ademas nginx no sabe si el acceso fue correcto o no. Un filtro
generico frenaria tambien a quien consulta mucho el dashboard, que es legitimo. Contar solo fallos y limpiar al
primer acierto significa que un usuario que se equivoca una vez no se bloquea, y que quien prueba contrasenas
recibe 429 al sexto intento. El costo es que el contador vive en una instancia: si hubiera varias copias de la API
habria que llevarlo a la base o a Redis. Con una sola instancia, que es nuestro caso, no vale la pena.

Lo probe de dos formas: con reloj fijo en JUnit (`LimiteIntentosTest`: el quinto fallo bloquea el resto del minuto
y otro origen no se afecta) y contra la API real desde el verificador (seis fallos seguidos con `X-Forwarded-For`
fijo: el sexto responde 429 y un origen distinto entra con 200).

## 3. Un defecto que encontre con mis propias pruebas

La primera vez que corri `verify-module.sh P07`, el paso del broker fallo: `docker compose` se negaba a interpolar
`JWT_SECRET` aunque solo pedia el servicio `mqtt`. La causa era mi propio cambio: al hacer obligatorio `JWT_SECRET`
en compose, un `docker/.env` creado antes de P07 ya no servia, y el verificador solo copiaba el ejemplo cuando el
archivo no existia. Lo corregi haciendo que el verificador complete un `.env` viejo con las variables nuevas del
ejemplo (sin tocar las que ya tiene), y lo deje en la tabla de defectos porque es justo el tipo de cosa que le
pasaria a otro integrante al actualizar.

## 4. Lo que no hice o queda pendiente

- No ejecute OWASP Dependency-Check (necesita descargar la base NVD).
- No probe el despliegue en Linux ni con TLS.
- Este registro es solo mio; los demas integrantes escriben el suyo.
