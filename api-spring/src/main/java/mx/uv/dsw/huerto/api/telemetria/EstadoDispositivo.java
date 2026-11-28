package mx.uv.dsw.huerto.api.telemetria;

import java.math.BigDecimal;
import java.time.OffsetDateTime;

/**
 * Estado de un dispositivo para el dashboard: ultimo valor aceptado y si sigue enviando.
 * El estado lo calcula la API con el intervalo esperado de la fuente (IOT_INTERVALO), no el cliente.
 */
public class EstadoDispositivo {

    /** EN_LINEA: llego algo dentro del plazo. SIN_SENAL: dejo de enviar. DESCONECTADO: el dispositivo
     *  avise que se iba (ultima voluntad MQTT). SIN_DATOS: nunca ha enviado. INACTIVO: sensor dado de baja. */
    public enum Estado { EN_LINEA, SIN_SENAL, DESCONECTADO, SIN_DATOS, INACTIVO }

    private long sensorId;
    private String codigo;
    private boolean activo;
    private String zona;
    private String variable;
    private String unidad;
    private BigDecimal umbralMinimo;
    private BigDecimal umbralMaximo;
    private Estado estado;
    private BigDecimal ultimoValor;
    private OffsetDateTime ultimoInstante;
    private OffsetDateTime ultimoEvento;
    private Long segundosSinSenal;
    private String ultimaAlerta;
    private long eventosAceptados;
    private long eventosRechazados;
    private long alertasPendientes;

    public long getSensorId() {
        return sensorId;
    }

    public void setSensorId(long sensorId) {
        this.sensorId = sensorId;
    }

    public String getCodigo() {
        return codigo;
    }

    public void setCodigo(String codigo) {
        this.codigo = codigo;
    }

    public boolean isActivo() {
        return activo;
    }

    public void setActivo(boolean activo) {
        this.activo = activo;
    }

    public String getZona() {
        return zona;
    }

    public void setZona(String zona) {
        this.zona = zona;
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

    public BigDecimal getUmbralMinimo() {
        return umbralMinimo;
    }

    public void setUmbralMinimo(BigDecimal umbralMinimo) {
        this.umbralMinimo = umbralMinimo;
    }

    public BigDecimal getUmbralMaximo() {
        return umbralMaximo;
    }

    public void setUmbralMaximo(BigDecimal umbralMaximo) {
        this.umbralMaximo = umbralMaximo;
    }

    public Estado getEstado() {
        return estado;
    }

    public void setEstado(Estado estado) {
        this.estado = estado;
    }

    public BigDecimal getUltimoValor() {
        return ultimoValor;
    }

    public void setUltimoValor(BigDecimal ultimoValor) {
        this.ultimoValor = ultimoValor;
    }

    public OffsetDateTime getUltimoInstante() {
        return ultimoInstante;
    }

    public void setUltimoInstante(OffsetDateTime ultimoInstante) {
        this.ultimoInstante = ultimoInstante;
    }

    public OffsetDateTime getUltimoEvento() {
        return ultimoEvento;
    }

    public void setUltimoEvento(OffsetDateTime ultimoEvento) {
        this.ultimoEvento = ultimoEvento;
    }

    public Long getSegundosSinSenal() {
        return segundosSinSenal;
    }

    public void setSegundosSinSenal(Long segundosSinSenal) {
        this.segundosSinSenal = segundosSinSenal;
    }

    public String getUltimaAlerta() {
        return ultimaAlerta;
    }

    public void setUltimaAlerta(String ultimaAlerta) {
        this.ultimaAlerta = ultimaAlerta;
    }

    public long getEventosAceptados() {
        return eventosAceptados;
    }

    public void setEventosAceptados(long eventosAceptados) {
        this.eventosAceptados = eventosAceptados;
    }

    public long getEventosRechazados() {
        return eventosRechazados;
    }

    public void setEventosRechazados(long eventosRechazados) {
        this.eventosRechazados = eventosRechazados;
    }

    public long getAlertasPendientes() {
        return alertasPendientes;
    }

    public void setAlertasPendientes(long alertasPendientes) {
        this.alertasPendientes = alertasPendientes;
    }
}
