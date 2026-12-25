package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Base64;
import java.util.Set;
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

/** Bayo's assistant comes with a token, and we look at the bare HTTP answers. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@DirtiesContext(classMode = DirtiesContext.ClassMode.BEFORE_CLASS)
class AssistantTest {

    static final TestLogin LOGIN = new TestLogin();
    static final String METADATA = "http://localhost:8080/.well-known/oauth-protected-resource/mcp";

    @LocalServerPort
    int port;

    @Autowired
    TestUsers testUsers;

    @Autowired
    UsersRepository users;

    @Autowired
    OrdersService orders;

    AuthUser bayo;
    String bayosLogin;   // his name at the login server

    @DynamicPropertySource
    static void ourLoginServer(DynamicPropertyRegistry properties) {
        properties.add("mama.put.login-server-keys", LOGIN::keysUrl);
    }

    @AfterAll
    static void stop() {
        LOGIN.server.stop(0);
    }

    @BeforeEach
    void bayoIsConnected() {
        bayo = testUsers.add(Role.CUSTOMER);
        bayosLogin = "login-" + UUID.randomUUID();
        assertTrue(users.connectLogin(bayo.id(), bayosLogin));
    }

    @Test
    void withoutALoginTheMenuIsOpenAndTheOrdersAreNot() {
        assertEquals(200, call("get_dish", null).statusCode());
        HttpResponse<String> refused = call("my_orders", null);
        assertEquals(401, refused.statusCode());
        assertEquals("Bearer resource_metadata=\"" + METADATA + "\", scope=\"orders:read\"", howToLogIn(refused));
        String metadata = send(request("/.well-known/oauth-protected-resource/mcp").GET()).body();
        assertEquals("""
                {"resource":"http://localhost:8080/mcp","authorization_servers":["http://localhost:9092"],\
                "scopes_supported":["orders:read","orders:write"],"bearer_methods_supported":["header"]}""", metadata);
    }

    @Test
    void aBadTokenOpensNothing() {
        for (String token : new String[] {"jollof", testUsers.bearer(bayo).substring(7),   // Mama Put's own token
                LOGIN.token(bayosLogin, "orders:read", claims -> claims.audience("https://jollof-news.example"))}) {
            for (String tool : new String[] {"my_orders", "get_dish"}) {
                HttpResponse<String> refused = call(tool, token);
                assertEquals(401, refused.statusCode());
                assertTrue(howToLogIn(refused).contains("error=\"invalid_token\""));
            }
        }
    }

    @Test
    void anAssistantMayOnlyDoWhatThePersonAllowed() {
        String onlyTheMenu = LOGIN.token(bayosLogin, "something:else");
        assertEquals(200, call("get_dish", onlyTheMenu).statusCode());
        HttpResponse<String> refused = call("my_orders", onlyTheMenu);
        assertEquals(403, refused.statusCode());
        assertTrue(howToLogIn(refused).endsWith("error=\"insufficient_scope\", scope=\"orders:read\""));
    }

    @Test
    void aLoginWithoutAnAccountHere() {
        HttpResponse<String> refused = call("my_orders", LOGIN.token("somebody", "orders:read"));
        assertEquals(403, refused.statusCode());
        assertTrue(refused.body().contains("\"code\":\"not-connected\""));
        assertTrue(refused.headers().firstValue("WWW-Authenticate").isEmpty());   // or it would log in again and again
    }

    @Test
    void theAssistantSeesItsPersonsOrdersOnly() {
        AuthUser ada = testUsers.add(Role.CUSTOMER);
        long adas = orders.place(ada, new PlaceOrder(1, 1), "ada-" + bayosLogin).id();
        long first = orders.place(bayo, new PlaceOrder(1, 1), "one-" + bayosLogin).id();
        long second = orders.place(bayo, new PlaceOrder(1, 2), "two-" + bayosLogin).id();

        String answer = call("my_orders", LOGIN.token(bayosLogin, "orders:read")).body().replace("\\", "");
        assertTrue(answer.contains("{\"orders\":[{\"id\":" + second + ",\"dish\":\"Jollof rice\",\"plates\":2,"), answer);
        assertTrue(answer.contains(",{\"id\":" + first + ",\"dish\""), answer);
        assertFalse(answer.contains("{\"id\":" + adas + ",\"dish\""), answer);

        assertEquals(Role.CUSTOMER, new Assistant(1, Set.of(), "test").person().role());
        users.updateRole(bayo.id(), Role.ADMIN);   // even now it doesn't see everybody's orders
        assertEquals(answer, call("my_orders", LOGIN.token(bayosLogin, "orders:read")).body().replace("\\", ""));
    }

    /** The filter reads headers. If somebody finds a way around it, the tool still asks who's there. */
    @Test
    void theToolChecksForItself() {
        for (String path : new String[] {"/%6dcp", "/mcp;a=b", "/mcp/", "//mcp"}) {
            HttpResponse<String> answer = send(toolCall(path, "my_orders", "my_orders"));
            assertFalse(answer.body().replace("\\", "").contains("\"orders\":"), path + answer.body());
        }
        HttpResponse<String> two = send(toolCall("/mcp", "get_dish", "my_orders"));
        assertEquals(400, two.statusCode());   // the header and the body don't fit together
        // MCP allows a name in base64 in the header. The filter doesn't know this one, but the tool does.
        String hidden = "=?base64?" + Base64.getEncoder().encodeToString("my_orders".getBytes()) + "?=";
        assertTrue(send(toolCall("/mcp", hidden, "my_orders")).body().contains("Please log in first."));
    }

    @Test
    void connecting() {
        AuthUser ada = testUsers.add(Role.CUSTOMER);
        String adasLogin = "login-" + UUID.randomUUID();
        String fromTheWebsite = LOGIN.token(adasLogin, "account:connect");
        assertEquals(422, connect(ada, "jollof").statusCode());
        assertEquals(422, connect(ada, LOGIN.token(adasLogin, "orders:read")).statusCode());   // an assistant's token
        assertEquals(403, call("my_orders", LOGIN.token(adasLogin, "orders:read")).statusCode());

        assertEquals(204, connect(ada, fromTheWebsite).statusCode());
        assertEquals(204, connect(ada, fromTheWebsite).statusCode());   // the same again is fine
        assertEquals(200, call("my_orders", LOGIN.token(adasLogin, "orders:read")).statusCode());

        assertEquals(422, connect(bayo, fromTheWebsite).statusCode());   // that's Ada's login
        assertEquals(422, connect(ada, LOGIN.token("another", "account:connect")).statusCode());
    }

    @Test
    void readingTheDiaryAndDisconnecting() {
        String token = LOGIN.token(bayosLogin, "orders:read");
        assertEquals(200, call("my_orders", token).statusCode());
        String diary = send(request("/auth/me/assistant/calls")
                .header("Authorization", testUsers.bearer(bayo)).GET()).body();
        assertTrue(diary.contains("\"app\":\"bayos-assistant\",\"tool\":\"my_orders\",\"result\":\"ok\""), diary);

        assertEquals(204, send(request("/auth/me/assistant")
                .header("Authorization", testUsers.bearer(bayo)).DELETE()).statusCode());
        assertEquals(403, call("my_orders", token).statusCode());   // the token is good, but nobody is behind it
        assertEquals(204, connect(bayo, LOGIN.token(bayosLogin, "account:connect")).statusCode());
        assertEquals(200, call("my_orders", token).statusCode());
    }

    private HttpResponse<String> connect(AuthUser user, String token) {
        return send(request("/auth/me/assistant").header("Authorization", testUsers.bearer(user))
                .POST(HttpRequest.BodyPublishers.ofString("{\"token\":\"" + token + "\"}")));
    }

    private HttpResponse<String> call(String tool, String token) {
        HttpRequest.Builder request = toolCall("/mcp", tool, tool);
        return send(token == null ? request : request.header("Authorization", "Bearer " + token));
    }

    private HttpRequest.Builder toolCall(String path, String nameInHeader, String name) {
        return request(path)
                .header("Accept", "application/json, text/event-stream")
                .header("MCP-Protocol-Version", "2026-07-28")
                .header("Mcp-Method", "tools/call")
                .header("Mcp-Name", nameInHeader)
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                          "name": "%s", "arguments": {%s},
                          "_meta": {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
                                    "io.modelcontextprotocol/clientInfo": {"name": "test", "version": "1"},
                                    "io.modelcontextprotocol/clientCapabilities": {}}}}"""
                        .formatted(name, name.equals("get_dish") ? "\"id\": 1" : "")));
    }

    private HttpRequest.Builder request(String path) {
        return HttpRequest.newBuilder(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json");
    }

    private static HttpResponse<String> send(HttpRequest.Builder request) {
        try (HttpClient client = HttpClient.newHttpClient()) {
            return client.send(request.build(), HttpResponse.BodyHandlers.ofString());
        } catch (IOException | InterruptedException ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static String howToLogIn(HttpResponse<String> refused) {
        return refused.headers().firstValue("WWW-Authenticate").orElse("nothing");
    }
}
