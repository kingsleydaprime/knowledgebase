package com.mamaput.mamaput.payments;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

public record RefundRequest(@NotNull @Positive Integer amountKobo) {
}
