package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NoDeliveryException extends ApiException {

    public NoDeliveryException(long orderId) {
        super(ErrorKind.NOT_FOUND, "no-delivery", "Order " + orderId + " is one that you collect yourself.");
    }
}
