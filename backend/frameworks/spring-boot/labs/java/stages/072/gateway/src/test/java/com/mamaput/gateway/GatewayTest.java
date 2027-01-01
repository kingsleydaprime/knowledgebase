package com.mamaput.gateway;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.ECDSASigner;
import com.nimbusds.jose.jwk.Curve;
import com.nimbusds.jose.jwk.ECKey;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.gen.ECKeyGenerator;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpRequest.BodyPublishers;
import java.net.http.HttpResponse;
import java.net.http.HttpResponse.BodyHandlers;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Date;
import java.util.List;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

/** The real gateway, with two small servers behind it that write down what reaches them. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class GatewayTest {

    record Seen(String program, String method, String path, Map<String, List<String>> headers, String body) {

        String header(String name) {
            List<String> all = headers.entrySet().stream().filter(one -> one.getKey().equalsIgnoreCase(name))
                    .flatMap(one -> one.getValue().stream()).toList();
            return all.isEmpty() ? null : String.join(" and ", all);
        }
    }

    private static final BlockingQueue<Seen> SEEN = new LinkedBlockingQueue<>();
    private static final ECKey KEY = newKey();
    private static final HttpServer APP = server("app");
    private static final HttpServer NOTIFICATIONS = server("notifications");

    @LocalServerPort
    int port;

    @DynamicPropertySource
    static void addresses(DynamicPropertyRegistry settings) {
        settings.add("APP_URL", () -> "http://localhost:" + APP.getAddress().getPort());
        settings.add("NOTIFICATIONS_URL", () -> "http://localhost:" + NOTIFICATIONS.getAddress().getPort());
        settings.add("LIMITS_REDIS_URL", () -> "redis://localhost:1");   // nobody is there, and people still get in
    }

    @BeforeEach
    void forget() {
        SEEN.clear();
    }

    @Test
    void eachPathFindsItsProgram() throws Exception {
        String staff = token("staff", claims());
        assertEquals("app GET /v2/menu?q=rice", went("GET", "/v2/menu?q=rice"));
        assertEquals("app POST /webhooks/paystack", went("POST", "/webhooks/paystack"));
        assertEquals("notifications PUT /preferences", went("PUT", "/notifications/preferences", "Authorization", token("customer", claims())));
        assertEquals("notifications POST /receipts/SMS", went("POST", "/notifications/receipts/SMS"));
        assertEquals("notifications GET /messages?customerId=7", went("GET", "/notifications/messages?customerId=7", "Authorization", staff));
    }

    /** With tricks in the path, too: nobody gets around the lock. */
    @Test
    void theOfficeIsOnlyForStaff() throws Exception {
        String ada = token("customer", claims());
        for (String path : List.of("/notifications/messages", "/notifications/health", "/notifications/preferences/../messages",
                "/notifications/receipts/../messages", "/notifications//messages", "/notifications/receipts/%2e%2e/messages")) {
            for (String[] who : new String[][] {{}, {"Authorization", ada}}) {
                int status = send("GET", path, "", who).statusCode();
                Seen seen = SEEN.poll();
                assertTrue(status == 401 || status == 403 || status == 404 || seen.path().startsWith("/receipts/"), path + " gave " + status + " and " + seen);
            }
        }
    }

    @Test
    void whoIsNotLoggedInDoesNotEvenGetToTheProgram() throws Exception {
        JWTClaimsSet good = claims();
        for (String bad : List.of("", "Bearer ", "Bearer x.y.z", "Basic abc",
                token("customer", new JWTClaimsSet.Builder(good).issuer("somebody").build()),
                token("customer", new JWTClaimsSet.Builder(good).audience("somebody").build()),
                token("customer", new JWTClaimsSet.Builder(good).expirationTime(Date.from(Instant.now().minusSeconds(120))).build()),
                signed(newKey(), "customer", good))) {
            HttpResponse<String> answer = send("GET", "/notifications/preferences", "", "Authorization", bad);
            assertEquals(401, answer.statusCode(), bad);
            assertEquals("Bearer", answer.headers().firstValue("WWW-Authenticate").orElse(""));
        }
        assertTrue(SEEN.isEmpty());
    }

    @Test
    void theTokenGoesOnAsItIs() throws Exception {
        String ada = token("customer", claims());
        went("GET", "/notifications/preferences", "Authorization", ada);
        send("GET", "/notifications/preferences", "", "Authorization", ada);
        assertEquals(ada, SEEN.poll(5, TimeUnit.SECONDS).header("Authorization"));
    }

    @Test
    void nobodyCanPlayTheGateway() throws Exception {
        HttpResponse<String> answer = send("GET", "/menu", "", "X-Forwarded-For", "1.2.3.4", "X-Forwarded-Proto", "https",
                "X-Forwarded-Host", "evil.example", "Forwarded", "for=1.2.3.4", "X-Real-Ip", "1.2.3.4",
                "X-Mama-Put-Service", "notifications", "x-request-id", "mine", "X-Kept", "yes");
        Seen seen = SEEN.poll(5, TimeUnit.SECONDS);
        assertEquals("127.0.0.1", seen.header("X-Forwarded-For"));
        assertEquals("http", seen.header("X-Forwarded-Proto"));
        for (String gone : List.of("X-Forwarded-Host", "Forwarded", "X-Real-Ip", "X-Mama-Put-Service")) {
            assertNull(seen.header(gone), gone);
        }
        assertEquals("yes", seen.header("X-Kept"));
        assertNotEquals("mine", seen.header("X-Request-Id"));
        assertEquals(List.of(seen.header("X-Request-Id")), answer.headers().allValues("X-Request-Id"));
        assertEquals(List.of("nosniff"), answer.headers().allValues("X-Content-Type-Options"));
    }

    /** Paystack signs the bytes, so not even a space may change. */
    @Test
    void theBodyStaysAsItIs() throws Exception {
        String body = "{\"b\" :  1,\n\t\"a\": \"₦\"}";
        send("POST", "/webhooks/paystack", body);
        assertEquals(body, SEEN.poll(5, TimeUnit.SECONDS).body());
    }

    @Test
    void onlyOurWebsitesMayReadTheAnswers() throws Exception {
        assertEquals(List.of("https://mamaput.example"),
                send("GET", "/menu", "", "Origin", "https://mamaput.example").headers().allValues("Access-Control-Allow-Origin"));
        assertEquals(403, send("GET", "/menu", "", "Origin", "https://evil.example").statusCode());
    }

    @Test
    void tooMuchIsRefusedAtTheDoor() throws Exception {
        assertEquals(413, send("POST", "/menu/1/photo", "x".repeat(3 * 1024 * 1024 + 1)).statusCode());
        assertTrue(SEEN.isEmpty());
    }

    private String went(String method, String path, String... headers) throws Exception {
        assertEquals(200, send(method, path, "", headers).statusCode());
        Seen seen = SEEN.poll(5, TimeUnit.SECONDS);
        return seen.program() + " " + seen.method() + " " + seen.path();
    }

    private HttpResponse<String> send(String method, String path, String body, String... headers) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + path))
                .method(method, body.isEmpty() ? BodyPublishers.noBody() : BodyPublishers.ofString(body));
        for (int i = 0; i < headers.length; i += 2) {
            request.setHeader(headers[i], headers[i + 1]);
        }
        return HttpClient.newHttpClient().send(request.build(), BodyHandlers.ofString());
    }

    static JWTClaimsSet claims() {
        return new JWTClaimsSet.Builder().issuer("mama-put-api").audience("mama-put-app").subject("7")
                .expirationTime(Date.from(Instant.now().plusSeconds(900))).build();
    }

    static String token(String role, JWTClaimsSet claims) throws Exception {
        return signed(KEY, role, claims);
    }

    static String signed(ECKey key, String role, JWTClaimsSet claims) throws Exception {
        SignedJWT token = new SignedJWT(new JWSHeader.Builder(JWSAlgorithm.ES256).keyID("ours").build(),
                new JWTClaimsSet.Builder(claims).claim("role", role).build());
        token.sign(new ECDSASigner(key));
        return "Bearer " + token.serialize();
    }

    private static ECKey newKey() {
        try {
            return new ECKeyGenerator(Curve.P_256).keyID("ours").generate();
        } catch (Exception ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static HttpServer server(String name) {
        try {
            HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            server.createContext("/", exchange -> {
                String path = exchange.getRequestURI().toString();
                byte[] answer = "{}".getBytes(StandardCharsets.UTF_8);
                if (path.equals("/.well-known/jwks.json")) {
                    answer = new JWKSet(KEY).toString().getBytes(StandardCharsets.UTF_8);
                    exchange.getResponseHeaders().set("Content-Type", "application/json");
                } else {
                    SEEN.add(new Seen(name, exchange.getRequestMethod(), path, Map.copyOf(exchange.getRequestHeaders()),
                            new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8)));
                    exchange.getResponseHeaders().set("X-Request-Id", "the app's own");
                }
                exchange.sendResponseHeaders(200, answer.length);
                exchange.getResponseBody().write(answer);
                exchange.close();
            });
            server.start();
            return server;
        } catch (IOException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
