---
id: 3be65af7-6c7f-4157-ae11-a8c7d8dd8067
---

# Idempotency 2: Replays, Races and a Database Backstop

[[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]] claimed the key in the store — but a claim alone answers nobody. How does middleware turn that claim into "run once, save, replay", "wait", or "that's a different request"? And what stops a second order when the server dies between placing it and saving the answer?

## Before you start
<!-- bite: 71524f4b-85cf-4860-a39e-004ae8d0eccd -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]], so the `idempotency_keys` table exists and the claim statement lets exactly one of two copies win.

After this lesson you will be able to:

1. Write the middleware's four outcomes: pass through, run and save, replay, and refuse — and release the key on a refusal.
2. Say what the phone app must do with its key for any of this to work.
3. Add the second layer in the database, so even a crash in the wrong place can't make two orders.

## What answering a retry is
<!-- bite: 77dae1a4-1c45-4ffd-a08c-6b84c7f50784 -->

**Answering a retry means deciding, from the claim one request left behind, which of four things this request gets: the old behaviour (it takes no part), a fresh run whose answer is saved, the saved answer replayed, or a refusal.** A retry that arrives while the first request still runs is told to wait. A refusal frees the key, because nothing happened and running again is safe. And because the order and the saved answer are two different writes, a second, dumber guard in the database itself makes two orders impossible whatever the middleware does.

This is part 2 of 2 on idempotency. Here the middleware goes on v2's orders, the phone app's half of the promise is spelled out, and the unique index closes the crash gap.

## Where we stopped
<!-- bite: 0b6e7c86-6a8b-4360-9b3d-95e11c7978d8 -->

The claim works: two copies at the same instant, one winner. But nothing reads the claim yet. A retry today runs the request again and cooks a second jollof, a different request reusing a key replays nothing because nothing is saved, and if the server died mid-request the key sits unanswered until the takeover in [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]].

## Terms used in this lesson
<!-- bite: 36ef19e5-ebcb-475c-9e73-08ebeb4715e0 -->

1. **Takeover**: This is a retry claiming a key whose first request never answered and is over a minute old, because that server most likely stopped half-way.
2. **Second layer (backstop)**: This is the unique index on `(customer_id, idempotency_key)` in the orders table, which refuses a second order with the same key even if the middleware is skipped entirely.

(Idempotent, idempotency key, claim, replay and request fingerprint are [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]'s Terms.)

## Step 5: the middleware
<!-- bite: f0135138-6ebf-4add-a15f-ba6286dea674 -->

The rest of the file. It needs a store and the token keys, so its state is a small struct with `#[derive(FromRef)]`:

```rust
/// What the middleware needs: somewhere to keep keys, and a way to tell who's asking.
#[derive(Clone, FromRef)]
pub struct Idempotency {
    pub store: IdempotencyStore,
    pub keys: Keys,
}
```

The start: who takes part, and the fingerprint:

```rust
pub async fn idempotent(State(state): State<Idempotency>, req: Request, next: Next) -> Response {
    // Only a POST with a key takes part. Everything else passes straight through.
    let Some(key) = req.headers().get("idempotency-key").cloned() else {
        return next.run(req).await;
    };
    if req.method() != axum::http::Method::POST {
        return next.run(req).await;
    }
    let key = match key.to_str() {
        Ok(k) if (1..=255).contains(&k.len()) => k.to_owned(),
        _ => return bad_key("Use 1 to 255 plain characters, like a UUID.").into_response(),
    };
    // Keys belong to a customer. No valid token: let the handler give its 401.
    let token = req.headers().get(header::AUTHORIZATION).and_then(|v| v.to_str().ok()).and_then(|v| v.strip_prefix("Bearer "));
    let Some(who) = token.and_then(|t| state.keys.check_access(t)) else {
        return next.run(req).await;
    };

    // The fingerprint of this request: the same key with a different body is a mistake, not a retry.
    let (parts, body) = req.into_parts();
    let Ok(bytes) = to_bytes(body, 16 * 1024).await else {
        return ApiError::new(StatusCode::PAYLOAD_TOO_LARGE, "body-too-large", "Body too large", "At most 16 KB.").into_response();
    };
    let request_hash = hex::encode(Sha256::new().chain_update(parts.uri.path()).chain_update(b"\n").chain_update(&bytes).finalize());
```

1. **No key, or not a `POST`: pass straight through.** The key is optional. A client that doesn't send one gets exactly the old behaviour.
2. **No valid token: pass through too**, and the handler's `AuthUser` gives its usual 401. The middleware doesn't repeat that job; it only needs to know whose key this is. It reads the token directly, because a `from_fn` middleware's extractors use the middleware's own state, not `AppState`.
3. **`req.into_parts()`** splits the request into its head and its body. The body is a stream that can only be read once, so we read it all (`to_bytes`, capped at [[backend/frameworks/axum/02-the-core-backend/008-validation-2|Input Validation 2]]'s 16 KB), hash it, and later build a new request from the head and the bytes, for the handler to read as if nothing happened.
4. **The fingerprint is the path and the body.** `Sha256::new().chain_update(...)` feeds pieces into one hash; the `\n` between them stops `/a` + `bc` and `/ab` + `c` hashing the same.

Then the four outcomes:

```rust
    match state.store.claim(who.user_id, &key, &request_hash).await {
        Err(e) => ApiError::internal(e).into_response(),
        Ok(Claim::InProgress) => {
            let mut response =
                ApiError::new(StatusCode::CONFLICT, "idempotency-in-progress", "Still working on it", "The first request with this key hasn't finished. Try again in a second.")
                    .into_response();
            response.headers_mut().insert(header::RETRY_AFTER, HeaderValue::from_static("1"));
            response
        }
        Ok(Claim::Done { request_hash: first, status, body, location }) => {
            if first != request_hash {
                return ApiError::new(
                    StatusCode::UNPROCESSABLE_ENTITY,
                    "idempotency-key-reused",
                    "Key already used",
                    "That key was used for a different request. Use a new key for a new request.",
                )
                .into_response();
            }
            replay(status, body, location)
        }
        Ok(Claim::New) => {
            let response = next.run(Request::from_parts(parts, Body::from(bytes))).await;
            if !response.status().is_success() {
                // Refused or failed: nothing happened, so the same key may try again.
                if let Err(e) = state.store.release(who.user_id, &key).await {
                    tracing::error!(cause = %e, "couldn't release an idempotency key");
                }
                return response;
            }
            let (mut head, body) = response.into_parts();
            let Ok(body) = to_bytes(body, MAX_SAVED_RESPONSE).await else {
                return ApiError::internal("a response too big to save for replaying").into_response();
            };
            let location = head.headers.get(header::LOCATION).and_then(|v| v.to_str().ok());
            if let Err(e) = state.store.complete(who.user_id, &key, head.status.as_u16(), &body, location).await {
                tracing::error!(cause = %e, "couldn't save a response for replaying");
            }
            head.headers.remove(header::CONTENT_LENGTH);
            Response::from_parts(head, Body::from(body))
        }
    }
}
```

1. **`Claim::New`**: run the real request, rebuilt from its parts. Then, on success, read the *response's* body too (the same one-time stream problem), save it, and send it on, rebuilt.
2. **If saving fails, the customer still gets their answer.** The order *was* placed; refusing to say so would be worse. The error is logged, and step 6 makes sure a retry still can't place a second order.
3. **`Claim::Done` with a different fingerprint**: a 422. It's a client bug (a key reused for a new order), and replaying the old order would be wrong in a way they'd never notice.

And the replay itself:

```rust
/// The first answer, again, marked so the client can tell.
fn replay(status: u16, body: Vec<u8>, location: Option<String>) -> Response {
    let status = StatusCode::from_u16(status).unwrap_or(StatusCode::OK);
    let mut response = (status, [(header::CONTENT_TYPE, "application/json")], body).into_response();
    response.headers_mut().insert("idempotent-replayed", HeaderValue::from_static("true"));
    if let Some(location) = location.and_then(|l| HeaderValue::from_str(&l).ok()) {
        response.headers_mut().insert(header::LOCATION, location);
    }
    response
}
```

The same status, the same body, the same `Location`, plus **`Idempotent-Replayed: true`**, so a client (or someone debugging) can see this was a replay. [[backend/frameworks/axum/04-who-can-do-what/034-security-1|Security 1]]'s CORS layer adds it to `expose_headers`, so a web app can read it.

### Where it goes

Only v2's orders, in `app`:

```rust
        .merge(
            orders::router::<_, version::V2>()
                .route_layer(middleware::from_fn_with_state(state.idempotency.clone(), http::idempotent)),
        )
```

`route_layer` on the v2 orders router alone: the `GET`s there pass straight through (not a `POST`), and v1, frozen, is untouched. `AppState` gains `idempotency: http::Idempotency`, built in `main` from the pool and the keys. And the docs say so: `place_order` gains a header parameter, `Idempotency-Key`, with a description telling the phone team what to send.

## Step 6: the second layer, in the database
<!-- bite: 87d84f00-35f6-40a5-b376-febfc02bffd5 -->

There's still one gap. The handler commits the order, and then, before `complete` saves the answer, the server dies. The claim stays unanswered. A minute later, Ada's retry takes the claim over (step 4), runs the request again, and places a second order.

The middleware can't close that gap, because the order and the saved answer are written by two different statements. So the order itself remembers its key. The unique index from step 3, on `(customer_id, idempotency_key)`, and in the store:

```rust
        let order = sqlx::query_as!(
            Order,
            r#"INSERT INTO orders (customer_id, idempotency_key, dish_id, quantity, total_kobo) VALUES ($1, $2, $3, $4, $5)
               ON CONFLICT (customer_id, idempotency_key) DO NOTHING
               RETURNING id, customer_id, dish_id, quantity, total_kobo AS "total: Kobo", status AS "status: Status""#,
            customer_id,
            idempotency_key,
            dish_id,
            quantity,
            price * i64::from(quantity)
        )
        .fetch_optional(&mut *tx)
        .await?;

        let Some(order) = order else {
            // This customer already placed an order with this key. Roll back the plate we just took
            // (dropping `tx` does it), and give back the first order.
            drop(tx);
            let first = sqlx::query_as!(
                Order,
                r#"SELECT id, customer_id, dish_id, quantity, total_kobo AS "total: Kobo", status AS "status: Status"
                   FROM orders WHERE customer_id = $1 AND idempotency_key = $2"#,
                customer_id,
                idempotency_key
            )
            .fetch_one(&self.pool)
            .await?;
            return Ok(Some(first));
        };
```

1. **`ON CONFLICT ... DO NOTHING`**: a second order with the same customer and key isn't inserted, and no row comes back.
2. **`drop(tx)`** rolls back the transaction, giving back the plate the guarded `UPDATE` just took. [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]' rollback-on-`Drop`, called on purpose. (`drop` would happen at the `return` anyway; writing it says it's meant.)
3. **Then the first order is returned**, as if it had just been placed.
4. **`NULL`s never clash in a unique index.** v1's orders have no customer, and orders without a key have no key, so neither is affected.

The handler reads the key with a tiny extractor, `IdempotencyKey(Option<String>)`, that never refuses, and passes it through `OrderService::place` to the store. So the guarantee is in two places, for two different failures: the middleware replays answers and stops races; the index stops a second order, whatever else goes wrong.

A database test for the second layer:

```rust
    #[sqlx::test]
    async fn one_key_makes_one_order_and_takes_one_plate(pool: PgPool) {
        let orders = service_at(&pool, 12).await;
        sqlx::query!("INSERT INTO users (email, name, password_hash) VALUES ('ada@example.com', 'Ada', 'x')").execute(&pool).await.unwrap();

        let new = || NewOrder { dish_id: 1, quantity: 2 };
        let first = orders.place(new(), Some(1), Some("phone-retry-1")).await.unwrap();
        let again = orders.place(new(), Some(1), Some("phone-retry-1")).await.unwrap();
        assert_eq!(first.id, again.id, "the same order back");

        let left = sqlx::query_scalar!("SELECT portions_left FROM dishes WHERE id = 1").fetch_one(&pool).await.unwrap();
        assert_eq!(left, 3, "5 plates, minus 2, once");
    }
```

It calls the service twice, skipping the middleware entirely, as a crash-and-retry would: one order, and the plates taken once.

## Seeing a retry answered four ways
<!-- bite: fd71f124-fead-45df-8501-bb627cdb2230 -->

The retry gets order 8 again, marked `Idempotent-Replayed`; the same key with a different body is a 422; two at the same instant get one order and one "wait"; and a refusal gives its key back, so the same key works once there are plates. Underneath all of it, the unique index on the order itself stops a second order even when the server dies between the order and the saved answer.

![The middleware's four outcomes for a keyed POST: run and save, replay the saved answer, 409 while in progress, 422 for a reused key with a different fingerprint, with a refusal releasing the key — and the unique index on (customer_id, idempotency_key) returning the first order if a crash-and-retry ever reaches the handler twice](../../../images/ax-idempotency-replay.svg)

## Trying it
<!-- bite: af0ca0fe-d48d-44b8-9d8c-7324652a680b -->

From a run of this lesson's code, as Ada:

```text
$ first try, key A
HTTP/1.1 201 Created
location: /v2/orders/8
{"data":{"id":8,"dishId":2,"quantity":2,"total":{"amount":240000,"currency":"NGN"},"status":"pending"}}

$ the retry, key A
HTTP/1.1 201 Created
idempotent-replayed: true
location: /v2/orders/8
{"data":{"id":8,"dishId":2,"quantity":2,"total":{"amount":240000,"currency":"NGN"},"status":"pending"}}

$ key A, different body
HTTP/1.1 422 Unprocessable Entity
{"type":".../problems/idempotency-key-reused","title":"Key already used",...}

$ two at the same instant, key B
HTTP/1.1 409 Conflict
{"type":".../problems/idempotency-in-progress","title":"Still working on it",...}
HTTP/1.1 201 Created
location: /v2/orders/9

$ key C, no plates left
HTTP/1.1 422 Unprocessable Entity
{"type":".../problems/not-enough-portions",...}

$ key C again, after Mama cooks more
HTTP/1.1 201 Created
location: /v2/orders/10
```

The retry is the same order 8, byte for byte. The two at once got one order and one "wait". The refused order gave its key back, so the same key worked once there were plates. And the database ends with three orders that have keys, one per key.

`cargo test` runs 25.

## What the client must do
<!-- bite: f3b5a856-1e79-444e-ada8-9628906e164e -->

The server can only keep its half of the promise. The phone app must:

1. **Make one key per intention**, a fresh UUID when the customer taps "order", and keep it until that order is settled.
2. **Send the same key on every retry** of that order, and a new key for a new order. Making a fresh key per attempt defeats the whole thing.
3. **On 409 `idempotency-in-progress`**, wait `Retry-After` seconds and retry with the same key.
4. **Back off between retries** (wait 1 second, then 2, then 4), so a struggling server isn't flooded with retries.

The docs page says so, in `place_order`'s description of the header.

## The Rust in this lesson
<!-- bite: 689c2d19-fdc7-4900-a430-e85feb6a0bf3 -->

1. **`#[derive(FromRef)]` on a middleware's own state**, so it can hold several things.
2. **`Request::into_parts` and `Request::from_parts`**, and the same for `Response`: take apart, read the body, put back together.
3. **`axum::body::to_bytes(body, limit)`**: read a whole body, refusing one over the limit.
4. **`Body::from(bytes)`**: a body from bytes in memory.
5. **`Sha256::new().chain_update(...).finalize()`**: hash several pieces as one.
6. **`StatusCode::from_u16` and `is_success`**.
7. **`drop(tx)`**: end a value's life early, on purpose, here to roll back.
8. **A match guard on a `Result`**, `Ok(k) if (1..=255).contains(&k.len()) =>`.

(The claim's `ON CONFLICT` statement and the `Claim` enum are [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]'s list.)

## Your project so far
<!-- bite: a49c8856-1ee6-40f5-a85d-d9d338d656e2 -->

```text
mama-put/
└── src/
    ├── main.rs            ← + Idempotency { store, keys }
    ├── lib.rs             ← AppState.idempotency; the middleware on v2's orders router
    ├── docs.rs            ← place_order documents the Idempotency-Key header
    ├── http/
    │   ├── idempotency.rs ← IdempotencyStore (claim, complete, release), Claim, idempotent, replay, IdempotencyKey
    │   └── security.rs    ← CORS exposes Idempotent-Replayed
    └── orders/
        ├── store.rs       ← the order INSERT carries the key; ON CONFLICT returns the first order
        ├── service.rs     ← place takes the key; 1 more test
        └── handlers.rs    ← place reads IdempotencyKey
```

Only the new or changed files are shown. The `0009_idempotency.sql` migration is [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]'s tree.

## Common mistakes
<!-- bite: 4b9ef14f-dc0f-4d27-848e-59cefbbaea74 -->

1. **Replaying for a different body.** A reused key replays the wrong order. Fingerprint the request.
2. **Saving refusals.** A 422 for no plates would replay forever, even after Mama cooks more. A refusal changed nothing; let it run again.
3. **Only the middleware.** A crash between the order and the saved answer still makes two orders. Put the key on the order too.
4. **Reading a body twice.** It's a stream. Read it once into bytes, then rebuild the request.

(Check-then-claim, keys per attempt, claims that never expire and keys shared between customers are [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]'s.)

## Check your understanding
<!-- bite: f9c03cbc-b3f1-4009-8020-97a5557f1ce3 -->

Try each one before you open the answer. (The methods, takeover and per-customer questions are [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1]]'s quiz now.)

1. <!-- q: open id="e48ac8e2" -->
   Two copies of a request with the same key arrive at the same instant. What does Postgres do with the two `INSERT`s, and what does each client get?

   <details><summary>Answer</summary>

   The primary key on `(user_id, key)` lets exactly one insert in. That one gets a row back from `RETURNING` and runs the request. The other conflicts, gets nothing back, reads the row, finds no answer yet, and gets a 409 "still working on it" with `Retry-After: 1`.

   </details>

2. <!-- q: mcq id="88d2447d" -->
   A retry arrives with a key that is already answered, but its fingerprint differs from the first request's. What happens?

   - [ ] The saved answer is replayed: the key is the key
   - [x] 422 `idempotency-key-reused`: a different request reused a key, which is a client bug
   - [ ] 409 "still working on it", because the fingerprint doesn't match

   <details><summary>Answer</summary>

   422 `idempotency-key-reused`. The fingerprint (path and body) is how a retry is told from a different request that reused a key by mistake. Replaying the old order would quietly give the client an order it didn't mean.

   </details>

3. <!-- q: open id="559e9e9d" -->
   Why are refusals not saved for replaying?

   <details><summary>Answer</summary>

   Because a refusal changed nothing, so running the request again is safe, and might work (more plates, the shop now open). Saving it would replay the old refusal forever. Also, at this layer a refusal has no body yet: `write_problems` writes it further out.

   </details>

4. <!-- q: open id="b97bb7a1" -->
   Why does the middleware read the request body into bytes and build a new request?

   <details><summary>Answer</summary>

   Because a body is a stream that can only be read once. The middleware needs the bytes to fingerprint them, so it reads them, then builds a new request from the head and those bytes, so the handler can read the body as usual.

   </details>

5. <!-- q: open id="2a25d48a" -->
   What failure does the unique index on `(customer_id, idempotency_key)` cover that the middleware can't?

   <details><summary>Answer</summary>

   The server dying after the order is committed but before the answer is saved. The claim stays unanswered; a later retry takes it over and runs again. The unique index means that run can't insert a second order, and returns the first one instead.

   </details>

6. <!-- q: open id="aa7af7cf" -->
   Why must the phone app make the key when the customer taps "order", not when it sends the request?

   <details><summary>Answer</summary>

   Because the key names the intention, "this order", not the attempt. Made at send time, every retry would get a new key and look like a new order.

   </details>

## Practice
<!-- bite: 7b67db89-82e1-4411-b2df-bade26b8fd89 -->

1. Add idempotency to `POST /v2/menu`. What should the second layer be for dishes?
2. Write a `oneshot` test that sends the same order twice through the whole app and checks the second has `idempotent-replayed: true` and the same body.
3. Replay the original `Content-Type` instead of assuming `application/json`: save it in a new column, with a migration.

**Done when** a v2 `POST` with an `Idempotency-Key` runs once and replays its answer to retries (marked `Idempotent-Replayed`), a reused key with a different body is a 422, two at once give one result and one 409, refusals release the key, the same customer and key can never make two orders even if the middleware is skipped, and `cargo test` passes.

## Before moving on
<!-- bite: 4147f248-6420-4f85-b411-4901944bdd54 -->

Mama Put now knows who's calling, what each person may do, defends itself against the everyday attacks, and a retried order happens exactly once. With this lesson's key and [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s guarded plate together, a customer on a bus can tap "order" as many times as the tunnel makes them, and get one jollof.

There are 25 tests now, but they grew one lesson at a time: some test services, some test SQL, two test the whole app with `oneshot`, and there's no shared way to build an app for a test, log in as Ada, or check a problem response. Next lessons close Part 3: testing, with one test app builder, `oneshot` against the whole router, a test for every rule from [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|Authentication]] to here, and what's worth testing at each level.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Testing 1]]. One `TestApp`, and whole-app tests through the real router.

## Related
<!-- bite: 48a3d7b3-0595-43e6-bb40-fcfe3cc745c0 -->

- [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Previous: Idempotency 1]]
- [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|Next: Testing 1]]
- [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|The same lesson in net/http]] — a response recorder, and the same two layers
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the guarded update and rollback on `Drop` this lesson leans on

## About this lesson
<!-- bite: 7f395080-b8eb-493e-98d1-72223faf781a -->

- **Not run yet:** brought to the standard on 2026-12-12 (Before/What/Where/Terms front matter, picture, tagged quiz split from part 1, stale "lesson N" mentions now named links, `**Next:**` and Previous hand-offs, About corrected) without running the code again.
- **Level:** Advanced. Lesson 37, part 2 of 2 on idempotency, in [[backend/frameworks/axum/index|Axum]]. Written for Rust 1.85 or later (built and checked with 1.96), Axum 0.8 and sqlx 0.9. Covers the middleware that buffers request and response bodies with `into_parts`, `to_bytes` and `from_parts`, a request fingerprint over path and body, the four outcomes — pass through, run and save, replay the saved answer with `Idempotent-Replayed`, 409 with `Retry-After` while in progress and 422 for a reused key — releasing the key on refusals and why refusals aren't saved in this design, a second layer with a unique index and `ON CONFLICT DO NOTHING` that returns the first order and rolls back with `drop(tx)`, and what the client must do.
- **Written:** split from the old lesson *Idempotency* on 2026-12-10 into 2 parts; this is part 2. Brought to the standard on 2026-12-12. Earlier part: [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Idempotency 1: Keys and the Store]].
