package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderNotFoundException extends ApiException {

    public OrderNotFoundException(long orderId) {
        super(ErrorKind.NOT_FOUND, "order-not-found", "Order " + orderId + " was not found.");
    }
}
