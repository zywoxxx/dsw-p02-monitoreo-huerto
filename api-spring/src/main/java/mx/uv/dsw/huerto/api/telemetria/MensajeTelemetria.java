package mx.uv.dsw.huerto.api.telemetria;

/**
 * Esquema de telemetria del PR09 (P06): lo que publica el simulador en huerto/telemetria/{dispositivo}
 * y lo que acepta POST /api/telemetria. Todos los campos llegan como texto salvo que Jackson pueda
 * convertirlos; valor e instante se validan en ReglasTelemetria para poder explicar el rechazo.
 */
public class MensajeTelemetria {

    private String dispositivo;
    private String instante;
    private String variable;
    private String unidad;
    private String valor;

    public String getDispositivo() {
        return dispositivo;
    }

    public void setDispositivo(String dispositivo) {
        this.dispositivo = dispositivo;
    }

    public String getInstante() {
        return instante;
    }

    public void setInstante(String instante) {
        this.instante = instante;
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

    public String getValor() {
        return valor;
    }

    public void setValor(String valor) {
        this.valor = valor;
    }
}
