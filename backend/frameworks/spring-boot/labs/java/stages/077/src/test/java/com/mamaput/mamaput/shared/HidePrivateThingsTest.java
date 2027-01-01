package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.boot.json.JsonWriter;

class HidePrivateThingsTest {

    /** A line like Spring Boot writes it: a message, a name of its own, and an exception. */
    @Test
    void nothingPrivateGetsOut() {
        Map<String, Object> line = Map.of("message", "Ada logged in: ada@test.example, password=jollof123",
                "header", "Bearer eyJhbGciOi.eyJzdWIiOi.c2lnbmF0dXJl", "customer", "+2348031234567",
                "stack_trace", "IllegalStateException: {\"refreshToken\":\"r-77-secret-value\"}\n\tat Somewhere", "orderId", 42);
        String written = JsonWriter.<Map<String, Object>>of(members -> {
            line.keySet().forEach(name -> members.add(name, map -> map.get(name)));
            new HidePrivateThings().customize((JsonWriter.Members) members);
        }).writeToString(line);
        for (String secret : List.of("ada@test.example", "jollof123", "eyJhbGci", "c2lnbmF0dXJl", "8031234567", "r-77")) {
            assertFalse(written.contains(secret), secret + " is in " + written);
        }
        assertTrue(written.contains("\"orderId\":42") && written.contains("at Somewhere"), written);
    }

    @Test
    void whatWeNeedStays() {
        for (String fine : List.of("order 42 is paid", "GET /v2/orders/42 -> 200 (3 ms)", "book-rider 42:1: done",
                "Paystack refused refund 23 of mp-b036121b-6a5c-4d1d-947a-eb2e9dd8f71e", "2026-12-31T12:40:03.512Z")) {
            assertEquals(fine, HidePrivateThings.hide(fine));
        }
    }
}
