package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadCursorException extends ApiException {

    public BadCursorException() {
        super(ErrorKind.INVALID, "bad-cursor",
                "The cursor is not valid. Start again from the first page.");
    }
}
