package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonInclude;
import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A dish as the v1 API shows it.")
public record DishV1View(
        @Schema(description = "Dish id. Always present, even under field selection.", example = "1")
        long id,
        @Schema(description = "What the customer sees on the menu.", example = "Jollof rice")
        String name,
        @Schema(description = "Price of one plate, in whole naira.", example = "1500")
        int priceNaira,
        @Schema(description = "Whether Mama is selling this dish now.", example = "true")
        boolean available,
        @Schema(description = "How many plates are cooked and not yet sold. Only kitchen staff see it.", example = "40")
        @JsonInclude(JsonInclude.Include.NON_NULL)
        Integer portionsLeft) {

    public static DishV1View of(Dish dish, boolean forKitchen) {
        return new DishV1View(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), forKitchen ? dish.portionsLeft() : null);
    }
}
