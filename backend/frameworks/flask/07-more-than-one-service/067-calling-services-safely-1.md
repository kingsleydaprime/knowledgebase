---
id: 81cec814-6420-4e7c-9949-feb9cb1f49eb
---

# Calling Other Services Safely 1: Deadlines and Retries

**Calling another service safely means expecting it to be slow, down, or overloaded at any moment, and making sure that when it is, your service fails quickly and gently instead of hanging, piling on more load, or falling over with it.**

## Before you start
<!-- bite: c4ab8c08-de5e-4371-aa44-1bd5d8331a2d -->

You should have the two services from [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3]] and [[backend/frameworks/flask/07-more-than-one-service/064-splitting-out-a-microservice-4|Splitting Out 4]], with notifications calling the API's `GetContact` and `GetDish` over gRPC, and the `bus/` interface from [[backend/frameworks/flask/07-more-than-one-service/066-message-brokers-2|Message Brokers 2]].

After this lesson you will be able to:

1. Explain how one slow service can take down the services that call it — in threads, in this runtime.
2. Give every call a deadline, and pass the remaining time on to the next call.
3. Retry only what's safe to retry, a limited number of times, with backoff and jitter.

## What calling a service safely means
<!-- bite: f23dd7a0-df25-4f86-95ae-1f8898ef5436 -->

Notifications now calls the API for every message it sends. So what happens to notifications, and to the API's own customers, the day the API takes 4 seconds to answer instead of 5 milliseconds? **Calling another service safely also means proving who you are when you call, and checking who's calling you.** One service calling another is the most common way a small problem becomes a whole-system outage. These three lessons are the set of habits that stop that.

This is part 1 of 3. Here we see why waiting is the enemy, put a deadline on every call, and retry carefully. Part 2 adds a circuit breaker and fallbacks. Part 3 makes services prove who they are.

## Where we stopped
<!-- bite: a92828c7-9eea-438f-b195-3125f3154bf7 -->

Picture lunchtime next Friday:

1. The API is busy, and its database is slow for a minute. `GetContact` normally takes 5 ms; now it takes 4 seconds.
2. Notifications has no deadline on its calls, so each one waits the whole 4 seconds. Its consumer handles messages one at a time per copy, so each copy's thread is parked inside one call.
3. Messages pile up in the stream. Notifications' code, seeing errors when calls finally time out somewhere, retries immediately. Then again.
4. The API, already slow, now gets three times as many `GetContact` calls as usual, from the retries. It slows down more. Customers' order requests on the API, which share the same database and CPU, start timing out too.

Nothing was broken. One database was slow for a minute. But the way notifications *called* the API turned a slow minute into an outage for customers placing orders. That chain reaction is called a **cascading failure**, and it's the classic way distributed systems go down.

And separately, there's the hole Splitting Out 3 left open: anything on the internal network can call `GetContact` and read any customer's email and phone number.

## Think of it like this
<!-- bite: 30ab0310-d581-40b8-8dbf-db16bf9d79a2 -->

Mama sends her boy to the market for tomatoes. She says: "Be back in 30 minutes, whatever happens."

If the tomato seller's queue is long, the boy waits... until 25 minutes, then comes home with whatever he has. He doesn't stand there all day while Mama's stew burns.

If the seller was out of tomatoes this morning, and again at noon, Mama doesn't send him a third time at 12:30. She says "the tomato seller is closed today; use tinned tomatoes", and tries again tomorrow.

And the seller only gives the boy Mama's usual order if he shows Mama's card. A stranger saying "Mama sent me" gets nothing.

The 30 minutes is a deadline. Not sending him a third time is a circuit breaker. Tinned tomatoes are a fallback. The card is service authentication.

**Where the picture stops working.** The boy can see the queue and judge it. A service can't see inside the one it calls; it only sees how long answers take and how often they fail. So everything here is decided from those two numbers.

## Terms used in calling services safely
<!-- bite: b79b1059-d62f-4dc3-a43d-857b98110e26 -->

1. **Cascading failure**: This is when a problem in one service spreads to the services that call it, and then to the services that call *them*.
2. **Deadline**: This is the latest time a caller will wait for an answer. A **timeout** is the same idea written as a duration ("500 ms").
3. **Deadline propagation**: This is passing the remaining time on to the next call, so a service doesn't start work that its caller has already stopped waiting for.
4. **Retry storm**: This is when many callers retry at once, multiplying the load on a service that's already struggling.
5. **Jitter**: This is randomness added to retry waits, so callers don't all retry at the same instant.

## Step 1: why waiting is the enemy — counted in threads
<!-- bite: ddccd3dd-e4c2-492d-a0f5-6a14d3cab794 -->

Every call that's waiting holds something: a slot in the consumer, memory, a database connection, a request that a user is waiting on. In threaded Flask that something is concrete and countable: **a worker thread**, parked inside a blocking call, doing nothing else. Waiting calls pile up faster than you'd think.

If a service gets 100 calls a second and each takes 5 ms, about **half a call** is in progress at any moment. If each takes 4 seconds, **400 calls** are in progress at once, each holding its thread. Same traffic, 800 times the threads, just from slowness. That's why a *slow* dependency is often worse than a *dead* one: a dead one fails quickly and frees everything; a slow one quietly holds it all.

So the rules come down to: **don't wait long, don't wait for things that won't come, and don't make it worse.**

## Seeing what slowness costs
<!-- bite: d0945e69-f085-46da-a807-be3bac6ebc0f -->

The same 100 calls a second, healthy and slow, and how many are waiting at once.

![Little's law at 100 calls a second: calls taking 5 ms leave about half a call in progress at any moment; calls taking 4 seconds leave 400 in progress (100 multiplied by 4), each holding its worker thread and resources: 800 times as much from slowness alone.](../../../images/fl10-inflight.svg)

## Step 2: deadlines everywhere, and passed on
<!-- bite: 31aca367-3ac8-4ea0-8b82-d9de5e04b5a5 -->

gRPC 2 put a deadline on every gRPC call. Now make it a rule in one place. This subject's notifications clients are sync functions on the consumer thread, and every call goes through two helpers in `notifications/clients.py` — one for gRPC, one for the plain HTTP the channel providers speak:

```python
import grpc
import httpx

GRPC_DEADLINE_S = 0.3        # 300 ms: a lookup the consumer is waiting on
HTTP_TIMEOUT = httpx.Timeout(connect=1.0, read=5.0, write=5.0, pool=1.0)


def grpc_call(stub_method, request, *, timeout_s: float = GRPC_DEADLINE_S):
    """One blocking unary call. `timeout=` is required by the caller, never defaulted away."""
    return stub_method(request, timeout=timeout_s)


def http_call(client: httpx.Client, method: str, url: str, **kwargs):
    return client.request(method, url, timeout=HTTP_TIMEOUT, **kwargs)
```

Two Flask-sync facts are pinned in that snippet, both verified in scratch. `httpx.Timeout` must name **all four** phases (connect, read, write, pool) or take a default plus overrides — the two-phase spelling `httpx.Timeout(connect=..., read=...)` raises `ValueError` at construction, which is the kind of error you want at start-up, not mid-lunch. And a read timeout on a sync client raises `httpx.ReadTimeout` after that phase's budget, while a refused connection raises `httpx.ConnectError` — different exceptions for "slow" and "down", which Step 3's retry rule needs.

How long is 300 ms? Look at how long the call normally takes when things are healthy (Observability 2's metrics will tell you exactly), and set the deadline at a few times the slow end of normal. `GetContact` normally takes 5 ms, and on a bad day 50 ms; a 300 ms deadline gives it room without letting a sick API hold the consumer thread for seconds.

**Pass the remaining time on.** Suppose the API's `GetContact` handler itself had to call a third service. If notifications gave it 300 ms and 250 have gone, the API should give the third service at most 50, not a fresh 300. Otherwise it does work nobody's waiting for. On the sync gRPC server, the handler's `context.time_remaining()` returns exactly that remainder in seconds, and a client call made inside the handler takes `timeout=context.time_remaining()`. For HTTP there is no such built-in: the caller sends the remaining budget in a header (`X-Deadline-Ms: 50`), and the receiver turns it into its own `httpx.Timeout(read=...)` — capped by its own maximum, never larger than what arrived.

## Step 3: retry carefully, or not at all
<!-- bite: c4f3265e-7151-4e7f-8993-3c77543df210 -->

Retries fix brief blips: a restart, a dropped connection. They also cause retry storms. So every retry needs four answers:

1. **Is the call safe to repeat?** `GetContact` and `GetDish` only read, so yes. A call that *does* something (charge a card, send a text) is only safe to retry if it's idempotent, with a key, like [[backend/frameworks/flask/04-who-can-do-what/032-idempotency-1|Idempotency 1]].
2. **Is the error worth retrying?** Only temporary ones: `UNAVAILABLE` (gRPC 2 kept that code for exactly this), plus `RESOURCE_EXHAUSTED`. Never `NOT_FOUND`, `INVALID_ARGUMENT` or `PERMISSION_DENIED`: they'll fail the same way every time. Be careful with `DEADLINE_EXCEEDED`: the service was slow, and asking it again may only add load. For HTTP the same rule in httpx types: retry `ConnectError`/`ConnectTimeout`; a `ReadTimeout` means the far side may have done the work already, so only retry when the call carries an idempotency reference (the delivery id every channel send already passes, from Splitting Out 4).
3. **How many times?** Few: two retries at most. Three layers each retrying three times means one failure becomes 27 calls at the bottom.
4. **How long to wait?** A little, growing, with jitter: 50 ms, then 100 ms, each plus a random amount up to the wait again. On the sync path the wait is `time.sleep` on the consumer thread — the thread is parked either way, which is precisely why the waits stay this small.

`notifications/clients.py` (continued):

```python
import random
import time

RETRYABLE_GRPC = {grpc.StatusCode.UNAVAILABLE, grpc.StatusCode.RESOURCE_EXHAUSTED}


def with_retry(attempt, retries: int = 2, base_s: float = 0.05):
    """attempt() -> value, blocking. Retries temporary gRPC failures only."""
    for i in range(retries + 1):
        try:
            return attempt()
        except grpc.RpcError as err:
            if i >= retries or err.code() not in RETRYABLE_GRPC:
                raise
            wait = base_s * (2 ** i)
            time.sleep(wait + random.uniform(0, wait))     # jitter: don't retry in unison
```

And remember the retries we *already* have. The notifications consumer doesn't ack a message whose handler failed, so the stream gives it back later (Splitting Out 3). That's a slow, outer retry, about a minute apart. So the inner retry only needs to cover a blip of a few hundred milliseconds. Two quick retries inside, the stream's slow retry outside, and nothing in between. Count your retries across all layers, every time you add one.

(gRPC can also do retries itself, configured per method in a "service config" given to the client. It's a fine alternative; writing it out here shows what it does.)

## Seeing retries multiply
<!-- bite: 3bf265aa-d9a7-4d20-9f62-122644560cef -->

Why "two retries at most", and why the inner retries only cover a blip.

![Three layers each trying three times turn one request into 27 calls at the bottom service; notifications instead makes at most 3 quick attempts with a 300 ms deadline, waiting about 50 ms then 100 ms plus jitter, and leaves anything longer to the stream, which gives the message back about a minute later: retries counted across all layers, every time one is added.](../../../images/fl10-retry-layers.svg)

## The Python in this lesson
<!-- bite: 638dde47-1c57-46fe-90ab-091a2d54ea24 -->

1. **`httpx.Timeout(connect=1.0, read=5.0, write=5.0, pool=1.0)`**: all four phases named, because the constructor refuses a connect/read-only spelling. The split matters: connect is cheap and should fail fast; read is where a slow provider spends its seconds.
2. **`stub_method(request, timeout=timeout_s)`**: the generated sync stub's deadline kwarg from gRPC 2. On the blocking client the deadline is enforced by the library on this thread — no `asyncio.wait_for` equivalent needed or available.
3. **`context.time_remaining()`**: callable on the sync servicer context; it returns the *caller's* remaining budget, which is deadline propagation in one expression.
4. **`random.uniform(0, wait)`**: jitter as a duration drawn per retry. Every caller that failed together draws independently, so they don't return in unison.

## Your project so far
<!-- bite: f49eedfc-5661-46a7-99de-ab43fb7700a3 -->

```text
mama-put/
└── notifications/
    ├── clients.py                      ← NEW: grpc_call (timeout= required), http_call, with_retry
    └── clients/menu.py · clients/customers.py  ← GetDish/GetContact through with_retry(grpc_call(...))
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 2c84a28b-509b-4248-83e2-8e18ce01cb68 -->

1. **No deadline.** One slow service holds every caller's threads until everything stops.
2. **Retrying everything.** `NOT_FOUND` retried three times is three wasted calls. Retry temporary errors only.
3. **Retries at every layer.** They multiply. Count them all.
4. **Retrying without backoff or jitter.** Everyone retries together and knocks the service over again.
5. **Retrying calls that change things, without a key.** Double texts, double charges.

## Limits and tradeoffs
<!-- bite: 7676973a-bf77-4e06-9190-82aa4c0ca011 -->

1. **A deadline is a budget for one call, not a cure.** 300 ms still parks the consumer thread 300 ms per sick call; Part 2's breaker stops paying that repeatedly.
2. **Inner retries park a real thread.** In an async runtime a sleeping retry costs a task; here `time.sleep` costs the consumer thread for the duration. That is why the waits are measured in tens of milliseconds and the stream owns the long retry.
3. **Jitter spreads load; it does not reduce it.** Three attempts is still three attempts on a down service. Counting attempts across layers is the discipline; jitter only stops them landing as a spike.

## Check your understanding
<!-- bite: 68a91fca-73e0-4496-93e6-7b33d4dfd8d5 -->

Try each one before you open the answer.

1. <!-- q: open id="6762d747" -->
   The API's `GetContact` goes from 5 ms to 4 s. Why can that hurt the API's *own* customers, through notifications?

   <details><summary>Answer</summary>

   Without deadlines, notifications' calls wait the full 4 s each, each parking a consumer thread, and its retries add more calls on top. The API, already slow, gets more load, and since orders share the API's database and CPU, customers' requests slow down and time out too. A cascading failure.

   </details>

2. <!-- q: mcq id="1a269ec5" -->
   A call from notifications fails. Which of these errors should it retry?

   - [x] `UNAVAILABLE`
   - [ ] `NOT_FOUND`
   - [ ] `PERMISSION_DENIED`
   - [ ] `INVALID_ARGUMENT`

   <details><summary>Answer</summary>

   `UNAVAILABLE`, which means "temporary". The others will give the same answer every time, so a retry only wastes a call.

   </details>

3. <!-- q: gap id="8bb4f395" answers="400|four hundred" -->
   A service gets 100 calls a second, and each call takes 4 seconds. About ___ calls are in progress — threads parked — at any moment.

   <details><summary>Answer</summary>

   400 (100 a second × 4 seconds each). At 5 ms each it would be about half a call.

   </details>

4. <!-- q: mcq id="65f6d476" -->
   Notifications calls the API with a 300 ms deadline. After 250 ms, the API's handler needs to call a third service. What deadline should that call get?

   - [x] At most 50 ms (the caller's remaining budget, via `context.time_remaining()`)
   - [ ] A fresh 300 ms
   - [ ] 250 ms
   - [ ] 550 ms

   <details><summary>Answer</summary>

   At most the 50 ms that's left. Notifications stops waiting at 300 ms, so any work after that is work nobody is waiting for. That's deadline propagation.

   </details>

5. <!-- q: open id="ecf3a017" -->
   Three layers of services each make up to 3 attempts. The bottom service is down. How many calls reach it for one request, and how does notifications avoid that?

   <details><summary>Answer</summary>

   27 (3 × 3 × 3). Notifications keeps its quick retries to two (3 attempts in all, waiting about 50 ms then 100 ms plus jitter) and lets the stream's slow retry, about a minute later, handle anything longer, with nothing in between. Count retries across every layer whenever you add one.

   </details>

6. <!-- q: mcq id="4e5037f9" -->
   Why add jitter (a random amount) to each retry wait?

   - [x] So callers don't all retry at the same instant
   - [ ] So the first retry is faster
   - [ ] So the deadline grows
   - [ ] So `NOT_FOUND` gets retried less

   <details><summary>Answer</summary>

   So callers that failed together don't all retry at the same instant and knock the service over again. That's a retry storm.

   </details>

7. <!-- q: exact id="0e349e27" answer="800" -->
   At 100 calls a second, going from 5 ms to 4 s per call multiplies calls in progress by what factor? (400 ÷ 0.5)

   <details><summary>Answer</summary>

   800 times as many calls in progress — 400 threads parked instead of half a call — from slowness alone, at identical traffic.

   </details>

8. <!-- q: mcq id="815d6626" -->
   A developer writes `httpx.Timeout(connect=0.2, read=0.3)` for a provider client. What happens, and when?

   - [x] `ValueError` at construction (start-up): `httpx.Timeout` needs a default or all four phases named
   - [ ] Nothing: unset phases default to the read value silently
   - [ ] A warning on the first slow call
   - [ ] The client falls back to no timeout

   <details><summary>Answer</summary>

   It raises immediately when the `Timeout` is built (verified in scratch). All four phases named — `httpx.Timeout(connect=..., read=..., write=..., pool=...)` — or a default plus overrides. Failing at start-up is the good outcome.

   </details>

9. <!-- q: open id="80600b94" -->
   A channel `send` (a write) times out on read mid-call. The provider may or may not have sent the text. Why is blindly retrying it different from retrying `GetContact`, and what makes it safe here?

   <details><summary>Answer</summary>

   `GetContact` only reads, so a retry is free. The send changed something on the far side maybe; retrying could text Ada twice. It's safe here only because every send carries our delivery id as the provider reference (Splitting Out 4), so the provider can drop the repeat — an idempotency key, the Idempotency 1 rule from the other side.

   </details>

10. <!-- q: mcq id="186b4425" -->
    Why does this subject keep its inner retry waits at 50–100 ms rather than seconds?

    - [x] The wait is `time.sleep` on the consumer thread: seconds of sleep park the consumer for seconds per sick call, and the stream already owns the minute-scale retry
    - [ ] Longer waits raise the deadline automatically
    - [ ] `time.sleep` above 100 ms raises in threaded Flask
    - [ ] The stream ack expires after 100 ms

    <details><summary>Answer</summary>

    In the sync model a retry wait is a parked thread, not a suspended task. Short blips are covered inside (50 ms, 100 ms, jittered); anything longer is the stream's job, minutes later, where parking costs nothing.

    </details>

## Practice
<!-- bite: c7182a4f-9791-4b46-96df-9f7ea4f82040 -->

1. Write the helpers in `clients.py`, and send `GetContact` and `GetDish` through them with a 0.3 s deadline.
2. Test them with a fake gRPC server: a handler that waits 1 second must fail a 0.1 s call in about 0.1 s; `UNAVAILABLE` twice then success gets three calls and a success; `NOT_FOUND` gets exactly one call.

**Done when** with the API paused (`kill -STOP` on its process), each call from notifications fails after about 300 ms instead of hanging, and the tests show a `NOT_FOUND` is never retried.

## Before moving on
<!-- bite: 462b252b-bc09-4c13-bf92-e09d5e56a5d7 -->

Notifications now gives every call a deadline, and retries only what's safe, a little, with jitter.

But when the API is down for minutes, not milliseconds, every call still waits its 300 ms and fails, and every one of them adds load to a service that's already struggling.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]. Stopping calls for a while when a service is unwell, and managing without it when we can.

## Related
<!-- bite: 75f682a7-20f3-426e-a0d7-6dbfe4e247c3 -->

- [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — deadlines and status codes, where they started
- [[backend/frameworks/flask/04-who-can-do-what/032-idempotency-1|Idempotency 1]] — what makes a retry of a write safe
- [[backend/frameworks/flask/07-more-than-one-service/066-message-brokers-2|Previous: Message Brokers 2]]

## About this lesson
<!-- bite: 9c55dad1-e1b5-4d58-9121-fcc8059e58d9 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-1|Calling Safely 1]] in Flask idiom (deadlines as the sync gRPC stub's `timeout=` kwarg on the consumer thread and as all-four-phase `httpx.Timeout` for provider HTTP — the two-phase spelling verified to raise `ValueError` at construction; in-flight calls counted in *threads*, the threaded runtime's concrete form of the same arithmetic (100/s × 4 s = 400, ×800 on the healthy 0.5); retries as a blocking `with_retry` with `time.sleep` + `random.uniform` jitter, waits kept at 50/100 ms because they park a real thread while the stream owns the minute-scale retry; deadline propagation via the sync server's `context.time_remaining()`), and not run as a whole. Verified in scratch while writing: `httpx.Timeout` all-four construction and phase values, `ReadTimeout`/`ConnectError` exception types from a mock transport, and the 27-call multiplication (asserted in the diagram script). The two-service walk (`kill -STOP` the API, watch calls fail at ~300 ms) is queued in LIVE-RUNS. No routes added; pin stays 57.
- **Level:** Advanced. Lesson 67, part 1 of 3 on calling other services safely, in [[backend/frameworks/flask/index|Flask]]. Covers cascading failures and why slow dependencies are worse than dead ones (counted in parked threads here), deadlines on every call through one helper and passing the remaining time on, and when and how to retry (safe operations, temporary errors, few attempts, backoff and jitter, counting retries across layers).
