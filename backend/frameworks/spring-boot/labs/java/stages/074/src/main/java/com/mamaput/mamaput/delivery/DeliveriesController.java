package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Orders")
@RestController
public class DeliveriesController {

    public record DeliveryWish(@NotNull(message = "address is required")
                               @Size(min = 5, max = 200, message = "address must have 5 to 200 letters") String address) {
    }

    /** Not the booking number: that's between us and Okada Riders. */
    public record DeliveryView(long orderId, String address, State state) {
        static DeliveryView of(Delivery delivery) {
            return new DeliveryView(delivery.orderId(), delivery.address(), delivery.state());
        }
    }

    private final DeliveriesService service;

    public DeliveriesController(DeliveriesService service) {
        this.service = service;
    }

    @Operation(summary = "Bring this order to me. Only before it's paid.")
    @PutMapping("/orders/{orderId}/delivery")
    @RequiresLogin
    public Envelope<DeliveryView> want(AuthUser currentUser, @PathVariable long orderId, @Valid @RequestBody DeliveryWish wish) {
        return new Envelope<>(DeliveryView.of(service.want(currentUser, orderId, wish.address())), null);
    }

    @Operation(summary = "I don't want it any more. Only while we're looking for a rider.")
    @PostMapping("/orders/{orderId}/cancel")
    @RequiresLogin
    public Envelope<DeliveryView> cancel(AuthUser currentUser, @PathVariable long orderId) {
        return new Envelope<>(DeliveryView.of(service.cancel(currentUser, orderId)), null);
    }

    @Operation(summary = "Everything that happened to this delivery. For the phone call: where's my food?")
    @GetMapping("/orders/{orderId}/delivery/diary")
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public Envelope<List<String>> diary(@PathVariable long orderId) {
        return new Envelope<>(service.diary(orderId), null);
    }

    @GetMapping("/orders/{orderId}/delivery")
    @RequiresLogin
    public Envelope<DeliveryView> where(AuthUser currentUser, @PathVariable long orderId) {
        return new Envelope<>(DeliveryView.of(service.get(currentUser, orderId)), null);
    }
}
