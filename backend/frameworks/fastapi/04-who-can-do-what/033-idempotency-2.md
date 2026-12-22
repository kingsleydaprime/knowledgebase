---
id: 9129363e-bd17-41f1-9005-d8bbf0d1ec0c
---

# Idempotency 2: Replays, Races and a Database Backstop

**The idempotency middleware decides, for every scoped request with a key, between doing the work and answering from memory, using the key's state and the raw-body fingerprint.**

## Before you start
<!-- bite: 0ec19265-6e47-4a97-8243-4f2c792ddb50 -->

You should have the `idempotency_keys` table, `PgIdempotencyStore` and the stack order from [[backend/frameworks/fastapi/04-who-can-do-what/032-idempotency-1|Idempotency 1]].

After this lesson you will be able to:

1. Build idempotency middleware that replays a finished key, answers a retry that arrives *while* the first is running, and refuses a key reused for a different request.
2. Release keys on refusals and 5xx, so a fixed or recovered retry can run — including malformed JSON, which is never stored as a success.
3. Back it up with a database constraint, so duplicates are impossible even if the stored answer is lost.

## What the middleware decides
<!-- bite: 013a5ec9-484b-413d-8d85-a971dbf9a909 -->

The store can claim a key and remember an answer. So what should a retry get when the first request finished, when it's still running, or when the body changed, and what if the server crashes before the answer is saved? The middleware sits above routing (Idempotency 1's stack order: request_id → auth peek → body-size limit → idempotency → … → dependencies).

This is part 2 of 2. We write the middleware, add the database backstop, try every case with `curl`, and finish with the client's half of the deal.

## Where we stopped
<!-- bite: 1b1cb2b0-dc74-4390-820a-ab7ac03d1ec7 -->

Part 1 built the store and taught the auth peek to run before it. `POST /orders` doesn't use either yet, so Ada's retry from the tunnel still makes a second order.

## Seeing the four cases
<!-- bite: 6cc336b0-7fb8-44b1-a1f5-1b67bdebc7dc -->

Every request with a key ends in exactly one of these places: created, replayed, refused-for-reuse, or told to wait — plus the two failure paths (release, and crash takeover) that keep the key usable.

![The replay sequence: the first request creates order 41 with 201 and portions taken once; a retry with the same key and body replays 201 with Idempotent-Replayed true and the same id; a different body gets 422 idempotency-key-reused; a parallel duplicate gets 409 request-in-progress; a refusal releases the key so a retry after restock succeeds; and a crash after commit is caught by the backstop returning order 41](../../../images/fa-replay-sequence.svg)

## Step 1: the middleware
<!-- bite: 63d2469a-9c2a-4c36-83e4-076230042fb8 -->

`app/shared/idempotency.py`:

```python
import hashlib
import json
import re

from fastapi import Request
from fastapi.responses import JSONResponse

from app.shared.errors import send_problem
from app.shared.idempotency_store import PgIdempotencyStore

KEY_PATTERN = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
ORDERS_PATH = re.compile(r"^/(v1/|v2/)?orders(/[^/]+)?$")


def fingerprint(method: str, path: str, raw_body: bytes) -> str:
    return hashlib.sha256(f"{method} {path}\n".encode() + raw_body).hexdigest()


def create_idempotency(store: PgIdempotencyStore):
    async def idempotency(request: Request, call_next):
        if request.method not in {"POST", "PATCH"} or not ORDERS_PATH.match(request.url.path):
            return await call_next(request)

        user = getattr(request.state, "user", None)
        if user is None:
            # Anonymous: claim nothing. The Depends layer refuses with its own 401,
            # and a key row scoped to nobody would poison the key for the real caller.
            return await call_next(request)

        key = request.headers.get("idempotency-key")
        if key is None:
            return send_problem(
                request, 422, "idempotency-key-required", "Idempotency-Key required",
                "Send an Idempotency-Key header: a new random value for each action, the same value on every retry.",
            )
        if not KEY_PATTERN.match(key):
            return send_problem(
                request, 422, "bad-idempotency-key", "Bad Idempotency-Key",
                "Idempotency-Key must be 8 to 128 letters, digits, '-' or '_'.",
            )

        raw_body = await request.body()
        request_hash = fingerprint(request.method, request.url.path, raw_body)
        claim = await store.claim(user.id, key, request_hash)

        if claim.kind == "existing":
            record = claim.record
            if record.fingerprint != request_hash:
                return send_problem(
                    request, 422, "idempotency-key-reused", "Idempotency-Key reused",
                    "This Idempotency-Key was already used for a different request. Use a new key for a new action.",
                )
            if record.state == "in_progress":
                response = send_problem(
                    request, 409, "request-in-progress", "Request in progress",
                    "The same request is still being processed. Try again in a moment.",
                )
                response.headers["Retry-After"] = "2"
                return response
            response = JSONResponse(
                status_code=record.response_status,
                content=json.loads(record.response_body) if record.response_body else None,
                headers=record.response_headers or {},
            )
            response.headers["Idempotent-Replayed"] = "true"
            return response

        # We own this key. The route can read it back off the state for the backstop in Step 2.
        request.state.idempotency_key = key
        response = await call_next(request)

        if response.status_code >= 400:
            # Refusals and failures are not stored: the key is released so a
            # corrected or recovered retry can actually run.
            await store.release(user.id, key)
        else:
            headers = {}
            if "content-type" in response.headers:
                headers["content-type"] = response.headers["content-type"]
            if "location" in response.headers:
                headers["location"] = response.headers["location"]
            body_text = response.body.decode() if hasattr(response, "body") else ""
            await store.complete(user.id, key, response.status_code, body_text, headers)
        return response

    return idempotency
```

Register it in `create_app` at the position Idempotency 1 drew: after the body-size limit's registration and before the auth peek's (so execution runs peek → body limit → idempotency), with request_id still registered last/outermost. It needs the store built on the lifespan's pool and the peek's verified identity — both already there.

Walk through it:

1. **Scope first.** Only writes under `/orders` (any mount, legacy included) are claimed. Everything else — menu reads, auth posts, uploads — passes through untouched. Scoping by path in the middleware is what keeps a general mechanism from surprising a route that never opted in.
2. **Anonymous passes through unclaimed.** An unauthenticated `POST /orders` will be refused by `require_user` inside routing; claiming its key first would let a stranger burn Ada's key. The peek's `None` is the signal.
3. **The key is checked like any input**: required on scoped routes, and a sensible shape. A UUID fits. (Missing/invalid keys answer our 422 shape directly from middleware via `send_problem` — the door rule from Input Validation 2 applies even above routing.)
4. **The fingerprint is over raw bytes**: method, path, and the exact body bytes `await request.body()` cached. Same body with different whitespace is a *different* request by this hash — strict, deliberately (Idempotency 1).
5. **Replays** send the stored status, body text and headers, plus `Idempotent-Replayed: true` so the client (and you, debugging) can see it was a replay.
6. **When we own the key**, we let the request run, then decide by status: **success (2xx) is stored** (`complete`); **anything ≥400 releases** (`release`, deleting the claim row). That includes the malformed-JSON case end to end: broken body → claimed → door answers 422 `validation_failed` → claim released, nothing stored, the client answers itself with the usual validation problem and can retry corrected under a fresh key. And a business refusal (dish finished) releases too, so the same key succeeds after a restock — a deliberate difference from Express, which stored 4xx answers and replayed them; here a refusal is a transient fact about the pot, not a permanent answer about the request. (5xx is the same release, for the same reason Express had: our failure might be momentary.)

One mechanism to name honestly: capturing `response.body` works because our other middleware uses the same http-middleware shape and JSON responses are fully buffered by the time `call_next` returns. A streaming response (the kitchen SSE stream in Real-time 1) would not be captured whole — which is one more reason the scope is order writes, not everything.

## Step 2: the second layer, in the database
<!-- bite: a1aa6ef4-a0bb-4f35-8e98-613c651fb402 -->

The middleware stores the answer *after* it has been sent. What if the server crashes in the gap: the order is committed, but `complete` never runs? The key stays `in_progress` — until the 60-second takeover in the store lets a retry claim it again, run the handler, and threaten a second order. That's what the unique index on `orders` is for. The key also travels into the order itself:

The orders service passes the key it read off `request.state` into `place_taking_portions`, whose Postgres insert becomes:

```python
row = await conn.fetchrow(
    """INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key)
       VALUES ($1, $2, $3, $4, $5)
       ON CONFLICT (customer_id, idempotency_key) WHERE idempotency_key IS NOT NULL DO NOTHING
       RETURNING *""",
    dish_id, quantity, total, customer_id, idempotency_key,
)
if row is None:
    raise DuplicateOrder()
```

Because the insert is inside the transaction from Data with PostgreSQL 3 (now the serializable retry's transaction from Transactions and Isolation 2), raising **rolls back** the portions we took a moment ago. Then the repository catches its own signal, looks up the existing order by `(customer_id, idempotency_key)`, and returns it — so the takeover retry answers `201` with the original order, and the middleware stores *that* as the completed answer. `DuplicateOrder` is a private exception class in the repository module, used only so the repository can recognise its own signal (its `sqlstate`-less shape deliberately falls outside the serializable retry helper's retryable set: this is an outcome, not a collision to retry).

That's the pattern for anything involving money: **the key lives in the same transaction as the effect it protects.** The table of answers makes retries smooth; the constraint makes duplicates impossible.

## Trying it
<!-- bite: 1a171cc4-e46f-4c80-a193-6bac9cda19b0 -->

```bash
KEY=$(uv run python -c "import uuid; print(uuid.uuid4())")

curl -si -X POST http://127.0.0.1:8000/v2/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":2}' | head -1
# HTTP/1.1 201 Created

# The "retry": exactly the same request, same key
curl -si -X POST http://127.0.0.1:8000/v2/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":2}' | grep -E "HTTP|Replayed|\"id\""
```

Predict before you run the second one: what status, which order id, and how many portions are left? It answers `201` again, with `Idempotent-Replayed: true` and **the same order id**, and the portions only went down once.

Then:

1. Same key, `"quantity":5`. Predict: 422 `idempotency-key-reused`.
2. No key at all. Predict: 422 `idempotency-key-required` (our door dialect, not Express's 400).
3. Two copies of the first request with a **new** key, sent at the same moment (`&`). Predict: one 201, and the other either a 409 `request-in-progress` or a replayed 201. Never two orders.
4. A broken-JSON body with a fresh key. Predict: 422 `validation_failed`, and a corrected retry with the *same* key succeeds, because nothing was stored.

## What the client must do
<!-- bite: 291d06d2-eb88-4487-aa0a-c657214bbc45 -->

Idempotency is a promise between both sides. The phone app's half:

1. **Make a new key when the customer acts**, not per request. One tap of "Place order" is one key.
2. **Reuse that key on every retry** of that action, byte-identical body included, even after an app restart if it can (save it with the unsent order).
3. **Retry with growing gaps**: wait 1 second, then 2, then 4, with a little randomness, so a struggling server isn't hammered by every phone at once. [[backend/frameworks/fastapi/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]] builds exactly this for our own services.
4. **On 409 `request-in-progress`**, wait `Retry-After` seconds and try again.

## The Python in this lesson
<!-- bite: 0c402880-22cd-4e4f-8b53-0edb54cdf7e0 -->

1. **`await request.body()` in middleware**: Starlette caches the bytes it reads (`request._body`), so the Pydantic parsing inside routing sees the identical body. The cache is what makes fingerprint-then-parse safe instead of destructive.
2. **`getattr(request.state, "user", None)`**: The peek's three-state outcome (Step 3 of Idempotency 1) read defensively: no peek registered (tests without the stack) reads the same as anonymous, and the claim is skipped either way.
3. **`send_problem(...)` from middleware**: Answers built above routing use the same builder and shape as handler-raised errors — one problem dialect at every layer of the stack, including refusals that never reach FastAPI's exception handlers.
4. **`response.body.decode()`**: Starlette responses from JSON handlers carry their rendered bytes. Capturing content type + `Location` only keeps the stored headers to what a replay must reproduce; hop-by-hop headers are regenerated per response.
5. **`class DuplicateOrder(Exception)`**: A signal exception with no payload, recognised by `except DuplicateOrder` in the same module. It deliberately has no `sqlstate`, so the serializable retry helper lets it straight through to the rollback-and-fetch path.

## Your project so far
<!-- bite: f5fe38db-5a0f-403a-95a8-af77f8e87497 -->

```text
mama-put/
├── migrations/
│   └── 010_idempotency_keys.sql      ← from Idempotency 1 (table + orders backstop index)
├── openapi.json                      ← regenerated (Idempotency-Key documented; pin stays 63)
└── app/
    ├── factory.py                    ← registers idempotency between body-limit and auth peek
    ├── auth/
    │   └── dependencies.py           ← auth peek (from Idempotency 1)
    ├── orders/
    │   ├── routes.py                 ← POST / passes request.state.idempotency_key to the service
    │   ├── service.py                ← place() carries the key through
    │   └── pg_repository.py          ← key stored with the order; duplicate rolls back
    │                                   portions and returns the original order
    └── shared/
        ├── idempotency.py            ← NEW: the middleware, raw-body fingerprint, four cases
        └── idempotency_store.py      ← from Idempotency 1
```

## Common mistakes
<!-- bite: 85236336-16f0-4284-bc3c-cb43e273f018 -->

1. **Ignoring a changed body.** Same key, different body is a client bug. Refuse it with 422; don't guess.
2. **Storing refusal answers as completions.** A `dish-unavailable` or a malformed body stored as `done` would replay that refusal forever. Release on ≥400 (and 5xx a fortiori); store successes only.
3. **Only the middleware, for money.** The stored answer can be lost in a crash. Put the key in the same transaction as the effect, with a unique constraint.
4. **Claiming before checking scope or identity.** Anonymous or unscoped traffic must not burn keys. Peek first (stack order), scope second, claim third.
5. **Fingerprinting after parsing.** Normalisation destroys exactly the differences the fingerprint exists to catch. Raw bytes, before the door.

## Check your understanding
<!-- bite: de1e1bfc-9d5b-44b0-b4e2-91ab572e31eb -->

Try each one before you open the answer.

1. <!-- q: open id="b81abfd7" -->
   Why does the server answer a retry with `201` and the *same* order id, instead of `409 "already exists"`?

   <details><summary>Answer</summary>

   So the client ends up exactly where it would have been if the first answer had arrived. Its "order placed" code just works. A 409 would force every client to write special code for something normal. (409 is reserved for "still working", where no answer exists yet.)

   </details>

2. <!-- q: mcq id="93824627" -->
   Ada's first request is still taking portions when her retry arrives with the same key. What does the retry get?

   - [x] 409 request-in-progress with Retry-After: 2
   - [ ] It waits until the first finishes, then gets the 201
   - [ ] A second order
   - [ ] 422 idempotency-key-reused

   <details><summary>Answer</summary>

   Holding the retry open could tie up a connection or wait forever if the first one hung. A quick, clear "try again shortly" is simpler and safer.

   </details>

3. <!-- q: open id="321f7f24" -->
   Express stored 4xx answers and replayed them; this subject releases the key on every ≥400 response. Why is releasing a `dish-unavailable` refusal safe here, and what would storing it have cost?

   <details><summary>Answer</summary>

   A finished-dish refusal is a fact about the pot *now*, not about the request forever: restock, retry with the same key, succeed. Storing it would replay that refusal for the key's whole life. Malformed JSON is the same shape: released, never a stored success, so a corrected retry under the same key can run.

   </details>

4. <!-- q: open id="9753ff5e" -->
   The server crashes right after committing Ada's order, before `complete` runs. A minute later her app retries with the same key. Walk the two layers that stop a second order.

   <details><summary>Answer</summary>

   The stale claim (over 60 s) is taken over by the retry's claim. The handler runs, takes portions, and its insert hits the partial unique index on `(customer_id, idempotency_key)`, returning no row; the raise rolls the portions back, the repository fetches the original order, and the middleware stores that 201 as the claim's answer. One order, one taking of portions.

   </details>

5. <!-- q: exact id="5864cb95" answer="1" accept="one" -->
   20 requests with the same new key arrive at the same moment, each for 1 plate. How many orders are created?

   <details><summary>Answer</summary>

   1. Exactly one request wins the claim and runs; the others get 409 while it runs, or the replay once it's done.

   </details>

## Practice
<!-- bite: db2fab2d-2968-4b7a-b749-6b7d37aa86d3 -->

1. Make `POST /orders/{order_id}/cancel` (from Authorization 2's practice) idempotent with the same middleware scope. Cancelling an already-cancelled order with a *new* key should still give `409 already-cancelled`, not a second refund of portions.
2. Make the key optional for staff-only routes but required for `POST /orders` by giving `create_idempotency` a `required: bool` option per scope, instead of the current always-required-on-scoped-paths rule.
3. Write a SQL query (save it as `scripts/stale_idempotency_keys.sql`) that lists keys stuck `in_progress` for more than 10 minutes. These are what the takeover protects against; it's worth being able to see them.

**Done when** a replayed order has `Idempotent-Replayed: true` and the same id; 20 parallel requests with one key create exactly one order; a changed body with the same key gets 422; a refused order's key succeeds after restock; and cancelling twice gives back the portions only once.

## Before moving on
<!-- bite: 13353a6d-02ed-475c-972c-e5f26b183a2c -->

Mama Put API can now be retried safely. Same key, same answer, one order, whether the retry comes from a tunnel, a proxy or a double tap, and a database constraint backs it up.

We've built a lot now: rules, checks and edge cases across auth, transactions and security. And every time, we checked it by hand with `curl`. Change one thing in the auth service tomorrow, and you'd have to run all of those `curl`s again to know nothing broke. Nobody does that. So we write it all down as tests that run in seconds.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Testing 1: Unit and HTTP Tests]]. Which kinds of test to write, `httpx.ASGITransport` against the real app with no port, unit tests for the rules, and HTTP tests through the whole stack.

## Related
<!-- bite: d3ae4638-ea20-4a21-b622-4b9cab9503fb -->

- [[backend/frameworks/fastapi/04-who-can-do-what/032-idempotency-1|Previous: Idempotency 1]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea in any framework
- [[backend/frameworks/fastapi/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — the transaction this builds on

## About this lesson
<!-- bite: 73d05fc9-77d4-4faf-932d-0a669dc80a81 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/033-idempotency-2|Idempotency 2]] in FastAPI/Starlette idiom, and not run. Differences pinned: the middleware fingerprints **raw body bytes** before Pydantic (Express used stable JSON of the parsed body, so reordered keys matched there and refuse here), releases the claim on *any* ≥400 response (Express stored 4xx and replayed them; Axum released refusals — this subject follows the release rule, so a restock lets the same key succeed and malformed JSON is never a stored success), and scopes identity via the auth peek's `request.state` because dependencies have not run yet at middleware depth. Live-check risks: `response.body` capture through BaseHTTPMiddleware for JSON responses, partial-unique-index `ON CONFLICT` inference as written, stale-takeover timing under real concurrency, and replay header/body byte-identity.
- **Level:** Advanced. Lesson 33, part 2 of 2 on idempotency, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers raw-body fingerprints, the four cases (new, done, in progress, reused for a different request), replay with `Idempotent-Replayed`, releasing keys on refusals and 5xx, a unique constraint in the same transaction as the order, and the client's half of the contract.
