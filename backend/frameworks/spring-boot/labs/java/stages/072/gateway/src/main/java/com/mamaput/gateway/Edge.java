package com.mamaput.gateway;

import java.util.List;
import java.util.Locale;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.cloud.gateway.filter.GatewayFilterChain;
import org.springframework.cloud.gateway.filter.GlobalFilter;
import org.springframework.core.Ordered;
import org.springframework.http.HttpHeaders;
import org.springframework.http.server.reactive.ServerHttpRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;

/** What we do with each request, whoever it's for: a number, clean headers, and the caller's address. */
@Component
public class Edge implements GlobalFilter, Ordered {

    static final String CALLER = "caller";

    private final int proxiesInFront;
    private final String website;

    public Edge(@Value("${gateway.proxies-in-front}") int proxiesInFront, @Value("${gateway.website}") String website) {
        this.proxiesInFront = proxiesInFront;
        this.website = website;
    }

    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        String id = UUID.randomUUID().toString();
        String caller = callerOf(exchange.getRequest());
        String scheme = schemeOf(exchange.getRequest());
        ServerHttpRequest request = exchange.getRequest().mutate().headers(headers -> {
            List.copyOf(headers.headerNames()).stream().filter(Edge::isOnlyOurs).forEach(headers::remove);
            headers.set("X-Request-Id", id);
            headers.set("X-Forwarded-For", caller);
            headers.set("X-Forwarded-Proto", scheme);
            // A browser always says from which page it comes. A phone app doesn't, and then Netty would make something up.
            if ("websocket".equalsIgnoreCase(headers.getUpgrade()) && headers.getOrigin() == null) {
                headers.setOrigin(website);
            }
        }).build();
        exchange.getAttributes().put(CALLER, caller);
        exchange.getResponse().getHeaders().set("X-Request-Id", id);
        exchange.getResponse().beforeCommit(() -> {
            HttpHeaders headers = exchange.getResponse().getHeaders();
            headers.set("X-Request-Id", id);   // the app says the same number, and one is enough
            headers.set("X-Content-Type-Options", "nosniff");
            headers.set("X-Frame-Options", "DENY");
            headers.set("Referrer-Policy", "no-referrer");
            return Mono.empty();
        });
        return chain.filter(exchange.mutate().request(request).build());
    }

    /** Headers with which somebody could play one of our programs. */
    private static boolean isOnlyOurs(String name) {
        String small = name.toLowerCase(Locale.ROOT);
        return small.startsWith("x-forwarded-") || small.startsWith("x-mama-put-")
                || List.of("forwarded", "x-real-ip", "x-request-id").contains(small);
    }

    /** Each proxy adds the address that it sees, at the end. So we count from the end, and believe only our own proxies. */
    private String callerOf(ServerHttpRequest request) {
        List<String> seen = request.getHeaders().getValuesAsList("X-Forwarded-For");
        return proxiesInFront == 0 || seen.size() < proxiesInFront
                ? request.getRemoteAddress().getAddress().getHostAddress()
                : seen.get(seen.size() - proxiesInFront);
    }

    private String schemeOf(ServerHttpRequest request) {
        String theirs = request.getHeaders().getFirst("X-Forwarded-Proto");
        return proxiesInFront > 0 && "https".equals(theirs) ? "https" : "http";
    }

    @Override
    public int getOrder() {
        return Ordered.HIGHEST_PRECEDENCE;
    }
}
