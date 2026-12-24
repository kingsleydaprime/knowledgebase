package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class PaymentNotFoundException extends ApiException {

    public PaymentNotFoundException() {
        super(ErrorKind.NOT_FOUND, "payment-not-found", "We don't know this payment.");
    }
}
