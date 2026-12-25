package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

/** A number as people write it in Nigeria, or with the country in front. An empty text takes the number away. */
@JsonIgnoreProperties(ignoreUnknown = true)
public record ChangeMe(
        @NotNull @Pattern(regexp = "|0[789][01][0-9]{8}|\\+[1-9][0-9]{7,14}",
                message = "must look like 08031234567 or +2348031234567") String phone) {

    /** The one way in which we save it: 08031234567 becomes +2348031234567. */
    String international() {
        return phone.startsWith("0") ? "+234" + phone.substring(1) : phone;
    }
}
