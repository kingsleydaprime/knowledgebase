package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class InvalidTokenException extends ApiException {

    public InvalidTokenException() {
        super(ErrorKind.UNAUTHENTICATED, "invalid-token",
                "Your login has expired or is not valid. Please refresh or log in again.");
    }
}
