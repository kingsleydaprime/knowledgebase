package com.mamaput.mamaput.shared;

public abstract class ApiException extends RuntimeException {

    private final ErrorKind kind;
    private final String code;

    protected ApiException(ErrorKind kind, String code, String message) {
        super(message);
        this.kind = kind;
        this.code = code;
    }

    public ErrorKind kind() {
        return kind;
    }

    public String code() {
        return code;
    }
}
