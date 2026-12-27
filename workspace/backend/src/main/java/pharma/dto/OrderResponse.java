package pharma.dto;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;

public record OrderResponse(
        Long id,
        String orderNumber,
        Long clinicId,
        String clinicCode,
        String status,
        BigDecimal totalAmount,
        String notes,
        Instant placedAt,
        List<OrderLineResponse> items
) {
}
