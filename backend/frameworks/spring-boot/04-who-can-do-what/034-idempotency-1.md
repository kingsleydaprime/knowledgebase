---
id: 647fb410-184b-4312-bf99-54f4d3cc5a8f
---

# Idempotency 1: Keys and the Store

**An operation is idempotent when doing it twice has the same effect as doing it once.**

## Before you start
<!-- bite: 9f9fc1cb-a89b-4cc5-9b47-32c20f94a9cb -->

You should have the app from [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Security 2]].

After this lesson you will be able to:

1. Say which HTTP methods are safe to repeat, and why POST isn't.
2. Explain how an idempotency key makes a POST safe to repeat.
3. Build a store that gives each key to exactly one request, even when 20 ask at once.

## What idempotency is
<!-- bite: 0ac2b4a3-23f3-4309-bb33-de226766f447 -->

That's a big word for a small thing. Think of a light switch marked "on" and "off". Press "on" three times, and the light is on, just as if you'd pressed once. That's idempotent. Now think of a switch that flips the light each time. Press it three times, and you'd better have counted.

"Place an order" is like the second switch. Every press makes one more order. In these two lessons we turn it into the first kind.

This is part 1 of 2. Here we choose the key and build the store. Part 2 puts it in front of the orders.

## Where we stopped
<!-- bite: 7d9a719f-02ec-40c9-8b40-b9a82e3fbe7d -->

Ada is on a bus.

1. She taps "Place order". The request reaches us.
2. We take the portions, save the order and answer `201`.
3. The bus drives into a tunnel, and the answer is lost.
4. Her app waits, hears nothing, and tries again. It *should* do that, because most problems on the way are short.
5. We take the portions again and save a **second** order.

Both requests looked perfect. Nothing in them says "this is the same tap as before". And it's not only tunnels. People tap twice, and a server between Ada and us may repeat a request too.

## Think of it like this
<!-- bite: 61294a53-f467-455c-88df-f76d2bcd579e -->

Ada sends her little brother to Mama with a paper: "2 jollof, for Ada". On the way home he drops the food. He runs back and shows the same paper.

If Mama only reads the paper, she sells two more plates. But Ada writes a number on every paper: **slip 7**. Mama keeps each slip in a box, together with what she gave for it. "Slip 7? You've had that. It's already paid."

The number is the **idempotency key**. The box is a table in our database.

**Where the picture stops working.** The brother needs new food. Ada's phone doesn't. It only missed our answer, so we send the same answer once more: the same order, with the same number.

## Terms used in idempotency
<!-- bite: 08c45001-f346-4475-94e6-d4a7e7cdb658 -->

1. **Idempotent**: This describes something you can repeat without changing the result.
2. **Retry**: This is sending the same request again, because the first answer didn't come.
3. **Idempotency key**: This is a random value that the phone makes for one action, like one tap on "Place order". It sends the key with that request and with every retry of it. The next action gets a new key.
4. **Replay**: This is answering a retry with the answer we saved, without doing the work again.
5. **Fingerprint**: This is a short text made from the whole request with a hash function. If anything in the request changes, the fingerprint changes too.

## Step 1: which requests are already safe?
<!-- bite: 4248dd4e-ea00-477c-971c-a9f01fe1b61d -->

HTTP has rules about this, one for each method:

1. **GET** only reads. Safe to repeat.
2. **PUT** says "make it exactly like this". The second time changes nothing. Safe.
3. **DELETE** says "this shall be gone". The second time it's already gone. The answer may change from 204 to 404, but the effect is the same. Safe.
4. **PATCH** depends. "The status is ready" is safe. "Add one plate" is not.
5. **POST** makes something new each time. **Not safe.**

Browsers and other programs know these rules. They may repeat a GET by themselves, but not a POST. So it's our job to make the important POSTs safe.

## Step 2: the plan
<!-- bite: 93338047-1fbe-4621-9506-064f99e81636 -->

The phone makes a key when Ada taps, and sends it in a header:

```text
POST /orders
Authorization: Bearer eyJ...
Idempotency-Key: 9b2f6c1e-4a0d-4f5b-8f33-1c7e2a9d5b10

{"dishId":1,"quantity":2}
```

When it arrives, we look into our box. There are exactly four cases:

1. **We've never seen this key.** It's yours. Do the work, and save the answer.
2. **We've seen it, and we're finished.** Send the saved answer again.
3. **We've seen it, and we're still working.** The retry was faster than we are. Say "try again in a moment".
4. **We've seen it, but with another request.** The same key now asks for 5 plates. That's a mistake in the app, and we don't guess what it meant.

And a key belongs to one person. Ada's `slip-7` and Bayo's `slip-7` are different keys. Otherwise Bayo could send Ada's key and read her order.

## Seeing a retry replayed
<!-- bite: 0f630eb4-b600-442c-a9e6-871a5df40fa3 -->

![Ada's phone and our API, from top to bottom. The phone sends POST /orders with key 9b2f. The API places order 41 and saves the answer, but the 201 is lost in the tunnel. The phone sends the same request with the same key. The API finds the key, does no work, and sends the saved 201 for order 41 again. There is one order.](../../../images/sb6-idempotency-retry.svg)

## Step 3: the table
<!-- bite: a81d8db5-fbac-41f9-a7e7-197af232a470 -->

A new migration, `V010__idempotency_keys.sql`:

```sql
CREATE TABLE idempotency_keys (
  user_id      bigint      NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  key          text        NOT NULL,
  fingerprint  text        NOT NULL,
  claimed_at   timestamptz NOT NULL DEFAULT now(),
  status       integer,          -- empty while the work is still going on
  body         text,
  location     text,
  PRIMARY KEY (user_id, key)
);

ALTER TABLE orders ADD COLUMN idempotency_key text;
CREATE UNIQUE INDEX orders_customer_key_idx ON orders (customer_id, idempotency_key);
```

There are two protections in this file, and that's on purpose:

1. **The table** is the box with the slips. With the saved answer, a retry gets exactly the same bytes as the first time.
2. **The unique index on `orders`** is a rule of the database: one customer can't have two orders with the same key. Even if our Java is wrong one day, the second order can't be saved. Old orders have no key, and a unique index lets many empty values in.

**A warning for big tables.** Making a unique index stops all writing to `orders` until it's done. On our table that's a moment. If you have millions of orders, build it `CONCURRENTLY`, as in [[backend/frameworks/spring-boot/03-designing-the-api-properly/021-indexes-and-query-plans-2|Indexes and Query Plans 2]].

## Step 4: four answers, and the compiler knows them
<!-- bite: 357c8d0b-8dff-4ebe-9047-d4c26b74c641 -->

`shared/IdempotencyStore.java` says what the store can do:

```java
package com.mamaput.mamaput.shared;

/** Remembers which requests we have already answered, and with what. */
public interface IdempotencyStore {

    /** After this many seconds without an answer, we believe that the work has crashed. */
    int GIVE_UP_AFTER_SECONDS = 60;

    /** What we find when a request comes with a key. There are exactly these four. */
    sealed interface Claim permits Yours, StillWorking, Finished, OtherRequest {
    }

    /** The key is new. Do the work, then call finish or release. */
    record Yours() implements Claim {
    }

    /** The same request is being worked on right now. */
    record StillWorking() implements Claim {
    }

    /** The same request was answered before. This was the answer. */
    record Finished(int status, String body, String location) implements Claim {
    }

    /** The key belongs to a different request. */
    record OtherRequest() implements Claim {
    }

    Claim claim(long userId, String key, String fingerprint);

    void finish(long userId, String key, Finished answer);

    /** Forgets the key, so that it can be used again. */
    void release(long userId, String key);
}
```

The four cases from our plan are now four small types. The word `sealed` means: these four, and no others, ever. So in part 2, the compiler can check that we handle each one. Leave one out and the code doesn't compile.

## Step 4: one question, one owner
<!-- bite: 52da9610-0a8e-4328-a797-ed1428f3e3c7 -->

`shared/PgIdempotencyStore.java` does the work:

```java
package com.mamaput.mamaput.shared;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgIdempotencyStore implements IdempotencyStore {

    private final NamedParameterJdbcTemplate jdbc;

    public PgIdempotencyStore(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public Claim claim(long userId, String key, String fingerprint) {
        Map<String, Object> params = Map.of("userId", userId, "key", key, "fingerprint", fingerprint,
                "seconds", GIVE_UP_AFTER_SECONDS);
        while (true) {
            int mine = jdbc.update("""
                    INSERT INTO idempotency_keys AS old (user_id, key, fingerprint)
                    VALUES (:userId, :key, :fingerprint)
                    ON CONFLICT (user_id, key) DO UPDATE SET claimed_at = now()
                    WHERE old.status IS NULL
                      AND old.fingerprint = :fingerprint
                      AND old.claimed_at < now() - make_interval(secs => :seconds)
                    """, params);
            if (mine == 1) {
                return new Yours();
            }
            List<Claim> found = jdbc.query("""
                    SELECT fingerprint, status, body, location
                    FROM idempotency_keys WHERE user_id = :userId AND key = :key
                    """, params, (rs, rowNum) -> {
                        if (!rs.getString("fingerprint").equals(fingerprint)) {
                            return new OtherRequest();
                        }
                        Integer status = rs.getObject("status", Integer.class);
                        return status == null ? new StillWorking()
                                : new Finished(status, rs.getString("body"), rs.getString("location"));
                    });
            if (!found.isEmpty()) {
                return found.getFirst();
            }
            // Between our two questions, the other request released the key. So we try to get it again.
        }
    }

    @Override
    public void finish(long userId, String key, Finished answer) {
        Map<String, Object> params = new HashMap<>();   // Map.of doesn't take null, and location can be null
        params.put("userId", userId);
        params.put("key", key);
        params.put("status", answer.status());
        params.put("body", answer.body());
        params.put("location", answer.location());
        jdbc.update("""
                UPDATE idempotency_keys SET status = :status, body = :body, location = :location
                WHERE user_id = :userId AND key = :key
                """, params);
    }

    @Override
    public void release(long userId, String key) {
        jdbc.update("DELETE FROM idempotency_keys WHERE user_id = :userId AND key = :key",
                Map.of("userId", userId, "key", key));
    }
}
```

The `INSERT` is the heart of it. Read it as one sentence: "Put this key in. If it's already there, take it over, but only if its owner has gone silent for a minute." The database says how many rows it touched. One means the key is ours. Zero means somebody else has it.

Why not look first and insert after? You know this one by now. Two retries that arrive together would both look, both see nothing, and both start. We tried it with 20 at once, and ten of them were told "it's yours". With one `INSERT`, the database lets exactly one win.

**Why take a key over at all?** Because the app can crash in the middle of the work. Then nobody ever finishes that key, and without this rule Ada would hear "still working on it" for ever.

**What does the minute cost?** After a crash, Ada waits up to 60 seconds. And if one order ever took *longer* than a minute without crashing, two would be working on it at once. Our orders take a few milliseconds, and the unique index is still there. For slow work, choose a longer time.

## Step 4: the store without a database
<!-- bite: 69775a10-d869-4487-80dc-b85caa9e4197 -->

Like our other stores, this one has a twin that keeps everything in memory. `shared/InMemoryIdempotencyStore.java`:

```java
package com.mamaput.mamaput.shared;

import java.time.Instant;
import java.util.HashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryIdempotencyStore implements IdempotencyStore {

    private record Id(long userId, String key) {
    }

    /** answer is null while the work is still going on. */
    private record Row(String fingerprint, Instant claimedAt, Finished answer) {
    }

    private final Map<Id, Row> rows = new HashMap<>();

    @Override
    public synchronized Claim claim(long userId, String key, String fingerprint) {
        Id id = new Id(userId, key);
        Row row = rows.get(id);
        if (row != null && !row.fingerprint().equals(fingerprint)) {
            return new OtherRequest();
        }
        if (row != null && row.answer() != null) {
            return row.answer();
        }
        if (row != null && row.claimedAt().isAfter(Instant.now().minusSeconds(GIVE_UP_AFTER_SECONDS))) {
            return new StillWorking();
        }
        rows.put(id, new Row(fingerprint, Instant.now(), null));
        return new Yours();
    }

    @Override
    public synchronized void finish(long userId, String key, Finished answer) {
        rows.computeIfPresent(new Id(userId, key),
                (id, row) -> new Row(row.fingerprint(), row.claimedAt(), answer));
    }

    @Override
    public synchronized void release(long userId, String key) {
        rows.remove(new Id(userId, key));
    }
}
```

`synchronized` does here what the database does in the other one: one at a time.

## Step 5: twenty at once
<!-- bite: eab86003-19bd-4b8e-aa58-e225a6ca837f -->

Does the database really pick only one? Ask it. Make a test folder `shared`, and save this as `IdempotencyStoreTest.java`:

```java
package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.IdempotencyStore.Claim;
import com.mamaput.mamaput.shared.IdempotencyStore.Finished;
import com.mamaput.mamaput.shared.IdempotencyStore.OtherRequest;
import com.mamaput.mamaput.shared.IdempotencyStore.StillWorking;
import com.mamaput.mamaput.shared.IdempotencyStore.Yours;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** Runs against the real database, because the database decides who gets a key. */
@SpringBootTest
@ActiveProfiles("postgres")
class IdempotencyStoreTest {

    @Autowired
    IdempotencyStore store;

    @Autowired
    JdbcTemplate jdbc;

    long ada;
    long bayo;

    @BeforeEach
    void addTwoPeople() {
        ada = addUser("ada@store.test");
        bayo = addUser("bayo@store.test");
    }

    private long addUser(String email) {
        return jdbc.queryForObject("INSERT INTO users (email, name, password_hash) "
                + "VALUES (?, 'Test', 'x') RETURNING id", Long.class, email);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM users WHERE email LIKE '%@store.test'");   // their keys go with them
    }

    @Test
    void aKeyIsYoursOnce() {
        assertEquals(new Yours(), store.claim(ada, "slip-7", "two plates"));
        assertEquals(new StillWorking(), store.claim(ada, "slip-7", "two plates"));
        assertEquals(new OtherRequest(), store.claim(ada, "slip-7", "five plates"));
        assertEquals(new Yours(), store.claim(bayo, "slip-7", "two plates"));

        Finished answer = new Finished(201, "{\"data\": 1}", null);
        store.finish(ada, "slip-7", answer);
        assertEquals(answer, store.claim(ada, "slip-7", "two plates"));
        assertEquals(new OtherRequest(), store.claim(ada, "slip-7", "five plates"));

        store.release(bayo, "slip-7");
        assertEquals(new Yours(), store.claim(bayo, "slip-7", "five plates"));
    }

    @Test
    void aCrashedClaimCanBeTakenOver() {
        store.claim(ada, "slip-8", "two plates");
        jdbc.update("UPDATE idempotency_keys SET claimed_at = now() - interval '61 seconds'");
        assertEquals(new OtherRequest(), store.claim(ada, "slip-8", "five plates"));
        assertEquals(new Yours(), store.claim(ada, "slip-8", "two plates"));
        assertEquals(new StillWorking(), store.claim(ada, "slip-8", "two plates"));
    }

    @Test
    void twentyAtOnceGiveOneOwner() throws Exception {
        for (int round = 1; round <= 20; round++) {   // a race needs luck, so we give it twenty chances
            String key = "crowd-" + round;
            CyclicBarrier startLine = new CyclicBarrier(20);
            List<Future<Claim>> claims = new ArrayList<>();
            try (var threads = Executors.newFixedThreadPool(20)) {
                for (int i = 0; i < 20; i++) {
                    claims.add(threads.submit(() -> {
                        startLine.await();   // nobody runs before all twenty are here
                        return store.claim(ada, key, "two plates");
                    }));
                }
            }
            int owners = 0;
            for (Future<Claim> claim : claims) {
                if (claim.get().equals(new Yours())) {
                    owners++;
                }
            }
            assertEquals(1, owners);
        }
    }
}
```

## Step 5: can this test fail?
<!-- bite: a7749f11-70e9-41cb-9bac-5ca09ec9c5d3 -->

`@ActiveProfiles("postgres")` makes this test use the real store. The database makes the decision here, so a fake can't tell us anything.

**Why the start line, and twenty rounds?** Our first version of this test had neither. It passed, and it also passed when we broke the store on purpose. The 20 threads started one after another, so the first was done before the others came. A race test that can't fail is worth nothing. So break your code once, and see that the test notices.

And look at `aCrashedClaimCanBeTakenOver`. We don't wait a minute. We change the time in the row, as if a minute had passed.

No route uses the store yet, so no older test changes, and there are still 39 routes.

## The Java in this lesson
<!-- bite: c5a9f1e7-4e0a-4b57-8935-a44e0211e969 -->

1. **`sealed interface Claim permits ...`**: Only the types on the list may be a `Claim`.
2. **`record Yours()`**: A record with nothing inside. Its name says everything. Two of them are always equal, which makes the test easy to write.
3. **`"""`**: A text block. It holds several lines, just as you see them.
4. **`make_interval(secs => :seconds)`**: This is PostgreSQL, not Java. It turns the number 60 into 60 seconds of time.
5. **`computeIfPresent`**: Changes the value for a key, but only if the key is there.

## Your project so far
<!-- bite: 4c3df28a-6336-44ae-a695-5ebbcc696624 -->

```text
mama-put/
└── src/
    ├── main/resources/db/migration/
    │   └── V010__idempotency_keys.sql         ← NEW: the box, and one order per key
    ├── main/java/com/mamaput/mamaput/shared/
    │   ├── IdempotencyStore.java              ← NEW: four possible answers
    │   ├── PgIdempotencyStore.java            ← NEW
    │   └── InMemoryIdempotencyStore.java      ← NEW: its twin without a database
    └── test/java/com/mamaput/mamaput/shared/
        └── IdempotencyStoreTest.java          ← NEW
```

## Common pitfalls
<!-- bite: ee7c593a-d8b4-4270-847e-6a7f556aeda7 -->

1. **A new key for each retry.** Then every retry looks like a new order. One key for one *tap*.
2. **Keys without an owner.** Then one customer can read another's answer.
3. **Looking first and inserting after.** Two at once both see nothing.
4. **No way out after a crash.** The key stays "still working" for ever.
5. **Keeping keys for ever.** The table only grows. We delete old ones in [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs and Queues 1]].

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

   Sending POST twice makes two orders. The other three have the same effect the second time.

   </details>

2. <!-- q: mcq id="ca306c84" -->
   Ada taps "Place order" once, her app retries three times after timeouts, then she taps "Place order" again for a second meal. How many different idempotency keys should the app send?

   - [x] 2
   - [ ] 1
   - [ ] 4
   - [ ] 5

   <details><summary>Answer</summary>

   One key for each tap. The three retries belong to the first tap, so they carry its key.

   </details>

3. <!-- q: open id="8d7debf9" -->
   Why is Ada's key `abc` stored as a different key from Bayo's key `abc`?

   <details><summary>Answer</summary>

   Otherwise Bayo could send Ada's key and get her saved answer, with her order in it.

   </details>

4. <!-- q: open id="56557985" -->
   Two retries with the same new key arrive at the same instant. Why does the store use one `INSERT ... ON CONFLICT` instead of "look for the key, then insert it"?

   <details><summary>Answer</summary>

   Both could look before either has inserted. Both see nothing, and both do the work. With one `INSERT`, the database decides, and exactly one wins.

   </details>

5. <!-- q: gap id="b4fe46a7" answers="fingerprint" -->
   A short text made from the whole request with a hash function, so we notice when a key is used for a different request, is called a ___.

   <details><summary>Answer</summary>

   A fingerprint.

   </details>

6. <!-- q: exact id="6c3833de" answer="60" -->
   The app crashes while it works on Ada's order. After how many seconds can a retry take over the key?

   <details><summary>Answer</summary>

   60. The `INSERT` takes a key over only if it was claimed more than 60 seconds ago and has no answer yet.

   </details>

## Practice
<!-- bite: 4f39b91c-9f0e-4c38-ae9f-78516da6dc2d -->

1. In `PgIdempotencyStore`, replace everything from `ON CONFLICT` to the end of that SQL with `ON CONFLICT (user_id, key) DO NOTHING`. Run `IdempotencyStoreTest`. Which test fails, and what would Ada have noticed? Put it back.
2. Which other routes of ours are POSTs? For each one, say what happens if it arrives twice, and whether a key would help.

**Done when** you can say why the crash test failed, and you've found the route besides orders where a repeat hurts most.

## Before moving on
<!-- bite: 6c7689df-4a6a-494d-9529-8e280d2dc6db -->

We have a box for the slips, and each slip goes to exactly one request.

But nobody asks the box yet. If Ada retries now, she still gets two orders.

**Next:** [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2: Replays, Races and a Database Backstop]]. We put the store in front of the orders, and see what happens when everything goes wrong at once.

## Related
<!-- bite: 36b5188e-74d3-4609-ab3b-dabd9e6a883c -->

- [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|Previous: Security 2]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: the idea in any framework

## About this lesson
<!-- bite: 6bb7c6f3-09f4-44e9-be37-4186c6639ad8 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All the tests pass, with 20 requests asking for one key at the same time. We removed the takeover on purpose, and the crash test failed. Building the index on a table with millions of orders was not tried.
- **Level:** Advanced. Lesson 34, part 1 of 2 on idempotency, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers which HTTP methods are safe to repeat, idempotency keys, and a store in which the database gives each key to one request.
