package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PriceChangedException extends ApiException {

    public PriceChangedException() {
        super(ErrorKind.CONFLICT, "price-changed", "The price has changed since we told you.");
    }
}
