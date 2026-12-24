package com.mamaput.mamaput.shared;

public class TooLargeException extends ApiException {

    public TooLargeException(String message) {
        super(ErrorKind.TOO_LARGE, "too-large", message);
    }
}
