package com.mamaput.mamaput.auth;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Optional;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

@Component
@Order(5)
public class AuthenticateFilter extends OncePerRequestFilter {

    public static final String CURRENT_USER = "currentUser";
    public static final String AUTH_FAILURE = "authFailure";

    private final AccessTokens accessTokens;
    private final UsersRepository users;
    private final StreamTickets tickets;

    public AuthenticateFilter(AccessTokens accessTokens, UsersRepository users, StreamTickets tickets) {
        this.accessTokens = accessTokens;
        this.users = users;
        this.tickets = tickets;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return request.getServletPath().equals("/mcp");   // assistants bring other tokens: see AssistantFilter
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String header = request.getHeader("Authorization");
        if (header != null) {
            authenticate(request, header);
        } else if (request.getMethod().equals("GET") && request.getRequestURI().matches(".*/(stream|chat)")
                && request.getParameter("ticket") != null) {
            authenticateByTicket(request);
        }
        chain.doFilter(request, response);
    }

    private void authenticate(HttpServletRequest request, String header) {
        if (!header.startsWith("Bearer ") || header.length() == "Bearer ".length()) {
            request.setAttribute(AUTH_FAILURE, "bad-authorization-header");
            return;
        }
        try {
            AuthUser claims = accessTokens.verify(header.substring("Bearer ".length()));
            letIn(request, Optional.of(claims.id()), "invalid-token");
        } catch (InvalidTokenException ex) {
            request.setAttribute(AUTH_FAILURE, "invalid-token");
        }
    }

    private void authenticateByTicket(HttpServletRequest request) {
        letIn(request, tickets.take(request.getParameter("ticket"), request.getRequestURI()), "bad-ticket");
    }

    private void letIn(HttpServletRequest request, Optional<Long> userId, String otherwise) {
        Optional<User> row = userId.flatMap(users::findById);
        if (row.isEmpty()) {
            request.setAttribute(AUTH_FAILURE, otherwise);
            return;
        }
        // The role comes from the freshly read row, not from the token's claim.
        request.setAttribute(CURRENT_USER, new AuthUser(row.get().id(), row.get().role()));
    }
}
