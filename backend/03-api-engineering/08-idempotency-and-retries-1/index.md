---
id: 86d20fee-2e4b-49fe-bb5f-8d35f5475be6
---

# Idempotency and Retries 1: When You Can't Tell If It Happened

**A request that times out may or may not have happened, so safe systems make repeating a request harmless (idempotency), retry only what's worth retrying, and stop calling a service that's down.**

## What idempotency and retries are
<!-- bite: 52a9f134-d13b-483b-b8e7-501f9a06dde5 -->

Idempotency means doing something twice has the same effect as doing it once. A retry is simply trying a failed request again.

They belong together because of one awkward fact about networks: **a timeout doesn't tell you whether the request happened.** If the chops app sends `POST /orders` and hears nothing back, the order might not exist, or it might exist and only the answer was lost. Retrying is the right thing in the first case and makes a second order in the second. Since the app can't tell which, the request has to be safe to send twice.

This lesson covers the whole picture: which requests are safe to repeat, how idempotency keys make the others safe, which failures to retry and how, why retries at every layer multiply, and the circuit breaker that stops calling a service that's down. [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]] builds the keys and the retrying client.

## Before you start
<!-- bite: 37f1c385-0614-4a18-a4cc-8b7271d7c177 -->

You should have finished [[backend/03-api-engineering/07-rate-limiting-2/index|Rate Limiting 2]], and remember safe and idempotent methods from [[backend/03-api-engineering/01-rest-resources-1/index|REST Resources 1]].

After this lesson you will be able to:

1. Name the three outcomes of any call to another computer, and why the third needs designing for.
2. Make an operation idempotent by setting values instead of adding to them.
3. Describe how idempotency keys work, and the three details that decide whether they do.
4. Say which failures to retry, and why retrying at every layer is dangerous.
5. Build a circuit breaker that fails fast while a service is down.

## Where we stopped
<!-- bite: ff71c3e1-abd1-4862-a607-a370ef948e9d -->

`api/` limits each client, and Rate Limiting 2's 429 tells them to come back later. Now Mama Put's orders service calls the kitchen service for every order, and the kitchen service sometimes falls over. Today we add `api/breaker.ts`, so the orders service stops waiting on a kitchen that isn't answering.

## Think of it like this
<!-- bite: d0e2de85-ca75-434b-9303-91abc5fdb427 -->

You send your little brother to buy suya and he doesn't come back for an hour. Did he buy it and get lost on the way home, or never reach the shop? If you send your sister to buy suya too, you might end up with two lots.

So you give him a note with a number on it: "order number 41". If you send your sister with the **same** note, the seller says "I've done number 41 already" and hands over the receipt. And if the shop has been shut all week, you stop sending anyone for a while, then send just one to check if it's open.

**Where the picture stops working.** The seller remembers notes; a server only remembers what it stores, and must store the note with the sale in one go, or it might remember one without the other.

## Terms used in idempotency and retries
<!-- bite: 5dacdc71-7998-4794-a85b-5d26aa95c455 -->

1. **Idempotent**: This describes an operation where doing it twice has the same effect as doing it once.
2. **Idempotency key**: This is a random id the client makes once per action and sends with every attempt at it, so the server can recognise a repeat.
3. **Retry**: This is sending a failed request again.
4. **Exponential backoff**: This is waiting longer after each failure: 1 second, then 2, then 4.
5. **Jitter**: This is a random part added to the wait, so clients that failed together don't retry together.
6. **Retry storm**: This is a crowd of clients retrying at the same moment and knocking a recovering service over again.
7. **Circuit breaker**: This is a wrapper around calls to another service that stops calling it for a while after repeated failures.

## Three outcomes, not two
<!-- bite: 424bb1f0-0295-49a6-9792-c6621e47b6b6 -->

Every call to another computer ends one of three ways:

![Three ways a POST can go wrong: lost on the way there (nothing happened), done but the answer lost (it happened), or a 500 (you know it failed)](../../images/ba-three-outcomes.svg)

The first two look exactly the same to the phone: a timeout. That's the third outcome, **unknown**, and it's not rare: a phone going into a tunnel, a server restarting mid-request, a load balancer cutting a slow connection. Code that treats a timeout as "it failed" makes duplicates; code that treats it as "it worked" loses orders.

## Making operations safe to repeat
<!-- bite: e9706938-383b-4df6-8eb2-53039c1168dc -->

Some operations are already safe to repeat:

![Which HTTP methods are safe (change nothing) and idempotent (sending twice has the same effect as once)](../../images/ba-method-promises.svg)

## Two rules that make more operations safe
<!-- bite: 1ed1237f-e19a-44ac-8444-0a8c4e333771 -->

1. **Set values; don't add to them.** `PATCH /orders/7 {"status": "paid"}` sent twice leaves the order paid. `{"balanceChange": +500}` sent twice adds ₦1,000. Prefer "set the balance to 2,500" or, better, record each payment as its own row with its own id.
2. **Make `PUT` and `DELETE` really idempotent**, as HTTP promises. A second `DELETE /menu/150` should answer the same way every time (204, or 404, but pick one), never fail with a 500 because the row is gone.

That leaves the operations that create something new: `POST /orders`, "send the receipt SMS", "charge the card". For those, the client has to label the action.

## Idempotency keys
<!-- bite: b2f64103-4c75-4a7e-bbac-e6606605155f -->

The client makes up a random key once per action, and sends it with every attempt:

```http
POST /orders
Idempotency-Key: 8f14e45f-ea6a-4d1f-9f2a-9b1c3d4e5f60
```

The server stores each key with the answer it gave. A key it has finished with gets the saved answer again, without doing the work again; a key still being worked on gets `409`; a new key runs the work. Three details decide whether it works:

1. **The client makes the key once per action** and reuses it on every retry. A new key per attempt does nothing at all.
2. **The key and the work are saved in the same database transaction.** If the order is saved and the key isn't, a retry makes a second order.
3. **Keys expire**, usually after a day. Storing them forever slowly fills the database.

[[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]] builds this, with the awkward cases (a key reused for a different order, work that crashed half-way).

## What to retry
<!-- bite: 3684784b-48e2-4f00-9cd5-e42a6981bb88 -->

Retry only when trying again might give a different answer:

1. **Retry:** 408, 429 (wait as long as `Retry-After` says), 500, 502, 503, 504, a refused or dropped connection.
2. **Retry only if the request is idempotent or has a key:** a timeout, because it may have happened.
3. **Never retry:** 400, 401, 403, 404, 422. The same request gets the same answer.
4. **Usually not:** 409. Something about the order's state needs sorting out first.

And retry carefully: a few attempts at most, waiting longer each time (**exponential backoff**: about 1, 2, then 4 seconds), with a **random part (jitter)** so a thousand phones that failed together don't all come back in the same instant. Without jitter, a 30-second outage can turn into a 20-minute one, as every recovery attempt is knocked over by the crowd.

## Retries multiply
<!-- bite: d4f6b9bb-990c-4685-ac89-ec31cfec613e -->

Every layer that retries multiplies the calls below it:

![Retries at every layer multiply: 3 tries at the gateway, the orders service and the kitchen service turn one request into 27 database queries](../../images/ba-amplification.svg)

When the database is struggling, it now gets 27 times its usual load, at exactly the moment it can least take it. **Retry at one layer only**, usually the outermost one (the phone app or the gateway), and write down in the design which layer owns retries. The layers below fail fast and report the error upwards.

## Circuit breakers: stop calling a service that's down
<!-- bite: bb258eda-9a62-4d48-8aa4-133da98a5cb2 -->

When the kitchen service is down, every call to it waits for a timeout, say 5 seconds. A hundred orders a second, each holding a connection for 5 seconds, and the orders service runs out of connections and goes down too. A slow service is worse than a dead one: a dead one fails fast.

A circuit breaker watches the calls. After a few failures in a row it **opens**: calls fail immediately, with no network trip, so the orders service stays up and can answer "the kitchen is busy, try again in a minute". After a cooldown it lets **one** test call through. If that works, it closes again; if not, it stays open for another cooldown.

![Circuit breaker states: closed until 3 failures in a row, then open (fail fast) for a cooldown, then half-open for one test call that closes or reopens it](../../images/ba-breaker-states.svg)

## Step 1: the circuit breaker
<!-- bite: 952d7a4a-bc69-4f7b-a5ec-b6862d0cbd06 -->

In `api/`, create `breaker.ts`:

```ts
// A circuit breaker wraps every call to one other service, such as the kitchen service.
export type BreakerState = "closed" | "open" | "half-open";

export class BreakerOpenError extends Error {
  constructor() {
    super("circuit open: not calling the service");
  }
}

export class CircuitBreaker {
  state: BreakerState = "closed";
  private failures = 0; // failures in a row
  private openedAt = 0;
  private failureLimit: number;
  private cooldownMs: number;
  private now: () => number;

  constructor(o: { failureLimit: number; cooldownMs: number; now?: () => number }) {
    this.failureLimit = o.failureLimit;
    this.cooldownMs = o.cooldownMs;
    this.now = o.now ?? Date.now;
  }

  async call<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state === "open") {
      if (this.now() - this.openedAt < this.cooldownMs) throw new BreakerOpenError(); // fail fast, no network
      this.state = "half-open"; // cooldown over: let this one call through as a test
    } else if (this.state === "half-open") {
      throw new BreakerOpenError(); // a test call is already out; don't pile on
    }
    try {
      const result = await fn();
      this.state = "closed";
      this.failures = 0;
      return result;
    } catch (e) {
      this.failures++;
      if (this.state === "half-open" || this.failures >= this.failureLimit) {
        this.state = "open";
        this.openedAt = this.now();
      }
      throw e;
    }
  }
}

// Retries at every layer multiply: 3 tries at each of 3 layers is 27 calls to the bottom one.
export function callsReachingBottom(triesPerLayer: number, layers: number): number {
  return triesPerLayer ** layers;
}
```

## Step 1: what each piece does
<!-- bite: 253bd146-f1a3-4432-a4ad-d798820830b4 -->

1. **Closed**, every call goes through. Each failure adds one to `failures`; any success sets it back to 0, so only failures *in a row* count.
2. **At `failureLimit` failures** it opens and remembers when.
3. **Open**, `call` throws `BreakerOpenError` straight away. `fn` is never called, so nothing touches the network.
4. **When the cooldown is over**, the next call switches to half-open and goes through as the test. Any other call while the test is out fails fast.
5. **The test call decides**: success closes it, failure opens it for a full cooldown again.
6. **`now` can be passed in**, so the tests move the clock by hand instead of waiting 10 seconds.

## Step 2: wrap the kitchen call, and predict
<!-- bite: b82e03e3-6530-4e08-8cce-2c20a0344446 -->

In `orders.ts`, make one breaker for the kitchen service and send every call through it:

```ts
const kitchen = new CircuitBreaker({ failureLimit: 3, cooldownMs: 10_000 });
// ...when an order is paid:
try {
  await kitchen.call(() => fetch("http://kitchen.internal/tickets", { method: "POST", body, signal: AbortSignal.timeout(2000) }));
} catch (e) {
  if (e instanceof BreakerOpenError) return sendProblem(res, problems.kitchenBusy()); // 503, Retry-After: 10
  throw e;
}
```

Add `kitchenBusy` to `problem.ts`: status 503 with `Retry-After: 10`. The 2-second timeout matters as much as the breaker: without it, a slow kitchen holds each call for as long as the network allows.

## Step 2: predict what the breaker does
<!-- bite: b0a7a78f-0531-486b-a011-e65759606159 -->

**Predict:** the kitchen goes down, and orders keep coming. What do the first three see, and the fourth? What happens 10 seconds later if it's back, and if it's still down?

<details><summary>What the lab shows</summary>

The first three wait for their timeout and fail. The fourth fails at once with `BreakerOpenError`, and the kitchen service isn't called. After 10 seconds, one call goes through: if it works the breaker closes and normal service resumes; if not, it opens for another 10 seconds. While that test call is out, other calls still fail fast.

</details>

**Done when** the lab passes, and you can say which of the five tests covers each sentence of that answer.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py idempotency-and-retries-1/typescript` runs the tests and checks this page still shows the same code.

## Exactly-once doesn't exist
<!-- bite: 9ab9a1cf-def7-4f9b-a0f0-d08a54b8a519 -->

You'll see "exactly-once delivery" in marketing. Over a network, a message can be delivered **at most once** (never retried, so sometimes lost) or **at least once** (retried, so sometimes twice). Not both.

"Exactly-once processing" is at-least-once delivery plus a handler that ignores repeats: idempotency again. So the rule for every handler, whether an HTTP route or a queue consumer, is the same: **assume duplicates, and make them harmless.** See [[architecture/02-building-blocks/04-messaging-and-async/index|messaging and async]].

## Check your understanding
<!-- bite: 295293ba-ebdf-42a1-8937-2e1d1878ff1e -->

Try each one before you open the answer.

1. <!-- q: mcq id="3f8c21b6" -->
   The chops app's `POST /orders` times out after 10 seconds. What does the app know?

   - [ ] the order was not made
   - [ ] the order was made
   - [x] the order may or may not have been made
   - [ ] the server is down

   <details><summary>Answer</summary>

   Nothing for certain. The request may have been lost on the way, or the order made and the answer lost. That's why a retry needs an idempotency key.

   </details>

2. <!-- q: mcq id="a95e0d47" -->
   Which request is safe to send twice?

   - [ ] `POST /wallets/3/topups` with `{"amount": 500}`
   - [x] `PATCH /orders/7` with `{"status": "paid"}`
   - [ ] `POST /orders` with no idempotency key
   - [ ] `PATCH /wallets/3` with `{"add": 500}`

   <details><summary>Answer</summary>

   Setting the status to paid: twice leaves it paid. The other three add something each time.

   </details>

3. <!-- q: exact id="e40b7c92" answer="16" -->
   A request passes through 4 layers, and each layer tries every call 2 times. How many calls can reach the bottom layer for one request?

   <details><summary>Answer</summary>

   16: 2 × 2 × 2 × 2. Retry at one layer only.

   </details>

4. <!-- q: mcq id="5b1d97fa" -->
   A circuit breaker opened 4 seconds ago, with a 10-second cooldown. A new call arrives. What happens?

   - [ ] it goes through as a test call
   - [x] it fails at once, without calling the service
   - [ ] it waits 6 seconds, then goes through
   - [ ] the breaker closes

   <details><summary>Answer</summary>

   It fails at once. Only after the 10-second cooldown does one test call go through.

   </details>

5. <!-- q: open id="d6e83a50" -->
   The kitchen service is slow (8 seconds an answer) but not down. Why is that worse for the orders service than the kitchen being down, and what two things protect it?

   <details><summary>Answer</summary>

   A down service fails fast; a slow one holds a connection and a bit of memory for 8 seconds per call, so under load the orders service runs out of connections and stops answering anything. A timeout on each call (say 2 seconds) turns slow into a fast failure, and a circuit breaker stops calling the kitchen at all after a few failures, until a test call shows it has recovered.

   </details>

## Before moving on
<!-- bite: e46990cb-6b32-453e-a214-23fd5a1fd017 -->

The breaker protects the orders service from the kitchen. The phone app still needs protecting from itself: when its `POST /orders` times out, it must retry with the same key, and the server must recognise that key. [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]] builds the key store and a client that retries with full jitter.

## Related
<!-- bite: 11448fda-0e3c-43bb-bbb4-3d8b568eba9e -->

- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: building the keys and the retrying client.
- [[backend/08-cross-cutting/04-error-handling/index|Error handling]]: which failures to report, and how.
- [[architecture/04-distributed-systems/index|Distributed systems]]: unknown outcomes in general.
- [[ai-automation/05-error-handling-and-retries|Error handling and retries in automation]]: the same problem in workflow tools.

## About this lesson
<!-- bite: e8c973da-a8bc-411a-8342-5f0eba11f103 -->

- **Level:** intermediate. Part 1 of 2 on idempotency and retries, in backend section 03.
- **Checked:** the lab opens the breaker after three failures in a row and then makes no network call, resets the count on a success, closes after a successful test call and reopens for a full cooldown after a failed one, fails other calls fast while the test call is out, and computes 27 calls for 3 tries at 3 layers; `scripts/diagrams/backend_api.py` asserts 3, 9 and 27 for the picture. Libraries with the same breaker: `cockatiel` (Node), resilience4j (Java), Polly (.NET), `gobreaker` (Go), `tower` (Rust).
