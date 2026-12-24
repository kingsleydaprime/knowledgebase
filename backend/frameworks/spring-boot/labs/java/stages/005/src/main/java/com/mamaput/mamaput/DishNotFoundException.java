package com.mamaput.mamaput;

public class DishNotFoundException extends RuntimeException {

    public DishNotFoundException(long dishId) {
        super("Dish not found");
    }
}
