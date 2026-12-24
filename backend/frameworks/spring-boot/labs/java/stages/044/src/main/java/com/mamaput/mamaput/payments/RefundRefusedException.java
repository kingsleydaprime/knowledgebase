package com.mamaput.mamaput.payments;

/** The payment company said no. That's an answer, so we know that no money moved. */
public class RefundRefusedException extends RuntimeException {

    public RefundRefusedException(String message) {
        super(message);
    }
}
