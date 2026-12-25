package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LoginServerDownException extends ApiException {

    public LoginServerDownException(Throwable cause) {
        super(ErrorKind.BUSY, "login-server-down", "We can't check logins right now. Please try again in a minute.");
        initCause(cause);
    }
}
