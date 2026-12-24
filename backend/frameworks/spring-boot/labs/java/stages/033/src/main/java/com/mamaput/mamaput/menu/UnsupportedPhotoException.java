package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class UnsupportedPhotoException extends ApiException {

    public UnsupportedPhotoException() {
        super(ErrorKind.INVALID, "unsupported-photo", "The photo must be a JPEG, PNG or WebP image.");
    }
}
