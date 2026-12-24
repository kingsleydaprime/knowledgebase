package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class InvalidRefreshTokenException extends ApiException {

    // code is "invalid-refresh-token" or "refresh-token-reused" — the one exception
    // here whose code varies by construction, because rotation's two refusals must
    // stay distinguishable to the client.
    public InvalidRefreshTokenException(String code) {
        super(ErrorKind.UNAUTHENTICATED, code, "Please log in again.");
    }
}
