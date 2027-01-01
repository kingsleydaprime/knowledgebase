package com.mamaput.gateway;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.cloud.gateway.filter.GatewayFilter;
import org.springframework.cloud.gateway.filter.factory.AbstractGatewayFilterFactory;
import org.springframework.cloud.gateway.filter.ratelimit.RedisRateLimiter;
import org.springframework.context.annotation.Bean;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;

/** "Limit" in application.yml: so many requests for each address, and one more each second. All copies count together. */
@Component
public class LimitGatewayFilterFactory extends AbstractGatewayFilterFactory<Object> {

    private final RedisRateLimiter limiter;

    public LimitGatewayFilterFactory(RedisRateLimiter limiter) {
        this.limiter = limiter;
    }

    @Override
    public GatewayFilter apply(Object nothing) {
        return (exchange, chain) -> limiter.isAllowed("all", exchange.getAttribute(Edge.CALLER)).flatMap(answer -> {
            if (!answer.isAllowed()) {
                throw new ResponseStatusException(HttpStatus.TOO_MANY_REQUESTS, "too many requests, wait a little");
            }
            return chain.filter(exchange);
        });
    }

    @org.springframework.context.annotation.Configuration
    static class Numbers {

        @Bean
        RedisRateLimiter limiter(@Value("${gateway.requests-per-address}") int most) {
            return new RedisRateLimiter(1, most, 1);
        }
    }
}
