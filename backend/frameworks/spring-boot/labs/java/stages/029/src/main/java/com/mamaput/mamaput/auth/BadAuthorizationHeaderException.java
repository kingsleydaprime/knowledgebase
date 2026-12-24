package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadAuthorizationHeaderException extends ApiException {

    public BadAuthorizationHeaderException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-authorization-header",
                "Send the header as: Authorization: Bearer <token>");
    }
}
