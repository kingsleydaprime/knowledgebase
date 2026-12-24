package com.mamaput.mamaput.orders;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Pattern;

@JsonIgnoreProperties(ignoreUnknown = true)
public record StatusChange(
        @Pattern(regexp = "pending|ready|collected",
                message = "status must be pending, ready or collected") String status) {
}
