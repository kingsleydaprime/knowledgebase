package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LoginBusyException extends ApiException {

    public LoginBusyException() {
        super(ErrorKind.BUSY, "login-busy", "Many people are logging in right now. Please try again.");
    }
}
