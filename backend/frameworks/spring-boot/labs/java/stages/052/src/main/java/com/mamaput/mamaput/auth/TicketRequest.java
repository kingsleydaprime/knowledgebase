package com.mamaput.mamaput.auth;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

/** Which stream do you want to open? */
public record TicketRequest(
        @NotNull(message = "path is required")
        @Pattern(regexp = "/kitchen/orders/stream|/orders/\\d{1,18}/(stream|chat)", message = "there's no such stream")
        String path) {
}
