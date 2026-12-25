package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotConnectedException extends ApiException {

    public NotConnectedException() {
        super(ErrorKind.FORBIDDEN, "not-connected",
                "This login has no account at Mama Put yet. Log in on our website, and choose \"Connect an assistant\".");
    }
}
