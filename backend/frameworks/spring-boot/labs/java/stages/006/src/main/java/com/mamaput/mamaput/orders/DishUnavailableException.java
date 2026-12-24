package com.mamaput.mamaput.orders;

public class DishUnavailableException extends RuntimeException {

    public DishUnavailableException() {
        super("Dish is finished");
    }
}
