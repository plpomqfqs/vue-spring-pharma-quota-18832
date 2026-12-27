package pharma.repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import pharma.model.SkuLot;

@Repository
public class LotRepository {

    private final JdbcTemplate jdbc;

    public LotRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public List<SkuLot> findAll(String scheduleClass, String search) {
        StringBuilder sql = new StringBuilder("""
                SELECT id, lot_code, sku_code, drug_name, schedule_class,
                       available_qty, unit_price, expires_on, created_at
                FROM sku_lots
                WHERE 1 = 1
                """);
        List<Object> params = new ArrayList<>();
        if (scheduleClass != null && !scheduleClass.isBlank()) {
            sql.append(" AND schedule_class = ?");
            params.add(scheduleClass.trim().toUpperCase());
        }
        if (search != null && !search.isBlank()) {
            sql.append(" AND (LOWER(drug_name) LIKE ? OR LOWER(lot_code) LIKE ? OR LOWER(sku_code) LIKE ?)");
            String term = "%" + search.trim().toLowerCase() + "%";
            params.add(term);
            params.add(term);
            params.add(term);
        }
        sql.append(" ORDER BY id ASC");
        return jdbc.query(sql.toString(), LotRepository::mapRow, params.toArray());
    }

    public Optional<SkuLot> findByLotCode(String lotCode) {
        String sql = """
                SELECT id, lot_code, sku_code, drug_name, schedule_class,
                       available_qty, unit_price, expires_on, created_at
                FROM sku_lots
                WHERE lot_code = ?
                """;
        List<SkuLot> rows = jdbc.query(sql, LotRepository::mapRow, lotCode);
        return rows.stream().findFirst();
    }

    public void updateAvailableQty(long lotId, int newAvailableQty) {
        jdbc.update("UPDATE sku_lots SET available_qty = ? WHERE id = ?", newAvailableQty, lotId);
    }

    private static SkuLot mapRow(ResultSet rs, int rowNum) throws SQLException {
        return new SkuLot(
                rs.getLong("id"),
                rs.getString("lot_code"),
                rs.getString("sku_code"),
                rs.getString("drug_name"),
                rs.getString("schedule_class"),
                rs.getInt("available_qty"),
                rs.getBigDecimal("unit_price"),
                rs.getDate("expires_on").toLocalDate(),
                rs.getTimestamp("created_at").toInstant()
        );
    }
}
