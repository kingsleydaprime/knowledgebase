package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadRestockException extends ApiException {

    public BadRestockException() {
        super(ErrorKind.INVALID, "invalid-request", "A restock must add or take away at least one plate.");
    }
}
