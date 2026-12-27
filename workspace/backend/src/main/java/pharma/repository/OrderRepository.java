package pharma.repository;

import java.math.BigDecimal;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import pharma.model.OrderLineRecord;
import pharma.model.OrderRecord;

@Repository
public class OrderRepository {

    private final JdbcTemplate jdbc;
    private final NamedParameterJdbcTemplate namedJdbc;

    public OrderRepository(JdbcTemplate jdbc, NamedParameterJdbcTemplate namedJdbc) {
        this.jdbc = jdbc;
        this.namedJdbc = namedJdbc;
    }

    public long nextOrderId() {
        Long val = jdbc.queryForObject("SELECT nextval('orders_id_seq')", Long.class);
        if (val == null) {
            throw new IllegalStateException("orders_id_seq returned null");
        }
        return val;
    }

    public void insertOrder(
            long id,
            String orderNumber,
            long clinicId,
            String status,
            BigDecimal totalAmount,
            String notes,
            Instant placedAt
    ) {
        jdbc.update(
                """
                INSERT INTO orders (id, order_number, clinic_id, status, total_amount, notes, placed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                id,
                orderNumber,
                clinicId,
                status,
                totalAmount,
                notes,
                Timestamp.from(placedAt)
        );
    }

    public long insertOrderLine(
            long orderId,
            long lotId,
            int quantity,
            BigDecimal unitPrice,
            BigDecimal lineTotal
    ) {
        Long lineId = jdbc.queryForObject(
                """
                INSERT INTO order_lines (order_id, lot_id, quantity, unit_price, line_total)
                VALUES (?, ?, ?, ?, ?)
                RETURNING id
                """,
                Long.class,
                orderId,
                lotId,
                quantity,
                unitPrice,
                lineTotal
        );
        if (lineId == null) {
            throw new IllegalStateException("order_lines insert returned null id");
        }
        return lineId;
    }

    public List<OrderRecord> findRecent(Long clinicId, String status, int limit) {
        StringBuilder sql = new StringBuilder("""
                SELECT o.id, o.order_number, o.clinic_id, c.clinic_code,
                       o.status, o.total_amount, o.notes, o.placed_at
                FROM orders o
                JOIN clinics c ON c.id = o.clinic_id
                WHERE 1 = 1
                """);
        List<Object> params = new ArrayList<>();
        if (clinicId != null) {
            sql.append(" AND o.clinic_id = ?");
            params.add(clinicId);
        }
        if (status != null && !status.isBlank()) {
            sql.append(" AND o.status = ?");
            params.add(status.trim().toUpperCase());
        }
        sql.append(" ORDER BY o.placed_at DESC, o.id DESC LIMIT ?");
        params.add(Math.max(1, Math.min(limit, 200)));
        return jdbc.query(sql.toString(), OrderRepository::mapOrder, params.toArray());
    }

    public Optional<OrderRecord> findById(long id) {
        String sql = """
                SELECT o.id, o.order_number, o.clinic_id, c.clinic_code,
                       o.status, o.total_amount, o.notes, o.placed_at
                FROM orders o
                JOIN clinics c ON c.id = o.clinic_id
                WHERE o.id = ?
                """;
        List<OrderRecord> rows = jdbc.query(sql, OrderRepository::mapOrder, id);
        return rows.stream().findFirst();
    }

    public Map<Long, List<OrderLineRecord>> findLinesByOrderIds(List<Long> orderIds) {
        if (orderIds.isEmpty()) {
            return Collections.emptyMap();
        }
        String sql = """
                SELECT ol.id, ol.order_id, ol.lot_id, l.lot_code, l.sku_code,
                       l.drug_name, l.schedule_class, ol.quantity, ol.unit_price, ol.line_total
                FROM order_lines ol
                JOIN sku_lots l ON l.id = ol.lot_id
                WHERE ol.order_id IN (:orderIds)
                ORDER BY ol.id ASC
                """;
        List<OrderLineRecord> lines = namedJdbc.query(
                sql,
                new MapSqlParameterSource("orderIds", orderIds),
                OrderRepository::mapLine
        );
        Map<Long, List<OrderLineRecord>> grouped = new LinkedHashMap<>();
        for (OrderLineRecord line : lines) {
            grouped.computeIfAbsent(line.orderId(), k -> new ArrayList<>()).add(line);
        }
        return grouped;
    }

    private static OrderRecord mapOrder(ResultSet rs, int rowNum) throws SQLException {
        return new OrderRecord(
                rs.getLong("id"),
                rs.getString("order_number"),
                rs.getLong("clinic_id"),
                rs.getString("clinic_code"),
                rs.getString("status"),
                rs.getBigDecimal("total_amount"),
                rs.getString("notes"),
                rs.getTimestamp("placed_at").toInstant()
        );
    }

    private static OrderLineRecord mapLine(ResultSet rs, int rowNum) throws SQLException {
        return new OrderLineRecord(
                rs.getLong("id"),
                rs.getLong("order_id"),
                rs.getLong("lot_id"),
                rs.getString("lot_code"),
                rs.getString("sku_code"),
                rs.getString("drug_name"),
                rs.getString("schedule_class"),
                rs.getInt("quantity"),
                rs.getBigDecimal("unit_price"),
                rs.getBigDecimal("line_total")
        );
    }
}
