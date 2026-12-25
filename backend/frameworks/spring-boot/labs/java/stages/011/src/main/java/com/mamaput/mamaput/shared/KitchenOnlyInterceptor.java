package com.mamaput.mamaput.shared;

import tools.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class KitchenOnlyInterceptor implements HandlerInterceptor {

    private final ObjectMapper objectMapper;

    public KitchenOnlyInterceptor(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {
        if ("GET".equals(request.getMethod()) || "HEAD".equals(request.getMethod())) {
            return true;
        }
        if ("jollof123".equals(request.getHeader("X-Staff-Key"))) {
            return true;
        }
        Object id = request.getAttribute("requestId");
        Problem body = new Problem(
                "https://mamaput.example/problems/kitchen-only",
                "Kitchen staff only",
                HttpStatus.UNAUTHORIZED.value(),
                "Only kitchen staff can change the menu.",
                "kitchen-only",
                id == null ? null : id.toString(),
                null);
        response.setStatus(HttpStatus.UNAUTHORIZED.value());
        response.setContentType("application/problem+json");
        objectMapper.writeValue(response.getOutputStream(), body);
        return false;
    }
}
