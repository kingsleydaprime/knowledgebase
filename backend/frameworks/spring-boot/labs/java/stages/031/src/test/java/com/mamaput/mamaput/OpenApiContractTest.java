package com.mamaput.mamaput;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

import java.util.Set;
import java.util.TreeSet;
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

    @Test
    void documentMatchesTheRoutes() throws Exception {
        String json = mockMvc.perform(get("/v3/api-docs"))
                .andReturn().getResponse().getContentAsString();
        JsonNode document = objectMapper.readTree(json);

        int operations = 0;
        for (JsonNode path : document.path("paths")) {
            for (String name : path.propertyNames()) {
                if (METHODS.contains(name)) {
                    operations++;
                }
            }
        }
        assertEquals(36, operations);   // 8 menu x 3 mounts + 6 orders + 5 accounts + 1 admin

        assertEquals(Set.of("id", "name", "priceNaira", "available", "portionsLeft"),
                fieldsOf(document, "DishV1View"));
        assertEquals(Set.of("id", "name", "price", "available", "portionsLeft"),
                fieldsOf(document, "DishV2View"));
        assertTrue(document.at("/paths/~1v1~1menu/get/deprecated").asBoolean());
        assertTrue(document.at("/paths/~1v2~1menu/get/deprecated").isMissingNode());
    }

    private static Set<String> fieldsOf(JsonNode document, String schema) {
        return new TreeSet<>(document.at("/components/schemas/" + schema + "/properties").propertyNames());
    }
}
