package com.mamaput.mamaput.shared;

import java.util.UUID;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.core.annotation.Order;
import org.springframework.core.env.Environment;
import org.springframework.core.env.Profiles;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(1)
public class LogRequestsFilter extends OncePerRequestFilter {

    private final boolean behindGateway;

    public LogRequestsFilter(Environment environment) {
        this.behindGateway = environment.acceptsProfiles(Profiles.of("behind-gateway"));
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        long started = System.nanoTime();
        String theirs = request.getHeader("X-Request-Id");   // the gateway's
        String requestId = behindGateway && theirs != null ? theirs : UUID.randomUUID().toString();
        request.setAttribute("requestId", requestId);
        response.setHeader("X-Request-Id", requestId);
        response.setHeader("X-Mama-Put", "open");
        try {
            chain.doFilter(request, response);
        } finally {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000;
            System.out.println(request.getMethod() + " " + request.getRequestURI()
                    + " -> " + response.getStatus() + " (" + elapsedMs + " ms)"
                    + " [" + requestId + "]");
        }
    }
}
