package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class KitchenFullException extends ApiException {

    public KitchenFullException() {
        super(ErrorKind.RULE_BROKEN, "kitchen-full", "The kitchen is full right now. Try again in a few minutes.");
    }
}
