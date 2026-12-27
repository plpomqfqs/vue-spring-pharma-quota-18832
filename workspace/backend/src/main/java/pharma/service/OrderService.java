package pharma.service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pharma.dto.CreateOrderRequest;
import pharma.dto.OrderLineResponse;
import pharma.dto.OrderResponse;
import pharma.model.Clinic;
import pharma.model.OrderLineRecord;
import pharma.model.OrderRecord;
import pharma.model.SkuLot;
import pharma.repository.ClinicRepository;
import pharma.repository.LotRepository;
import pharma.repository.OrderRepository;
import pharma.service.ApiExceptions.ConflictException;
import pharma.service.ApiExceptions.ResourceNotFoundException;

@Service
public class OrderService {

    private final ClinicRepository clinicRepository;
    private final LotRepository lotRepository;
    private final OrderRepository orderRepository;
    private final QuotaService quotaService;
    private final OrderValidator orderValidator;

    public OrderService(
            ClinicRepository clinicRepository,
            LotRepository lotRepository,
            OrderRepository orderRepository,
            QuotaService quotaService,
            OrderValidator orderValidator
    ) {
        this.clinicRepository = clinicRepository;
        this.lotRepository = lotRepository;
        this.orderRepository = orderRepository;
        this.quotaService = quotaService;
        this.orderValidator = orderValidator;
    }

    public List<OrderResponse> listOrders(Long clinicId, String status, int limit) {
        List<OrderRecord> records = orderRepository.findRecent(clinicId, status, limit);
        List<Long> ids = records.stream().map(OrderRecord::id).toList();
        Map<Long, List<OrderLineRecord>> lineMap = orderRepository.findLinesByOrderIds(ids);
        List<OrderResponse> results = new ArrayList<>(records.size());
        for (OrderRecord rec : records) {
            List<OrderLineRecord> lines = lineMap.getOrDefault(rec.id(), List.of());
            results.add(toResponse(rec, lines));
        }
        return results;
    }

    public OrderResponse getOrder(long orderId) {
        OrderRecord rec = orderRepository.findById(orderId)
                .orElseThrow(() -> new ResourceNotFoundException("Order not found: " + orderId));
        List<OrderLineRecord> lines = orderRepository.findLinesByOrderIds(List.of(orderId))
                .getOrDefault(orderId, List.of());
        return toResponse(rec, lines);
    }

    @Transactional
    public OrderResponse createOrder(CreateOrderRequest request) {
        orderValidator.validateCreateOrder(request);

        Clinic clinic = clinicRepository.findById(request.clinicId())
                .orElseThrow(() -> new ResourceNotFoundException("Clinic not found: " + request.clinicId()));

        List<SkuLot> resolvedLots = new ArrayList<>(request.items().size());
        Map<String, Integer> controlledTotals = new LinkedHashMap<>();
        for (CreateOrderRequest.OrderLineRequest item : request.items()) {
            String code = item.lotCode().trim();
            SkuLot lot = lotRepository.findByLotCode(code)
                    .orElseThrow(() -> new ResourceNotFoundException("Lot not found: " + code));
            if (lot.availableQty() < item.quantity()) {
                throw new ConflictException(
                        "INSUFFICIENT_INVENTORY",
                        "Insufficient inventory for lot " + lot.lotCode()
                                + ": requested " + item.quantity() + ", available " + lot.availableQty()
                );
            }
            if (lot.isControlled()) {
                controlledTotals.merge(lot.scheduleClass(), item.quantity(), Integer::sum);
            }
            resolvedLots.add(lot);
        }

        quotaService.validateControlledQuotas(clinic, controlledTotals);

        long orderId = orderRepository.nextOrderId();
        String orderNumber = String.format("ORD-418832-%04d", orderId);
        Instant placedAt = Instant.now();

        BigDecimal totalAmount = BigDecimal.ZERO.setScale(2, RoundingMode.HALF_UP);
        List<OrderLineResponse> responseLines = new ArrayList<>(request.items().size());
        for (int i = 0; i < request.items().size(); i++) {
            CreateOrderRequest.OrderLineRequest item = request.items().get(i);
            SkuLot lot = resolvedLots.get(i);
            BigDecimal lineTotal = OrderValidator.lineTotal(lot.unitPrice(), item.quantity());
            totalAmount = totalAmount.add(lineTotal);
        }

        orderRepository.insertOrder(
                orderId,
                orderNumber,
                clinic.id(),
                "CONFIRMED",
                totalAmount,
                request.notes(),
                placedAt
        );

        for (int i = 0; i < request.items().size(); i++) {
            CreateOrderRequest.OrderLineRequest item = request.items().get(i);
            SkuLot lot = resolvedLots.get(i);
            int qty = item.quantity();
            BigDecimal lineTotal = OrderValidator.lineTotal(lot.unitPrice(), qty);
            lotRepository.updateAvailableQty(lot.id(), lot.availableQty() - qty);
            long lineId = orderRepository.insertOrderLine(orderId, lot.id(), qty, lot.unitPrice(), lineTotal);
            responseLines.add(new OrderLineResponse(
                    lineId,
                    lot.lotCode(),
                    lot.skuCode(),
                    lot.drugName(),
                    lot.scheduleClass(),
                    qty,
                    lot.unitPrice().setScale(2, RoundingMode.HALF_UP),
                    lineTotal
            ));
        }

        return new OrderResponse(
                orderId,
                orderNumber,
                clinic.id(),
                clinic.clinicCode(),
                "CONFIRMED",
                totalAmount,
                request.notes(),
                placedAt,
                responseLines
        );
    }

    private static OrderResponse toResponse(OrderRecord rec, List<OrderLineRecord> lines) {
        List<OrderLineResponse> items = lines.stream()
                .map(line -> new OrderLineResponse(
                        line.id(),
                        line.lotCode(),
                        line.skuCode(),
                        line.drugName(),
                        line.scheduleClass(),
                        line.quantity(),
                        line.unitPrice().setScale(2, RoundingMode.HALF_UP),
                        line.lineTotal().setScale(2, RoundingMode.HALF_UP)
                ))
                .toList();
        return new OrderResponse(
                rec.id(),
                rec.orderNumber(),
                rec.clinicId(),
                rec.clinicCode(),
                rec.status(),
                rec.totalAmount().setScale(2, RoundingMode.HALF_UP),
                rec.notes(),
                rec.placedAt(),
                items
        );
    }
}
