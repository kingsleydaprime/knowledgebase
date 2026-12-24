package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotAllowedException extends ApiException {

    public NotAllowedException() {
        super(ErrorKind.FORBIDDEN, "not-allowed", "You don't have permission to do this.");
    }
}
