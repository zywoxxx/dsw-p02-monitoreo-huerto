package mx.uv.dsw.huerto.api.telemetria;

import java.time.Clock;
import java.time.OffsetDateTime;
import java.util.Optional;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import mx.uv.dsw.huerto.api.lecturas.LecturaRepository;
import mx.uv.dsw.huerto.api.lecturas.ReglasLectura;
import mx.uv.dsw.huerto.api.sensores.Sensor;
import mx.uv.dsw.huerto.api.sensores.SensorRepository;

/**
 * Tratamiento de un mensaje de telemetria (P06), igual venga por MQTT o por HTTP:
 * forma -> dispositivo registrado y activo -> variable y unidad del sensor -> duplicado ->
 * rango fisico -> lectura 'simulado' + alerta si sale del umbral. Todo queda en evento_iot;
 * lo rechazado con su motivo, para que el dashboard muestre los datos anomalos en lugar de perderlos.
 */
@Service
public class IngestaService {

    public static final String ACEPTADO = "aceptado";
    public static final String RECHAZADO = "rechazado";
    public static final String DESCONEXION = "desconexion";

    private static final Logger LOG = LoggerFactory.getLogger(IngestaService.class);

    private final SensorRepository sensores;
    private final LecturaRepository lecturas;
    private final TelemetriaRepository telemetria;
    private final Clock reloj;

    @Autowired
    public IngestaService(SensorRepository sensores, LecturaRepository lecturas, TelemetriaRepository telemetria) {
        this(sensores, lecturas, telemetria, Clock.systemUTC());
    }

    IngestaService(SensorRepository sensores, LecturaRepository lecturas, TelemetriaRepository telemetria, Clock reloj) {
        this.sensores = sensores;
        this.lecturas = lecturas;
        this.telemetria = telemetria;
        this.reloj = reloj;
    }

    /** Procesa un mensaje y devuelve el evento registrado (aceptado o rechazado). Nunca lanza por datos malos. */
    @Transactional
    public EventoIot procesar(MensajeTelemetria m, String transporte) {
        OffsetDateTime ahora = OffsetDateTime.now(reloj);
        String dispositivo = m.getDispositivo() == null ? "(sin dispositivo)" : m.getDispositivo().trim();
        ReglasTelemetria.Forma forma = ReglasTelemetria.validarForma(m, ahora);
        if (!forma.valida()) {
            return rechazar(dispositivo, null, transporte, forma.motivo(), m, forma.getInstante());
        }
        Optional<Sensor> encontrado = sensores.porCodigo(dispositivo);
        if (encontrado.isEmpty()) {
            return rechazar(dispositivo, null, transporte, "dispositivo no registrado", m, forma.getInstante());
        }
        Sensor sensor = encontrado.get();
        String motivo = ReglasTelemetria.coincideConSensor(m, sensor);
        if (motivo != null) {
            return rechazar(dispositivo, sensor.getId(), transporte, motivo, m, forma.getInstante());
        }
        if (telemetria.existeAceptado(dispositivo, forma.getInstante())) {
            return rechazar(dispositivo, sensor.getId(), transporte, "duplicado: ya se acepto un mensaje con ese instante", m, forma.getInstante());
        }
        if (!ReglasLectura.dentroDelRangoFisico(sensor, forma.getValor())) {
            return rechazar(dispositivo, sensor.getId(), transporte, "fuera del rango fisico ["
                + sensor.getRangoFisicoMinimo().toPlainString() + ", " + sensor.getRangoFisicoMaximo().toPlainString()
                + "] " + sensor.getUnidad(), m, forma.getInstante());
        }
        long lecturaId = lecturas.insertarLecturaSimulada(sensor.getId(), forma.getValor(), forma.getInstante(),
            "[iot] " + transporte + " " + dispositivo);
        String nivel = ReglasLectura.nivelAlerta(sensor, forma.getValor());
        if (nivel != null) {
            lecturas.insertarAlerta(lecturaId, nivel, ReglasLectura.mensajeAlerta(sensor, forma.getValor(), nivel));
        }
        long eventoId = telemetria.insertarEvento(dispositivo, sensor.getId(), lecturaId, transporte, ACEPTADO,
            nivel == null ? null : "alerta " + nivel, m, forma.getInstante());
        return telemetria.eventoPorId(eventoId).orElseThrow();
    }

    /** Aviso de desconexion: la ultima voluntad MQTT del simulador o la caida de la conexion al broker. */
    @Transactional
    public EventoIot registrarDesconexion(String dispositivo, String transporte, String motivo) {
        Long sensorId = sensores.porCodigo(dispositivo).map(Sensor::getId).orElse(null);
        long id = telemetria.insertarEvento(dispositivo, sensorId, null, transporte, DESCONEXION, motivo, null, null);
        LOG.warn("Desconexion de {} ({}): {}", dispositivo, transporte, motivo);
        return telemetria.eventoPorId(id).orElseThrow();
    }

    private EventoIot rechazar(String dispositivo, Long sensorId, String transporte, String motivo,
                               MensajeTelemetria m, OffsetDateTime instante) {
        long id = telemetria.insertarEvento(dispositivo, sensorId, null, transporte, RECHAZADO, motivo, m, instante);
        LOG.info("Telemetria rechazada de {} ({}): {}", dispositivo, transporte, motivo);
        return telemetria.eventoPorId(id).orElseThrow();
    }
}
