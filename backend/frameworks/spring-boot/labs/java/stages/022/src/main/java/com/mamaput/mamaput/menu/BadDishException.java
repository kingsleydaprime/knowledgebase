package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadDishException extends ApiException {

    public BadDishException(String message) {
        super(ErrorKind.INVALID, "invalid-request", message);
    }
}
