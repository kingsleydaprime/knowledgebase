package com.mamaput.mamaput.chat;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/** Everything that a phone may say. "type" says which kind it is. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "type")
@JsonSubTypes({
        @JsonSubTypes.Type(value = FromPhone.Send.class, name = "send"),
        @JsonSubTypes.Type(value = FromPhone.Typing.class, name = "typing")})
public sealed interface FromPhone {

    record Send(@NotNull @Pattern(regexp = "[A-Za-z0-9-]{1,64}") String clientId,
                @NotBlank @Size(max = 1000) @Pattern(regexp = "[^\\x00]*") String text) implements FromPhone {
    }

    record Typing() implements FromPhone {
    }
}
