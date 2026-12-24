package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderAlreadyPaidException extends ApiException {

    public OrderAlreadyPaidException() {
        super(ErrorKind.CONFLICT, "order-already-paid", "This order is already paid.");
    }
}
