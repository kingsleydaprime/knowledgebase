package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.auth.Role;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.springframework.web.context.request.RequestAttributes;
import org.springframework.web.context.request.RequestContextHolder;

/** An assistant that somebody connected: whose it is, what that person allowed it, and which app it is. */
public record Assistant(long userId, Set<String> scopes, String app) {

    static final String ATTRIBUTE = "assistant";

    /** The tools that need a login, and the scope for each. All other tools are for everybody. */
    static final Map<String, String> NEEDS = Map.of(
            "my_orders", "orders:read",
            "prepare_order", "orders:write",
            "place_order", "orders:write");

    boolean may(String tool) {
        return scopes.contains(NEEDS.get(tool));
    }

    /** Whoever connects an assistant: in here they're a customer, even Mama herself. */
    AuthUser person() {
        return new AuthUser(userId, Role.CUSTOMER);
    }

    /** The person behind this call. A tool that needs a login starts with this line. */
    static AuthUser personFor(String tool) {
        return connected().filter(assistant -> assistant.may(tool))
                .orElseThrow(LoginRequiredException::new).person();
    }

    /** The assistant that sent this request. Empty when it came without a login. */
    static Optional<Assistant> connected() {
        return Optional.ofNullable((Assistant) RequestContextHolder.currentRequestAttributes()
                .getAttribute(ATTRIBUTE, RequestAttributes.SCOPE_REQUEST));
    }
}
