package com.mamaput.mamaput.orders;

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
    public ResponseEntity<Order> placeOrder(@Valid @RequestBody PlaceOrder input) {
        Order order = ordersService.place(input);
        return ResponseEntity.status(201)
                .header("Location", "/orders/" + order.id())
                .body(order);
    }

    @GetMapping("/{orderId}")
    public Order getOrder(@PathVariable long orderId) {
        return ordersService.getOrThrow(orderId);
    }

    @PatchMapping("/{orderId}/status")
    public Order changeStatus(@PathVariable long orderId, @Valid @RequestBody StatusChange input) {
        return ordersService.changeStatus(orderId, input.status());
    }
}
