package mx.uv.dsw.huerto.api.telemetria;

import java.math.BigDecimal;
import java.time.OffsetDateTime;

/** Un punto de la serie temporal de un sensor (GET /api/telemetria/serie). */
public class PuntoSerie {

    private long lecturaId;
    private OffsetDateTime instante;
    private BigDecimal valor;
    private String origen;
    private String alerta;

    public PuntoSerie(long lecturaId, OffsetDateTime instante, BigDecimal valor, String origen, String alerta) {
        this.lecturaId = lecturaId;
        this.instante = instante;
        this.valor = valor;
        this.origen = origen;
        this.alerta = alerta;
    }

    public long getLecturaId() {
        return lecturaId;
    }

    public OffsetDateTime getInstante() {
        return instante;
    }

    public BigDecimal getValor() {
        return valor;
    }

    public String getOrigen() {
        return origen;
    }

    public String getAlerta() {
        return alerta;
    }
}
