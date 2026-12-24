package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PaymentNotSucceededException extends ApiException {

    public PaymentNotSucceededException() {
        super(ErrorKind.CONFLICT, "payment-not-succeeded", "No money came in with this payment, so none can go back.");
    }
}
