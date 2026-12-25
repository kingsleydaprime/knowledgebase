package com.mamaput.mamaput.admin;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

@JsonIgnoreProperties(ignoreUnknown = true)
public record RoleChange(
        @NotNull @Pattern(regexp = "customer|staff|admin|rider",
                message = "role must be customer, staff, admin or rider") String role) {
}
