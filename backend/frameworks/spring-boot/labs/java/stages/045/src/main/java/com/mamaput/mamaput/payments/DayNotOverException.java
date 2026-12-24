package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DayNotOverException extends ApiException {

    public DayNotOverException() {
        super(ErrorKind.RULE_BROKEN, "day-not-over", "This day isn't over yet, so its books aren't complete.");
    }
}
