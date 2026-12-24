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

    public AuthenticateFilter(AccessTokens accessTokens, UsersRepository users) {
        this.accessTokens = accessTokens;
        this.users = users;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String header = request.getHeader("Authorization");
        if (header != null) {
            authenticate(request, header);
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
            Optional<User> row = users.findById(claims.id());
            if (row.isEmpty()) {
                request.setAttribute(AUTH_FAILURE, "invalid-token");
                return;
            }
            // The role comes from the freshly read row, not from the token's claim.
            request.setAttribute(CURRENT_USER, new AuthUser(row.get().id(), row.get().role()));
        } catch (InvalidTokenException ex) {
            request.setAttribute(AUTH_FAILURE, "invalid-token");
        }
    }
}
