package pharma.model;

import java.math.BigDecimal;
import java.time.Instant;
import java.time.LocalDate;

public record SkuLot(
        Long id,
        String lotCode,
        String skuCode,
        String drugName,
        String scheduleClass,
        int availableQty,
        BigDecimal unitPrice,
        LocalDate expiresOn,
        Instant createdAt
) {
    public boolean isControlled() {
        return "CII".equals(scheduleClass)
                || "CIII".equals(scheduleClass)
                || "CIV".equals(scheduleClass);
    }
}
