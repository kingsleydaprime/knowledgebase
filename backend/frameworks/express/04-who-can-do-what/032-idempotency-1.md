---
id: c20cb3ad-bd33-4082-a6a7-82595b3e1205
---

# Idempotency 1: Keys and the Store

**An operation is idempotent when doing it twice has the same effect as doing it once.**

## Before you start
<!-- bite: f7b653f4-d4d2-4e90-ac46-7097f464ad78 -->

You should have logins and permissions from [[backend/frameworks/express/04-who-can-do-what/029-authorization-2|Authorization 2]] and the security limits from [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]].

After this lesson you will be able to:

1. Say which HTTP methods are already idempotent, and why POST isn't.
2. Explain how an `Idempotency-Key` header makes a POST safe to retry.
3. Build the table and the store that claim each key atomically and remember its answer.

## What idempotency is
<!-- bite: 5032b7b7-b08a-408f-bb1c-8b0c69798e03 -->

Ada taps "Place order" in a tunnel. The order is made, the answer is lost, and her app tries again. So how can the server tell "Ada wants two orders" from "Ada's phone asked twice"? **Making an API request idempotent means that if a client sends the same request again, because it never got the answer, nothing happens twice: no second order, no second payment.** You've seen the opposite. A slow website, a "Pay" button pressed twice, and two charges on your card. Somewhere, a backend wasn't idempotent.

This is part 1 of 2. Here we see which methods need help, plan the key, and build the store. Part 2 writes the middleware that uses it, and a database constraint that backs it up.

## Where we stopped
<!-- bite: 83bb903c-873b-41a9-8dea-333581418931 -->

Security 2 ended with Ada in a tunnel:

1. She taps "Place order". The request reaches us.
2. We take the portions, write the order, and send back `201`.
3. The answer is lost: the train went under a hill.
4. Ada's app waits, gives up, and tries again. A good app *should* retry: most failures are brief.
5. We take the portions again and write a **second** order.

From our side, both requests looked perfectly valid. Nothing in the lessons so far can tell "Ada wants two plates" from "Ada's phone asked twice". And it doesn't only happen to apps in tunnels: proxies retry, load balancers retry, people double-tap.

## Think of it like this
<!-- bite: 18d8e575-ad19-4fd4-9e6d-8ca12a2f3293 -->

Ada sends her little brother to Mama Put with a paper: "1 jollof, for Ada". On the way back, he drops the food. He runs back and hands Mama the same paper again.

If Mama just reads the paper, she cooks and charges a second plate. But Ada's papers are numbered: this one says **"Order slip 7"**. Mama keeps every slip she's served in a box. She checks: "Slip 7? I already served this one. Here's the same plate again, and you've already paid." No second charge.

The slip number is the **idempotency key**. The box is our database table.

**Where the picture stops working.** Mama would cook a fresh plate. An API **replays the same answer**: the same order, with the same id, so Ada's phone ends up exactly where it would have been if the first answer had arrived.

## Terms used in idempotency
<!-- bite: e9dabb07-fa54-4161-bd1a-b5ff61d9d56a -->

1. **Idempotent**: This describes an operation where doing it many times has the same effect as doing it once. Setting a light switch to "on" is idempotent; flicking it is not.
2. **Retry**: This is sending the same request again because the first answer didn't arrive, or was an error that might be temporary.
3. **Idempotency key**: This is a unique value the client creates for one action (one tap of "Place order") and sends with every retry of that action, in the `Idempotency-Key` header. A new action gets a new key.
4. **Replay**: This is answering a retry with the stored answer from the first time, instead of doing the work again.
5. **Request fingerprint**: This is a hash of the request's method, path and body, stored with the key, so we can tell if someone reuses a key for a *different* request.

## Step 1: which methods are already safe?
<!-- bite: de3ee7d5-f034-4306-b613-77b1a11d529e -->

The HTTP rules already say which methods must be idempotent:

1. **GET**: reading the menu twice changes nothing. Idempotent.
2. **PUT**: "set dish 3 to *exactly this*". Doing it twice leaves the same dish. Idempotent.
3. **DELETE**: "remove dish 3". The second time, it's already gone; the *effect* is the same. (The second answer may be 404 instead of 204, and that's fine: idempotency is about the effect, not the answer.)
4. **PATCH**: depends. `{"status": "ready"}` set twice is the same; "add one to the quantity" twice is not. Ours only set values, so they're idempotent.
5. **POST**: "create a new order". Twice means two orders. **Not idempotent.**

That's why clients, proxies and libraries happily retry GET, PUT and DELETE, and should be careful with POST. Our job is to make the POSTs that matter (placing an order today, paying in Payments and Webhooks 1) safe to retry too.

## Step 2: the plan
<!-- bite: 2ba34cba-feef-4554-9482-565f8d16e3a0 -->

The client creates a key, usually a UUID, when the customer taps "Place order", and sends it on the first attempt and every retry:

```text
POST /v2/orders
Authorization: Bearer eyJ...
Idempotency-Key: 9b2f6c1e-4a0d-4f5b-8f33-1c7e2a9d5b10
Content-Type: application/json

{"dishId":"1","quantity":2}
```

When it arrives, our middleware does one of four things:

1. **A new key**: claim it, do the work, store the answer, send it.
2. **A key we've finished**: send the stored answer again, without doing anything.
3. **A key still in progress** (the retry arrived before the first one finished): answer `409 Conflict`, "still working on it, try again in a moment".
4. **A key we've seen, but with a different body** (same key, now asking for 5 plates): refuse with `422`. Reusing a key for a different request is a bug in the client, and guessing what it meant would be worse.

The key belongs to the **user**: Ada's key `abc` and Bayo's key `abc` are different keys. Otherwise one customer could replay another's order.

## Seeing a retry replayed
<!-- bite: 96e5d9b8-9ec5-4ccb-8aac-259fccb92586 -->

Here is Ada's tunnel again, with a key. The second request does no work at all.

![Ada in a tunnel: her first POST /orders with key 9b2f creates order 41 but the 201 is lost; her app retries with the same key and body, and the server replays the stored 201 for order 41 with Idempotent-Replayed true instead of making a second order](../../../images/ex-idempotency-retry.svg)

## Step 3: the table
<!-- bite: a2a5fd64-c95c-4384-b113-422a01704de3 -->

`migrations/012_idempotency.sql`:

```sql
CREATE TABLE idempotency_keys (
  user_id         bigint NOT NULL REFERENCES users (id) ON DELETE CASCADE,
  key             text   NOT NULL,
  request_hash    text   NOT NULL,
  state           text   NOT NULL DEFAULT 'in_progress' CHECK (state IN ('in_progress', 'done')),
  response_status integer,
  response_body   jsonb,
  created_at      timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, key)
);

ALTER TABLE orders ADD COLUMN idempotency_key text;
CREATE UNIQUE INDEX orders_customer_idempotency_idx
  ON orders (customer_id, idempotency_key)
  WHERE idempotency_key IS NOT NULL;
```

Two layers, on purpose:

1. **`idempotency_keys`** stores each key and its answer, so we can **replay** the exact response. It works for any route.
2. **The unique index on `orders`** makes a second order with the same key **impossible**, at the database level. If anything ever goes wrong with the first layer (we'll see how in Step 6), the database still refuses the duplicate.

`jsonb` is Postgres's type for storing JSON, so the response body goes in as-is.

## Step 4: the store
<!-- bite: 2bc67abd-c142-42df-908e-995b74d7bcd0 -->

`src/shared/idempotency.store.ts`:

```ts
import type pg from "pg";

export type IdempotencyRecord = {
  requestHash: string;
  state: "in_progress" | "done";
  responseStatus: number | null;
  responseBody: unknown;
};

export function createPgIdempotencyStore(pool: pg.Pool) {
  return {
    async claim(userId: string, key: string, requestHash: string) {
      const inserted = await pool.query(
        `INSERT INTO idempotency_keys (user_id, key, request_hash)
         VALUES ($1, $2, $3)
         ON CONFLICT (user_id, key) DO NOTHING`,
        [userId, key, requestHash],
      );
      if (inserted.rowCount === 1) return { kind: "claimed" as const };

      const { rows } = await pool.query(
        `SELECT request_hash, state, response_status, response_body
           FROM idempotency_keys WHERE user_id = $1 AND key = $2`,
        [userId, key],
      );
      const row = rows[0];
      return {
        kind: "existing" as const,
        record: {
          requestHash: row.request_hash,
          state: row.state,
          responseStatus: row.response_status,
          responseBody: row.response_body,
        } satisfies IdempotencyRecord,
      };
    },

    async complete(userId: string, key: string, status: number, body: unknown) {
      await pool.query(
        `UPDATE idempotency_keys
            SET state = 'done', response_status = $3, response_body = $4
          WHERE user_id = $1 AND key = $2`,
        [userId, key, status, JSON.stringify(body ?? null)],
      );
    },

    async release(userId: string, key: string) {
      await pool.query("DELETE FROM idempotency_keys WHERE user_id = $1 AND key = $2", [userId, key]);
    },
  };
}

export type IdempotencyStore = ReturnType<typeof createPgIdempotencyStore>;
```

The heart of it is `claim`, and it's the same trick you've now seen twice (the last plate in Data with PostgreSQL 3, the refresh token in Authentication 2). `INSERT ... ON CONFLICT DO NOTHING` either inserts the key, meaning **we** are the first and own it, or does nothing because it's already there. Two retries arriving at the same instant can't both "own" the key: the primary key makes Postgres pick exactly one.

## The TypeScript in this lesson
<!-- bite: 59314bce-f1db-4181-9709-9be8d9c74c15 -->

1. **`{ kind: "claimed" as const }` and `{ kind: "existing" as const, record }`**: A discriminated union again (Structuring an Express App). After `if (claim.kind === "existing")`, TypeScript knows `claim.record` is there.
2. **`satisfies IdempotencyRecord`**: Checks the object fits the type, without changing what TypeScript remembers about it (API Docs with OpenAPI 1).

## Your project so far
<!-- bite: aee90099-e57f-4bf0-b13d-9a109d50b877 -->

```text
mama-put-api/
├── migrations/
│   └── 012_idempotency.sql       ← NEW: idempotency_keys; orders.idempotency_key, unique per customer
└── src/
    └── shared/
        └── idempotency.store.ts  ← NEW: claim (INSERT … ON CONFLICT DO NOTHING), complete, release
```

Only the new files are shown. No route uses the store yet; part 2 writes the middleware.

## Common mistakes
<!-- bite: 8da4e7c4-d123-4cd4-8d74-90d64459c9bb -->

1. **A new key per retry.** Then every retry looks new, and you're back to duplicates. One key per *action*.
2. **Keys that aren't scoped to the user.** One customer could replay another's response. Key on `(user_id, key)`.
3. **Check-then-insert for claiming keys.** Two retries at the same instant both see "no key" and both run. Let the primary key decide.
4. **Keeping keys forever.** The table grows without end. Keep them for a day or so; we add a cleanup job in [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]].

## Check your understanding
<!-- bite: 8471dde3-6b2e-467e-9f7e-ed5603834434 -->

Try each one before you open the answer.

1. <!-- q: mcq id="554cc4ca" -->
   Which of these requests is NOT idempotent by HTTP's rules?

   - [x] POST /orders
   - [ ] GET /menu
   - [ ] PUT /menu/1 with the whole dish
   - [ ] DELETE /menu/1

   <details><summary>Answer</summary>

   Sending POST twice creates two orders. GET, PUT and DELETE have the same effect the second time.

   </details>

2. <!-- q: mcq id="ccd8a3fe" -->
   Ada taps "Place order" once, her app retries three times after timeouts, then she taps "Place order" again for a second meal. How many different idempotency keys should the app send?

   - [x] 2
   - [ ] 1
   - [ ] 4
   - [ ] 5

   <details><summary>Answer</summary>

   One key per *action*: the first tap and its three retries share a key, and the second tap gets a new one.

   </details>

3. <!-- q: open id="1a0ad730" -->
   Why is Ada's key `abc` stored as a different key from Bayo's key `abc`?

   <details><summary>Answer</summary>

   Keys are scoped to the user, stored as `(user_id, key)`. Otherwise one customer could send another's key and be replayed their order, details and all.

   </details>

4. <!-- q: open id="48d66d7c" -->
   Two retries with the same new key arrive at the same instant. Why does the store claim keys with `INSERT … ON CONFLICT DO NOTHING` instead of "look for the key, then insert it"?

   <details><summary>Answer</summary>

   Look-then-insert is a race: both see "no key" and both run the work. With one `INSERT`, the primary key decides: exactly one insert wins the claim, the other gets nothing back and knows it lost.

   </details>

5. <!-- q: gap id="445d87b6" answers="fingerprint" -->
   A hash of the request's method, path and body, stored with the key so we notice a key reused for a different request, is called a request ___.

   <details><summary>Answer</summary>

   A request fingerprint.

   </details>

## Practice
<!-- bite: 58bd4b46-42b3-453c-9bfd-152151074ce4 -->

1. Run `npm run migrate` to apply `012`.
2. In a scratch file, call the store's `claim` twice in a row with the same user and key, then once with a different user and the same key, and print each result.

**Done when** the first claim says `claimed`, the second says `existing` (in progress), and the different user's claim says `claimed` too.

## Before moving on
<!-- bite: 50f6cbd4-28d7-47d5-9429-209c64879db6 -->

We know which requests need help, the client has a key per action, and the store can claim a key exactly once and remember its answer.

But nothing calls the store yet. A retry still makes a second order.

**Next:** [[backend/frameworks/express/04-who-can-do-what/033-idempotency-2|Idempotency 2: Replays, Races and a Database Backstop]]. The middleware that handles all four cases, and a unique constraint that holds even if the stored answer is lost.

## Related
<!-- bite: 44d0240b-0352-4f15-88f4-13312925240a -->

- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]: the idea in any framework
- [[backend/frameworks/express/04-who-can-do-what/031-security-2|Previous: Security 2]]

## About this lesson
<!-- bite: 0535b6b6-b9dc-4a0c-bc26-24c34b5f8387 -->

**Level:** Advanced. Lesson 32, part 1 of 2 on idempotency, in [[backend/frameworks/express/index|Express]]. Covers idempotent and non-idempotent methods, the `Idempotency-Key` header, keys scoped to the user, and a key store claimed atomically with `INSERT … ON CONFLICT DO NOTHING`. Split from the single "Idempotency" lesson on 2026-12-09.

