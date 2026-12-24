package com.mamaput.mamaput.orders;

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

@RestController
@RequestMapping("/orders")
public class OrdersController {

    private final OrdersService ordersService;

    public OrdersController(OrdersService ordersService) {
        this.ordersService = ordersService;
    }

    @PostMapping
    public ResponseEntity<Envelope<Order>> placeOrder(@Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(input);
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
}
