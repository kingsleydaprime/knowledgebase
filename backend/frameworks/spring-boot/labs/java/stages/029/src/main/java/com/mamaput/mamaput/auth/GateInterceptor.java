package com.mamaput.mamaput.auth;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class GateInterceptor implements HandlerInterceptor {

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) {
        if (!(handler instanceof HandlerMethod method)) {
            return true;
        }
        Object failure = request.getAttribute(AuthenticateFilter.AUTH_FAILURE);
        if (failure != null) {
            throw failure.equals("bad-authorization-header")
                    ? new BadAuthorizationHeaderException()
                    : new InvalidTokenException();
        }
        if (method.getMethodAnnotation(RequiresLogin.class) != null
                && request.getAttribute(AuthenticateFilter.CURRENT_USER) == null) {
            throw new LoginRequiredException();
        }
        return true;
    }
}
