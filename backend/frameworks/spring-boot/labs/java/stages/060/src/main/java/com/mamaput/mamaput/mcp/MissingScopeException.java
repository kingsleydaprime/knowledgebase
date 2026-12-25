package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class MissingScopeException extends ApiException {

    public MissingScopeException(String scope) {
        super(ErrorKind.FORBIDDEN, "missing-scope", "You haven't allowed this assistant to do that: " + scope + ".");
    }
}
