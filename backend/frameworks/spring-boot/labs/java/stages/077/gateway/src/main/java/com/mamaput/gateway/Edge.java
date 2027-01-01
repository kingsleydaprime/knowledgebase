package com.mamaput.gateway;

import java.util.List;
import java.util.Locale;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.event.Level;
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

    private static final Logger LOG = LoggerFactory.getLogger(Edge.class);

    static final String CALLER = "caller";

    private final int proxiesInFront;
    private final String website;

    public Edge(@Value("${gateway.proxies-in-front}") int proxiesInFront, @Value("${gateway.website}") String website) {
        this.proxiesInFront = proxiesInFront;
        this.website = website;
    }

    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        long started = System.nanoTime();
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
            write(id, exchange, (System.nanoTime() - started) / 1_000_000);
            return Mono.empty();
        });
        return chain.filter(exchange.mutate().request(request).build());
    }

    /** One line for each request, also for those that never reach a program. Here, a thread works on many requests, so we say the number ourselves. */
    private static void write(String id, ServerWebExchange exchange, long ms) {
        int status = exchange.getResponse().getStatusCode() == null ? 200 : exchange.getResponse().getStatusCode().value();
        String method = exchange.getRequest().getMethod().name();
        String path = exchange.getRequest().getPath().value();
        LOG.atLevel(status >= 500 ? Level.ERROR : Level.INFO).addKeyValue("requestId", id).addKeyValue("method", method)
                .addKeyValue("path", path).addKeyValue("status", status).addKeyValue("ms", ms)
                .log("{} {} -> {} ({} ms)", method, path, status, ms);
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
