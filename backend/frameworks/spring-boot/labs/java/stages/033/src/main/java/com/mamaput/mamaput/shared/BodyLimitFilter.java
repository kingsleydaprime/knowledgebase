package com.mamaput.mamaput.shared;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

/** Reads the body once, up to a limit, and keeps it, so that everybody after us can read it again. */
@Component
@Order(6)
public class BodyLimitFilter extends OncePerRequestFilter {

    static final int MOST_BYTES = 100 * 1024;

    private final HandlerExceptionResolver errors;

    public BodyLimitFilter(@Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.errors = errors;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String type = request.getContentType();
        if (type != null && type.toLowerCase().startsWith("multipart/")) {
            chain.doFilter(request, response);   // files have their own limit
            return;
        }
        byte[] body = request.getInputStream().readNBytes(MOST_BYTES + 1);
        if (body.length > MOST_BYTES) {
            errors.resolveException(request, response, null,
                    new TooLargeException("The request body can be at most 100 KB."));
        } else {
            chain.doFilter(new SavedBodyRequest(request, body), response);
        }
    }
}
