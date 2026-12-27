package pharma.model;

import java.time.Instant;

public record Clinic(
        Long id,
        String clinicCode,
        String name,
        String region,
        String licenseTier,
        int c2Quota30d,
        int c3Quota30d,
        int c4Quota30d,
        boolean active,
        Instant createdAt
) {
    public int quotaLimitFor(String scheduleClass) {
        return switch (scheduleClass) {
            case "CII" -> c2Quota30d;
            case "CIII" -> c3Quota30d;
            case "CIV" -> c4Quota30d;
            default -> Integer.MAX_VALUE;
        };
    }
}
