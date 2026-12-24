package com.mamaput.mamaput.menu;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

public record Money(
        @Min(1) @Max(10_000_000) int amount,
        @NotNull @Pattern(regexp = "NGN") String currency) {
}
