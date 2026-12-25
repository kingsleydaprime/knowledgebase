package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class TooManyPlatesException extends ApiException {

    public TooManyPlatesException() {
        super(ErrorKind.RULE_BROKEN, "too-many-plates", "An assistant can order 1 to 5 plates.");
    }
}
