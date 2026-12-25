package com.mamaput.mamaput.orders;

import jakarta.validation.constraints.NotNull;

/** Who brings this order? */
public record NewRider(@NotNull(message = "riderId is required") Long riderId) {
}
