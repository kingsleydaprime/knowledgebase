package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class OrderNotPaidException extends ApiException {

    public OrderNotPaidException() {
        super(ErrorKind.RULE_BROKEN, "order-not-paid", "This order hasn't been paid for yet.");
    }
}
