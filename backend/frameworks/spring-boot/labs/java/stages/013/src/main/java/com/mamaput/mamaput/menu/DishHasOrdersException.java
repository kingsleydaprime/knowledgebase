package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DishHasOrdersException extends ApiException {

    public DishHasOrdersException() {
        super(ErrorKind.CONFLICT, "dish-has-orders",
                "This dish has orders, so it cannot be deleted. Mark it unavailable instead.");
    }
}
