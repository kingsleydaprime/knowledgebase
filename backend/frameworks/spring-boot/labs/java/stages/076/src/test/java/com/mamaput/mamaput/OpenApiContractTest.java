package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import com.mamaput.mamaput.auth.Role;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.web.servlet.MockMvc;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@SpringBootTest
@AutoConfigureMockMvc
class OpenApiContractTest {

    private static final Set<String> METHODS = Set.of("get", "post", "put", "patch", "delete");

    @Autowired
    MockMvc mockMvc;

    @Autowired
    ObjectMapper objectMapper;

    @Autowired
    TestUsers testUsers;

    @Test
    void documentMatchesTheRoutes() {
        JsonNode document = read("/v3/api-docs", null);

        int operations = 0;
        for (JsonNode path : document.path("paths")) {
            for (String name : path.propertyNames()) {
                if (METHODS.contains(name)) {
                    operations++;
                }
            }
        }
        assertEquals(70, operations);   // 9 menu x 3 mounts + 11 orders + 4 payments + 2 webhooks + 6 accounts + 1 for our keys + 7 admin + 3 streams + 1 for the plates + 4 assistants

        assertEquals(Set.of("id", "name", "priceNaira", "available", "portionsLeft", "photo"),
                fieldsOf(document, "DishV1View"));
        assertEquals(Set.of("id", "name", "price", "available", "portionsLeft", "photo"),
                fieldsOf(document, "DishV2View"));
        assertTrue(document.at("/paths/~1v1~1menu/get/deprecated").asBoolean());
        assertTrue(document.at("/paths/~1v2~1menu/get/deprecated").isMissingNode());
        assertEquals(Set.of("bearerAuth"),
                new TreeSet<>(document.at("/components/securitySchemes").propertyNames()));
    }

    @Test
    void answersHoldOnlyWhatTheDocsPromise() {
        JsonNode document = read("/v3/api-docs", null);
        String cook = testUsers.bearer(testUsers.add(Role.STAFF));
        Map.of("/v1/menu/1", "DishV1View", "/v2/menu/1", "DishV2View", "/auth/me", "MeView")
                .forEach((path, schema) -> {
                    Set<String> surprises = new TreeSet<>(read(path, cook).at("/data").propertyNames());
                    assertFalse(surprises.isEmpty(), path + " gave no data");
                    surprises.removeAll(fieldsOf(document, schema));
                    assertEquals(Set.of(), surprises, path + " sends fields that the docs don't mention");
                });
    }

    private JsonNode read(String path, String authorization) {
        try {
            var request = get(path);
            if (authorization != null) {
                request.header("Authorization", authorization);
            }
            return objectMapper.readTree(mockMvc.perform(request).andReturn().getResponse().getContentAsString());
        } catch (Exception ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static Set<String> fieldsOf(JsonNode document, String schema) {
        return new TreeSet<>(document.at("/components/schemas/" + schema + "/properties").propertyNames());
    }
}
