package com.mamaput.mamaput.orders;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Positive;

@JsonIgnoreProperties(ignoreUnknown = true)
public record PlaceOrder(long dishId, @Positive int quantity) {
}
