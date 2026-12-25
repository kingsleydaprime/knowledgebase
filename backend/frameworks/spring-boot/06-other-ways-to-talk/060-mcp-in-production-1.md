---
id: c559045b-2f8a-4a38-8c73-4f8638b05a1c
---

# MCP in Production 1: Logging In as the Person

**An assistant never needs your password: it brings a token that says who you are, who the token is for, and what you allowed.**

## Before you start
<!-- bite: ec2ebdaf-d109-41ad-b240-edcc69870df9 -->

You should have the MCP server from [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|Building an MCP Server 2]]. You need tokens from [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2]] and permissions from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Tell an assistant where its person can log in.
2. Check a token that another server signed.
3. Let the assistant do only what its person allowed.

## What logging in through an assistant means
<!-- bite: 1208e8fc-f74d-4097-9611-1dfef70ceb44 -->

"What did I order last at Mama Put?" Bayo asks his assistant. The menu is for everybody, but his orders aren't. So our app must know: is this really Bayo's assistant?

Bayo could type his password into the chat. Please don't! Then the assistant could do everything that Bayo can, for ever. And who knows where the chat is kept?

There's a better way. Bayo logs in on a page that he trusts, and says what the assistant may do. The assistant never sees his password. It gets a token instead: "for Bayo, only at Mama Put, only to look at orders, for one hour."

## Think of it like this
<!-- bite: 5748e185-2fbc-42b5-ba08-a448a8462e72 -->

Bayo sends his little brother to Mama Put with a note: "This is my brother. He may ask about my orders. Bayo."

Mama looks at four things:

1. Is the signature real, and is the note from today?
2. Is it for her? A note for the tailor is no good here.
3. Who's Bayo? She must know him.
4. What does it allow? The boy may ask about orders. The note doesn't say he may go into the kitchen.

If something's wrong, she doesn't just say "No." She tells the boy what to bring next time.

**Where the picture stops working.** Mama knows Bayo's handwriting. Our app doesn't know Bayo's. It knows the signature of an office that Bayo went to, and that office wrote the note for him.

## Terms used in this lesson
<!-- bite: fee576c3-5bb6-4cf8-b6d8-e275b0e2ff9e -->

1. **OAuth**: The standard way to let an app do something for you, without giving it your password.
2. **Login server**: The office that writes the notes. It shows the login page, asks the person, and signs tokens. In the standard it's called the **authorization server**.
3. **Scope**: One thing that the person allowed, like `orders:read`.
4. **Audience**: Who a token is for. Ours must say `http://localhost:8080/mcp`.
5. **Subject**: Who the person is at the login server. It's a name like `login-bayo`, not our user number.
6. **Metadata**: Here, a small JSON page that says: "People log in over there."

## How an assistant logs in
<!-- bite: 9e39880b-5aac-4207-8d11-071b6d00a492 -->

![How an assistant logs in. It asks for the orders, and we say 401 and where to log in. Bayo logs in at the login server and says yes. The assistant gets a token and asks again, and now it gets the orders.](../../../images/sb10-mcp-login.svg)

Bayo's assistant has never heard of our login server. It finds the way by itself:

1. It calls `my_orders`. We answer 401, and a header says where our metadata is.
2. It reads the metadata. There it finds the login server.
3. It opens a page of the login server in Bayo's browser. Bayo logs in there and says yes.
4. The login server gives the assistant a token.
5. The assistant calls `my_orders` again, now with the token.

Steps 3 and 4 aren't our work. We do three things: say where to log in, check the token, and look at what it allows.

**Who runs the login server?** Not us. A real one needs pages, keys that change, lost passwords, and much more. Take one that exists, like Keycloak, or pay a company for it.

## Step 1: a login server to play with
<!-- bite: b0595c83-22fc-4a38-9faf-06a4d9a6a0dd -->

For your own computer, we make a toy, like `FakePaystack`. It has the same doors as a real one, but it believes any name, and it asks for no password. You may copy it without studying every line. This is `tools/FakeLogin.java`:

```java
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
```

1. **`/authorize`** is the page for the person. It says what the app wants.
2. **`/token`** gives the token. The assistant must know a secret that fits to its first question (`code_challenge`). So a stolen code is worth nothing.
3. **`/keys`** shows the public key. With it, everybody can check a signature, but nobody can make one.
4. **`/token-for`** is our shortcut for trying things. A real login server has nothing like it.

## Step 2: say where to log in
<!-- bite: bd5b0321-3d4a-4c3b-8301-f0ac38aa0cc4 -->

At the end of `application.properties`:

```properties
mama.put.mcp-url=${MCP_URL:http://localhost:8080/mcp}
mama.put.login-server=${LOGIN_SERVER:http://localhost:9092}
mama.put.login-server-keys=${LOGIN_SERVER_KEYS:http://localhost:9092/keys}
```

`mcp/McpAddress.java`:

```java
package com.mamaput.mamaput.mcp;

import java.net.URI;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Where our MCP server lives, and which login server we trust. */
@Component
public class McpAddress {

    static final String WELL_KNOWN = "/.well-known/oauth-protected-resource";

    private final String url;
    private final String loginServer;

    public McpAddress(@Value("${mama.put.mcp-url}") String url,
                      @Value("${mama.put.login-server}") String loginServer) {
        this.url = url;
        this.loginServer = loginServer;
    }

    /** Our name in a token: a token for this address is a token for us. */
    public String url() {
        return url;
    }

    public String loginServer() {
        return loginServer;
    }

    /** Where an assistant reads how to log in. */
    public String metadataUrl() {
        return URI.create(url).resolve(WELL_KNOWN + "/mcp").toString();
    }
}
```

`mcp/McpMetadataController.java`:

```java
package com.mamaput.mamaput.mcp;

import com.fasterxml.jackson.annotation.JsonProperty;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Tells an assistant where people log in. The names are not ours: they're from a standard, RFC 9728. */
@Tag(name = "Assistants")
@RestController
public class McpMetadataController {

    public record Metadata(String resource,
                           @JsonProperty("authorization_servers") List<String> authorizationServers,
                           @JsonProperty("scopes_supported") List<String> scopesSupported,
                           @JsonProperty("bearer_methods_supported") List<String> bearerMethodsSupported) {
    }

    private final McpAddress address;

    public McpMetadataController(McpAddress address) {
        this.address = address;
    }

    @GetMapping(McpAddress.WELL_KNOWN + "/mcp")
    public Metadata metadata() {
        return new Metadata(address.url(), List.of(address.loginServer()),
                Assistant.NEEDS.values().stream().distinct().sorted().toList(), List.of("header"));
    }
}
```

1. **The address isn't our choice.** It's `/.well-known/oauth-protected-resource`, and then the path of our server, `/mcp`. Assistants look exactly there.
2. **`scopes_supported`** comes from `Assistant.NEEDS`, which we write in step 5.
3. **Everybody may read this page.** Who isn't logged in needs it most.

## Step 3: check the token
<!-- bite: d00c22c7-c500-4e26-b5b7-e39f883d2627 -->

`mcp/LoginServer.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.InvalidTokenException;
import com.nimbusds.jose.jwk.source.JWKSourceBuilder;
import com.nimbusds.jose.proc.SecurityContext;
import com.nimbusds.jose.util.DefaultResourceRetriever;
import java.net.MalformedURLException;
import java.net.URI;
import java.time.Duration;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.jwt.BadJwtException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimValidator;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.security.oauth2.jwt.JwtIssuerValidator;
import org.springframework.security.oauth2.jwt.JwtTimestampValidator;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.stereotype.Component;

/** Checks the tokens that the login server hands out. We never ask it about a token: its public keys are enough. */
@Component
public class LoginServer {

    private static final int TWO_SECONDS = 2_000;
    private static final int BIGGEST_ANSWER = 50_000;

    private final NimbusJwtDecoder decoder;

    public LoginServer(McpAddress address, @Value("${mama.put.login-server-keys}") String keysUrl)
            throws MalformedURLException {
        decoder = NimbusJwtDecoder.withJwkSource(JWKSourceBuilder.<SecurityContext>create(
                        URI.create(keysUrl).toURL(),
                        new DefaultResourceRetriever(TWO_SECONDS, TWO_SECONDS, BIGGEST_ANSWER))
                .outageTolerant(Duration.ofHours(1).toMillis())   // it's down? The old keys are still good
                .build()).build();

        JwtTimestampValidator time = new JwtTimestampValidator();
        time.setAllowEmptyExpiryClaim(false);   // a token without an end would be good for ever
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
                time,
                new JwtIssuerValidator(address.loginServer()),
                new JwtClaimValidator<List<String>>("aud", names -> names != null && names.contains(address.url())),
                new JwtClaimValidator<String>("sub", subject -> subject != null && !subject.isBlank())));
    }

    public Jwt check(String token) {
        try {
            return decoder.decode(token);
        } catch (BadJwtException ex) {
            throw new InvalidTokenException();
        } catch (JwtException ex) {   // the token may be fine, but we can't get the keys
            throw new LoginServerDownException(ex);
        }
    }

    static List<String> scopesOf(Jwt token) {
        String scopes = token.getClaimAsString("scope");
        return scopes == null ? List.of() : List.of(scopes.split(" "));
    }
}
```

We already have `spring-security-oauth2-jose` from the lesson on tokens, so there's nothing to install.

1. **The keys.** We fetch them once and keep them for some minutes. If the login server is down, we use the old ones for an hour.
2. **Two seconds** is the longest we wait for it.
3. **`setAllowEmptyExpiryClaim(false)`**: Without this line, a token that doesn't say when it ends is good for ever. We tried it.
4. **`aud`** is the check that people forget. Bayo also uses the login server for a news app. Without this check, the news app could take his token and read his orders here.

**When it's not the token's fault.** Look at the two `catch` blocks again. `BadJwtException` means that the token is bad. Each other `JwtException` means that we couldn't get the keys. Then we don't know if the token is bad.

If we said 401 now, each assistant would send its person to log in again. And the login server is down! So we say 503: "try again in a minute."

`mcp/LoginServerDownException.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LoginServerDownException extends ApiException {

    public LoginServerDownException(Throwable cause) {
        super(ErrorKind.BUSY, "login-server-down", "We can't check logins right now. Please try again in a minute.");
        initCause(cause);
    }
}
```

Three more small ones look just like it:

| Class | Kind and code | What it says |
|---|---|---|
| `NotConnectedException` | `FORBIDDEN`, `not-connected` | This login has no account at Mama Put yet. Log in on our website, and choose "Connect an assistant". |
| `MissingScopeException(String scope)` | `FORBIDDEN`, `missing-scope` | You haven't allowed this assistant to do that: `orders:read`. |
| `CannotConnectException` | `RULE_BROKEN`, `cannot-connect` | This login can't be connected to your account. Start again, or ask Mama Put for help. |

## Step 4: whose login is it?
<!-- bite: c8aae347-a2b1-4b84-90f9-daaed97b9287 -->

The token says `login-bayo`. Our table says user 7. Somebody must tell us that they're the same person.

"Easy," you say, "they have the same email address!" But maybe the login server never checked the address. Then I write Bayo's address into the form there, and I'm Bayo here. So we never guess.

`db/migration/V020__login_server.sql`:

```sql
-- Who this person is at the login server. Empty for everybody who never connected an assistant.
ALTER TABLE users ADD COLUMN login_subject text UNIQUE;
```

`UNIQUE` lets many people have no login at all. But no login can belong to two people.

Two new lines in `UsersRepository`:

```java
    /** Whose login at the login server is this? */
    Optional<Long> findIdByLogin(String subject);

    /** False if this account has another login already, or this login has another account. */
    boolean connectLogin(long id, String subject);
```

In `PgUsersRepository`:

```java
    @Override
    public Optional<Long> findIdByLogin(String subject) {
        return jdbc.queryForList("SELECT id FROM users WHERE login_subject = :subject",
                Map.of("subject", subject), Long.class).stream().findFirst();
    }

    @Override
    public boolean connectLogin(long id, String subject) {
        try {
            return jdbc.update("UPDATE users SET login_subject = :subject "
                            + "WHERE id = :id AND (login_subject IS NULL OR login_subject = :subject)",
                    Map.of("id", id, "subject", subject)) == 1;
        } catch (DuplicateKeyException ex) {   // somebody else's account has this login
            return false;
        }
    }
```

And in `InMemoryUsersRepository`, with a new `Map<String, Long> logins`:

```java
    @Override
    public synchronized Optional<Long> findIdByLogin(String subject) {
        return Optional.ofNullable(logins.get(subject));
    }

    @Override
    public synchronized boolean connectLogin(long id, String subject) {
        if (logins.containsValue(id) || logins.containsKey(subject)) {
            return Long.valueOf(id).equals(logins.get(subject));   // the same again is fine
        }
        logins.put(subject, id);
        return true;
    }
```

The first connection stays. Nobody can change it by connecting again.

## Step 4: connect the two
<!-- bite: 4d797bec-3876-49a7-b078-571f177195f1 -->

On our website there's a button, "Connect an assistant". Bayo is logged in at Mama Put. The button sends him to the login server, too. Now the website has both proofs, and it calls us.

`mcp/ConnectAssistantRequest.java` is a record with one field: `@NotBlank @Size(max = 5000) String token`. And `mcp/ConnectAssistantController.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.InvalidTokenException;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.UsersRepository;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

/** Our website calls this, after the person has logged in twice: at Mama Put, and at the login server. */
@Tag(name = "Assistants")
@RestController
public class ConnectAssistantController {

    /** Only our website may ask the login server for this one. An assistant never gets it. */
    static final String SCOPE = "account:connect";

    private final LoginServer loginServer;
    private final UsersRepository users;

    public ConnectAssistantController(LoginServer loginServer, UsersRepository users) {
        this.loginServer = loginServer;
        this.users = users;
    }

    @PostMapping("/auth/me/assistant")
    @RequiresLogin
    public ResponseEntity<Void> connect(AuthUser currentUser, @Valid @RequestBody ConnectAssistantRequest input) {
        Jwt token;
        try {
            token = loginServer.check(input.token());
        } catch (InvalidTokenException ex) {
            throw new CannotConnectException();   // not 401: the login at Mama Put is fine
        }
        if (!LoginServer.scopesOf(token).contains(SCOPE)
                || !users.connectLogin(currentUser.id(), token.getSubject())) {
            throw new CannotConnectException();
        }
        return ResponseEntity.noContent().build();
    }
}
```

1. **`@RequiresLogin`** proves who he is here. The token proves who he is there.
2. **A scope of its own.** Think of a bad assistant that holds a token of Bayo's. Without this check, it could connect Bayo's login to *its* account at Mama Put. Then Bayo would order, and somebody else would see it.
3. **422, and not 401.** On 401, our website would think that the login at Mama Put is over.

## Step 5: what may it do?
<!-- bite: c0fe4241-6b43-4f1e-9e4f-2af5b1a883c6 -->

`mcp/Assistant.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.auth.Role;
import java.util.Map;
import java.util.Set;
import org.springframework.web.context.request.RequestAttributes;
import org.springframework.web.context.request.RequestContextHolder;

/** An assistant that somebody connected: whose it is, and what that person allowed it. */
public record Assistant(long userId, Set<String> scopes) {

    static final String ATTRIBUTE = "assistant";

    /** The tools that need a login, and the scope for each. All other tools are for everybody. */
    static final Map<String, String> NEEDS = Map.of("my_orders", "orders:read");

    boolean may(String tool) {
        return scopes.contains(NEEDS.get(tool));
    }

    /** Whoever connects an assistant: in here they're a customer, even Mama herself. */
    AuthUser person() {
        return new AuthUser(userId, Role.CUSTOMER);
    }

    /** The person behind this call. A tool that needs a login starts with this line. */
    static AuthUser personFor(String tool) {
        Object assistant = RequestContextHolder.currentRequestAttributes()
                .getAttribute(ATTRIBUTE, RequestAttributes.SCOPE_REQUEST);
        if (assistant instanceof Assistant known && known.may(tool)) {
            return known.person();
        }
        throw new LoginRequiredException();
    }
}
```

1. **`NEEDS`** is the only list of who needs what. The metadata, the filter and the tools all read it.
2. **Always a customer.** Mama may connect an assistant, too. But an AI can misunderstand, and somebody can trick it. So it never gets her keys to the kitchen.
3. **`personFor`** takes the person from the request, never from a field. There's only one `OrderTools` object for all callers. A field in it would mix Bayo up with Ada.

## Step 5: the filter
<!-- bite: 912632fc-4ade-4cdc-916d-1ccd94279356 -->

`mcp/AssistantFilter.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.BadAuthorizationHeaderException;
import com.mamaput.mamaput.auth.InvalidTokenException;
import com.mamaput.mamaput.auth.LoginRequiredException;
import com.mamaput.mamaput.auth.UsersRepository;
import com.mamaput.mamaput.shared.ApiErrors;
import com.mamaput.mamaput.shared.ApiException;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.Set;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.annotation.Order;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.servlet.HandlerExceptionResolver;

/** The login for /mcp, and only for /mcp. AuthenticateFilter does all other addresses. */
@Component
@Order(5)
public class AssistantFilter extends OncePerRequestFilter {

    private final LoginServer loginServer;
    private final UsersRepository users;
    private final McpAddress address;
    private final HandlerExceptionResolver errors;

    public AssistantFilter(LoginServer loginServer, UsersRepository users, McpAddress address,
                           @Qualifier("handlerExceptionResolver") HandlerExceptionResolver errors) {
        this.loginServer = loginServer;
        this.users = users;
        this.address = address;
        this.errors = errors;
    }

    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return !request.getServletPath().equals("/mcp");
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String tool = "tools/call".equals(request.getHeader("Mcp-Method")) ? request.getHeader("Mcp-Name") : null;
        String scope = tool == null ? null : Assistant.NEEDS.get(tool);
        try {
            String header = request.getHeader("Authorization");
            if (header != null) {
                Assistant assistant = whoSent(header);
                if (scope != null && !assistant.may(tool)) {
                    throw new MissingScopeException(scope);
                }
                request.setAttribute(Assistant.ATTRIBUTE, assistant);
            } else if (scope != null) {
                throw new LoginRequiredException();
            }
        } catch (ApiException ex) {
            switch (ex) {
                case LoginRequiredException e -> tellHowToLogIn(request, null, scope);
                case InvalidTokenException e -> tellHowToLogIn(request, "invalid_token", scope);
                case MissingScopeException e -> tellHowToLogIn(request, "insufficient_scope", scope);
                default -> { }   // a new login wouldn't help
            }
            errors.resolveException(request, response, null, ex);
            return;
        }
        chain.doFilter(request, response);
    }

    private Assistant whoSent(String header) {
        if (!header.startsWith("Bearer ")) {
            throw new BadAuthorizationHeaderException();
        }
        Jwt token = loginServer.check(header.substring("Bearer ".length()));
        long userId = users.findIdByLogin(token.getSubject()).orElseThrow(NotConnectedException::new);
        return new Assistant(userId, Set.copyOf(LoginServer.scopesOf(token)));
    }

    /**
     * ApiErrors puts this into the header WWW-Authenticate. The assistant reads it,
     * and then it knows where to send the person, and what to ask for.
     */
    private void tellHowToLogIn(HttpServletRequest request, String error, String scope) {
        request.setAttribute(ApiErrors.HOW_TO_LOG_IN, "Bearer resource_metadata=\"" + address.metadataUrl() + "\""
                + (error == null ? "" : ", error=\"" + error + "\"")
                + (scope == null ? "" : ", scope=\"" + scope + "\""));
    }
}
```

1. **No token is fine for the menu.** Only a tool in `NEEDS` gets 401.
2. **The headers tell us the tool.** So we don't have to read the body. If the two don't fit together, the starter says 400.
3. **A bad token is refused everywhere**, even for the menu. Else the assistant wouldn't notice that its login is over.

**Make room for it.** Two old classes must know about the new filter.

`AuthenticateFilter` would see the assistant's token and call it a bad one of ours. So it leaves `/mcp` alone:

```java
    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        return request.getServletPath().equals("/mcp");   // assistants bring other tokens: see AssistantFilter
    }
```

And `ApiErrors` writes the same `WWW-Authenticate` into each 401. It wrote over ours, until a test noticed. Now it asks the request first:

```java
        String howToLogIn = fromTheRequest(HOW_TO_LOG_IN);   // the assistants' filter says more
        if (howToLogIn != null) {
            answer.header("WWW-Authenticate", howToLogIn);
        } else if (status == 401) {
            answer.header("WWW-Authenticate", "Bearer realm=\"mama-put\"");   // tells the client how to log in
        }
        return answer.body(body);
    }
```

```java
    private static String fromTheRequest(String attribute) {
        if (RequestContextHolder.getRequestAttributes() instanceof ServletRequestAttributes attrs) {
            Object value = attrs.getRequest().getAttribute(attribute);
            return value == null ? null : value.toString();
        }
        return null;
    }
```

`fromTheRequest` was `currentRequestId` before. So write `fromTheRequest("requestId")` where that was, and give the class one more line at the top:

```java
    public static final String HOW_TO_LOG_IN = "howToLogIn";
```

## Seeing the four questions
<!-- bite: 5f889287-9acf-4fe1-a7f5-4dee08c8cd6b -->

![Four questions for each call. Is the token good, does the login belong to an account, may the assistant do this, and whose orders are these. The first no ends it.](../../../images/sb10-scope-double-lock.svg)

| The call | The answer | What the assistant does |
|---|---|---|
| `get_dish`, no token | 200 | shows the dish |
| `my_orders`, no token | 401, `scope="orders:read"` | sends Bayo to log in |
| any tool, a bad token | 401, `error="invalid_token"` | sends Bayo to log in again |
| `my_orders`, a token without `orders:read` | 403, `error="insufficient_scope"` | asks Bayo for one more yes |
| `my_orders`, a login that nobody connected | 403, `not-connected` | tells Bayo |
| any token, but we can't get the keys | 503 | tries again later |

The fifth one has no `WWW-Authenticate`. Logging in again wouldn't help, and the assistant would do it over and over.

## Step 6: my orders
<!-- bite: 142087f9-50f2-4201-bf36-7c79c9be2d23 -->

"What did I order last?" needs the newest orders. Our list starts with the oldest. So the repositories get a new question. In `OrdersRepository`:

```java
    /** This customer's last orders, the newest first. */
    List<Order> newestOf(long customerId, int most);
```

In `PgOrdersRepository`:

```java
    @Override
    public List<Order> newestOf(long customerId, int most) {
        return jdbc.query("SELECT " + COLUMNS + " FROM orders WHERE customer_id = :customerId "
                        + "ORDER BY created_at DESC, id DESC LIMIT :most",
                Map.of("customerId", customerId, "most", most), (rs, rowNum) -> toOrder(rs));
    }
```

In `InMemoryOrdersRepository`:

```java
    @Override
    public synchronized List<Order> newestOf(long customerId, int most) {
        return orders.stream()
                .filter(order -> Long.valueOf(customerId).equals(order.customerId()))
                .sorted(Comparator.comparing(Order::createdAt).thenComparing(Order::id).reversed())
                .limit(most)
                .toList();
    }
```

In `OrdersService`:

```java
    /** Always the actor's own orders, whatever their role is. */
    public List<Order> newestOf(AuthUser actor, int most) {
        return ordersRepository.newestOf(actor.id(), most);
    }
```

`mcp/OrderForAi.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.orders.Order;
import java.util.Locale;

/** What an AI needs to know about an order. */
public record OrderForAi(long id, String dish, int plates, String total, String status, boolean paid) {

    static OrderForAi of(Order order, String dish) {
        return new OrderForAi(order.id(), dish, order.quantity(),
                String.format(Locale.ROOT, "₦%,d", order.totalNaira()), order.status(), order.paidAt() != null);
    }
}
```

And the tool, `mcp/OrderTools.java`:

```java
package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.stereotype.Component;

/** Orders for AI assistants. Each tool here acts for the person who connected the assistant. */
@Component
public class OrderTools {

    private static final int MOST = 10;

    private final OrdersService orders;
    private final MenuService menu;
    private final ToolAnswers answers;

    public OrderTools(OrdersService orders, MenuService menu, ToolAnswers answers) {
        this.orders = orders;
        this.menu = menu;
        this.answers = answers;
    }

    @McpTool(name = "my_orders", title = "Look at my orders",
            description = """
                    Shows the person's own last 10 orders at Mama Put, the newest first: what it was, \
                    what it costs, how far the kitchen is, and whether it's paid.""",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, openWorldHint = false))
    public CallToolResult myOrders() {
        return answers.answer("Ask the person to connect Mama Put again.", () -> {
            AuthUser person = Assistant.personFor("my_orders");
            List<Order> newest = orders.newestOf(person, MOST);
            Map<Long, Dish> dishes = menu.showAll(newest.stream().map(Order::dishId).collect(Collectors.toSet()));
            return Map.of("orders", newest.stream()
                    .map(order -> OrderForAi.of(order, dishes.get(order.dishId()).name())).toList());
        });
    }
}
```

**Why does the tool ask again, when the filter has asked already?** Because we found a way around the filter. MCP allows an assistant to write a tool's name in base64 in the header. Then the filter reads `=?base64?bXlfb3JkZXJz?=`, and doesn't find it in `NEEDS`. The starter understands it and calls the tool. But `personFor` finds nobody, and says no.

## Step 7: the tests
<!-- bite: 9cef25ec-b718-4ca3-be42-74ae0dc35ea8 -->

A login server for tests, `mcp/TestLogin.java`. It signs anything, also the wrong things:

```java
package com.mamaput.mamaput.mcp;

import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JOSEObjectType;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.jwk.gen.RSAKeyGenerator;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.time.Duration;
import java.time.Instant;
import java.util.Date;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;

/** A login server for tests. It shows its public keys, and signs whatever a test asks for. */
class TestLogin {

    static final String US = "http://localhost:8080/mcp";
    static final String ISSUER = "http://localhost:9092";

    final AtomicInteger asked = new AtomicInteger();   // how often somebody fetched the keys
    final HttpServer server;
    final RSAKey key = newKey("first");

    TestLogin() {
        try {
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        } catch (IOException ex) {
            throw new IllegalStateException(ex);
        }
        server.createContext("/keys", call -> {
            asked.incrementAndGet();
            byte[] body = new JWKSet(key.toPublicJWK()).toString().getBytes();
            call.sendResponseHeaders(200, body.length);
            call.getResponseBody().write(body);
            call.close();
        });
        server.start();
    }

    String keysUrl() {
        return "http://127.0.0.1:" + server.getAddress().getPort() + "/keys";
    }

    String token(String subject, String scope) {
        return token(subject, scope, claims -> { });
    }

    /** A good token, but with something changed. */
    String token(String subject, String scope, Consumer<JWTClaimsSet.Builder> change) {
        return sign(key, "at+jwt", subject, scope, change);
    }

    static String sign(RSAKey key, String type, String subject, String scope, Consumer<JWTClaimsSet.Builder> change) {
        JWTClaimsSet.Builder claims = new JWTClaimsSet.Builder().issuer(ISSUER).audience(US).subject(subject)
                .claim("scope", scope).expirationTime(Date.from(Instant.now().plus(Duration.ofHours(1))));
        change.accept(claims);
        try {
            SignedJWT token = new SignedJWT(new JWSHeader.Builder(JWSAlgorithm.RS256)
                    .type(new JOSEObjectType(type)).keyID(key.getKeyID()).build(), claims.build());
            token.sign(new RSASSASigner(key));
            return token.serialize();
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static RSAKey newKey(String name) {
        try {
            return new RSAKeyGenerator(2048).keyID(name).generate();
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
```

`mcp/LoginServerTest.java` changes one thing in a good token each time:

```java
package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.auth.InvalidTokenException;
import com.nimbusds.jwt.JWTClaimsSet;
import java.net.MalformedURLException;
import java.time.Instant;
import java.util.Date;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class LoginServerTest {

    TestLogin login = new TestLogin();
    LoginServer ours;

    @BeforeEach
    void start() throws MalformedURLException {
        ours = new LoginServer(new McpAddress(TestLogin.US, TestLogin.ISSUER), login.keysUrl());
    }

    @AfterEach
    void stop() {
        login.server.stop(0);
    }

    @Test
    void aGoodToken() {
        assertEquals("bayo", ours.check(login.token("bayo", "orders:read")).getSubject());
        assertEquals("bayo", ours.check(TestLogin.sign(login.key, "JWT", "bayo", "", claims -> { })).getSubject());
        ours.check(login.token("bayo", "", claims -> claims.audience(List.of("something else", TestLogin.US))));
    }

    @Test
    void oneThingIsWrong() {
        Map<String, Consumer<JWTClaimsSet.Builder>> mistakes = Map.of(
                "for another app", claims -> claims.audience("https://jollof-news.example"),
                "for nobody", claims -> claims.audience((String) null),
                "from another login server", claims -> claims.issuer("https://login.example"),
                "too old", claims -> claims.expirationTime(Date.from(Instant.now().minusSeconds(120))),
                "good for ever", claims -> claims.expirationTime(null),
                "nobody's", claims -> claims.subject(null));
        mistakes.forEach((what, mistake) -> assertThrows(InvalidTokenException.class,
                () -> ours.check(login.token("bayo", "orders:read", mistake)), what));
    }

    @Test
    void signedBySomebodyElse() {
        String sameName = TestLogin.sign(TestLogin.newKey("first"), "at+jwt", "bayo", "", claims -> { });
        assertThrows(InvalidTokenException.class, () -> ours.check(sameName));
        assertThrows(InvalidTokenException.class, () -> ours.check("jollof"));
    }

    @Test
    void theLoginServerIsDown() {
        login.server.stop(0);
        assertThrows(LoginServerDownException.class, () -> ours.check(login.token("bayo", "")));
    }

    /** Anybody can send us tokens with keys that don't exist. The login server mustn't suffer for that. */
    @Test
    void strangeKeysDontMakeUsAskAgainAndAgain() {
        for (int i = 0; i < 50; i++) {
            String strange = TestLogin.sign(TestLogin.newKey("key-" + i), "at+jwt", "bayo", "", claims -> { });
            assertThrows(RuntimeException.class, () -> ours.check(strange));
        }
        assertTrue(login.asked.get() <= 3, () -> "asked " + login.asked);
        assertEquals("bayo", ours.check(login.token("bayo", "")).getSubject());
    }
}
```

In the last one, a stranger sends 50 tokens with keys that don't exist. Each time we could ask the login server: "Do you have a new key?" But we ask it three times at most, and Bayo can still log in.

## Step 7: the whole way
<!-- bite: 06e1a943-ebba-4cef-8da3-e64d8639d3d6 -->

`mcp/AssistantTest.java`:

```java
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
                "scopes_supported":["orders:read"],"bearer_methods_supported":["header"]}""", metadata);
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

        assertEquals(Role.CUSTOMER, new Assistant(1, Set.of()).person().role());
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
```

`auth/ConnectLoginTest.java` asks the real database:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import java.util.List;
import java.util.Optional;
import java.util.stream.Stream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** One login belongs to one account, and the database sees to it. */
@SpringBootTest
@ActiveProfiles("postgres")
class ConnectLoginTest {

    @Autowired
    UsersRepository users;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @AfterEach
    void tidyUp() {
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    @Test
    void theFirstConnectionStays() {
        long bayo = testUsers.add(Role.CUSTOMER).id();
        long ada = testUsers.add(Role.CUSTOMER).id();   // two people without a login are no problem
        assertEquals(Optional.empty(), users.findIdByLogin("login-of-bayo"));

        assertTrue(users.connectLogin(bayo, "login-of-bayo"));
        assertTrue(users.connectLogin(bayo, "login-of-bayo"));   // the same again is fine
        assertFalse(users.connectLogin(bayo, "another-login"));
        assertFalse(users.connectLogin(ada, "login-of-bayo"));
        assertEquals(Optional.of(bayo), users.findIdByLogin("login-of-bayo"));
    }

    @Test
    void manyAccountsWantTheSameLogin() {
        List<Long> people = Stream.generate(() -> testUsers.add(Role.CUSTOMER).id()).limit(8).toList();
        long winners = people.parallelStream().filter(id -> users.connectLogin(id, "wanted")).count();
        assertEquals(1, winners);
    }
}
```

Some old tests count things, so they want to hear about this:

1. **`McpTest`**: the tools are now `get_dish`, `my_orders` and `search_menu`. And `Assistant.NEEDS.keySet()` must be `Set.of("my_orders")`. So nobody adds a tool without thinking about the login.
2. **`RouteAuditTest`** and **`OpenApiContractTest`**: 58 routes, and `POST /auth/me/assistant` needs a login.
3. **`PermissionsTableTest`**: two new rows.
4. **`MenuControllerTest`**: `@MockitoBean` for `LoginServer` and `McpAddress`, because the new filter wants them.

## Trying it: log in with a real assistant
<!-- bite: 0fa0b87e-5c98-4140-b7b4-189fc20bec0c -->

Start the toy in one window, and the app in another:

```bash
java tools/FakeLogin.java
```

Sign up as Bayo, and connect his login. This is what the button on the website would do:

```bash
TOKEN=$(curl -s http://localhost:8080/auth/signup -H 'Content-Type: application/json' \
  -d '{"email": "bayo@example.com", "name": "Bayo", "password": "jollof-is-life"}' \
  | grep -o '"accessToken":"[^"]*' | cut -d'"' -f4)

PROOF=$(curl -s "http://localhost:9092/token-for?who=bayo&scope=account:connect&resource=http://localhost:8080/mcp")

curl -i http://localhost:8080/auth/me/assistant -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d "{\"token\": \"$PROOF\"}"
```

You want to see 204. Now the assistant. With Claude Code:

```bash
claude mcp add --transport http mama-put http://localhost:8080/mcp
claude mcp login mama-put
```

Your browser opens. Write `bayo` and say yes. Then start `claude` and ask: "What did I order last at Mama Put?"

We asked its smallest model, three times:

| The token | What happened |
|---|---|
| with `orders:read` | It called `my_orders`, and told us about the two plates of jollof, ₦3,000, not paid |
| none | "The Mama Put connector needs you to sign in again" |
| without `orders:read` | It said that the permission `orders:read` is missing |

## Your project so far
<!-- bite: 7601ad25-8413-45c9-bfc8-528e4405f667 -->

```text
mama-put/
├── tools/FakeLogin.java                              ← NEW: only for your computer
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── auth/AuthenticateFilter.java              ← leaves /mcp alone
    │   ├── auth/…UsersRepository.java                ← findIdByLogin, connectLogin
    │   ├── mcp/
    │   │   ├── Assistant.java                        ← NEW: whose it is, what it may do
    │   │   ├── AssistantFilter.java                  ← NEW: 401, 403 or go on
    │   │   ├── ConnectAssistantController.java       ← NEW: with its request
    │   │   ├── LoginServer.java                      ← NEW: checks tokens
    │   │   ├── McpAddress.java                       ← NEW
    │   │   ├── McpMetadataController.java            ← NEW: where to log in
    │   │   ├── OrderForAi.java, OrderTools.java      ← NEW: my_orders
    │   │   └── four exceptions                       ← NEW
    │   ├── orders/…OrdersRepository.java, OrdersService.java ← newestOf
    │   └── shared/ApiErrors.java                     ← says how to log in
    ├── main/resources/
    │   ├── application.properties                    ← three more lines
    │   └── db/migration/V020__login_server.sql       ← NEW
    └── test/java/com/mamaput/mamaput/
        ├── auth/ConnectLoginTest.java                ← NEW
        └── mcp/                                      ← NEW: AssistantTest, LoginServerTest, TestLogin
```

## Common pitfalls
<!-- bite: 5260b13b-9222-4bdc-a17d-b533b0f7a500 -->

1. **Not checking the audience.** Then a token for any other app opens your door, too.
2. **Passing the token on.** If a tool calls another service, it uses Mama Put's own key. Bayo's token is only for us.
3. **Connecting people by their email address.** Whoever writes Bayo's address into a form becomes Bayo.
4. **Giving the AI the powers of the staff.** One wrong word in a chat, and the menu is gone.
5. **401 for everything.** The assistant logs in again and again. Say 401 only if a new login helps.
6. **Trusting only the filter.** Let the tool ask, too.

## Check your understanding
<!-- bite: 30c255b7-cdc7-405d-8c1d-7db32531f2be -->

Try each one before you open the answer.

1. <!-- q: open id="2f00db9c" -->
   An assistant calls `my_orders` without a token. How does it find out where Bayo can log in?

   <details><summary>Answer</summary>

   We answer 401. The header `WWW-Authenticate` has the address of our metadata, and the metadata names the login server.

   </details>

2. <!-- q: mcq id="de2ea170" -->
   Bayo gave a news app a token from the same login server. Why can't the news app use it at Mama Put?

   - [x] The token isn't for us: its audience is the news app
   - [ ] The signature is wrong
   - [ ] The login server is down
   - [ ] It can, until the token is too old

   <details><summary>Answer</summary>

   The signature is fine, and so is Bayo. But the audience is the news app, and we want to read our own address there.

   </details>

3. <!-- q: open id="1ca1de70" -->
   Mama connects an assistant to her own account. Why is it only a customer?

   <details><summary>Answer</summary>

   An AI can misunderstand, and somebody can trick it. If it has no powers of the staff, the worst that can happen stays small.

   </details>

4. <!-- q: mcq id="a206c6a1" -->
   Bayo's token is good, but he didn't allow `orders:read`. The assistant calls `my_orders`. What's our answer?

   - [x] 403, and the header names `orders:read`
   - [ ] 401, log in again
   - [ ] 200, because they're his own orders
   - [ ] 503, try again later

   <details><summary>Answer</summary>

   He's logged in, so it's not 401. The header says which scope is missing, and the assistant can ask Bayo for it.

   </details>

5. <!-- q: open id="7448b060" -->
   A tool must ask Okada Riders where Bayo's food is. Why doesn't it send Bayo's token along?

   <details><summary>Answer</summary>

   The token is only for Mama Put. If we pass it on, Okada Riders could come back with it and act as Bayo. We use our own key there.

   </details>

6. <!-- q: mcq id="894b6331" -->
   The login server is down, and we've never fetched its keys. An assistant comes with a token. What do we say?

   - [x] 503, because we can't check the token
   - [ ] 401, because the token is bad
   - [ ] 200, because the token may be good
   - [ ] 403, because nobody allowed it

   <details><summary>Answer</summary>

   We don't know if the token is good. On 401, the assistant would send its person to a login server that doesn't answer.

   </details>

7. <!-- q: open id="bc10b924" -->
   Why do we need the scope `account:connect`? A token already proves who the person is.

   <details><summary>Answer</summary>

   Each assistant holds a token of its person. Without this scope, a bad assistant could connect that person's login to its own account at Mama Put. Only our website gets this scope.

   </details>

8. <!-- q: exact id="e08b82a8" answer="58" -->
   A stage of the app had 56 routes. This lesson adds the metadata page and `POST /auth/me/assistant`. `/mcp` isn't in the count. What number does `RouteAuditTest` want now?

   <details><summary>Answer</summary>

   **58**. That's 56 + 2.

   </details>

9. <!-- q: exact id="a0c2f525" answer="3" -->
   Four calls arrive: `search_menu` without a token, `my_orders` without a token, `my_orders` with a token that's too old, `get_dish` with a token that's too old. How many get 401?

   <details><summary>Answer</summary>

   **3**. The menu needs no token. But a bad token is refused everywhere, even for the menu.

   </details>

10. <!-- q: mcq id="23e8d144" -->
   Tunde is staff, and `GET /orders` shows him everybody's orders. His assistant has `orders:read` and calls `my_orders`. What does it get?

   - [x] The orders that Tunde placed himself
   - [ ] Everybody's orders
   - [ ] Nothing, because staff can't connect an assistant
   - [ ] The orders that wait in the kitchen

   <details><summary>Answer</summary>

   The tool asks for the orders of one person, and in here everybody is a customer.

   </details>

## Practice
<!-- bite: 1f214326-388b-40b8-b096-17244660eeec -->

1. Take the line with `"aud"` out of `LoginServer`, and run `LoginServerTest`. Put it back.
2. Get a token from `/token-for`. Then stop `FakeLogin`, start the app new, and call `my_orders` with the token. What's the answer? Why isn't it 401?
3. Bayo wants to take the connection away. Write `DELETE /auth/me/assistant`. What must `RouteAuditTest` know?
4. Give `my_orders` an input `status`, so the assistant can ask only for orders that are ready.

**Done when** `my_orders` without a token gives 401 and says where to log in, a real assistant shows Bayo's orders and nobody else's, and the tests pass.

## Before moving on
<!-- bite: 5befa92e-d7b7-4dff-b7c8-4b5a554a0194 -->

Bayo's assistant can log in as Bayo, and it can only look.

Now he says: "Maybe two plates of jollof for me and Ada?" Is that an order, or is he still thinking? A person would ask back. The AI could just spend his money.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/061-mcp-in-production-2|MCP in Production 2]]. The assistant may order, but Bayo has the last word.

## Related
<!-- bite: 5ba29d06-d325-4444-a71d-cc4bf19728ca -->

- [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|Previous: Building an MCP Server 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2]]: tokens that we sign ourselves
- [The login rules of MCP, version 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)

## About this lesson
<!-- bite: d42cdd44-3a78-47c3-81e2-274c6f35b3a8 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1 with Spring AI 2.1.1, Spring Security's JWT library 7.2.1 and Nimbus JOSE 10.9.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. We broke it on purpose 13 times (no check of the audience, tokens that never end, a tool that trusts the filter), and the tests noticed each one. Claude Code 2.1.358 went the whole way with `FakeLogin`: metadata, registration, page, code, token, orders. A script played the browser and Bayo. In separate chats, its Haiku model used `my_orders` with a token that we gave it. Not tried: a real login server like Keycloak, https, other assistants, a login server that changes its keys.
- **Level:** Advanced. Lesson 60, part 1 of 3 on MCP in production, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers OAuth for MCP, metadata, checking another server's tokens, connecting accounts, and scopes.
