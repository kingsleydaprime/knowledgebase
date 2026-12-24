package com.mamaput.mamaput.menu;

import io.swagger.v3.oas.annotations.media.Schema;

@Schema(description = "A dish as the v2 API shows it.")
public record DishV2View(
        @Schema(description = "Dish id. Always present, even under field selection.", example = "1")
        long id,
        @Schema(description = "What the customer sees on the menu.", example = "Jollof rice")
        String name,
        Money price,
        @Schema(description = "Whether Mama is selling this dish now.", example = "true")
        boolean available,
        @Schema(description = "How many plates are cooked and not yet sold.", example = "40")
        int portionsLeft) {

    public static DishV2View of(Dish dish) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), dish.portionsLeft());
    }
}
