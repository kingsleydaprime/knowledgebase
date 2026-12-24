package com.mamaput.mamaput.menu;

public record DishV1View(
        long id, String name, int priceNaira, boolean available, int portionsLeft) {

    public static DishV1View of(Dish dish) {
        return new DishV1View(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft());
    }
}
