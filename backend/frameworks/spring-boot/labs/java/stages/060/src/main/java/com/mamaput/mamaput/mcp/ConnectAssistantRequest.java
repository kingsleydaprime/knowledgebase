package com.mamaput.mamaput.mcp;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record ConnectAssistantRequest(@NotBlank @Size(max = 5000) String token) {
}
