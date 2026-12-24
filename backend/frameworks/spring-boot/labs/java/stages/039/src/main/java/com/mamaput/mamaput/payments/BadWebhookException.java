package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadWebhookException extends ApiException {

    public BadWebhookException() {
        super(ErrorKind.INVALID, "bad-webhook", "We don't understand this webhook.");
    }
}
