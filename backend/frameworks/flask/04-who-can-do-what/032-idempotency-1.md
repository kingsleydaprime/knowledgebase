---
id: c5d8a05f-af5f-493b-b260-c1071bb2a0aa
---

# Idempotency 1: Keys and the Store

**An operation is idempotent when doing it twice has the same effect as doing it once.**

## Before you start
<!-- bite: c0772127-664b-40c8-b4bc-4c8d9342b383 -->

You should have logins and permissions from [[backend/frameworks/flask/04-who-can-do-what/029-authorization-2|Authorization 2]] and the security limits from [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Security 2]].

After this lesson you will be able to:

1. Say which HTTP methods are already idempotent, and why POST isn't.
2. Explain how an `Idempotency-Key` header makes a POST safe to retry.
3. Build the table and the store that claim each key atomically and remember its answer.

## What idempotency is
<!-- bite: 23a7e41c-17ee-47df-8e60-392fcd1d9a44 -->

Ada taps "Place order" in a tunnel. The order is made, the answer is lost, and her app tries again. So how can the server tell "Ada wants two orders" from "Ada's phone asked twice"? **Making an API request idempotent means that if a client sends the same request again, because it never got the answer, nothing happens twice: no second order, no second payment.** You've seen the opposite. A slow website, a "Pay" button pressed twice, and two charges on your card. Somewhere, a backend wasn't idempotent.

This is part 1 of 2. Here we see which methods need help, plan the key, and build the store. Part 2 writes the WSGI middleware that uses it, and a database constraint that backs it up.

## Where we stopped
<!-- bite: b39feb47-70d2-46df-a7fd-d11c3294ef86 -->

Security 2 ended with Ada in a tunnel:

1. She taps "Place order". The request reaches us.
2. We take the portions, write the order, and send back `201`.
3. The answer is lost: the train went under a hill.
4. Ada's app waits, gives up, and tries again. A good app *should* retry: most failures are brief.
5. We take the portions again and write a **second** order.

From our side, both requests looked perfectly valid. Nothing in the lessons so far can tell "Ada wants two plates" from "Ada's phone asked twice". And it doesn't only happen to apps in tunnels: proxies retry, load balancers retry, people double-tap.

## Think of it like this
<!-- bite: ea66ec59-fc4a-45b0-9fbf-9ab7d39b0dda -->

Ada sends her little brother to Mama Put with a paper: "1 jollof, for Ada". On the way back, he drops the food. He runs back and hands Mama the same paper again.

If Mama just reads the paper, she cooks and charges a second plate. But Ada's papers are numbered: this one says **"Order slip 7"**. Mama keeps every slip she's served in a box. She checks: "Slip 7? I already served this one. Here's the same plate again, and you've already paid." No second charge.

The slip number is the **idempotency key**. The box is our database table.

**Where the picture stops working.** Mama would cook a fresh plate. An API **replays the same answer**: the same order, with the same id, so Ada's phone ends up exactly where it would have been if the first answer had arrived.

## Terms used in idempotency
<!-- bite: d9eafeeb-64c4-467d-949f-27b2398a1b42 -->

1. **Idempotent**: This describes an operation where doing it many times has the same effect as doing it once. Setting a light switch to "on" is idempotent; flicking it is not.
2. **Retry**: This is sending the same request again because the first answer didn't arrive, or was an error that might be temporary.
3. **Idempotency key**: This is a unique value the client creates for one action (one tap of "Place order") and sends with every retry of that action, in the `Idempotency-Key` header. A new action gets a new key.
4. **Replay**: This is answering a retry with the stored answer from the first time, instead of doing the work again.
5. **Request fingerprint**: This is a hash of the request's method, path and **raw body bytes**, stored with the key, so we can tell if someone reuses a key for a *different* request. Raw bytes, not parsed JSON — the consequence is spelled out in Step 2.

## Step 1: which methods are already safe?
<!-- bite: eb8932bc-888c-45c2-8e70-a1fa87f2f9b9 -->

The HTTP rules already say which methods must be idempotent:

1. **GET**: reading the menu twice changes nothing. Idempotent.
2. **PUT**: "set dish 3 to *exactly this*". Doing it twice leaves the same dish. Idempotent.
3. **DELETE**: "remove dish 3". The second time, it's already gone; the *effect* is the same. (The second answer may be 404 instead of 204, and that's fine: idempotency is about the effect, not the answer.)
4. **PATCH**: depends. `{"status": "ready"}` set twice is the same; "add one to the quantity" twice is not. Ours only set values (and restock sends a relative change — see Transactions and Isolation 1 for why that one is deliberately *not* idempotent as a bare PATCH and lives behind the staff key).
5. **POST**: "create a new order". Twice means two orders. **Not idempotent.**

That's why clients, proxies and libraries happily retry GET, PUT and DELETE, and should be careful with POST. Our job is to make the POSTs that matter (placing an order today, paying in Payments and Webhooks 1) safe to retry too.

## Step 2: the plan
<!-- bite: 6746ec29-dcc4-43a9-aafd-fd9de492b5c0 -->

The client creates a key, usually a UUID, when the customer taps "Place order", and sends it on the first attempt and every retry:

```text
POST /orders
Authorization: Bearer eyJ...
Idempotency-Key: 9b2f6c1e-4a0d-4f5b-8f33-1c7e2a9d5b10
Content-Type: application/json

{"dish_id":1,"quantity":2}
```

When it arrives, our middleware does one of four things:

1. **A new key**: claim it, do the work, store the answer, send it.
2. **A key we've finished**: send the stored answer again, without doing anything.
3. **A key still in progress** (the retry arrived before the first one finished): answer `409 Conflict`, "still working on it, try again in a moment".
4. **A key we've seen, but with a different body** (same key, now asking for 5 plates): refuse with `422`. Reusing a key for a different request is a bug in the client, and guessing what it meant would be worse.

The key belongs to the **user**: Ada's key `abc` and Bayo's key `abc` are different keys. Otherwise one customer could replay another's order.

Two fingerprint facts to pin now, because they shape part 2's middleware. First, the fingerprint is over the **raw body bytes as they arrive**, hashed at the WSGI layer before our pydantic guard parses anything — bytes first, meaning second. The consequence is strictness the Express sibling doesn't have (it fingerprinted *parsed* JSON with sorted keys, so reordered keys matched there): here a retry must resend byte-identical JSON, which real clients do — they store the payload they sent. Reordered keys are, by our contract, a different request. Second, malformed JSON is the case that proves the placement: the broken body gets claimed, passes through, and the door answers its usual 400 problem (`malformed-json` from Errors 2's door 2, or `invalid-request` for shape errors) — and part 2 *releases* that claim, so nothing invalid is ever stored as a success.

## Seeing a retry replayed
<!-- bite: 8e1615b1-393b-4ec8-8e87-f95ed0246a4d -->

Here is Ada's tunnel again, with a key. The second request does no work at all.

![Ada in a tunnel: her first POST /orders with a key creates the order but the 201 is lost; her app retries with the same key and byte-identical body, and the server replays the stored 201 for the same order id with Idempotent-Replayed true instead of making a second order](../../../images/fl-replay-sequence.svg)

## Step 3: the table
<!-- bite: a5dce4af-cbab-4b24-9261-1d4326eb95c3 -->

The next number in this subject's migration sequence. `migrations/010_idempotency_keys.sql`:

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

1. **`idempotency_keys`** stores each key and its answer — status, raw body **text**, and the headers a replay must reproduce (content type, location) — so we can **replay** the exact response. It works for any route the middleware scopes to.
2. **The unique index on `orders`** makes a second order with the same key **impossible**, at the database level. If anything ever goes wrong with the first layer (we'll see how in part 2), the database still refuses the duplicate.

`response_body` is `text`, not `jsonb`: replays must be byte-identical to what was sent, whitespace included, and the fingerprint is over raw bytes for the same reason. (Express stored parsed JSON; byte-identity is our stricter, simpler contract — stated as a difference in part 2.)

## Step 4: the store
<!-- bite: 25509ccd-2adb-4b2c-9420-764588d35667 -->

`app/shared/idempotency_store.py`. The record and the claim outcome are small dataclasses; `claim` is the heart:

```python
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool


@dataclass
class IdempotencyRecord:
    fingerprint: str
    state: Literal["in_progress", "done"]
    response_status: int | None
    response_body: str | None
    response_headers: dict


@dataclass
class Claim:
    kind: Literal["claimed", "existing"]
    record: IdempotencyRecord | None = None


class PgIdempotencyStore:
    def __init__(self, pool: ConnectionPool):
        self._pool = pool

    def claim(self, user_id: int, key: str, fingerprint: str) -> Claim:
        with self._pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO idempotency_keys (user_id, key, fingerprint)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (user_id, key) DO NOTHING
                    """,
                    (user_id, key, fingerprint),
                )
                if cur.rowcount == 1:
                    conn.commit()
                    return Claim(kind="claimed")

                # Still in progress: take over the claim only if it is stale
                # (its worker died) — the conditional-update shape from 013.
                cur.execute(
                    """
                    UPDATE idempotency_keys
                       SET fingerprint = %s, created_at = now()
                     WHERE user_id = %s AND key = %s
                       AND state = 'in_progress'
                       AND created_at < now() - interval '60 seconds'
                    """,
                    (fingerprint, user_id, key),
                )
                if cur.rowcount == 1:
                    conn.commit()
                    return Claim(kind="claimed")

            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(
                    "SELECT fingerprint, state, response_status, response_body, "
                    "response_headers, created_at FROM idempotency_keys "
                    "WHERE user_id = %s AND key = %s",
                    (user_id, key),
                )
                row = cur.fetchone()
            conn.commit()
            return Claim(
                kind="existing",
                record=IdempotencyRecord(
                    fingerprint=row["fingerprint"],
                    state=row["state"],
                    response_status=row["response_status"],
                    response_body=row["response_body"],
                    response_headers=row["response_headers"] or {},
                ),
            )

    def complete(self, user_id: int, key: str, status: int,
                 body: str, headers: dict) -> None:
        with self._pool.connection() as conn:
            conn.execute(
                """
                UPDATE idempotency_keys
                   SET state = 'done', response_status = %s,
                       response_body = %s, response_headers = %s::jsonb
                 WHERE user_id = %s AND key = %s
                """,
                (status, body, json.dumps(headers), user_id, key),
            )
            conn.commit()

    def release(self, user_id: int, key: str) -> None:
        with self._pool.connection() as conn:
            conn.execute(
                "DELETE FROM idempotency_keys WHERE user_id = %s AND key = %s",
                (user_id, key),
            )
            conn.commit()


def create_pg_idempotency_store(pool: ConnectionPool) -> PgIdempotencyStore:
    return PgIdempotencyStore(pool)
```

The heart of it is `claim`, and it's the same trick you've now seen three times (the last plate in Data with PostgreSQL 3, the refresh token in Authentication 2, the serializable retry's cousin in Transactions and Isolation 2). `INSERT ... ON CONFLICT DO NOTHING` either inserts the key — meaning **we** are the first and own it — or does nothing because it's already there. Two retries arriving at the same instant can't both "own" the key: the primary key makes Postgres pick exactly one. The stale-takeover `UPDATE` is the same conditional-update shape aimed at `created_at`: a dead worker's claim older than 60 seconds can be taken over, a live one's cannot.

## The Python in this lesson
<!-- bite: f0ebe8c0-7736-4baa-9fc3-1cafe498e166 -->

1. **`@dataclass` records**: Plain data holders with named fields — `Claim(kind="claimed")` reads better than a tuple of `(bool, record)` where position is the only documentation. The `kind` literal is the discriminated-union shape from Errors 1, in Python spelling.
2. **`cur.rowcount == 1` after `ON CONFLICT DO NOTHING`**: psycopg reports rows affected by the statement. Inserted → 1 (we own it); conflict-skipped → 0 (someone else did). This one integer *is* the race decision.
3. **`created_at < now() - interval '60 seconds'`**: The staleness condition lives in SQL, evaluated by Postgres against its own clock — no Python-side time comparisons to skew between workers.
4. **`response_headers` as `jsonb`**: Only the headers a replay must reproduce (`content-type`, `location`) are stored; hop-by-hop headers are regenerated per response. The middleware (part 2) captures exactly those.

## Your project so far
<!-- bite: a4d8d474-55d3-401d-ba6f-d475cb3649f3 -->

```text
mama-put/
├── migrations/
│   └── 010_idempotency_keys.sql   ← NEW: idempotency_keys; orders.idempotency_key, unique per customer
└── app/
    └── shared/
        └── idempotency_store.py   ← NEW: claim (INSERT … ON CONFLICT DO NOTHING + stale takeover), complete, release
```

Only the new files are shown. No route uses the store yet; part 2 writes the middleware.

## Common mistakes
<!-- bite: 8376b63e-a8c3-4ef7-84d8-5ee4da4513d6 -->

1. **A new key per retry.** Then every retry looks new, and you're back to duplicates. One key per *action*.
2. **Keys that aren't scoped to the user.** One customer could replay another's response. Key on `(user_id, key)`.
3. **Check-then-insert for claiming keys.** Two retries at the same instant both see "no key" and both run. Let the primary key decide.
4. **Keeping keys forever.** The table grows without end. Keep them for a day or so; we add a cleanup job in [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]].

## Check your understanding
<!-- bite: d154d0dd-100a-457d-82e3-28a63f80512b -->

Try each one before you open the answer.

1. <!-- q: mcq id="35ccd07e" -->
   Which of these requests is NOT idempotent by HTTP's rules?

   - [x] POST /orders
   - [ ] GET /menu
   - [ ] PUT /menu/1 with the whole dish
   - [ ] DELETE /menu/1

   <details><summary>Answer</summary>

   Sending POST twice creates two orders. GET, PUT and DELETE have the same effect the second time.

   </details>

2. <!-- q: mcq id="00cf8ca7" -->
   Ada taps "Place order" once, her app retries three times after timeouts, then she taps "Place order" again for a second meal. How many different idempotency keys should the app send?

   - [x] 2
   - [ ] 1
   - [ ] 4
   - [ ] 5

   <details><summary>Answer</summary>

   One key per *action*: the first tap and its three retries share a key, and the second tap gets a new one.

   </details>

3. <!-- q: open id="bc9e3e2a" -->
   Why is Ada's key `abc` stored as a different key from Bayo's key `abc`?

   <details><summary>Answer</summary>

   Keys are scoped to the user, stored as `(user_id, key)`. Otherwise one customer could send another's key and be replayed their order, details and all.

   </details>

4. <!-- q: open id="3e8e33b5" -->
   Two retries with the same new key arrive at the same instant. Why does the store claim keys with `INSERT … ON CONFLICT DO NOTHING` instead of "look for the key, then insert it"?

   <details><summary>Answer</summary>

   Look-then-insert is a race: both see "no key" and both run the work. With one `INSERT`, the primary key decides: exactly one insert wins the claim (`rowcount == 1`), the other gets nothing back and knows it lost.

   </details>

5. <!-- q: gap id="50cb843c" answers="fingerprint" -->
   A hash of the request's method, path and raw body bytes, stored with the key so we notice a key reused for a different request, is called a request ___.

   <details><summary>Answer</summary>

   A request fingerprint. Raw bytes, not parsed JSON — a retry must resend what it sent, byte for byte.

   </details>

6. <!-- q: exact id="137a6423" answer="60" -->
   A worker dies mid-request, leaving its claim `in_progress`. After how many seconds may a retry take that claim over?

   <details><summary>Answer</summary>

   60 seconds — the staleness condition in `claim`'s takeover `UPDATE`. A live worker's claim is never takeable; only a dead one's.

   </details>

## Practice
<!-- bite: a5ac0286-ba8c-4f17-9771-c1da5bfae02a -->

1. Run `uv run python scripts/migrate.py` to apply `010`.
2. In a scratch file, call the store's `claim` twice in a row with the same user and key, then once with a different user and the same key, and print each result. Then backdate the claim (`UPDATE idempotency_keys SET created_at = now() - interval '2 minutes'`) and claim again.

**Done when** the first claim says `claimed`, the second says `existing` (in progress), the different user's claim says `claimed` too, and the backdated claim is taken over as `claimed`.

## Before moving on
<!-- bite: cca727bf-a255-41b3-be7b-a7a4cc1604be -->

We know which requests need help, the client has a key per action, and the store can claim a key exactly once and remember its answer.

But nothing calls the store yet. A retry still makes a second order — and in Flask, the interesting question is *where* this logic can even live, because the body must be fingerprinted before the guard parses it and the user must be known before the claim is scoped. Part 2 answers with the WSGI layer.

**Next:** [[backend/frameworks/flask/04-who-can-do-what/033-idempotency-2|Idempotency 2: Replays, Races and a Database Backstop]]. The middleware that handles all four cases, and a unique constraint that holds even if the stored answer is lost.

## Related
<!-- bite: 8b48910f-c18b-4643-b918-7c3c1470ebdd -->

- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: the idea in any framework
- [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Previous: Security 2]]

## About this lesson
<!-- bite: 1ac6ac9e-0233-4e3a-a196-12942cb7fa5e -->

- **Not run yet:** written from [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency 1]] in Flask idiom (psycopg sync store with stale-claim takeover, raw-byte fingerprint contract stated), and not run as a whole. The claim mechanics (`ON CONFLICT DO NOTHING` rowcount decision, 60-second takeover shape) follow the conditional-update patterns verified in this subject's scratch checks; the `uv run python scripts/migrate.py` application of `010` and the store practice are on this batch's live-check list. Scratch Postgres ran on `postgres:16-alpine`; lessons pin `postgres:17`.
- **Level:** Advanced. Lesson 32, part 1 of 2 on idempotency, in [[backend/frameworks/flask/index|Flask]]. Covers idempotent and non-idempotent methods, the `Idempotency-Key` header, keys scoped to the user, raw-byte request fingerprints, and a key store claimed atomically with stale takeover.
