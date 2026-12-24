package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewDishV2(
        @NotBlank @Size(max = 80) String name,
        @NotNull @Valid Money price,
        @Min(0) @Max(500) int portionsLeft) {

    public NewDish toNewDish() {
        if (price.amount() % 100 != 0) {
            throw new BadDishException("Amount is in kobo; whole naira only for now");
        }
        return new NewDish(name, price.amount() / 100, portionsLeft);
    }
}
