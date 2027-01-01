package com.mamaput.mamaput.shared;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

@Component
@Profile("!behind-gateway")   // there, the gateway does this
@Order(4)
public class RateLimitFilter extends OncePerRequestFilter {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final int limit;
    private final TokenBuckets callers = new TokenBuckets();   // this limit protects this copy of the app
    private final HandlerExceptionResolver errors;

    public RateLimitFilter(@Value("${mama.put.requests-per-address}") int limit,
                           @Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.limit = limit;
        this.errors = errors;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        String path = request.getRequestURI();
        return path.startsWith("/webhooks/")   // all of Paystack's news comes from a few addresses
                || path.startsWith("/l/")      // and thousands of phones share one address of their network
                || path.equals("/mcp");        // here AssistantFilter counts: it knows who is there
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        TokenBucket.Take take = callers.take(request.getRemoteAddr(), limit, WINDOW);
        response.setHeader("RateLimit-Limit", String.valueOf(limit));
        response.setHeader("RateLimit-Remaining", String.valueOf(take.remaining()));
        if (take.allowed()) {
            chain.doFilter(request, response);
        } else {
            // Thrown from a filter, this would never reach ApiErrors. So we hand it over ourselves.
            errors.resolveException(request, response, null, new TooManyRequestsException(
                    "You're sending requests too quickly. Wait a little and try again.",
                    take.retryAfterSeconds()));
        }
    }
}
