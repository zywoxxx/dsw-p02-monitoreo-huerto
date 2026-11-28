package mx.uv.dsw.huerto.api.telemetria;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.web.servlet.MockMvc;

import mx.uv.dsw.huerto.api.error.ApiExceptionHandler;
import mx.uv.dsw.huerto.api.seguridad.TokenFilter;
import mx.uv.dsw.huerto.api.seguridad.TokenService;

/**
 * Contrato HTTP de /api/telemetria sin base: las consultas exigen token de persona; la ingesta exige la clave
 * del dispositivo y responde 201 si se acepto o 422 si se rechazo (el evento queda registrado en ambos casos).
 */
@WebMvcTest(TelemetriaController.class)
@Import({TokenService.class, TokenFilter.class, ApiExceptionHandler.class})
@TestPropertySource(properties = {"huerto.jwt.secreto=secreto-de-prueba-de-32-caracteres-o-mas", "huerto.jwt.minutos=30",
    "huerto.cors.origen=http://localhost:4200", "huerto.iot.clave=clave-de-prueba"})
class TelemetriaControllerTest {

    private static final String CUERPO = "{\"dispositivo\":\"SEN-A-TEMP-01\",\"instante\":\"2026-11-20T11:59:50Z\","
        + "\"variable\":\"Temperatura ambiente\",\"unidad\":\"C\",\"valor\":\"24.37\"}";

    @Autowired
    private MockMvc mvc;

    @Autowired
    private TokenService tokens;

    @MockBean
    private TelemetriaService servicio;

    @MockBean
    private IngestaService ingesta;

    private String bearer(String rol) {
        return "Bearer " + tokens.emitir(rol.toLowerCase(), rol);
    }

    private static EventoIot evento(String estado, Long lecturaId, String motivo) {
        EventoIot e = new EventoIot();
        e.setId(9);
        e.setDispositivo("SEN-A-TEMP-01");
        e.setEstado(estado);
        e.setLecturaId(lecturaId);
        e.setMotivo(motivo);
        e.setTransporte("http");
        return e;
    }

    @Test
    @DisplayName("401 en las consultas sin token; 200 con cualquier rol")
    void consultas() throws Exception {
        mvc.perform(get("/api/telemetria/dispositivos")).andExpect(status().isUnauthorized());
        when(servicio.dispositivos()).thenReturn(List.of());
        mvc.perform(get("/api/telemetria/dispositivos").header("Authorization", bearer("COORDINACION"))).andExpect(status().isOk());
        mvc.perform(get("/api/telemetria/estado").header("Authorization", bearer("OBSERVADOR")))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.mqtt").value("DESHABILITADO"))
            .andExpect(jsonPath("$.ingestaHttp").value("HABILITADA"));
    }

    @Test
    @DisplayName("Ingesta: 401 sin clave o con clave incorrecta; nada llega al servicio")
    void ingestaSinClave() throws Exception {
        mvc.perform(post("/api/telemetria").contentType(MediaType.APPLICATION_JSON).content(CUERPO))
            .andExpect(status().isUnauthorized());
        mvc.perform(post("/api/telemetria").header(TelemetriaController.CABECERA_CLAVE, "otra")
                .contentType(MediaType.APPLICATION_JSON).content(CUERPO))
            .andExpect(status().isUnauthorized())
            .andExpect(jsonPath("$.codigo").value("NO_AUTENTICADO"));
        verify(ingesta, never()).procesar(any(), anyString());
    }

    @Test
    @DisplayName("Ingesta aceptada: 201 con Location a la lectura creada")
    void ingestaAceptada() throws Exception {
        when(ingesta.procesar(any(), anyString())).thenReturn(evento("aceptado", 500L, null));
        mvc.perform(post("/api/telemetria").header(TelemetriaController.CABECERA_CLAVE, "clave-de-prueba")
                .contentType(MediaType.APPLICATION_JSON).content(CUERPO))
            .andExpect(status().isCreated())
            .andExpect(header().string("Location", "/api/lecturas/500"))
            .andExpect(jsonPath("$.estado").value("aceptado"));
    }

    @Test
    @DisplayName("Ingesta rechazada: 422 con el motivo; el token de persona no sirve como clave")
    void ingestaRechazada() throws Exception {
        when(ingesta.procesar(any(), anyString())).thenReturn(evento("rechazado", null, "fuera del rango fisico"));
        mvc.perform(post("/api/telemetria").header(TelemetriaController.CABECERA_CLAVE, "clave-de-prueba")
                .contentType(MediaType.APPLICATION_JSON).content(CUERPO))
            .andExpect(status().isUnprocessableEntity())
            .andExpect(jsonPath("$.motivo").value("fuera del rango fisico"));
        mvc.perform(post("/api/telemetria").header("Authorization", bearer("OBSERVADOR"))
                .contentType(MediaType.APPLICATION_JSON).content(CUERPO))
            .andExpect(status().isUnauthorized());
    }

    @Test
    @DisplayName("JSON mal formado en la ingesta: 400")
    void ingestaMalFormada() throws Exception {
        mvc.perform(post("/api/telemetria").header(TelemetriaController.CABECERA_CLAVE, "clave-de-prueba")
                .contentType(MediaType.APPLICATION_JSON).content("{\"dispositivo\": "))
            .andExpect(status().isBadRequest());
    }
}
