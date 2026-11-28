package mx.uv.dsw.huerto.api.seguridad;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Limite de intentos fallidos de acceso por origen (P07, OWASP A07 fallos de identificacion y autenticacion):
 * tras N fallos en la ventana, el origen queda bloqueado el resto de la ventana y recibe 429. Un acceso correcto
 * limpia el contador. Se guarda en memoria: basta para una sola instancia de la API, que es el caso del laboratorio.
 */
@Component
public class LimiteIntentos {

    private final int maxIntentos;
    private final long ventanaSegundos;
    private final Clock reloj;
    private final Map<String, Deque<Instant>> fallos = new ConcurrentHashMap<>();

    @Autowired
    public LimiteIntentos(@Value("${huerto.acceso.max-intentos:5}") int maxIntentos,
                          @Value("${huerto.acceso.ventana-segundos:60}") long ventanaSegundos) {
        this(maxIntentos, ventanaSegundos, Clock.systemUTC());
    }

    LimiteIntentos(int maxIntentos, long ventanaSegundos, Clock reloj) {
        this.maxIntentos = maxIntentos;
        this.ventanaSegundos = ventanaSegundos;
        this.reloj = reloj;
    }

    /** Segundos que faltan para poder intentar de nuevo; 0 si el origen no esta bloqueado. */
    public long segundosBloqueado(String origen) {
        Deque<Instant> cola = fallos.get(origen);
        if (cola == null) {
            return 0;
        }
        synchronized (cola) {
            podar(cola);
            if (cola.size() < maxIntentos) {
                return 0;
            }
            long restante = ventanaSegundos - (Instant.now(reloj).getEpochSecond() - cola.peekFirst().getEpochSecond());
            return Math.max(1, restante);
        }
    }

    public void registrarFallo(String origen) {
        Deque<Instant> cola = fallos.computeIfAbsent(origen, k -> new ArrayDeque<>());
        synchronized (cola) {
            podar(cola);
            cola.addLast(Instant.now(reloj));
        }
    }

    public void limpiar(String origen) {
        fallos.remove(origen);
    }

    public int getMaxIntentos() {
        return maxIntentos;
    }

    private void podar(Deque<Instant> cola) {
        Instant limite = Instant.now(reloj).minusSeconds(ventanaSegundos);
        while (!cola.isEmpty() && cola.peekFirst().isBefore(limite)) {
            cola.pollFirst();
        }
    }
}
