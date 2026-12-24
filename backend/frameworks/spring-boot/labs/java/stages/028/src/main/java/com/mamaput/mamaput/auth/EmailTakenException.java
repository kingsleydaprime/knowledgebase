package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class EmailTakenException extends ApiException {

    public EmailTakenException() {
        super(ErrorKind.CONFLICT, "email-taken",
                "An account with this email already exists. Try logging in.");
    }
}
