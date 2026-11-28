package mx.uv.dsw.huerto.api.telemetria;

import java.math.BigDecimal;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Types;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Optional;

import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

/** Acceso JDBC a evento_iot y a las consultas temporales del dashboard. SQL parametrizado. */
@Repository
public class TelemetriaRepository {

    private static final String SELECT_EVENTO =
        "SELECT e.id, e.dispositivo, e.sensor_id, e.lectura_id, e.transporte, e.estado, e.motivo, e.variable, e.unidad, "
        + "       e.valor_recibido, e.instante_dispositivo, e.recibido_en, a.nivel AS alerta "
        + "FROM evento_iot e LEFT JOIN alerta a ON a.lectura_id = e.lectura_id ";

    private static final String FILTRO_EVENTO =
        "WHERE (CAST(:dispositivo AS VARCHAR) IS NULL OR e.dispositivo = :dispositivo) "
        + "  AND (CAST(:estado AS VARCHAR) IS NULL OR e.estado = :estado) ";

    private final NamedParameterJdbcTemplate jdbc;

    public TelemetriaRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public long insertarEvento(String dispositivo, Long sensorId, Long lecturaId, String transporte, String estado,
                               String motivo, MensajeTelemetria m, OffsetDateTime instanteDispositivo) {
        Long id = jdbc.queryForObject(
            "INSERT INTO evento_iot (dispositivo, sensor_id, lectura_id, transporte, estado, motivo, variable, unidad, "
            + "                        valor_recibido, instante_dispositivo) "
            + "VALUES (:dispositivo, :sensorId, :lecturaId, :transporte, :estado, :motivo, :variable, :unidad, "
            + "        :valor, :instante) RETURNING id",
            new MapSqlParameterSource()
                .addValue("dispositivo", recortar(dispositivo, 40))
                .addValue("sensorId", sensorId, Types.BIGINT)
                .addValue("lecturaId", lecturaId, Types.BIGINT)
                .addValue("transporte", transporte)
                .addValue("estado", estado)
                .addValue("motivo", recortar(motivo, 200), Types.VARCHAR)
                .addValue("variable", m == null ? null : recortar(m.getVariable(), 60), Types.VARCHAR)
                .addValue("unidad", m == null ? null : recortar(m.getUnidad(), 10), Types.VARCHAR)
                .addValue("valor", m == null ? null : recortar(m.getValor(), 40), Types.VARCHAR)
                .addValue("instante", instanteDispositivo, Types.TIMESTAMP_WITH_TIMEZONE),
            Long.class);
        return id == null ? 0 : id;
    }

    /** true si ya se acepto un mensaje del mismo dispositivo con el mismo instante (reenvio del broker). */
    public boolean existeAceptado(String dispositivo, OffsetDateTime instante) {
        Integer n = jdbc.queryForObject(
            "SELECT count(*) FROM evento_iot WHERE dispositivo = :d AND estado = 'aceptado' AND instante_dispositivo = :i",
            new MapSqlParameterSource().addValue("d", dispositivo).addValue("i", instante, Types.TIMESTAMP_WITH_TIMEZONE),
            Integer.class);
        return n != null && n > 0;
    }

    public List<EventoIot> buscarEventos(String dispositivo, String estado, int tamano, int desplazamiento) {
        return jdbc.query(SELECT_EVENTO + FILTRO_EVENTO + "ORDER BY e.recibido_en DESC, e.id DESC LIMIT :limite OFFSET :desplazamiento",
            filtros(dispositivo, estado).addValue("limite", tamano).addValue("desplazamiento", desplazamiento),
            TelemetriaRepository::mapearEvento);
    }

    public long contarEventos(String dispositivo, String estado) {
        Long n = jdbc.queryForObject("SELECT count(*) FROM evento_iot e " + FILTRO_EVENTO, filtros(dispositivo, estado), Long.class);
        return n == null ? 0 : n;
    }

    public Optional<EventoIot> eventoPorId(long id) {
        return jdbc.query(SELECT_EVENTO + "WHERE e.id = :id", new MapSqlParameterSource("id", id), TelemetriaRepository::mapearEvento)
            .stream().findFirst();
    }

    /**
     * Estado de cada sensor: ultimo evento aceptado (valor e instante), ultimo evento de cualquier tipo,
     * conteos de la bitacora y alertas pendientes. Una fila por sensor aunque nunca haya enviado.
     */
    public List<EstadoDispositivo> estadoDispositivos() {
        String sql =
            "SELECT s.id, s.codigo, s.activo, z.nombre AS zona, v.nombre AS variable, v.unidad, u.minimo, u.maximo, "
            + "       ua.valor_recibido AS ultimo_valor, ua.instante_dispositivo AS ultimo_instante, "
            + "       ue.recibido_en AS ultimo_evento, ue.estado AS ultimo_estado, al.nivel AS ultima_alerta, "
            + "       (SELECT count(*) FROM evento_iot e WHERE e.sensor_id = s.id AND e.estado = 'aceptado')  AS aceptados, "
            + "       (SELECT count(*) FROM evento_iot e WHERE e.dispositivo = s.codigo AND e.estado = 'rechazado') AS rechazados, "
            + "       (SELECT count(*) FROM alerta a JOIN lectura l ON l.id = a.lectura_id "
            + "         WHERE l.sensor_id = s.id AND NOT a.atendida) AS pendientes "
            + "FROM sensor s "
            + "JOIN zona z ON z.id = s.zona_id "
            + "JOIN variable v ON v.id = s.variable_id "
            + "LEFT JOIN umbral u ON u.sensor_id = s.id "
            + "LEFT JOIN LATERAL (SELECT e.valor_recibido, e.instante_dispositivo, e.lectura_id FROM evento_iot e "
            + "                   WHERE e.sensor_id = s.id AND e.estado = 'aceptado' "
            + "                   ORDER BY e.recibido_en DESC, e.id DESC LIMIT 1) ua ON TRUE "
            + "LEFT JOIN LATERAL (SELECT e.recibido_en, e.estado FROM evento_iot e "
            + "                   WHERE e.dispositivo = s.codigo ORDER BY e.recibido_en DESC, e.id DESC LIMIT 1) ue ON TRUE "
            + "LEFT JOIN alerta al ON al.lectura_id = ua.lectura_id "
            + "ORDER BY z.nombre, s.codigo";
        return jdbc.query(sql, new MapSqlParameterSource(), (rs, fila) -> {
            EstadoDispositivo d = new EstadoDispositivo();
            d.setSensorId(rs.getLong("id"));
            d.setCodigo(rs.getString("codigo"));
            d.setActivo(rs.getBoolean("activo"));
            d.setZona(rs.getString("zona"));
            d.setVariable(rs.getString("variable"));
            d.setUnidad(rs.getString("unidad"));
            d.setUmbralMinimo(rs.getBigDecimal("minimo"));
            d.setUmbralMaximo(rs.getBigDecimal("maximo"));
            String ultimoValor = rs.getString("ultimo_valor");
            d.setUltimoValor(ultimoValor == null ? null : new BigDecimal(ultimoValor));
            d.setUltimoInstante(rs.getObject("ultimo_instante", OffsetDateTime.class));
            d.setUltimoEvento(rs.getObject("ultimo_evento", OffsetDateTime.class));
            d.setUltimaAlerta(rs.getString("ultima_alerta"));
            d.setEventosAceptados(rs.getLong("aceptados"));
            d.setEventosRechazados(rs.getLong("rechazados"));
            d.setAlertasPendientes(rs.getLong("pendientes"));
            // El estado "DESCONECTADO" lo decide el servicio con el ultimo estado de la bitacora
            d.setEstado("desconexion".equals(rs.getString("ultimo_estado")) ? EstadoDispositivo.Estado.DESCONECTADO : null);
            return d;
        });
    }

    /** Serie temporal de un sensor (manual y simulado), de la mas antigua a la mas reciente dentro del rango. */
    public List<PuntoSerie> serie(long sensorId, OffsetDateTime desde, OffsetDateTime hasta, int limite) {
        String sql =
            "SELECT l.id, l.registrado_en, l.valor, l.origen, a.nivel FROM lectura l LEFT JOIN alerta a ON a.lectura_id = l.id "
            + "WHERE l.sensor_id = :sensorId AND l.registrado_en >= :desde AND l.registrado_en <= :hasta "
            + "ORDER BY l.registrado_en DESC, l.id DESC LIMIT :limite";
        List<PuntoSerie> puntos = jdbc.query(sql, new MapSqlParameterSource()
                .addValue("sensorId", sensorId)
                .addValue("desde", desde, Types.TIMESTAMP_WITH_TIMEZONE)
                .addValue("hasta", hasta, Types.TIMESTAMP_WITH_TIMEZONE)
                .addValue("limite", limite),
            (rs, fila) -> new PuntoSerie(rs.getLong("id"), rs.getObject("registrado_en", OffsetDateTime.class),
                rs.getBigDecimal("valor"), rs.getString("origen"), rs.getString("nivel")));
        java.util.Collections.reverse(puntos);
        return puntos;
    }

    private static MapSqlParameterSource filtros(String dispositivo, String estado) {
        return new MapSqlParameterSource()
            .addValue("dispositivo", dispositivo, Types.VARCHAR)
            .addValue("estado", estado, Types.VARCHAR);
    }

    private static String recortar(String texto, int max) {
        if (texto == null) {
            return null;
        }
        String t = texto.trim();
        return t.length() > max ? t.substring(0, max) : t;
    }

    private static EventoIot mapearEvento(ResultSet rs, int fila) throws SQLException {
        EventoIot e = new EventoIot();
        e.setId(rs.getLong("id"));
        e.setDispositivo(rs.getString("dispositivo"));
        long sensorId = rs.getLong("sensor_id");
        e.setSensorId(rs.wasNull() ? null : sensorId);
        long lecturaId = rs.getLong("lectura_id");
        e.setLecturaId(rs.wasNull() ? null : lecturaId);
        e.setTransporte(rs.getString("transporte"));
        e.setEstado(rs.getString("estado"));
        e.setMotivo(rs.getString("motivo"));
        e.setVariable(rs.getString("variable"));
        e.setUnidad(rs.getString("unidad"));
        e.setValorRecibido(rs.getString("valor_recibido"));
        e.setInstanteDispositivo(rs.getObject("instante_dispositivo", OffsetDateTime.class));
        e.setRecibidoEn(rs.getObject("recibido_en", OffsetDateTime.class));
        e.setAlerta(rs.getString("alerta"));
        return e;
    }
}
