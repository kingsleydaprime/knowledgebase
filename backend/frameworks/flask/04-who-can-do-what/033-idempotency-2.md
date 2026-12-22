---
id: 35c8fe40-7fbe-45ff-a4c0-4cdd3a8cd914
---

# Idempotency 2: Replays, Races and a Database Backstop

**The idempotency middleware decides, for every scoped request with a key, between doing the work and answering from memory, using the key's state and the raw-body fingerprint.**

## Before you start
<!-- bite: 254a9722-1166-41b5-a2be-7866f76cf97e -->

You should have the `idempotency_keys` table and `idempotency_store.py` from [[backend/frameworks/flask/04-who-can-do-what/032-idempotency-1|Idempotency 1]].

After this lesson you will be able to:

1. Build idempotency as WSGI middleware wrapping `app.wsgi_app` — replaying a finished key, answering a retry that arrives *while* the first is running, and refusing a key reused for a different request.
2. Release keys on **any** ≥400 answer, so refusals and brief failures can be retried (the rule this programme settled on, against the Express sibling's stored-refusals).
3. Back it up with a database constraint, so duplicates are impossible even if the stored answer is lost.

## What the middleware decides
<!-- bite: 725e6bc9-8a7c-483b-b786-93c6f299dfc4 -->

The store can claim a key and remember an answer. So what should a retry get when the first request finished, when it's still running, or when the body changed, and what if the server crashes before the answer is saved? In Flask the interesting part is *where* the answers can be decided at all. The middleware sits in front of `POST /orders` — literally in front of the whole Flask app, at the WSGI layer.

This is part 2 of 2. We write the middleware, add the database backstop, try every case with `curl`, and finish with the client's half of the deal.

## Where we stopped
<!-- bite: e2e38002-a14f-4a2e-b345-6ca77e894eba -->

Part 1 built the store. `POST /orders` doesn't use it yet, so Ada's retry from the tunnel still makes a second order.

## Seeing the four cases
<!-- bite: cbcecfd8-e4ed-4ccd-ae09-497245549b7f -->

Every request with a key ends in exactly one of these places.

![The four cases for an Idempotency-Key: a new key is claimed and the work runs; a finished key with the same raw-byte fingerprint replays the stored answer; a key still in progress gets 409 request-in-progress with Retry-After 2; a key reused with a different body gets 422 idempotency-key-reused; a refusal releases the key so a retry after restock succeeds](../../../images/fl-replay-sequence.svg)

## Step 1: why this cannot be a before_request hook
<!-- bite: 3a9e66d0-cd01-4581-90f0-42126f83ed15 -->

The obvious Flask home — a `@app.before_request` hook — fails this job in two specific ways, and naming them is the lesson:

1. **Identity.** Scoping needs the user id *before* the claim. At hook depth we have `g.current_user` from Authentication 3's hook — but hooks run in registration order and routing has already happened; more importantly the fingerprint must be taken from the body *before the pydantic guard parses it*, and by hook time `request` is a context-bound proxy whose body stream the guard will consume. Fingerprinting raw bytes before parsing belongs *outside* routing entirely.
2. **Replay-before-work.** A before hook can return a stored response — Flask happily short-circuits there — but only after routing has matched and the request context exists. The claim decision (including "key required" refusals and 409s) is cheaper and more honest outside: it is transport-level bookkeeping about *this request*, independent of which view will run.

So Flask's stratification does the work: **WSGI middleware (outside) → before-request hooks → view**. The idempotency middleware is a small WSGI callable wrapping `app.wsgi_app`. It reads the raw body from `environ["wsgi.input"]`, fingerprints it, replays it into a fresh `BytesIO` so the view's `request.get_json()` reads exactly what arrived, and captures the response by wrapping `start_response` — the WSGI-native equivalents of Express's body-parser position, without needing a framework hook at all.

**Identity at this layer** is the honest pinch point: there is no request context and no `g` outside Flask's app. The options actually available:

1. **Peek-verify the bearer token in the middleware (this subject's choice).** Reuse Authentication 2's PyJWT verification directly on the `Authorization` header: valid token → we know `user_id` for scoping; absent or invalid → claim *nothing* and pass the request through untouched, where Authentication 3's hook and `@login_required` produce the proper 401s. The security consequence, stated: the middleware's peek is a *scoping* read, never an authorization decision — it grants nothing, and a forged-but-peekable token still meets the view's real gate downstream. Anonymous scoped requests simply aren't idempotency-protected, which is correct: nobody can place an order anonymously anyway.
2. **Claim under a placeholder, bind identity in the view.** Claim first with a placeholder user, then fix the row up inside the handler. Rejected: two different callers with different placeholder claims collide, the fingerprint/scope semantics blur, and the fix-up is a second race window.

## Step 2: the WSGI middleware
<!-- bite: d171bbf4-117f-4f0b-865a-d952d5631275 -->

`app/shared/idempotent.py`:

```python
import hashlib
import io
import json
import re
from http import HTTPStatus

import jwt

from app.shared.idempotency_store import IdempotencyStore

KEY_PATTERN = re.compile(r"^[A-Za-z0-9_-]{8,128}$")


def _problem(status_line: str, status: int, code: str, title: str, detail: str):
    body = {
        "type": f"https://mamaput.example/problems/{code}",
        "title": title,
        "status": status,
        "detail": detail,
        "code": code,
        "requestId": None,
    }
    payload = json.dumps(body).encode()
    headers = [
        ("Content-Type", "application/problem+json"),
        ("Content-Length", str(len(payload))),
    ]
    return status_line, headers, payload


class IdempotencyMiddleware:
    """WSGI middleware: scopes POST /orders by (user_id, Idempotency-Key)."""

    def __init__(self, app, store: IdempotencyStore, access_tokens):
        self._app = app
        self._store = store
        self._access_tokens = access_tokens

    def _peek_user_id(self, environ) -> int | None:
        header = environ.get("HTTP_AUTHORIZATION", "")
        if not header.startswith("Bearer "):
            return None
        try:
            return self._access_tokens.verify(header[7:]).id
        except jwt.InvalidTokenError:
            return None

    def __call__(self, environ, start_response):
        if environ["REQUEST_METHOD"] != "POST" or environ.get("PATH_INFO") != "/orders":
            return self._app(environ, start_response)

        length = int(environ.get("CONTENT_LENGTH") or 0)
        raw_body = environ["wsgi.input"].read(length) if length else b""
        environ["wsgi.input"] = io.BytesIO(raw_body)

        user_id = self._peek_user_id(environ)
        if user_id is None:
            return self._app(environ, start_response)  # anonymous: claim nothing

        key = environ.get("HTTP_IDEMPOTENCY_KEY", "")
        if not key:
            status, headers, payload = _problem(
                "400 Bad Request", 400, "idempotency-key-required",
                "Idempotency key required",
                "Send an Idempotency-Key header: a new random value for each action, "
                "the same value on every retry.",
            )
            start_response(status, headers)
            return [payload]
        if not KEY_PATTERN.match(key):
            status, headers, payload = _problem(
                "400 Bad Request", 400, "bad-idempotency-key", "Bad idempotency key",
                "Idempotency-Key must be 8 to 128 letters, digits, '-' or '_'.",
            )
            start_response(status, headers)
            return [payload]

        fingerprint = hashlib.sha256(
            f"{environ['REQUEST_METHOD']} {environ['PATH_INFO']}\n".encode() + raw_body
        ).hexdigest()

        claim = self._store.claim(user_id, key, fingerprint)
        if claim.kind == "existing":
            record = claim.record
            if record.fingerprint != fingerprint:
                status, headers, payload = _problem(
                    "422 Unprocessable Entity", 422, "idempotency-key-reused",
                    "Idempotency key reused",
                    "This Idempotency-Key was already used for a different request. "
                    "Use a new key for a new action.",
                )
                start_response(status, headers)
                return [payload]
            if record.state == "in_progress":
                status, headers, payload = _problem(
                    "409 Conflict", 409, "request-in-progress", "Request in progress",
                    "The same request is still being processed. Try again in a moment.",
                )
                headers.append(("Retry-After", "2"))
                start_response(status, headers)
                return [payload]
            headers = [
                (name, value) for name, value in record.response_headers.items()
            ] + [("Idempotent-Replayed", "true")]
            status_line = f"{record.response_status} {HTTPStatus(record.response_status).phrase.upper()}"
            start_response(status_line, headers)
            return [record.response_body.encode()]

        captured = {}

        def capture(status, response_headers, exc_info=None):
            captured["status"] = status
            captured["headers"] = list(response_headers)
            return lambda chunk: None

        result = self._app(environ, capture)
        try:
            payload = b"".join(result)
        finally:
            if hasattr(result, "close"):
                result.close()

        status_code = int(captured["status"].split()[0])
        keep_headers = {
            name.lower(): value
            for name, value in captured["headers"]
            if name.lower() in ("content-type", "location")
        }
        if status_code >= 400:
            self._store.release(user_id, key)
        else:
            self._store.complete(
                user_id, key, status_code, payload.decode(), keep_headers
            )
        start_response(captured["status"], captured["headers"])
        return [payload]
```

Walk through it:

1. **Scope check first.** Only `POST /orders` is wrapped; everything else passes through byte-for-byte untouched.
2. **The body is read once, fingerprinted raw, and replayed** into a fresh `BytesIO` — `environ["wsgi.input"]` replacement is the WSGI-level equivalent of "cache the body": Flask's `request.get_json()` downstream reads the replay, not the network stream (getattr equivalent: Flask would cache it anyway with `get_data(cache=True)`, but at this layer we own the stream outright).
3. **Identity by peek.** A valid bearer token's `sub` scopes the claim; anything else passes through unclaimed to Authentication 3's machinery, which answers 401 properly. The peek grants nothing.
4. **The key is checked like any input**: required on this route, sensible shape. A UUID fits. (Our door dialect is **400** for these, kept consistent with Input Validation 1's pinned door — the malformed-body case below lands in the same dialect.)
5. **The fingerprint is raw bytes**: method, path, newline, then the exact body bytes. `{"dish_id":1}` and `{"dish_id": 1}` are *different* requests here. Real clients store the payload they sent and resend it verbatim; a client that re-serialises per retry will 422 against itself, which is visible in development, not silent in production.
6. **Replays** send the stored status line, body bytes and kept headers, plus `Idempotent-Replayed: true` so the client (and you, debugging) can see it was a replay.
7. **When we own the claim**, the downstream response is captured whole (JSON orders are small; the scope check above keeps this to one route). Then the decision by status: **success (2xx) is stored** (`complete`); **anything ≥400 releases** (`release`, deleting the claim row). That includes the malformed-JSON case end to end: broken body → claimed → the door answers `400 malformed-json` (Errors 2's door 2) → claim released, nothing stored, the client can retry corrected under the same or a fresh key. And a business refusal (`dish-unavailable`) releases too, so the same key succeeds after a restock — a deliberate difference from Express, which stored 4xx answers and replayed them; here a refusal is a transient fact about the pot, not a permanent answer about the request. (5xx is the same release, for the same reason Express had: our failure might be momentary.)

Wire it in `create_app()` — outside Flask entirely, wrapping whatever `app.wsgi_app` currently is, after blueprints register:

```python
    app.wsgi_app = IdempotencyMiddleware(
        app.wsgi_app, idempotency_store, access_tokens
    )
```

And the route only gains the key pass-through (the view reads the header it already validated at the edge):

```python
    @orders_bp.post("")
    @login_required
    def place_order():
        order_in = parse_body(PlaceOrder)
        order = orders_service.place(
            g.current_user,
            order_in.dish_id,
            order_in.quantity,
            idempotency_key=request.headers.get("Idempotency-Key"),
        )
        return ok(order, status=201, headers={"Location": f"/orders/{order['id']}"})
```

## Step 3: the second layer, in the database
<!-- bite: 9e6540d5-9bfb-4022-b6a6-394ea1e7a4f2 -->

The middleware stores the answer *after* it has been sent. What if the server crashes in the gap: the order is committed, but `complete` never runs? The key stays `in_progress` — until the 60-second takeover in the store lets a retry claim it again, run the handler, and threaten a second order. That's what the unique index on `orders` is for. The key also travels into the order itself:

```python
# app/orders/pg_repository.py, inside place_taking_portions' transaction
cur.execute(
    """
    INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (customer_id, idempotency_key) WHERE idempotency_key IS NOT NULL
    DO NOTHING
    RETURNING id, dish_id, quantity, total_naira, status, created_at, customer_id
    """,
    (dish_id, quantity, total, customer_id, idempotency_key),
)
row = cur.fetchone()
if row is None:
    raise DuplicateOrder()
```

Because the insert is inside the serializable transaction from Transactions and Isolation 2 (which `place_taking_portions` runs in), raising **rolls back** the portions we took a moment ago. Then the repository catches its own signal, looks up the existing order by `(customer_id, idempotency_key)`, and returns it — so the takeover retry answers `201` with the original order, and the middleware stores *that* as the completed answer. `DuplicateOrder` is a private exception class in the repository module, used only so the repository can recognise its own signal (its shape deliberately falls outside the serializable retry helper's retryable set: this is an outcome, not a collision to retry).

That's the pattern for anything involving money: **the key lives in the same transaction as the effect it protects.** The table of answers makes retries smooth; the constraint makes duplicates impossible.

## Trying it
<!-- bite: ecdffa1b-47a5-429a-93a8-fb588f5420f1 -->

```bash
KEY=$(uv run python -c "import uuid; print(uuid.uuid4())")

curl -si -X POST http://127.0.0.1:5000/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":2}' | head -1
# HTTP/1.1 201 CREATED

# The "retry": exactly the same request, same key, same bytes
curl -si -X POST http://127.0.0.1:5000/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dish_id":1,"quantity":2}' | grep -E "HTTP|Replayed|\"id\""
```

Predict before you run the second one: what status, which order id, and how many portions are left? It answers `201` again, with `Idempotent-Replayed: true` and **the same order id**, and the portions only went down once.

Then:

1. Same key, `"quantity":5`. Predict: 422 `idempotency-key-reused`.
2. No key at all. Predict: 400 `idempotency-key-required` (our door dialect, not Express's shape — same status family, stated in Step 2).
3. Two copies of the first request with a **new** key, sent at the same moment (`&`). Predict: one 201, and the other either a 409 `request-in-progress` or a replayed 201. Never two orders.
4. A refused order (finished dish) with a fresh key, then restock, then retry the *same* key. Predict: first 422 `dish-unavailable`, retry **201** — the release rule at work.

## What the client must do
<!-- bite: d18158e3-4219-4363-a7c9-16182de80a0b -->

Idempotency is a promise between both sides. The phone app's half:

1. **Make a new key when the customer acts**, not per request. One tap of "Place order" is one key.
2. **Reuse that key on every retry** of that action, even after an app restart if it can (save it with the unsent order) — and resend the **same bytes**: store the payload, don't re-serialise it.
3. **Retry with growing gaps**: wait 1 second, then 2, then 4, with a little randomness, so a struggling server isn't hammered by every phone at once. [[backend/frameworks/flask/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]] builds exactly this for our own services.
4. **On 409 `request-in-progress`**, wait `Retry-After` seconds and try again.

## The Python in this lesson
<!-- bite: da16ea45-9f80-417a-bdcd-ff5a6859ad63 -->

1. **`environ["wsgi.input"].read(length)` then `io.BytesIO(raw_body)` back in**: The WSGI body-replay idiom. Reading consumes the stream; replacing it with a fresh `BytesIO` over the same bytes hands the downstream app exactly what arrived. `CONTENT_LENGTH` says how many bytes to read — never read past it.
2. **`def capture(status, headers, exc_info=None)` returning a no-op writer**: WSGI's `start_response` must return a `write()` callable for legacy apps; ours ignores it and collects the body from the returned iterable instead, which is how modern Flask responds.
3. **`b"".join(result)` then `result.close()` in `finally`**: Consuming the body iterator fully is what lets us store it; closing it is the WSGI contract when we stop iterating early. For this scoped JSON route the whole body is small by construction (the 2 MB door from Security 2 bounds it).
4. **`int(captured["status"].split()[0])`**: The status line is text (`"201 CREATED"`); the decision needs the number. Splitting once is the whole parse.
5. **`ON CONFLICT (customer_id, idempotency_key) WHERE idempotency_key IS NOT NULL`**: Partial-index inference — the conflict target must match the partial unique index's predicate exactly, or Postgres won't infer it from the statement. Named columns plus the same `WHERE` clause, every time.

## Your project so far
<!-- bite: 0eeb7544-8b01-4652-8dca-e12618c52f5c -->

```text
mama-put/
├── migrations/
│   └── 010_idempotency_keys.sql       ← idempotency_keys; orders.idempotency_key, unique per customer
├── openapi/openapi.json               ← regenerated: Idempotency-Key header on POST /orders; 409/422 documented
└── app/
    ├── main.py                        ← app.wsgi_app wrapped in IdempotencyMiddleware
    ├── orders/
    │   ├── routes.py                  ← POST / passes the key to the service
    │   ├── service.py               ← place() passes the key through
    │   └── pg_repository.py         ← key stored with the order; a duplicate rolls back and returns the original
    └── shared/
        ├── idempotency_store.py     ← claim / complete / release (+ stale takeover)
        └── idempotent.py            ← NEW: the WSGI middleware: four cases, raw fingerprint, replay
```

## Common mistakes
<!-- bite: 7a08020c-8f0b-481a-823f-0e2f8934db22 -->

1. **Ignoring a changed body.** Same key, different bytes is a client bug. Refuse it with 422; don't guess.
2. **Storing refusal answers as completions.** A `dish-unavailable` or malformed body stored as `done` would replay that refusal forever. Release on ≥400 (and 5xx a fortiori); store successes only.
3. **Implementing this as a before-request hook expecting `g.current_user` and parsed JSON.** At that layer the body is already being consumed by the guard and identity depends on hook order. The fingerprint and claim belong outside Flask, at WSGI depth.
4. **Only the middleware, for money.** The stored answer can be lost in a crash. Put the key in the same transaction as the effect, with a unique constraint.
5. **Re-serialising the payload on retry.** Raw-byte fingerprints mean the client must store and resend its exact bytes.

## Check your understanding
<!-- bite: 73ae82b1-8873-4cb5-8e5e-91f6691e1afb -->

Try each one before you open the answer.

1. <!-- q: open id="d412166a" -->
   Why does the server answer a retry with `201` and the *same* order id, instead of `409 "already exists"`?

   <details><summary>Answer</summary>

   So the client ends up exactly where it would have been if the first answer had arrived. Its "order placed" code just works. A 409 would force every client to write special code for something normal. (409 is reserved for the genuinely different case: the first request is *still running*.)

   </details>

2. <!-- q: mcq id="28d7e9d0" -->
   Ada's first request is still taking portions when her retry arrives with the same key. What does the retry get?

   - [x] 409 `request-in-progress` with `Retry-After: 2`
   - [ ] It waits until the first finishes, then gets the 201
   - [ ] A second order
   - [ ] 422 `idempotency-key-reused`

   <details><summary>Answer</summary>

   Holding the retry open could tie up a connection or wait forever if the first one hung. A quick, clear "try again shortly" is simpler and safer.

   </details>

3. <!-- q: open id="c276bf8a" -->
   Why are refusals and failures released, but successes stored — and what would storing a `dish-unavailable` refusal have cost?

   <details><summary>Answer</summary>

   A finished-dish refusal is a fact about the pot *now*, not about the request forever: restock, retry with the same key, succeed. Storing it would replay that refusal for the key's whole life. Malformed JSON is the same shape: released, never a stored success, so a corrected retry can run. (Express stored 4xx and replayed them; this subject follows the release rule settled in the FastAPI/Axum line — stated in Step 2, whichever you build, build it knowingly.)

   </details>

4. <!-- q: open id="8ebdb2be" -->
   The server crashes right after committing Ada's order, before `complete` runs. An hour later her app retries with the same key. Walk the recovery.

   <details><summary>Answer</summary>

   The claim sits `in_progress`; after 60 seconds the retry's claim takes it over (the stale-takeover update). The handler runs again, takes portions momentarily, and its insert hits the partial unique index on `(customer_id, idempotency_key)`, returning no row; raising rolls the portions back, the repository fetches the original order, and the middleware stores that 201 as the claim's answer. One order, one taking of portions.

   </details>

5. <!-- q: exact id="4b889ad2" answer="1" accept="one" -->
   20 requests with the same new key arrive at the same moment, each for 1 plate. How many orders are created?

   <details><summary>Answer</summary>

   1. Exactly one request wins the claim and runs; the others get 409 while it runs, or the replay once it's done.

   </details>

6. <!-- q: mcq id="116cca0f" -->
   A retry sends byte-identical JSON *content* but reformatted (spaces after colons, keys reordered). What does this subject's middleware answer?

   - [x] 422 `idempotency-key-reused`: the raw-byte fingerprint differs, by design — clients store and resend the payload they sent
   - [ ] 201 replayed: parsed-JSON fingerprints ignore formatting
   - [ ] 409 request-in-progress
   - [ ] A second order with a new id

   <details><summary>Answer</summary>

   Raw bytes are the contract here (Step 2): formatting changes are different requests. Express fingerprinted parsed JSON with sorted keys, so this exact retry replays there and refuses here — a named, deliberate strictness, visible in development.

   </details>

## Practice
<!-- bite: 6fe705b8-5d86-4e92-bfae-a53d22a243a2 -->

1. Make `POST /orders/<int:order_id>/cancel` (from Authorization 2) idempotent with the same middleware scope widened to that path. Cancelling an already-cancelled order with a *new* key should still give `409 already-cancelled`, not a second refund of portions.
2. Make the key optional for staff-only routes but required for `POST /orders`, by giving the middleware a `required` option per scope.
3. Write a SQL query (save it as `scripts/stale_idempotency_keys.sql`) that lists keys stuck `in_progress` for more than 10 minutes. These are what Step 3 protects against; it's worth being able to see them.

**Done when** a replayed order has `Idempotent-Replayed: true` and the same id; 20 parallel requests with one key create exactly one order; a changed body with the same key gets 422; a refused order's key succeeds after restock; and cancelling twice gives back the portions only once.

## Before moving on
<!-- bite: cff53387-877a-4558-b4ad-88e1306d715b -->

Mama Put API can now be retried safely. Same key, same bytes, one order, whether the retry comes from a tunnel, a proxy or a double tap, and a database constraint backs it up — with the whole decision made *outside* Flask, at the WSGI layer, where the body and the identity were still honest.

We've built a lot now: thirty lessons of rules, checks and edge cases. And every time, we checked it by hand with `curl`. Change one thing in the auth service tomorrow, and you'd have to run all of those `curl`s again to know nothing broke. Nobody does that. So we write it all down as tests that run in seconds — with Flask's own test client, no port, no lifespan dance.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/034-testing-1|Testing 1]]. Which kinds of test to write, plain test scripts run as modules, unit tests for the rules, and HTTP tests through the whole app with `app.test_client()`.

## Related
<!-- bite: 77564740-47af-4579-a0b0-d83bd32af914 -->

- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: the idea in any framework
- [[backend/frameworks/flask/04-who-can-do-what/032-idempotency-1|Previous: Idempotency 1]]
- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]]: the transaction this builds on

## About this lesson
<!-- bite: 905bb9b8-f2b5-4e40-9429-6013a2b3adc0 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/033-idempotency-2|Idempotency 2]] in Flask idiom (WSGI middleware wrapping `app.wsgi_app` with environ body replay, peek-verified identity for scoping, raw-byte fingerprints, release-on-≥400 following the FastAPI/Axum line against Express's stored refusals), and not run as a whole. Verified in scratch while writing with the real Flask test client + scratch Postgres: byte-identical replay with `Idempotent-Replayed`, changed-body 422, release-on-≥400 then successful retry under the same key, anonymous pass-through claiming nothing, the orders unique-index backstop returning the original order after a simulated crash gap, and 20 parallel same-key requests creating exactly one order. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Advanced. Lesson 33, part 2 of 2 on idempotency, in [[backend/frameworks/flask/index|Flask]]. Covers WSGI-layer placement and body replay, peek-verify identity scoping, the four cases (new, done, in progress with stale takeover, reused for a different request), replay with `Idempotent-Replayed`, releasing keys on refusals and failures, a unique constraint in the same transaction as the order, and the client's half of the contract.
