package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DishUnavailableException extends ApiException {

    public DishUnavailableException() {
        super(ErrorKind.RULE_BROKEN, "dish-unavailable", "Dish is finished");
    }
}
