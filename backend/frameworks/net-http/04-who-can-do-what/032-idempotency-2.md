---
id: a6701650-f566-4da7-9e5a-d234ff546b60
---

# Idempotency 2: Replays, Races and a Database Backstop

**This lesson carries on from [[backend/frameworks/net-http/04-who-can-do-what/031-idempotency-1|Idempotency 1: Keys and the Store]].**

## Step 6: the second layer, in the database
<!-- bite: f4461e21-0e78-40b9-8496-9280b0177e66 -->

Step 5 saves the answer *after* the handler has committed the order. What if the server crashes in that gap: the order is in the database, but `Complete` never ran? The key stays `in_progress`. A retry a minute later takes it over (step 4), and runs `place` again. Without something more, that's a second order.

That's what the unique index on `orders` is for. The key travels into the order itself. In the orders handler, `place` passes it on:

```go
in.IdempotencyKey = idempotency.KeyFrom(r.Context())
```

`NewOrder` gains `IdempotencyKey string` with the tag `` `json:"-"` ``. The `-` means `encoding/json` never reads or writes this field, so a client can't set it from the body; and since our decoder refuses unknown fields (lesson 6), a body that tries gets a 400.

Then the Postgres store's `PlaceTakingPortions` takes the whole order, `(ctx, customerID *int64, in NewOrder)`, instead of the dish and quantity separately, and the insert inside the lesson 8 transaction becomes:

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
3. **Retry with growing gaps**: wait 1 second, then 2, then 4, with a little randomness, so a struggling server isn't hammered by every phone at once. Lesson 26 builds exactly this for our own services.
4. **On 409 `request-in-progress`**, wait `Retry-After` seconds and try again.

## The Go in this lesson
<!-- bite: e19fd66a-79f1-432b-8d48-6c4410e09156 -->

1. **A type that satisfies `http.ResponseWriter`**: `bufferedWriter` has the three methods, `Header`, `Write` and `WriteHeader`, so the handler accepts it like the real one. This is the interface idea from lesson 1 doing real work: the handler only depends on the interface, so we can hand it anything that fits.
2. **`bytes.Buffer`**: A growable slice of bytes with a `Write` method. Its zero value is an empty buffer, ready to use, so `bufferedWriter` needs no constructor for it.
3. **`io.ReadAll`**, then **`io.NopCloser(bytes.NewReader(body))`**: Read the body once into memory, then give the request a new body that reads the same bytes. `NopCloser` adds the `Close` method an `http.Request`'s body must have.
4. **`context.WithoutCancel(ctx)`** (Go 1.21): A context with the same values that's never cancelled. Use it for work that must finish after the client has gone, like saving what you already did.
5. **`recover()` then `panic(p)` again**: Catch a panic only to clean up, then let it carry on to the code whose job is handling it. The deferred function runs whether the handler returns normally or panics.
6. **`json.Decoder.UseNumber()`**: Numbers decode as `json.Number`, which is the number's exact text, instead of `float64`. `json.Marshal` writes a `json.Number` back exactly as it was.
7. **Sorted keys from `json.Marshal`**: Encoding a `map[string]any` always writes the keys in sorted order. It's a documented promise, which is why it can be used for a fingerprint.
8. **`sha256.New()`** with **`fmt.Fprintf(h, ...)`** and **`h.Sum(nil)`**: A hash is an `io.Writer`; anything you write into it is hashed. `Sum(nil)` gives the result.
9. **`` `json:"-"` ``**: Tells `encoding/json` to skip the field completely, in both directions.
10. **`w.Header()[name] = values`**: Writing to the header map directly copies every value of a header at once. `Set` would keep only one.
11. **`NULLIF($5, '')`**: SQL, not Go: `NULLIF(a, b)` is `NULL` when `a` equals `b`, otherwise `a`. It turns "no key" into a real `NULL`.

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
10. **Keeping keys for ever.** The table grows without end. Keep them for a day or so; lesson 18 adds the cleanup job.

## Check your understanding
<!-- bite: a6a4d7bc-96cd-4517-812f-5c63f821da88 -->

1. Why does the server answer `201` with the *same* order ID on a retry, instead of `409 "already exists"`?
2. Ada's first request is still taking portions when her retry arrives. What does the retry get, and why not just wait?
3. Why are 4xx answers stored and replayed, but 5xx answers released?
4. Ada's phone loses signal just as her order commits, so the request's context is cancelled. Why does the save still work?
5. The server crashes right after committing Ada's order, before `Complete` runs. Two minutes later, her app retries with the same key. Follow it through: what stops a second order, and what does she get back?

<details>
<summary>Answers, after your attempt</summary>

1. Because the client should end up exactly where it would have been if the first answer had arrived. Its code for "order placed" just works. A 409 would force every client to write special code for something that's normal.
2. A `409 request-in-progress` with `Retry-After: 2`. Holding the retry open until the first finishes would tie up a connection, and could wait for ever if the first one hung. A quick, clear "try again shortly" is simpler and safer.
3. A 4xx is about the request itself (bad input, a finished dish), so retrying the same request will give the same answer, and storing it is correct. A 5xx is our failure, often temporary, so the client must be allowed to retry and succeed.
4. Because the save uses `context.WithoutCancel(r.Context())`, a context that keeps the request's values but can't be cancelled. The store's queries run to the end even though the client has gone.
5. The key is still `in_progress`, claimed over a minute ago, with the same fingerprint, so `Claim` lets the retry take it over. `place` runs again and takes the portions, but the insert hits the unique index on `(customer_id, idempotency_key)` and inserts nothing. The transaction rolls back, giving the portions back; the store finds the original order and returns it. The middleware saves that answer as `done`. Ada gets `201` with her original order, and paid for one plate.

</details>

## Practice
<!-- bite: 8fcf3d6b-fa08-4887-842d-3991a387bfd0 -->

1. Make `POST /v2/orders/{id}/cancel` (lesson 13's practice) idempotent with the same middleware. Cancelling an already-cancelled order with a *new* key should still give `409 already-cancelled`, not give the portions back twice.
2. Write `TestRequire` with `httptest` and a fake `Store` (a map behind a mutex): a first request runs the handler; a retry replays it without running it (count the calls); a changed body gets 422; a handler that answers 500 leaves no key behind.
3. Give `Require` an option for routes where the key is welcome but not required, so it can be added to a released version without breaking it: no key, just run the handler as normal.
4. Write a SQL query, saved as `scripts/stale-idempotency-keys.sql`, that lists keys stuck `in_progress` for more than 10 minutes. These are what step 6 protects against; it's worth being able to see them.

**Done when** a replayed order has `Idempotent-Replayed: true` and the same ID; twenty parallel requests with one key create exactly one order; a changed body with the same key gets 422; and `make test` passes with `TestRequire`.

## Before moving on
<!-- bite: 7d510950-d413-4f4a-9924-b32c9f758467 -->

Mama Put API can now be retried safely. Same key, same answer, one order, whether the retry comes from a tunnel, a proxy or a double tap, and a database constraint backs it up when the first layer can't.

We've built a lot now: fifteen lessons of rules, checks and edge cases. And almost every time, we checked them by hand with `curl`. Change one thing in the auth service tomorrow, and you'd have to run all of those `curl`s again to know nothing broke. Nobody does that. So the next lesson writes it all down as tests that run in seconds.

## Related
<!-- bite: e96db89c-5d61-4c52-b4db-d68950ceee6b -->

- [[backend/frameworks/net-http/04-who-can-do-what/033-testing-1|Next: Testing]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea in any framework
- [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — the transaction this builds on
- [[backend/frameworks/express/04-who-can-do-what/031-idempotency-1|The same lesson in Express]] — wrapping `res.json` and saving on `finish`

## About this lesson
<!-- bite: b302d9e5-53d4-4ea1-8a31-6c1c595cb2e5 -->

**Level:** Advanced. Lesson 15 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later (`context.WithoutCancel` needs 1.21) and pgx v5. Covers idempotent and non-idempotent methods, the `Idempotency-Key` header, a key store claimed atomically with `INSERT … ON CONFLICT`, taking over keys stuck by a crash, request fingerprints with canonical JSON, the four cases, a buffering `ResponseWriter` that saves before it sends, `context.WithoutCancel` for saves that must finish, releasing keys on 5xx and panics, and a unique constraint in the same transaction as the order.

Split from the old lesson *Idempotency* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/net-http/04-who-can-do-what/031-idempotency-1|Idempotency 1: Keys and the Store]].
