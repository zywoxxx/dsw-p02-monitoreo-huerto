package mx.uv.dsw.huerto.api.telemetria;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.OffsetDateTime;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import javax.servlet.http.HttpServletRequest;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import mx.uv.dsw.huerto.api.error.ApiException;
import mx.uv.dsw.huerto.api.lecturas.Pagina;
import mx.uv.dsw.huerto.api.seguridad.Permisos.Permiso;
import mx.uv.dsw.huerto.api.seguridad.UsuarioAutenticado;

/**
 * Recurso /api/telemetria (P06). Las consultas son de los tres roles con token. La ingesta por HTTP no usa
 * token de persona: el dispositivo se autentica con la clave X-Clave-Dispositivo (IOT_CLAVE), comparada en
 * tiempo constante; si la clave no esta configurada la ruta queda cerrada (503).
 */
@RestController
@RequestMapping("/api/telemetria")
public class TelemetriaController {

    public static final String CABECERA_CLAVE = "X-Clave-Dispositivo";

    private final TelemetriaService servicio;
    private final IngestaService ingesta;
    private final Optional<MqttSuscriptor> mqtt;
    private final String claveDispositivo;

    public TelemetriaController(TelemetriaService servicio, IngestaService ingesta, Optional<MqttSuscriptor> mqtt,
                                @Value("${huerto.iot.clave:}") String claveDispositivo) {
        this.servicio = servicio;
        this.ingesta = ingesta;
        this.mqtt = mqtt;
        this.claveDispositivo = claveDispositivo;
    }

    @GetMapping("/estado")
    public Map<String, Object> estado(HttpServletRequest request) {
        UsuarioAutenticado.de(request).exigir(Permiso.CONSULTAR);
        Map<String, Object> r = new LinkedHashMap<>();
        r.put("intervaloSegundos", servicio.getIntervaloSegundos());
        r.put("plazoSinSenalSegundos", servicio.getPlazoSinSenalSegundos());
        r.put("ingestaHttp", claveDispositivo.isBlank() ? "DESHABILITADA" : "HABILITADA");
        if (mqtt.isPresent()) {
            r.put("mqtt", mqtt.get().isConectado() ? "CONECTADO" : "DESCONECTADO");
            r.put("mqttUrl", mqtt.get().getUrl());
            r.put("mqttMensajes", mqtt.get().getRecibidos());
            r.put("mqttUltimoMensaje", mqtt.get().getUltimoMensaje());
        } else {
            r.put("mqtt", "DESHABILITADO");
        }
        return r;
    }

    @GetMapping("/dispositivos")
    public List<EstadoDispositivo> dispositivos(HttpServletRequest request) {
        UsuarioAutenticado.de(request).exigir(Permiso.CONSULTAR);
        return servicio.dispositivos();
    }

    @GetMapping("/eventos")
    public Pagina<EventoIot> eventos(@RequestParam(required = false) String dispositivo,
                                     @RequestParam(required = false) String estado,
                                     @RequestParam(defaultValue = "0") int pagina,
                                     @RequestParam(defaultValue = "20") int tamano,
                                     HttpServletRequest request) {
        UsuarioAutenticado.de(request).exigir(Permiso.CONSULTAR);
        return servicio.eventos(dispositivo, estado, pagina, tamano);
    }

    @GetMapping("/serie")
    public List<PuntoSerie> serie(@RequestParam long sensorId,
                                  @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) OffsetDateTime desde,
                                  @RequestParam(required = false) @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) OffsetDateTime hasta,
                                  @RequestParam(defaultValue = "120") int limite,
                                  HttpServletRequest request) {
        UsuarioAutenticado.de(request).exigir(Permiso.CONSULTAR);
        return servicio.serie(sensorId, desde, hasta, limite);
    }

    /** Ingesta por HTTP: misma validacion que MQTT. 201 si se acepto; 422 si se rechazo (el evento queda registrado). */
    @PostMapping
    public ResponseEntity<EventoIot> ingresar(@RequestHeader(value = CABECERA_CLAVE, required = false) String clave,
                                              @RequestBody MensajeTelemetria mensaje) {
        if (claveDispositivo.isBlank()) {
            throw ApiException.noDisponible("INGESTA_DESHABILITADA", "La ingesta por HTTP no esta habilitada (falta IOT_CLAVE).");
        }
        if (clave == null || !MessageDigest.isEqual(clave.getBytes(StandardCharsets.UTF_8),
                claveDispositivo.getBytes(StandardCharsets.UTF_8))) {
            throw ApiException.noAutenticado("Clave de dispositivo ausente o incorrecta.");
        }
        EventoIot evento = ingesta.procesar(mensaje, "http");
        if (IngestaService.ACEPTADO.equals(evento.getEstado())) {
            return ResponseEntity.created(URI.create("/api/lecturas/" + evento.getLecturaId())).body(evento);
        }
        return ResponseEntity.unprocessableEntity().body(evento);
    }
}
