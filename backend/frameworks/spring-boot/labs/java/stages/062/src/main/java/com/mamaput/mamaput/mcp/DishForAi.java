package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.menu.Dish;
import java.util.Locale;

/** What an AI needs to know about a dish. The price is written the way people read it. */
public record DishForAi(long id, String name, String price, boolean available) {

    static DishForAi of(Dish dish) {
        return new DishForAi(dish.id(), PlainText.of(dish.name()),
                String.format(Locale.ROOT, "₦%,d", dish.priceNaira()),
                dish.available() && dish.portionsLeft() > 0);
    }
}
