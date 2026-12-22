---
id: c4f1f5f1-7e30-44e1-ae0b-907f11767269
---

# Calling Other Services Safely 1: Deadlines and Retries

**Calling another service safely means expecting it to be slow, down, or overloaded at any moment, and making sure that when it is, your service fails quickly and gently instead of hanging, piling on more load, or falling over with it.**

## Before you start
<!-- bite: 10f525b5-03d4-4f64-a336-8c85f49478ab -->

You should have the two services from [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] and [[backend/frameworks/express/07-more-than-one-service/064-splitting-out-a-microservice-4|4]], with notifications calling the API's `GetContact` and `GetDish` over gRPC, and the `bus/` interface from [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Message Brokers 2]].

After this lesson you will be able to:

1. Explain how one slow service can take down the services that call it.
2. Give every call a deadline, and pass the remaining time on to the next call.
3. Retry only what's safe to retry, a limited number of times, with backoff and jitter.

## What calling a service safely means
<!-- bite: 50522b7a-fbf3-48b2-9633-8b521e88b870 -->

Notifications now calls the API for every message it sends. So what happens to notifications, and to the API's own customers, the day the API takes 4 seconds to answer instead of 5 milliseconds? **Calling another service safely also means proving who you are when you call, and checking who's calling you.** One service calling another is the most common way a small problem becomes a whole-system outage. These three lessons are the set of habits that stop that.

This is part 1 of 3. Here we see why waiting is the enemy, put a deadline on every call, and retry carefully. Part 2 adds a circuit breaker and fallbacks. Part 3 makes services prove who they are.

## Where we stopped
<!-- bite: 40245ba5-9ff2-4cf9-b8d7-4963d7f61165 -->

Picture lunchtime next Friday:

1. The API is busy, and its database is slow for a minute. `GetContact` normally takes 5 ms; now it takes 4 seconds.
2. Notifications has no deadline on its calls, so each one waits the whole 4 seconds. Its consumer handles 10 messages at once, so 10 calls are waiting.
3. Messages pile up in the stream. Notifications' code, seeing errors when calls finally time out somewhere, retries immediately. Then again.
4. The API, already slow, now gets three times as many `GetContact` calls as usual, from the retries. It slows down more. Customers' order requests on the API, which share the same database and CPU, start timing out too.

Nothing was broken. One database was slow for a minute. But the way notifications *called* the API turned a slow minute into an outage for customers placing orders. That chain reaction is called a **cascading failure**, and it's the classic way distributed systems go down.

And separately, there's the hole Splitting Out a Microservice 3 left open: anything on the internal network can call `GetContact` and read any customer's email and phone number.

## Think of it like this
<!-- bite: a9cdba02-81f0-4881-ae7f-7cb734ed35c4 -->

Mama sends her boy to the market for tomatoes. She says: "Be back in 30 minutes, whatever happens."

If the tomato seller's queue is long, the boy waits... until 25 minutes, then comes home with whatever he has. He doesn't stand there all day while Mama's stew burns.

If the seller was out of tomatoes this morning, and again at noon, Mama doesn't send him a third time at 12:30. She says "the tomato seller is closed today; use tinned tomatoes", and tries again tomorrow.

And the seller only gives the boy Mama's usual order if he shows Mama's card. A stranger saying "Mama sent me" gets nothing.

The 30 minutes is a deadline. Not sending him a third time is a circuit breaker. Tinned tomatoes are a fallback. The card is service authentication.

**Where the picture stops working.** The boy can see the queue and judge it. A service can't see inside the one it calls; it only sees how long answers take and how often they fail. So everything here is decided from those two numbers.

## Terms used in calling services safely
<!-- bite: 6b65f454-026a-4c57-b02a-dd0a3cb7ca24 -->

1. **Cascading failure**: This is when a problem in one service spreads to the services that call it, and then to the services that call *them*.
2. **Deadline**: This is the latest time a caller will wait for an answer. A **timeout** is the same idea written as a duration ("500 ms").
3. **Deadline propagation**: This is passing the remaining time on to the next call, so a service doesn't start work that its caller has already stopped waiting for.
4. **Retry storm**: This is when many callers retry at once, multiplying the load on a service that's already struggling.
5. **Jitter**: This is randomness added to retry waits, so callers don't all retry at the same instant.

## Step 1: why waiting is the enemy
<!-- bite: 9998a55c-6915-4fcf-bc41-4a1ea5a82cc8 -->

Every call that's waiting holds something: a slot in the consumer, memory, a database connection, a request that a user is waiting on. Waiting calls pile up faster than you'd think.

If a service gets 100 calls a second and each takes 5 ms, about **half a call** is in progress at any moment. If each takes 4 seconds, **400 calls** are in progress at once, each holding its resources. Same traffic, 800 times the resources, just from slowness. That's why a *slow* dependency is often worse than a *dead* one: a dead one fails quickly and frees everything; a slow one quietly holds it all.

So the rules come down to: **don't wait long, don't wait for things that won't come, and don't make it worse.**

## Seeing what slowness costs
<!-- bite: 031e3816-0341-460a-abd3-c0af23bd2aab -->

The same 100 calls a second, healthy and slow, and how many are waiting at once.

![At 100 calls a second, calls taking 5 ms leave about half a call in progress at any moment; calls taking 4 seconds leave 400 in progress, each holding its resources: 800 times as much, from slowness alone](../../../images/ex-in-flight.svg)

## Step 2: deadlines everywhere, and passed on
<!-- bite: d1fbdc2c-ad33-4aa4-85b7-6c6f35a0bbd5 -->

gRPC 2 put a deadline on every gRPC call. Now make it a rule in one place, `notifications/src/clients/call.ts`:

```ts
import * as grpc from "@grpc/grpc-js";

export type CallOptions = { timeoutMs: number; metadata?: grpc.Metadata };

export function unary<Req, Res>(
  fn: (req: Req, metadata: grpc.Metadata, options: grpc.CallOptions, cb: (err: grpc.ServiceError | null, res: Res) => void) => void,
  req: Req,
  { timeoutMs, metadata = new grpc.Metadata() }: CallOptions,
): Promise<Res> {
  return new Promise((resolve, reject) => {
    fn(req, metadata, { deadline: Date.now() + timeoutMs }, (err, res) => (err ? reject(err) : resolve(res)));
  });
}
```

Every call goes through `unary`, and `timeoutMs` is required, so there's no way to forget it.

How long? Look at how long the call normally takes when things are healthy (Observability 2's metrics will tell you exactly), and set the deadline at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; a 300 ms deadline gives it room without letting a sick API hold us for seconds.

**Pass the remaining time on.** Suppose the API's `GetContact` handler itself had to call a third service. If notifications gave it 300 ms and 250 have gone, the API should give the third service at most 50, not a fresh 300. Otherwise it does work nobody's waiting for. gRPC tells a server the caller's deadline (`call.getDeadline()`), and a gRPC call made inside a handler can take `{ parent: call }` in its options to inherit it. For HTTP, there's no standard, so services often send their deadline in a header and the next service honours it.

## Step 3: retry carefully, or not at all
<!-- bite: b7a128cb-be1c-48f7-aacb-0454d398dd76 -->

Retries fix brief blips: a restart, a dropped connection. They also cause retry storms. So every retry needs four answers:

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retry if it's idempotent, with a key, like Idempotency 1.
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` (gRPC 2 kept that code for exactly this). Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. Be careful with `DEADLINE_EXCEEDED`: the service was slow, and asking it again may only add load.
3. **How many times?** Few: two retries at most. Three layers each retrying three times means one failure becomes 27 calls at the bottom.
4. **How long to wait?** A little, growing, with jitter: 50 ms, then 100 ms, each plus a random amount.

`notifications/src/clients/retry.ts`:

```ts
import * as grpc from "@grpc/grpc-js";

const RETRYABLE = new Set([grpc.status.UNAVAILABLE, grpc.status.RESOURCE_EXHAUSTED]);

export async function withRetry<T>(attempt: () => Promise<T>, retries = 2, baseMs = 50): Promise<T> {
  for (let i = 0; ; i++) {
    try {
      return await attempt();
    } catch (err) {
      const code = (err as grpc.ServiceError).code;
      if (i >= retries || !RETRYABLE.has(code)) throw err;
      const wait = baseMs * 2 ** i;
      await new Promise((r) => setTimeout(r, wait + Math.random() * wait));
    }
  }
}
```

And remember the retries we *already* have. The notifications consumer doesn't ack a message whose handler failed, so the stream gives it back later (Splitting Out a Microservice 3). That's a slow, outer retry, minutes apart. So the inner retry only needs to cover a blip of a few hundred milliseconds. Two quick retries inside, the stream's slow retry outside, and nothing in between. Count your retries across all layers, every time you add one.

(gRPC can also do retries itself, configured per method in a "service config" given to the client. It's a fine alternative; writing it out here shows what it does.)

## Seeing retries multiply
<!-- bite: dc2790cf-7101-460f-8786-725c9a377e6f -->

Why "two retries at most", and why the inner retries only cover a blip.

![Three layers that each try three times turn one failure at the bottom into 27 calls; notifications instead makes at most 3 quick attempts, waiting about 50 ms then 100 ms plus jitter, and leaves anything longer to the stream, which gives the message back minutes later](../../../images/ex-retry-layers.svg)

## The TypeScript in this lesson
<!-- bite: cd08befb-dee5-4ea4-b2ad-1db73a41a036 -->

1. **`unary<Req, Res>(fn: (req: Req, metadata, options, cb) => void, req: Req, ...)`**: A generic helper taking *another function* as its first argument, with that function's exact shape written out. Every gRPC client method has this shape, so `unary` works for all of them, typed.
2. **`{ timeoutMs, metadata = new grpc.Metadata() }: CallOptions`**: Destructuring the options object in the parameter list, with a default for `metadata`.
3. **`for (let i = 0; ; i++)`**: A loop with no end condition. It ends only by `return` (success) or `throw` (giving up).

## Your project so far
<!-- bite: adbe77c1-92c3-47cc-99db-dc8e0aad9249 -->

```text
mama-put/
└── notifications/
    └── src/
        ├── clients/
        │   ├── call.ts                   ← NEW: unary(): every call needs a timeout
        │   ├── retry.ts                  ← NEW: withRetry: UNAVAILABLE only, 2 retries, backoff + jitter
        │   ├── menu.ts                   ← GetDish through retry(unary(..., 300 ms))
        │   └── customers.ts              ← GetContact the same way
        └── *.test.ts                     ← NEW: deadlines and retries
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a09221f0-aafa-4af3-aeb2-0230527f0264 -->

1. **No deadline.** One slow service holds every caller's resources until everything stops.
2. **Retrying everything.** `NOT_FOUND` retried three times is three wasted calls. Retry temporary errors only.
3. **Retries at every layer.** They multiply. Count them all.
4. **Retrying without backoff or jitter.** Everyone retries together and knocks the service over again.
5. **Retrying calls that change things, without a key.** Double texts, double charges.

## Check your understanding
<!-- bite: 6fbc8ed5-ba47-48f1-9a20-8ffbc5684185 -->

Try each one before you open the answer.

1. <!-- q: open id="ff93dc25" -->
   The API's `GetContact` goes from 5 ms to 4 s. Why can that hurt the API's *own* customers, through notifications?

   <details><summary>Answer</summary>

   Without deadlines, notifications' calls wait the full 4 s each, and its retries add more calls on top. The API, already slow, gets more load, and since orders share the API's database and CPU, customers' requests slow down and time out too. A cascading failure.

   </details>

2. <!-- q: mcq id="3f123f1c" -->
   A call from notifications fails. Which of these errors should it retry?

   - [x] `UNAVAILABLE`
   - [ ] `NOT_FOUND`
   - [ ] `PERMISSION_DENIED`
   - [ ] `INVALID_ARGUMENT`

   <details><summary>Answer</summary>

   `UNAVAILABLE`, which means "temporary". The others will give the same answer every time, so a retry only wastes a call.

   </details>

3. <!-- q: gap id="017d7335" answers="400|four hundred" -->
   A service gets 100 calls a second, and each call takes 4 seconds. About ___ calls are in progress at any moment.

   <details><summary>Answer</summary>

   400 (100 a second × 4 seconds each). At 5 ms each it would be about half a call.

   </details>

4. <!-- q: mcq id="a0b475a0" -->
   Notifications calls the API with a 300 ms deadline. After 250 ms, the API's handler needs to call a third service. What deadline should that call get?

   - [x] At most 50 ms
   - [ ] A fresh 300 ms
   - [ ] 250 ms
   - [ ] 550 ms

   <details><summary>Answer</summary>

   At most the 50 ms that's left. Notifications stops waiting at 300 ms, so any work after that is work nobody is waiting for. That's deadline propagation.

   </details>

5. <!-- q: open id="2f6cec99" -->
   Three layers of services each make up to 3 attempts. The bottom service is down. How many calls reach it for one request, and how does notifications avoid that?

   <details><summary>Answer</summary>

   27 (3 × 3 × 3). Notifications keeps its quick retries to two (3 attempts in all) and lets the stream's slow retry, minutes later, handle anything longer, with nothing in between. Count retries across every layer whenever you add one.

   </details>

6. <!-- q: mcq id="46ba002c" -->
   Why add jitter (a random amount) to each retry wait?

   - [x] So callers don't all retry at the same instant
   - [ ] So the first retry is faster
   - [ ] So the deadline grows
   - [ ] So `NOT_FOUND` gets retried less

   <details><summary>Answer</summary>

   So callers that failed together don't all retry at the same instant and knock the service over again. That's a retry storm.

   </details>

## Practice
<!-- bite: cec34649-032b-4933-9ce2-da2ed5515ead -->

1. Write `call.ts` and `retry.ts`, and send `GetContact` and `GetDish` through them with a 300 ms deadline.
2. Test them with a fake gRPC server: a handler that waits 1 second must fail a 100 ms call in about 100 ms; `UNAVAILABLE` twice then success gets three calls and a success; `NOT_FOUND` gets exactly one call.

**Done when** with the API paused (`kill -STOP` on its process), each call from notifications fails after about 300 ms instead of hanging, and the tests show a `NOT_FOUND` is never retried.

## Before moving on
<!-- bite: 6a882bbe-edd0-4a2c-8d83-2643aa18a7f6 -->

Notifications now gives every call a deadline, and retries only what's safe, a little, with jitter.

But when the API is down for minutes, not milliseconds, every call still waits its 300 ms and fails, and every one of them adds load to a service that's already struggling.

**Next:** [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]. Stopping calls for a while when a service is unwell, and managing without it when we can.

## Related
<!-- bite: 66017b40-7083-4312-af3d-c561db0a8674 -->

- [[backend/frameworks/express/06-other-ways-to-talk/055-grpc-2|gRPC 2]]: deadlines and status codes, where they started
- [[backend/frameworks/express/04-who-can-do-what/032-idempotency-1|Idempotency 1]]: what makes a retry of a write safe
- [[backend/frameworks/express/07-more-than-one-service/066-message-brokers-2|Previous: Message Brokers 2]]

## About this lesson
<!-- bite: d156d301-3284-47f1-8556-97cd2ee84f81 -->

**Level:** Advanced. Lesson 67, part 1 of 3 on calling other services safely, in [[backend/frameworks/express/index|Express]]. Covers cascading failures and why slow dependencies are worse than dead ones, deadlines on every call through one helper and passing the remaining time on, and when and how to retry (safe operations, temporary errors, few attempts, backoff and jitter, counting retries across layers). Split from the single "Calling Other Services Safely" lesson on 2026-12-10.
