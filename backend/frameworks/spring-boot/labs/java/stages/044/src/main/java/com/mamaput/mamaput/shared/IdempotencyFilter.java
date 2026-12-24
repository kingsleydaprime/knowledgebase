package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.shared.IdempotencyStore.Finished;
import com.mamaput.mamaput.shared.IdempotencyStore.OtherRequest;
import com.mamaput.mamaput.shared.IdempotencyStore.StillWorking;
import com.mamaput.mamaput.shared.IdempotencyStore.Yours;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.regex.Pattern;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;
import org.springframework.web.util.ContentCachingResponseWrapper;

@Component
@Order(7)
public class IdempotencyFilter extends OncePerRequestFilter {

    public static final String KEY = "Idempotency-Key";
    // The POSTs that must not happen twice: placing an order, paying for one, giving money back.
    private static final Pattern ROUTES = Pattern.compile("/orders|/orders/\\d+/payments|/payments/[^/]+/refunds");

    private final IdempotencyStore store;
    private final HandlerExceptionResolver errors;

    public IdempotencyFilter(IdempotencyStore store,
                             @Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.store = store;
        this.errors = errors;
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String key = request.getHeader(KEY);
        if (key == null || !request.getMethod().equals("POST") || !ROUTES.matcher(request.getRequestURI()).matches()
                || !(request instanceof SavedBodyRequest saved)
                || !(request.getAttribute(AuthenticateFilter.CURRENT_USER) instanceof AuthUser user)) {
            chain.doFilter(request, response);   // nothing to protect, or the controller will refuse it
            return;
        }
        switch (store.claim(user.id(), key, fingerprint(request, saved.body()))) {
            case Yours() -> doTheWork(user.id(), key, request, response, chain);
            case Finished answer -> sendAgain(answer, response);
            case StillWorking() -> {
                response.setHeader("Retry-After", "2");
                errors.resolveException(request, response, null, new IdempotencyException("request-in-progress",
                        ErrorKind.CONFLICT, "We're still working on this request. Try again in a moment."));
            }
            case OtherRequest() -> errors.resolveException(request, response, null,
                    new IdempotencyException("idempotency-key-reused", ErrorKind.RULE_BROKEN,
                            "This key belongs to a different request. Use a new key for a new action."));
        }
    }

    private void doTheWork(long userId, String key, HttpServletRequest request,
                           HttpServletResponse response, FilterChain chain) throws ServletException, IOException {
        ContentCachingResponseWrapper copy = new ContentCachingResponseWrapper(response);
        boolean finished = false;
        try {
            chain.doFilter(request, copy);
            if (copy.getStatus() < 400) {
                String body = new String(copy.getContentAsByteArray(), StandardCharsets.UTF_8);
                store.finish(userId, key, new Finished(copy.getStatus(), body, copy.getHeader("Location")));
                finished = true;
            }
        } finally {
            if (!finished) {
                store.release(userId, key);   // it didn't work out, so the same key may try again
            }
        }
        copy.copyBodyToResponse();
    }

    private static void sendAgain(Finished answer, HttpServletResponse response) throws IOException {
        response.setStatus(answer.status());
        response.setHeader("Idempotent-Replayed", "true");
        response.setContentType("application/json");
        if (answer.location() != null) {
            response.setHeader("Location", answer.location());
        }
        response.getOutputStream().write(answer.body().getBytes(StandardCharsets.UTF_8));
    }

    /** A short text that is different as soon as the route or one byte of the body is different. */
    private static String fingerprint(HttpServletRequest request, byte[] body) {
        try {
            MessageDigest sha256 = MessageDigest.getInstance("SHA-256");
            sha256.update((request.getMethod() + " " + request.getRequestURI() + "\n").getBytes(StandardCharsets.UTF_8));
            return HexFormat.of().formatHex(sha256.digest(body));
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException(ex);   // every Java has SHA-256
        }
    }
}
