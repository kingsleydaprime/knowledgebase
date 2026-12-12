---
id: 77e8a7c0-2a9d-4580-9621-06b5c0af71b9
---

# Idempotency 1: Keys and the Store

Networks fail in the worst possible place: after the server has done the work, before the client hears the answer. The client can't tell "it failed" from "it worked and the answer got lost", so it retries — and a retried "place this order" places two. How does the server make one intention happen exactly once, however many times it's sent?

## Before you start
<!-- bite: 4b935618-543a-402c-a080-efa1ae9e565b -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]], so v2 needs logins, is rate-limited, and `cargo test` passes.
2. Read [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] if you want the idea first. Not required.

After this lesson you will be able to:

1. Say which HTTP methods are idempotent already, and which need help.
2. Design an `Idempotency-Key` scheme: claim, run once, save, replay.
3. Claim a key safely when two copies of a request arrive at the same instant, and take over a claim whose server died.

## What an idempotency key is
<!-- bite: ea02970b-66c6-46ef-a1fd-9fe14b1bec76 -->

**An idempotency key is a name the client gives one intention — "this order" — and sends unchanged on every retry of it, so the server can do the work once and answer every retry from its notebook.** A request is idempotent when sending it twice has the same effect as sending it once. Most HTTP methods already are; `POST` is not, and `POST /v2/orders` is the one with money attached. The key is made once, when the customer taps "order", not again on each attempt — a fresh key per attempt looks exactly like a new order.

This is part 1 of 2. Here the plan, the table and the one-statement claim. [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]] builds the middleware that replays answers and the database backstop under it.

## Where we stopped
<!-- bite: ed74df87-cdb2-4cba-9d0a-24fe0818f329 -->

Ada orders jollof on the bus. The request reaches Mama Put; the plates are taken and the order saved. Then the bus goes into a tunnel, and the answer never arrives. Ada's app waits, gives up, and does what every good app does: it tries again. Mama cooks two jollofs. Ada gets one and pays for two.

Nothing in our code is wrong. Each request did exactly what it should. The problem is that two requests were really one *intention*, and the server can't tell.

## Think of it like this
<!-- bite: 7c4bedcb-048d-4de6-aba9-06340fc1ea60 -->

Ada sends her little brother to Mama's with an order slip. He comes back without the food: "I don't know if she got it, it was busy." So Ada writes a new slip and sends him again. Now Mama has two slips, and cooks twice.

So Ada starts numbering her slips. "Order 17: one jollof." If the brother isn't sure, he takes *the same slip* back. Mama checks her notebook: "17? Already done, here's your receipt." One jollof.

The number is the **idempotency key**. Mama's notebook is the table that remembers each key and its answer.

**Where the picture stops working.** Mama can see the brother waiting while she's still cooking order 17. Our server can get the second copy of a request *while the first is still running*, on another thread or another copy of the app. So "check the notebook" must be a single step that two requests can't do at the same time.

## Terms used in this lesson
<!-- bite: 4a55c73b-1afb-4d0b-bc88-1e37487c448c -->

1. **Idempotent**: This describes a request whose effect is the same however many times it's sent.
2. **Idempotency key**: This is a unique value the client makes for each *intention* (each order, not each attempt), sent in the `Idempotency-Key` header, the same on every retry.
3. **Claim**: This is the server marking a key as "being worked on", so a second copy of the request knows to wait.
4. **Replay**: This is answering a retry with the saved answer to the first request, without doing the work again.
5. **Request fingerprint**: This is a hash of what the request asked for, so the server can tell a retry from a different request that reused a key by mistake.

## Step 1: which methods are already safe?
<!-- bite: d690388f-ee33-4f72-9208-ed9ae4801ca0 -->

By HTTP's rules:

1. **`GET`** only reads. Send it a hundred times; nothing changes.
2. **`PUT`** and **`DELETE`** are idempotent by meaning: "make the dish *this*", "make order 7 gone". The second time finds it already so. ([[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|Routing and Extractors]]' `DELETE` answers 404 the second time, which is a different answer but the same effect.)
3. **`PATCH`** depends on what it says. "Set `portionsLeft` to 20" is idempotent; "add 5 plates" wouldn't be. Ours all set values, so they're safe.
4. **`POST`** means "do this", and doing it twice does it twice. **`POST /v2/orders` is the one that needs help**, and it's the one with money attached.

## Step 2: the plan
<!-- bite: 46530000-5ead-41e2-a22a-a20031390692 -->

The client makes a key per order (a UUID is perfect), sends it as `Idempotency-Key`, and sends *the same key* on every retry of that order. On the server, for a `POST` with a key:

1. **Fingerprint the request**: a hash of its path and body.
2. **Claim the key**, for this customer, in one statement.
3. **If we got the claim**, run the request. If it succeeded, save its status, body and `Location`. If it was refused, give the key back.
4. **If someone else holds it and it's answered**, and the fingerprint matches, **replay** the saved answer. If the fingerprint differs, refuse: that's a different request reusing a key, which is a client bug.
5. **If someone else holds it and it isn't answered yet**, answer 409 "still working on it", with `Retry-After: 1`.

Keys belong to a customer, so Ada's key `order-1` and Bayo's `order-1` never clash. That's why this is for v2, where every order has a logged-in customer.

**Why only save successes?** [[backend/frameworks/axum/02-the-core-backend/009-errors-1|Errors 1]] put the writing of error bodies in `write_problems`, the outermost layer. This middleware sits further in, so when a handler refuses with an `ApiError`, the response passing through here has a status and no body yet. More importantly, a refusal *changed nothing*: no plates taken, no order saved. Retrying it is safe, and might even work (Mama may have cooked more). So a refusal gives the key back, and only a success is saved for replaying.

## Step 3: the table
<!-- bite: 52c83e43-a231-44d9-a0ab-9c474c835309 -->

`migrations/0009_idempotency.sql`:

```sql
-- One row per (customer, key): the first request's fingerprint, and its answer once there is one.
CREATE TABLE idempotency_keys (
  user_id           bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  key               text   NOT NULL CHECK (length(key) BETWEEN 1 AND 255),
  request_hash      text   NOT NULL,
  response_status   smallint,            -- NULL while the first request is still running
  response_body     bytea,
  response_location text,
  created_at        timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, key)
);

-- The second layer: whatever happens to the table above, one key can only ever make one order.
ALTER TABLE orders ADD COLUMN idempotency_key text;
CREATE UNIQUE INDEX orders_customer_idempotency_key_idx ON orders (customer_id, idempotency_key);
```

1. **`PRIMARY KEY (user_id, key)`**: one row per customer and key, enforced by Postgres. That's what makes the claim safe.
2. **`response_status` is `NULL` while the first request runs.** "Claimed but not answered" and "answered" are the same row, told apart by this column.
3. **`bytea`** stores bytes: the response body, exactly as it was sent.
4. **The second half is step 6.** Read past it for now.

## Step 4: the store
<!-- bite: 2ab9122a-f029-4f0e-b9bb-c92f8eeb2228 -->

`src/http/idempotency.rs`. The claim:

```rust
    /// Claims the key for this request, in one statement, so two requests at once can't both win.
    /// A claim that was never answered (the server stopped mid-request) is taken over after a minute.
    pub async fn claim(&self, user_id: i64, key: &str, request_hash: &str) -> Result<Claim, StoreError> {
        let won = sqlx::query_scalar!(
            r#"INSERT INTO idempotency_keys (user_id, key, request_hash) VALUES ($1, $2, $3)
               ON CONFLICT (user_id, key) DO UPDATE SET request_hash = EXCLUDED.request_hash, created_at = now()
                 WHERE idempotency_keys.response_status IS NULL AND idempotency_keys.created_at < now() - interval '1 minute'
               RETURNING true AS "won!""#,
            user_id,
            key,
            request_hash
        )
        .fetch_optional(&self.pool)
        .await?;
        if won.is_some() {
            return Ok(Claim::New);
        }
```

This is the most important statement in the lesson. Read it in three parts:

1. **`INSERT ...`**: try to add the row. If no row has this customer and key, it goes in, `RETURNING true` gives a row back, and we've won the claim.
2. **`ON CONFLICT (user_id, key) DO UPDATE ... WHERE ...`**: if the row is already there, *usually* do nothing, so no row comes back and we've lost. The one exception is the `WHERE`: a claim that was never answered and is over a minute old. That's a request whose server stopped half-way (a crash, a deploy). Without this, its key would be stuck at "still working on it" forever. With it, a retry a minute later takes the claim over.
3. **It's one statement.** Two copies of a request arriving at the same instant both try to insert; the primary key lets exactly one in. The other sees the conflict. There's no gap between "check" and "claim" for anything to slip into. It's the last plate from [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]], again.

(`AS "won!"` tells sqlx the column can't be `NULL`; the `!` is how its macros say "trust me".)

If we lost, we look at what's there, and say what we found:

```rust
/// What `claim` found.
pub enum Claim {
    /// Nobody has used this key: it's ours now, so run the request.
    New,
    /// Another request with this key is still running.
    InProgress,
    /// It's been answered. Replay the answer, if the request is the same one.
    Done { request_hash: String, status: u16, body: Vec<u8>, location: Option<String> },
}
```

```rust
        Ok(match (row.response_status, row.response_body) {
            (Some(status), Some(body)) => Claim::Done {
                request_hash: row.request_hash,
                status: status as u16,
                body,
                location: row.response_location,
            },
            _ => Claim::InProgress,
        })
```

`complete` fills in the answer, and `release` deletes an unanswered claim (`AND response_status IS NULL`, so it can never delete a saved answer).

## Seeing one key claimed once
<!-- bite: f225b52f-8f8a-43de-a617-5b7b2a2630f7 -->

Two copies of the same request arrive at the same instant. Both try the same `INSERT`; the primary key on `(user_id, key)` lets exactly one in, and the other gets no row back. A claim nobody answered for over a minute — a server that stopped half-way — can be taken over by the retry.

![Two requests with the same key at the same instant: one INSERT wins the claim in the idempotency_keys table, the other finds the claim already held; an unanswered claim older than a minute can be taken over](../../../images/ax-idempotency-claim.svg)

## The Rust in this lesson
<!-- bite: 84b38415-bc9c-4b4a-ac6a-f0a6e15f9917 -->

1. **`INSERT ... ON CONFLICT ... DO UPDATE ... WHERE ... RETURNING`** in a checked query, and **`AS "won!"`** to say a column is never `NULL`.
2. **An enum for a store's answer**, `Claim`, with a variant carrying named fields.

(The middleware's `into_parts`, `to_bytes` and `drop(tx)` are [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]'s list.)

## Your project so far
<!-- bite: 92f8a7a7-dcb9-42ec-ad8b-1223111c14dd -->

```text
mama-put/
├── migrations/
│   └── 0009_idempotency.sql   ← idempotency_keys; orders.idempotency_key, unique per customer
└── src/
    └── http/
        └── idempotency.rs     ← IdempotencyStore (claim, complete, release), Claim
```

Only the new or changed files are shown. The middleware and the wiring are [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]'s tree.

## Common mistakes
<!-- bite: e1f4b2c0-ead1-4f71-a112-9e080bd37a35 -->

1. **"Check, then claim" in two statements.** Two copies at the same instant both see nothing and both run. Claim in one statement.
2. **A key per attempt instead of per intention.** Every retry looks new. The key is made once, when the customer taps.
3. **Claims that never expire.** A crash leaves the key "in progress" forever. Let an old, unanswered claim be taken over.
4. **Keys shared between customers.** Ada's `order-1` replays to Bayo. Scope them by user.

(Refusals, fingerprints and the crash gap are [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]'s.)

## Check your understanding
<!-- bite: 4066412e-4c14-4624-b1d9-705254301e70 -->

Try each one before you open the answer. (The replay, refusal and backstop questions are [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]'s quiz now.)

1. <!-- q: open id="e7232d67" -->
   Why is `POST /v2/orders` the route that needs an idempotency key, and `PATCH /v2/menu/{id}` doesn't?

   <details><summary>Answer</summary>

   Because `POST` means "do this", and doing it twice does it twice: two orders, two charges. Our `PATCH`es set values ("`portionsLeft` is 20"), so sending one twice leaves things the same as sending it once.

   </details>

2. <!-- q: open id="90f6a2df" -->
   What is the `WHERE` in the claim's `ON CONFLICT ... DO UPDATE` for?

   <details><summary>Answer</summary>

   To take over a claim that was never answered and is over a minute old: a request whose server stopped half-way. Without it, that key would say "still working on it" forever.

   </details>

3. <!-- q: open id="f652fd11" -->
   Ada and Bayo both use the key `order-1`. Why doesn't Bayo's retry replay Ada's order?

   <details><summary>Answer</summary>

   Because the claim is keyed by `(user_id, key)`: keys belong to a customer. Ada's `order-1` and Bayo's `order-1` are different rows in `idempotency_keys`, so neither can claim, answer or replay the other's.

   </details>

4. <!-- q: mcq id="3e46c6bf" -->
   Two copies of a request with the same key arrive at the same instant. What does Postgres do with the two `INSERT`s?

   - [ ] Both go in, and the server sorts it out afterwards
   - [ ] The first is refused with an error, and the client must make a new key
   - [x] Exactly one goes in; the other conflicts and gets no row back from `RETURNING`

   <details><summary>Answer</summary>

   Exactly one goes in. The primary key on `(user_id, key)` lets one insert win; the other sees the conflict, gets nothing back, and knows the claim is held by somebody else (see [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]] for the 409 it then receives).

   </details>

## Practice
<!-- bite: fe8d23fe-5853-4254-b518-dac4934c846a -->

1. Delete keys older than 24 hours: write the SQL, and decide where it should run ([[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|Background Jobs 2]]' sweeper has a home for it).
2. Make the fingerprint include the user's id and the method too. Is either needed, given the table's key and the `POST` check?

**Done when** `POST /v2/orders` has a claim that two copies at the same instant can't both win, keys are scoped per customer, a claim over a minute old with no answer can be taken over, and `cargo test` passes.

## Before moving on
<!-- bite: 76d16699-9722-4524-8a00-e25ff4ba5f03 -->

The notebook exists: one row per customer and key, claimed in a single statement, answered or taken over. But a notebook alone answers nobody. The claim has to become behaviour — run the request once, save its answer, replay it to retries, refuse the ones that shouldn't run.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Idempotency 2]]. The middleware with its four outcomes, and the second layer in the database.

## Related
<!-- bite: 3658efb0-0d43-4dbb-807b-a766cf2e8814 -->

- [[backend/frameworks/axum/04-who-can-do-what/035-security-2|Previous: Security 2]]
- [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|Next: Idempotency 2]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea, and how clients should retry
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the guarded update and rollback on `Drop` this lesson leans on

## About this lesson
<!-- bite: bd9ffc1e-828f-4abb-b71d-5887ce69f5e0 -->

- **Not run yet:** brought to the standard on 2026-12-12 (question line, "What an idempotency key is" bite, picture, tagged quiz split from part 2, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 36, part 1 of 2 on idempotency, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and sqlx 0.9. Covers which HTTP methods are idempotent already, the `Idempotency-Key` scheme scoped per customer, the plan (fingerprint, claim, run once, save, replay), the `idempotency_keys` table with `response_status` NULL while the first request runs, why only successes are saved, and claiming a key in one `INSERT ... ON CONFLICT ... DO UPDATE ... WHERE` statement with takeover of a stale, unanswered claim.
- **Written:** split from the old lesson *Idempotency* on 2026-12-10 into 2 parts; this is part 1. Brought to the standard on 2026-12-12.
