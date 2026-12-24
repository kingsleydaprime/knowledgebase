package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class WrongEmailOrPasswordException extends ApiException {

    public WrongEmailOrPasswordException() {
        super(ErrorKind.UNAUTHENTICATED, "wrong-email-or-password",
                "The email or password is wrong.");
    }
}
