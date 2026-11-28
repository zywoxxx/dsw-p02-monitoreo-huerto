-- ============================================================
--  05_p06_evento_iot.sql : migracion no destructiva del incremento P06 (PR09, Web 4.0)
--  Bitacora de la fuente IoT simulada: cada mensaje recibido (por MQTT o por HTTP) queda
--  registrado, se haya aceptado o no, con el motivo. Las lecturas aceptadas van a la tabla
--  lectura con origen = 'simulado' (columna que existe desde P02) y la alerta a la tabla alerta.
--  Idempotente: se puede ejecutar varias veces.
--  Ejecutar: psql -U huerto_app -d huerto_db -v ON_ERROR_STOP=1 -f sql/05_p06_evento_iot.sql
-- ============================================================

BEGIN;

CREATE TABLE IF NOT EXISTS evento_iot (
    id                   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    dispositivo          VARCHAR(40)  NOT NULL,                       -- codigo que envio el mensaje (sensor.codigo si existe)
    sensor_id            BIGINT       REFERENCES sensor(id)  ON DELETE SET NULL,
    lectura_id           BIGINT       REFERENCES lectura(id) ON DELETE SET NULL,  -- solo si el evento se acepto
    transporte           VARCHAR(10)  NOT NULL,                       -- mqtt, http o sistema
    estado               VARCHAR(12)  NOT NULL,                       -- aceptado, rechazado, desconexion
    motivo               VARCHAR(200),                                -- por que se rechazo o que paso
    variable             VARCHAR(60),
    unidad               VARCHAR(10),
    valor_recibido       VARCHAR(40),                                 -- tal cual llego, aunque no sea numerico
    instante_dispositivo TIMESTAMPTZ,                                 -- el que declara el dispositivo
    recibido_en          TIMESTAMPTZ  NOT NULL DEFAULT now(),         -- el del servidor
    CONSTRAINT ck_evento_iot_transporte CHECK (transporte IN ('mqtt', 'http', 'sistema')),
    CONSTRAINT ck_evento_iot_estado     CHECK (estado IN ('aceptado', 'rechazado', 'desconexion'))
);
COMMENT ON TABLE evento_iot IS 'Bitacora de la fuente IoT simulada (P06): todo mensaje recibido, aceptado o rechazado, y las desconexiones';
CREATE INDEX IF NOT EXISTS idx_evento_iot_dispositivo_fecha ON evento_iot (dispositivo, recibido_en DESC);
CREATE INDEX IF NOT EXISTS idx_evento_iot_estado_fecha      ON evento_iot (estado, recibido_en DESC);

COMMIT;
