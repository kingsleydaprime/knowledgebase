package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.BadAuthorizationHeaderException;
import com.mamaput.mamaput.auth.InvalidTokenException;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.shared.ApiErrors;
import com.mamaput.mamaput.shared.ApiException;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Set;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.annotation.Order;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

/** The login for /mcp, and only for /mcp. AuthenticateFilter does all other addresses. */
@Component
@Order(5)
public class AssistantFilter extends OncePerRequestFilter {

    private final LoginServer loginServer;
    private final UsersRepository users;
    private final McpAddress address;
    private final AssistantLimits limits;
    private final HandlerExceptionResolver errors;

    public AssistantFilter(LoginServer loginServer, UsersRepository users, McpAddress address,
                           AssistantLimits limits,
                           @Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.loginServer = loginServer;
        this.users = users;
        this.address = address;
        this.limits = limits;
        this.errors = errors;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return !request.getServletPath().equals("/mcp");
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String tool = "tools/call".equals(request.getHeader("Mcp-Method")) ? request.getHeader("Mcp-Name") : null;
        String scope = tool == null ? null : Assistant.NEEDS.get(tool);
        try {
            String header = request.getHeader("Authorization");
            if (header != null) {
                Assistant assistant = whoSent(header, request.getRemoteAddr());
                limits.countRequest(assistant.userId());
                if (scope != null && !assistant.may(tool)) {
                    throw new MissingScopeException(scope);
                }
                request.setAttribute(Assistant.ATTRIBUTE, assistant);
            } else {
                limits.countStranger(request.getRemoteAddr());
                if (scope != null) {
                    throw new LoginRequiredException();
                }
            }
        } catch (ApiException ex) {
            switch (ex) {
                case LoginRequiredException e -> tellHowToLogIn(request, null, scope);
                case InvalidTokenException e -> tellHowToLogIn(request, "invalid_token", scope);
                case MissingScopeException e -> tellHowToLogIn(request, "insufficient_scope", scope);
                default -> { }   // a new login wouldn't help
            }
            errors.resolveException(request, response, null, ex);
            return;
        }
        chain.doFilter(request, response);
    }

    private Assistant whoSent(String header, String address) {
        try {
            if (!header.startsWith("Bearer ")) {
                throw new BadAuthorizationHeaderException();
            }
            Jwt token = loginServer.check(header.substring("Bearer ".length()));
            long userId = users.findIdByLogin(token.getSubject()).orElseThrow(NotConnectedException::new);
            return new Assistant(userId, Set.copyOf(LoginServer.scopesOf(token)), LoginServer.appOf(token));
        } catch (ApiException ex) {
            limits.countStranger(address);   // we don't know this one, whatever it says
            throw ex;
        }
    }

    /**
     * ApiErrors puts this into the header WWW-Authenticate. The assistant reads it,
     * and then it knows where to send the person, and what to ask for.
     */
    private void tellHowToLogIn(HttpServletRequest request, String error, String scope) {
        request.setAttribute(ApiErrors.HOW_TO_LOG_IN, "Bearer resource_metadata=\"" + address.metadataUrl() + "\""
                + (error == null ? "" : ", error=\"" + error + "\"")
                + (scope == null ? "" : ", scope=\"" + scope + "\""));
    }
}
