package mx.uv.dsw.huerto.api.telemetria;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.math.BigDecimal;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import mx.uv.dsw.huerto.api.sensores.Sensor;

/** Forma del mensaje de telemetria: lo que se acepta y, sobre todo, por que se rechaza cada dato anomalo. */
class ReglasTelemetriaTest {

    private static final OffsetDateTime AHORA = OffsetDateTime.of(2026, 11, 20, 12, 0, 0, 0, ZoneOffset.UTC);

    private static MensajeTelemetria mensaje(String dispositivo, String instante, String variable, String unidad, String valor) {
        MensajeTelemetria m = new MensajeTelemetria();
        m.setDispositivo(dispositivo);
        m.setInstante(instante);
        m.setVariable(variable);
        m.setUnidad(unidad);
        m.setValor(valor);
        return m;
    }

    private static MensajeTelemetria normal(String valor) {
        return mensaje("SEN-A-TEMP-01", "2026-11-20T11:59:30Z", "Temperatura ambiente", "C", valor);
    }

    private static Sensor sensor(boolean activo) {
        Sensor s = new Sensor();
        s.setId(2);
        s.setCodigo("SEN-A-TEMP-01");
        s.setActivo(activo);
        s.setVariable("Temperatura ambiente");
        s.setUnidad("C");
        s.setZona("Cama A");
        s.setRangoFisicoMinimo(new BigDecimal("-10.00"));
        s.setRangoFisicoMaximo(new BigDecimal("60.00"));
        s.setUmbralMinimo(new BigDecimal("15.00"));
        s.setUmbralMaximo(new BigDecimal("32.00"));
        return s;
    }

    @Test
    @DisplayName("Positiva: mensaje completo con valor de dos decimales e instante reciente")
    void valido() {
        ReglasTelemetria.Forma f = ReglasTelemetria.validarForma(normal("24.37"), AHORA);
        assertTrue(f.valida(), f.motivo());
        assertEquals(new BigDecimal("24.37"), f.getValor());
        assertEquals(OffsetDateTime.parse("2026-11-20T11:59:30Z"), f.getInstante());
        assertNull(ReglasTelemetria.coincideConSensor(normal("24.37"), sensor(true)));
    }

    @Test
    @DisplayName("Negativa: valor no numerico, con tres decimales o ausente")
    void valorInvalido() {
        assertTrue(ReglasTelemetria.validarForma(normal("error"), AHORA).motivo().contains("no es numerico"));
        assertTrue(ReglasTelemetria.validarForma(normal("24.375"), AHORA).motivo().contains("mas de 2 decimales"));
        assertTrue(ReglasTelemetria.validarForma(normal(""), AHORA).motivo().contains("falta el valor"));
        assertTrue(ReglasTelemetria.validarForma(normal(null), AHORA).motivo().contains("falta el valor"));
    }

    @Test
    @DisplayName("Negativa: instante en el futuro, de hace mas de 24 h, sin formato ISO o ausente")
    void instanteInvalido() {
        assertTrue(ReglasTelemetria.validarForma(mensaje("SEN-A-TEMP-01", "2026-11-20T14:00:00Z", "Temperatura ambiente", "C", "24"), AHORA)
            .motivo().contains("futuro"));
        assertTrue(ReglasTelemetria.validarForma(mensaje("SEN-A-TEMP-01", "2026-11-18T12:00:00Z", "Temperatura ambiente", "C", "24"), AHORA)
            .motivo().contains("24 horas"));
        assertTrue(ReglasTelemetria.validarForma(mensaje("SEN-A-TEMP-01", "ayer", "Temperatura ambiente", "C", "24"), AHORA)
            .motivo().contains("ISO-8601"));
        assertTrue(ReglasTelemetria.validarForma(mensaje("SEN-A-TEMP-01", null, "Temperatura ambiente", "C", "24"), AHORA)
            .motivo().contains("falta el instante"));
        // 4 minutos adelantado se tolera (reloj con deriva pequena)
        assertTrue(ReglasTelemetria.validarForma(mensaje("SEN-A-TEMP-01", "2026-11-20T12:04:00Z", "Temperatura ambiente", "C", "24"), AHORA).valida());
    }

    @Test
    @DisplayName("Negativa: todos los motivos se acumulan en un solo rechazo")
    void variosMotivos() {
        ReglasTelemetria.Forma f = ReglasTelemetria.validarForma(mensaje("", null, "", "", "x"), AHORA);
        assertFalse(f.valida());
        assertEquals(5, f.getMotivos().size());
    }

    @Test
    @DisplayName("Negativa: sensor inactivo, variable o unidad que no son las del sensor")
    void noCoincideConSensor() {
        assertNotNull(ReglasTelemetria.coincideConSensor(normal("24"), sensor(false)));
        assertTrue(ReglasTelemetria.coincideConSensor(mensaje("SEN-A-TEMP-01", "2026-11-20T11:59:30Z", "Humedad de suelo", "C", "24"), sensor(true))
            .contains("variable"));
        assertTrue(ReglasTelemetria.coincideConSensor(mensaje("SEN-A-TEMP-01", "2026-11-20T11:59:30Z", "Temperatura ambiente", "F", "24"), sensor(true))
            .contains("unidad"));
        // mayusculas y espacios no cuentan como diferencia
        assertNull(ReglasTelemetria.coincideConSensor(mensaje("SEN-A-TEMP-01", "2026-11-20T11:59:30Z", " temperatura AMBIENTE ", " c ", "24"), sensor(true)));
    }
}
