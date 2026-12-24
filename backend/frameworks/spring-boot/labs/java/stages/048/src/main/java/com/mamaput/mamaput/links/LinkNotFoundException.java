package com.mamaput.mamaput.links;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LinkNotFoundException extends ApiException {

    public LinkNotFoundException(String code) {
        super(ErrorKind.NOT_FOUND, "link-not-found", "There's no short link " + code + ".");
    }
}
