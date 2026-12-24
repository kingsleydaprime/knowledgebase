---
id: 021880e3-91f3-41a0-9e35-6ee854e4ff1b
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.**

## Before you start
<!-- bite: fa37ebe6-61b0-4843-a67f-64f91d902d43 -->

You should have the documented v1 and v2 API from [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]], on Postgres, with Flyway at `V005`.

After this lesson you will be able to:

1. Store passwords safely with a delegating password encoder, so even a stolen database doesn't give away anyone's password — and say why argon2 through Spring Security Crypto, not BCrypt alone.
2. Explain sessions and tokens, choose between them for this API, and say why the full security starter is not added.
3. Create the users and refresh-token tables that the rest of authentication needs.

## What authentication is
<!-- bite: fc5bc4bb-3e62-424c-96f5-34e647ca9278 -->

Our API's only lock is one shared key, `jollof123`, that every cook knows and that never expires. So how does a backend find out *who* is calling, and keep passwords safe even if the database is stolen? Every app you've ever logged into does this. You type your email and password once, and after that the app just *knows* it's you, on every screen, for days, until you log out or it asks you to log in again.

This is part 1 of 3. Here we store passwords properly, choose between sessions and tokens, and create the tables. Part 2 signs and refreshes tokens; part 3 puts the logged-in user on every request.

## Where we stopped
<!-- bite: 96433db9-cb96-4751-b1dc-900c9b11be19 -->

API Docs with OpenAPI 2 ended by looking at our only "security": `X-Staff-Key: jollof123`, still guarding the menu write routes through `KitchenOnlyInterceptor` (widened in Versioning 2 to cover every mount).

1. It's **one shared secret**. Every cook knows it. When a cook leaves, every other cook needs a new key.
2. It **never expires**. Anyone who sees it once, in a log or over a shoulder, has it forever.
3. **Customers have no accounts.** Anyone can place an order, and nothing records whose order it is.

From this lesson, every order belongs to a customer, and the API knows which customer is calling. (Who is *allowed* to do what, like "only staff can change the menu" and "you can only see your own orders", is authorization. Here we first need to know who's who.)

## Think of it like this
<!-- bite: ea304c49-7a0b-4b1e-a37c-e012c6f72a7c -->

When you first join Mama Put's regulars, you show your face and give your name (signing up). She writes you in her book. Next time, you show your face again and she checks the book (logging in).

But showing your face for every single plate would be slow. So once she recognises you, she gives you a **wristband** for the day. Every time you order, you just show the wristband. It's only good until evening (it **expires**), so if you lose it, nobody can use it for long.

At the end of the day, you can trade your wristband for a fresh one without showing your face again, as long as you also hand in a special **token card** she gave you. Each card can only be traded once.

The wristband is an **access token**. The card is a **refresh token**.

**Where the picture stops working.** Mama can see if someone else is wearing your wristband. A server can't: whoever holds a valid token *is* you, as far as the server knows. That's why tokens expire quickly and must be kept secret.

## Terms used in authentication
<!-- bite: a91af445-e082-4976-a76f-1601a07b31e0 -->

1. **Authentication**: This is also written **authn**. It's proving who you are. Logging in is authentication.
2. **Authorization**: This is also written **authz**. It's deciding what you're allowed to do, once we know who you are. That's Authorization 1 and 2.
3. **Credential**: This is the thing you prove yourself with. Here, an email and a password.
4. **Password hash**: This is a scrambled version of a password, made by a one-way function. You can check a password against it, but you can't turn it back into the password. We store hashes, **never** passwords.
5. **Session**: This is a record the *server* keeps saying "this browser belongs to Ada", with a random session ID that the browser sends back, usually in a cookie. In servlet terms it is an `HttpSession` the container keeps.
6. **Token**: This is a piece of text the *client* keeps and sends with every request, usually in the `Authorization: Bearer <token>` header.

## Step 1: never store passwords — and choose the encoder out loud
<!-- bite: d95a9fd6-56b1-414f-b56e-97b0f91d2299 -->

Everything here rests on one rule: **if your database is stolen, nobody's password should come with it.** People reuse passwords. If Ada's Mama Put password also opens her email, a leak from us can empty her bank account.

So we store a **hash**, and not just any hash. SHA-256 is built to be fast, and a fast hash helps a thief try billions of guesses. A password hash like **argon2** is slow on purpose, and needs a lot of memory for every guess. It also mixes in a random **salt**, so two people with the same password get different hashes.

Which hash should we pick? Spring's crypto library offers two good ones:

1. **argon2id, our choice.** It costs an attacker time *and* memory, and has no awkward length limit.
2. **BCrypt.** It's older, trusted, and what most Spring tutorials use. But it only looks at the first 72 bytes of a password. Spring now refuses to hash a longer one: `password cannot be more than 72 bytes`.

We'll use a **`DelegatingPasswordEncoder`**. It writes the name of the hash in front of each stored password, like `{argon2}...`. So the app can still check old `{bcrypt}` passwords, while every new one uses argon2.

Add two libraries to `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.security</groupId>
    <artifactId>spring-security-crypto</artifactId>
</dependency>
<dependency>
    <groupId>org.bouncycastle</groupId>
    <artifactId>bcprov-jdk18on</artifactId>
    <version>1.86</version>
</dependency>
```

Boot picks the version of the first. The second, Bouncy Castle, does the argon2 calculation. Boot doesn't manage it, so we give the version that Spring Security 7.2.1 itself is built with. If you leave it out, the project compiles, then fails with `NoClassDefFoundError` the first time it hashes a password.

Now `auth/PasswordConfig.java`, in a new `auth/` package:

```java
package com.mamaput.mamaput.auth;

import java.util.Map;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.argon2.Argon2PasswordEncoder;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.DelegatingPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class PasswordConfig {

    // Higher numbers make every guess slower, and every login too.
    private static final int ARGON2_SALT_LENGTH = 16;
    private static final int ARGON2_HASH_LENGTH = 32;
    private static final int ARGON2_PARALLELISM = 4;
    private static final int ARGON2_MEMORY_KIB = 65536;
    private static final int ARGON2_ITERATIONS = 3;

    @Bean
    public PasswordEncoder passwordEncoder() {
        return new DelegatingPasswordEncoder("argon2", Map.of(
                "argon2", new Argon2PasswordEncoder(ARGON2_SALT_LENGTH, ARGON2_HASH_LENGTH,
                        ARGON2_PARALLELISM, ARGON2_MEMORY_KIB, ARGON2_ITERATIONS),
                "bcrypt", new BCryptPasswordEncoder()));
    }
}
```

A stored password then looks like this:

```text
{argon2}$argon2id$v=19$m=65536,t=3,p=4$eUjUGmCrRzd4CdQAqKuFcQ$AHfuDT7NyUTqdOSS/tUXckWhkY8NDDmTxtKD2vWg1ZI
```

Read it from the left: the hash's name, the settings (65536 KiB is 64 MB of memory, 3 passes, 4 lanes), the salt, and the hash itself. Everything needed to check a password later is inside the text.

This test shows how it behaves. Save it as `PasswordConfigTest.java` in the `auth` test folder:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class PasswordConfigTest {

    private final PasswordEncoder encoder = new PasswordConfig().passwordEncoder();

    @Test
    void storesASlowSaltedHash() {
        String stored = encoder.encode("jollof-is-life");

        assertTrue(stored.startsWith("{argon2}$argon2id$v=19$m=65536,t=3,p=4$"));
        assertNotEquals(stored, encoder.encode("jollof-is-life"));
        assertTrue(encoder.matches("jollof-is-life", stored));
        assertFalse(encoder.matches("jollof-is-lyf", stored));
        assertFalse(encoder.upgradeEncoding(stored));
    }
}
```

The same password hashed twice gives two different texts, because the salt is random. `matches` still works for both, because it reads the salt from the text. `upgradeEncoding` answers "was this made with old settings?". For an old `{bcrypt}` password it says `true`, and in part 2 the login uses that to store a fresh argon2 hash.

## Seeing a password stored, and what it costs
<!-- bite: c7b81666-1c76-450e-a294-45f78eb0ddef -->

Sign-up and login side by side. The password goes in on both sides; it is never stored.

![Storing passwords with a delegating encoder: at sign-up argon2id mixes the password with a random salt into a slow one-way hash whose settings travel inside the stored text in users.password_hash; at login matches checks the typed password against that hash and an outdated hash is upgraded on the way in.](../../../images/sb5-password-hash.svg)

**Slow is the point, but we pay for it too.** On our laptop one argon2 hash took about 330 ms, and one SHA-256 about 0.0004 ms. A thief pays that price for every guess. Our server pays it for every login, even one with a wrong password.

**Memory is the bigger problem.** Each hash needs 64 MB while it runs. We gave Java 256 MB and hashed 20 passwords at once: 3 worked, and 17 failed with `OutOfMemoryError`. So an attacker wouldn't need anyone's password to hurt us. Sending many wrong logins together could be enough.

There are two ways to fix it:

1. **Let only a few hashes run at once.** Think of a kitchen with two burners: the third pot waits its turn. Two hashes at once need at most 128 MB, however many people log in. The price is waiting: if 20 people log in at the same moment, the last one waits about 3 seconds (10 turns of 330 ms).
2. **Make each hash cheaper.** Spring's own default uses 16 MB. Logins get faster, but so does each guess for a thief. And it only moves the limit: 20 hashes at 16 MB still need 320 MB.

We choose the first, because only that one puts a ceiling on memory. Part 2 adds it, in the same lesson that writes the login. Until then no route hashes a password, so nobody can use this against us.

## Step 2: sessions or tokens — and which Spring pieces?
<!-- bite: 267e9f2a-8cdd-4214-9a89-e9e1544ec7e4 -->

Once Ada has logged in, how does the next request prove it's her? Two main ways:

**Sessions.** The server creates a record ("session `a8f3...` belongs to user 42"), stores it (in the database or Redis), and gives the browser the random ID in a cookie. Every request sends the cookie, and the server looks the session up. In a servlet app the built-in spelling is `HttpSession`, kept by the container.

1. Easy to end: delete the record and that login is over, immediately.
2. Needs a lookup on every request.
3. Fits websites best, because browsers send cookies automatically.

**Tokens (JWTs).** The server signs a small message ("user 42, customer, expires 15:00") and gives it to the client. Every request sends it in a header. The server checks the signature, with no lookup.

1. No lookup per request, and any service with the key can check it, which matters when we add a second service in Splitting Out a Microservice 1.
2. Fits phone apps and other programs best.
3. Hard to end early: a signed token stays valid until it expires, even if you change your mind.

Mama Put's main client is a **phone app**, and we'll soon have more than one service. So we use tokens, and we fix their weakness by making them **short-lived**: an access token lasts 15 minutes. To avoid logging in every 15 minutes, the app also gets a **refresh token** that we *do* store, so we can cancel it. That pair (short JWT (JSON Web Token) plus stored, cancellable refresh token) gives most of the benefits of both.

(If you were building a website only, sessions with an `httpOnly` cookie are often the simpler, better choice. Neither choice is wrong. Choose for your clients.)

**Should we add Spring's whole security package?** `spring-boot-starter-security` puts a chain of security filters in front of every request. It's a good tool, and many teams use it. We leave it out here for two reasons:

1. We already have places for this work: the filter and interceptor from [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]], and the one error shape from [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]].
2. The starter keeps the logged-in user in a hidden place (`SecurityContextHolder`). We want to *see* the user as a method argument, so that you can read who is asking.

So we borrow only Spring Security's libraries: password hashing now, and token signing in part 2. The price is that we wire the login check ourselves, in part 3.

## Step 3: the tables
<!-- bite: bd7ca438-692e-4529-b1be-6fd35d75048a -->

Flyway continues this subject's sequence (`V001`–`V005` already ran). `src/main/resources/db/migration/V006__create_users.sql`:

```sql
CREATE TABLE users (
  id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  email         text NOT NULL,
  name          text NOT NULL CHECK (length(name) BETWEEN 1 AND 80),
  password_hash text NOT NULL,
  role          text NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'staff', 'admin')),
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX users_email_idx ON users (lower(email));
```

The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` can't be two accounts.

`src/main/resources/db/migration/V007__create_refresh_tokens.sql`:

```sql
CREATE TABLE refresh_tokens (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  user_id     bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  token_hash  text NOT NULL UNIQUE,
  expires_at  timestamptz NOT NULL,
  used_at     timestamptz,
  revoked_at  timestamptz,
  created_at  timestamptz NOT NULL DEFAULT now()
);
```

`src/main/resources/db/migration/V008__orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

`customer_id` can be empty, because the orders placed before this lesson have no customer. From part 3, every new order will have one.

Notice `refresh_tokens` stores a **hash** of the token too, not the token. If the table leaks, the tokens in it are useless.

Two small Java types go with the tables. `auth/Role.java` is the list of roles, each with the text the database stores for it. `auth/User.java` is one user. It carries the password hash, because login needs it, so never send a `User` to a client:

```java
package com.mamaput.mamaput.auth;

public enum Role {
    CUSTOMER("customer"),
    STAFF("staff"),
    ADMIN("admin");

    private final String wire;

    Role(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }

    public static Role of(String wire) {
        for (Role role : values()) {
            if (role.wire.equals(wire)) {
                return role;
            }
        }
        throw new IllegalArgumentException("Unknown role: " + wire);
    }
}
```

```java
package com.mamaput.mamaput.auth;

public record User(long id, String email, String name, String passwordHash, Role role) {
}
```

## The Java in this lesson
<!-- bite: 265baaf0-f2d3-443a-9303-0dda9f19e063 -->

1. **`PasswordEncoder`**: This is an interface. The rest of the app asks for a `PasswordEncoder` and never names argon2, so changing the settings means changing one file.
2. **`new DelegatingPasswordEncoder("argon2", Map.of(...))`**: The first argument is the name used for new passwords. The map says which encoder handles each name. A name that isn't in the map throws an `IllegalArgumentException`.
3. **An enum with a field**: `CUSTOMER("customer")` runs the constructor, so each role carries its database text. `Role.of("staff")` goes the other way, from text to role.
4. **`new PasswordConfig().passwordEncoder()` in the test**: The class is ordinary Java, so the test can make the encoder without starting Spring. That keeps it quick.

## Your project so far
<!-- bite: befc01ac-3584-4ba3-869b-323f81dd39c6 -->

```text
mama-put/
├── pom.xml                                  ← + spring-security-crypto, bcprov-jdk18on
└── src/
    ├── main/
    │   ├── resources/db/migration/
    │   │   ├── V006__create_users.sql                ← NEW
    │   │   ├── V007__create_refresh_tokens.sql       ← NEW
    │   │   └── V008__orders_belong_to_customers.sql  ← NEW: orders.customer_id
    │   └── java/com/mamaput/mamaput/auth/
    │       ├── PasswordConfig.java                   ← NEW: argon2 for new passwords
    │       ├── Role.java                             ← NEW: customer, staff, admin
    │       └── User.java                             ← NEW: one row of users
    └── test/java/com/mamaput/mamaput/auth/
        └── PasswordConfigTest.java                   ← NEW
```

Only the new and changed files are shown. Nothing uses them yet; part 2 builds the tokens and the auth service.

## Common pitfalls
<!-- bite: 0caa6752-b943-4e21-80e5-503f361290e1 -->

1. **Storing passwords, or fast hashes of them.** Never use MD5, SHA-1 or plain SHA-256 for a password.
2. **Forgetting Bouncy Castle.** The project compiles without it, and breaks on the first sign-up.
3. **No maximum password length.** Someone can send a password of many megabytes to keep your server busy. Part 2 accepts 10 to 128 characters.
4. **Raising the settings without doing the sum.** Memory for one hash × hashes running at once must fit in the memory Java has, with room left for everything else.
5. **Making an encoder inside a service.** Ask for the `PasswordEncoder` bean. Otherwise two parts of the app can end up with different settings.
6. **Adding the whole security starter to get the hashing.** It also locks every route. `spring-security-crypto` has the hashing alone.

## Check your understanding
<!-- bite: b0565fde-31f5-45ac-9432-874cb6b6778f -->

Try each one before you open the answer.

1. <!-- q: mcq id="018d238a" -->
   Which encoder configuration should store Mama Put's customers' passwords in this subject?

   - [x] A `DelegatingPasswordEncoder` defaulting to argon2id, with BCrypt recognised as a legacy delegate
   - [ ] SHA-256 through `MessageDigest`
   - [ ] MD5
   - [ ] The password itself, encrypted with a key in settings

   <details><summary>Answer</summary>

   Password hashes must be slow, so that every guess costs an attacker time and memory. SHA-256 and MD5 are fast. An encrypted password can be turned back into the password by anyone who gets the key.

   </details>

2. <!-- q: mcq id="5ba23595" -->
   You encode the same password twice with the delegating encoder. Are the two stored texts the same?

   - [x] No; each has a different random salt, and `matches` works for both because salt and settings travel inside the text
   - [ ] Yes; the same password always gives the same hash
   - [ ] No, and only the first one can be verified
   - [ ] Yes, unless the server restarted

   <details><summary>Answer</summary>

   The salt is random each time, so the texts differ. `matches` still works for both, because the salt and settings are stored inside the hash string (behind the `{argon2}` prefix).

   </details>

3. <!-- q: open id="86bfe5ed" -->
   Why did this subject not simply use `BCryptPasswordEncoder` alone, the spelling most Spring tutorials lead with?

   <details><summary>Answer</summary>

   BCrypt is slow and salted too, so it isn't a bad choice. But it uses only the first 72 bytes of a password, and it doesn't need much memory, which makes guessing on special hardware cheaper. We keep it in the map, so old `{bcrypt}` passwords still work and can be upgraded.

   </details>

4. <!-- q: gap id="aae0421e" answers="15|fifteen" -->
   The weakness of a signed token is that it stays valid until it expires, so Mama Put keeps access tokens short-lived: they last ___ minutes.

   <details><summary>Answer</summary>

   15 minutes. A refresh token, which *is* stored and can be cancelled, gets a new one.

   </details>

5. <!-- q: open id="8b188c01" -->
   Why does the users table use a unique index on `lower(email)` instead of on `email`?

   <details><summary>Answer</summary>

   So `Ada@Example.com` and `ada@example.com` can't become two accounts. Emails are compared without caring about capitals — enforced by the database, whatever spelling sign-up sends.

   </details>

6. <!-- q: exact id="756b71ad" answer="65536" -->
   In this lesson's starting argon2 settings constants, what memory value (in kibibytes) is named for `ARGON2_MEMORY_KIB`?

   <details><summary>Answer</summary>

   65536 KiB, which is 64 MB. You can see it in every stored password as `m=65536`.

   </details>

## Practice
<!-- bite: dbf23736-d9dc-45aa-af32-0a1afed6a688 -->

1. Run `./mvnw test -Dtest=PasswordConfigTest`. Then remove the Bouncy Castle lines from `pom.xml` and run it again, so you know the error when you meet it. Put them back.
2. Add to the test: hash a password with `new BCryptPasswordEncoder()`, put `{bcrypt}` in front, and check that `matches` and `upgradeEncoding` both answer `true`.
3. Time ten hashes with `System.nanoTime()`. How many logins a second could one processor core check on your machine?

**Done when** the test passes, you have your own time for one hash, and you can explain each part of a stored password.

## Before moving on
<!-- bite: 4e01f9a9-8d42-4c7f-838c-0c4d81feb144 -->

We can store passwords safely, we've chosen short-lived tokens with refresh tokens, and the tables are ready.

But nobody can log in yet. Nothing makes a token, and nothing checks one.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2: Access and Refresh Tokens]]. Signing and checking JWTs with Spring's JOSE support, refresh tokens that rotate and catch thieves, and the auth service behind sign-up and login.

## Related
<!-- bite: e304ee11-bd0b-4a80-8667-38cf90cad211 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: the idea in any framework
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|Previous: API Design & Documentation]]

## About this lesson
<!-- bite: 5b740a79-1862-4c4d-9176-5efb34d1b162 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1 (Spring Security 7.2.1), Java 21.0.13 and PostgreSQL 18.6. The encoder test, the three migrations, the timings and the `OutOfMemoryError` are from real runs, and practice tasks 1 and 2 were run too. All the routes from the last lesson still work. The security starter was not run.
- **Level:** Intermediate. Lesson 27, part 1 of 3 on authentication, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers password hashing with a delegating argon2id encoder (chosen aloud over BCrypt alone), sessions versus tokens and the no-starter decision, and the users, refresh-token and order-ownership tables.
