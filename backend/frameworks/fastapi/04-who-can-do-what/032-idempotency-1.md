---
id: b58bdcd5-019a-492e-88ca-3136402fd744
---

# Idempotency 1: Keys and the Store

**An operation is idempotent when doing it twice has the same effect as doing it once.**

## Before you start
<!-- bite: b71326da-29eb-4ff2-9360-539ef6cbfbb7 -->

You should have logins and permissions from [[backend/frameworks/fastapi/04-who-can-do-what/029-authorization-2|Authorization 2]] and the security limits from [[backend/frameworks/fastapi/04-who-can-do-what/031-security-2|Security 2]].

After this lesson you will be able to:

1. Say which HTTP methods are already idempotent, and why POST isn't.
2. Explain how an `Idempotency-Key` header makes a POST safe to retry.
3. Place idempotency correctly in FastAPI's stack — as middleware above routing, fingerprinting the raw body before Pydantic parses it — and say why a dependency cannot do this job.
4. Build the table and the store that claim each key atomically and remember its answer.

## What idempotency is
<!-- bite: c3a3c17a-21a9-45a1-9936-175c85231a03 -->

Ada taps "Place order" in a tunnel. The order is made, the answer is lost, and her app tries again. So how can the server tell "Ada wants two orders" from "Ada's phone asked twice"? **Making an API request idempotent means that if a client sends the same request again, because it never got the answer, nothing happens twice: no second order, no second payment.** You've seen the opposite. A slow website, a "Pay" button pressed twice, and two charges on your card. Somewhere, a backend wasn't idempotent.

This is part 1 of 2. Here we see which methods need help, plan the key, fix where it sits in FastAPI's stack, and build the store. Part 2 writes the middleware that uses it, and a database constraint that backs it up.

## Where we stopped
<!-- bite: 49a75fec-d2f0-4322-8b1f-8510540afb72 -->

Security 2 ended with Ada in a tunnel:

1. She taps "Place order". The request reaches us.
2. We take the portions, write the order, and send back `201`.
3. The answer is lost: the train went under a hill.
4. Ada's app waits, gives up, and tries again. A good app *should* retry: most failures are brief.
5. We take the portions again and write a **second** order.

From our side, both requests looked perfectly valid. Nothing in the lessons so far can tell "Ada wants two plates" from "Ada's phone asked twice". And it doesn't only happen to apps in tunnels: proxies retry, load balancers retry, people double-tap.

## Think of it like this
<!-- bite: df846654-dd15-4d30-9870-631674490979 -->

Ada sends her little brother to Mama Put with a paper: "1 jollof, for Ada". On the way back, he drops the food. He runs back and hands Mama the same paper again.

If Mama just reads the paper, she cooks and charges a second plate. But Ada's papers are numbered: this one says **"Order slip 7"**. Mama keeps every slip she's served in a box. She checks: "Slip 7? I already served this one. Here's the same plate again, and you've already paid." No second charge.

The slip number is the **idempotency key**. The box is our database table.

**Where the picture stops working.** Mama would cook a fresh plate. An API **replays the same answer**: the same order, with the same id, so Ada's phone ends up exactly where it would have been if the first answer had arrived.

## Terms used in idempotency
<!-- bite: 663ab0e9-e0ff-4c4e-950e-9a77da0e9be9 -->

1. **Idempotent**: This describes an operation where doing it many times has the same effect as doing it once. Setting a light switch to "on" is idempotent; flicking it is not.
2. **Retry**: This is sending the same request again because the first answer didn't arrive, or was an error that might be temporary.
3. **Idempotency key**: This is a unique value the client creates for one action (one tap of "Place order") and sends with every retry of that action, in the `Idempotency-Key` header. A new action gets a new key.
4. **Replay**: This is answering a retry with the stored answer from the first time, instead of doing the work again.
5. **Request fingerprint**: This is also called a **request hash**. It is a hash of the request's method, path and raw body, stored with the key, so we can tell if someone reuses a key for a *different* request.
6. **Claim**: This is taking ownership of a key before doing work, atomically, so exactly one request does the work and every retry either replays or is told to wait.

## Step 1: which methods are already safe?
<!-- bite: ab1a246c-82a9-43f6-a4c3-066dac1521de -->

The HTTP rules already say which methods must be idempotent:

1. **GET**: reading the menu twice changes nothing. Idempotent.
2. **PUT**: "set dish 3 to *exactly this*". Doing it twice leaves the same dish. Idempotent.
3. **DELETE**: "remove dish 3". The second time, it's already gone; the *effect* is the same. (The second answer may be 404 instead of 204, and that's fine: idempotency is about the effect, not the answer.)
4. **PATCH**: depends. `{"status": "ready"}` set twice is the same; "add one to the quantity" twice is not. Ours only set values, so they're idempotent.
5. **POST**: "create a new order". Twice means two orders. **Not idempotent.**

That's why clients, proxies and libraries happily retry GET, PUT and DELETE, and should be careful with POST. Our job is to make the POSTs that matter (placing an order today, paying in Payments and Webhooks 1) safe to retry too.

## Step 2: the plan, and where it sits in the stack
<!-- bite: c97e1e52-88ab-456c-892d-ac1f57f3488e -->

The client creates a key, usually a UUID, when the customer taps "Place order", and sends it on the first attempt and every retry:

```text
POST /v2/orders
Authorization: Bearer eyJ...
Idempotency-Key: 9b2f6c1e-4a0d-4f5b-8f33-1c7e2a9d5b10
Content-Type: application/json

{"dish_id":1,"quantity":2}
```

When it arrives, our middleware does one of four things (part 2 writes it):

1. **A new key**: claim it, do the work, store the answer, send it.
2. **A key we've finished**: send the stored answer again, without doing anything.
3. **A key still in progress** (the retry arrived before the first one finished): answer `409 Conflict`, "still working on it, try again in a moment".
4. **A key we've seen, but with a different body** (same key, now asking for 5 plates): refuse with `422`. Reusing a key for a different request is a bug in the client, and guessing what it meant would be worse.

The key belongs to the **user**: Ada's key `abc` and Bayo's key `abc` are different keys. Otherwise one customer could replay another's order.

## Why middleware, above routing — and not a dependency
<!-- bite: 99fd3ec1-f6b1-431c-928c-473a35355e4e -->

In Express the idempotency check was route middleware, after `requireUser`, and it read `req.user` and the parsed body. **Neither of those exists yet at the point where FastAPI needs this check**, and the reason is the dependency order itself:

- A `Depends` function runs *inside routing*, after Starlette has matched the route. But the replay case must answer **without running validation or business logic at all**: a finished key's stored `201` goes back even though re-running the handler would take portions again. A dependency that raises before the handler still runs after body parsing — the door has already spent its work, and a malformed retry would be refused as a fresh validation error instead of replayed.
- The fingerprint must be of the **raw body bytes**, taken before Pydantic parses (and normalises) them. After parsing, whitespace and key order are gone, and two byte-different retries of the same intention look identical — or worse, the same retry with different formatting looks different. Raw means raw: the exact bytes the client sent, hashed. (The consequence is strictness Express's parsed-body fingerprint didn't have: a retry must resend byte-identical JSON, which real clients do — they store the payload they sent.)
- Malformed JSON is the case that proves the placement: the first attempt's broken body reaches our middleware first, gets claimed, passes through, and the door answers the usual 422 `validation_failed` from Input Validation 2. Part 2 releases that claim rather than storing the refusal — a malformed body is never a "successful" claim, and the client can fix the body and retry with a fresh key (or the same key, since ultimately nothing was stored).

So idempotency is **Starlette middleware above routing**, reading `await request.body()` (Starlette caches the body it reads, so downstream parsing still sees it). And middleware has the opposite problem from Express: it runs *before* dependencies, so there is no `AuthUser` parameter to read. Next step solves that explicitly.

## The stack order, stated once
<!-- bite: b4b888e9-f491-403d-8bcd-63279b8efc93 -->

Middleware in this app executes outermost-first in this order (registration in `create_app` is the reverse — last registered runs first, the rule from Middleware):

**Execution (outermost → innermost):** request_id → auth peek → body-size limit → idempotency → deprecated → security/log/stamp → routing + dependencies.

- request_id first: every later answer (including idempotency's replays and refusals) can carry the ID.
- auth peek second: identity known before anything scopes by it; never refuses, so public routes are untouched.
- body-size third: oversized bodies (including oversized replays that would have matched a claim) die before a claim is taken on bytes we never should have accepted. Photo paths are exempt inside the limit middleware, as Security 2 set up.
- idempotency fourth: claims, fingerprints the raw body, replays or passes through.
- Everything inside it (deprecated sunset, logging, routing, `Depends` auth) only runs for a request that owns its key or sent none where none is required.

Registration in code is the mirror image (last registered = outermost): the existing layers first, then idempotency, body-size limit, auth peek, and request_id last in `create_app`, as Errors 2 left it. When in doubt later, read the stack from this list, not from the registration order.

## Step 3: the auth peek, and `current_user` reading state
<!-- bite: 142c03ce-cb09-4b10-85e6-d4946763256a -->

The peek is a small addition to `app/auth/dependencies.py` — verify if a token was sent, store the outcome, never refuse:

```python
def create_auth_peek(access_tokens: AccessTokens):
    async def auth_peek(request: Request, call_next):
        request.state.user = None
        request.state.token_invalid = False
        header = request.headers.get("authorization")
        if header is not None and header.startswith("Bearer "):
            try:
                request.state.user = access_tokens.verify(header.removeprefix("Bearer "))
            except InvalidTokenError:
                request.state.token_invalid = True
        return await call_next(request)

    return auth_peek
```

Three outcomes are stored distinctly, because collapsing any two changes an answer downstream: no header (`user=None`, `token_invalid=False` — anonymous), bad token (`user=None`, `token_invalid=True` — present but refused later as `invalid-token`), good token (`user=AuthUser`). And `current_user` from Authentication 3 learns to read state first, falling back to the OAuth2 scheme when the peek never ran (a route tested without the middleware stack, say):

```python
async def current_user(request: Request, token: str | None = Depends(oauth2_scheme)) -> AuthUser | None:
    if hasattr(request.state, "user"):
        if getattr(request.state, "token_invalid", False):
            raise AppError("unauthenticated", "invalid-token", "Your login has expired or is not valid. Please refresh or log in again.")
        return request.state.user
    if token is None:
        return None
    try:
        return access_tokens.verify(token)
    except InvalidTokenError:
        raise AppError("unauthenticated", "invalid-token", "...")
```

Same answers as Authentication 3, one verify instead of two on the hot path (the peek already verified), and a state the middleware above routing can scope by. The dependency remains the *enforcer* (`require_user`); the peek is only an observer that also caches. That division — observer middleware, enforcing dependency — is the whole design point of this lesson, so keep hold of it.

## Step 4: the table
<!-- bite: 93a17218-ebab-44f9-9f42-b68abfa8924b -->

`migrations/010_idempotency_keys.sql` — the next number after `009_dish_photos.sql`:

```sql
CREATE TABLE idempotency_keys (
  user_id        bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  key            text   NOT NULL,
  fingerprint    text   NOT NULL,
  state          text   NOT NULL DEFAULT 'in_progress' CHECK (state IN ('in_progress', 'done')),
  response_status integer,
  response_body   text,
  response_headers jsonb NOT NULL DEFAULT '{}',
  created_at     timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, key)
);

ALTER TABLE orders ADD COLUMN idempotency_key text;
CREATE UNIQUE INDEX orders_customer_idempotency_idx
  ON orders (customer_id, idempotency_key)
  WHERE idempotency_key IS NOT NULL;
```

Two layers, on purpose:

1. **`idempotency_keys`** stores each key and its answer — status, raw body text, and headers — so we can **replay** the exact response. It works for any route the middleware scopes to.
2. **The partial unique index on `orders`** makes a second order with the same key **impossible**, at the database level, even after the key row is cleaned up. If anything ever goes wrong with the first layer (part 2 shows the crash case), the database still refuses the duplicate — and the repository turns that refusal back into the original order.

`response_body` is `text`, not `jsonb`: replays must be byte-identical to what was sent, whitespace included, and the fingerprint is over raw bytes for the same reason. (Express stored parsed JSON; byte-identity is our stricter, simpler contract — stated as a difference in part 2.)

## Step 5: the store
<!-- bite: c7ddbcfe-44cf-442b-8c5d-defd8de056b9 -->

`app/shared/idempotency_store.py`. The record and the claim outcome are small dataclasses; `claim` is the heart:

```python
import json
from dataclasses import dataclass
from typing import Literal

import asyncpg


@dataclass
class StoredResponse:
    fingerprint: str
    state: Literal["in_progress", "done"]
    response_status: int | None
    response_body: str | None
    response_headers: dict
    created_at: object  # datetime from asyncpg; compared in SQL, stored for tests


@dataclass
class Claim:
    kind: Literal["claimed", "existing"]
    record: StoredResponse | None = None


class PgIdempotencyStore:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def claim(self, user_id: int, key: str, fingerprint: str) -> Claim:
        async with self._pool.acquire() as conn:
            inserted = await conn.fetchrow(
                """INSERT INTO idempotency_keys (user_id, key, fingerprint)
                   VALUES ($1, $2, $3)
                   ON CONFLICT (user_id, key) DO NOTHING
                   RETURNING user_id""",
                user_id, key, fingerprint,
            )
            if inserted is not None:
                return Claim(kind="claimed")
            existing = await self._fetch(conn, user_id, key)
            if existing.state == "done":
                return Claim(kind="existing", record=existing)
            # Still in progress: take over only if the claim is stale (its worker died).
            taken = await conn.fetchrow(
                """UPDATE idempotency_keys
                      SET fingerprint = $3, created_at = now()
                    WHERE user_id = $1 AND key = $2
                      AND state = 'in_progress'
                      AND created_at < now() - interval '60 seconds'
                    RETURNING user_id""",
                user_id, key, fingerprint,
            )
            if taken is not None:
                return Claim(kind="claimed")
            return Claim(kind="existing", record=existing)

    async def _fetch(self, conn, user_id: int, key: str) -> StoredResponse:
        row = await conn.fetchrow(
            """SELECT fingerprint, state, response_status, response_body, response_headers, created_at
                 FROM idempotency_keys WHERE user_id = $1 AND key = $2""",
            user_id, key,
        )
        return StoredResponse(
            fingerprint=row["fingerprint"],
            state=row["state"],
            response_status=row["response_status"],
            response_body=row["response_body"],
            response_headers=row["response_headers"],
            created_at=row["created_at"],
        )

    async def complete(self, user_id: int, key: str, status: int, body: str, headers: dict) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                """UPDATE idempotency_keys
                      SET state = 'done', response_status = $3, response_body = $4, response_headers = $5
                    WHERE user_id = $1 AND key = $2""",
                user_id, key, status, body, json.dumps(headers),
            )

    async def release(self, user_id: int, key: str) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM idempotency_keys WHERE user_id = $1 AND key = $2", user_id, key
            )
```

The heart of it is `claim`, and it's the same trick you've now seen three times (the last plate in Data with PostgreSQL 3, the refresh token in Authentication 2, the serializable retry's cousin in Transactions). `INSERT ... ON CONFLICT DO NOTHING` either inserts the key — meaning **we** are the first and own it — or does nothing because it's already there. Two retries arriving at the same instant can't both "own" the key: the primary key makes Postgres pick exactly one. The stale-takeover `UPDATE` is the same conditional-update shape aimed at `created_at`: a dead worker's claim older than 60 seconds can be taken over, a live one's cannot.

## Seeing the claim states
<!-- bite: be37f60b-109b-477d-ad6d-ee4eb404607d -->

The store's whole state machine, on one line per transition.

![The idempotency claim states: a new key is claimed into in-progress, completing with a success stores done with replay for the same fingerprint, any refusal or 5xx releases the row back to absent so a retry may run again, and a stale in-progress claim can be taken over after 60 seconds](../../../images/fa-claim-states.svg)

## The Python in this lesson
<!-- bite: 174a4759-70be-4fcb-8c8f-2c373b16ea5d -->

1. **`await request.body()` in middleware**: Starlette reads and caches the body bytes on the request (`request._body`), so downstream Pydantic parsing sees the same bytes. Reading in middleware is safe *because* of that cache — and it is the only point where raw bytes exist before parsing normalises them.
2. **`header.removeprefix("Bearer ")`**: Exact-prefix removal (Python 3.9+). Anything else — absent header, wrong scheme — leaves `user` as `None` and lets the dependencies downstream give the answer Authentication 3 defined.
3. **`getattr(request.state, "user", None)` / `hasattr`**: `state` is a plain attribute bag; `hasattr` distinguishes "peek ran, anonymous" from "peek never ran" (tests without the stack), which the three-outcome design needs crisply.
4. **`INSERT ... ON CONFLICT DO NOTHING RETURNING user_id`**: asyncpg's `fetchrow` returns the row when the insert happened, `None` when the conflict swallowed it. One statement, one winner, no check-then-insert race.
5. **`created_at < now() - interval '60 seconds'` in SQL**: The staleness decision is made by Postgres's clock inside the same conditional `UPDATE`, so two competing takeovers cannot both win — the row lock arbitrates.
6. **`json.dumps(headers)` into `jsonb`**: Response headers replayed later need their content type and `Location` intact; storing the small dict as JSON keeps them together with the body they belong to.

## Your project so far
<!-- bite: ef20be04-f2b0-4993-bc4b-4547bccefe08 -->

```text
mama-put/
├── migrations/
│   └── 010_idempotency_keys.sql      ← NEW: idempotency_keys; orders.idempotency_key, unique per customer
└── app/
    ├── auth/
    │   └── dependencies.py           ← gains create_auth_peek; current_user reads state first
    └── shared/
        └── idempotency_store.py      ← NEW: claim (insert-or-takeover), complete, release
```

Only the new and changed files are shown. No route uses the store yet; part 2 writes the middleware that sits in the stack order above. (Registering the peek in `create_app` happens with it — an unregistered peek leaves `current_user` on its Authentication 3 fallback path, which is safe but slower.)

## Common mistakes
<!-- bite: c375f444-9589-4d34-b705-658177f9d2d6 -->

1. **A new key per retry.** Then every retry looks new, and you're back to duplicates. One key per *action*.
2. **Keys that aren't scoped to the user.** One customer could replay another's response. Key on `(user_id, key)`.
3. **Check-then-insert for claiming keys.** Two retries at the same instant both see "no key" and both run. Let the primary key decide.
4. **Fingerprinting the parsed body.** Whitespace and key order vanish in parsing, so a changed retry can masquerade as the same request. Raw bytes, hashed before the door.
5. **Assuming the dependency layer can see the user.** Middleware runs before dependencies; without the peek (or a token fingerprint), scope is guesswork. Stack order is a design decision — write it down, as Step 2 does.
6. **Keeping keys forever.** The table grows without end. Keep them for a day or so; we add a cleanup job in [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]].

## Check your understanding
<!-- bite: 4087829d-aa10-49ca-89a9-1ef4fd332c15 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bc40ed08" -->
   Which of these requests is NOT idempotent by HTTP's rules?

   - [x] POST /orders
   - [ ] GET /menu
   - [ ] PUT /menu/1 with the whole dish
   - [ ] DELETE /menu/1

   <details><summary>Answer</summary>

   Sending POST twice creates two orders. GET, PUT and DELETE have the same effect the second time.

   </details>

2. <!-- q: mcq id="f5eeca77" -->
   Ada taps "Place order" once, her app retries three times after timeouts, then she taps "Place order" again for a second meal. How many different idempotency keys should the app send?

   - [x] 2
   - [ ] 1
   - [ ] 4
   - [ ] 5

   <details><summary>Answer</summary>

   One key per *action*: the first tap and its three retries share a key, and the second tap gets a new one.

   </details>

3. <!-- q: open id="6f57313a" -->
   Why is Ada's key `abc` stored as a different key from Bayo's key `abc`?

   <details><summary>Answer</summary>

   Keys are scoped to the user, stored as `(user_id, key)`. Otherwise one customer could send another's key and be replayed their order, details and all.

   </details>

4. <!-- q: open id="4634d08f" -->
   Two retries with the same new key arrive at the same instant. Why does the store claim keys with `INSERT … ON CONFLICT DO NOTHING` instead of "look for the key, then insert it"?

   <details><summary>Answer</summary>

   Look-then-insert is a race: both see "no key" and both run the work. With one `INSERT`, the primary key decides: exactly one insert wins the claim, the other gets nothing back and knows it lost.

   </details>

5. <!-- q: gap id="6ce3056e" answers="fingerprint" -->
   A hash of the request's method, path and raw body, stored with the key so we notice a key reused for a different request, is called a request ___.

   <details><summary>Answer</summary>

   A request fingerprint. Ours is over the raw bytes before Pydantic parses them — stricter than a parsed-body hash, by design (Step 2).

   </details>

## Practice
<!-- bite: 594a47f9-fab0-4cb0-bb34-0a36ef309a21 -->

1. Run `uv run python scripts/migrate.py` to apply `010`.
2. In a scratch run against the test database from your Data lessons (or the dev one, carefully), build a `PgIdempotencyStore` on a pool, `claim` the same user+key twice and once with a different user, and print each result. Then `complete` the first and claim again to see `done`.

**Done when** the first claim says `claimed`, the second says `existing` (in progress), the different user's claim says `claimed` too, and after `complete` a re-claim returns the stored record.

## Before moving on
<!-- bite: 69de875e-a148-4269-ab42-cd9401e54719 -->

We know which requests need help, the client has a key per action, the stack order is written down with the auth peek inside it, and the store can claim a key exactly once and remember its answer.

But nothing calls the store yet. A retry still makes a second order.

**Next:** [[backend/frameworks/fastapi/04-who-can-do-what/033-idempotency-2|Idempotency 2: Replays, Races and a Database Backstop]]. The middleware that handles all four cases, and a unique constraint that holds even if the stored answer is lost.

## Related
<!-- bite: 016f4410-7efe-4985-80ea-5cf0470770cd -->

- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea in any framework
- [[backend/frameworks/fastapi/04-who-can-do-what/031-security-2|Previous: Security 2]]

## About this lesson
<!-- bite: dde9056f-2faa-48ad-a536-7efabef5a8f5 -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency 1]] in FastAPI/Starlette idiom, and not run. Design decisions made aloud: idempotency is middleware above routing (a dependency runs after parsing and cannot replay without re-validating), fingerprinting the **raw body bytes** before Pydantic (stricter than Express's stable-JSON fingerprints — retries must be byte-identical), and identity reaching middleware via an explicit auth-peek middleware whose three-outcome state `current_user` then reads first. The full stack order (request_id → auth peek → body limit → idempotency → … → dependencies) is stated in Step 2 and is load-bearing. Migration added: `010_idempotency_keys.sql`. Live-check risks: Starlette body caching under `await request.body()` in http middleware, `ON CONFLICT` partial-index inference not needed here (full PK), take-over `UPDATE` timing, and peek/state interplay with `dependency_overrides` in tests.
- **Level:** Advanced. Lesson 32, part 1 of 2 on idempotency, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers idempotent and non-idempotent methods, the `Idempotency-Key` header, middleware-above-routing placement with raw-body fingerprints, the auth peek and explicit stack order, and a key store claimed atomically with `INSERT … ON CONFLICT DO NOTHING` plus stale takeover.
