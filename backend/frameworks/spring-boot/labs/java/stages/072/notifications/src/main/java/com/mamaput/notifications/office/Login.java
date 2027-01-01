package com.mamaput.notifications.office;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.security.oauth2.jwt.BadJwtException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.web.servlet.HandlerInterceptor;
import org.springframework.web.servlet.HandlerMapping;

/** Our own lock, even if the gateway has looked already. What isn't named here is only for Mama's helpers. */
class Login implements HandlerInterceptor {

    static final String CUSTOMER = "customer";

    private static final Logger LOG = LoggerFactory.getLogger(Login.class);

    private final JwtDecoder decoder;

    Login(JwtDecoder decoder) {
        this.decoder = decoder;
    }

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws IOException {
        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith("Bearer ")) {
            return refuse(response, 401);
        }
        try {
            Jwt token = decoder.decode(header.substring(7));
            boolean staff = List.of("staff", "admin").contains(String.valueOf(token.getClaimAsString("role")));
            if (!staff && !"/preferences".equals(request.getAttribute(HandlerMapping.BEST_MATCHING_PATTERN_ATTRIBUTE))) {
                return refuse(response, 403);
            }
            request.setAttribute(CUSTOMER, Long.valueOf(token.getSubject()));
            return true;
        } catch (BadJwtException | NumberFormatException ex) {
            return refuse(response, 401);
        } catch (JwtException ex) {
            LOG.warn("can't get the app's keys: {}", ex.getMessage());
            return refuse(response, 503);
        }
    }

    private static boolean refuse(HttpServletResponse response, int status) {
        response.setStatus(status);
        return false;
    }
}
