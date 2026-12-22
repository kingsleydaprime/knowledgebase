---
id: a64df48d-c52d-4914-a151-72b23f8d7c0e
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

**A circuit breaker is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.**

## Before you start
<!-- bite: 3776456e-db54-4cd7-827e-34506e851341 -->

You should have `grpc_call`, `http_call` and `with_retry` from [[backend/frameworks/flask/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1: Deadlines and Retries]].

After this lesson you will be able to:

1. Build a circuit breaker with closed, open and half-open states — thread-safe, because this runtime has threads.
2. Put the breaker and the retries in the right order.
3. Give each call a fallback where one makes sense, and none where it doesn't.
4. Use the same habits for plain HTTP calls, like Paystack's.

## What a circuit breaker is
<!-- bite: 3047d90e-f91d-41cf-9fa1-a69afa86170d -->

Part 1 made every call give up after 300 ms. But when the API is down for minutes, every call still waits its 300 ms and fails, and every one adds load. So how does a caller notice, stop calling for a while, and manage without? A circuit breaker is named after the switch in your house that cuts the power when something goes wrong, before the wires burn.

This is part 2 of 3. We build the breaker, decide what to do when a call fails anyway, and use the same habits for Paystack. Part 3 makes services prove who they are.

## Where we stopped
<!-- bite: 48c2a26e-54b6-447f-a268-fb686a535816 -->

Part 1 gave every call from notifications a deadline and two careful retries. That handles blips. It doesn't handle an API that's down or struggling for minutes, where every call waits for its deadline, fails, and adds load.

## Terms used in this lesson
<!-- bite: 16c4072b-fac8-452d-9a50-4879b589ee12 -->

1. **Circuit breaker**: This is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.
2. **Fallback**: This is what you do instead when a call fails: a default, a cached answer, or "try later".
3. **Bulkhead**: This is a limit on how many calls to one service can be in progress at once, so one slow service can't take up every resource you have. (Named after the walls in a ship that stop one leak from sinking the whole ship.)

## Step 1: the circuit breaker — and this subject's counting rule, stated aloud
<!-- bite: 1d5f7c91-b94b-40ac-b423-a86385c07b61 -->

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

**The counting rule, decided aloud:** this breaker opens after **5 failures within a rolling 10-second window** — the Express sibling's rule, kept. The Axum sibling counts failures *in a row*, which opens just as fast on a hard-down service but stays shut through a steady 50%-failure storm (fail, succeed, fail, succeed… never five in a row, load forever). For a caller whose job is to stop adding load to a struggling service, the window is the honest rule: five sick answers in ten seconds is a sick service, whatever interleaved successes say. There is a library for this shape in other ecosystems; the one below is small enough to understand completely, which is worth a lot when it's deciding whether your service calls another.

Two Flask facts shape the code. The breaker instance is shared by the consumer thread *and* the sender thread (both look up dish names), so its state transitions happen under a `threading.Lock` — the lock the async sibling never needed, because one event loop serialises its callers for it. And the clock is injected (`now=None` means `time.monotonic()`), the Testing 2 fake-clock pattern, so the whole state machine is testable without sleeping.

`notifications/breaker.py`:

```python
import threading
import time


class CircuitOpenError(RuntimeError):
    def __init__(self, name: str):
        super().__init__(f"{name} is unavailable (circuit open)")
        self.name = name


def is_unwell(err: Exception) -> bool:
    """Only failures that say 'the service is sick' count. NOT_FOUND says it is fine."""
    code = getattr(err, "code", None)
    if code is not None:                       # a gRPC error: err.code() -> StatusCode
        try:
            status = code()
        except TypeError:
            status = code
        return str(status).rsplit(".", 1)[-1] in {"UNAVAILABLE", "DEADLINE_EXCEEDED", "INTERNAL"}
    return type(err).__name__ in {"ConnectError", "ConnectTimeout", "ReadTimeout", "CircuitOpenError"} \
        and type(err).__name__ != "CircuitOpenError"


class CircuitBreaker:
    def __init__(self, name: str, *, failures_to_open: int = 5, window_s: float = 10.0,
                 cooldown_s: float = 15.0):
        self.name = name
        self.failures_to_open, self.window_s, self.cooldown_s = failures_to_open, window_s, cooldown_s
        self._lock = threading.Lock()
        self._state = "closed"                 # closed | open | half-open
        self._failures: list[float] = []
        self._opened_at = 0.0
        self._trial_in_flight = False

    @property
    def state(self) -> str:
        with self._lock:
            return self._state

    def run(self, work, *, now: float | None = None):
        now = time.monotonic() if now is None else now
        with self._lock:
            if self._state == "open":
                if now - self._opened_at < self.cooldown_s:
                    raise CircuitOpenError(self.name)
                self._state = "half-open"
            if self._state == "half-open":
                if self._trial_in_flight:
                    raise CircuitOpenError(self.name)
                self._trial_in_flight = True
        try:
            result = work()
        except Exception as err:
            if is_unwell(err):
                self._record_failure(time.monotonic() if now is None else now)
            else:
                with self._lock:               # healthy answer, wrong question: not a trial failure
                    self._trial_in_flight = False
            raise
        with self._lock:
            self._state = "closed"
            self._failures = []
            self._trial_in_flight = False
        return result

    def _record_failure(self, now: float) -> None:
        with self._lock:
            self._failures = [t for t in self._failures if now - t < self.window_s] + [now]
            if self._state == "half-open" or len(self._failures) >= self.failures_to_open:
                self._state = "open"
                self._opened_at = now
                self._trial_in_flight = False
```

In words:

1. **Closed** (normal): calls go through. Failures are counted over the last 10 seconds.
2. Five failures in 10 seconds: **open**. For 15 seconds, every call fails *at once* with `CircuitOpenError`, without touching the network. The API gets a rest, and notifications stops wasting its own threads on calls that will fail.
3. After 15 seconds: **half-open**. Exactly one trial call goes through. If it works, back to closed. If not, open again for another 15 seconds.

Should *every* failure count? A `NOT_FOUND` means the API is working fine and answered "no such customer". Only failures that say the service is unwell count (`UNAVAILABLE`, `DEADLINE_EXCEEDED`, `INTERNAL` on gRPC; connect/read timeouts on HTTP) — that is `is_unwell`, and a `CircuitOpenError` never counts itself.

## Seeing the breaker over time
<!-- bite: ffed3345-77c0-47a0-81cc-b75555ce5738 -->

The breaker from Step 1, run against a minute of an API that goes down and comes back (the diagram script runs this exact breaker over those timestamps before drawing).

![Closed while calls succeed; the fifth failure within 10 seconds opens it, and for 15 seconds every call fails at once without touching the network; then half-open lets exactly one trial call through; it fails, so open again for 15 seconds; the next trial succeeds and the breaker closes.](../../../images/fl10-breaker.svg)

Worked through, second by second: failures land at 0, 2, 4, 6 and 8 seconds — five inside the 10-second window, so the breaker **opens at 8 s**. A call at 20 s (12 seconds into the cool-down) fails at once, no network touched. At 23 s the cool-down is over, one trial call goes through, it fails, and the breaker opens again **until 38 s**. The trial at 38 s succeeds, the failure count clears, and calls flow.

## Step 2: fallbacks, and putting it together
<!-- bite: bfff0e89-dfd4-484e-b5ea-f5b081704333 -->

When a call fails, after deadlines, retries and the breaker, what then? It depends on what the data is for:

1. **The dish name** in "Your jollof rice is ready". Nice to have. If `GetDish` fails, say "Your order 42 is ready". A slightly plainer message is better than a late one.
2. **The customer's phone number.** Essential: we can't send a text without it. No fallback: raise, don't ack, and let the stream retry in about a minute.
3. **Cache what changes rarely.** Dish names change a few times a year. Keep them in notifications' memory for 10 minutes, and many messages won't call `GetDish` at all. Contact details change more and are personal, so don't keep them longer than one message needs.

`notifications/clients/menu.py` (the sync shape; the thread-safety is the point):

```python
import threading
import time


class MenuClient:
    def __init__(self, stub, breaker: CircuitBreaker):
        self._stub, self._breaker = stub, breaker
        self._cache: dict[str, tuple[str, float]] = {}
        self._cache_lock = threading.Lock()

    def dish_name(self, dish_id: int) -> str | None:
        with self._cache_lock:
            hit = self._cache.get(str(dish_id))
            if hit and hit[1] > time.monotonic():
                return hit[0]
        try:
            dish = self._breaker.run(lambda: with_retry(
                lambda: grpc_call(self._stub.GetDish, dish_id)))
        except Exception:                        # noqa: BLE001 - fallback below is the point
            return None                          # the handler words the message without it
        with self._cache_lock:
            self._cache[str(dish_id)] = (dish.name, time.monotonic() + 600)
        return dish.name
```

The order matters: the **breaker outside, the retries inside**. One "call" to the breaker is a whole attempt, retries and all. If the retries were outside the breaker, a single message would count as three failures.

And the **customers client** is the same, without the fallback: on failure it raises, so the message waits in the stream.

## Seeing the layers of one call
<!-- bite: ddff78c1-0e4d-4461-8da2-fbbd51ed4e16 -->

Every call to the API, from the outside in, and why the order matters.

![One dish-name lookup from the outside in: the 10-minute in-memory cache is asked first; on a miss the circuit breaker wraps the retries, which wrap one call with a 300 ms deadline; if it all fails the dish name is None and the message is worded without it; with the retries inside the breaker, one failed message counts as one failure, while retries outside would count it three times.](../../../images/fl10-call-layers.svg)

## Step 2 (continued): bulkheads, in threads
<!-- bite: cc5612d4-82d8-45b3-9ab9-b89a3318c135 -->

One more limit, and in this runtime it is concrete. A threaded process has a fixed number of threads; a slow dependency parking all of them is the outage from Calling Safely 1. So each downstream gets a **bulkhead semaphore** in its client: at most N calls to that service in progress at once (`threading.BoundedSemaphore(4)` around the `with_retry` call), and a fifth caller fails at once with the same "try later" shape instead of queueing behind a sick service. The consumer's one-message-at-a-time loop is already a small bulkhead; the semaphore is what stops the *sender* thread and the *consumer* thread together from spending every thread notifications owns on one provider. Size it from the thread budget: workers × threads per process is the whole pie, and no single dependency should get all of it.

## Step 3: the same habits for HTTP calls
<!-- bite: 2b864be4-815a-42f2-962b-94eaa4ff98c2 -->

Everything above applies to plain HTTP calls too, like Payments and Webhooks 1's calls to Paystack — that client is a sync `httpx.Client` built in the factory:

1. **Deadline**: the `httpx.Timeout(connect=..., read=10.0, ...)` from checkout already bounds each call.
2. **Retries**: only for safe calls. Paystack's `verify` is a read, so a retry is fine; `initialize` creates a transaction, so a blind retry could create two. Payments and Webhooks 1 made each attempt use a new reference, so a retried `initialize` is a new attempt, not a double charge, and the old one simply expires unpaid.
3. **Circuit breaker**: wrap Paystack calls in one. When Paystack is down, `startCheckout` answers at once with this subject's upstream error (502, "payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure.
4. **Fallback**: there's no fallback for taking money. Fail fast and say so clearly.

## The Python in this lesson
<!-- bite: b2c2b480-64f1-4aeb-a229-77878c66a6cc -->

1. **`threading.Lock` around every state read and write**: the breaker is shared between the consumer and sender threads. The lock is held only for the bookkeeping — never while `work()` runs — so concurrent calls still overlap; only the *decisions* serialise.
2. **`now: float | None = None` with `time.monotonic()` inside**: the injected-clock pattern from Testing 2. Tests drive the breaker through seconds of failure and cool-down in microseconds, with no sleeping and no flakiness.
3. **`except Exception` + `is_unwell` before recording**: a healthy `NOT_FOUND` must not count toward opening, and must not strand the half-open trial flag — both branches reset it.
4. **`dict[str, tuple[str, float]]` cache under its own lock**: name plus expiry-instant, read and written under a lock separate from the breaker's, because the two protect different things.

## Your project so far
<!-- bite: 065a3a59-7a9b-426d-8cfc-4d9dd07dd0a1 -->

```text
mama-put/
├── app/payments/paystack.py            ← wrapped in a circuit breaker (clock injected)
└── notifications/
    ├── breaker.py                      ← NEW: CircuitBreaker, closed / open / half-open
    ├── clients/menu.py                 ← breaker(retry(call)), 10-minute name cache, None fallback
    ├── clients/customers.py            ← breaker(retry(call)), no fallback: raise, stream retries
    └── handlers.py                     ← words messages without the dish name when it is missing
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 0dff7b1f-9d71-4523-bf5b-98c8910500c9 -->

1. **Retries outside the breaker.** One attempt counts as several failures.
2. **No fallback, or a fallback that lies.** "Order ready" with the wrong dish is worse than no dish name.
3. **Holding the breaker lock during the call.** That serialises every caller behind one slow call — the lock guards decisions, never the network.
4. **Counting healthy answers.** `NOT_FOUND` five times opens a breaker protecting a perfectly healthy API.

## Limits and tradeoffs
<!-- bite: e2e9d466-bb95-4fec-a34e-c4707d550c8c -->

1. **The window rule has a steady-failure edge it chooses on purpose.** Five failures in 10 seconds opens even if successes interleave; the in-a-row rule the Axum sibling uses would stay closed through a flapping service. Mama Put's callers are consumers with streams behind them, so fast-open on sustained sickness wins here — stated, because the siblings disagree legitimately.
2. **A breaker is per-process memory.** Three copies of notifications each open after their own five failures; the API sees up to three trials' worth of load. That's the standard shape (breakers are local by design), and the cool-down is what bounds it.
3. **Bulkhead semaphores ration threads, they don't create them.** A bulkhead set to the whole thread budget protects nothing; the numbers only mean something against the gunicorn worker/thread count the process actually runs with.

## Check your understanding
<!-- bite: bbee2691-63a5-49e4-a96b-ca82e296085f -->

Try each one before you open the answer.

1. <!-- q: open id="7c781a68" -->
   Why is the circuit breaker outside the retries and not inside?

   <details><summary>Answer</summary>

   So that one attempt (with its retries) counts as one success or one failure for the breaker. With retries outside, every single attempt would count, and the breaker would open three times too quickly.

   </details>

2. <!-- q: open id="5475827e" -->
   The breaker is open. A message arrives that needs the customer's phone number. What happens to it?

   <details><summary>Answer</summary>

   The customers client raises `CircuitOpenError` at once without calling the API. The handler fails, the message isn't acked, and the stream gives it back later. By then the breaker has probably closed, and the text goes out, a bit late.

   </details>

3. <!-- q: mcq id="8851695d" -->
   Failures land at 0, 2, 4, 6 and 8 seconds (window 10 s, cool-down 15 s). A call arrives at 20 s. What happens?

   - [x] It fails at once with `CircuitOpenError`; the breaker opened at 8 s and cools down until 23 s
   - [ ] It goes through as a half-open trial
   - [ ] It retries three times with backoff
   - [ ] The breaker closes because 20 seconds passed

   <details><summary>Answer</summary>

   Open. The fifth failure at 8 s is inside the 10-second window, so the breaker opens at 8 s; at 20 s only 12 of the 15 cool-down seconds have passed, so the call never touches the network.

   </details>

4. <!-- q: mcq id="c119c4cb" -->
   `GetDish` fails while notifications is sending "Your jollof rice is ready". What does it send?

   - [x] "Your order 42 is ready", without the dish name
   - [ ] Nothing, until the API is back
   - [ ] The name of the last dish it saw
   - [ ] An error message to the customer

   <details><summary>Answer</summary>

   "Your order 42 is ready": the same message without the dish name. The name is nice to have, and a slightly plainer message is better than a late one. (A wrong dish name would be worse than none.)

   </details>

5. <!-- q: gap id="a0e158af" answers="5|five" -->
   Our breaker opens after ___ failures within 10 seconds.

   <details><summary>Answer</summary>

   5 failures. Then every call fails at once for 15 seconds.

   </details>

6. <!-- q: open id="5fe7fae3" -->
   Paystack is down. What should `startCheckout` do, and why is there no fallback?

   <details><summary>Answer</summary>

   With Paystack's breaker open, it answers at once with the subject's upstream error (502, "payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure. There's no fallback for taking money: you can't pretend a payment started. Fail fast and say so clearly.

   </details>

7. <!-- q: open id="1e72cda6" -->
   Why does this subject's breaker need a `threading.Lock` when the FastAPI sibling's does not?

   <details><summary>Answer</summary>

   The FastAPI sibling's callers all run on one event loop, which serialises state changes between awaits for free. Here the consumer thread and the sender thread share one breaker instance and can genuinely race: both could see "half-open, no trial" and both send trials. The lock guards the state machine's decisions (never the network call itself), restoring the same one-decision-at-a-time property.

   </details>

8. <!-- q: mcq id="fc90d635" -->
   A flapping API fails, succeeds, fails, succeeds — never five failures in a row, but five failures every 10 seconds. What does this subject's breaker do, and what would the in-a-row rule do?

   - [x] Opens (window rule: 5 failures within 10 s); in-a-row counting would stay closed forever
   - [ ] Stays closed; in-a-row counting would open
   - [ ] Both open at the same moment
   - [ ] Both close: successes reset the count either way

   <details><summary>Answer</summary>

   The window rule opens — sustained sickness is sickness, interleaved successes notwithstanding. In-a-row counting never sees five consecutive failures, so it never opens, and the caller keeps adding load to a flapping service indefinitely. That trade is why the counting rule is stated aloud.

   </details>

9. <!-- q: exact id="e07c766c" answer="38s|38" accept="38 seconds" -->
   The breaker opens at 8 s. The trial at 23 s fails, reopening it for another 15 s. At what second does the next trial happen?

   <details><summary>Answer</summary>

   About 38 seconds: 23 + 15. A call at 37 s still fails at once; the trial at 38 s is the first call allowed through, and its success closes the breaker.

   </details>

10. <!-- q: mcq id="c3be2b93" -->
    `GetContact` answers `NOT_FOUND` five times in 8 seconds. What is the breaker's state, and why?

    - [x] Still closed: only "service is unwell" failures count, and `NOT_FOUND` proves the service answered fine
    - [ ] Open: five failures is five failures
    - [ ] Half-open: the trial succeeded, so it closes next call
    - [ ] Open, but already cooling down

    <details><summary>Answer</summary>

    Closed. `is_unwell` excludes `NOT_FOUND` (and its siblings): the API is healthy and saying "no such customer" — opening a breaker over correct answers would punish a working service and delay receipts for nothing.

    </details>

## Practice
<!-- bite: d078a991-da15-4024-a2ac-f1e62b2f2cda -->

1. Make the breaker count only "service is unwell" errors (`UNAVAILABLE`, `DEADLINE_EXCEEDED`, `INTERNAL`, connect/read timeouts — and never `CircuitOpenError`), and test it with an injected clock.
2. Write `customers.py` with breaker, retries and no fallback.
3. Wrap the Paystack client in a breaker, and make `startCheckout` give a clear upstream error when it's open.
4. Log each breaker state change ("api.menu: closed → open") so Observability 3 can alert on it.

**Done when** pausing the API for a minute makes notifications' breaker open within seconds (and its logs show calls failing at once, not after 300 ms each), resuming the API closes it and every waiting message is sent, and texts still go out worded without the dish name when only `GetDish` fails.

## Before moving on
<!-- bite: db383fcf-b3ad-4dd5-a6ba-d152d44772eb -->

Notifications now stops knocking when nobody answers, and manages without the dish name when it has to. Paystack calls get the same habits.

But the door Splitting Out 3 left open is still open: anything on the internal network can call `GetContact` and read every customer's phone number.

**Next:** [[backend/frameworks/flask/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]]. Service tokens signed by each service, permissions per call, encrypted traffic, and tests that make all of this fail on purpose.

## Related
<!-- bite: acdc9c9f-4433-4eaf-afc3-982824a61b56 -->

- [[backend/frameworks/flask/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] — the Paystack client the breaker now wraps
- [[backend/frameworks/flask/05-what-real-products-need/044-caching-1|Caching with Redis 1]] — caching what changes rarely, on the server side
- [[backend/frameworks/flask/07-more-than-one-service/067-calling-services-safely-1|Previous: Calling Other Services Safely 1]]

## About this lesson
<!-- bite: 27fa25f0-24c7-41cf-9071-a574a6439fc6 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-2|Calling Safely 2]] in Flask idiom (the breaker is a thread-safe class — `threading.Lock` around decisions only, never around the network call, pinned against the FastAPI sibling's lock-free single-loop version; clock injected as `now=` per the Testing 2 pattern so the state machine tests without sleeping; the counting rule is the siblings' **5 failures within a rolling 10-second window**, stated aloud against Axum's in-a-row rule with the flapping-service case as the reason; bulkheads as per-dependency `BoundedSemaphore`s against a countable thread budget), and not run as a whole. Verified in scratch while writing: the breaker algorithm itself, run over the picture's timestamps with a fake clock (opens at 8 s, rejects at 20 s, failed trial at 23 s, closed by the 38 s trial) — the diagram script asserts the same trace before drawing. The two-service walk and the Paystack wrap are queued in LIVE-RUNS. No routes added; pin stays 57.
- **Level:** Advanced. Lesson 68, part 2 of 3 on calling other services safely, in [[backend/frameworks/flask/index|Flask]]. Covers a circuit breaker with closed, open and half-open states (thread-safe, window-counted), putting the breaker outside the retries, fallbacks and caller-side caching, bulkheads as semaphores over the thread budget, and the same habits for HTTP calls to Paystack.
