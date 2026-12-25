package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Orders")
@RestController
public class RidersController {

    private final RidersService riders;

    public RidersController(RidersService riders) {
        this.riders = riders;
    }

    @Operation(summary = "Send a rider with this order, or another one than before")
    @PostMapping("/orders/{orderId}/rider")
    @RequiresPermission(Action.ORDER_UPDATE_STATUS)
    public Envelope<Order> assign(AuthUser currentUser, @PathVariable long orderId,
                                  @Valid @RequestBody NewRider input) {
        return new Envelope<>(riders.assign(currentUser, orderId, input.riderId()), null);
    }
}
