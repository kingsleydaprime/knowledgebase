package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class QuoteGoneException extends ApiException {

    public QuoteGoneException() {
        super(ErrorKind.NOT_FOUND, "quote-gone", "We don't have this quote. It may be older than 5 minutes.");
    }
}
