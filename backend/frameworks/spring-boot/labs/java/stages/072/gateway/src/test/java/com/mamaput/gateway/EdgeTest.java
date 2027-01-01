package com.mamaput.gateway;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import java.net.InetSocketAddress;
import org.junit.jupiter.api.Test;
import org.springframework.mock.http.server.reactive.MockServerHttpRequest;
import org.springframework.mock.web.server.MockServerWebExchange;
import reactor.core.publisher.Mono;

/** Who called? It depends on how many proxies of our own are in front of us. */
class EdgeTest {

    private static String caller(int proxiesInFront, String forwardedFor) {
        MockServerHttpRequest.BaseBuilder<?> request = MockServerHttpRequest.get("/menu").remoteAddress(new InetSocketAddress("10.0.0.9", 5000));
        if (forwardedFor != null) {
            request.header("X-Forwarded-For", forwardedFor);
        }
        String[] seen = new String[1];
        new Edge(proxiesInFront, "https://mamaput.example").filter(MockServerWebExchange.from(request), exchange -> {
            seen[0] = exchange.getRequest().getHeaders().getFirst("X-Forwarded-For");
            assertEquals(seen[0], exchange.getAttribute(Edge.CALLER));
            return Mono.empty();
        }).block();
        return seen[0];
    }

    private static String origin(String theirs, boolean chat) {
        MockServerHttpRequest.BaseBuilder<?> request = MockServerHttpRequest.get("/orders/1/chat").remoteAddress(new InetSocketAddress("10.0.0.9", 5000));
        if (theirs != null) {
            request.header("Origin", theirs);
        }
        if (chat) {
            request.header("Upgrade", "websocket");
        }
        String[] seen = new String[1];
        new Edge(0, "https://mamaput.example").filter(MockServerWebExchange.from(request), exchange -> {
            seen[0] = exchange.getRequest().getHeaders().getOrigin();
            return Mono.empty();
        }).block();
        return seen[0];
    }

    @Test
    void aPhoneAppHasNoPageSoWeSayOurs() {
        assertEquals("https://mamaput.example", origin(null, true));
        assertEquals("https://evil.example", origin("https://evil.example", true));   // the app decides about this one
        assertNull(origin(null, false));
    }

    @Test
    void onlyOurOwnProxiesAreBelieved() {
        assertEquals("10.0.0.9", caller(0, "1.2.3.4"));
        assertEquals("41.58.1.1", caller(1, "41.58.1.1"));
        assertEquals("41.58.1.1", caller(1, "1.2.3.4, 41.58.1.1"));   // the first one is what somebody made up
        assertEquals("41.58.1.1", caller(2, "1.2.3.4, 41.58.1.1, 10.0.0.8"));
        assertEquals("10.0.0.9", caller(1, null));
    }
}
