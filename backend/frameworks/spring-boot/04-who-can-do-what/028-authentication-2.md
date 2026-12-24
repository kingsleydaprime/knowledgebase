---
id: 779e0f6b-f40c-414d-9072-5a807c0df484
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived signed text the phone sends with every request; a refresh token is a long-lived, single-use secret it sends only to get a new access token.**

## Before you start
<!-- bite: 3d835a91-f0a9-4894-9bbe-9b6252d3952a -->

You should have the delegating password encoder, the `users` and `refresh_tokens` tables (`V006`–`V008`), and the `Role`/`User` shapes from [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Authentication 1]].

After this lesson you will be able to:

1. Sign and check access tokens with Spring's JOSE support, with the algorithm, issuer and audience pinned.
2. Make refresh tokens that are random, stored only as hashes, and single-use.
3. Build sign-up, log-in, refresh and log-out, with rotation and reuse detection.

## What access and refresh tokens are
<!-- bite: e60547c7-94af-4c3c-9bc1-7ffa1a2f1a65 -->

In part 1 we chose tokens and built the tables. So how does a server sign a token nobody can forge, and how does the phone stay logged in for days with a token that lasts only 15 minutes? Together they keep someone logged in for weeks while any one stolen access token is useful for only 15 minutes.

This is part 2 of 3. We sign and check access tokens, make refresh tokens, and write the auth service that hands out both.

## Where we stopped
<!-- bite: b403cf78-3161-48a9-83b4-a2c1d29cbe49 -->

Part 1 left us with hashed passwords and empty tables. Nothing can issue a token yet, and `X-Staff-Key` is still the only lock.

## Terms used in this lesson
<!-- bite: 65b7a1c4-27d0-4458-9ac1-30f6a68d9aa9 -->

1. **JWT**: This stands for **JSON Web Token**. It's a token that carries information (like "user 42, role customer, expires at 3pm") plus a signature, so the server can check it wasn't changed without looking anything up.
2. **Access token**: This is a short-lived token (ours lasts 15 minutes) sent with every request.
3. **Refresh token**: This is a long-lived, single-use token used only to get a new access token, so the customer doesn't have to log in every 15 minutes.
4. **JOSE**: This stands for **JSON Object Signing and Encryption**, the family of standards behind JWT signing and checking. Spring's JOSE support is the `spring-security-oauth2-jose` library (Nimbus under the hood) this lesson adds.

## Step 1: signing and checking access tokens
<!-- bite: c132df3f-cd54-4de7-8587-bdf2379997c0 -->

The signing library, chosen aloud. This subject already borrowed Spring Security Crypto in part 1 and deliberately not the whole starter; the token half of that same library family is `spring-security-oauth2-jose` — Spring's own JOSE wrapper over Nimbus, the implementation the ecosystem standardised on. The rejected alternative is a standalone JWT library of your own (the `jjwt` family and kin): perfectly good code, but a second, Boot-unmanaged version line to keep in step with the parent, and a second dialect of builder spellings for the next reader to learn. Boot's parent manages the JOSE library's version alongside the rest of Spring Security, so the block again declares no `<version>`:

```xml
<dependency>
    <groupId>org.springframework.security</groupId>
    <artifactId>spring-security-oauth2-jose</artifactId>
</dependency>
```

`auth/AuthUser.java` — the identity every later lesson passes around, deliberately tiny:

```java
package com.mamaput.mamaput.auth;

public record AuthUser(long id, Role role) {
}
```

`auth/AccessTokens.java` — sign with the encoder, check with a decoder pinned to one algorithm, then our own claim checks on top:

```java
package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.time.Instant;
import java.util.List;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.security.oauth2.jwt.JwsHeader;

public class AccessTokens {

    public static final String ISSUER = "mama-put-api";
    public static final String AUDIENCE = "mama-put-app";
    public static final int ACCESS_TOKEN_SECONDS = 900;

    private final JwtEncoder encoder;
    private final JwtDecoder decoder;

    public AccessTokens(JwtEncoder encoder, JwtDecoder decoder) {
        this.encoder = encoder;
        this.decoder = decoder;
    }

    public String sign(AuthUser user) {
        Instant now = Instant.now();
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(ISSUER)
                .audience(List.of(AUDIENCE))
                .subject(Long.toString(user.id()))
                .claim("role", user.role().wire())
                .issuedAt(now)
                .expiresAt(now.plus(Duration.ofSeconds(ACCESS_TOKEN_SECONDS)))
                .build();
        JwsHeader header = JwsHeader.with(MacAlgorithm.HS256).build();
        return encoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
    }

    public AuthUser verify(String token) {
        Jwt jwt;
        try {
            jwt = decoder.decode(token);
        } catch (JwtException ex) {
            throw new InvalidTokenException();
        }
        if (!ISSUER.equals(jwt.getIssuer()) || !jwt.getAudience().contains(AUDIENCE)) {
            throw new InvalidTokenException();
        }
        String roleText = jwt.getClaimAsString("role");
        try {
            return new AuthUser(Long.parseLong(jwt.getSubject()), Role.of(roleText));
        } catch (RuntimeException ex) {
            throw new InvalidTokenException();
        }
    }
}
```

Read the honesty note on those spellings before the code: `JwtClaimsSet.builder()`, `JwsHeader.with(MacAlgorithm.HS256)`, `JwtEncoderParameters.from(...)`, `NimbusJwtDecoder.withSecretKey(...)` in the config below — these are written from the Spring Security 6.x JOSE API as this subject understands it, and every name is first on this batch's live-check list. If a builder differs on the pinned line, keep the shape (encoder parameters in, decoder pinned to one algorithm, claims checked by hand below) and correct the spelling; the lessons never claim these names were run. That is also why the decoder is built in configuration, beside the secret, and handed in:

```java
package com.mamaput.mamaput.auth;

import com.nimbusds.jose.ImmutableSecret;
import java.nio.charset.StandardCharsets;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

@Configuration
public class AccessTokensConfig {

    @Bean
    public AccessTokens accessTokens(
            @Value("${mama.put.jwt-secret:}") String secret) {
        if (secret == null || secret.length() < 32) {
            throw new IllegalStateException(
                    "mama.put.jwt-secret (from JWT_SECRET) must be set, at least 32 characters");
        }
        SecretKeySpec key = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        JwtEncoder encoder = new NimbusJwtEncoder(new ImmutableSecret<>(key));
        JwtDecoder decoder = NimbusJwtDecoder.withSecretKey(key)
                .macAlgorithm(MacAlgorithm.HS256)
                .build();
        return new AccessTokens(encoder, decoder);
    }
}
```

( `ImmutableSecret` is Nimbus's secret holder the encoder constructor accepts. All of these spellings are LIVE to verify, as above.)

The setting it reads, in `src/main/resources/application.properties` beside the datasource lines from Data with PostgreSQL 1:

```properties
mama.put.jwt-secret=${JWT_SECRET:}
```

Environment first, nothing second: unset or short, and the app refuses to start naming the variable (never printing its value). Anyone with this secret can make tokens for any user, including admins. Treat it like the database password. Make a long random one:

```bash
openssl rand -base64 48
```

```text
export JWT_SECRET=<paste it here>
```

A JWT is three pieces of base64url joined by dots: a **header** (`{"alg":"HS256"}`), a **payload** (`{"sub":"42","role":"customer","exp":...}`) and a **signature**. The signature is made from the first two plus our secret key. Change one letter of the payload (`"role":"admin"`) and the signature no longer matches, so the decoder refuses it. Paste a token into a JWT decoder website and you'll see the payload in plain text. **A JWT is signed, not encrypted.** Never put anything secret in it. A user id and a role are fine.

Each pin closes a real hole, and HS256 (HMAC (hash-based message authentication code) with SHA-256, one shared secret) is the right algorithm *at this stage*: one service issues and verifies. When a second service (or gateway) later verifies tokens with a public key, asymmetric signing becomes the conversation (Calling Other Services Safely 3).

1. **`macAlgorithm(MacAlgorithm.HS256)` on the decoder**: only accept the one algorithm we use. Some old libraries accepted a token that said `"alg": "none"` and skipped the check entirely; a decoder pinned to HS256 refuses anything else before claims are even read.
2. **Issuer and audience checks in `verify`**: only accept tokens *we* made *for this app*. When there's a second service with its own tokens, this stops one service's tokens working at another — the symmetric-secret equivalent of checking `iss`/`aud` explicitly, since the decoder alone proves only "someone with the key signed this".
3. **Expiry**: the decoder checks `exp` (its timestamp validation runs on every decode); a token from yesterday is refused as a `JwtException`, which `verify` folds into our one `401 invalid-token` (below). The explicit subject/role parse after it is the same belt as the siblings' schema check: the signature proves *we* made it; the parse proves it has the shape our code expects.

The `401` itself, in the door's vocabulary from [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|Errors and Structured Responses 1]] — one small exception class, kind `UNAUTHENTICATED` (declared there for exactly this day):

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class InvalidTokenException extends ApiException {

    public InvalidTokenException() {
        super(ErrorKind.UNAUTHENTICATED, "invalid-token",
                "Your login has expired or is not valid. Please refresh or log in again.");
    }
}
```

## Step 2: refresh tokens
<!-- bite: 7fd894cb-ee1e-44bf-8562-68a171ee539d -->

A refresh token doesn't need to carry information, it just needs to be impossible to guess. So it's 32 random bytes, and we keep only its hash — `auth/RefreshTokens.java`:

```java
package com.mamaput.mamaput.auth;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.HexFormat;

public final class RefreshTokens {

    private static final SecureRandom RANDOM = new SecureRandom();

    private RefreshTokens() {
    }

    public static String newRefreshToken() {
        byte[] bytes = new byte[32];
        RANDOM.nextBytes(bytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
    }

    public static String hashToken(String token) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(digest.digest(token.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 unavailable", ex);
        }
    }
}
```

Wait, didn't Step 1 say "never use a fast hash" for passwords? For **passwords**, yes, because people choose guessable passwords and an attacker can try millions. A refresh token is 32 *random* bytes: there are more possible tokens than atoms in the planet, so guessing is hopeless however fast the hash. A fast hash is right here, and it lets us look the token up by its hash in one indexed query.

The row shape and its repository — `auth/RefreshToken.java`, `auth/RefreshTokensRepository.java`, and the PostgreSQL implementation following [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|Data with PostgreSQL 2]]'s named-bind shape (the in-memory twin is the `@Profile("!postgres")` list version, `synchronized` where the SQL is guarded):

```java
package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;

public record RefreshToken(long id, long userId, String tokenHash,
                           OffsetDateTime expiresAt, OffsetDateTime usedAt,
                           OffsetDateTime revokedAt) {
}
```

```java
public interface RefreshTokensRepository {

    RefreshToken create(long userId, String tokenHash, OffsetDateTime expiresAt);

    Optional<RefreshToken> findByHash(String tokenHash);

    /** One guarded statement: only an unused row can become used. False means already used. */
    boolean markUsed(long id);

    void revokeAllForUser(long userId);
}
```

```java
    @Override
    public boolean markUsed(long id) {
        int changed = jdbc.update(
                "UPDATE refresh_tokens SET used_at = now() WHERE id = :id AND used_at IS NULL",
                Map.of("id", id));
        return changed == 1;
    }
```

Recognise it? It's the last-plate trick from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]. If two requests try to use the same refresh token at the same moment, only one `UPDATE` matches `used_at IS NULL`. The other gets `false`.

`auth/UsersRepository.java` (with its PostgreSQL and in-memory implementations) carries the account side — find by normalised email, find by id, create, role change, password-hash update for the upgrade path:

```java
public interface UsersRepository {

    Optional<User> findByEmail(String email);

    Optional<User> findById(long id);

    /** SQLSTATE 23505 (the lower(email) race) surfaces as EmailTakenException. */
    User create(String email, String name, String passwordHash);

    Optional<User> updateRole(long id, Role role);

    void updatePasswordHash(long id, String passwordHash);
}
```

`EmailTakenException` is kind `CONFLICT`, code `email-taken` — "An account with this email already exists. Try logging in." The PostgreSQL implementation translates `23505` the way `PgMenuRepository.remove` translates `23503` (walk the cause chain to the `SQLException`, read its state), so the friendly check in the service and the database's backstop answer identically.

## Step 3: the auth service
<!-- bite: 18306eb4-ee1e-44bf-8562-68a171ee539d -->

The input records, Bean Validation at the door ([[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|Input Validation 1]] and its 400 door). Email normalisation rides on the record itself — a compact constructor reassigns its parameters before the fields are set, so every receiver sees the trimmed, lowercased address:

```java
package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record SignupRequest(
        @NotBlank @Email @Size(max = 254) String email,
        @NotBlank @Size(max = 80) String name,
        @NotBlank @Size(min = 10, max = 128) String password) {

    public SignupRequest {
        email = email == null ? null : email.trim().toLowerCase();
        name = name == null ? null : name.trim();
    }
}
```

Notice the password has a **maximum**, 128. Hashing is deliberately slow, so a 10-megabyte "password" would tie up a Tomcat thread. Length rules: at least 10, at most 128, and no silly "must contain a symbol" rules. Length beats complexity. (`LoginRequest` is email + a capped password; `RefreshRequest` is one `@NotBlank @Size(max = 200) String refreshToken`. Neither declares a `role` — unknown fields are stripped by the annotation above, which is why a signup body carrying `"role":"admin"` still creates a customer. Roles come only from our database.)

And the outcome record — the exact JSON the phone consumes (`expiresIn` in seconds, the number a client schedules its refresh from):

```java
package com.mamaput.mamaput.auth;

public record TokenPair(String accessToken, String refreshToken, int expiresIn) {
}
```

`auth/AuthService.java` — a `@Service` bean with the constructor-injection shape every service in this subject already uses:

```java
package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.time.OffsetDateTime;
import java.util.UUID;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
public class AuthService {

    private static final int REFRESH_TOKEN_DAYS = 30;

    private final UsersRepository users;
    private final RefreshTokensRepository refreshTokens;
    private final AccessTokens accessTokens;
    private final PasswordEncoder passwordEncoder;
    private final String dummyHash;

    public AuthService(UsersRepository users, RefreshTokensRepository refreshTokens,
                       AccessTokens accessTokens, PasswordEncoder passwordEncoder) {
        this.users = users;
        this.refreshTokens = refreshTokens;
        this.accessTokens = accessTokens;
        this.passwordEncoder = passwordEncoder;
        this.dummyHash = passwordEncoder.encode("not-a-real-password-" + UUID.randomUUID());
    }

    private TokenPair issueTokens(User user) {
        String refreshToken = RefreshTokens.newRefreshToken();
        refreshTokens.create(user.id(), RefreshTokens.hashToken(refreshToken),
                OffsetDateTime.now().plus(Duration.ofDays(REFRESH_TOKEN_DAYS)));
        return new TokenPair(
                accessTokens.sign(new AuthUser(user.id(), user.role())),
                refreshToken,
                AccessTokens.ACCESS_TOKEN_SECONDS);
    }

    public TokenPair signup(SignupRequest input) {
        if (users.findByEmail(input.email()).isPresent()) {
            throw new EmailTakenException();
        }
        User user = users.create(input.email(), input.name(),
                passwordEncoder.encode(input.password()));
        return issueTokens(user);
    }

    public TokenPair login(LoginRequest input) {
        User user = users.findByEmail(input.email()).orElse(null);
        String stored = user == null ? dummyHash : user.passwordHash();
        boolean passwordOk = passwordEncoder.matches(input.password(), stored);
        if (user == null || !passwordOk) {
            throw new WrongEmailOrPasswordException();
        }
        if (passwordEncoder.upgradeEncoding(stored)) {
            users.updatePasswordHash(user.id(), passwordEncoder.encode(input.password()));
        }
        return issueTokens(user);
    }

    public TokenPair refresh(String refreshToken) {
        RefreshToken record = refreshTokens.findByHash(RefreshTokens.hashToken(refreshToken))
                .orElseThrow(() -> new InvalidRefreshTokenException("invalid-refresh-token"));
        if (record.revokedAt() != null || record.expiresAt().isBefore(OffsetDateTime.now())) {
            throw new InvalidRefreshTokenException("invalid-refresh-token");
        }
        if (!refreshTokens.markUsed(record.id())) {
            refreshTokens.revokeAllForUser(record.userId());
            throw new InvalidRefreshTokenException("refresh-token-reused");
        }
        User user = users.findById(record.userId())
                .orElseThrow(() -> new InvalidRefreshTokenException("invalid-refresh-token"));
        return issueTokens(user);
    }

    public void logout(String refreshToken) {
        refreshTokens.findByHash(RefreshTokens.hashToken(refreshToken))
                .ifPresent(record -> refreshTokens.revokeAllForUser(record.userId()));
    }
}
```

With its remaining refusals, all in the kind vocabulary so the advice door answers each in one shape (three small files in `auth/`, same pattern as `InvalidTokenException` above):

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class WrongEmailOrPasswordException extends ApiException {

    public WrongEmailOrPasswordException() {
        super(ErrorKind.UNAUTHENTICATED, "wrong-email-or-password",
                "The email or password is wrong.");
    }
}
```

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class InvalidRefreshTokenException extends ApiException {

    // code is "invalid-refresh-token" or "refresh-token-reused" — the one exception
    // here whose code varies by construction, because rotation's two refusals must
    // stay distinguishable to the client.
    public InvalidRefreshTokenException(String code) {
        super(ErrorKind.UNAUTHENTICATED, code, "Please log in again.");
    }
}
```

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class EmailTakenException extends ApiException {

    public EmailTakenException() {
        super(ErrorKind.CONFLICT, "email-taken",
                "An account with this email already exists. Try logging in.");
    }
}
```

Four careful decisions are hiding in there. Each one is a real attack being stopped.

**1. Login never says which part was wrong.** "No account with that email" tells an attacker which emails are customers. So both cases give the same answer: "The email or password is wrong."

**2. Login takes the same time either way.** If the email doesn't exist and we answered straight away, it would reply in 2 ms; a real account with a wrong password takes the hash's time, because `matches` runs. An attacker can *time* the answer and learn which emails exist anyway. So when there's no user, we still run `matches` against a **dummy hash**, made once at startup (the constructor's last line). Both paths take the same time.

**3. Refresh tokens are single-use, and they rotate.** Every refresh gives back a *new* refresh token and marks the old one used. So a stolen refresh token stops working the moment the real app uses it.

**4. Reuse means theft.** If a refresh token that's *already been used* comes back, two people have it: the real app and a thief. We can't tell which is which, so we revoke **every** refresh token that user has. Both get logged out; the real customer logs in again with their password, and the thief can't. This is called **refresh token rotation with reuse detection**.

Note where the role in a refreshed token comes from: `users.findById(record.userId())` re-reads the row, so a refreshed token carries the current role. (Part 3 goes further for already-live access tokens; the exact freshness trade is argued there.)

## Seeing the two tokens
<!-- bite: 03613d51-a06e-46a6-aee0-2533ec5b0b9b -->

Here is the life of both tokens, including what happens when a thief replays an old refresh token.

![Access and refresh tokens: login gives a 15-minute signed access token (expiresIn 900) and a 30-day refresh token stored as a SHA-256 hash; every request sends the access token; refreshing marks the old refresh token used and gives a new pair; an old refresh token used again revokes every refresh token for that user with 401 refresh-token-reused.](../../../images/sb5-token-refresh.svg)

## The Java in this lesson
<!-- bite: 278c4461-148f-4312-be8a-e3edbdbfbce5 -->

1. **`JwtClaimsSet.builder()...build()`**: A builder accumulating claims (issuer, audience, subject, expiry) into an immutable claims object the encoder signs. Each selector reads as the claim it sets.
2. **`decoder.decode(token)` throwing `JwtException`**: One catch folds every decoder refusal — bad signature, wrong algorithm, expired — into this subject's one `401 invalid-token`. Library dialect stays inside `AccessTokens`; services see business words.
3. **`catch (RuntimeException ex)` around the claim parse**: A well-signed token with an unparseable subject or unknown role is still refused as `invalid-token`. Signature proves origin; parse proves shape.
4. **`SecureRandom` + `Base64.getUrlEncoder().withoutPadding()`**: The JDK's cryptographic random source and URL-safe text form — the same encoder family Listing 2's cursor used, now carrying 32 random bytes (43 characters, inside the refresh input's 200 cap).
5. **A compact constructor on `SignupRequest`**: Parameters are reassigned (`email.trim().toLowerCase()`) before fields are set, so normalisation happens once, at the boundary every caller shares.
6. **`users.findByEmail(...).orElse(null)` feeding the dummy hash**: `Optional` at the repository boundary, a plain value inside the service where the branch is the logic being read.

## Your project so far
<!-- bite: e1becc2c-e39a-4d61-9f13-bbb3b4a29f57 -->

```text
mama-put/
├── pom.xml                                  ← + spring-security-oauth2-jose (Boot-managed version)
├── src/main/resources/
│   └── application.properties               ← + mama.put.jwt-secret=${JWT_SECRET:}
└── src/main/java/com/mamaput/mamaput/
    └── auth/
        ├── AccessTokens.java                ← NEW: HS256 sign/verify, iss/aud pinned, 900 s
        ├── AccessTokensConfig.java          ← NEW: encoder/decoder beans, secret length asserted
        ├── AuthUser.java                    ← NEW: (id, role) identity record
        ├── AuthService.java                 ← NEW: signup, login (+upgrade), refresh rotation, logout
        ├── RefreshTokens.java               ← NEW: random tokens + SHA-256 hashes (JDK only)
        ├── RefreshToken.java                ← NEW: the stored row shape
        ├── RefreshTokensRepository.java     ← NEW: create / findByHash / markUsed / revokeAll
        ├── PgRefreshTokensRepository.java   ← NEW: named binds, guarded markUsed
        ├── InMemoryRefreshTokensRepository.java ← NEW: synchronized twin
        ├── UsersRepository.java             ← NEW: findByEmail / findById / create / updateRole
        ├── PgUsersRepository.java           ← NEW: 23505 → email-taken
        ├── InMemoryUsersRepository.java     ← NEW: synchronized twin
        ├── SignupRequest.java · LoginRequest.java · RefreshRequest.java ← NEW: door records
        ├── TokenPair.java                   ← NEW: accessToken / refreshToken / expiresIn
        └── ...Exception.java                ← NEW: invalid-token, wrong-email-or-password,
                                               invalid-refresh-token/-reused, email-taken
```

Only `auth/` changed (plus the properties line). No route calls the service yet; part 3 adds the routes.

## Common pitfalls
<!-- bite: 88cf99dd-e3ff-4672-8951-62d8c3a4ab15 -->

1. **"No account with that email."** It tells attackers who your customers are. One message for both cases, and the same timing (the dummy hash).
2. **Secrets in JWTs.** They're readable by anyone. Ids and roles only.
3. **Accepting any algorithm, issuer or audience.** Pin the algorithm on the decoder (`HS256`), and check issuer and audience in `verify` — a valid signature from the wrong service is still the wrong service.
4. **Long-lived access tokens.** A stolen 30-day token is a 30-day problem. Keep access short (900 s here) and refresh with rotation.
5. **Refresh tokens stored in plain text.** Store their SHA-256 hashes (64 hex characters); the token itself exists only in the response and the phone.
6. **A weak or committed `JWT_SECRET`.** Anyone with it can become admin. Long, random, from the environment, never in git — and the startup refusal names the variable without printing its value.

## Check your understanding
<!-- bite: 04c3889d-9729-4f73-a2ca-9f0af06a6db0 -->

Try each one before you open the answer.

1. <!-- q: open id="3a5c416c" -->
   Why does Mama Put use argon2 for passwords but plain SHA-256 for refresh tokens?

   <details><summary>Answer</summary>

   Passwords are chosen by people and often guessable, so each guess must be slow and expensive. Refresh tokens are 32 random bytes, impossible to guess however fast the hash, so a fast hash is fine and lets us look them up quickly by the stored hash.

   </details>

2. <!-- q: open id="499793bd" -->
   A thief copies Ada's refresh token. Ada's app refreshes first. What happens when the thief tries to use it?

   <details><summary>Answer</summary>

   Ada's refresh marked that token used and gave her a new one. The thief's attempt finds a used token (`markUsed` returns false), so it's treated as theft: every refresh token for Ada is revoked and the thief gets `401 refresh-token-reused`. Ada logs in again with her password; the thief can't.

   </details>

3. <!-- q: mcq id="95f50833" -->
   Someone decodes their access token, changes `"role":"customer"` to `"role":"admin"`, and sends it. What happens?

   - [x] `401 invalid-token`: the signature no longer matches, so the decoder refuses it
   - [ ] They become an admin until the token expires
   - [ ] `400`, because the role isn't in the schema
   - [ ] It works until the next refresh

   <details><summary>Answer</summary>

   The signature no longer matches the changed payload, so `decoder.decode` throws a `JwtException`, folded into `InvalidTokenException`. Without the secret, nobody can sign the changed token.

   </details>

4. <!-- q: open id="3e6f6c28" -->
   Why does login run `matches` against a dummy hash when there's no user with that email?

   <details><summary>Answer</summary>

   So "no such email" and "wrong password" take the same time. Otherwise an attacker could time the answers and learn which emails have accounts.

   </details>

5. <!-- q: exact id="7a084ff7" answer="900" -->
   An access token lasts 15 minutes. What number does the login response give as `expiresIn`, in seconds?

   <details><summary>Answer</summary>

   15 × 60 = 900 — `AccessTokens.ACCESS_TOKEN_SECONDS`, the same constant the signer stamps into `exp`.

   </details>

6. <!-- q: mcq id="f24fb827" -->
   A token arrives whose header says `"alg":"none"` with an empty signature. The decoder was built with `.macAlgorithm(MacAlgorithm.HS256)`. What happens?

   - [x] The decoder refuses it before claims are read: only HS256 is accepted
   - [ ] It verifies, because the payload is well-formed JSON
   - [ ] It verifies only on routes that allow anonymous callers
   - [ ] Spring upgrades it to HS256 automatically

   <details><summary>Answer</summary>

   Pinning the decoder's algorithm is the check: `none`-algorithm tokens are refused at decode time, never reaching the issuer/audience/role parse in `verify`.

   </details>

## Practice
<!-- bite: 7af114aa-3fb3-4ab2-886b-38d0f5964be7 -->

1. In a scratch test, sign an access token for user 1 with `AccessTokens`, then split it at the dots and base64url-decode the middle part.
2. Change one character of the token and call `verify`. Then encode one password twice with the delegating encoder from part 1 and print both texts.

**Done when** the decoded middle shows the user id and role in plain JSON (which is why secrets never go in a JWT), the changed token is refused as `invalid-token`, and the two encoded texts differ while both `matches` the right password.

## Before moving on
<!-- bite: 04413393-cf28-4115-83ff-26d68b70411e -->

We can sign up, log in, refresh with rotation, catch a stolen refresh token, and log out, all inside the auth service.

But no route calls it, and no request carries a user yet. `POST /orders` still has no idea who's ordering.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3: The Current User and the Routes]]. A filter that attaches the current user to every request, a gate interceptor for the routes that need one, and the auth routes themselves.

## Related
<!-- bite: 838851e2-0c2a-48c7-b046-6ff0b0ce83bf -->

- [[backend/07-auth/03-authentication-3/index|Authentication 3]] in the core: signed tokens in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Previous: Authentication 1]]

## About this lesson
<!-- bite: 8ad421b7-6872-4c2c-8861-02fe6cb57542 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/026-authentication-2|Authentication 2: Access and Refresh Tokens]]. Written from that lesson in Spring idiom (Spring's JOSE support — `spring-security-oauth2-jose` over Nimbus — chosen aloud over a standalone JWT library, HS256 pinned on the decoder with issuer/audience checked in `verify`, refresh tokens as JDK `SecureRandom` values hashed with SHA-256, the guarded `markUsed` statement from Data with PostgreSQL 3 reused as the rotation claim), against the part-1 tables and encoder bean, and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 (including stub JOSE/encoder/config classes), and the token arithmetic (900 s, 30 days), the SHA-256 hex length and the route counts were modelled in the batch diagram script — but no Maven resolution, no Nimbus signing or decoding, no builder spelling and no HTTP answer was observed, there being no Spring jars locally and no network installs; the JOSE builder/constructor names (`JwtClaimsSet.builder`, `JwsHeader.with`, `JwtEncoderParameters.from`, `ImmutableSecret`, `NimbusJwtDecoder.withSecretKey(...).macAlgorithm(...)`) and the Boot parent's management of the JOSE artifact's version head this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate → Advanced. Lesson 28, part 2 of 3 on authentication, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers JOSE signing and verification with pinned algorithm, issuer and audience, random refresh tokens stored as hashes, rotation with reuse detection, dummy-hash login timing, and password-hash upgrading on login.
