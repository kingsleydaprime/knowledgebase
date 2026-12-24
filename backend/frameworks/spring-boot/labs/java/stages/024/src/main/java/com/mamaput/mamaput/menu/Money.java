package com.mamaput.mamaput.menu;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

@Schema(description = "An amount of money.")
public record Money(
        @Schema(description = "In kobo. 150000 is ₦1,500.", example = "150000")
        @Min(1) @Max(10_000_000) int amount,
        @Schema(description = "Always NGN for now.", example = "NGN")
        @NotNull @Pattern(regexp = "NGN") String currency) {
}
