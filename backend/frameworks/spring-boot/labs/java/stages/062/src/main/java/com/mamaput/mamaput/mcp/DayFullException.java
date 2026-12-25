package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class DayFullException extends ApiException {

    public DayFullException() {
        super(ErrorKind.RULE_BROKEN, "day-full",
                "In one day, assistants can place 5 orders for this person, for ₦20,000 in all.");
    }
}
