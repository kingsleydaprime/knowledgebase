package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class UserNotFoundException extends ApiException {

    public UserNotFoundException(long userId) {
        super(ErrorKind.NOT_FOUND, "user-not-found", "User " + userId + " was not found.");
    }
}
