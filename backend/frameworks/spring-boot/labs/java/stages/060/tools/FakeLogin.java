import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.math.BigInteger;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.MessageDigest;
import java.security.Signature;
import java.security.interfaces.RSAPublicKey;
import java.time.Instant;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

/** Plays the login server on your own computer. It believes any name! Start it with: java tools/FakeLogin.java */
public class FakeLogin {

    static final int PORT = Integer.parseInt(System.getenv().getOrDefault("FAKE_LOGIN_PORT", "9092"));
    static final String ME = "http://localhost:" + PORT;
    static final String WEBSITE_ONLY = "account:connect";
    static final Map<String, String> APPS = new ConcurrentHashMap<>();                 // client_id → what it sent us
    static final Map<String, Map<String, String>> CODES = new ConcurrentHashMap<>();   // code → what was allowed
    static KeyPair keys;

    public static void main(String[] args) throws Exception {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("RSA");
        generator.initialize(2048);
        keys = generator.generateKeyPair();
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.createContext("/.well-known/oauth-authorization-server", call -> json(call, 200, """
                {"issuer": "ME", "authorization_endpoint": "ME/authorize", "token_endpoint": "ME/token",
                 "registration_endpoint": "ME/register", "jwks_uri": "ME/keys",
                 "response_types_supported": ["code"], "grant_types_supported": ["authorization_code"],
                 "code_challenge_methods_supported": ["S256"], "token_endpoint_auth_methods_supported": ["none"],
                 "authorization_response_iss_parameter_supported": true}""".replace("ME", ME)));
        server.createContext("/keys", call -> json(call, 200, publicKey()));
        server.createContext("/register", FakeLogin::register);
        server.createContext("/authorize", FakeLogin::authorize);
        server.createContext("/token", FakeLogin::token);
        // Only for trying things: a token without any login. No real login server has this.
        server.createContext("/token-for", call -> {
            Map<String, String> q = form(call.getRequestURI().getRawQuery());
            answer(call, 200, "text/plain", sign(q.get("who"), q.get("resource"), q.get("scope"), "curl"));
        });
        server.start();
        System.out.println("Fake login server listens on " + ME);
    }

    /** An assistant that we've never seen says its name, and where to send people back to. */
    static void register(HttpExchange call) throws IOException {
        String app = new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8).strip();
        String id = UUID.randomUUID().toString();
        APPS.put(id, app);
        json(call, 201, "{\"client_id\": \"" + id + "\", " + app.substring(1));
    }

    /** The page that asks the person. After "Yes", they go back to the assistant with a code. */
    static void authorize(HttpExchange call) throws IOException {
        boolean yes = call.getRequestMethod().equals("POST");
        Map<String, String> q = form(yes
                ? new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8)
                : call.getRequestURI().getRawQuery());
        String app = APPS.getOrDefault(q.get("client_id"), "");
        String scope = q.getOrDefault("scope", "");
        if (!app.contains("\"" + q.get("redirect_uri") + "\"") || scope.contains(WEBSITE_ONLY)
                || !"S256".equals(q.get("code_challenge_method"))) {
            answer(call, 400, "text/plain", "I don't know this app, or it wants too much.");
        } else if (yes) {
            String code = UUID.randomUUID().toString();
            CODES.put(code, q);
            call.getResponseHeaders().set("Location", q.get("redirect_uri") + "?code=" + code
                    + "&state=" + encode(q.getOrDefault("state", "")) + "&iss=" + encode(ME));
            answer(call, 303, "text/plain", "");
        } else {
            StringBuilder hidden = new StringBuilder();
            q.forEach((name, value) -> hidden.append("<input type=hidden name=\"" + html(name)
                    + "\" value=\"" + html(value) + "\">"));
            answer(call, 200, "text/html; charset=utf-8", """
                    <h1>Log in</h1><p>An app wants to use %s for you.</p><p>It may: <b>%s</b></p>
                    <p>It sends you back to %s</p><form method=post action=/authorize>%s
                    Your name: <input name=who required> <button>Yes, allow it</button></form>"""
                    .formatted(html(q.get("resource")), html(scope), html(q.get("redirect_uri")), hidden));
        }
    }

    /** The assistant brings the code, and proves that it's the one who started. */
    static void token(HttpExchange call) throws IOException {
        Map<String, String> q = form(new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
        Map<String, String> allowed = CODES.remove(q.getOrDefault("code", ""));   // a code works once
        if (allowed == null || !allowed.get("client_id").equals(q.get("client_id"))
                || !allowed.get("redirect_uri").equals(q.get("redirect_uri"))
                || !allowed.get("code_challenge").equals(sha256(q.getOrDefault("code_verifier", "")))) {
            json(call, 400, "{\"error\": \"invalid_grant\"}");
            return;
        }
        String scope = allowed.getOrDefault("scope", "");
        String token = sign(allowed.get("who"), allowed.get("resource"), scope, q.get("client_id"));
        json(call, 200, "{\"access_token\": \"" + token + "\", \"token_type\": \"Bearer\", \"expires_in\": 3600, "
                + "\"scope\": \"" + scope + "\"}");
    }

    static String sign(String who, String forWhom, String scope, String app) {
        String head = "{\"alg\":\"RS256\",\"typ\":\"at+jwt\",\"kid\":\"demo\"}";
        String claims = "{\"iss\":\"%s\",\"aud\":\"%s\",\"sub\":\"login-%s\",\"scope\":\"%s\",\"client_id\":\"%s\",\"exp\":%d}"
                .formatted(ME, forWhom, who.toLowerCase(), scope, app, Instant.now().getEpochSecond() + 3600);
        String signed = base64(head.getBytes(StandardCharsets.UTF_8)) + "."
                + base64(claims.getBytes(StandardCharsets.UTF_8));
        try {
            Signature signature = Signature.getInstance("SHA256withRSA");
            signature.initSign(keys.getPrivate());
            signature.update(signed.getBytes(StandardCharsets.UTF_8));
            return signed + "." + base64(signature.sign());
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static String publicKey() {
        RSAPublicKey key = (RSAPublicKey) keys.getPublic();
        return "{\"keys\": [{\"kty\": \"RSA\", \"use\": \"sig\", \"alg\": \"RS256\", \"kid\": \"demo\", \"n\": \""
                + base64(unsigned(key.getModulus())) + "\", \"e\": \"" + base64(unsigned(key.getPublicExponent())) + "\"}]}";
    }

    static byte[] unsigned(BigInteger number) {
        byte[] bytes = number.toByteArray();
        return bytes[0] == 0 ? java.util.Arrays.copyOfRange(bytes, 1, bytes.length) : bytes;
    }

    static String sha256(String text) {
        try {
            return base64(MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.US_ASCII)));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static Map<String, String> form(String text) {
        Map<String, String> values = new HashMap<>();
        for (String pair : (text == null ? "" : text).split("&")) {
            String[] parts = pair.split("=", 2);
            values.put(parts[0], parts.length < 2 ? "" : URLDecoder.decode(parts[1], StandardCharsets.UTF_8));
        }
        return values;
    }

    static String base64(byte[] bytes) {
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    static String encode(String text) {
        return URLEncoder.encode(text, StandardCharsets.UTF_8);
    }

    static String html(String text) {
        return String.valueOf(text).replace("&", "&amp;").replace("<", "&lt;").replace("\"", "&quot;");
    }

    static void json(HttpExchange call, int status, String text) throws IOException {
        answer(call, status, "application/json", text);
    }

    static void answer(HttpExchange call, int status, String type, String text) throws IOException {
        System.out.println(status + " " + call.getRequestMethod() + " " + call.getRequestURI().getPath());
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        call.getResponseHeaders().set("Content-Type", type);
        call.sendResponseHeaders(status, bytes.length == 0 ? -1 : bytes.length);
        call.getResponseBody().write(bytes);
        call.close();
    }
}
