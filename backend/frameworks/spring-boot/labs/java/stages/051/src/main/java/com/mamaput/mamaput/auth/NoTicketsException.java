package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NoTicketsException extends ApiException {

    public NoTicketsException() {
        super(ErrorKind.BUSY, "no-tickets", "We can't open streams right now. Try again in a moment.");
    }
}
