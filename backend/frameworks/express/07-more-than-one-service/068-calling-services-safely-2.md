---
id: 97e27c44-d3f1-4398-a034-341c239af3e8
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

**A circuit breaker is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.**

## Before you start
<!-- bite: 8184d2c1-5028-4d9c-a3fc-e38fbaa036ce -->

You should have `unary` and `withRetry` from [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]].

After this lesson you will be able to:

1. Build a circuit breaker with closed, open and half-open states.
2. Put the breaker and the retries in the right order.
3. Give each call a fallback where one makes sense, and none where it doesn't.
4. Use the same habits for plain HTTP calls, like Paystack's.

## What a circuit breaker is
<!-- bite: 999ae51b-7afc-4264-9577-8ea9abe0b029 -->

Part 1 made every call give up after 300 ms. But when the API is down for minutes, every call still waits its 300 ms and fails, and every one adds load. So how does a caller notice, stop calling for a while, and manage without? A circuit breaker is named after the switch in your house that cuts the power when something goes wrong, before the wires burn.

This is part 2 of 3. We build the breaker, decide what to do when a call fails anyway, and use the same habits for Paystack. Part 3 makes services prove who they are.

## Where we stopped
<!-- bite: 22bdc4c7-11f9-4abe-8c80-6b0a0834eb34 -->

Part 1 gave every call from notifications a deadline and two careful retries. That handles blips. It doesn't handle an API that's down or struggling for minutes, where every call waits for its deadline, fails, and adds load.

## Terms used in this lesson
<!-- bite: 8b378e6f-f1bb-4bbe-ad54-8a4abf8f792f -->

1. **Circuit breaker**: This is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.
2. **Fallback**: This is what you do instead when a call fails: a default, a cached answer, or "try later".
3. **Bulkhead**: This is a limit on how many calls to one service can be in progress at once, so one slow service can't take up every resource you have. (Named after the walls in a ship that stop one leak from sinking the whole ship.)

## Step 1: the circuit breaker
<!-- bite: 409ff59b-f51e-44ff-a88b-ba0badfc937d -->

Retries help with blips. When the API is properly down or struggling for minutes, every call still waits for its deadline and fails, and every one of them adds load. Better to notice, and **stop calling for a while**.

A circuit breaker has three states:

```text
     too many failures                 cool-down over
CLOSED ──────────────────► OPEN ──────────────────► HALF-OPEN
  ▲   (calls go through)    (calls fail at once)      (let one call try)
  │                                                     │
  └──────────── it worked ◄─────────────────────────────┤
                                 it failed: back to OPEN ┘
```

`notifications/src/clients/breaker.ts`:

```ts
export class CircuitOpenError extends Error {
  constructor(name: string) {
    super(`${name} is unavailable (circuit open)`);
    this.name = "CircuitOpenError";
  }
}

export function createBreaker(name: string, options = { failuresToOpen: 5, windowMs: 10_000, coolDownMs: 15_000 }) {
  let state: "closed" | "open" | "half-open" = "closed";
  let failures: number[] = [];       // times of recent failures
  let openedAt = 0;
  let trialInFlight = false;

  function recordFailure(now: number) {
    failures = failures.filter((t) => now - t < options.windowMs);
    failures.push(now);
    if (state === "half-open" || failures.length >= options.failuresToOpen) {
      state = "open";
      openedAt = now;
    }
  }

  return {
    get state() {
      return state;
    },
    async run<T>(work: () => Promise<T>): Promise<T> {
      const now = Date.now();
      if (state === "open") {
        if (now - openedAt < options.coolDownMs) throw new CircuitOpenError(name);
        state = "half-open";
      }
      if (state === "half-open") {
        if (trialInFlight) throw new CircuitOpenError(name);
        trialInFlight = true;
      }
      try {
        const result = await work();
        state = "closed";
        failures = [];
        return result;
      } catch (err) {
        recordFailure(Date.now());
        throw err;
      } finally {
        trialInFlight = false;
      }
    },
  };
}
```

In words:

1. **Closed** (normal): calls go through. Failures are counted over the last 10 seconds.
2. Five failures in 10 seconds: **open**. For 15 seconds, every call fails *at once* with `CircuitOpenError`, without touching the network. The API gets a rest, and notifications stops wasting its own time on calls that will fail.
3. After 15 seconds: **half-open**. Exactly one trial call goes through. If it works, back to closed. If not, open again for another 15 seconds.

Should *every* failure count? A `NOT_FOUND` means the API is working fine and answered "no such customer". Count only failures that say the service is unwell: `UNAVAILABLE`, `DEADLINE_EXCEEDED`, `INTERNAL`. (That's a small change to `run`, in the practice.)

There's a library for this, `opossum`, which adds events and statistics. The one above is small enough to understand completely, which is worth a lot when it's deciding whether your service calls another.

## Seeing the breaker over time
<!-- bite: bca44c7b-8383-4515-ac37-43e1d7b2e483 -->

The breaker from step 1, run against a minute of an API that goes down and comes back.

![Closed while calls succeed; the fifth failure within 10 seconds opens it, and for 15 seconds every call fails at once without touching the network; then half-open lets exactly one trial call through; it fails, so open again for 15 seconds; the next trial succeeds and the breaker closes](../../../images/ex-breaker.svg)

## Step 2: fallbacks, and putting it together
<!-- bite: 36c9c1fa-e866-479b-9acf-2f39eb8a2169 -->

When a call fails, after deadlines, retries and the breaker, what then? It depends on what the data is for:

1. **The dish name** in "Your jollof rice is ready". Nice to have. If `GetDish` fails, say "Your order 42 is ready". A slightly plainer message is better than a late one.
2. **The customer's phone number.** Essential: we can't send a text without it. No fallback: throw, don't ack, and let the stream retry in a few minutes.
3. **Cache what changes rarely.** Dish names change a few times a year. Keep them in notifications' memory for 10 minutes, and many messages won't call `GetDish` at all. Contact details change more and are personal, so don't keep them longer than one message needs.

`notifications/src/clients/menu.ts`:

```ts
export function createMenuClient(raw: MenuGrpcClient, auth: ServiceAuth) {
  const breaker = createBreaker("api.menu");
  const names = new Map<string, { name: string; until: number }>();

  return {
    async dishName(id: string): Promise<string | null> {
      const cached = names.get(id);
      if (cached && cached.until > Date.now()) return cached.name;
      try {
        const dish = await breaker.run(() =>
          withRetry(async () =>
            unary(raw.GetDish.bind(raw), { id }, { timeoutMs: 300, metadata: await auth.metadata("menu:read") }),
          ),
        );
        names.set(id, { name: dish.name, until: Date.now() + 10 * 60_000 });
        return dish.name;
      } catch {
        return null;            // the handler words the message without it
      }
    },
  };
}
```

The order matters: the **breaker outside, the retries inside**. One "call" to the breaker is a whole attempt, retries and all. If the retries were outside the breaker, a single message would count as three failures.

And the **customers client** is the same, without the fallback: on failure it throws, so the message waits in the stream.

## Seeing the layers of one call
<!-- bite: fbb73c03-b231-4d36-9576-ba263de59923 -->

Every call to the API, from the outside in, and why the order matters.

![A dish name is looked up in the 10-minute cache first; on a miss, the breaker wraps the retries, which wrap one call with a 300 ms deadline; if it all fails, the dish name is null and the message is worded without it; with retries inside the breaker, one failed message counts as one failure, while retries outside would count as three](../../../images/ex-call-layers.svg)

## Step 2: bulkheads
<!-- bite: 2b010502-4369-4e22-bba1-b6c554fdfbc1 -->

One more limit, and we already have it.

The consumer reads `COUNT 10` messages at a time and handles them one after another, so at most a handful of calls to the API are ever in flight from each copy. That's a bulkhead already. If one service ever calls several others in parallel, give each its own small limit (a counter of calls in progress, or a library like `p-limit`), so one slow dependency can't use up every slot.

## Step 3: the same habits for HTTP calls
<!-- bite: 5bb11a38-406c-42d7-a3c0-59aeb14d36b1 -->

Everything above applies to plain HTTP calls too, like Payments and Webhooks 1's calls to Paystack:

1. **Deadline**: `AbortSignal.timeout(10_000)` was already there.
2. **Retries**: only for safe calls. Paystack's `verify` is a read, so a retry is fine; `initialize` creates a transaction, so a blind retry could create two. Payments and Webhooks 1 made each attempt use a new reference, so a retried `initialize` is a new attempt, not a double charge, and the old one simply expires unpaid.
3. **Circuit breaker**: wrap Paystack calls in one. When Paystack is down, `startCheckout` answers 502 at once ("payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure.
4. **Fallback**: there's no fallback for taking money. Fail fast and say so clearly.

## The TypeScript in this lesson
<!-- bite: be1038f6-9dba-40f0-ab96-49f9f6350fe3 -->

1. **`raw.GetDish.bind(raw)`**: Taking a method off an object loses its `this`. `bind(raw)` makes a copy of the function that always runs with `this` as `raw`, which gRPC clients need.
2. **`class CircuitOpenError extends Error`**: Our own error class, so callers can check `err instanceof CircuitOpenError`. (A class with ordinary fields and a constructor is fine with `erasableSyntaxOnly`; only some TypeScript-only class features, like `constructor(private x)` shorthand, are not.)
3. **`let state: "closed" | "open" | "half-open" = "closed"`**: A variable that can only hold one of those three words.
4. **`get state() { return state; }`**: A *getter*: `breaker.state` reads like a property but runs a function, so the outside can see the state without being able to change it.
5. **`failures.filter((t) => now - t < options.windowMs)`**: Keeps only the failures inside the window, so old failures stop counting.

## Your project so far
<!-- bite: 242bcb1a-535f-4a6c-8f1d-05f8ec6e7376 -->

```text
mama-put/
├── api/
│   └── src/
│       └── payments/paystack.ts          ← wrapped in a circuit breaker
└── notifications/
    └── src/
        ├── clients/
        │   ├── breaker.ts                ← NEW: closed / open / half-open
        │   ├── menu.ts                   ← breaker(retry(call)), 10-minute name cache, null fallback
        │   └── customers.ts              ← breaker(retry(call)), no fallback: throw and let the stream retry
        ├── handlers.ts                   ← words messages without the dish name when it's missing
        └── *.test.ts                     ← breaker and fallback tests
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 6c41e58e-62c5-4f7a-be38-fb25cc5b6d29 -->

1. **Retries outside the breaker.** One attempt counts as several failures.
2. **No fallback, or a fallback that lies.** "Order ready" with the wrong dish is worse than no dish name.

## Check your understanding
<!-- bite: 8e9eac8c-487e-4ac6-8a52-c29e67fd7035 -->

Try each one before you open the answer.

1. <!-- q: open id="96411a8f" -->
   Why is the circuit breaker outside the retries and not inside?

   <details><summary>Answer</summary>

   So that one attempt (with its retries) counts as one success or one failure for the breaker. With retries outside, every single attempt would count, and the breaker would open three times too quickly.

   </details>

2. <!-- q: open id="adf9d17a" -->
   The breaker is open. A message arrives that needs the customer's phone number. What happens to it?

   <details><summary>Answer</summary>

   The customers client throws `CircuitOpenError` at once without calling the API. The handler fails, the message isn't acked, and the stream gives it back later. By then the breaker has probably closed, and the text goes out, a bit late.

   </details>

3. <!-- q: mcq id="05d6217f" -->
   The breaker opened 15 seconds ago, and a call comes in. What happens?

   - [x] It goes half-open and lets this one call through as a trial
   - [ ] It closes, and every waiting call goes through
   - [ ] It stays open for another 15 seconds
   - [ ] It retries the call five times

   <details><summary>Answer</summary>

   The cool-down is over, so the breaker goes half-open and lets exactly this one trial call through. If it works, the breaker closes; if it fails, it opens for another 15 seconds. Any other call that arrives during the trial fails at once.

   </details>

4. <!-- q: mcq id="19a2d06b" -->
   `GetDish` fails while notifications is sending "Your jollof rice is ready". What does it send?

   - [x] "Your order 42 is ready", without the dish name
   - [ ] Nothing, until the API is back
   - [ ] The name of the last dish it saw
   - [ ] An error message to the customer

   <details><summary>Answer</summary>

   "Your order 42 is ready": the same message without the dish name. The name is nice to have, and a slightly plainer message is better than a late one. (A wrong dish name would be worse than none.)

   </details>

5. <!-- q: gap id="49351bf4" answers="5|five" -->
   Our breaker opens after ___ failures within 10 seconds.

   <details><summary>Answer</summary>

   5 failures. Then every call fails at once for 15 seconds.

   </details>

6. <!-- q: open id="39f7af0e" -->
   Paystack is down. What should `startCheckout` do, and why is there no fallback?

   <details><summary>Answer</summary>

   With Paystack's breaker open, it answers 502 at once ("payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure. There's no fallback for taking money: you can't pretend a payment started. Fail fast and say so clearly.

   </details>

## Practice
<!-- bite: 0eda2ae5-5325-4d02-af54-f4bfc333b4b8 -->

1. Make the breaker count only "service is unwell" errors (`UNAVAILABLE`, `DEADLINE_EXCEEDED`, `INTERNAL`, and `CircuitOpenError` never), and test it.
2. Write `customers.ts` with breaker, retries and no fallback.
3. Wrap the Paystack client in a breaker, and make `startCheckout` give a clear `payments-unavailable` error when it's open.
4. Log each breaker state change ("api.menu: closed → open") so Observability 3 can alert on it.

**Done when** pausing the API for a minute makes notifications' breaker open within seconds (and its logs show calls failing at once, not after 300 ms each), resuming the API closes it and every waiting message is sent, and texts still go out worded without the dish name when only `GetDish` fails.

## Before moving on
<!-- bite: 15102867-aa5d-461e-9889-13126d7d0a6b -->

Notifications now stops knocking when nobody answers, and manages without the dish name when it has to. Paystack calls get the same habits.

But the door Splitting Out a Microservice 3 left open is still open: anything on the internal network can call `GetContact` and read every customer's phone number.

**Next:** [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]]. Service tokens signed by each service, permissions per call, encrypted traffic, and tests that make all of this fail on purpose.

## Related
<!-- bite: 2f21d447-e7e8-43be-a4a7-461db3a1af53 -->

- [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]]: the Paystack client the breaker now wraps
- [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching with Redis 1]]: caching what changes rarely, on the server side
- [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Previous: Calling Other Services Safely 1]]

## About this lesson
<!-- bite: 978b9ca0-7c02-4805-9262-168684d749a4 -->

**Level:** Advanced. Lesson 68, part 2 of 3 on calling other services safely, in [[backend/frameworks/express/index|Express]]. Covers a circuit breaker with closed, open and half-open states, putting the breaker outside the retries, fallbacks and caller-side caching, bulkheads, and the same habits for HTTP calls to Paystack. Split from the single "Calling Other Services Safely" lesson on 2026-12-10.
