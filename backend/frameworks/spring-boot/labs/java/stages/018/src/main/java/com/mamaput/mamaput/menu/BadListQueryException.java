package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadListQueryException extends ApiException {

    public BadListQueryException(String message) {
        super(ErrorKind.INVALID, "invalid-request", message);
    }
}
