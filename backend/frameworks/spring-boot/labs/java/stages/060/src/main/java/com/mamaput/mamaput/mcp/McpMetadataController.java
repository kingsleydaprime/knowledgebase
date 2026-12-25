package com.mamaput.mamaput.mcp;

import com.fasterxml.jackson.annotation.JsonProperty;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Tells an assistant where people log in. The names are not ours: they're from a standard, RFC 9728. */
@Tag(name = "Assistants")
@RestController
public class McpMetadataController {

    public record Metadata(String resource,
                           @JsonProperty("authorization_servers") List<String> authorizationServers,
                           @JsonProperty("scopes_supported") List<String> scopesSupported,
                           @JsonProperty("bearer_methods_supported") List<String> bearerMethodsSupported) {
    }

    private final McpAddress address;

    public McpMetadataController(McpAddress address) {
        this.address = address;
    }

    @GetMapping(McpAddress.WELL_KNOWN + "/mcp")
    public Metadata metadata() {
        return new Metadata(address.url(), List.of(address.loginServer()),
                Assistant.NEEDS.values().stream().distinct().sorted().toList(), List.of("header"));
    }
}
