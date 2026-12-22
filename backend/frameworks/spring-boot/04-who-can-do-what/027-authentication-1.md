---
id: 021880e3-91f3-41a0-9e35-6ee854e4ff1b
---

# Authentication 1: Passwords, Sessions and Tokens

**Authentication is how your backend finds out *who* is making a request: the customer proves who they are once, by logging in, and from then on every request carries proof that it comes from them.**

## Before you start
<!-- bite: fa37ebe6-61b0-4843-a67f-64f91d902d43 -->

You should have the documented v1 and v2 API from [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|API Docs with OpenAPI 2]], on Postgres, with Flyway at `V004`.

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

Here's the rule everything else rests on: **if your database is stolen, nobody's password should come with it.** People reuse passwords. If Ada's Mama Put password is also her email password, a leak from us empties her bank account.

So we store a **hash**. And not just any hash: a *slow* one designed for passwords. Fast hashes like SHA-256 are built to run billions of times a second, which is exactly what an attacker guessing passwords wants. Password hashes like **argon2** are deliberately slow and memory-hungry, so each guess costs real time and real memory, and they add a random **salt** to each hash, so two people with the same password get different hashes.

Spring offers this through **Spring Security Crypto**, and there are three honest shapes. This subject picks the first — argued, not assumed:

1. **A `DelegatingPasswordEncoder` defaulting to argon2 (this subject).** Spring Security Crypto ships both an argon2id encoder and the older BCrypt encoder behind one `PasswordEncoder` interface (`encode`, `matches`, `upgradeEncoding`). The delegating encoder prefixes each stored hash with the algorithm id (`{argon2}...`), so verification reads which algorithm made it, and `upgradeEncoding` detects hashes made at outdated settings for transparent rehashing on login. Argon2id keeps the vault-wide story the sibling subjects chose: the same PHC-shaped stored text (`$argon2id$v=19$m=...,t=...,p=...$salt$hash$...` inside the `{argon2}` prefix) and the same memory-hard defence, now through the framework's own library instead of a second hasher to justify.
2. **BCrypt alone (the framework-native loser, named honestly).** `new BCryptPasswordEncoder()` is the spelling most Spring tutorials reach for first, and it is respectable — slow, salted, battle-tested. It loses on two counts here: its stored text is BCrypt's own format, readable by no sibling subject's tooling (the cross-subject PHC consistency the Flask subject argued for, weighed there against Werkzeug's scrypt, is worth the same money here); and BCrypt silently disregards password bytes past 72, a truncation argon2 does not have. As a *recognised legacy delegate* (`{bcrypt}` hashes still verify and upgrade), BCrypt stays in the map below. As the default for new passwords, argon2id wins.
3. **An outside argon2 library wired by hand (rejected).** Calling a third-party argon2 binding directly would duplicate what Crypto already bundles, and every future reader would ask why the project's own framework library was bypassed.

One dependency in `pom.xml`, beside the web starter. Boot's parent manages the Spring Security version, so — like the web starter — this block declares no `<version>` of its own:

```xml
<dependency>
    <groupId>org.springframework.security</groupId>
    <artifactId>spring-security-crypto</artifactId>
</dependency>
```

Not the whole `spring-boot-starter-security`: Step 2 says why this subject borrows the crypto (and next lesson, the JOSE) libraries without adopting the starter's filter chain. The encoder bean, in a new `auth/` feature package, with its argon2 settings named as settings — values to tune and assert, never hard-coded facts about a version nobody here has run:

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

    // Starting settings, printed as settings: assert the stored text carries them
    // (Step 1's check); the exact constructor and defaults on the pinned line are LIVE.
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

Read the contract the rest of the arc codes against: services depend on the `PasswordEncoder` interface, never on a concrete encoder, so a test can inject a fast fake and production can retune the bean in this one file. The stored text's shape (expected — verify it the first time this runs on the pinned line):

```java
String stored = passwordEncoder.encode("jollof-is-life");
// expected shape: {argon2}$argon2id$v=19$m=65536,t=3,p=4$<random salt>$<hash>

passwordEncoder.matches("jollof-is-life", stored);   // true
passwordEncoder.matches("jollof-is-lyf", stored);    // false
passwordEncoder.upgradeEncoding(stored);             // false at current settings
```

Encode the same password twice. Predict: are the two stored texts the same? They're different every time, because the salt is random. Yet `matches` works for both, because the salt and the settings are stored *inside* the hash text (`m=65536,t=3,p=4` means 64 MB of memory, 3 passes, 4 lanes at these settings). That self-describing text is also the upgrade path: when the settings rise, `upgradeEncoding` says "this one is old", and part 2's login re-encodes the just-presented password at the new settings — no password-reset campaign needed.

The sync cost note, thread-per-request shaped. Hashing and checking are deliberate CPU work on the request thread (the sibling subjects measured the argon2id-at-defaults class at roughly 50–100 ms a hash on a laptop, against about 0.01 ms for SHA-256: thousands of times slower, on purpose). In this servlet model there is no event loop to freeze; a login occupies its Tomcat thread for that slice, which is honest capacity arithmetic: one thread does roughly ten to twenty hashes a second at those settings, and the pool behind it does the rest. Rate limiting (Security 1) caps attempts far below that. The cost is the defence; measure yours in the Practice and budget it knowingly.

## Seeing a password stored
<!-- bite: c7b81666-1c76-450e-a294-45f78eb0ddef -->

Sign-up and login side by side. The password goes in on both sides; it is never stored.

![Storing passwords with a delegating encoder: at sign-up argon2id mixes the password with a random salt into a slow one-way hash whose settings travel inside the stored text in users.password_hash; at login matches checks the typed password against that hash and an outdated hash is upgraded on the way in.](../../../images/sb5-password-hash.svg)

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

**Which Spring pieces carry this?** Here is the second decision of the lesson, made aloud because Spring's famous answer is a whole starter. `spring-boot-starter-security` would put Spring Security's filter chain in front of every request: a `SecurityFilterChain` bean, form-login and session-cookie defaults to disable, CSRF (cross-site request forgery) refusals for the phone app's `POST`s, and the authenticated identity living in a thread-local `SecurityContextHolder` that services cannot see in their signatures. This subject already built its three homes in [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]] and [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors and Structured Responses 2]] — a servlet filter, handler interceptors, and one advice turning kinds into problems — and the arc's later lessons need identity *visible as method arguments* (services that demand to know who's asking). So this subject borrows Spring Security's **libraries** (crypto here; JOSE (JSON Object Signing and Encryption) signing next lesson) and keeps its own homes for everything else. The trade is stated so a reviewer can disagree knowingly: we give up the starter's one-line convenience and inherit the duty to wire the filter and gate ourselves (part 3); in exchange, every 401 this API ever sends keeps this subject's one problem shape, and no invisible thread-local decides who a service thinks is calling.

## Step 3: the tables
<!-- bite: bd7ca438-692e-4529-b1be-6fd35d75048a -->

Flyway continues this subject's sequence (`V001`–`V004` already ran). `src/main/resources/db/migration/V005__create_users.sql`:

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

(`timestamptz` carries microseconds here, as [[backend/frameworks/spring-boot/03-designing-the-api-properly/019-listing-2|Listing 2]] established for `OFFSETDATETIME` mapping — no `timestamptz(3)` narrowing is needed or wanted.)

The unique index is on `lower(email)`, so `Ada@Example.com` and `ada@example.com` can't be two accounts.

`src/main/resources/db/migration/V006__create_refresh_tokens.sql`:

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

`src/main/resources/db/migration/V007__orders_belong_to_customers.sql`:

```sql
ALTER TABLE orders ADD COLUMN customer_id bigint REFERENCES users (id);
CREATE INDEX orders_customer_id_idx ON orders (customer_id);
```

`customer_id` can be empty because the orders placed before this lesson have no customer. Every new order will have one (part 3 wires it; the `Order` record gains a nullable `customerId` then, in the same change that reads the column).

Notice `refresh_tokens` stores a **hash** of the token too, not the token. If the table leaks, the tokens in it are useless.

The Java shapes the repositories will speak, in the new `auth/` package — a role enum whose wire value is the database text, and the user record (the password hash rides along because login needs it; nothing that faces outside ever includes it):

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

1. **`PasswordEncoder` as the injected type**: Services code against the interface (`encode`/`matches`/`upgradeEncoding`); the delegating bean in `PasswordConfig` is the only place a concrete algorithm is named. Retuning is one file.
2. **`new DelegatingPasswordEncoder("argon2", Map.of(...))`**: The first argument is the default id written on every new hash (`{argon2}`); the map says which encoder verifies each prefixed hash. Old `{bcrypt}` hashes keep verifying through their delegate.
3. **`Map.of("argon2", ..., "bcrypt", ...)`**: An immutable two-entry lookup. The map's keys are the algorithm ids `matches` dispatches on — a stored text with an unknown prefix is refused, not guessed at.
4. **`Role.of(String)`**: The one translator between the database's lowercase text and the enum, beside the enum it serves — the same boundary discipline as `toDish` in the repositories.
5. **`lower(email)` in a unique index**: Case-insensitive uniqueness enforced by the database itself, however the app spells the address.

## Your project so far
<!-- bite: befc01ac-3584-4ba3-869b-323f81dd39c6 -->

```text
mama-put/
├── pom.xml                                  ← + spring-security-crypto (Boot-managed version)
└── src/main/
    ├── resources/db/migration/
    │   ├── V005__create_users.sql            ← NEW: users, roles, unique lower(email)
    │   ├── V006__create_refresh_tokens.sql   ← NEW: hashed, expiring, single-use refresh tokens
    │   └── V007__orders_belong_to_customers.sql ← NEW: orders.customer_id
    └── java/com/mamaput/mamaput/
        └── auth/
            ├── PasswordConfig.java           ← NEW: delegating encoder bean (argon2 default)
            ├── Role.java                     ← NEW: CUSTOMER / STAFF / ADMIN with wire values
            └── User.java                     ← NEW: the row login speaks
```

Only the new and changed files are shown. Nothing uses them yet; part 2 builds the tokens and the auth service.

## Common pitfalls
<!-- bite: 0caa6752-b943-4e21-80e5-503f361290e1 -->

1. **Storing passwords, or fast hashes of them.** Use the delegating encoder (argon2id default). Never MD5, SHA-1 or plain SHA-256 for passwords — and never `BCryptPasswordEncoder` alone without saying what was traded away (Step 1).
2. **No maximum password length.** A huge password makes hashing eat CPU. Cap it at the door (part 2's input records do: 10–128 characters). Note BCrypt's 72-byte disregard in Step 1: another reason new hashes are argon2's.
3. **Asserting encoder defaults as facts.** Constructor arguments, units and emitted string spellings on the pinned line are settings to assert (`m=`, `t=`, `p=` inside the stored text), not constants copied from a tutorial. The first real run checks them (LIVE).
4. **Adding the whole security starter "for the encoder".** The crypto classes arrive with the narrow `spring-security-crypto` artifact; the starter would also install a filter chain this subject deliberately does not adopt (Step 2).
5. **Hashing at call sites.** Services ask the injected `PasswordEncoder`. A `new Argon2PasswordEncoder(...)` inside a service method is a second, untestable policy hiding in the code.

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

   Password hashes must be slow, so each guess costs an attacker real time and memory. The delegating argon2id default keeps that defence through Spring's own library and a PHC-shaped stored text the sibling subjects share; BCrypt alone would also be slow and salted, but trades away that consistency (Step 1).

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

   Two stated trades: BCrypt's stored format is its own, breaking the vault-wide PHC consistency the sibling subjects share (the same consideration that carried Flask past Werkzeug's scrypt), and BCrypt disregards password bytes past 72. BCrypt stays as a recognised `{bcrypt}` delegate so old hashes verify and upgrade; argon2id is the default for new ones.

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

   65536 — the `m=` setting the stored text should carry, present as a tunable setting and asserted by the checking test, not as an observed library default.

   </details>

## Practice
<!-- bite: dbf23736-d9dc-45aa-af32-0a1afed6a688 -->

1. With the Boot parent resolving the new dependency (`./mvnw dependency:resolve` or any build), write a scratch test that encodes `"jollof-is-life"` twice, prints both stored texts, and asserts: both start with `{argon2}`, both `matches` true for the right password and false for a mistyped one, and the two texts differ.
2. Time five encodes and five matches in that test, and five SHA-256 digests of the same text for contrast.

**Done when** you can point at the `{argon2}$argon2id$...` text your run actually produced (or record how the pinned line's spelling differs, for the live check), and say roughly how many times slower hashing is than SHA-256 on your machine — and what that means for logins per Tomcat thread per second.

## Before moving on
<!-- bite: 4e01f9a9-8d42-4c7f-838c-0c4d81feb144 -->

Passwords will be stored by a delegating encoder defaulting to argon2id, we've chosen short-lived tokens plus refresh tokens over sessions for a phone app — borrowing Spring's crypto and JOSE libraries without adopting its filter chain — and the tables are in place.

But nobody can log in yet. There's no token, nothing signs one, and nothing checks one.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|Authentication 2: Access and Refresh Tokens]]. Signing and checking JWTs with Spring's JOSE support, refresh tokens that rotate and catch thieves, and the auth service behind sign-up and login.

## Related
<!-- bite: e304ee11-bd0b-4a80-8667-38cf90cad211 -->

- [[backend/07-auth/01-authentication-1/index|Authentication Flows]]: the idea in any framework
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|Previous: API Design & Documentation]]

## About this lesson
<!-- bite: 5b740a79-1862-4c4d-9176-5efb34d1b162 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/025-authentication-1|Authentication 1: Passwords, Sessions and Tokens]]. Written from that lesson in Spring idiom (a `DelegatingPasswordEncoder` bean defaulting to argon2id over Spring Security Crypto, chosen aloud against BCrypt-alone and a hand-wired outside hasher; sessions versus tokens with the full security starter explicitly not adopted, its filter-chain and `SecurityContextHolder` costs named), against the post-API-Docs state (`V004` current, orders still ownerless), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the hash-text shape, settings arithmetic and route claims were modelled in the batch diagram script (`scripts/diagrams/spring_batch5.py`, asserted before drawing) — but no Maven resolution, no encoder behaviour, no emitted hash string and no migration run was observed, there being no Spring jars locally and no network installs; the `Argon2PasswordEncoder` constructor, units and PHC prefix spellings, and the Boot parent's management of `spring-security-crypto`'s version, head this batch's live-check list. The sibling subjects' measured hash timings are quoted as a class, not as measurements of this subject. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 27, part 1 of 3 on authentication, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers password hashing with a delegating argon2id encoder (chosen aloud over BCrypt alone), sessions versus tokens and the no-starter decision, and the users, refresh-token and order-ownership tables.
