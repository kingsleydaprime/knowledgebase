package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderCancelledException extends ApiException {

    public OrderCancelledException() {
        super(ErrorKind.CONFLICT, "order-cancelled", "This order was cancelled. Please order again.");
    }
}
