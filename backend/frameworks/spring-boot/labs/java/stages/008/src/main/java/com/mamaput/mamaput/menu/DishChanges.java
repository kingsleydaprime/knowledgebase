package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record DishChanges(
        @Size(max = 80) String name,
        @Positive Integer priceNaira,
        Boolean available) {
}
