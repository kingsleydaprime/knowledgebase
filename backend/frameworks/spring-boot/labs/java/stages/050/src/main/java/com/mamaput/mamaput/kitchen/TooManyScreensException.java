package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class TooManyScreensException extends ApiException {

    public TooManyScreensException() {
        super(ErrorKind.BUSY, "too-many-screens", "Too many screens are connected right now. Try again in a minute.");
    }
}
