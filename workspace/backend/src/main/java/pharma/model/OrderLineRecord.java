package pharma.model;

import java.math.BigDecimal;

public record OrderLineRecord(
        Long id,
        Long orderId,
        Long lotId,
        String lotCode,
        String skuCode,
        String drugName,
        String scheduleClass,
        int quantity,
        BigDecimal unitPrice,
        BigDecimal lineTotal
) {
}
