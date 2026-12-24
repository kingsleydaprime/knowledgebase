---
id: 779e0f6b-f40c-414d-9072-5a807c0df484
---

# Authentication 2: Access and Refresh Tokens

**An access token is a short-lived signed text the phone sends with every request; a refresh token is a long-lived, single-use secret it sends only to get a new access token.**

## Before you start
<!-- bite: 3d835a91-f0a9-4894-9bbe-9b6252d3952a -->

You should have the password encoder, the `users` and `refresh_tokens` tables and the `User` and `Role` types from [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Authentication 1]].

After this lesson you will be able to:

1. Sign an access token, and refuse every token you didn't sign.
2. Make refresh tokens that work once, and notice when a stolen one is used.
3. Write sign-up, login, refresh and logout, without letting a crowd of logins crash the server.

## What access and refresh tokens are
<!-- bite: e60547c7-94af-4c3c-9bc1-7ffa1a2f1a65 -->

Remember the wristband and the card from part 1? The wristband lasts until evening, and the card gets you a new wristband without showing your face again.

So how does Mama know a wristband is really hers, and not one Bayo made at home? She stamps it with a stamp only she has. Our server does the same: it **signs** the access token with a secret key. And how does Ada's phone stay logged in for weeks, when each access token lasts only 15 minutes? It hands in the card, the refresh token, and gets a fresh pair.

This is part 2 of 3. We write everything behind the login. Part 3 adds the routes that use it.

## Where we stopped
<!-- bite: b403cf78-3161-48a9-83b4-a2c1d29cbe49 -->

Part 1 left us with a way to store passwords, and empty tables. It also left us with a promise. Hashing one password needs 64 MB of memory, so many logins at once could crash the app. We said part 2 would put a limit on it, in the same lesson that writes the login. That is Step 3.

## Terms used in this lesson
<!-- bite: 65b7a1c4-27d0-4458-9ac1-30f6a68d9aa9 -->

1. **JWT**: This stands for **JSON Web Token**. It's a small piece of information ("user 42, customer, until 3 pm") with a signature on it.
2. **Claim**: This is one fact inside a JWT, like `"role": "customer"`.
3. **Signature**: This is a code worked out from the token's text and our secret key. Change one letter of the text and the code no longer fits.
4. **Rotation**: This means giving out a new refresh token every time one is used, so each works only once.
5. **Semaphore**: This is a counter of free places. You take a place before you start and give it back when you finish. If none is free, you wait.

## Step 1: the signing library and the secret key
<!-- bite: d005ba1e-e0bc-4331-bd1b-dbd969ace204 -->

Signing needs a library. Spring Security has one, and Boot already knows which version to use, so we give none. Add it to `pom.xml`, next to `spring-security-crypto`:

```xml
<dependency>
    <groupId>org.springframework.security</groupId>
    <artifactId>spring-security-oauth2-jose</artifactId>
</dependency>
```

The key is a long random text. Make one, and keep it for this terminal:

```bash
export JWT_SECRET="$(openssl rand -base64 48)"
```

Anyone who has this key can make a token for any user, even an admin. So treat it like the database password: it never goes into git. The app reads it from the environment, through this line in `application.properties`:

```properties
mama.put.jwt-secret=${JWT_SECRET:}
```

Our tests need a key too. Give them a fake one in a new file, `src/test/resources/config/application.properties`:

```properties
mama.put.jwt-secret=only-for-tests-0123456789-0123456789
```

Mind the `config` folder. Spring reads that file *as well as* the main one. Without the folder, the test file would hide the main one, and the database settings would be gone.

`auth/AccessTokensConfig.java` builds the signer and the checker from the key:

```java
package com.mamaput.mamaput.auth;

import java.nio.charset.StandardCharsets;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

@Configuration
public class AccessTokensConfig {

    @Bean
    public AccessTokens accessTokens(@Value("${mama.put.jwt-secret}") String secret) {
        if (secret.length() < 32) {
            throw new IllegalStateException("JWT_SECRET must be set, and at least 32 characters long");
        }
        SecretKey key = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        return new AccessTokens(
                NimbusJwtEncoder.withSecretKey(key).algorithm(MacAlgorithm.HS256).build(),
                NimbusJwtDecoder.withSecretKey(key).macAlgorithm(MacAlgorithm.HS256).build());
    }
}
```

If the key is missing or short, the app refuses to start: `JWT_SECRET must be set, and at least 32 characters long`. That's better than starting with a key that somebody can guess.

## Step 1: sign a token, and check one
<!-- bite: c132df3f-cd54-4de7-8587-bdf2379997c0 -->

`auth/AuthUser.java` is what we learn from a token: who, and which role.

```java
package com.mamaput.mamaput.auth;

public record AuthUser(long id, Role role) {
}
```

`auth/AccessTokens.java` signs and checks:

```java
package com.mamaput.mamaput.auth;

import java.time.Instant;
import java.util.List;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.JwtException;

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
                .expiresAt(now.plusSeconds(ACCESS_TOKEN_SECONDS))
                .build();
        JwsHeader header = JwsHeader.with(MacAlgorithm.HS256).build();
        return encoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
    }

    public AuthUser verify(String token) {
        try {
            Jwt jwt = decoder.decode(token);   // checks the algorithm, the signature and the expiry
            // Not jwt.getIssuer(): that one only accepts a web address, and ours is a plain name.
            if (!ISSUER.equals(jwt.getClaimAsString("iss")) || !jwt.getAudience().contains(AUDIENCE)) {
                throw new InvalidTokenException();
            }
            return new AuthUser(Long.parseLong(jwt.getSubject()), Role.of(jwt.getClaimAsString("role")));
        } catch (JwtException | IllegalArgumentException | NullPointerException ex) {
            throw new InvalidTokenException();   // refused, or a claim is missing or has the wrong shape
        }
    }
}
```

Whatever is wrong with a token, the caller hears the same thing. `auth/InvalidTokenException.java`:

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

A token is three parts with dots between them. We signed one for Ada and decoded the first two parts:

```text
{"kid":"ROWYjGt6ozJj3A4CpsUZtLozmkFaZ8gXThJYIgCr4UY","alg":"HS256"}
{"iss":"mama-put-api","sub":"1","aud":"mama-put-app","role":"customer","exp":1798119820,"iat":1798118920}
```

The third part is the signature. Notice that we read the other two without any key. **A JWT is signed, not encrypted.** Anybody holding it can read it, so a user id and a role are fine in there, and a secret never is.

## Step 1: what the check refuses
<!-- bite: 78a9eee1-4536-4585-9761-2cd188dfe46b -->

`verify` asks four questions, and each one closes a real hole:

1. **Is it signed the way we sign?** We accept `HS256` and nothing else. Some old libraries accepted a token that said `"alg": "none"`, which means "no signature, trust me".
2. **Does the signature fit?** If Ada changes `customer` to `admin`, it doesn't.
3. **Is it still in time?** The decoder looks at `exp`. It allows one extra minute, because two computers' clocks are never exactly the same.
4. **Did *we* make it, for *this* app?** `iss` is who made it, and `aud` is who it's for. When we have a second service with its own tokens, this stops one service's token from opening the other.

One trap in that code: `Jwt` has a `getIssuer()` method, but it only accepts a web address. Ours is the plain name `mama-put-api`, so we read the claim as text instead.

Save this as `AccessTokensTest.java` in the `auth` test folder. It tries to cheat in every one of those ways:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Base64;
import java.util.List;
import java.util.function.Consumer;
import javax.crypto.spec.SecretKeySpec;
import org.junit.jupiter.api.Test;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

class AccessTokensTest {

    private static final String SECRET = "a-test-secret-of-at-least-32-characters";

    private final AccessTokens tokens = new AccessTokensConfig().accessTokens(SECRET);

    @Test
    void readsBackWhatItSigned() {
        AuthUser ada = new AuthUser(42, Role.CUSTOMER);
        assertEquals(ada, tokens.verify(tokens.sign(ada)));
    }

    @Test
    void refusesAChangedToken() {
        String[] parts = tokens.sign(new AuthUser(42, Role.CUSTOMER)).split("\\.");
        String payload = new String(Base64.getUrlDecoder().decode(parts[1]), StandardCharsets.UTF_8);
        String asAdmin = base64(payload.replace("customer", "admin"));
        refused(parts[0] + "." + asAdmin + "." + parts[2]);
        refused(base64("{\"alg\":\"none\"}") + "." + asAdmin + ".");
        refused("jollof");
    }

    @Test
    void refusesOurSignatureWithTheWrongClaims() {
        assertEquals(42, tokens.verify(signed(claims -> { })).id());   // the claims below are the only difference
        refused(signed(claims -> claims.issuer("okada-riders")));
        refused(signed(claims -> claims.audience(List.of("okada-app"))));
        refused(signed(claims -> claims.claims(all -> all.remove("aud"))));
        refused(signed(claims -> claims.subject("ada")));
        refused(signed(claims -> claims.claim("role", "boss")));
        refused(signed(claims -> claims.issuedAt(Instant.now().minusSeconds(1000))
                .expiresAt(Instant.now().minusSeconds(100))));
    }

    @Test
    void refusesAShortSecret() {
        assertThrows(IllegalStateException.class, () -> new AccessTokensConfig().accessTokens("jollof123"));
    }

    private void refused(String token) {
        assertThrows(InvalidTokenException.class, () -> tokens.verify(token));
    }

    private static String base64(String text) {
        return Base64.getUrlEncoder().withoutPadding().encodeToString(text.getBytes(StandardCharsets.UTF_8));
    }

    /** A token signed with our own secret, with some of its claims changed. */
    private static String signed(Consumer<JwtClaimsSet.Builder> change) {
        JwtClaimsSet.Builder claims = JwtClaimsSet.builder()
                .issuer(AccessTokens.ISSUER).audience(List.of(AccessTokens.AUDIENCE))
                .subject("42").claim("role", "customer")
                .expiresAt(Instant.now().plusSeconds(900));
        change.accept(claims);
        var key = new SecretKeySpec(SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        return NimbusJwtEncoder.withSecretKey(key).build().encode(JwtEncoderParameters.from(
                JwsHeader.with(MacAlgorithm.HS256).build(), claims.build())).getTokenValue();
    }
}
```

## Step 2: refresh tokens
<!-- bite: 7fd894cb-ee1e-44bf-8562-68a171ee539d -->

A refresh token carries no information. It only has to be impossible to guess, so it's 32 random bytes. `auth/RefreshTokens.java` makes one, and hashes it for storing:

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

Wait, didn't part 1 say never to use a fast hash like SHA-256? For **passwords**, yes, because people choose passwords that can be guessed. Nobody can guess 32 random bytes, however fast the hash is. And a fast hash without salt always gives the same answer, so we can find the token in the table by its hash.

`auth/RefreshToken.java` is one row of the table:

```java
package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;

public record RefreshToken(long id, long userId, String tokenHash,
                           OffsetDateTime expiresAt, OffsetDateTime usedAt,
                           OffsetDateTime revokedAt) {
}
```

and `auth/RefreshTokensRepository.java` is what we can do with it:

```java
package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;
import java.util.Optional;

public interface RefreshTokensRepository {

    void create(long userId, String tokenHash, OffsetDateTime expiresAt);

    Optional<RefreshToken> findByHash(String tokenHash);

    /** Only an unused token can become used. False means somebody used it before. */
    boolean markUsed(long id);

    void revokeAllForUser(long userId);
}
```

On PostgreSQL, in `auth/PgRefreshTokensRepository.java`:

```java
package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgRefreshTokensRepository implements RefreshTokensRepository {

    private final NamedParameterJdbcTemplate jdbc;

    public PgRefreshTokensRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void create(long userId, String tokenHash, OffsetDateTime expiresAt) {
        jdbc.update("INSERT INTO refresh_tokens (user_id, token_hash, expires_at) "
                        + "VALUES (:userId, :tokenHash, :expiresAt)",
                Map.of("userId", userId, "tokenHash", tokenHash, "expiresAt", expiresAt));
    }

    @Override
    public Optional<RefreshToken> findByHash(String tokenHash) {
        return jdbc.query(
                "SELECT id, user_id, token_hash, expires_at, used_at, revoked_at "
                        + "FROM refresh_tokens WHERE token_hash = :tokenHash",
                Map.of("tokenHash", tokenHash),
                (rs, rowNum) -> new RefreshToken(
                        rs.getLong("id"),
                        rs.getLong("user_id"),
                        rs.getString("token_hash"),
                        rs.getObject("expires_at", OffsetDateTime.class),
                        rs.getObject("used_at", OffsetDateTime.class),
                        rs.getObject("revoked_at", OffsetDateTime.class))).stream().findFirst();
    }

    @Override
    public boolean markUsed(long id) {
        int changed = jdbc.update(
                "UPDATE refresh_tokens SET used_at = now() WHERE id = :id AND used_at IS NULL",
                Map.of("id", id));
        return changed == 1;
    }

    @Override
    public void revokeAllForUser(long userId) {
        jdbc.update("UPDATE refresh_tokens SET revoked_at = now() "
                + "WHERE user_id = :userId AND revoked_at IS NULL", Map.of("userId", userId));
    }
}
```

Look at `markUsed`. It's the last-plate trick from [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|Data with PostgreSQL 3]]. If five requests bring the same token at the same moment, only one of them finds `used_at IS NULL`. We tried it with five: one got new tokens, and four were refused.

## Step 2: the users
<!-- bite: b6a75853-03db-4ef8-89a8-4f893b0b814d -->

`auth/UsersRepository.java`:

```java
package com.mamaput.mamaput.auth;

import java.util.Optional;

public interface UsersRepository {

    Optional<User> findByEmail(String email);

    Optional<User> findById(long id);

    /** Throws EmailTakenException if the email has an account already. */
    User create(String email, String name, String passwordHash);

    Optional<User> updateRole(long id, Role role);

    void updatePasswordHash(long id, String passwordHash);
}
```

`auth/PgUsersRepository.java`:

```java
package com.mamaput.mamaput.auth;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgUsersRepository implements UsersRepository {

    private static final String COLUMNS = "id, email, name, password_hash, role";

    private final NamedParameterJdbcTemplate jdbc;

    public PgUsersRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static User toUser(ResultSet rs, int rowNum) throws SQLException {
        return new User(rs.getLong("id"), rs.getString("email"), rs.getString("name"),
                rs.getString("password_hash"), Role.of(rs.getString("role")));
    }

    @Override
    public Optional<User> findByEmail(String email) {
        return jdbc.query("SELECT " + COLUMNS + " FROM users WHERE lower(email) = lower(:email)",
                Map.of("email", email), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public Optional<User> findById(long id) {
        return jdbc.query("SELECT " + COLUMNS + " FROM users WHERE id = :id",
                Map.of("id", id), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public User create(String email, String name, String passwordHash) {
        try {
            return jdbc.queryForObject("INSERT INTO users (email, name, password_hash) "
                            + "VALUES (:email, :name, :passwordHash) RETURNING " + COLUMNS,
                    Map.of("email", email, "name", name, "passwordHash", passwordHash),
                    PgUsersRepository::toUser);
        } catch (DuplicateKeyException ex) {   // two sign-ups at once: the unique index refused the second
            throw new EmailTakenException();
        }
    }

    @Override
    public Optional<User> updateRole(long id, Role role) {
        return jdbc.query("UPDATE users SET role = :role WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", id, "role", role.wire()), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public void updatePasswordHash(long id, String passwordHash) {
        jdbc.update("UPDATE users SET password_hash = :passwordHash WHERE id = :id",
                Map.of("id", id, "passwordHash", passwordHash));
    }
}
```

The service will check whether an email is taken before it creates the account. But two sign-ups can pass that check together. Then the unique index from part 1 refuses the second one, and `create` turns that into the same friendly answer. `auth/EmailTakenException.java`:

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

### The same two, in memory

As with dishes and orders, the app also runs without the `postgres` profile, and our quick tests use that. `auth/InMemoryUsersRepository.java`:

```java
package com.mamaput.mamaput.auth;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryUsersRepository implements UsersRepository {

    private final Map<Long, User> users = new LinkedHashMap<>();

    @Override
    public synchronized Optional<User> findByEmail(String email) {
        return users.values().stream().filter(user -> user.email().equalsIgnoreCase(email)).findFirst();
    }

    @Override
    public synchronized Optional<User> findById(long id) {
        return Optional.ofNullable(users.get(id));
    }

    @Override
    public synchronized User create(String email, String name, String passwordHash) {
        if (findByEmail(email).isPresent()) {
            throw new EmailTakenException();
        }
        User user = new User(users.size() + 1, email, name, passwordHash, Role.CUSTOMER);
        users.put(user.id(), user);
        return user;
    }

    @Override
    public synchronized Optional<User> updateRole(long id, Role role) {
        return Optional.ofNullable(users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), user.passwordHash(), role)));
    }

    @Override
    public synchronized void updatePasswordHash(long id, String passwordHash) {
        users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), passwordHash, user.role()));
    }
}
```

`auth/InMemoryRefreshTokensRepository.java`:

```java
package com.mamaput.mamaput.auth;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryRefreshTokensRepository implements RefreshTokensRepository {

    private final List<RefreshToken> tokens = new ArrayList<>();
    private long nextId = 1;

    @Override
    public synchronized void create(long userId, String tokenHash, OffsetDateTime expiresAt) {
        tokens.add(new RefreshToken(nextId++, userId, tokenHash, expiresAt, null, null));
    }

    @Override
    public synchronized Optional<RefreshToken> findByHash(String tokenHash) {
        return tokens.stream().filter(token -> token.tokenHash().equals(tokenHash)).findFirst();
    }

    @Override
    public synchronized boolean markUsed(long id) {
        for (int i = 0; i < tokens.size(); i++) {
            RefreshToken token = tokens.get(i);
            if (token.id() == id && token.usedAt() == null) {
                tokens.set(i, new RefreshToken(id, token.userId(), token.tokenHash(), token.expiresAt(),
                        OffsetDateTime.now(), token.revokedAt()));
                return true;
            }
        }
        return false;
    }

    @Override
    public synchronized void revokeAllForUser(long userId) {
        tokens.replaceAll(token -> token.userId() != userId || token.revokedAt() != null ? token
                : new RefreshToken(token.id(), userId, token.tokenHash(), token.expiresAt(),
                        token.usedAt(), OffsetDateTime.now()));
    }
}
```

`synchronized` lets one thread in at a time, so here too only one request can use up a token.

## Step 3: only two hashes at a time
<!-- bite: 92447d1b-9f80-46c3-8f1f-27c1004b643c -->

Now the promise from part 1. Think of a kitchen with two burners. However many pots arrive, only two cook at once, and the others wait their turn.

`auth/LimitedPasswordEncoder.java` stands in front of the real encoder:

```java
package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.function.Supplier;
import org.springframework.security.crypto.password.PasswordEncoder;

/** Passes every hash on to another encoder, but only a few at a time. */
public class LimitedPasswordEncoder implements PasswordEncoder {

    private final PasswordEncoder encoder;
    private final Semaphore turns;
    private final Duration longestWait;

    public LimitedPasswordEncoder(PasswordEncoder encoder, int atOnce, Duration longestWait) {
        this.encoder = encoder;
        this.turns = new Semaphore(atOnce, true);   // true: first come, first served
        this.longestWait = longestWait;
    }

    @Override
    public String encode(CharSequence password) {
        return inTurn(() -> encoder.encode(password));
    }

    @Override
    public boolean matches(CharSequence password, String stored) {
        return inTurn(() -> encoder.matches(password, stored));
    }

    @Override
    public boolean upgradeEncoding(String stored) {
        return encoder.upgradeEncoding(stored);   // only reads the text, so it needs no turn
    }

    private <T> T inTurn(Supplier<T> work) {
        try {
            if (!turns.tryAcquire(longestWait.toMillis(), TimeUnit.MILLISECONDS)) {
                throw new LoginBusyException();
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new LoginBusyException();
        }
        try {
            return work.get();
        } finally {
            turns.release();
        }
    }
}
```

In `PasswordConfig`, wrap the encoder. Add these two lines under the other settings:

```java
    // Each hash needs 64 MB while it runs, so two at once need 128 MB at most.
    private static final int HASHES_AT_ONCE = 2;
    private static final Duration LONGEST_WAIT = Duration.ofSeconds(10);
```

and change the method:

```java
    @Bean
    public PasswordEncoder passwordEncoder() {
        PasswordEncoder encoder = new DelegatingPasswordEncoder("argon2", Map.of(
                "argon2", new Argon2PasswordEncoder(ARGON2_SALT_LENGTH, ARGON2_HASH_LENGTH,
                        ARGON2_PARALLELISM, ARGON2_MEMORY_KIB, ARGON2_ITERATIONS),
                "bcrypt", new BCryptPasswordEncoder()));
        return new LimitedPasswordEncoder(encoder, HASHES_AT_ONCE, LONGEST_WAIT);
    }
```

The rest of the app only ever asks for a `PasswordEncoder`, so every hash now takes a turn: sign-up, login, wrong passwords, all of them. Nobody can forget the limit, because nobody can reach the encoder behind it.

Someone who has waited 10 seconds is told to try again. That is a new kind of answer: the request was fine, and the server is busy. In `ErrorKind`, add `BUSY(503)` after `RULE_BROKEN(422)`, and create `auth/LoginBusyException.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LoginBusyException extends ApiException {

    public LoginBusyException() {
        super(ErrorKind.BUSY, "login-busy", "Many people are logging in right now. Please try again.");
    }
}
```

## Step 3: did the limit work?
<!-- bite: 5739f472-894c-4e85-8973-deca961a976f -->

We gave Java 256 MB and sent 20 logins at the same moment:

| | Logged in | Failed | Time for all 20 |
|---|---|---|---|
| Without the limit | 2 | 18, with `OutOfMemoryError` | 7.3 seconds |
| With the limit | 20 | 0 | 4.5 seconds |

It's even faster with the limit, because Java isn't fighting for memory. In part 1 we expected about 3 seconds. The real number is higher, because two hashes running side by side slow each other down a little.

**What does the limit cost us?** Waiting. And it can't tell Ada from an attacker. We sent 120 wrong logins together: 38 were answered, and 82 waited 10 seconds and got `503 login-busy`. If Ada had logged in at that moment, she might have been one of the 82. But the rest of the app kept working: `GET /menu` answered in 233 ms during the flood. So the limit turns "the whole app crashes" into "logging in is slow for a while". Stopping the flood itself is another job, and [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]] does it, with a limit on how many tries each person gets.

Save this as `LimitedPasswordEncoderTest.java` in the `auth` test folder. It uses a pretend encoder that counts, so it needs no memory and takes about a second:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.time.Duration;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class LimitedPasswordEncoderTest {

    /** Hashes nothing. It takes 50 ms, and remembers the most hashes it ever had at once. */
    static class CountingEncoder implements PasswordEncoder {

        final AtomicInteger running = new AtomicInteger();
        final AtomicInteger most = new AtomicInteger();
        final AtomicInteger finished = new AtomicInteger();

        @Override
        public String encode(CharSequence password) {
            most.accumulateAndGet(running.incrementAndGet(), Math::max);
            try {
                Thread.sleep(50);
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
            running.decrementAndGet();
            finished.incrementAndGet();
            return "hash";
        }

        @Override
        public boolean matches(CharSequence password, String stored) {
            return encode(password).equals(stored);
        }
    }

    @Test
    void neverRunsMoreThanTwoAtOnce() {
        CountingEncoder counting = new CountingEncoder();
        PasswordEncoder limited = new LimitedPasswordEncoder(counting, 2, Duration.ofSeconds(30));

        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 10; i++) {
                threads.submit(() -> limited.encode("jollof-is-life"));
                threads.submit(() -> limited.matches("jollof-is-life", "hash"));
            }
        }   // the closing bracket waits for all twenty

        assertEquals(20, counting.finished.get());
        assertEquals(2, counting.most.get());
    }

    @Test
    void refusesWhenTheWaitIsTooLong() throws Exception {
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch letGo = new CountDownLatch(1);
        PasswordEncoder stuck = new CountingEncoder() {
            @Override
            public String encode(CharSequence password) {
                started.countDown();
                try {
                    letGo.await();
                } catch (InterruptedException ex) {
                    throw new IllegalStateException(ex);
                }
                return "hash";
            }
        };
        PasswordEncoder limited = new LimitedPasswordEncoder(stuck, 1, Duration.ofMillis(20));

        try (var threads = Executors.newFixedThreadPool(1)) {
            var first = threads.submit(() -> limited.encode("jollof-is-life"));
            started.await();
            assertThrows(LoginBusyException.class, () -> limited.encode("jollof-is-life"));
            letGo.countDown();
            assertEquals("hash", first.get());
        }
        assertEquals("hash", limited.encode("jollof-is-life"));   // the turn was given back
    }
}
```

## Step 4: what the client sends and gets
<!-- bite: 79b97550-4ca7-4c51-89d9-62ee71871ceb -->

`auth/SignupRequest.java`:

```java
package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.util.Locale;

@JsonIgnoreProperties(ignoreUnknown = true)
public record SignupRequest(
        @NotBlank @Email @Size(max = 254) String email,
        @NotBlank @Size(max = 80) String name,
        @NotBlank @Size(min = 10, max = 128) String password) {

    public SignupRequest {
        email = email == null ? null : email.trim().toLowerCase(Locale.ROOT);
        name = name == null ? null : name.trim();
    }
}
```

The braces inside the record run before its values are stored, so ` Ada@Example.com ` becomes `ada@example.com` once, here, for everybody.

The password must have at least 10 characters. There's no "must contain a symbol" rule, because length protects more. It also has a **maximum** of 128, so nobody can send a password of many megabytes to keep our server busy.

The record has no `role`. If somebody adds `"role": "admin"` to their sign-up, it's ignored, and they become a customer like everyone else.

`auth/LoginRequest.java`, `auth/RefreshRequest.java`, and the answer, `auth/TokenPair.java`:

```java
package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.util.Locale;

@JsonIgnoreProperties(ignoreUnknown = true)
public record LoginRequest(
        @NotBlank @Size(max = 254) String email,
        @NotBlank @Size(max = 128) String password) {

    public LoginRequest {
        email = email == null ? null : email.trim().toLowerCase(Locale.ROOT);
    }
}
```

```java
package com.mamaput.mamaput.auth;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

@JsonIgnoreProperties(ignoreUnknown = true)
public record RefreshRequest(@NotBlank @Size(max = 200) String refreshToken) {
}
```

```java
package com.mamaput.mamaput.auth;

public record TokenPair(String accessToken, String refreshToken, int expiresIn) {
}
```

`expiresIn` is in seconds. The phone uses it to know when to ask for a new token.

## Step 4: the auth service
<!-- bite: 18306eb4-ee1e-44bf-8562-68a171ee539d -->

Two more refusals first. `auth/WrongEmailOrPasswordException.java` and `auth/InvalidRefreshTokenException.java`:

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

And `auth/AuthService.java`, which brings everything together:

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

Don't put `@Transactional` on these methods. In `refresh`, throwing the exception would undo the `revokeAllForUser` just before it, and the thief would keep the tokens. In `login`, everyone waiting for a turn would hold on to a database connection, and we only have 10.

## Step 4: the four attacks it stops
<!-- bite: 22465fb1-c0da-4936-b73d-c84e3decd68b -->

1. **Finding out who our customers are.** "No account with that email" would tell a stranger that Ada isn't a customer. So a wrong email and a wrong password get the same answer. (Sign-up does still say when an email is taken. Many apps accept that, because the honest customer needs to know.)
2. **Finding it out with a stopwatch.** If we answered straight away for an unknown email, the quick reply would give it away. So we check the password against a **dummy hash** anyway. We timed both: 317 ms for a wrong password, 318 ms for an unknown email.
3. **Using a stolen refresh token later.** Each one works once. When Ada's phone refreshes, the copy the thief has is dead.
4. **Using a stolen refresh token first.** Then Ada's phone arrives with a token that is *already used*. Two people have it, and we can't tell who is who. So we cancel **all** of that user's refresh tokens. Ada logs in again with her password, and the thief can't.

**The price of number 4.** Sometimes there's no thief. Ada's phone refreshes, the network drops, and our answer never arrives. The phone tries again with the old token, and Ada is logged out. It's annoying, but safe.

**Logging out** cancels all of that user's refresh tokens too, so logging out on one phone logs out the others. An access token that's already out keeps working until it expires, at most about 15 minutes later.

## Step 4: test the service
<!-- bite: a9b06680-5742-4a9e-8c2a-2e173478da63 -->

Save this as `AuthServiceTest.java` in the `auth` test folder:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.ApiException;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

class AuthServiceTest {

    private final PasswordEncoder encoder = new PasswordConfig().passwordEncoder();
    private final AccessTokens accessTokens =
            new AccessTokensConfig().accessTokens("a-test-secret-of-at-least-32-characters");
    private final UsersRepository users = new InMemoryUsersRepository();
    private final AuthService auth =
            new AuthService(users, new InMemoryRefreshTokensRepository(), accessTokens, encoder);

    private TokenPair signUpAda() {
        return auth.signup(new SignupRequest(" Ada@Example.com ", "Ada", "jollof-is-life"));
    }

    private void refused(String code, Runnable work) {
        assertEquals(code, assertThrows(ApiException.class, work::run).code());
    }

    @Test
    void signsUpAndLogsIn() {
        AuthUser ada = accessTokens.verify(signUpAda().accessToken());
        assertEquals(new AuthUser(1, Role.CUSTOMER), ada);
        assertEquals(ada, accessTokens.verify(
                auth.login(new LoginRequest("ADA@example.com", "jollof-is-life")).accessToken()));

        refused("email-taken", this::signUpAda);
        refused("wrong-email-or-password", () -> auth.login(new LoginRequest("ada@example.com", "wrong-password")));
        refused("wrong-email-or-password", () -> auth.login(new LoginRequest("bayo@example.com", "jollof-is-life")));
    }

    @Test
    void aRefreshTokenWorksOnce() {
        String first = signUpAda().refreshToken();
        String second = auth.refresh(first).refreshToken();
        assertNotEquals(first, second);

        refused("refresh-token-reused", () -> auth.refresh(first));
        refused("invalid-refresh-token", () -> auth.refresh(second));   // the theft alarm ended this one too
        refused("invalid-refresh-token", () -> auth.refresh("made-up"));
    }

    @Test
    void loggingOutEndsTheRefreshToken() {
        String token = signUpAda().refreshToken();
        auth.logout(token);
        refused("invalid-refresh-token", () -> auth.refresh(token));
    }

    @Test
    void loggingInUpgradesAnOldHash() {
        users.create("bayo@example.com", "Bayo", "{bcrypt}" + new BCryptPasswordEncoder().encode("amala-forever"));
        auth.login(new LoginRequest("bayo@example.com", "amala-forever"));
        assertTrue(users.findByEmail("bayo@example.com").orElseThrow().passwordHash().startsWith("{argon2}"));
        auth.login(new LoginRequest("bayo@example.com", "amala-forever"));
    }
}
```

Also add one line at the start of the test in `PasswordConfigTest`, with an import for `assertInstanceOf`. It fails if anybody removes the limit:

```java
        assertInstanceOf(LimitedPasswordEncoder.class, encoder);
```

Run them all:

```bash
./mvnw test -Dtest='AccessTokensTest,LimitedPasswordEncoderTest,AuthServiceTest,PasswordConfigTest'
```

## Seeing the two tokens
<!-- bite: 03613d51-a06e-46a6-aee0-2533ec5b0b9b -->

Follow one refresh token, number 1, from the login until somebody uses it a second time.

![The life of a refresh token. Login gives an access token for 15 minutes and refresh token 1. Sending refresh token 1 the first time marks it used and gives a new access token and refresh token 2. Sending refresh token 1 a second time means two people have it, so every refresh token of that user is cancelled and the answer is 401 refresh-token-reused.](../../../images/sb5-token-refresh.svg)

## The Java in this lesson
<!-- bite: 278c4461-148f-4312-be8a-e3edbdbfbce5 -->

1. **`implements PasswordEncoder` around another `PasswordEncoder`**: The class has the same methods as the thing it holds, and adds something on the way. This is called a **decorator**. Nothing else in the app has to change.
2. **`tryAcquire(...)` and `release()`**: Take a place, waiting at most this long, and give it back. `release` sits in `finally`, so the place comes back even when the hash fails. Without that, two failures would close the login for good.
3. **`Supplier<T>`**: This is a piece of work handed over as a value: `() -> encoder.encode(password)`. It lets `inTurn` wrap both `encode` and `matches`.
4. **`catch (A | B | C ex)`**: One `catch` for three kinds of exception. A missing claim, a broken number and a bad signature all become `InvalidTokenException`.
5. **`SecureRandom`**: This is the random generator for secrets. Plain `Random` can be predicted.
6. **`Locale.ROOT` in `toLowerCase`**: Some languages lower-case letters differently. In Turkish, `I` doesn't become `i`. `ROOT` means "the same everywhere".

## Your project so far
<!-- bite: e1becc2c-e39a-4d61-9f13-bbb3b4a29f57 -->

```text
mama-put/
├── pom.xml                                       ← + spring-security-oauth2-jose
└── src/
    ├── main/
    │   ├── resources/application.properties      ← + mama.put.jwt-secret
    │   └── java/com/mamaput/mamaput/
    │       ├── shared/ErrorKind.java             ← + BUSY(503)
    │       └── auth/
    │           ├── PasswordConfig.java           ← two hashes at a time
    │           ├── LimitedPasswordEncoder.java   ← NEW
    │           ├── AccessTokens.java · AccessTokensConfig.java · AuthUser.java        ← NEW
    │           ├── RefreshTokens.java · RefreshToken.java                             ← NEW
    │           ├── RefreshTokensRepository.java · Pg… · InMemory…                     ← NEW
    │           ├── UsersRepository.java · Pg… · InMemory…                             ← NEW
    │           ├── SignupRequest · LoginRequest · RefreshRequest · TokenPair          ← NEW
    │           ├── AuthService.java              ← NEW: sign-up, login, refresh, logout
    │           └── five …Exception.java files    ← NEW
    └── test/
        ├── resources/config/application.properties   ← NEW: a fake key for tests
        └── java/com/mamaput/mamaput/auth/
            ├── AccessTokensTest · LimitedPasswordEncoderTest · AuthServiceTest        ← NEW
            └── PasswordConfigTest.java               ← + checks the limit is there
```

No route calls the service yet. Part 3 adds them.

## Common pitfalls
<!-- bite: 88cf99dd-e3ff-4672-8951-62d8c3a4ab15 -->

1. **Saying "no account with that email".** Give one answer for both mistakes, and take the same time over both.
2. **Putting secrets in a JWT.** Anybody holding it can read it.
3. **Checking only the signature.** Pin the algorithm, and check who made the token and who it's for.
4. **Access tokens that last for days.** A stolen one works until it expires. Keep it short, and refresh.
5. **Storing refresh tokens as they are.** Store the hash. The token itself lives only on the phone.
6. **Waiting for ever for a turn.** Without a longest wait, a crowd just makes an endless queue. After 10 seconds, say "try again".
7. **Forgetting `JWT_SECRET` in a new terminal.** `export` lasts only for that terminal. A new key also makes all the old access tokens invalid.

## Check your understanding
<!-- bite: 04c3889d-9729-4f73-a2ca-9f0af06a6db0 -->

Try each one before you open the answer.

1. <!-- q: open id="3a5c416c" -->
   Why does Mama Put use argon2 for passwords but plain SHA-256 for refresh tokens?

   <details><summary>Answer</summary>

   People choose passwords that can be guessed, so each guess must be slow and expensive. A refresh token is 32 random bytes, which nobody can guess however fast the hash is. A fast hash also lets us find the token in the table by its hash.

   </details>

2. <!-- q: open id="499793bd" -->
   A thief copies Ada's refresh token. Ada's phone refreshes first. What happens when the thief tries to use his copy?

   <details><summary>Answer</summary>

   Ada's refresh marked that token as used and gave her a new one. The thief brings a used token, so we treat it as theft: all of Ada's refresh tokens are cancelled, and he gets `401 refresh-token-reused`. Ada logs in again with her password. The thief can't.

   </details>

3. <!-- q: mcq id="95f50833" -->
   Someone decodes their access token, changes `"role":"customer"` to `"role":"admin"`, and sends it. What happens?

   - [x] `401 invalid-token`: the signature no longer fits the text
   - [ ] They become an admin until the token expires
   - [ ] `400`, because the role isn't allowed in the request
   - [ ] It works until the next refresh

   <details><summary>Answer</summary>

   The signature was worked out from the old text. For the new text you need a new signature, and only somebody with our secret key can make one.

   </details>

4. <!-- q: open id="3e6f6c28" -->
   Why does login check the password against a dummy hash when there's no user with that email?

   <details><summary>Answer</summary>

   So that "no such email" and "wrong password" take the same time. Otherwise a stranger could time the answers and find out which emails have accounts.

   </details>

5. <!-- q: exact id="7a084ff7" answer="900" -->
   An access token lasts 15 minutes. What number does the login response give as `expiresIn`, in seconds?

   <details><summary>Answer</summary>

   15 × 60 = 900.

   </details>

6. <!-- q: mcq id="f24fb827" -->
   A token arrives whose first part says `"alg":"none"`, with no signature. The decoder was built with `.macAlgorithm(MacAlgorithm.HS256)`. What happens?

   - [x] It's refused, because only HS256 is accepted
   - [ ] It's accepted, because the JSON is correct
   - [ ] It's accepted on routes that need no login
   - [ ] Spring signs it with HS256 for us

   <details><summary>Answer</summary>

   The token doesn't get to choose how it's checked. We decide: HS256, or refused.

   </details>

7. <!-- q: mcq id="b7d04c51" -->
   Only two passwords may be hashed at once, and each hash needs 64 MB. Fifty people log in at the same moment. How much memory do the hashes need at most?

   - [x] 128 MB
   - [ ] 64 MB
   - [ ] 3,200 MB
   - [ ] It depends on how long the passwords are

   <details><summary>Answer</summary>

   Two at a time × 64 MB = 128 MB, however many people are waiting. Without the limit it could reach 50 × 64 = 3,200 MB.

   </details>

## Practice
<!-- bite: 7af114aa-3fb3-4ab2-886b-38d0f5964be7 -->

1. In a test, sign a token for user 1 and print it. Split it at the dots, and decode the middle part with `Base64.getUrlDecoder()`. Read what anybody could read.
2. In `LimitedPasswordEncoderTest`, change the first test to allow 3 at once. What will the failure say? Guess, then run it. Put it back.
3. Delete the line `refreshTokens.revokeAllForUser(record.userId());` from `refresh`, and run `AuthServiceTest`. Which test notices, and which attack is open again? Put it back.

**Done when** you have read the role inside your own token, both failures said what you expected, and all the tests pass again.

## Before moving on
<!-- bite: 04413393-cf28-4115-83ff-26d68b70411e -->

We can sign up, log in, refresh, catch a stolen refresh token and log out, and a crowd of logins can't crash us.

But no route calls any of it. `POST /orders` still has no idea who is ordering.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3: The Current User and the Routes]]. We read the token on every request, and give the routes the user it belongs to.

## Related
<!-- bite: 838851e2-0c2a-48c7-b046-6ff0b0ce83bf -->

- [[backend/07-auth/03-authentication-3/index|Authentication 3]] in the core: signed tokens in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|Previous: Authentication 1]]

## About this lesson
<!-- bite: 8ad421b7-6872-4c2c-8861-02fe6cb57542 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 (Spring Security 7.2.1), Java 21.0.13 and PostgreSQL 18.6. All the tests here pass, and the numbers are from real runs: 20 logins at once with Java limited to 256 MB, with and without the limit, and 120 wrong logins through the routes of part 3. The PostgreSQL repositories were tested through those routes too. Practice tasks 2 and 3 were run; task 1 was done with a small script, not in a test.
- **Level:** Intermediate. Lesson 28, part 2 of 3 on authentication, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers signing and checking JWTs, refresh tokens with rotation and reuse detection, the dummy hash, upgrading old password hashes, and limiting how many passwords are hashed at once.
