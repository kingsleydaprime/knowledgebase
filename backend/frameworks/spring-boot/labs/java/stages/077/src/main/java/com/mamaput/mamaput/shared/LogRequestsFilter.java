package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.AuthenticateFilter;
import java.util.UUID;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.slf4j.event.Level;
import org.springframework.core.annotation.Order;
import org.springframework.core.env.Environment;
import org.springframework.core.env.Profiles;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(1)
public class LogRequestsFilter extends OncePerRequestFilter {

    private static final Logger LOG = LoggerFactory.getLogger(LogRequestsFilter.class);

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
        String requestId = behindGateway && Trail.checked(theirs) != null ? theirs : UUID.randomUUID().toString();
        request.setAttribute("requestId", requestId);
        response.setHeader("X-Request-Id", requestId);
        response.setHeader("X-Mama-Put", "open");
        try (var step = Trail.follow(requestId)) {
            chain.doFilter(request, response);
        } finally {
            try (var step = Trail.follow(requestId)) {
                write(request, response.getStatus(), (System.nanoTime() - started) / 1_000_000);
            }
        }
    }

    /** One line for each request. Without the part after the question mark: a ticket or an email may be in there. */
    private static void write(HttpServletRequest request, int status, long ms) {
        Level level = status >= 500 ? Level.ERROR : Level.INFO;   // a 404 is no trouble of ours
        var line = LOG.atLevel(level).addKeyValue("method", request.getMethod()).addKeyValue("path", request.getRequestURI())
                .addKeyValue("status", status).addKeyValue("ms", ms);
        if (request.getAttribute(AuthenticateFilter.CURRENT_USER) instanceof AuthUser user) {
            line = line.addKeyValue("userId", user.id());
        }
        line.log("{} {} -> {} ({} ms)", request.getMethod(), request.getRequestURI(), status, ms);
    }
}
