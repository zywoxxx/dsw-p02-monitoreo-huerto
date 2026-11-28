package mx.uv.dsw.huerto.api.telemetria;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.OffsetDateTime;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.List;

import mx.uv.dsw.huerto.api.sensores.Sensor;

/**
 * Reglas de forma de un mensaje de telemetria. Clase pura, sin Spring ni JDBC, probada con JUnit.
 * Un mensaje que no las cumple no se descarta en silencio: queda en evento_iot como rechazado con el motivo.
 */
public final class ReglasTelemetria {

    public static final int DECIMALES_MAX = 2;
    public static final int DISPOSITIVO_MAX = 40;
    /** Un instante mas de 5 minutos en el futuro es un reloj mal puesto; se rechaza. */
    public static final Duration ADELANTO_MAX = Duration.ofMinutes(5);
    /** Un instante de hace mas de 24 horas no es telemetria en vivo; se rechaza como dato tardio. */
    public static final Duration ATRASO_MAX = Duration.ofHours(24);

    private ReglasTelemetria() {
    }

    /** Resultado de la validacion de forma: o lista de motivos (rechazo) o valor e instante ya convertidos. */
    public static final class Forma {
        private final List<String> motivos;
        private final BigDecimal valor;
        private final OffsetDateTime instante;

        Forma(List<String> motivos, BigDecimal valor, OffsetDateTime instante) {
            this.motivos = motivos;
            this.valor = valor;
            this.instante = instante;
        }

        public boolean valida() {
            return motivos.isEmpty();
        }

        public List<String> getMotivos() {
            return motivos;
        }

        public BigDecimal getValor() {
            return valor;
        }

        public OffsetDateTime getInstante() {
            return instante;
        }

        public String motivo() {
            return String.join("; ", motivos);
        }
    }

    public static Forma validarForma(MensajeTelemetria m, OffsetDateTime ahora) {
        List<String> motivos = new ArrayList<>();
        if (m.getDispositivo() == null || m.getDispositivo().isBlank()) {
            motivos.add("falta el dispositivo");
        } else if (m.getDispositivo().trim().length() > DISPOSITIVO_MAX) {
            motivos.add("dispositivo de mas de " + DISPOSITIVO_MAX + " caracteres");
        }
        if (m.getVariable() == null || m.getVariable().isBlank()) {
            motivos.add("falta la variable");
        }
        if (m.getUnidad() == null || m.getUnidad().isBlank()) {
            motivos.add("falta la unidad");
        }
        BigDecimal valor = null;
        if (m.getValor() == null || m.getValor().isBlank()) {
            motivos.add("falta el valor");
        } else {
            try {
                valor = new BigDecimal(m.getValor().trim());
                if (valor.scale() > DECIMALES_MAX) {
                    motivos.add("el valor tiene mas de " + DECIMALES_MAX + " decimales (" + m.getValor().trim() + ")");
                }
            } catch (NumberFormatException e) {
                motivos.add("el valor no es numerico (" + recortar(m.getValor()) + ")");
            }
        }
        OffsetDateTime instante = null;
        if (m.getInstante() == null || m.getInstante().isBlank()) {
            motivos.add("falta el instante");
        } else {
            try {
                instante = OffsetDateTime.parse(m.getInstante().trim());
                if (instante.isAfter(ahora.plus(ADELANTO_MAX))) {
                    motivos.add("instante en el futuro (" + m.getInstante().trim() + ")");
                } else if (instante.isBefore(ahora.minus(ATRASO_MAX))) {
                    motivos.add("instante de hace mas de 24 horas (" + m.getInstante().trim() + ")");
                }
            } catch (DateTimeParseException e) {
                motivos.add("instante no es ISO-8601 (" + recortar(m.getInstante()) + ")");
            }
        }
        return new Forma(motivos, valor, instante);
    }

    /** null si el mensaje corresponde al sensor; si no, el motivo del rechazo. */
    public static String coincideConSensor(MensajeTelemetria m, Sensor s) {
        if (!s.isActivo()) {
            return "el sensor " + s.getCodigo() + " esta inactivo";
        }
        if (!s.getVariable().equalsIgnoreCase(m.getVariable().trim())) {
            return "la variable '" + recortar(m.getVariable()) + "' no es la del sensor (" + s.getVariable() + ")";
        }
        if (!s.getUnidad().equalsIgnoreCase(m.getUnidad().trim())) {
            return "la unidad '" + recortar(m.getUnidad()) + "' no es la del sensor (" + s.getUnidad() + ")";
        }
        return null;
    }

    static String recortar(String texto) {
        if (texto == null) {
            return "";
        }
        String t = texto.trim();
        return t.length() > 30 ? t.substring(0, 30) + "..." : t;
    }
}
