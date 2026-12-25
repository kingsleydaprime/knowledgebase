package com.mamaput.mamaput.graphql;

import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Positive;

public record PlaceOrderInput(
        long dishId,
        @Positive int quantity,
        @Pattern(regexp = "[A-Za-z0-9_-]{8,128}", message = "must be 8 to 128 letters, digits, - or _")
        String idempotencyKey) {
}
