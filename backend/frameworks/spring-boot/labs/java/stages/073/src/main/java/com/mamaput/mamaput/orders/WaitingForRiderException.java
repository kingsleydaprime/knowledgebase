package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class WaitingForRiderException extends ApiException {

    public WaitingForRiderException() {
        super(ErrorKind.CONFLICT, "waiting-for-rider", "This order waits for a rider. Don't cook it yet.");
    }
}
