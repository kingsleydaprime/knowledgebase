package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewDish(
        @NotBlank @Size(max = 80) String name,
        @Min(1) @Max(100_000) int priceNaira,
        @Min(0) @Max(500) int portionsLeft) {

    public NewDish {
        if (name != null) {
            name = name.trim();
        }
    }
}
