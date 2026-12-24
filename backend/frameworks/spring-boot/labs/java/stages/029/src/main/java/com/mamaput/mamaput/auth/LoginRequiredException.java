package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LoginRequiredException extends ApiException {

    public LoginRequiredException() {
        super(ErrorKind.UNAUTHENTICATED, "login-required", "Please log in first.");
    }
}
