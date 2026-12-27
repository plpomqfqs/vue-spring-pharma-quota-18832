package pharma.dto;

import java.util.List;

public record CreateOrderRequest(
        Long clinicId,
        String notes,
        List<OrderLineRequest> items
) {
    public record OrderLineRequest(
            String lotCode,
            Integer quantity
    ) {
    }
}
