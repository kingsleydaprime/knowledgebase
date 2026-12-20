---
id: a066caf8-d8f1-482e-8c68-c2ad1f1205a5
---

# Idempotency and Retries 2: Keys on the Server, Jitter on the Client

**An idempotency key lets a client send the same `POST` again after a lost answer and get the first answer back, so retrying can never create a second order.**

## What an idempotency key is
<!-- bite: 8dbd2ede-6da3-4696-894d-6a6c4ac98101 -->

[[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]] set out the problem: when a request times out, the client can't tell whether it happened. For `GET` or `PUT`, sending it again is harmless. For `POST /orders`, it might make a second order and charge the customer twice.

The fix is a key the client makes up once per action, a random id sent as an `Idempotency-Key` header, and sends again with every retry of that action. The server remembers each key and the answer it gave. If the same key comes back, it sends the saved answer and does nothing else.

This lesson builds both halves: the server's key store, and a client that retries safely, without all retrying at once.

## Before you start
<!-- bite: f77e2923-1d31-4c18-9ad3-a1a53aee2cc0 -->

You should have read [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries 1]] and finished [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]].

After this lesson you will be able to:

1. Store idempotency keys so a repeat replays the first answer.
2. Handle the three awkward cases: still running (409), same key with a different body (422), and work that failed.
3. Write a client that retries only what's worth retrying, with full jitter, and honours `Retry-After`.
4. Show end to end that a lost answer, retried, makes one order.

## Where we stopped
<!-- bite: 353177e4-ba94-4ace-95fb-5b94b4c757be -->

`api/` has orders, errors, versions, pages and a rate limiter, and the limiter now tells clients to come back later. When the chops app does come back with a `POST /orders`, nothing stops a duplicate. Today we add `api/idempotency.ts`.

## Think of it like this
<!-- bite: 9174fd4c-8c1d-4050-9ea0-1a00063fbb36 -->

You send your little brother to buy one plate of jollof, and give him a ticket with a number on it. He pays, but drops the plate on the way home. You send him back with the **same ticket**. The seller looks at the number and says "I've served this ticket. Here's your receipt again" and doesn't charge you twice.

If you'd sent him with a new ticket, you'd pay twice. So the ticket must be made once, before the first trip, and reused for every trip after.

**Where the picture stops working.** The seller remembers faces; a server remembers nothing unless you store it. And on a computer, the "second trip" can arrive while the first is still being served, which the seller would see but a server must check for.

## Terms used in idempotency keys
<!-- bite: ef7e4f5c-ff96-4dce-9051-c6376cdc4062 -->

1. **Idempotency key**: This is a random id the client makes for one action and sends with every attempt at that action, in the `Idempotency-Key` header.
2. **Replay**: This is sending the saved answer for a key again, without doing the work again.
3. **Fingerprint**: This is a short hash of the request body, saved with the key, to catch the same key used for a different request.
4. **Retryable status**: This is a status where trying again might work: 408, 429, 500, 502, 503 and 504.
5. **Exponential backoff**: This is waiting longer after each failed attempt: 100 ms, 200 ms, 400 ms, and so on.
6. **Full jitter**: This is waiting a random time between zero and the backoff, so clients that failed together don't retry together.

## The lost answer
<!-- bite: 1005324e-1f23-4e99-a4a1-45fae8bd4c39 -->

This is the case everything here is for:

![A lost answer: the order is made, the 201 never arrives, the app retries with the same Idempotency-Key and gets the same order back](../../images/ba-lost-response.svg)

From the phone's side, attempt 1 failed. From the kitchen's side, order 1 exists. Only the key connects the two.

## What the server does with a key
<!-- bite: 6655961d-f3c7-40e7-82ee-e26a1c791b66 -->

![What the server does with an Idempotency-Key: new keys run the work; a running key gets 409, a finished one replays its answer, and a different body gets 422](../../images/ba-key-states.svg)

## The five cases
<!-- bite: 063c1005-22b8-4d27-afe7-831e3c21b152 -->

1. **A new key**: mark it running, do the work, save the answer under the key.
2. **A finished key, same body**: send the saved answer again. Same status, same order id.
3. **A running key**: the first attempt hasn't finished (the phone gave up waiting, but the server didn't). Answer `409`; the client tries again shortly and gets the replay.
4. **A known key with a different body**: the client has a bug, reusing a key for a new order. Answer `422`, never the old order.
5. **The work failed** (an exception, the database was down): forget the key. Nothing happened, so the next attempt should really run.

Keys are kept for a day, then forgotten. No real retry comes a day later, and keeping every key forever slowly fills the database.

## Step 1: the key store and the retrying client
<!-- bite: 8b7ac9d4-e2e0-44ea-97a6-9fa504dd7dad -->

In `api/`, create `idempotency.ts`:

```ts
import { createHash } from "node:crypto";

export type Reply = { status: number; body: unknown; replayed?: boolean };
type Saved =
  | { state: "running"; fingerprint: string }
  | { state: "done"; fingerprint: string; reply: Reply; savedAt: number };

// The body boiled down to a short hash, so the same key sent with a different order can be caught.
export function fingerprint(body: string): string {
  return createHash("sha256").update(body).digest("hex");
}

const BASE = "https://mamaput.example/problems/";

export class IdempotencyStore {
  private saved = new Map<string, Saved>();
  ttlMs = 24 * 60 * 60 * 1000; // keep a key for a day, then forget it

  // `key` is the client's API key plus its Idempotency-Key, so two apps can't collide.
  async run(key: string, body: string, now: number, work: () => Promise<Reply>): Promise<Reply> {
    const fp = fingerprint(body);
    const seen = this.saved.get(key);
    if (seen?.state === "done" && now - seen.savedAt > this.ttlMs) this.saved.delete(key);
    const old = this.saved.get(key);

    if (old && old.fingerprint !== fp)
      return { status: 422, body: { type: BASE + "key-reused", title: "This key was used for a different request", status: 422 } };
    if (old?.state === "running")
      return { status: 409, body: { type: BASE + "in-progress", title: "The first request with this key is still running", status: 409 } };
    if (old?.state === "done") return { ...old.reply, replayed: true }; // the same answer, and nothing done twice

    this.saved.set(key, { state: "running", fingerprint: fp });
    try {
      const reply = await work();
      this.saved.set(key, { state: "done", fingerprint: fp, reply, savedAt: now });
      return reply;
    } catch (e) {
      this.saved.delete(key); // the work failed and nothing was saved, so a retry may run it again
      throw e;
    }
  }
}

// Client side. Retry only what might work next time; never 400, 404 or 422.
export const RETRYABLE = new Set([408, 429, 500, 502, 503, 504]);

// Full jitter: wait a random time between 0 and the capped exponential delay.
export function backoff(attempt: number, baseMs: number, capMs: number, random: () => number): number {
  return Math.floor(random() * Math.min(capMs, baseMs * 2 ** attempt));
}

type RetryOptions = { attempts: number; baseMs: number; capMs: number; random?: () => number; sleep?: (ms: number) => Promise<void> };

// `send` must reuse the same Idempotency-Key on every attempt, or retrying a POST is not safe.
export async function sendWithRetries(send: () => Promise<Response>, o: RetryOptions): Promise<Response> {
  const random = o.random ?? Math.random;
  const sleep = o.sleep ?? ((ms: number) => new Promise<void>((r) => setTimeout(r, ms)));
  for (let attempt = 0; ; attempt++) {
    const last = attempt + 1 >= o.attempts;
    let res: Response;
    try {
      res = await send();
    } catch (e) { // no answer at all: a timeout or a dropped connection
      if (last) throw e;
      await sleep(backoff(attempt, o.baseMs, o.capMs, random));
      continue;
    }
    if (!RETRYABLE.has(res.status) || last) return res;
    const retryAfter = Number(res.headers.get("retry-after")); // the server knows best
    await sleep(retryAfter > 0 ? retryAfter * 1000 : backoff(attempt, o.baseMs, o.capMs, random));
  }
}
```

## Step 1: what the server half does
<!-- bite: 2fc040c6-9980-48a9-acc2-e223c65ea064 -->

1. **The store key** is the client's API key joined to its `Idempotency-Key` (`chops-app:k9`). Two apps that happen to pick the same key can't see each other's orders.
2. **`fingerprint`** hashes the body. Comparing hashes catches a reused key without storing every body.
3. **The order of the checks matters**: a different body is refused first, then a running key, then a replay. Only a new key reaches `work()`.
4. **Marking "running" before the work** is what makes the 409 possible. Without it, two attempts that arrive together would both see "new key" and both make an order.
5. **On an exception the key is deleted**, so a later attempt runs the work for real. A *reply* with an error status (say a 422 for a bad order) is saved like any other: the same request will always get the same answer.

## Step 1: what the client half does
<!-- bite: ed7a57a5-7fed-4cf5-baa5-68be94e79d94 -->

1. **`RETRYABLE`** lists the statuses worth trying again. A 422 will be a 422 however often you send it.
2. **`backoff`** doubles the window each attempt (100, 200, 400 ms ...) up to a cap, and waits a random time inside it.
3. **`Retry-After` wins**: if the server said "wait 3 seconds" (Rate Limiting 2's 429), the client waits 3 seconds.
4. **A thrown error** (no answer at all) is retried too. That's only safe because `send` reuses the same key.
5. **`random` and `sleep` can be passed in**, so the tests can use a fixed random number and record the waits instead of really sleeping.

## Why full jitter
<!-- bite: fd2bae09-9aaf-4a84-9e21-57cdfcc42cfe -->

![Full jitter: before each retry, wait a random time between 0 and the window, which doubles each attempt (100, 200, 400 ms ...) up to a cap of 2 seconds](../../images/ba-jitter-windows.svg)

## A thousand clients at once
<!-- bite: 33338ce2-1d32-43fe-955c-c2f24efcd38b -->

Doubling alone isn't enough. When the kitchen service is down for a minute, a thousand phones fail at the same moment. If they all wait exactly 1 second, they all come back at the same moment, and knock it over again:

![Retries from 1,000 clients in the second after an outage ends: with a fixed 1 s wait all 1,000 arrive at once; with full jitter about 100 arrive in each tenth of a second](../../images/ba-retry-storm.svg)

Waiting a random time spreads them out. "Full" jitter (random between 0 and the window) spreads them most; adding a small random amount to a fixed wait still leaves a spike.

## Step 2: use the key store in orders.ts
<!-- bite: 92492330-f4bc-415b-b25d-b4054d1475b1 -->

`POST /v2/orders` now needs an `Idempotency-Key`, and runs the creation inside the store:

```ts
const idemKey = req.headers["idempotency-key"];
if (typeof idemKey !== "string" || idemKey.length < 16) return sendProblem(res, problems.missingKey());
const text = await readText(req);
const reply = await idempotency.run(`${who}:${idemKey}`, text, Date.now(), () => createOrder(text));
res.writeHead(reply.status, { "Content-Type": "application/json", ...(reply.replayed ? { "Idempotent-Replayed": "true" } : {}) })
  .end(JSON.stringify(reply.body));
```

`createOrder` is the body of the old `POST` branch: validate, make the order, return `{ status: 201, body: toV2(order) }`. Add `missingKey` to `problem.ts`: status 400, `type` ending `missing-idempotency-key`. `Idempotent-Replayed` isn't a standard (Stripe sends it), but it helps debugging: you can see in the logs which answers were replays.

**Done when** two `curl -X POST` calls with the same `Idempotency-Key` and body return the same order id and only one order exists, and the same key with a different dish returns 422.

## Step 3: lose an answer on purpose
<!-- bite: a6fc5f61-8437-4d44-a65c-616fbf1ba8d8 -->

The lab's last test does the scenario from the first picture: `send` runs the store, then throws "timeout" on the first attempt as if the answer was lost. `sendWithRetries` tries again with the same key.

**Predict** before you run it: what status and order id does the retry get, and how many orders exist?

<details><summary>What the lab shows</summary>

201, order 1, and one order in the kitchen. Change the test so each attempt makes a **new** key, and you get order 2: two plates of jollof for one tap.

</details>

**Done when** the lab passes, and you've seen the new-key version make two orders.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py idempotency-and-retries-2/typescript` runs the tests and checks this page still shows the same code.

## In a real database
<!-- bite: 6b4a2371-65f4-4f33-a8b0-331baa6e2a43 -->

The in-memory store shows the logic. In Postgres the key, the order and the saved answer must commit **together**:

```sql
BEGIN;
INSERT INTO idempotency_keys (client, key, fingerprint, state) VALUES ($1, $2, $3, 'running')
  ON CONFLICT (client, key) DO NOTHING;     -- 0 rows inserted: someone has this key, so look it up instead
INSERT INTO orders (...) VALUES (...) RETURNING id;
UPDATE idempotency_keys SET state = 'done', status = 201, body = $4 WHERE client = $1 AND key = $2;
COMMIT;
```

## Why one transaction
<!-- bite: b25b6020-ae4c-4823-8442-9bbcc3220353 -->

If the order commits but the key doesn't (two separate transactions, and a crash between them), the retry makes a second order and the whole thing does nothing. The unique `(client, key)` plays the part of "mark running": two attempts at once can't both insert it. A nightly job deletes keys older than a day.

When the work calls another service, like a payment provider, you can't put it in your transaction. Make their side safe too: Stripe accepts an `Idempotency-Key` of its own, and Paystack refuses a second transaction with the same `reference`, so derive that value from your key and send the same one on every retry.

## Check your understanding
<!-- bite: 5d6c242e-f6bc-4100-891e-b80275b078e4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7e2b5a90" -->
   The chops app makes a new random `Idempotency-Key` on every attempt, including retries. What happens when an answer is lost and the app retries?

   - [ ] the server replays the first answer
   - [x] the server sees a new key and makes a second order
   - [ ] the server answers 409
   - [ ] the server answers 422

   <details><summary>Answer</summary>

   A second order. The key only works if it's made once per action and reused for every retry of that action.

   </details>

2. <!-- q: mcq id="2c86f4d1" -->
   A retry arrives with the same key and body while the first attempt is still running on the server. What should it get?

   - [ ] a second order
   - [ ] 422 key-reused
   - [x] 409 in-progress
   - [ ] 201 with an empty body

   <details><summary>Answer</summary>

   409. The first attempt hasn't saved an answer yet, so there's nothing to replay, and running the work again would make a duplicate. The client waits and retries, and then gets the replay.

   </details>

3. <!-- q: exact id="d05a8e3f" answer="400" -->
   With full jitter, base 100 ms and a cap of 2,000 ms, `random()` returns 0.5 before the fourth retry (attempt 3). How many milliseconds does the client wait?

   <details><summary>Answer</summary>

   400: the window is min(2000, 100 × 2³) = 800 ms, and half of it is 400.

   </details>

4. <!-- q: mcq id="b1f97c3e" -->
   Which answer should the retrying client **not** retry?

   - [ ] 503 Service Unavailable
   - [ ] 429 Too Many Requests
   - [x] 422 Unprocessable Content
   - [ ] no answer at all (a timeout), on a request with an idempotency key

   <details><summary>Answer</summary>

   422. The order itself is wrong, so sending it again gets the same 422. The others might work next time.

   </details>

5. <!-- q: open id="9f3c60b2" -->
   A teammate saves the idempotency key in Redis and the order in Postgres. What can go wrong, and how would you fix it?

   <details><summary>Answer</summary>

   The two writes aren't one transaction. If the order commits and the server crashes before Redis is updated (or the other way round), a retry sees no finished key and makes a second order, or sees "done" for an order that doesn't exist. Keep the key in the same Postgres database and write it in the same transaction as the order, with a unique constraint on (client, key).

   </details>

## Before moving on
<!-- bite: b0ad7608-4708-4d94-a024-73bbfa86edf3 -->

That's the whole of API Engineering: resources and errors, versions, pages, limits, and safe retries, all in one small `api/` folder with nothing but Node's built-in modules. Every framework subject builds the same things into the full Mama Put API. Next, [[backend/04-structuring-a-backend/index|Structuring a Backend]] is about where all this code should live once it outgrows one file.

## Related
<!-- bite: c24b91c8-6e44-442f-949f-19947c8509dd -->

- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-2|Express: idempotency]] · [[backend/frameworks/net-http/04-who-can-do-what/032-idempotency-1|net/http: idempotency]] · [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|Axum: idempotency]]: the same keys on the full Mama Put API, in Postgres.
- [[databases/23-transactions-and-acid-1/index|Transactions and ACID]]: why the key and the order must commit together.
- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5]]: jitter again, for reconnecting WebSockets.

## About this lesson
<!-- bite: c4a88342-d250-48b9-a93f-9f2b8382dd99 -->

- **Level:** intermediate. Part 2 of 2 on idempotency and retries, and the last lesson of backend section 03.
- **Checked:** the lab replays the same answer for a repeated key with one order made, answers 409 to a duplicate that arrives while the first is running, 422 to a reused key with a different body, frees a key whose work threw, forgets keys after a day, computes full-jitter waits of 50, 100, 200, 400, 800 and 1,000 ms for `random()` = 0.5, retries 503, honours `Retry-After: 3`, never retries 422, and makes one order from a lost answer retried with the same key; `scripts/diagrams/backend_api.py` asserts the jitter windows and spreads 1,000 seeded retries to at most 129 per 100 ms. The `Idempotency-Key` header is an IETF draft, not yet an RFC; Stripe's API uses it. The SQL is not run by the lab.
