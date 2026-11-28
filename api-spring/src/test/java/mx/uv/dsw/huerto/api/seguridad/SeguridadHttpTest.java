package mx.uv.dsw.huerto.api.seguridad;

import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.Optional;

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

/**
 * P07: lo que debe cumplir cualquier respuesta (cabeceras de seguridad) y el acceso (limite de intentos),
 * sin base de datos. CredencialesService se simula para fabricar fallos y aciertos.
 */
@WebMvcTest(AuthController.class)
@Import({TokenService.class, TokenFilter.class, ApiExceptionHandler.class, CabecerasSeguridadFilter.class, LimiteIntentos.class})
@TestPropertySource(properties = {"huerto.jwt.secreto=secreto-de-prueba-de-32-caracteres-o-mas", "huerto.jwt.minutos=30",
    "huerto.cors.origen=http://localhost:4200", "huerto.acceso.max-intentos=3", "huerto.acceso.ventana-segundos=60"})
class SeguridadHttpTest {

    private static final String CUERPO_MAL = "{\"usuario\":\"observador\",\"contrasena\":\"no-es\"}";
    private static final String CUERPO_BIEN = "{\"usuario\":\"observador\",\"contrasena\":\"si-es\"}";

    @Autowired
    private MockMvc mvc;

    @MockBean
    private CredencialesService credenciales;

    @Test
    @DisplayName("Positiva: toda respuesta lleva las cabeceras de seguridad y /api no se cachea")
    void cabeceras() throws Exception {
        mvc.perform(get("/api/lecturas"))
            .andExpect(status().isUnauthorized())
            .andExpect(header().string("X-Content-Type-Options", "nosniff"))
            .andExpect(header().string("X-Frame-Options", "DENY"))
            .andExpect(header().string("Referrer-Policy", "no-referrer"))
            .andExpect(header().string("Cache-Control", "no-store"))
            .andExpect(header().exists("Content-Security-Policy"));
    }

    @Test
    @DisplayName("Negativa: al tercer fallo desde el mismo origen el acceso responde 429 con Retry-After, aunque la contrasena sea correcta")
    void limiteDeIntentos() throws Exception {
        when(credenciales.rolSiCoincide(anyString(), anyString())).thenReturn(Optional.empty());
        for (int i = 0; i < 3; i++) {
            mvc.perform(post("/api/auth/login").contentType(MediaType.APPLICATION_JSON).content(CUERPO_MAL)
                    .header("X-Forwarded-For", "203.0.113.9"))
                .andExpect(status().isUnauthorized());
        }
        when(credenciales.rolSiCoincide(anyString(), anyString())).thenReturn(Optional.of("OBSERVADOR"));
        mvc.perform(post("/api/auth/login").contentType(MediaType.APPLICATION_JSON).content(CUERPO_BIEN)
                .header("X-Forwarded-For", "203.0.113.9"))
            .andExpect(status().isTooManyRequests())
            .andExpect(header().string("Retry-After", "60"))
            .andExpect(jsonPath("$.codigo").value("DEMASIADAS_PETICIONES"));
        // otro origen entra sin problema y la respuesta del login no se cachea
        mvc.perform(post("/api/auth/login").contentType(MediaType.APPLICATION_JSON).content(CUERPO_BIEN)
                .header("X-Forwarded-For", "203.0.113.10"))
            .andExpect(status().isOk())
            .andExpect(header().string("Cache-Control", "no-store"))
            .andExpect(jsonPath("$.rol").value("OBSERVADOR"));
    }
}
