package com.mamaput.mamaput.menu;

public class DishNotFoundException extends RuntimeException {

    public DishNotFoundException(long dishId) {
        super("Dish not found");
    }
}
