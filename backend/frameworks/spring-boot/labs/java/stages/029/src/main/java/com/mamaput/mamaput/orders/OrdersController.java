package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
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
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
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
    public ResponseEntity<Envelope<Order>> placeOrder(AuthUser currentUser, @Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(currentUser, input);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + order.id())
                .body(new Envelope<>(order, null));
    }

    @GetMapping("/{orderId}")
    public Envelope<Order> getOrder(@PathVariable long orderId) {
        return new Envelope<>(ordersService.getOrThrow(orderId), null);
    }

    @PatchMapping("/{orderId}/status")
    public Envelope<Order> changeStatus(@PathVariable long orderId, @Valid @RequestBody StatusChange input) {
        return new Envelope<>(ordersService.changeStatus(orderId, input.status()), null);
    }

    @PatchMapping("/{orderId}")
    public Envelope<Order> changeQuantity(@PathVariable long orderId,
                                          @Valid @RequestBody ChangeQuantity input) {
        return new Envelope<>(ordersService.changeQuantity(orderId, input.quantity()), null);
    }

    @GetMapping("/summary")
    public Envelope<KitchenSummary> summary() {
        return new Envelope<>(ordersService.summary(), null);
    }

    @Operation(summary = "List orders, oldest first")
    @GetMapping
    public Envelope<List<Order>> listOrders(
            @RequestParam(required = false)
            @Pattern(regexp = "pending|ready|collected",
                    message = "status must be pending, ready or collected") String status,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @Parameter(description = "The bookmark from meta.nextCursor. Leave it out for the first page.")
            @RequestParam(required = false) @Size(max = 200) String cursor) {
        ListOrdersQuery query = ListOrdersQuery.of(status, limit, cursor);
        CursorPage page = ordersService.listOldestFirst(query);
        Map<String, Object> meta = new LinkedHashMap<>();
        meta.put("limit", query.limit());
        meta.put("nextCursor", page.next() == null ? null : page.next().encode());
        return new Envelope<>(page.items(), meta);
    }
}
