package mx.uv.dsw.huerto.api.telemetria;

import java.time.Duration;
import java.time.OffsetDateTime;
import java.util.List;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import mx.uv.dsw.huerto.api.error.ApiError;
import mx.uv.dsw.huerto.api.error.ApiException;
import mx.uv.dsw.huerto.api.lecturas.Pagina;

/** Consultas del dashboard: estado por dispositivo, bitacora de eventos y serie temporal. */
@Service
public class TelemetriaService {

    private static final int TAMANO_MAXIMO = 100;
    private static final int PUNTOS_MAXIMO = 500;
    private static final List<String> ESTADOS = List.of(IngestaService.ACEPTADO, IngestaService.RECHAZADO, IngestaService.DESCONEXION);

    private final TelemetriaRepository telemetria;
    private final int intervaloSegundos;
    private final int tolerancia;

    public TelemetriaService(TelemetriaRepository telemetria,
                             @Value("${huerto.iot.intervalo-segundos:5}") int intervaloSegundos,
                             @Value("${huerto.iot.tolerancia:3}") int tolerancia) {
        this.telemetria = telemetria;
        this.intervaloSegundos = intervaloSegundos;
        this.tolerancia = tolerancia;
    }

    public int getIntervaloSegundos() {
        return intervaloSegundos;
    }

    /** Un dispositivo esta SIN_SENAL cuando pasa mas de tolerancia x intervalo sin un mensaje aceptado. */
    public long getPlazoSinSenalSegundos() {
        return (long) intervaloSegundos * tolerancia;
    }

    @Transactional(readOnly = true)
    public List<EstadoDispositivo> dispositivos() {
        OffsetDateTime ahora = OffsetDateTime.now();
        List<EstadoDispositivo> lista = telemetria.estadoDispositivos();
        for (EstadoDispositivo d : lista) {
            if (!d.isActivo()) {
                d.setEstado(EstadoDispositivo.Estado.INACTIVO);
            } else if (d.getUltimoInstante() == null) {
                d.setEstado(EstadoDispositivo.Estado.SIN_DATOS);
            } else {
                long segundos = Duration.between(d.getUltimoEvento(), ahora).getSeconds();
                d.setSegundosSinSenal(Math.max(0, segundos));
                if (d.getEstado() != EstadoDispositivo.Estado.DESCONECTADO) {
                    d.setEstado(segundos > getPlazoSinSenalSegundos()
                        ? EstadoDispositivo.Estado.SIN_SENAL : EstadoDispositivo.Estado.EN_LINEA);
                }
            }
        }
        return lista;
    }

    @Transactional(readOnly = true)
    public Pagina<EventoIot> eventos(String dispositivo, String estado, int pagina, int tamano) {
        if (pagina < 0 || tamano < 1 || tamano > TAMANO_MAXIMO) {
            throw ApiException.validacion(List.of(new ApiError.Campo("pagina/tamano",
                "pagina debe ser >= 0 y tamano estar entre 1 y " + TAMANO_MAXIMO + ".")));
        }
        if (estado != null && !ESTADOS.contains(estado)) {
            throw ApiException.validacion(List.of(new ApiError.Campo("estado", "estado debe ser aceptado, rechazado o desconexion.")));
        }
        return new Pagina<>(telemetria.buscarEventos(dispositivo, estado, tamano, pagina * tamano), pagina, tamano,
            telemetria.contarEventos(dispositivo, estado));
    }

    @Transactional(readOnly = true)
    public List<PuntoSerie> serie(long sensorId, OffsetDateTime desde, OffsetDateTime hasta, int limite) {
        OffsetDateTime fin = hasta == null ? OffsetDateTime.now() : hasta;
        OffsetDateTime inicio = desde == null ? fin.minusHours(1) : desde;
        if (!inicio.isBefore(fin)) {
            throw ApiException.validacion(List.of(new ApiError.Campo("desde/hasta", "desde debe ser anterior a hasta.")));
        }
        if (limite < 1 || limite > PUNTOS_MAXIMO) {
            throw ApiException.validacion(List.of(new ApiError.Campo("limite", "limite debe estar entre 1 y " + PUNTOS_MAXIMO + ".")));
        }
        return telemetria.serie(sensorId, inicio, fin, limite);
    }
}
