package pharma.service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;
import org.springframework.stereotype.Component;
import pharma.dto.CreateOrderRequest;
import pharma.service.ApiExceptions.ValidationException;

@Component
public class OrderValidator {

    private static final int MAX_LINE_QTY = 100_000;

    public void validateCreateOrder(CreateOrderRequest request) {
        List<String> violations = new ArrayList<>();
        if (request == null) {
            violations.add("Order payload must not be null");
            throw new ValidationException("Invalid order request", violations);
        }
        if (request.clinicId() == null || request.clinicId() <= 0) {
            violations.add("clinicId must be a positive integer");
        }
        if (request.items() == null || request.items().isEmpty()) {
            violations.add("items must contain at least one order line");
        } else {
            for (int i = 0; i < request.items().size(); i++) {
                CreateOrderRequest.OrderLineRequest item = request.items().get(i);
                if (item == null) {
                    violations.add("items[" + i + "] must not be null");
                    continue;
                }
                if (item.lotCode() == null || item.lotCode().isBlank()) {
                    violations.add("items[" + i + "].lotCode must not be blank");
                }
                if (item.quantity() == null || item.quantity() <= 0 || item.quantity() > MAX_LINE_QTY) {
                    violations.add("items[" + i + "].quantity must be between 1 and " + MAX_LINE_QTY);
                }
            }
        }
        if (request.notes() != null && request.notes().length() > 255) {
            violations.add("notes must not exceed 255 characters");
        }
        if (!violations.isEmpty()) {
            throw new ValidationException("Order request failed validation", violations);
        }
    }

    public static BigDecimal lineTotal(BigDecimal unitPrice, int quantity) {
        return unitPrice.multiply(BigDecimal.valueOf(quantity)).setScale(2, RoundingMode.HALF_UP);
    }
}
