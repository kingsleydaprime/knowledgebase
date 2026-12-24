package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadQuantityException extends ApiException {

    public BadQuantityException() {
        super(ErrorKind.RULE_BROKEN, "bad-quantity", "Quantity must be between 1 and 20");
    }
}
