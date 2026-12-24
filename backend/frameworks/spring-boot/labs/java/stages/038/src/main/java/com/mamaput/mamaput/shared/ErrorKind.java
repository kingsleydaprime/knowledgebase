package com.mamaput.mamaput.shared;

public enum ErrorKind {
    INVALID(400),
    UNAUTHENTICATED(401),
    FORBIDDEN(403),
    NOT_FOUND(404),
    CONFLICT(409),
    TOO_LARGE(413),
    RULE_BROKEN(422),
    TOO_MANY_REQUESTS(429),
    BAD_GATEWAY(502),
    BUSY(503);

    private final int status;

    ErrorKind(int status) {
        this.status = status;
    }

    public int status() {
        return status;
    }
}
