package com.mamaput.mamaput.mcp;

import java.net.URI;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Where our MCP server lives, and which login server we trust. */
@Component
public class McpAddress {

    static final String WELL_KNOWN = "/.well-known/oauth-protected-resource";

    private final String url;
    private final String loginServer;

    public McpAddress(@Value("${mama.put.mcp-url}") String url,
                      @Value("${mama.put.login-server}") String loginServer) {
        this.url = url;
        this.loginServer = loginServer;
    }

    /** Our name in a token: a token for this address is a token for us. */
    public String url() {
        return url;
    }

    public String loginServer() {
        return loginServer;
    }

    /** Where an assistant reads how to log in. */
    public String metadataUrl() {
        return URI.create(url).resolve(WELL_KNOWN + "/mcp").toString();
    }
}
