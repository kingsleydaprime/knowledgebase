package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadTicketException extends ApiException {

    public BadTicketException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-ticket", "This ticket is used, too old or for something else. Ask for a new one.");
    }
}
