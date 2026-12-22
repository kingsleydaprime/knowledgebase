---
id: 11f7bfe7-74ce-4286-af2f-0831bd55e1aa
---

# Idempotency 2: Replays, Races and a Database Backstop

**The idempotency middleware sits in front of `POST /orders` and decides, for every request with a key, between doing the work and answering from memory, using the key's state and the request's fingerprint.**

## Before you start
<!-- bite: 68454c7a-c3b2-4ff2-87c7-432d62d84f7f -->

You should have the `idempotency_keys` table and `idempotency.store.ts` from [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency 1]].

After this lesson you will be able to:

1. Build idempotency middleware that replays a finished key, answers a retry that arrives *while* the first is running, and refuses a key reused for a different request.
2. Release keys on 5xx, so a brief failure can be retried.
3. Back it up with a database constraint, so duplicates are impossible even if the stored answer is lost.

## What the middleware decides
<!-- bite: 620203c2-e650-4646-9d23-7ec134d056c7 -->

The store can claim a key and remember an answer. So what should a retry get when the first request finished, when it's still running, or when the body changed, and what if the server crashes before the answer is saved?

This is part 2 of 2. We write the middleware, add the database backstop, try every case with `curl`, and finish with the client's half of the deal.

## Where we stopped
<!-- bite: 577e7599-e5a3-4d0d-917e-45499a06e0da -->

Part 1 built the store. `POST /orders` doesn't use it yet, so Ada's retry from the tunnel still makes a second order.

## Seeing the four cases
<!-- bite: 4c645a0c-eb14-49a6-a39d-db96d233b7c9 -->

Every request with a key ends in exactly one of these four places.

![The four cases for an Idempotency-Key: a new key is claimed and the work runs; a finished key with the same fingerprint replays the stored answer; a key still in progress gets 409 request-in-progress with Retry-After 2; a key reused with a different body gets 422 idempotency-key-reused](../../../images/ex-idempotency-cases.svg)

## Step 1: the middleware
<!-- bite: 5daac55d-f348-4e36-992b-8d2cc357e8f8 -->

`src/shared/idempotent.ts`:

```ts
import { createHash } from "node:crypto";
import type { Request, Response, NextFunction } from "express";
import { AppError, conflict } from "./errors.ts";
import type { IdempotencyStore } from "./idempotency.store.ts";

const KEY_PATTERN = /^[A-Za-z0-9_-]{8,128}$/;

function stableJson(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(stableJson).join(",")}]`;
  if (value && typeof value === "object") {
    const entries = Object.entries(value).sort(([a], [b]) => (a < b ? -1 : 1));
    return `{${entries.map(([k, v]) => `${JSON.stringify(k)}:${stableJson(v)}`).join(",")}}`;
  }
  return JSON.stringify(value ?? null);
}

function fingerprint(req: Request) {
  return createHash("sha256")
    .update(`${req.method} ${req.baseUrl}${req.path}\n${stableJson(req.body)}`)
    .digest("hex");
}

export function createIdempotent(store: IdempotencyStore) {
  return async function idempotent(req: Request, res: Response, next: NextFunction) {
    const key = req.get("Idempotency-Key");
    if (!key) {
      throw new AppError("invalid", "idempotency-key-required",
        "Send an Idempotency-Key header: a new random value for each action, the same value on every retry.");
    }
    if (!KEY_PATTERN.test(key)) {
      throw new AppError("invalid", "bad-idempotency-key", "Idempotency-Key must be 8 to 128 letters, digits, '-' or '_'.");
    }

    const userId = req.user!.id;
    const requestHash = fingerprint(req);
    const claim = await store.claim(userId, key, requestHash);

    if (claim.kind === "existing") {
      const record = claim.record;
      if (record.requestHash !== requestHash) {
        throw new AppError("rule_broken", "idempotency-key-reused",
          "This Idempotency-Key was already used for a different request. Use a new key for a new action.");
      }
      if (record.state === "in_progress") {
        res.set("Retry-After", "2");
        throw conflict("request-in-progress", "The same request is still being processed. Try again in a moment.");
      }
      res.set("Idempotent-Replayed", "true");
      res.status(record.responseStatus!).json(record.responseBody);
      return;
    }

    // We own this key. Remember what we answer, then store it when the answer has gone out.
    res.locals.idempotencyKey = key;
    let body: unknown;
    const send = res.json.bind(res);
    res.json = (value: unknown) => {
      body = value;
      return send(value);
    };

    res.on("finish", () => {
      const saved =
        res.statusCode >= 500
          ? store.release(userId, key)
          : store.complete(userId, key, res.statusCode, body);
      saved.catch((err) => console.error({ event: "idempotency-store-failed", key, err }));
    });

    next();
  };
}
```

Walk through it:

1. **The key is checked like any input**: required, and a sensible shape. A UUID fits.
2. **The fingerprint** is a hash of the method, the path and the body. `stableJson` writes the body with its keys sorted, so `{"dishId":"1","quantity":2}` and `{"quantity":2,"dishId":"1"}`, which mean the same thing, give the same fingerprint.
3. **`claim`** decides which of the four cases we're in.
4. **Replays** send the stored status and body, plus an `Idempotent-Replayed: true` header so the client (and you, when debugging) can see it was a replay.
5. **When we own the key**, we wrap `res.json` so we can *see* what the route sends, without changing the route at all. When the response has finished going out (`finish`, from Middleware's logger), we store it.
6. **5xx answers release the key** instead of storing it. A 500 means *we* failed, maybe for a moment; the client should be able to retry and have it actually work. A 4xx (say, `dish-unavailable`) is stored and replayed: retrying won't make the pot fuller.

And the route only gains one word:

```ts
router.post("/", requireUser, idempotent, async (req, res) => {
  const input = validate(PlaceOrderSchema, req.body, "body");
  const order = await ordersService.place(req.user!, input.dishId, input.quantity, res.locals.idempotencyKey);
  res.status(201).location(`${req.baseUrl}/${order.id}`).json({ data: order });
});
```

`requireUser` comes first, because keys belong to users.

## Step 2: the second layer, in the database
<!-- bite: ac1f8995-275c-4590-8997-f00b52a7a861 -->

The middleware stores the answer *after* it has been sent. What if the server crashes in the gap: the order is committed, but `complete` never runs? The key stays `in_progress` forever, and in a day, when the key is cleaned up, a retry would place the order again.

That's what the unique index on `orders` is for. The key also travels into the order itself:

```ts
// orders.pg-repository.ts, inside placeTakingPortions
const { rows } = await tx.query<OrderRow>(
  `INSERT INTO orders (dish_id, quantity, total_naira, customer_id, idempotency_key)
   VALUES ($1, $2, $3, $4, $5)
   ON CONFLICT (customer_id, idempotency_key) WHERE idempotency_key IS NOT NULL DO NOTHING
   RETURNING *`,
  [dishId, quantity, total, customerId, idempotencyKey ?? null],
);
if (rows.length === 0) {
  // Same customer, same key: this order already exists. Undo the portions we just took.
  throw new DuplicateOrder();
}
```

Because the insert is inside the transaction from Data with PostgreSQL 3, throwing **rolls back** the portions we took a moment ago. Then the repository looks up the existing order by `(customer_id, idempotency_key)` and returns it. Whatever happened to the middleware's record, the customer gets one order and pays for one plate.

That's the pattern for anything involving money: **the key lives in the same transaction as the effect it protects.** The table of answers makes retries smooth; the constraint makes duplicates impossible.

## Trying it
<!-- bite: 04b45ca4-e703-4ae9-962e-a1df78bde437 -->

```bash
KEY=$(node -e "console.log(crypto.randomUUID())")

curl -si -X POST http://localhost:3000/v2/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dishId":"1","quantity":2}' | head -1
# HTTP/1.1 201 Created

# The "retry": exactly the same request, same key
curl -si -X POST http://localhost:3000/v2/orders \
  -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: $KEY" \
  -H "Content-Type: application/json" -d '{"dishId":"1","quantity":2}' | grep -E "HTTP|Replayed|\"id\""
```

Predict before you run the second one: what status, which order id, and how many portions are left? It answers `201` again, with `Idempotent-Replayed: true` and **the same order id**, and the portions only went down once.

Then:

1. Same key, `"quantity":5`. Predict: 422 `idempotency-key-reused`.
2. No key at all. Predict: 400 `idempotency-key-required`.
3. Two copies of the first request with a **new** key, sent at the same moment (`&`). Predict: one 201, and the other either a 409 `request-in-progress` or a replayed 201. Never two orders.

## What the client must do
<!-- bite: 3e7bafac-1f07-46e2-8e1e-549e7a4400d2 -->

Idempotency is a promise between both sides. The phone app's half:

1. **Make a new key when the customer acts**, not per request. One tap of "Place order" is one key.
2. **Reuse that key on every retry** of that action, even after an app restart if it can (save it with the unsent order).
3. **Retry with growing gaps**: wait 1 second, then 2, then 4, with a little randomness, so a struggling server isn't hammered by every phone at once. [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]] builds exactly this for our own services.
4. **On 409 `request-in-progress`**, wait `Retry-After` seconds and try again.

## The TypeScript in this lesson
<!-- bite: ab80b506-f9a9-4da1-834f-b9699ee10c09 -->

1. **`function stableJson(value: unknown): string`** calling itself: a **recursive** function. For an object, it writes each value by calling `stableJson` on it, so nested objects get sorted too.
2. **`Array.isArray(value)`**: The safe way to ask "is this an array?". `typeof []` is `"object"`, so `typeof` alone can't tell.
3. **`.sort(([a], [b]) => (a < b ? -1 : 1))`**: Sort the `[key, value]` pairs by key. The function returns a negative number if `a` comes first. `([a], [b])` destructures each pair to just its key.
4. **`const send = res.json.bind(res)`**: Saves the original `res.json`, fixed to `res`, so our replacement can still call it. Without `.bind(res)`, calling it later would lose track of which response it belongs to.

## The TypeScript in this lesson, continued
<!-- bite: 59682159-29d2-4d98-944c-4f27a9752a33 -->

The rest of the TypeScript this lesson used.

5. **`res.json = (value: unknown) => { ...; return send(value); }`**: Replacing a method on one object, for one request only. The route doesn't know; it just calls `res.json` as always. This pattern is sometimes called **wrapping** or **monkey-patching**; use it sparingly, and keep it in one well-named place like this.
6. **`saved.catch((err) => ...)`**: `finish` handlers can't be `async` in a useful way, so we start the save and attach a `catch`, so a failure is logged instead of crashing the process as an unhandled rejection.
7. **`record.responseStatus!`**: Safe here, because a `done` record always has a status.
8. **`class DuplicateOrder extends Error {}`**: An error class with no body, used only so the repository can recognise its own signal with `instanceof` and turn it into "find the existing order".

## Your project so far
<!-- bite: a3bc9d8f-ff06-4eb1-92f0-a19719bd50cf -->

```text
mama-put-api/
├── .env · .env.example · .gitignore · package.json · tsconfig.json
├── migrations/
│   ├── 001 … 011
│   └── 012_idempotency.sql       ← NEW: idempotency_keys; orders.idempotency_key, unique per customer
├── uploads/photos/
├── openapi/      v1.json · v2.json (Idempotency-Key header on POST /orders; 409 and 422 documented)
└── src/
    ├── server.ts                 ← builds the idempotency store and middleware
    ├── app.ts · api.ts · types/express.d.ts
    ├── auth/ · admin/ · docs/ · db/ · menu/
    ├── orders/
    │   ├── orders.routes.ts      ← POST / uses requireUser, then idempotent
    │   ├── orders.service.ts     ← place() passes the key through
    │   └── orders.pg-repository.ts ← key stored with the order; a duplicate rolls back and returns the original
    └── shared/
        ├── idempotency.store.ts  ← NEW: claim (INSERT … ON CONFLICT DO NOTHING), complete, release
        ├── idempotent.ts         ← NEW: the middleware: four cases, fingerprint, replay
        └── rate-limits.ts · cursor.ts · pick.ts · errors.ts · request-id.ts · validate.ts
            log-requests.ts · not-found.ts · error-handler.ts
```

## Common mistakes
<!-- bite: fe26107c-cde3-41ca-82be-f7c86225f0bc -->

1. **Ignoring a changed body.** Same key, different body is a client bug. Refuse it with 422; don't guess.
2. **Storing 5xx answers.** Then a brief failure is "remembered" and every retry fails too. Release the key on 5xx.
3. **Only the middleware, for money.** The stored answer can be lost in a crash. Put the key in the same transaction as the effect, with a unique constraint.

## Check your understanding
<!-- bite: 48c4a49f-7b3e-4d30-b810-fd97ad3f7d38 -->

Try each one before you open the answer.

1. <!-- q: open id="c59ad6a9" -->
   Why does the server answer a retry with `201` and the *same* order id, instead of `409 "already exists"`?

   <details><summary>Answer</summary>

   So the client ends up exactly where it would have been if the first answer had arrived. Its "order placed" code just works. A 409 would force every client to write special code for something normal.

   </details>

2. <!-- q: mcq id="0c0d7851" -->
   Ada's first request is still taking portions when her retry arrives with the same key. What does the retry get?

   - [x] 409 request-in-progress with Retry-After: 2
   - [ ] It waits until the first finishes, then gets the 201
   - [ ] A second order
   - [ ] 422 idempotency-key-reused

   <details><summary>Answer</summary>

   Holding the retry open could tie up a connection or wait forever if the first one hung. A quick, clear "try again shortly" is simpler and safer.

   </details>

3. <!-- q: open id="b88638c4" -->
   Why are 4xx answers stored and replayed, but 5xx answers released?

   <details><summary>Answer</summary>

   A 4xx is about the request itself (bad input, a finished dish), so the same request will get the same answer: storing it is right. A 5xx is our failure, often temporary, so the client must be allowed to retry and succeed.

   </details>

4. <!-- q: open id="ffde3f95" -->
   The server crashes right after committing Ada's order, before the store's `complete` runs. A day later, after cleanup removed the key, her app retries with the same key. What stops a second order?

   <details><summary>Answer</summary>

   The unique index on `orders (customer_id, idempotency_key)`. The insert finds the existing order, the transaction rolls back the portions it just took, and the repository returns the original order.

   </details>

5. <!-- q: exact id="362ed8af" answer="1" accept="one" -->
   20 requests with the same new key arrive at the same moment, each for 1 plate. How many orders are created?

   <details><summary>Answer</summary>

   1. Exactly one request wins the claim and runs; the others get 409 while it runs, or the replay once it's done.

   </details>

## Practice
<!-- bite: c3b4f61c-89f2-4ecf-8ef1-f8c82f9c6587 -->

1. Make `POST /orders/:id/cancel` (from Authorization 2) idempotent with the same middleware. Cancelling an already-cancelled order with a *new* key should still give `409 already-cancelled`, not a second refund of portions.
2. Make the key optional for staff-only routes but required for `POST /orders`, by giving `createIdempotent` an option `{ required: boolean }`.
3. Write a SQL query (save it as `scripts/stale-idempotency-keys.sql`) that lists keys stuck `in_progress` for more than 10 minutes. These are what Step 6 protects against; it's worth being able to see them.

**Done when** a replayed order has `Idempotent-Replayed: true` and the same id; 20 parallel requests with one key create exactly one order; a changed body with the same key gets 422; and cancelling twice gives back the portions only once.

## Before moving on
<!-- bite: 16fbfc99-cf4d-440d-a19a-fa2417e319b5 -->

Mama Put API can now be retried safely. Same key, same answer, one order, whether the retry comes from a tunnel, a proxy or a double tap, and a database constraint backs it up.

We've built a lot now: fifteen lessons of rules, checks and edge cases. And every time, we checked it by hand with `curl`. Change one thing in the auth service tomorrow, and you'd have to run all of those `curl`s again to know nothing broke. Nobody does that. So we write it all down as tests that run in seconds.

**Next:** [[backend/frameworks/express/04-who-can-do-what/034-testing-1|Testing 1]]. Which kinds of test to write, Node's built-in runner, unit tests for the rules, and HTTP tests through the whole app without a port.

## Related
<!-- bite: 4e9f3295-a6a6-4ad0-b66f-a222f0c26da6 -->

- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Previous: Idempotency 1]]
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]] — the idea in any framework
- [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL]] — the transaction this builds on

## About this lesson
<!-- bite: e259448c-3a21-4baa-8c06-224f07b86125 -->

**Level:** Advanced. Lesson 33, part 2 of 2 on idempotency, in [[backend/frameworks/express/index|Express]]. Covers request fingerprints with stable JSON, the four cases (new, done, in progress, reused for a different request), replay with `Idempotent-Replayed`, releasing keys on 5xx, wrapping `res.json`, a unique constraint in the same transaction as the order, and the client's half of the contract. Split from the single "Idempotency" lesson on 2026-12-09.
