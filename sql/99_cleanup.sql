-- ============================================================
--  99_cleanup.sql : borra SOLO los datos creados durante las pruebas y la simulacion:
--  lecturas con origen = 'manual' (y sus alertas), lecturas simuladas que creo la fuente IoT
--  (observacion que empieza con '[iot]'), la bitacora evento_iot y anotaciones cuyo texto
--  empieza con '[prueba]'. Conserva catalogo y semilla (las dos lecturas simuladas iniciales).
-- ============================================================
BEGIN;
DELETE FROM evento_iot;
DELETE FROM alerta    WHERE lectura_id IN (SELECT id FROM lectura WHERE origen = 'manual' OR observacion LIKE '[iot]%');
DELETE FROM anotacion WHERE texto LIKE '[prueba]%' OR lectura_id IN (SELECT id FROM lectura WHERE origen = 'manual' OR observacion LIKE '[iot]%');
DELETE FROM lectura   WHERE origen = 'manual' OR observacion LIKE '[iot]%';
COMMIT;

SELECT 'lecturas restantes' AS dato, count(*) AS total FROM lectura
UNION ALL SELECT 'alertas restantes',     count(*) FROM alerta
UNION ALL SELECT 'anotaciones restantes', count(*) FROM anotacion
UNION ALL SELECT 'eventos iot restantes',  count(*) FROM evento_iot;
