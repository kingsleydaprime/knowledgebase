package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.annotation.JsonInclude;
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
        @Schema(description = "How many plates are cooked and not yet sold. Only kitchen staff see it.", example = "40")
        @JsonInclude(JsonInclude.Include.NON_NULL)
        Integer portionsLeft,
        @Schema(description = "Where to load the photo from. Left out if there's none.", example = "/photos/3f1c0a52-7a0e-4d0b-9a57-0f6d2b1c8e11.jpg")
        @JsonInclude(JsonInclude.Include.NON_NULL)
        String photo) {

    public static DishV2View of(Dish dish, boolean forKitchen) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), forKitchen ? dish.portionsLeft() : null,
                dish.photo() == null ? null : "/photos/" + dish.photo());
    }
}
