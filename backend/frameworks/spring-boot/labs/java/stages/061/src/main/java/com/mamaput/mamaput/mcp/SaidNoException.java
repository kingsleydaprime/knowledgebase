package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class SaidNoException extends ApiException {

    public SaidNoException() {
        super(ErrorKind.CONFLICT, "said-no", "The person didn't say yes, so nothing was ordered. Don't ask them again by yourself.");
    }
}
