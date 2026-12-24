package com.mamaput.mamaput.shared;

public class UnsupportedVersionException extends ApiException {

    public UnsupportedVersionException(String asked) {
        super(ErrorKind.INVALID, "unsupported-version",
                "API version " + asked + " is not supported. Use one of: 1, 2.");
    }
}
