package com.mamaput.mamaput.auth;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class GateInterceptor implements HandlerInterceptor {

    private final Policy policy;

    public GateInterceptor(Policy policy) {
        this.policy = policy;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) {
        Object failure = request.getAttribute(AuthenticateFilter.AUTH_FAILURE);
        if (failure != null) {
            throw switch ((String) failure) {
                case "bad-authorization-header" -> new BadAuthorizationHeaderException();
                case "bad-ticket" -> new BadTicketException();
                default -> new InvalidTokenException();
            };
        }
        if (!(handler instanceof HandlerMethod method)) {
            return true;   // GraphQL, for example: it has no method of ours, so its fields check for themselves
        }
        AuthUser currentUser = (AuthUser) request.getAttribute(AuthenticateFilter.CURRENT_USER);
        RequiresPermission permission = method.getMethodAnnotation(RequiresPermission.class);
        if (currentUser == null && (permission != null || method.hasMethodAnnotation(RequiresLogin.class))) {
            throw new LoginRequiredException();
        }
        if (permission != null && !policy.can(currentUser, permission.value())) {
            throw new NotAllowedException();
        }
        return true;
    }
}
