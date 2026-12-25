package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.UsersRepository;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.UUID;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

/** Everybody in here comes from the same address, like the assistants of a big AI company. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "mama.put.requests-per-address=3")
@DirtiesContext(classMode = DirtiesContext.ClassMode.BEFORE_EACH_TEST_METHOD)   // all buckets are full again
class AssistantLimitsTest {

    private static final TestLogin LOGIN = new TestLogin();
    private static final HttpClient CLIENT = HttpClient.newHttpClient();

    @LocalServerPort
    int port;

    @Autowired
    TestUsers testUsers;

    @Autowired
    UsersRepository users;

    String bayo;
    String ada;

    @DynamicPropertySource
    static void ourLoginServer(DynamicPropertyRegistry properties) {
        properties.add("mama.put.login-server-keys", LOGIN::keysUrl);
    }

    @AfterAll
    static void stop() {
        CLIENT.close();
        LOGIN.server.stop(0);
    }

    @BeforeEach
    void twoPeople() {
        bayo = connected();
        ada = connected();
    }

    private String connected() {
        String login = "login-" + UUID.randomUUID();
        assertTrue(users.connectLogin(testUsers.add(Role.CUSTOMER).id(), login));
        return "Bearer " + LOGIN.token(login, "orders:read");
    }

    @Test
    void aPersonHas60RequestsAMinute() throws Exception {
        int before = 0;
        HttpResponse<String> answer = ask(bayo);
        while (answer.statusCode() != 429) {
            before++;
            assertTrue(before < 90, "nobody stopped it");   // while we ask, a few come back: one each second
            answer = ask(bayo);
        }
        assertTrue(before >= 60, "stopped after " + before);
        assertTrue(answer.body().contains("Your assistant is too fast."), answer.body());
        assertEquals("1", answer.headers().firstValue("Retry-After").orElseThrow());
        for (int i = 0; i < 5; i++) {   // once isn't enough: by now, one token may have come back
            assertTrue(ask(ada).statusCode() != 429);   // the same address, but somebody else
        }
    }

    @Test
    void aStrangerHasTheLimitOfTheAddress() throws Exception {
        assertTrue(ask(null).statusCode() != 429);
        assertEquals(401, ask("Bearer jollof").statusCode());
        assertEquals(403, ask("Bearer " + LOGIN.token("nobody-here", "orders:read")).statusCode());
        for (String stranger : new String[] {null, "Bearer jollof", "Basic jollof"}) {
            assertEquals(429, ask(stranger).statusCode());
        }
        assertTrue(ask(ada).statusCode() != 429);
    }

    /** An empty request is enough: the filter counts before anybody reads the body. */
    private HttpResponse<String> ask(String authorization) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://localhost:" + port + "/mcp"))
                .header("Content-Type", "application/json").POST(HttpRequest.BodyPublishers.ofString("{}"));
        if (authorization != null) {
            request.header("Authorization", authorization);
        }
        return CLIENT.send(request.build(), HttpResponse.BodyHandlers.ofString());
    }
}
