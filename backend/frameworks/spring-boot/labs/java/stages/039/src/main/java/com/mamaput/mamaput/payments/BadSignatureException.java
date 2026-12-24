package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadSignatureException extends ApiException {

    public BadSignatureException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-signature", "The signature is missing or wrong.");
    }
}
