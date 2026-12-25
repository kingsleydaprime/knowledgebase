package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotARiderException extends ApiException {

    public NotARiderException(long userId) {
        super(ErrorKind.RULE_BROKEN, "not-a-rider", "User " + userId + " is not one of our riders.");
    }
}
