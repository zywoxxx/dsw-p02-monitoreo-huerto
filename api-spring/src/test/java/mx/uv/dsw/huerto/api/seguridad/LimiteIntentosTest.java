package mx.uv.dsw.huerto.api.seguridad;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/** El bloqueo por fallos de acceso: cuando empieza, cuanto dura y que lo limpia. Reloj fijo para no esperar. */
class LimiteIntentosTest {

    private static final Instant AHORA = Instant.parse("2026-11-27T12:00:00Z");

    private static class RelojMovil extends Clock {
        private Instant actual = AHORA;

        @Override public ZoneOffset getZone() { return ZoneOffset.UTC; }
        @Override public Clock withZone(java.time.ZoneId zone) { return this; }
        @Override public Instant instant() { return actual; }
        void avanzar(Duration d) { actual = actual.plus(d); }
    }

    @Test
    @DisplayName("Positiva: menos de 5 fallos no bloquean y un acceso correcto limpia el contador")
    void pocosFallosNoBloquean() {
        LimiteIntentos limite = new LimiteIntentos(5, 60, new RelojMovil());
        for (int i = 0; i < 4; i++) {
            limite.registrarFallo("10.0.0.1");
        }
        assertEquals(0, limite.segundosBloqueado("10.0.0.1"));
        limite.limpiar("10.0.0.1");
        limite.registrarFallo("10.0.0.1");
        assertEquals(0, limite.segundosBloqueado("10.0.0.1"));
    }

    @Test
    @DisplayName("Negativa: el quinto fallo bloquea el resto de la ventana; otro origen no se ve afectado")
    void quintoFalloBloquea() {
        RelojMovil reloj = new RelojMovil();
        LimiteIntentos limite = new LimiteIntentos(5, 60, reloj);
        for (int i = 0; i < 5; i++) {
            limite.registrarFallo("10.0.0.1");
        }
        assertTrue(limite.segundosBloqueado("10.0.0.1") > 0);
        assertEquals(0, limite.segundosBloqueado("10.0.0.2"));
        reloj.avanzar(Duration.ofSeconds(30));
        assertTrue(limite.segundosBloqueado("10.0.0.1") > 0);
        reloj.avanzar(Duration.ofSeconds(31));
        assertEquals(0, limite.segundosBloqueado("10.0.0.1"));
    }
}
