---
id: 647fb410-184b-4312-bf99-54f4d3cc5a8f
---

# Idempotency 1: Keys and the Store

**An operation is idempotent when doing it twice has the same effect as doing it once.**

## Before you start
<!-- bite: 9f9fc1cb-a89b-4cc5-9b47-32c20f94a9cb -->

You should have logins and permissions from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]] and the security limits from [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2]].

After this lesson you will be able to:

1. Say which HTTP methods are already idempotent, and why POST isn't.
2. Explain how an `Idempotency-Key` header makes a POST safe to retry.
3. Build the table and the store that claim each key atomically and remember its answer — in PostgreSQL, because this subject has no Redis yet (the JDBC store is the shape; when Redis arrives in Part 4, the store swaps behind the same interface).

## What idempotency is
<!-- bite: 0ac2b4a3-23f3-4309-bb33-de226766f447 -->

Ada taps "Place order" in a tunnel. The order is made, the answer is lost, and her app tries again. So how can the server tell "Ada wants two orders" from "Ada's phone asked twice"? Making an API request idempotent means that if a client sends the same request again, because it never got the answer, nothing happens twice: no second order, no second payment. You've seen the opposite. A slow website, a "Pay" button pressed twice, and two charges on your card. Somewhere, a backend wasn't idempotent.

This is part 1 of 2. Here we see which methods need help, plan the key, and build the store. Part 2 writes the filter that uses it, and the database constraint that backs it up.

## Where we stopped
<!-- bite: 7d9a719f-02ec-40c9-8b40-b9a82e3fbe7d -->

Security 2 ended with Ada in a tunnel:

1. She taps "Place order". The request reaches us.
2. We take the portions, write the order, and send back `201`.
3. The answer is lost: the train went under a hill.
4. Ada's app waits, gives up, and tries again. A good app *should* retry: most failures are brief.
5. We take the portions again and write a **second** order.

From our side, both requests looked perfectly valid. Nothing in the lessons so far can tell "Ada wants two plates" from "Ada's phone asked twice". And it doesn't only happen to apps in tunnels: proxies retry, load balancers retry, people double-tap.

## Think of it like this
<!-- bite: 61294a53-f467-455c-88df-f76d2bcd579e -->

Ada sends her little brother to Mama Put with a paper: "1 jollof, for Ada". On the way back, he drops the food. He runs back and hands Mama the same paper again.

If Mama just reads the paper, she cooks and charges a second plate. But Ada's papers are numbered: this one says **"Order slip 7"**. Mama keeps every slip she's served in a box. She checks: "Slip 7? I already served this one. Here's the same plate again, and you've already paid." No second charge.

The slip number is the **idempotency key**. The box is our database table.

**Where the picture stops working.** Mama would cook a fresh plate. An API **replays the same answer**: the same order, with the same id, so Ada's phone ends up exactly where it would have been if the first answer had arrived.

## Terms used in idempotency
<!-- bite: 08c45001-f346-4475-94e6-d4a7e7cdb658 -->

1. **Idempotent**: This describes an operation where doing it many times has the same effect as doing it once. Setting a light switch to "on" is idempotent; flicking it is not.
2. **Retry**: This is sending the same request again because the first answer didn't arrive, or was an error that might be temporary.
3. **Idempotency key**: This is a unique value the client creates for one action (one tap of "Place order") and sends with every retry of that action, in the `Idempotency-Key` header. A new action gets a new key.
4. **Replay**: This is answering a retry with the stored answer from the first time, instead of doing the work again.
5. **Request fingerprint**: This is a hash of the request's method, path and body, stored with the key, so we can tell if someone reuses a key for a *different* request.

## Step 1: which methods are already safe?
<!-- bite: 4248dd4e-ea00-477c-971c-a9f01fe1b61d -->

The HTTP rules already say which methods must be idempotent:

1. **GET**: reading the menu twice changes nothing. Idempotent.
2. **PUT**: "set dish 3 to *exactly this*". Doing it twice leaves the same dish. Idempotent.
3. **DELETE**: "remove dish 3". The second time, it's already gone; the *effect* is the same. (The second answer may be 404 instead of 204, and that's fine: idempotency is about the effect, not the answer.)
4. **PATCH**: depends. `{"status": "ready"}` set twice is the same; "add one to the quantity" twice is not. Ours only set values, so they're idempotent.
5. **POST**: "create a new order". Twice means two orders. **Not idempotent.**

That's why clients, proxies and libraries happily retry GET, PUT and DELETE, and should be careful with POST. Our job is to make the POSTs that matter (placing an order today, paying in Payments and Webhooks 1) safe to retry too.

## Step 2: the plan
<!-- bite: 93338047-1fbe-4621-9506-064f99e81636 -->

The client creates a key, usually a UUID, when the customer taps "Place order", and sends it on the first attempt and every retry:

```text
POST /orders
Authorization: Bearer eyJ...
Idempotency-Key: 9b2f6c1e-4a0d-4f5b-8f33-1c7e2a9d5b10
Content-Type: application/json

{"dishId":1,"quantity":2}
```

When it arrives, our filter does one of four things (part 2 writes it; the store below is built to answer exactly these):

1. **A new key**: claim it, do the work, store the answer, send it.
2. **A key we've finished**: send the stored answer again, without doing anything.
3. **A key still in progress** (the retry arrived before the first one finished): answer `409 Conflict`, "still working on it, try again in a moment".
4. **A key we've seen, but with different bytes** (same key, now asking for 5 plates): refuse with `422`. Reusing a key for a different request is a bug in the client, and guessing what it meant would be worse.

The key belongs to the **user**: Ada's key `abc` and Bayo's key `abc` are different keys. Otherwise one customer could replay another's order.

## Seeing a retry replayed
<!-- bite: 0f630eb4-b600-442c-a9e6-871a5df40fa3 -->

Here is Ada's tunnel again, with a key. The second request does no work at all.

![Ada in a tunnel: her first POST /orders with key 9b2f creates order 41 but the 201 is lost; her app retries with the same key and the same bytes, and the server replays the stored 201 for order 41 with Idempotent-Replayed true instead of making a second order.](../../../images/sb6-idempotency-retry.svg)

## Step 3: the table
<!-- bite: a81d8db5-fbac-41f9-a7e7-197af232a470 -->

Flyway continues this subject's sequence (`V001`–`V009` already ran; V009 added the dish photo in Security 2). `src/main/resources/db/migration/V010__idempotency_keys.sql`:

```sql
CREATE TABLE idempotency_keys (
  user_id          bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  key              text   NOT NULL,
  fingerprint      text   NOT NULL,
  state            text   NOT NULL DEFAULT 'in_progress' CHECK (state IN ('in_progress', 'done')),
  response_status  integer,
  response_body    text,
  response_headers jsonb  NOT NULL DEFAULT '{}'::jsonb,
  created_at       timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, key)
);

ALTER TABLE orders ADD COLUMN idempotency_key text;
CREATE UNIQUE INDEX orders_customer_idempotency_idx
  ON orders (customer_id, idempotency_key)
  WHERE idempotency_key IS NOT NULL;
```

Two layers, on purpose:

1. **`idempotency_keys`** stores each key and its answer — status, raw body **text**, and the headers a replay must reproduce (content type, location) — so we can **replay** the exact response. It works for any route the filter scopes to.
2. **The unique index on `orders`** makes a second order with the same key **impossible**, at the database level. If anything ever goes wrong with the first layer (part 2 shows the crash gap), the database still refuses the duplicate.

`response_body` is `text`, not `jsonb`: replays must be byte-identical to what was sent, whitespace included, and the fingerprint is over raw bytes for the same reason. (Express stored parsed JSON and fingerprinted a stable re-serialisation; byte-identity is this subject's stricter, simpler contract — part 2 pins the difference.)

## Step 4: the store
<!-- bite: 52da9610-0a8e-4328-a797-ed1428f3e3c7 -->

In `shared/`, behind the interface every repository in this subject already uses — a PostgreSQL implementation on `NamedParameterJdbcTemplate` (Data with PostgreSQL 2's named binds), and a synchronized in-memory twin under the `!postgres` profile for no-database runs and tests. The claim outcome is a **sealed interface**: Java 21's spelling of a discriminated union, which part 2's filter will switch over exhaustively — no `default` branch to forget, the Authorization 1 completeness habit applied to our own types.

```java
package com.mamaput.mamaput.shared;

import java.util.Map;

public interface IdempotencyStore {

    enum State {
        IN_PROGRESS, DONE;

        static State of(String wire) {
            return "done".equals(wire) ? DONE : IN_PROGRESS;
        }
    }

    record IdempotencyRecord(
            String fingerprint,
            State state,
            Integer responseStatus,
            String responseBody,
            Map<String, String> responseHeaders) {
    }

    sealed interface Claim permits Claimed, Existing {
    }

    record Claimed() implements Claim {
    }

    record Existing(IdempotencyRecord record) implements Claim {
    }

    Claim claim(long userId, String key, String fingerprint);

    void complete(long userId, String key, int status, String body,
                  Map<String, String> headers);

    void release(long userId, String key);
}
```

`PgIdempotencyStore` — the claim is the heart, and it is the same trick you've now seen three times (the last plate in Data with PostgreSQL 3, the refresh-token rotation in Authentication 2):

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgIdempotencyStore implements IdempotencyStore {

    private final NamedParameterJdbcTemplate jdbc;
    private final ObjectMapper objectMapper;

    public PgIdempotencyStore(NamedParameterJdbcTemplate jdbc, ObjectMapper objectMapper) {
        this.jdbc = jdbc;
        this.objectMapper = objectMapper;
    }

    @Override
    public Claim claim(long userId, String key, String fingerprint) {
        Map<String, Object> params =
                Map.of("userId", userId, "key", key, "fingerprint", fingerprint);
        int inserted = jdbc.update(
                "INSERT INTO idempotency_keys (user_id, key, fingerprint) "
                        + "VALUES (:userId, :key, :fingerprint) "
                        + "ON CONFLICT (user_id, key) DO NOTHING",
                params);
        if (inserted == 1) {
            return new Claimed();
        }
        // Still in progress: take over the claim only if it is stale (its worker died) —
        // the conditional-update shape from Data with PostgreSQL 3.
        int taken = jdbc.update(
                "UPDATE idempotency_keys "
                        + "SET fingerprint = :fingerprint, created_at = now() "
                        + "WHERE user_id = :userId AND key = :key "
                        + "AND state = 'in_progress' "
                        + "AND created_at < now() - interval '60 seconds'",
                params);
        if (taken == 1) {
            return new Claimed();
        }
        IdempotencyRecord record = jdbc.queryForObject(
                "SELECT fingerprint, state, response_status, response_body, "
                        + "CAST(response_headers AS text) AS headers "
                        + "FROM idempotency_keys WHERE user_id = :userId AND key = :key",
                params,
                (rs, rowNum) -> new IdempotencyRecord(
                        rs.getString("fingerprint"),
                        State.of(rs.getString("state")),
                        rs.getObject("response_status", Integer.class),
                        rs.getString("response_body"),
                        readHeaders(rs.getString("headers"))));
        return new Existing(record);
    }

    @Override
    public void complete(long userId, String key, int status, String body,
                         Map<String, String> headers) {
        jdbc.update(
                "UPDATE idempotency_keys SET state = 'done', response_status = :status, "
                        + "response_body = :body, response_headers = CAST(:headers AS jsonb) "
                        + "WHERE user_id = :userId AND key = :key",
                Map.of("userId", userId, "key", key, "status", status, "body", body,
                        "headers", writeHeaders(headers)));
    }

    @Override
    public void release(long userId, String key) {
        jdbc.update("DELETE FROM idempotency_keys WHERE user_id = :userId AND key = :key",
                Map.of("userId", userId, "key", key));
    }

    private Map<String, String> readHeaders(String json) {
        try {
            return json == null ? Map.of()
                    : objectMapper.readValue(json, new TypeReference<>() {
                    });
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("stored idempotency headers unreadable", ex);
        }
    }

    private String writeHeaders(Map<String, String> headers) {
        try {
            return objectMapper.writeValueAsString(headers);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("idempotency headers unserialisable", ex);
        }
    }
}
```

`INSERT ... ON CONFLICT DO NOTHING` either inserts the key — meaning **we** are the first and own it — or does nothing because it's already there. Two retries arriving at the same instant can't both "own" the key: the primary key makes Postgres pick exactly one. The in-memory twin (`InMemoryIdempotencyStore`, `@Profile("!postgres")`, a synchronized `HashMap` keyed by user id and key) answers the same three methods with the same stale-takeover rule against its own timestamps, so Testing 1's HTTP tests run the real filter against it with no database alive.

## The Java in this lesson
<!-- bite: c5a9f1e7-4e0a-4b57-8935-a44e0211e969 -->

1. **`sealed interface Claim permits Claimed, Existing`**: A closed set of outcomes the compiler knows whole. Part 2 switches over it with no `default` — add a third outcome tomorrow and every switch refuses to compile until it is handled.
2. **`record Claimed()` / `record Existing(...)`**: Two one-line outcome types. The empty one carries nothing because claiming is the whole answer; the other carries the stored row.
3. **`ON CONFLICT (user_id, key) DO NOTHING` returning a row count**: One statement decides ownership. `jdbc.update` returning 1 is "we inserted it"; 0 is "someone else holds this key" — no check-then-insert window for a race to live in.
4. **`CAST(response_headers AS text)`**: Reading a `jsonb` column back as its JSON text, so the `ObjectMapper` that wrote it reads it — the column stays the database's, the parsing stays ours.
5. **`interval '60 seconds'` in the takeover**: The staleness test runs on the database's clock (`now()`), so every app copy agrees on when a claim is abandoned — no cross-process clock argument.

## Your project so far
<!-- bite: 4c3df28a-6336-44ae-a695-5ebbcc696624 -->

```text
mama-put/
└── src/
    ├── main/resources/db/migration/
    │   └── V010__idempotency_keys.sql   ← NEW: idempotency_keys; orders.idempotency_key, unique per customer
    └── main/java/com/mamaput/mamaput/
        └── shared/
            ├── IdempotencyStore.java          ← NEW: claim/complete/release, sealed Claim outcomes
            ├── PgIdempotencyStore.java        ← NEW @Profile("postgres"): named binds, stale takeover
            └── InMemoryIdempotencyStore.java  ← NEW @Profile("!postgres"): synchronized twin
```

Only the new files are shown. No route uses the store yet; part 2 writes the filter. The route inventory is unchanged — a store adds no operations, so the pin stays 39.

## Common pitfalls
<!-- bite: ee7c593a-d8b4-4270-847e-6a7f556aeda7 -->

1. **A new key per retry.** Then every retry looks new, and you're back to duplicates. One key per *action*.
2. **Keys that aren't scoped to the user.** One customer could replay another's response. Key on `(user_id, key)`.
3. **Check-then-insert for claiming keys.** Two retries at the same instant both see "no key" and both run. Let the primary key decide, in one statement.
4. **Storing the response as parsed JSON.** Replays go out byte-identical or they are not the same answer. Text in, text out.
5. **Keeping keys forever.** The table grows without end. Keep them for a day or so; we add a cleanup job in Background Jobs and Queues 1. (The 60-second takeover above only rescues claims whose worker died mid-flight.)
6. **A store with no in-memory twin.** Then every HTTP test needs a database, and the fast suite stops being fast. The twin is cheap insurance, bought now.

## Check your understanding
<!-- bite: 030ace0b-06a3-4c30-9d67-c8933b44c723 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4997e599" -->
   Which of these requests is NOT idempotent by HTTP's rules?

   - [x] POST /orders
   - [ ] GET /menu
   - [ ] PUT /menu/1 with the whole dish
   - [ ] DELETE /menu/1

   <details><summary>Answer</summary>

   Sending POST twice creates two orders. GET, PUT and DELETE have the same effect the second time.

   </details>

2. <!-- q: mcq id="ca306c84" -->
   Ada taps "Place order" once, her app retries three times after timeouts, then she taps "Place order" again for a second meal. How many different idempotency keys should the app send?

   - [x] 2
   - [ ] 1
   - [ ] 4
   - [ ] 5

   <details><summary>Answer</summary>

   One key per *action*: the first tap and its three retries share a key, and the second tap gets a new one.

   </details>

3. <!-- q: open id="8d7debf9" -->
   Why is Ada's key `abc` stored as a different key from Bayo's key `abc`?

   <details><summary>Answer</summary>

   Keys are scoped to the user, stored as `(user_id, key)`. Otherwise one customer could send another's key and be replayed their order, details and all.

   </details>

4. <!-- q: open id="56557985" -->
   Two retries with the same new key arrive at the same instant. Why does the store claim keys with `INSERT ... ON CONFLICT DO NOTHING` instead of "look for the key, then insert it"?

   <details><summary>Answer</summary>

   Look-then-insert is a race: both see "no key" and both run the work. With one `INSERT`, the primary key decides: exactly one insert wins the claim, the other gets a row count of 0 and knows it lost.

   </details>

5. <!-- q: gap id="b4fe46a7" answers="fingerprint" -->
   A hash of the request's method, path and body, stored with the key so we notice a key reused for a different request, is called a request ___.

   <details><summary>Answer</summary>

   A request fingerprint — SHA-256 hex (64 characters) over the raw bytes, as part 2 computes it.

   </details>

6. <!-- q: exact id="6c3833de" answer="60" -->
   A claim sits `in_progress` because its worker died. After how many seconds may a retry take the claim over, under the store's stale rule?

   <details><summary>Answer</summary>

   60 — the conditional takeover requires `created_at < now() - interval '60 seconds'`, judged on the database's clock.

   </details>

## Practice
<!-- bite: 4f39b91c-9f0e-4c38-ae9f-78516da6dc2d -->

1. Run `./mvnw flyway:migrate` (or `./mvnw spring-boot:run` and let Boot migrate) to apply `V010`.
2. In a scratch test, call the store's `claim` twice in a row with the same user and key, then once with a different user and the same key, and print each result.

**Done when** the first claim says `Claimed`, the second says `Existing` (in progress), and the different user's claim says `Claimed` too.

## Before moving on
<!-- bite: 6c7689df-4a6a-494d-9529-8e280d2dc6db -->

We know which requests need help, the client has a key per action, and the store can claim a key exactly once and remember its answer.

But nothing calls the store yet. A retry still makes a second order.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2: Replays, Races and a Database Backstop]]. The filter that handles all four cases, and a unique constraint that holds even if the stored answer is lost.

## Related
<!-- bite: 36b5188e-74d3-4609-ab3b-dabd9e6a883c -->

- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: the idea in any framework
- [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Previous: Security 2]]

## About this lesson
<!-- bite: 6bb7c6f3-09f4-44e9-be37-4186c6639ad8 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency 1: Keys and the Store]]. Written from that lesson in Spring idiom (a PostgreSQL store behind a profile-selected interface pair — this subject has no Redis yet, so the counterparts' shared-store shape becomes a JDBC store — with the claim outcome as a sealed interface, the 60-second stale takeover carried from the Flask sibling's store aloud against Express's wait-for-cleanup, raw-text stored answers for byte-identical replays, and both database layers in one `V010` migration), against the post-Security-2 state (pin 39, unchanged), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the key, fingerprint and inventory claims were modelled in the batch diagram script (`scripts/diagrams/spring_batch6.py`, asserted before drawing) — but no Maven resolution, no `NamedParameterJdbcTemplate` execution, no `ON CONFLICT` row count and no stored-answer round trip was observed, there being no Spring jars locally and no network installs; the `jsonb` text cast and the sealed-interface spellings head this batch's live-check list. The SQL for `V010` (and `V009` before it) was also run on a labelled scratch `postgres:16-alpine` (the official `postgres:17` run is queued live). Lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 34, part 1 of 2 on idempotency, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers idempotent and non-idempotent methods, the `Idempotency-Key` header, keys scoped to the user, and a key store claimed atomically with `INSERT … ON CONFLICT DO NOTHING` plus stale takeover.
