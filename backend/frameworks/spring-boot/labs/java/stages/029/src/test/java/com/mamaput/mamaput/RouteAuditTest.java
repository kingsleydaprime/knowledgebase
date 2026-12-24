package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.auth.RequiresLogin;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

@SpringBootTest
class RouteAuditTest {

    private static final Set<String> NEEDS_LOGIN = Set.of(
            "GET /auth/me",
            "POST /orders");

    @Autowired
    RequestMappingHandlerMapping routes;

    @Test
    void everyRouteIsAccountedFor() {
        Set<String> all = new TreeSet<>();
        Set<String> login = new TreeSet<>();
        routes.getHandlerMethods().forEach((route, handler) -> {
            if (!handler.getBeanType().getName().startsWith("com.mamaput.")) {
                return;   // the docs pages and Spring's own error page
            }
            for (var method : route.getMethodsCondition().getMethods()) {
                for (String path : route.getPatternValues()) {
                    all.add(method + " " + path);
                    if (handler.hasMethodAnnotation(RequiresLogin.class)) {
                        login.add(method + " " + path);
                    }
                }
            }
        });

        assertEquals(NEEDS_LOGIN, login);
        assertEquals(35, all.size(), () -> "The routes are now " + all);
    }
}
