package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.util.Locale;

@JsonIgnoreProperties(ignoreUnknown = true)
public record SignupRequest(
        @NotBlank @Email @Size(max = 254) String email,
        @NotBlank @Size(max = 80) String name,
        @NotBlank @Size(min = 10, max = 128) String password) {

    public SignupRequest {
        email = email == null ? null : email.trim().toLowerCase(Locale.ROOT);
        name = name == null ? null : name.trim();
    }
}
