package pharma.dto;

import java.math.BigDecimal;

public record OrderLineResponse(
        Long id,
        String lotCode,
        String skuCode,
        String drugName,
        String scheduleClass,
        int quantity,
        BigDecimal unitPrice,
        BigDecimal lineTotal
) {
}
