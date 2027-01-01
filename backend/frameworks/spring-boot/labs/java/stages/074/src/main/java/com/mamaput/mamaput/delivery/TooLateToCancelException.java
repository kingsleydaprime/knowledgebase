package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class TooLateToCancelException extends ApiException {

    public TooLateToCancelException() {
        super(ErrorKind.CONFLICT, "too-late-to-cancel", "We can only cancel while we're looking for a rider. Please call Mama.");
    }
}
