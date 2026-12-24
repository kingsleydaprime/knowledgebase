package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BusyTryAgainException extends ApiException {

    public BusyTryAgainException() {
        super(ErrorKind.CONFLICT, "busy-try-again", "Lots of orders right now. Please try again.");
    }
}
