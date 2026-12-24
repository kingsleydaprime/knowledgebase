package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class RefundTooLargeException extends ApiException {

    public RefundTooLargeException(int leftKobo) {
        super(ErrorKind.RULE_BROKEN, "refund-too-large",
                "Only " + leftKobo + " kobo of this payment can still go back.");
    }
}
