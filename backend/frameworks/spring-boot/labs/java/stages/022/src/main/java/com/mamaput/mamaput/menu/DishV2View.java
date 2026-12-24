package com.mamaput.mamaput.menu;

public record DishV2View(
        long id, String name, Money price, boolean available, int portionsLeft) {

    public static DishV2View of(Dish dish) {
        return new DishV2View(dish.id(), dish.name(),
                new Money(dish.priceNaira() * 100, "NGN"),
                dish.available(), dish.portionsLeft());
    }
}
