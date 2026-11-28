package mx.uv.dsw.huerto.api.telemetria;

import java.nio.charset.StandardCharsets;
import java.time.OffsetDateTime;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

import javax.annotation.PreDestroy;

import org.eclipse.paho.client.mqttv3.IMqttDeliveryToken;
import org.eclipse.paho.client.mqttv3.MqttCallbackExtended;
import org.eclipse.paho.client.mqttv3.MqttClient;
import org.eclipse.paho.client.mqttv3.MqttConnectOptions;
import org.eclipse.paho.client.mqttv3.MqttException;
import org.eclipse.paho.client.mqttv3.MqttMessage;
import org.eclipse.paho.client.mqttv3.persist.MemoryPersistence;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnExpression;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

import com.fasterxml.jackson.databind.ObjectMapper;

/**
 * Recepcion de telemetria por MQTT (P06). Se suscribe a huerto/telemetria/+ (mensajes) y a
 * huerto/estado/+ (ultima voluntad del simulador). Solo existe si MQTT_URL esta definido; sin broker,
 * la API sigue funcionando y la telemetria puede entrar por POST /api/telemetria.
 * Reconecta sola; la caida y la recuperacion quedan en la bitacora como eventos del sistema.
 */
@Component
@ConditionalOnExpression("!'${huerto.mqtt.url:}'.isEmpty()")
public class MqttSuscriptor implements MqttCallbackExtended {

    public static final String TEMA_TELEMETRIA = "huerto/telemetria/";
    public static final String TEMA_ESTADO = "huerto/estado/";
    private static final Logger LOG = LoggerFactory.getLogger(MqttSuscriptor.class);
    private static final int CARGA_MAXIMA = 2048;

    private final IngestaService ingesta;
    private final ObjectMapper json;
    private final String url;
    private final String usuario;
    private final String contrasena;
    private final String clienteId;
    private final ExecutorService hilos = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "mqtt-suscripcion");
        t.setDaemon(true);
        return t;
    });
    private MqttClient cliente;
    private volatile boolean conectado;
    private volatile OffsetDateTime ultimoMensaje;
    private volatile long recibidos;

    public MqttSuscriptor(IngestaService ingesta, ObjectMapper json,
                          @Value("${huerto.mqtt.url}") String url,
                          @Value("${huerto.mqtt.usuario:}") String usuario,
                          @Value("${huerto.mqtt.contrasena:}") String contrasena,
                          @Value("${huerto.mqtt.cliente:}") String clienteId) {
        this.ingesta = ingesta;
        this.json = json;
        this.url = url;
        this.usuario = usuario;
        this.contrasena = contrasena;
        this.clienteId = clienteId;
    }

    @EventListener(ApplicationReadyEvent.class)
    public void conectar() {
        try {
            // Un identificador distinto por instancia: dos clientes con el mismo id se expulsan entre si en el broker
            String id = clienteId.isBlank() ? "huerto-api-" + Long.toHexString(System.nanoTime() & 0xffffffL) : clienteId;
            cliente = new MqttClient(url, id, new MemoryPersistence());
            MqttConnectOptions opciones = new MqttConnectOptions();
            opciones.setAutomaticReconnect(true);
            // Sesion limpia: lo que se publique mientras la API esta caida no se encola; el dashboard lo refleja como
            // SIN_SENAL y la fuente sigue publicando. Una sesion persistente con id repetido dejaba la suscripcion colgada.
            opciones.setCleanSession(true);
            opciones.setConnectionTimeout(10);
            opciones.setKeepAliveInterval(20);
            if (!usuario.isBlank()) {
                opciones.setUserName(usuario);
                opciones.setPassword(contrasena.toCharArray());
            }
            cliente.setCallback(this);
            cliente.connect(opciones);
            LOG.info("MQTT conectado a {} como {}", url, clienteId);
        } catch (MqttException e) {
            // Sin broker al arrancar: Paho reintenta solo gracias a automaticReconnect, y mientras tanto la API sirve
            LOG.warn("MQTT no disponible en {} ({}); se reintentara", url, e.getMessage());
            ingesta.registrarDesconexion("broker", "sistema", "sin conexion al broker al arrancar: " + e.getMessage());
        }
    }

    @Override
    public void connectComplete(boolean reconexion, String servidor) {
        conectado = true;
        // La suscripcion espera el SUBACK, que llega por el mismo hilo que ejecuta este callback: se hace aparte
        // para no bloquearlo (con el bloqueo, Paho agotaba el tiempo de espera y la API quedaba sin suscripcion).
        hilos.execute(() -> {
            try {
                cliente.subscribe(new String[] {TEMA_TELEMETRIA + "+", TEMA_ESTADO + "+"}, new int[] {1, 1});
                LOG.info("MQTT suscrito a {}+ y {}+ ({})", TEMA_TELEMETRIA, TEMA_ESTADO, reconexion ? "reconexion" : "primera conexion");
            } catch (MqttException e) {
                LOG.error("No fue posible suscribirse: {}", e.getMessage());
            }
        });
    }

    @Override
    public void connectionLost(Throwable causa) {
        conectado = false;
        LOG.warn("MQTT: conexion perdida ({}); reconectando", causa == null ? "sin causa" : causa.getMessage());
        ingesta.registrarDesconexion("broker", "sistema", "conexion con el broker perdida; reconectando");
    }

    @Override
    public void messageArrived(String tema, MqttMessage mensaje) {
        ultimoMensaje = OffsetDateTime.now();
        recibidos++;
        String carga = new String(mensaje.getPayload(), StandardCharsets.UTF_8);
        try {
            if (tema.startsWith(TEMA_ESTADO)) {
                String dispositivo = tema.substring(TEMA_ESTADO.length());
                ingesta.registrarDesconexion(dispositivo, "mqtt", "ultima voluntad: " + ReglasTelemetria.recortar(carga));
                return;
            }
            if (carga.length() > CARGA_MAXIMA) {
                MensajeTelemetria vacio = new MensajeTelemetria();
                vacio.setDispositivo(tema.substring(TEMA_TELEMETRIA.length()));
                ingesta.registrarDesconexion(vacio.getDispositivo(), "mqtt", "mensaje descartado: mas de " + CARGA_MAXIMA + " bytes");
                return;
            }
            MensajeTelemetria m;
            try {
                m = json.readValue(carga, MensajeTelemetria.class);
            } catch (Exception e) {
                m = new MensajeTelemetria();
                m.setDispositivo(tema.substring(TEMA_TELEMETRIA.length()));
                m.setValor(carga.isBlank() ? null : "json invalido");
            }
            // El tema manda sobre el cuerpo: un dispositivo no puede publicar a nombre de otro
            String delTema = tema.substring(TEMA_TELEMETRIA.length());
            if (m.getDispositivo() == null || !delTema.equals(m.getDispositivo().trim())) {
                m.setDispositivo(delTema);
            }
            ingesta.procesar(m, "mqtt");
        } catch (Exception e) {
            // Paho cierra la conexion si el callback lanza; aqui nunca se deja escapar
            LOG.error("Error al tratar un mensaje de {}: {}", tema, e.toString());
        }
    }

    @Override
    public void deliveryComplete(IMqttDeliveryToken token) {
        // la API no publica
    }

    public boolean isConectado() {
        return conectado;
    }

    public OffsetDateTime getUltimoMensaje() {
        return ultimoMensaje;
    }

    public long getRecibidos() {
        return recibidos;
    }

    public String getUrl() {
        return url;
    }

    @PreDestroy
    public void cerrar() {
        hilos.shutdownNow();
        try {
            if (cliente != null && cliente.isConnected()) {
                cliente.disconnect();
            }
        } catch (MqttException e) {
            LOG.debug("Al cerrar MQTT: {}", e.getMessage());
        }
    }
}
