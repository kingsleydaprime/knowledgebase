package com.mamaput.mamaput.shared;

public class IdempotencyException extends ApiException {

    public IdempotencyException(String code, ErrorKind kind, String message) {
        super(kind, code, message);
    }
}
