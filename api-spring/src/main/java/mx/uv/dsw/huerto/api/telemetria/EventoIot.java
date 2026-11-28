package mx.uv.dsw.huerto.api.telemetria;

import java.time.OffsetDateTime;

/** Un renglon de la bitacora evento_iot tal como lo publica la API (esquema EventoIot del contrato). */
public class EventoIot {

    private long id;
    private String dispositivo;
    private Long sensorId;
    private Long lecturaId;
    private String transporte;
    private String estado;
    private String motivo;
    private String variable;
    private String unidad;
    private String valorRecibido;
    private OffsetDateTime instanteDispositivo;
    private OffsetDateTime recibidoEn;
    private String alerta;

    public long getId() {
        return id;
    }

    public void setId(long id) {
        this.id = id;
    }

    public String getDispositivo() {
        return dispositivo;
    }

    public void setDispositivo(String dispositivo) {
        this.dispositivo = dispositivo;
    }

    public Long getSensorId() {
        return sensorId;
    }

    public void setSensorId(Long sensorId) {
        this.sensorId = sensorId;
    }

    public Long getLecturaId() {
        return lecturaId;
    }

    public void setLecturaId(Long lecturaId) {
        this.lecturaId = lecturaId;
    }

    public String getTransporte() {
        return transporte;
    }

    public void setTransporte(String transporte) {
        this.transporte = transporte;
    }

    public String getEstado() {
        return estado;
    }

    public void setEstado(String estado) {
        this.estado = estado;
    }

    public String getMotivo() {
        return motivo;
    }

    public void setMotivo(String motivo) {
        this.motivo = motivo;
    }

    public String getVariable() {
        return variable;
    }

    public void setVariable(String variable) {
        this.variable = variable;
    }

    public String getUnidad() {
        return unidad;
    }

    public void setUnidad(String unidad) {
        this.unidad = unidad;
    }

    public String getValorRecibido() {
        return valorRecibido;
    }

    public void setValorRecibido(String valorRecibido) {
        this.valorRecibido = valorRecibido;
    }

    public OffsetDateTime getInstanteDispositivo() {
        return instanteDispositivo;
    }

    public void setInstanteDispositivo(OffsetDateTime instanteDispositivo) {
        this.instanteDispositivo = instanteDispositivo;
    }

    public OffsetDateTime getRecibidoEn() {
        return recibidoEn;
    }

    public void setRecibidoEn(OffsetDateTime recibidoEn) {
        this.recibidoEn = recibidoEn;
    }

    /** BAJA o ALTA si la lectura aceptada genero alerta; null en los demas casos. */
    public String getAlerta() {
        return alerta;
    }

    public void setAlerta(String alerta) {
        this.alerta = alerta;
    }
}
