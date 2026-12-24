package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DayNotCheckedException extends ApiException {

    public DayNotCheckedException() {
        super(ErrorKind.NOT_FOUND, "day-not-checked", "Nobody has compared the books for this day yet.");
    }
}
