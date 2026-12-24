package com.mamaput.mamaput.links;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadDestinationException extends ApiException {

    public BadDestinationException(String message) {
        super(ErrorKind.RULE_BROKEN, "bad-destination", message);
    }
}
