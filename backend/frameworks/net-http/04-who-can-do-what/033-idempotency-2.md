---
id: a6701650-f566-4da7-9e5a-d234ff546b60
---

# Idempotency 2: Replays, Races and a Database Backstop

Part 1 replayed stored answers — but if the server crashes after committing the order and before saving the answer, a retry runs the handler again. So what stops that second run from placing a second order?

## Before you start
<!-- bite: 571561d4-719d-4f6b-aeb7-fbcc0443794c -->

You should have:

1. Finished [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Idempotency 1: Keys and the Store]], so keys are claimed, answers buffered, saved under `context.WithoutCancel`, and replayed.
2. Read [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]'s transaction, if `pgx.BeginFunc` rollback is fuzzy.

After this lesson you will be able to:

1. Carry the key into the order itself, inside the same transaction as the effect it protects.
2. Follow a crash-then-retry through both layers and say which line stops the duplicate.
3. State the client's half: one key per action, reused on every retry, with growing gaps between tries.

## What the database backstop is
<!-- bite: f54b1b27-191d-4b1d-bbf3-3e46462c41b5 -->

**The database backstop is the idempotency key stored on the effect itself — in the same transaction, under a unique constraint — so a duplicate is impossible even when the stored-answer layer never got to save.** The answer table makes retries smooth; the constraint makes duplicates impossible. This is part 2 of 2.

## Where we stopped
<!-- bite: bb2e42b7-cdbe-482e-a0d4-813ee85167df -->

Idempotency 1 ended with the middleware saving each answer *after* the handler committed its order. That gap — order in the database, answer not yet saved — is exactly where a crash leaves a key stuck `in_progress` and a retry free to run `place` again.

## Step 6: the second layer, in the database
<!-- bite: f4461e21-0e78-40b9-8496-9280b0177e66 -->

Step 5 saves the answer *after* the handler has committed the order. What if the server crashes in that gap: the order is in the database, but `Complete` never ran? The key stays `in_progress`. A retry a minute later takes it over (step 4), and runs `place` again. Without something more, that's a second order.

That's what the unique index on `orders` is for. The key travels into the order itself. In the orders handler, `place` passes it on:

```go
in.IdempotencyKey = idempotency.KeyFrom(r.Context())
```

`NewOrder` gains `IdempotencyKey string` with the tag `` `json:"-"` ``. The `-` means `encoding/json` never reads or writes this field, so a client can't set it from the body; and since our decoder refuses unknown fields ([[backend/frameworks/net-http/02-the-core-backend/007-validation-1|Validation 1]]), a body that tries gets a 400.

Then the Postgres store's `PlaceTakingPortions` takes the whole order, `(ctx, customerID *int64, in NewOrder)`, instead of the dish and quantity separately, and the insert inside the [[backend/frameworks/net-http/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] transaction becomes:

```go
var errDuplicateOrder = errors.New("an order with this idempotency key already exists")

// inside pgx.BeginFunc, after the portions are taken:
order, err = scanOrder(tx.QueryRow(ctx, `
	INSERT INTO orders (customer_id, dish_id, quantity, total_kobo, idempotency_key)
	VALUES ($1, $2, $3, $4, NULLIF($5, ''))
	ON CONFLICT (customer_id, idempotency_key) WHERE idempotency_key IS NOT NULL DO NOTHING
	RETURNING `+orderColumns,
	customerID, in.DishID, in.Quantity, total, in.IdempotencyKey))
if errors.Is(err, ErrOrderNotFound) {
	return errDuplicateOrder // no row came back: this order already exists
}
return err
```

and after `BeginFunc` returns:

```go
if errors.Is(err, errDuplicateOrder) {
	return scanOrder(s.pool.QueryRow(ctx,
		"SELECT "+orderColumns+" FROM orders WHERE customer_id = $1 AND idempotency_key = $2",
		customerID, in.IdempotencyKey))
}
```

Follow what happens on the crash-then-retry:

1. The retry takes the portions again, inside the transaction.
2. The insert hits the unique index, `DO NOTHING` inserts nothing, and `RETURNING` gives no row. `scanOrder` turns "no row" into `ErrOrderNotFound`, and we turn that into `errDuplicateOrder`.
3. Returning an error from the `BeginFunc` function **rolls back** the transaction, which gives back the portions taken in step 1.
4. We look up the order that already exists, and return it as if we'd just made it.

## Seeing the crash gap close
<!-- bite: 04ba22d9-4eed-4162-8200-94f274964ff7 -->

The crash, the takeover, and the line that refuses the duplicate.

![The server commits Ada's order, then crashes before Complete saves the answer, leaving the key in_progress. A retry over a minute later takes the key over and runs place again: it takes the portions, but the insert hits the unique (customer_id, idempotency_key) index, inserts nothing, and the error rolls the transaction back, giving the portions back. The store then finds and returns the original order — 201, one plate, paid once](../../../images/nh-crash-backstop.svg)

Whatever happened to the first layer, the customer gets one order and pays for one plate. `NULLIF($5, '')` turns an empty key into `NULL`, so v1 orders, which have none, are left out of the index and never clash with each other.

That's the pattern for anything involving money: **the key lives in the same transaction as the effect it protects.** The table of answers makes retries smooth; the constraint makes duplicates impossible.

## Trying it
<!-- bite: 697f277f-285e-436e-b241-05b1e5db6339 -->

```bash
KEY=$(uuidgen)   # or: cat /proc/sys/kernel/random/uuid

curl -si -X POST localhost:8080/v2/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dishId":"1","quantity":2}' | head -1
# HTTP/1.1 201 Created

# The "retry": exactly the same request, same key
curl -si -X POST localhost:8080/v2/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dishId":"1","quantity":2}' \
  | grep -E '^HTTP|^Idempotent-Replayed|"id"'
```

Predict before you run the second one: what status, which order ID, and how many portions are left? It answers `201` again, with `Idempotent-Replayed: true` and **the same order ID**, and the portions only went down once.

Then:

1. Same key, `"quantity":5`. Predict: 422 `idempotency-key-reused`.
2. No key at all. Predict: 400 `idempotency-key-required`.
3. Twenty copies of one request with a **new** key, all at once:

```bash
KEY=$(uuidgen)
for i in $(seq 20); do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST localhost:8080/v2/orders \
    -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
    -H "Content-Type: application/json" -d '{"dishId":"1","quantity":1}' &
done | sort | uniq -c
wait
```

`-o /dev/null` throws the body away, `-w "%{http_code}\n"` prints only the status, and `sort | uniq -c` counts each one. Predict: some `201`s and some `409`s, never anything else. Then count the orders with that key in `psql`: exactly one. Okay!!!!! Twenty taps, one plate.

## What the client must do
<!-- bite: 4bed1887-a4de-43e7-be95-7bdf1fb0c5ce -->

Idempotency is a promise between both sides. The phone app's half:

1. **Make a new key when the customer acts**, not per request. One tap of "Place order" is one key.
2. **Reuse that key on every retry** of that action, even after an app restart if it can (save it with the unsent order).
3. **Retry with growing gaps**: wait 1 second, then 2, then 4, with a little randomness, so a struggling server isn't hammered by every phone at once. [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] builds exactly this for our own services.
4. **On 409 `request-in-progress`**, wait `Retry-After` seconds and try again.

## The Go in this lesson
<!-- bite: e19fd66a-79f1-432b-8d48-6c4410e09156 -->

1. **`` `json:"-"` ``**: Tells `encoding/json` to skip the field completely, in both directions.
2. **`NULLIF($5, '')`**: SQL, not Go: `NULLIF(a, b)` is `NULL` when `a` equals `b`, otherwise `a`. It turns "no key" into a real `NULL`.

## Your project so far
<!-- bite: 75b20d54-9d07-480f-99ee-a1d3beec8ca4 -->

```text
mama-put/
├── migrations/
│   ├── 001 … 009
│   └── 010_idempotency.sql        ← NEW: idempotency_keys; orders.idempotency_key, unique per customer
├── openapi/
│   └── v2.yaml                    ← Idempotency-Key header on POST /v2/orders; 409 and 422 documented
├── cmd/
│   └── api/main.go                ← builds the idempotency store
└── internal/
    ├── app/
    │   └── app.go                 ← Deps.Idempotency; v2 orders get Require, v1 gets anyone
    ├── idempotency/               ← NEW package
    │   ├── store.go               ← Claim (INSERT … ON CONFLICT, takeover after a minute), Complete, Release
    │   ├── middleware.go          ← Require: the four cases, fingerprint, save then send, KeyFrom
    │   └── buffer.go              ← bufferedWriter, writeTo
    └── orders/
        ├── orders.go              ← NewOrder.IdempotencyKey (json:"-")
        ├── handlers.go            ← place passes KeyFrom on; POST wrapped in the idempotency guard
        └── postgres.go            ← key stored with the order; a duplicate rolls back and returns the original
```

## Common mistakes
<!-- bite: 8b46fb40-a12d-4865-b679-98fb0f7cd1df -->

1. **A new key per retry.** Then every retry looks new, and you're back to duplicates. One key per *action*.
2. **Keys not scoped to the user.** One customer could be replayed another's answer. Key on `(user_id, key)`.
3. **Ignoring a changed body.** Same key, different body is a client bug. Refuse it with 422; don't guess.
4. **Storing 5xx answers.** Then a brief failure is "remembered", and every retry fails too. Release the key on 5xx.
5. **Check-then-insert for claiming keys.** Two retries at the same instant both see "no key" and both run. Let the primary key decide.
6. **Saving with the request's context.** It's cancelled when the client leaves, which is exactly when the save matters. Use `context.WithoutCancel`.
7. **Sending before saving.** Then a fast retry can find "in progress" for an answer the client already has. Buffer, save, then send.
8. **Only the middleware, for money.** The stored answer can be lost in a crash. Put the key in the same transaction as the effect, with a unique constraint.
9. **Buffering a streaming route.** The client gets nothing until the end. Keep this middleware to small, ordinary answers.
10. **Keeping keys for ever.** The table grows without end. Keep them for a day or so; [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]] adds the cleanup.

## Check your understanding
<!-- bite: a6a4d7bc-96cd-4517-812f-5c63f821da88 -->

Try each one before you open the answer.

1. <!-- q: open id="9d15b963-21a6-4e55-9198-4c98f13a102e" -->
   Why does the server answer `201` with the *same* order ID on a retry, instead of `409 "already exists"`?

   <details><summary>Answer</summary>

   Because the client should end up exactly where it would have been if the first answer had arrived. Its code for "order placed" just works. A 409 would force every client to write special code for something that's normal.

   </details>

2. <!-- q: open id="a314db68-3aee-411c-8ab4-2104e26672e4" -->
   Ada's first request is still taking portions when her retry arrives. What does the retry get, and why not just wait?

   <details><summary>Answer</summary>

   A `409 request-in-progress` with `Retry-After: 2`. Holding the retry open until the first finishes would tie up a connection, and could wait for ever if the first one hung. A quick, clear "try again shortly" is simpler and safer.

   </details>

3. <!-- q: open id="427878cd-edde-4a8c-937d-35f5ce7d06ea" -->
   Why are 4xx answers stored and replayed, but 5xx answers released?

   <details><summary>Answer</summary>

   A 4xx is about the request itself (bad input, a finished dish), so retrying the same request will give the same answer, and storing it is correct. A 5xx is our failure, often temporary, so the client must be allowed to retry and succeed.

   </details>

4. <!-- q: open id="8eb6ffd9-1feb-4061-9f33-07147cc95fb4" -->
   Ada's phone loses signal just as her order commits, so the request's context is cancelled. Why does the save still work?

   <details><summary>Answer</summary>

   Because the save uses `context.WithoutCancel(r.Context())`, a context that keeps the request's values but can't be cancelled. The store's queries run to the end even though the client has gone.

   </details>

5. <!-- q: open id="b2efdc24-5d10-456e-af39-aa633941372f" -->
   The server crashes right after committing Ada's order, before `Complete` runs. Two minutes later, her app retries with the same key. Follow it through: what stops a second order, and what does she get back?

   <details><summary>Answer</summary>

   The key is still `in_progress`, claimed over a minute ago, with the same fingerprint, so `Claim` lets the retry take it over. `place` runs again and takes the portions, but the insert hits the unique index on `(customer_id, idempotency_key)` and inserts nothing. The transaction rolls back, giving the portions back; the store finds the original order and returns it. The middleware saves that answer as `done`. Ada gets `201` with her original order, and paid for one plate.

   </details>

## Practice
<!-- bite: 8fcf3d6b-fa08-4887-842d-3991a387bfd0 -->

1. Make `POST /v2/orders/{id}/cancel` (Authorization's practice) idempotent with the same middleware. Cancelling an already-cancelled order with a *new* key should still give `409 already-cancelled`, not give the portions back twice.
2. Write `TestRequire` with `httptest` and a fake `Store` (a map behind a mutex): a first request runs the handler; a retry replays it without running it (count the calls); a changed body gets 422; a handler that answers 500 leaves no key behind.
3. Give `Require` an option for routes where the key is welcome but not required, so it can be added to a released version without breaking it: no key, just run the handler as normal.
4. Write a SQL query, saved as `scripts/stale-idempotency-keys.sql`, that lists keys stuck `in_progress` for more than 10 minutes. These are what step 6 protects against; it's worth being able to see them.

**Done when** a replayed order has `Idempotent-Replayed: true` and the same ID; twenty parallel requests with one key create exactly one order; a changed body with the same key gets 422; and `make test` passes with `TestRequire`.

## Before moving on
<!-- bite: 7d510950-d413-4f4a-9924-b32c9f758467 -->

Mama Put API can now be retried safely. Same key, same answer, one order, whether the retry comes from a tunnel, a proxy or a double tap, and a database constraint backs it up when the first layer can't.

We've built a lot now: lessons of rules, checks and edge cases. And almost every time, we checked them by hand with `curl`. Change one thing in the auth service tomorrow, and you'd have to run all of those `curl`s again to know nothing broke. Nobody does that. So the next lesson writes it all down as tests that run in seconds.

**Next:** [[backend/frameworks/net-http/04-who-can-do-what/034-testing-1|Testing 1: Unit and HTTP Tests]]. Which tests to write, table-driven unit tests for the rules, and HTTP tests through the whole app with no port.

## Related
<!-- bite: e96db89c-5d61-4c52-b4db-d68950ceee6b -->

- [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|Previous: Idempotency 1: Keys and the Store]]
- [[backend/frameworks/net-http/04-who-can-do-what/034-testing-1|Next: Testing 1: Unit and HTTP Tests]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea in any framework
- [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — the transaction this builds on
- [[backend/frameworks/express/04-who-can-do-what/031-idempotency-1|The same lesson in Express]] — wrapping `res.json` and saving on `finish`

## About this lesson
<!-- bite: b302d9e5-53d4-4ea1-8a31-6c1c595cb2e5 -->

- **Not run yet:** brought to the standard on 2026-12-11 (question line, picture, tagged quiz) without running the code again.
- **Level:** Advanced. Lesson 33, part 2 of 2 on idempotency, in [[backend/frameworks/net-http/index|net/http]]. Covers the key inside the order's own transaction under a partial unique index, the crash-after-commit path end to end, why 4xx answers are stored but 5xx released, saves under `context.WithoutCancel`, and the client's half (one key per action, growing retry gaps). Written for Go 1.24 or later and pgx v5.
- **History:** split from the old lesson *Idempotency* on 2026-12-10 without re-checking; brought to the standard on 2026-12-11. Its Go list's buffering/fingerprint items are taught in part 1 and live there now.
