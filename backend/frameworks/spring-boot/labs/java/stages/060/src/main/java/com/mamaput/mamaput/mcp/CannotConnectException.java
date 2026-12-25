package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class CannotConnectException extends ApiException {

    public CannotConnectException() {
        super(ErrorKind.RULE_BROKEN, "cannot-connect",
                "This login can't be connected to your account. Start again, or ask Mama Put for help.");
    }
}
