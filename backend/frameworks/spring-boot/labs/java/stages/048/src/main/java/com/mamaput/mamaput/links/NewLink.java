package com.mamaput.mamaput.links;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Future;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.OffsetDateTime;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewLink(
        @NotBlank @Size(max = 2000) String url,
        @Future OffsetDateTime expiresAt) {
}
