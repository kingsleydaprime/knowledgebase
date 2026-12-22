---
id: b99930b9-4c46-4cff-a254-a0732371f601
---

# Calling Other Services Safely 1: Deadlines and Retries

**Calling another service safely means expecting it to be slow, down, or overloaded at any moment, and making sure that when it is, your service fails quickly and gently instead of hanging, piling on more load, or falling over with it.**

## Before you start
<!-- bite: 11fe7ea6-1903-4f9d-bcd3-4806b20a212f -->

You should have the two services from [[backend/frameworks/fastapi/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] and [[backend/frameworks/fastapi/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out a Microservice 4]], with notifications calling the API's `GetContact` and `GetDish` over gRPC, and the `contracts/bus.py` interface from [[backend/frameworks/fastapi/07-more-than-one-service/066-message-brokers-2|Message Brokers 2]].

After this lesson you will be able to:

1. Explain how one slow service can take down the services that call it.
2. Give every call a deadline, and pass the remaining time on to the next call.
3. Retry only what's safe to retry, a limited number of times, with backoff and jitter — in asyncio spellings (`asyncio.wait_for`, per-call `httpx` timeouts), no threadpool hop.

## What calling a service safely means
<!-- bite: 7e6ba00a-ae9e-4621-9d1a-befa89c56aeb -->

Notifications now calls the API for every message it sends. So what happens to notifications, and to the API's own customers, the day the API takes 4 seconds to answer instead of 5 milliseconds? **Calling another service safely also means proving who you are when you call, and checking who's calling you.** One service calling another is the most common way a small problem becomes a whole-system outage. These three lessons are the set of habits that stop that.

This is part 1 of 3. Here we see why waiting is the enemy, put a deadline on every call, and retry carefully. Part 2 adds a circuit breaker and fallbacks. Part 3 makes services prove who they are.

## Where we stopped
<!-- bite: ecf85057-affa-4891-ad02-ed5024f7268b -->

Picture lunchtime next Friday:

1. The API is busy, and its database is slow for a minute. `GetContact` normally takes 5 ms; now it takes 4 seconds.
2. Notifications has no deadline on its calls, so each one waits the whole 4 seconds. Its consumer handles messages in batches, so several calls are waiting at once.
3. Messages pile up in the stream. Notifications' code, seeing errors when calls finally time out somewhere, retries immediately. Then again.
4. The API, already slow, now gets three times as many `GetContact` calls as usual, from the retries. It slows down more. Customers' order requests on the API, which share the same database and CPU, start timing out too.

Nothing was broken. One database was slow for a minute. But the way notifications *called* the API turned a slow minute into an outage for customers placing orders. That chain reaction is called a **cascading failure**, and it's the classic way distributed systems go down.

And separately, there's the hole Splitting Out a Microservice 3 left open: anything on the internal network can call `GetContact` and read any customer's email and phone number.

## Think of it like this
<!-- bite: 74420f50-51fa-4ceb-9419-e524dfde6dfc -->

Mama sends her boy to the market for tomatoes. She says: "Be back in 30 minutes, whatever happens."

If the tomato seller's queue is long, the boy waits... until 25 minutes, then comes home with whatever he has. He doesn't stand there all day while Mama's stew burns.

If the seller was out of tomatoes this morning, and again at noon, Mama doesn't send him a third time at 12:30. She says "the tomato seller is closed today; use tinned tomatoes", and tries again tomorrow.

And the seller only gives the boy Mama's usual order if he shows Mama's card. A stranger saying "Mama sent me" gets nothing.

The 30 minutes is a deadline. Not sending him a third time is a circuit breaker. Tinned tomatoes are a fallback. The card is service authentication.

**Where the picture stops working.** The boy can see the queue and judge it. A service can't see inside the one it calls; it only sees how long answers take and how often they fail. So everything here is decided from those two numbers.

## Terms used in calling services safely
<!-- bite: f0d07d3f-2e42-48bf-953e-6c5073140044 -->

1. **Cascading failure**: This is when a problem in one service spreads to the services that call it, and then to the services that call *them*.
2. **Deadline**: This is the latest time a caller will wait for an answer. A **timeout** is the same idea written as a duration ("500 ms").
3. **Deadline propagation**: This is passing the remaining time on to the next call, so a service doesn't start work that its caller has already stopped waiting for.
4. **Retry storm**: This is when many callers retry at once, multiplying the load on a service that's already struggling.
5. **Jitter**: This is randomness added to retry waits, so callers don't all retry at the same instant.

## Step 1: why waiting is the enemy
<!-- bite: 42e8670b-9982-489e-8cc3-f8c17b0d442e -->

Every call that's waiting holds something: a slot in the consumer, memory, a database connection, a request that a user is waiting on. Waiting calls pile up faster than you'd think.

If a service gets 100 calls a second and each takes 5 ms, about **half a call** is in progress at any moment (100 × 0.005 s = 0.5). If each takes 4 seconds, **400 calls** are in progress at once (100 × 4 s), each holding its resources. Same traffic, 800 times the resources (400 ÷ 0.5), just from slowness. That's why a *slow* dependency is often worse than a *dead* one: a dead one fails quickly and frees everything; a slow one quietly holds it all.

So the rules come down to: **don't wait long, don't wait for things that won't come, and don't make it worse.**

## Seeing what slowness costs
<!-- bite: 0fa94ecd-98dd-45a3-a040-42cd921da401 -->

The same 100 calls a second, healthy and slow, and how many are waiting at once.

![At 100 calls a second, calls taking 5 ms leave 100 x 0.005 s = 0.5 calls in progress at any moment; calls taking 4 s leave 100 x 4 s = 400 in progress, each holding its resources: 800 times as much, from slowness alone; three layers retrying multiply one failure into 3 x 3 x 3 = 27 calls](../../../images/fa-in-flight.svg)

## Step 2: deadlines everywhere, and passed on
<!-- bite: 50f4ea75-0e44-4aa9-9008-d914dcd03f99 -->

gRPC 2 put a deadline on every gRPC call. Now make it a rule in one place. In this subject's Python shape, a gRPC call's deadline is the `timeout=` argument we already pass, and an HTTP call's is the `httpx` timeout — so the "one place" is the client wrappers in notifications, where timeout is a **required** parameter (no default to forget):

```python
import grpc


async def get_contact_within(customers_stub, customer_id: int, *, timeout: float):
    return await customers_stub.GetContact(
        customers_pb2.GetContactRequest(customer_id=customer_id), timeout=timeout
    )
```

Every call goes through a wrapper like this, and `timeout` has no default, so there's no way to forget it. (For HTTP calls the same rule is `httpx.Timeout(...)` set per call site on the injected client — `asyncio.wait_for` around a coroutine is the inner-loop spelling when the call itself takes no timeout argument: the deadline is whichever fires first, and `wait_for` cancels the awaited work rather than abandoning it.)

How long? Look at how long the call normally takes when things are healthy (Observability 2's metrics will tell you exactly), and set the deadline at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; a 0.3-second deadline gives it room without letting a sick API hold us for seconds.

**Pass the remaining time on.** Suppose the API's `GetContact` handler itself had to call a third service. If notifications gave it 300 ms and 250 have gone, the API should give the third service at most 50 ms, not a fresh 300. Otherwise it does work nobody's waiting for. gRPC tells a server the caller's deadline (`context.time_remaining()`), and a gRPC call made inside a handler carries the same remaining budget. For HTTP, there's no standard, so services often send their deadline in a header (e.g. an `X-Deadline-Ms` we set ourselves) and the next service honours it.

## Step 3: retry carefully, or not at all
<!-- bite: b487affc-f217-4cdf-a972-6afec24791c2 -->

Retries fix brief blips: a restart, a dropped connection. They also cause retry storms. So every retry needs four answers:

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retire if it's idempotent, with a key, like Idempotency 1.
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` (gRPC 2 kept that code for exactly this) and `RESOURCE_EXHAUSTED`. Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. Be careful with `DEADLINE_EXCEEDED`: the service was slow, and asking it again may only add load.
3. **How many times?** Few: two retries at most. Three layers each retrying three times means one failure becomes 3 × 3 × 3 = 27 calls at the bottom.
4. **How long to wait?** A little, growing, with jitter: 50 ms, then 100 ms, each plus a random amount — stdlib `random`, seeded in tests so the waits are reproducible there.

```python
import asyncio
import random

import grpc

RETRYABLE = {grpc.StatusCode.UNAVAILABLE, grpc.StatusCode.RESOURCE_EXHAUSTED}


async def with_retry(attempt, retries: int = 2, base: float = 0.05, rng: random.Random | None = None):
    rng = rng or random
    for i in range(retries + 1):
        try:
            return await attempt()
        except grpc.aio.AioRpcError as err:
            if i >= retries or err.code() not in RETRYABLE:
                raise
            wait = base * 2 ** i
            await asyncio.sleep(wait + rng.uniform(0, wait))
```

And remember the retries we *already* have. The notifications consumer doesn't ack a message whose handler failed, so the stream gives it back later (Splitting Out a Microservice 3 — and with Message Brokers 1's retry queues, at 10 s/60 s/300 s pauses). That's a slow, outer retry, minutes apart. So the inner retry only needs to cover a blip of a few hundred milliseconds. Two quick retries inside, the stream's slow retry outside, and nothing in between. Count your retries across all layers, every time you add one.

(gRPC can also do retries itself, configured per method in a "service config" given to the client. It's a fine alternative; writing it out here shows what it does.)

## The Python in this lesson
<!-- bite: fb53b179-ed1e-476d-8df6-36d7115b5cd8 -->

1. **`timeout=` with no default**: The deadline is a required keyword on every client wrapper, so the compiler of call sites — Python's argument binding — refuses a call that forgets it. Required-ness is the enforcement.
2. **`asyncio.wait_for(coro, timeout)`**: Cancels the awaited coroutine when the deadline passes and raises `TimeoutError` in the caller. The inner-loop spelling of a deadline when the callee takes no timeout argument.
3. **`err.code() not in RETRYABLE`**: `grpc.aio.AioRpcError.code()` is the status; retry policy branches on the code, never on message text.
4. **`rng.uniform(0, wait)` with an injectable `rng`**: Jitter from the stdlib `random` module; tests pass `random.Random(7)` so waits are deterministic under test and still jittered in production.
5. **`base * 2 ** i`**: Exponential waits (50 ms, 100 ms) — the same doubling the job queue and webhook sender used, here inside one call.

## Your project so far
<!-- bite: 5c643412-c6d3-4563-a0c0-31cbdbb638fb -->

```text
mama-put/
└── notifications/
    └── app/
        └── clients/
            ├── call.py        ← NEW: every wrapper takes a required timeout
            ├── retry.py       ← NEW: with_retry — UNAVAILABLE/RESOURCE_EXHAUSTED only, 2 retries, jitter
            ├── menu.py        ← GetDish through with_retry(get_dish(timeout=0.3))
            └── customers.py   ← GetContact the same way
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 79bd2166-a678-409b-9edb-e454d7276065 -->

1. **No deadline.** One slow service holds every caller's resources until everything stops.
2. **Retrying everything.** `NOT_FOUND` retried three times is three wasted calls. Retry temporary errors only.
3. **Retries at every layer.** They multiply (3 × 3 × 3 = 27). Count them all, including the stream's redelivery.
4. **Retrying without backoff or jitter.** Everyone retries together and knocks the service over again.
5. **Retrying calls that change things, without a key.** Double texts, double charges.

## Check your understanding
<!-- bite: ae6172f3-8776-4533-99fe-3c2b7316266a -->

Try each one before you open the answer.

1. <!-- q: open id="99def4e4" -->
   The API's `GetContact` goes from 5 ms to 4 s. Why can that hurt the API's *own* customers, through notifications?

   <details><summary>Answer</summary>

   Without deadlines, notifications' calls wait the full 4 s each (100 calls/s × 4 s = 400 in progress, each holding resources), and its retries add more calls on top. The API, already slow, gets more load, and since orders share the API's database and CPU, customers' requests slow down and time out too. A cascading failure.

   </details>

2. <!-- q: mcq id="73f0a16e" -->
   A call from notifications fails. Which of these errors should it retry?

   - [x] `UNAVAILABLE`
   - [ ] `NOT_FOUND`
   - [ ] `PERMISSION_DENIED`
   - [ ] `INVALID_ARGUMENT`

   <details><summary>Answer</summary>

   `UNAVAILABLE` (and `RESOURCE_EXHAUSTED`): temporary conditions. The others will fail identically on every retry — `NOT_FOUND` especially, which here means "no such customer", a permanent fact.

   </details>

3. <!-- q: exact id="ca6411eb" answer="27" -->
   Three layers each make up to 3 attempts (1 try + 2 retries). One failure at the bottom becomes how many calls?

   <details><summary>Answer</summary>

   27 calls (3 × 3 × 3). That's why this lesson retries at most twice, inside one layer, and leaves longer waits to the stream's redelivery.

   </details>

4. <!-- q: open id="ad9876c2" -->
   Notifications gave the API 300 ms; 250 ms are gone and the API must call a third service. What deadline should the third call get, and how does it know?

   <details><summary>Answer</summary>

   At most 50 ms (300 − 250). gRPC exposes the caller's deadline to the server as `context.time_remaining()`, so the handler passes the remainder on; over HTTP the equivalent is a deadline header the next service honours. A fresh 300 ms would do work nobody is waiting for.

   </details>

5. <!-- q: mcq id="821c0fbc" -->
   Why is `timeout` a required keyword (no default) in the client wrappers?

   - [x] So forgetting a deadline is an immediate error at the call site, not a production hang
   - [ ] Python requires keywords without defaults
   - [ ] Defaults are slower
   - [ ] grpc.aio needs it

   <details><summary>Answer</summary>

   A default would silently supply *some* deadline someone chose once, possibly wrong for this call. Required forces each call site to decide, and forgetting fails loudly at import/call time instead of hanging a consumer at 3 a.m.

   </details>

## Practice
<!-- bite: 5cee1820-0e78-4528-9003-f8968dc24464 -->

1. Wrap the notifications clients: required timeouts, `with_retry` on reads only, jitter seeded in tests.
2. Deadline walk: point a client at a fake handler that sleeps 1 second, with a 0.1-second timeout, and time the failure.

**Done when** the slow-fake walk fails at about 0.1 seconds (not 1), a `NOT_FOUND` fake is called exactly once, an `UNAVAILABLE`-twice-then-ok fake succeeds on the third call with 50 ms/100 ms-ish waits, and no call site can be written without a timeout.

## Before moving on
<!-- bite: 5cc27737-09e2-4878-a32e-d791fa1dc9c6 -->

Every call now gives up on time and retries only blips, briefly, with jitter — and the stream underneath handles the long outages slowly.

But minutes-long outages still burn a full deadline per message while adding load to a struggling API. Part 2 notices sustained failure and stops calling for a while, with fallbacks for the calls that can afford them.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]. A breaker with three states, fallbacks, bulkheads, and the same habits for Paystack.

## Related
<!-- bite: e1970bf2-1ef9-4625-a077-81cfbfc26eab -->

- [[backend/frameworks/fastapi/07-more-than-one-service/066-message-brokers-2|Previous: Message Brokers 2]]
- [[backend/frameworks/fastapi/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — deadlines and the `UNAVAILABLE` code this lesson retries on
- [[backend/frameworks/fastapi/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] — backoff with jitter, first taught on outgoing webhooks

## About this lesson
<!-- bite: 8b09124a-f7da-4a4c-8670-a51d74f54fcf -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]] in FastAPI/asyncio idiom, and not run. Adaptations pinned: deadlines are taught in this subject's two native spellings — `timeout=` on `grpc.aio` stub calls (required keyword on every client wrapper, no default to forget) and `httpx.Timeout` per call site / `asyncio.wait_for` for the inner loop — with deadline propagation via `context.time_remaining()` on gRPC and an explicit header convention on HTTP; retries are a hand-built `with_retry` over `grpc.aio.AioRpcError` codes (`UNAVAILABLE`/`RESOURCE_EXHAUSTED` only, 2 retries, 50 ms doubling plus stdlib `random` jitter injectable-seeded for tests), inner retries covering blips while the stream's redelivery (Splitting Out 3 / Brokers 1) is the outer retry — total attempts counted across layers (3 × 3 × 3 = 27 shown in the diagram asserts). Live-check risks: `AioRpcError.code()` shape in the installed grpcio, `wait_for` cancellation cleanliness for in-flight gRPC calls, and jitter distribution under the seeded random generator in tests.
- **Level:** Advanced. Lesson 67, part 1 of 3 on calling other services safely, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers cascading failures and Little's-law load arithmetic, required deadlines (grpc timeouts, httpx timeouts, `asyncio.wait_for`) with propagation, and careful retries with backoff and seeded jitter.
