package pharma.repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Optional;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import pharma.model.Clinic;

@Repository
public class ClinicRepository {

    private final JdbcTemplate jdbc;

    public ClinicRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public List<Clinic> findAll() {
        String sql = """
                SELECT id, clinic_code, name, region, license_tier,
                       c2_quota_30d, c3_quota_30d, c4_quota_30d, active, created_at
                FROM clinics
                ORDER BY id ASC
                """;
        return jdbc.query(sql, ClinicRepository::mapRow);
    }

    public Optional<Clinic> findById(long id) {
        String sql = """
                SELECT id, clinic_code, name, region, license_tier,
                       c2_quota_30d, c3_quota_30d, c4_quota_30d, active, created_at
                FROM clinics
                WHERE id = ?
                """;
        List<Clinic> rows = jdbc.query(sql, ClinicRepository::mapRow, id);
        return rows.stream().findFirst();
    }

    private static Clinic mapRow(ResultSet rs, int rowNum) throws SQLException {
        return new Clinic(
                rs.getLong("id"),
                rs.getString("clinic_code"),
                rs.getString("name"),
                rs.getString("region"),
                rs.getString("license_tier"),
                rs.getInt("c2_quota_30d"),
                rs.getInt("c3_quota_30d"),
                rs.getInt("c4_quota_30d"),
                rs.getBoolean("active"),
                rs.getTimestamp("created_at").toInstant()
        );
    }
}
