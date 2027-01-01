package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.validation.annotation.Validated;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.List;
import jakarta.validation.constraints.Size;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Pattern;
import org.springframework.web.bind.annotation.RequestParam;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.IdempotencyFilter;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Orders")
@RestController
@RequestMapping("/orders")
@Validated
public class OrdersController {

    private final OrdersService ordersService;

    public OrdersController(OrdersService ordersService) {
        this.ordersService = ordersService;
    }

    @PostMapping
    @RequiresLogin
    public ResponseEntity<Envelope<Order>> placeOrder(AuthUser currentUser,
            @Parameter(description = "A new random value for each order. Send the same one again when you retry.")
            @RequestHeader(IdempotencyFilter.KEY)
            @Pattern(regexp = "[A-Za-z0-9_-]{8,128}",
                    message = "Idempotency-Key must be 8 to 128 letters, digits, - or _") String idempotencyKey,
            @Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(currentUser, input, idempotencyKey);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + order.id())
                .body(new Envelope<>(order, null));
    }

    @GetMapping("/{orderId}")
    @RequiresLogin
    public Envelope<Order> getOrder(AuthUser currentUser, @PathVariable long orderId) {
        return new Envelope<>(ordersService.get(currentUser, orderId), null);
    }

    @PatchMapping("/{orderId}/status")
    @RequiresPermission(Action.ORDER_UPDATE_STATUS)
    public Envelope<Order> changeStatus(AuthUser currentUser, @PathVariable long orderId,
                                        @Valid @RequestBody StatusChange input) {
        return new Envelope<>(ordersService.changeStatus(currentUser, orderId, input.status()), null);
    }

    @PatchMapping("/{orderId}")
    @RequiresLogin
    public Envelope<Order> changeQuantity(AuthUser currentUser, @PathVariable long orderId,
                                          @Valid @RequestBody ChangeQuantity input) {
        return new Envelope<>(ordersService.changeQuantity(currentUser, orderId, input.quantity()), null);
    }

    @GetMapping("/summary")
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public Envelope<KitchenSummary> summary(AuthUser currentUser) {
        return new Envelope<>(ordersService.summary(currentUser), null);
    }

    @Operation(summary = "List orders, oldest first")
    @GetMapping
    @RequiresLogin
    public Envelope<List<Order>> listOrders(AuthUser currentUser,
            @RequestParam(required = false)
            @Pattern(regexp = "awaiting_rider|pending|ready|collected|cancelled",
                    message = "status must be awaiting_rider, pending, ready, collected or cancelled") String status,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @Parameter(description = "The bookmark from meta.nextCursor. Leave it out for the first page.")
            @RequestParam(required = false) @Size(max = 200) String cursor) {
        ListOrdersQuery query = ListOrdersQuery.of(status, limit, cursor);
        CursorPage page = ordersService.listOldestFirst(currentUser, query);
        Map<String, Object> meta = new LinkedHashMap<>();
        meta.put("limit", query.limit());
        meta.put("nextCursor", page.next() == null ? null : page.next().encode());
        return new Envelope<>(page.items(), meta);
    }
}
