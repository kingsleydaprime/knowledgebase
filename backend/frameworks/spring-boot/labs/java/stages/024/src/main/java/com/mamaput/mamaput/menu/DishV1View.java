package com.mamaput.mamaput.menu;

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
        @Schema(description = "How many plates are cooked and not yet sold.", example = "40")
        int portionsLeft) {

    public static DishV1View of(Dish dish) {
        return new DishV1View(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft());
    }
}
