package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DishNotFoundException extends ApiException {

    public DishNotFoundException(long dishId) {
        super(ErrorKind.NOT_FOUND, "dish-not-found", "Dish " + dishId + " was not found.");
    }
}
