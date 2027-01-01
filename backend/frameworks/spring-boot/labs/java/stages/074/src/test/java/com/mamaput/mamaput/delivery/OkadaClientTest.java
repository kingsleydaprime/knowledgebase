package com.mamaput.mamaput.delivery;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class OkadaClientTest {

    private final List<String> seen = new ArrayList<>();
    private HttpServer server;
    private OkadaClient client;
    private int status = 200;
    private String answer = "{\"bookingId\": \"ok-1\", \"price\": 700}";

    @BeforeEach
    void start() throws Exception {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/", call -> {
            seen.add(call.getRequestMethod() + " " + call.getRequestURI() + " " + call.getRequestHeaders().getFirst("Authorization")
                    + " " + call.getRequestHeaders().getFirst("Idempotency-Key"));
            call.getRequestBody().readAllBytes();
            byte[] bytes = answer.getBytes(StandardCharsets.UTF_8);
            call.getResponseHeaders().set("Content-Type", "application/json");
            call.sendResponseHeaders(status, bytes.length);
            call.getResponseBody().write(bytes);
            call.close();
        });
        server.start();
        client = new OkadaClient("http://127.0.0.1:" + server.getAddress().getPort(), "key");
    }

    @AfterEach
    void stop() {
        server.stop(0);
    }

    @Test
    void books() {
        assertEquals("ok-1", client.book("42:1", "3 Akoka Road"));
        assertEquals(List.of("POST /bookings Bearer key 42:1"), seen);
    }

    @Test
    void cancelsAndDoesNotMindIfItIsGoneAlready() {
        client.cancel("ok-1");
        status = 404;
        client.cancel("ok-1");
        assertEquals("DELETE /bookings/ok-1 Bearer key null", seen.getLast());
        status = 500;
        assertThrows(RuntimeException.class, () -> client.cancel("ok-1"));   // we don't know, so once more
    }

    /** All of these are exceptions, so the job tries again. */
    @Test
    void whateverGoesWrongIsAnException() {
        answer = "{}";
        assertThrows(IllegalStateException.class, () -> client.book("42:1", "3 Akoka Road"));
        status = 500;
        assertThrows(RuntimeException.class, () -> client.book("42:1", "3 Akoka Road"));
        assertThrows(IllegalStateException.class, () -> new OkadaClient("http://localhost:1", " "));
    }
}
