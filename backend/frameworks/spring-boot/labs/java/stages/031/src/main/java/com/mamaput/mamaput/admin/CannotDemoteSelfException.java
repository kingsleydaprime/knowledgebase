package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class CannotDemoteSelfException extends ApiException {

    public CannotDemoteSelfException() {
        super(ErrorKind.RULE_BROKEN, "cannot-demote-self",
                "You can't remove your own admin role. Ask another admin.");
    }
}
