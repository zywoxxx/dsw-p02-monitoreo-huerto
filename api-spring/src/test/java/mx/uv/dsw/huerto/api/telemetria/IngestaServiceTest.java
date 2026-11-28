package mx.uv.dsw.huerto.api.telemetria;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.ArgumentMatchers.isNull;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.math.BigDecimal;
import java.time.Clock;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.Optional;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;

import mx.uv.dsw.huerto.api.lecturas.LecturaRepository;
import mx.uv.dsw.huerto.api.sensores.Sensor;
import mx.uv.dsw.huerto.api.sensores.SensorRepository;

/**
 * Tratamiento de la telemetria sin base de datos: que se persiste, que se rechaza y que alerta se genera.
 * Los repositorios se simulan; el reloj es fijo para que el instante "reciente" no dependa de cuando corre la prueba.
 */
class IngestaServiceTest {

    private static final Instant AHORA = Instant.parse("2026-11-20T12:00:00Z");

    private SensorRepository sensores;
    private LecturaRepository lecturas;
    private TelemetriaRepository telemetria;
    private IngestaService servicio;

    @BeforeEach
    void preparar() {
        sensores = mock(SensorRepository.class);
        lecturas = mock(LecturaRepository.class);
        telemetria = mock(TelemetriaRepository.class);
        servicio = new IngestaService(sensores, lecturas, telemetria, Clock.fixed(AHORA, ZoneOffset.UTC));
        when(telemetria.insertarEvento(anyString(), any(), any(), anyString(), anyString(), any(), any(), any())).thenReturn(77L);
        EventoIot guardado = new EventoIot();
        guardado.setId(77);
        when(telemetria.eventoPorId(77L)).thenReturn(Optional.of(guardado));
        when(sensores.porCodigo("SEN-A-TEMP-01")).thenReturn(Optional.of(sensor()));
        when(lecturas.insertarLecturaSimulada(anyLong(), any(), any(), anyString())).thenReturn(500L);
    }

    private static Sensor sensor() {
        Sensor s = new Sensor();
        s.setId(2);
        s.setCodigo("SEN-A-TEMP-01");
        s.setActivo(true);
        s.setVariable("Temperatura ambiente");
        s.setUnidad("C");
        s.setZona("Cama A");
        s.setRangoFisicoMinimo(new BigDecimal("-10.00"));
        s.setRangoFisicoMaximo(new BigDecimal("60.00"));
        s.setUmbralMinimo(new BigDecimal("15.00"));
        s.setUmbralMaximo(new BigDecimal("32.00"));
        return s;
    }

    private static MensajeTelemetria mensaje(String dispositivo, String valor) {
        MensajeTelemetria m = new MensajeTelemetria();
        m.setDispositivo(dispositivo);
        m.setInstante("2026-11-20T11:59:50Z");
        m.setVariable("Temperatura ambiente");
        m.setUnidad("C");
        m.setValor(valor);
        return m;
    }

    private String estadoRegistrado() {
        ArgumentCaptor<String> estado = ArgumentCaptor.forClass(String.class);
        verify(telemetria).insertarEvento(anyString(), any(), any(), anyString(), estado.capture(), any(), any(), any());
        return estado.getValue();
    }

    private String motivoRegistrado() {
        ArgumentCaptor<String> motivo = ArgumentCaptor.forClass(String.class);
        verify(telemetria).insertarEvento(anyString(), any(), any(), anyString(), anyString(), motivo.capture(), any(), any());
        return motivo.getValue();
    }

    @Test
    @DisplayName("Positiva: dentro del umbral -> lectura simulada con el instante del dispositivo y sin alerta")
    void aceptadaSinAlerta() {
        servicio.procesar(mensaje("SEN-A-TEMP-01", "24.37"), "mqtt");
        verify(lecturas).insertarLecturaSimulada(eq(2L), eq(new BigDecimal("24.37")),
            eq(OffsetDateTime.parse("2026-11-20T11:59:50Z")), eq("[iot] mqtt SEN-A-TEMP-01"));
        verify(lecturas, never()).insertarAlerta(anyLong(), anyString(), anyString());
        verify(telemetria).insertarEvento(eq("SEN-A-TEMP-01"), eq(2L), eq(500L), eq("mqtt"), eq("aceptado"), isNull(), any(), any());
    }

    @Test
    @DisplayName("Positiva: fuera del umbral pero dentro del rango fisico -> lectura y alerta ALTA en la misma transaccion")
    void aceptadaConAlerta() {
        servicio.procesar(mensaje("SEN-A-TEMP-01", "38"), "http");
        verify(lecturas).insertarAlerta(eq(500L), eq("ALTA"), anyString());
        assertEquals("alerta ALTA", motivoRegistrado());
    }

    @Test
    @DisplayName("Negativa: fuera del rango fisico -> rechazado, no se inserta lectura")
    void rangoFisico() {
        servicio.procesar(mensaje("SEN-A-TEMP-01", "150"), "mqtt");
        verify(lecturas, never()).insertarLecturaSimulada(anyLong(), any(), any(), anyString());
        assertEquals("rechazado", estadoRegistrado());
    }

    @Test
    @DisplayName("Negativa: dispositivo no registrado -> rechazado con motivo, sin consultar mas")
    void dispositivoDesconocido() {
        when(sensores.porCodigo("SEN-X-FALSO-99")).thenReturn(Optional.empty());
        servicio.procesar(mensaje("SEN-X-FALSO-99", "24"), "mqtt");
        assertEquals("dispositivo no registrado", motivoRegistrado());
        verify(lecturas, never()).insertarLecturaSimulada(anyLong(), any(), any(), anyString());
    }

    @Test
    @DisplayName("Negativa: mismo dispositivo e instante ya aceptados (reenvio del broker) -> duplicado")
    void duplicado() {
        when(telemetria.existeAceptado(eq("SEN-A-TEMP-01"), any())).thenReturn(true);
        servicio.procesar(mensaje("SEN-A-TEMP-01", "24"), "mqtt");
        assertEquals("rechazado", estadoRegistrado());
        verify(lecturas, never()).insertarLecturaSimulada(anyLong(), any(), any(), anyString());
    }

    @Test
    @DisplayName("Negativa: valor no numerico -> rechazado antes de buscar el sensor")
    void formaInvalida() {
        servicio.procesar(mensaje("SEN-A-TEMP-01", "error"), "mqtt");
        verify(sensores, never()).porCodigo(anyString());
        assertEquals("rechazado", estadoRegistrado());
    }

    @Test
    @DisplayName("Desconexion: queda en la bitacora con el sensor resuelto por su codigo")
    void desconexion() {
        servicio.registrarDesconexion("SEN-A-TEMP-01", "mqtt", "ultima voluntad");
        verify(telemetria).insertarEvento(eq("SEN-A-TEMP-01"), eq(2L), isNull(), eq("mqtt"), eq("desconexion"), eq("ultima voluntad"), isNull(), isNull());
    }
}
