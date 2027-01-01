package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.RequiresPermission;
import java.util.EnumMap;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

@SpringBootTest
class RouteAuditTest {

    private static final Set<String> NEEDS_LOGIN = Set.of(
            "GET /auth/me", "PATCH /auth/me",
            "GET /orders", "POST /orders", "GET /orders/{orderId}", "PATCH /orders/{orderId}",
            "POST /orders/{orderId}/payments", "GET /payments/{reference}",
            "PUT /orders/{orderId}/delivery", "GET /orders/{orderId}/delivery", "POST /orders/{orderId}/cancel",
            "POST /stream-tickets", "GET /orders/{orderId}/stream",
            "POST /auth/me/assistant", "DELETE /auth/me/assistant", "GET /auth/me/assistant/calls");

    private static final Set<String> CHANGES_THE_MENU = Set.of(
            "POST /menu", "POST /menu/restock", "POST /menu/{dishId}/restock",
            "POST /menu/{dishId}/photo",
            "PATCH /menu/{dishId}", "DELETE /menu/{dishId}",
            "POST /v1/menu", "POST /v1/menu/restock", "POST /v1/menu/{dishId}/restock",
            "POST /v1/menu/{dishId}/photo",
            "PATCH /v1/menu/{dishId}", "DELETE /v1/menu/{dishId}",
            "POST /v2/menu", "POST /v2/menu/restock", "POST /v2/menu/{dishId}/restock",
            "POST /v2/menu/{dishId}/photo",
            "PATCH /v2/menu/{dishId}", "DELETE /v2/menu/{dishId}");

    @Autowired
    RequestMappingHandlerMapping routes;

    @Test
    void everyRouteIsAccountedFor() {
        Set<String> all = new TreeSet<>();
        Set<String> login = new TreeSet<>();
        Map<Action, Set<String>> permissions = new EnumMap<>(Action.class);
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
                    RequiresPermission permission = handler.getMethodAnnotation(RequiresPermission.class);
                    if (permission != null) {
                        permissions.computeIfAbsent(permission.value(), action -> new TreeSet<>())
                                .add(method + " " + path);
                    }
                }
            }
        });

        assertEquals(NEEDS_LOGIN, login);
        assertEquals(Map.of(
                Action.MENU_WRITE, CHANGES_THE_MENU,
                Action.ORDER_LIST_ALL, Set.of("GET /orders/summary", "GET /orders/{orderId}/delivery/diary", "GET /kitchen/orders/stream", "GET /kitchen/plates"),
                Action.ORDER_UPDATE_STATUS, Set.of("PATCH /orders/{orderId}/status", "POST /orders/{orderId}/rider"),
                Action.JOBS_READ, Set.of("GET /admin/queues", "GET /admin/schedules", "GET /admin/board/mistakes",
                        "GET /admin/reconciliations/{day}"),
                Action.JOBS_RUN, Set.of("POST /admin/reconciliations/{day}", "POST /admin/board/rebuild"),
                Action.PAYMENTS_REFUND, Set.of("GET /payments/{reference}/refunds", "POST /payments/{reference}/refunds"),
                Action.LINKS_WRITE, Set.of("GET /links", "POST /links", "POST /links/{code}/disable"),
                Action.USER_CHANGE_ROLE, Set.of("PATCH /admin/users/{userId}/role")), permissions);
        assertEquals(70, all.size(), () -> "The routes are now " + all);
    }
}
