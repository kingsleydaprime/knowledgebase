package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.request;

import com.mamaput.mamaput.auth.Role;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.HttpMethod;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.web.servlet.mvc.method.annotation.RequestMappingHandlerMapping;

@SpringBootTest
@AutoConfigureMockMvc
class PermissionsTableTest {

    /** Who gets past the gate? "in" means that the answer is neither 401 nor 403. */
    private static final String TABLE = """
            route                              | nobody | customer | staff | admin
            GET    /v2/menu                    | in     | in       | in    | in
            GET    /v2/menu/specials           | in     | in       | in    | in
            GET    /v2/menu/{dishId}           | in     | in       | in    | in
            POST   /v2/menu                    | 401    | 403      | in    | in
            POST   /v2/menu/restock            | 401    | 403      | in    | in
            POST   /v2/menu/{dishId}/restock   | 401    | 403      | in    | in
            POST   /v2/menu/{dishId}/photo     | 401    | 403      | in    | in
            PATCH  /v2/menu/{dishId}           | 401    | 403      | in    | in
            DELETE /v2/menu/{dishId}           | 401    | 403      | in    | in
            GET    /l/{code}                   | in     | in       | in    | in
            GET    /links                      | 401    | 403      | in    | in
            POST   /links                      | 401    | 403      | in    | in
            POST   /links/{code}/disable       | 401    | 403      | in    | in
            GET    /orders                     | 401    | in       | in    | in
            POST   /orders                     | 401    | in       | in    | in
            GET    /orders/{orderId}           | 401    | in       | in    | in
            PATCH  /orders/{orderId}           | 401    | in       | in    | in
            POST   /orders/{orderId}/payments  | 401    | in       | in    | in
            GET    /payments/{reference}       | 401    | in       | in    | in
            GET    /payments/{reference}/refunds | 401  | 403      | in    | in
            POST   /payments/{reference}/refunds | 401  | 403      | in    | in
            POST   /webhooks/paystack          | 401    | 401      | 401   | 401
            POST   /webhooks/okada             | 401    | 401      | 401   | 401
            PUT    /orders/{orderId}/delivery  | 401    | in       | in    | in
            GET    /orders/{orderId}/delivery  | 401    | in       | in    | in
            POST   /orders/{orderId}/cancel    | 401    | in       | in    | in
            GET    /orders/{orderId}/delivery/diary | 401 | 403    | in    | in
            GET    /orders/summary             | 401    | 403      | in    | in
            GET    /kitchen/orders/stream      | 401    | 403      | in    | in
            GET    /kitchen/plates             | 401    | 403      | in    | in
            GET    /admin/board/mistakes       | 401    | 403      | in    | in
            POST   /admin/board/rebuild        | 401    | 403      | in    | in
            GET    /orders/{orderId}/stream    | 401    | in       | in    | in
            POST   /stream-tickets             | 401    | in       | in    | in
            PATCH  /orders/{orderId}/status    | 401    | 403      | in    | in
            POST   /orders/{orderId}/rider     | 401    | 403      | in    | in
            POST   /auth/signup                | in     | in       | in    | in
            POST   /auth/login                 | in     | in       | in    | in
            POST   /auth/refresh               | in     | in       | in    | in
            POST   /auth/logout                | in     | in       | in    | in
            GET    /auth/me                    | 401    | in       | in    | in
            PATCH  /auth/me                    | 401    | in       | in    | in
            POST   /auth/me/assistant          | 401    | in       | in    | in
            DELETE /auth/me/assistant          | 401    | in       | in    | in
            GET    /auth/me/assistant/calls    | 401    | in       | in    | in
            GET    /.well-known/oauth-protected-resource/mcp | in | in  | in    | in
            GET    /.well-known/jwks.json      | in     | in       | in    | in
            PATCH  /admin/users/{userId}/role  | 401    | 403      | 403   | in
            GET    /admin/queues               | 401    | 403      | in    | in
            GET    /admin/schedules            | 401    | 403      | in    | in
            GET    /admin/reconciliations/{day} | 401   | 403      | in    | in
            POST   /admin/reconciliations/{day} | 401   | 403      | in    | in
            """;

    @Autowired
    MockMvc mockMvc;

    @Autowired
    TestUsers testUsers;

    @Autowired
    RequestMappingHandlerMapping routes;

    @ParameterizedTest(name = "{0}")
    @CsvSource(delimiter = '|', useHeadersInDisplayName = true, textBlock = TABLE)
    void theGateFollowsTheTable(String route, String nobody, String customer, String staff, String admin)
            throws Exception {
        assertEquals(List.of(nobody, customer, staff, admin),
                List.of(knock(route, null), knock(route, Role.CUSTOMER),
                        knock(route, Role.STAFF), knock(route, Role.ADMIN)));
    }

    /** Sends an empty request. Whoever gets in is refused later, so nothing really changes. */
    private String knock(String route, Role role) throws Exception {
        String[] parts = route.split(" +");
        var request = request(HttpMethod.valueOf(parts[0]), parts[1].replaceAll("\\{.*?}", "999999"))
                .contentType(parts[1].endsWith("/photo") ? "multipart/form-data" : "application/json")
                .content("{}");
        if (role != null) {
            request.header("Authorization", testUsers.bearer(testUsers.add(role)));
        }
        int status = mockMvc.perform(request).andReturn().getResponse().getStatus();
        return status == 401 || status == 403 ? String.valueOf(status) : "in";
    }

    @Test
    void everyRouteHasARow() {
        Set<String> rows = new TreeSet<>();
        TABLE.lines().skip(1).forEach(line -> rows.add(line.split("\\|")[0].trim().replaceAll(" +", " ")));
        Set<String> ours = new TreeSet<>();
        routes.getHandlerMethods().forEach((route, handler) -> {
            if (handler.getBeanType().getName().startsWith("com.mamaput.")) {
                for (var method : route.getMethodsCondition().getMethods()) {
                    route.getPatternValues().forEach(path -> ours.add(method + " " + path));
                }
            }
        });
        // The two older menus have the same marks as /v2. RouteAuditTest checks that.
        ours.removeIf(route -> route.contains(" /menu") || route.contains(" /v1/menu"));
        assertEquals(ours, rows);
    }
}
