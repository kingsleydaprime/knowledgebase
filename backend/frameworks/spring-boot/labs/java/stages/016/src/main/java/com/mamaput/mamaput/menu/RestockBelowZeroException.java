package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class RestockBelowZeroException extends ApiException {

    public RestockBelowZeroException() {
        super(ErrorKind.RULE_BROKEN, "not-enough-portions",
                "That correction would take the pot below zero portions.");
    }
}
