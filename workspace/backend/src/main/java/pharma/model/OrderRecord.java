package pharma.model;

import java.math.BigDecimal;
import java.time.Instant;

public record OrderRecord(
        Long id,
        String orderNumber,
        Long clinicId,
        String clinicCode,
        String status,
        BigDecimal totalAmount,
        String notes,
        Instant placedAt
) {
}
