package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotEnoughPortionsException extends ApiException {

    public NotEnoughPortionsException(String dishName, int quantity) {
        super(ErrorKind.RULE_BROKEN, "not-enough-portions",
                "There isn't enough " + dishName + " left for " + quantity + ".");
    }
}
