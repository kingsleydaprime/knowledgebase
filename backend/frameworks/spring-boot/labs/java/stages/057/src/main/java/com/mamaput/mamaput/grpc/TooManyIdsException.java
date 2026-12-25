package com.mamaput.mamaput.grpc;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class TooManyIdsException extends ApiException {

    public TooManyIdsException() {
        super(ErrorKind.INVALID, "too-many-ids", "At most " + MenuGrpc.MOST + " ids in one call.");
    }
}
