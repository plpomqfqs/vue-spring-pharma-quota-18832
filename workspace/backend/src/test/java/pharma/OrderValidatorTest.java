package pharma;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.Test;
import pharma.dto.CreateOrderRequest;
import pharma.service.ApiExceptions.ValidationException;
import pharma.service.OrderValidator;

class OrderValidatorTest {

    private final OrderValidator validator = new OrderValidator();

    @Test
    void acceptsValidOrderRequest() {
        CreateOrderRequest req = new CreateOrderRequest(
                1L,
                "OTC restock",
                List.of(new CreateOrderRequest.OrderLineRequest("LOT-418832-001", 10))
        );
        validator.validateCreateOrder(req);
    }

    @Test
    void rejectsNonPositiveQuantity() {
        CreateOrderRequest req = new CreateOrderRequest(
                1L,
                "Bad qty",
                List.of(new CreateOrderRequest.OrderLineRequest("LOT-418832-001", 0))
        );
        assertThrows(ValidationException.class, () -> validator.validateCreateOrder(req));
    }

    @Test
    void computesExactNumericLineTotal() {
        BigDecimal total = OrderValidator.lineTotal(new BigDecimal("19.99"), 7);
        assertEquals(new BigDecimal("139.93"), total);
    }
}
