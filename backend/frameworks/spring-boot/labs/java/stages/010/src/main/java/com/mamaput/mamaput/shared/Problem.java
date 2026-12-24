package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.util.List;

@JsonInclude(JsonInclude.Include.NON_NULL)
public record Problem(String type, String title, int status, String detail, String code,
                      String requestId, List<InputIssue> errors) {

    public Problem(String type, String title, int status, String detail, String code) {
        this(type, title, status, detail, code, null, null);
    }
}
