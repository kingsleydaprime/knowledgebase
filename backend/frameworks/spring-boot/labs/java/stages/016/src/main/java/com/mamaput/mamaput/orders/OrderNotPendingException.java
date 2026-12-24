package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderNotPendingException extends ApiException {

    public OrderNotPendingException() {
        super(ErrorKind.CONFLICT, "order-not-pending", "Only a pending order can be changed.");
    }
}
