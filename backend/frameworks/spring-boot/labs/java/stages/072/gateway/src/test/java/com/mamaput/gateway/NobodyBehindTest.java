package com.mamaput.gateway;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpResponse.BodyHandlers;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"APP_URL=http://localhost:1", "NOTIFICATIONS_URL=http://localhost:1", "LIMITS_REDIS_URL=redis://localhost:1"})
class NobodyBehindTest {

    @LocalServerPort
    int port;

    @Test
    void aProgramThatIsAwayGivesA503AndNotA500() throws Exception {
        HttpResponse<String> answer = get("/menu");
        assertEquals(503, answer.statusCode());
        assertEquals("application/problem+json", answer.headers().firstValue("Content-Type").orElse(""));
        assertTrue(answer.headers().firstValue("Retry-After").isPresent());
    }

    /** Without the keys we don't know who it is. That's our problem, so it's not a 401, and nobody gets in. */
    @Test
    void withoutTheKeysNobodyGetsIn() throws Exception {
        assertEquals(503, get("/notifications/messages", "Authorization", GatewayTest.token("staff", GatewayTest.claims())).statusCode());
    }

    private HttpResponse<String> get(String path, String... headers) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + path));
        if (headers.length > 0) {
            request.headers(headers);
        }
        return HttpClient.newHttpClient().send(request.build(), BodyHandlers.ofString());
    }
}
