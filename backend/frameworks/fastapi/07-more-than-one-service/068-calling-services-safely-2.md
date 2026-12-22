---
id: f0696104-3aa3-40b4-9e5c-afa6b04362e1
---

# Calling Other Services Safely 2: Circuit Breakers and Fallbacks

**A circuit breaker is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.**

## Before you start
<!-- bite: 2fc552ef-2f14-4881-bfec-52111b8614a0 -->

You should have the deadline wrappers and `with_retry` from [[backend/frameworks/fastapi/07-more-than-one-service/067-calling-services-safely-1|Calling Other Services Safely 1]].

After this lesson you will be able to:

1. Build a circuit breaker with closed, open and half-open states — and state whose counting rule this subject uses, and why.
2. Put the breaker and the retries in the right order.
3. Give each call a fallback where one makes sense, and none where it doesn't.
4. Use the same habits for plain HTTP calls, like Paystack's.

## What a circuit breaker is
<!-- bite: 63d35c88-0a5b-44bb-ad11-fdd44dedb0fe -->

Part 1 made every call give up after 300 ms. But when the API is down for minutes, every call still waits its 300 ms and fails, and every one adds load. So how does a caller notice, stop calling for a while, and manage without? A circuit breaker is named after the switch in your house that cuts the power when something goes wrong, before the wires burn.

This is part 2 of 3. We build the breaker, decide what to do when a call fails anyway, and use the same habits for Paystack. Part 3 makes services prove who they are.

## Where we stopped
<!-- bite: e13fce1b-818d-4a96-a640-32c1a815dce2 -->

Part 1 gave every call from notifications a deadline and two careful retries. That handles blips. It doesn't handle an API that's down or struggling for minutes, where every call waits for its deadline, fails, and adds load.

## Terms used in this lesson
<!-- bite: edce61c9-1657-4a5b-a469-bfb550f4bc02 -->

1. **Circuit breaker**: This is a switch in the caller that stops calling a service for a while after too many failures, fails at once instead, and then tries again carefully.
2. **Fallback**: This is what you do instead when a call fails: a default, a cached answer, or "try later".
3. **Bulkhead**: This is a limit on how many calls to one service can be in progress at once, so one slow service can't take up every resource you have. (Named after the walls in a ship that stop one leak from sinking the whole ship.)

## Step 1: the circuit breaker — and this subject's counting rule, stated aloud
<!-- bite: de5ae76c-7e57-45fc-88ab-3bb761c383f0 -->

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

One design choice differs between subjects that teach this, and it must be stated rather than inherited silently: **what counts toward opening?** The Axum subject counts failures *in a row*; the Express subject counts failures *within a rolling time window*. **This subject uses the window rule: 5 counted failures within the last 10 seconds opens the breaker.** Why: a service failing steadily at 40% — every fifth call failing, never five in a row — is sick and deserves an open breaker, but in-a-row counting would never trip on it. The window rule catches sustained sickness; the in-a-row rule catches only total failure. (Total failure trips both.) Whatever you choose, write it down in the code next to the constants, because the next reader will otherwise assume the other subject's rule.

`notifications/app/clients/breaker.py`. The counters need no lock: on **one event loop**, coroutines only switch at `await` points, and the state mutations below happen in await-free stretches, so two concurrent calls cannot interleave a read-modify-write. (Threaded or multi-process callers would need a lock — and across *workers*, each process rightly has its own breaker, which is fine: the breaker is per-caller state by design.)

```python
import time
from collections.abc import Callable


class CircuitOpenError(Exception):
    def __init__(self, name: str):
        super().__init__(f"{name} is unavailable (circuit open)")


class CircuitBreaker:
    """5 counted failures within a rolling 10 s window opens it for 15 s. (Window rule — see lesson.)"""

    def __init__(self, name: str, failures_to_open: int = 5, window: float = 10.0,
                 cool_down: float = 15.0, now: Callable[[], float] = time.monotonic,
                 counted=(grpc.StatusCode.UNAVAILABLE, grpc.StatusCode.DEADLINE_EXCEEDED,
                          grpc.StatusCode.INTERNAL)):
        self._name = name
        self._failures_to_open = failures_to_open
        self._window = window
        self._cool_down = cool_down
        self._now = now
        self._counted = counted
        self.state = "closed"
        self._failures: list[float] = []
        self._opened_at = 0.0
        self._trial_in_flight = False

    def _record_failure(self, when: float) -> None:
        self._failures = [t for t in self._failures if when - t < self._window]
        self._failures.append(when)
        if self.state == "half-open" or len(self._failures) >= self._failures_to_open:
            self.state = "open"
            self._opened_at = when

    async def run(self, work):
        now = self._now()
        if self.state == "open":
            if now - self._opened_at < self._cool_down:
                raise CircuitOpenError(self._name)
            self.state = "half-open"
        if self.state == "half-open":
            if self._trial_in_flight:
                raise CircuitOpenError(self._name)
            self._trial_in_flight = True
        try:
            result = await work()
            self.state = "closed"
            self._failures = []
            return result
        except Exception as err:
            if self._is_counted(err):
                self._record_failure(self._now())
            elif self.state == "half-open":
                self.state = "open"            # a trial that *answered* (even with NOT_FOUND) still probes health:
                self._opened_at = self._now()  # the service responded, so treat as recovering one more cycle
            raise
        finally:
            self._trial_in_flight = False

    def _is_counted(self, err: Exception) -> bool:
        return isinstance(err, grpc.aio.AioRpcError) and err.code() in self._counted
```

In words:

1. **Closed** (normal): calls go through. Failures are counted over the last 10 seconds.
2. Five counted failures in 10 seconds: **open**. For 15 seconds, every call fails *at once* with `CircuitOpenError`, without touching the network. The API gets a rest, and notifications stops wasting its own time on calls that will fail.
3. After 15 seconds: **half-open**. Exactly one trial call goes through. If it works, back to closed. If not, open again for another 15 seconds.

Should *every* failure count? A `NOT_FOUND` means the API is working fine and answered "no such customer". Count only failures that say the service is unwell: `UNAVAILABLE`, `DEADLINE_EXCEEDED`, `INTERNAL` — which is what `_counted` encodes. (`AioRpcError` itself is never counted: it aborted the call before the network, so it says nothing about the service.)

There's a library for this in some ecosystems (`opossum` in Node). The one above is small enough to understand completely, which is worth a lot when it's deciding whether your service calls another — and now that you can see every line, you can also see why no lock is needed on one loop.

## Seeing the breaker over time
<!-- bite: 7046ef95-e676-4329-8bef-57d34eee0ecb -->

The breaker from Step 1, run against a minute of an API that goes down and comes back.

![This subject's breaker rule, stated aloud: five failures inside a rolling 10-second window open it (the window rule; Axum's in-a-row counting is that subject's choice, not imported here); for 15 s calls fail at once without touching the network; then exactly one half-open trial: success closes, failure reopens for another 15 s; only UNAVAILABLE/DEADLINE_EXCEEDED/INTERNAL count (a NOT_FOUND means the service answered fine); retries sit inside the breaker so one failed message counts once](../../../images/fa-breaker.svg)

## Step 2: fallbacks, and putting it together
<!-- bite: d6bfa9ab-5ff1-4f29-99f9-bc4d467771ab -->

When a call fails, after deadlines, retries and the breaker, what then? It depends on what the data is for:

1. **The dish name** in "Your jollof rice is ready". Nice to have. If `GetDish` fails, say "Your order 42 is ready". A slightly plainer message is better than a late one.
2. **The customer's phone number.** Essential: we can't send a text without it. No fallback: throw, don't ack, and let the stream retry in a few minutes.
3. **Cache what changes rarely.** Dish names change a few times a year. Keep them in notifications' memory for 10 minutes, and many messages won't call `GetDish` at all. Contact details change more and are personal, so don't keep them longer than one message needs.

```python
class MenuClient:
    def __init__(self, stub, auth, breaker: CircuitBreaker):
        self._stub = stub
        self._auth = auth
        self._breaker = breaker
        self._names: dict[int, tuple[str, float]] = {}

    async def dish_name(self, dish_id: int) -> str | None:
        cached = self._names.get(dish_id)
        if cached and cached[1] > time.monotonic():
            return cached[0]
        try:
            dish = await self._breaker.run(lambda: with_retry(
                lambda: self._stub.GetDish(menu_pb2.GetDishRequest(id=str(dish_id)), timeout=0.3,
                                           metadata=self._auth.metadata("menu:read"))
            ))
            self._names[dish_id] = (dish.name, time.monotonic() + 600)
            return dish.name
        except Exception:
            return None            # the handler words the message without it
```

The order matters: the **breaker outside, the retries inside**. One "call" to the breaker is a whole attempt, retries and all. If the retries were outside the breaker, a single message would count as three failures.

And the **customers client** is the same, without the fallback: on failure it throws, so the message waits in the stream.

## Step 2 (continued): bulkheads
<!-- bite: 412c9ff9-d6d2-4ea8-aa6f-fc8670c0797a -->

One more limit, and we already have it.

The consumer reads `count=10` messages at a time and handles them one after another, so at most a handful of calls to the API are ever in flight from each copy. That's a bulkhead already. If one service ever calls several others in parallel, give each its own small limit — an `asyncio.Semaphore` per dependency is the native spelling (`async with semaphore:` around the call) — so one slow dependency can't use up every slot. Semaphores on one loop need no lock either: `acquire`/`release` are await-free in their fast paths.

## Step 3: the same habits for HTTP calls
<!-- bite: cc4a3ef8-709e-4328-ab37-960c9f16a220 -->

Everything above applies to plain HTTP calls too, like Payments and Webhooks 1's calls to Paystack:

1. **Deadline**: `httpx.Timeout(10.0)` was already on the client.
2. **Retries**: only for safe calls. Paystack's `verify` is a read, so a retry is fine; `initialize` creates a transaction, so a blind retry could create two. Payments and Webhooks 1 made each attempt use a new reference, so a retried `initialize` is a new attempt, not a double charge, and the old one simply expires unpaid.
3. **Circuit breaker**: wrap Paystack calls in one. When Paystack is down, `start_checkout` answers 502 at once ("payments are briefly unavailable") instead of making every customer wait 10 seconds for the same failure.
4. **Fallback**: there's no fallback for taking money. Fail fast and say so clearly.

## The Python in this lesson
<!-- bite: 2660e446-6b2e-4ccd-9cd5-d1dfd824a696 -->

1. **Await-free mutation stretches**: the reason no lock exists in `CircuitBreaker`. Coroutines switch only at `await`; state changes between awaits are atomic on one loop. The comment in code says so, because the *next* reader (or a threaded port) must not break the invariant silently.
2. **`now: Callable[[], float] = time.monotonic` injected**: the breaker tests with a fake clock (advance 15 s without sleeping) — Testing 1's `FakeClock` habit at function scale.
3. **`self.state` as a plain attribute**: readable by tests and logs, writable only inside the class by convention. (Python has no enforced privacy; the convention plus the completeness tests carry it.)
4. **`asyncio.Semaphore` as the bulkhead**: `async with sem:` bounds concurrent calls per dependency with no threads and no queue machinery.
5. **Breaker-outside-retry-inside**: one breaker run() wraps the whole `with_retry(...)` attempt, so failure counting is per *logical call*, not per wire attempt.

## Your project so far
<!-- bite: b4b89e84-4ffc-44e5-bda3-751b6a12964a -->

```text
mama-put/
└── notifications/
    └── app/
        └── clients/
            ├── breaker.py        ← NEW: window-rule breaker (5/10 s opens, 15 s cool-down, counted codes only)
            ├── menu.py           ← dishName: 10-min cache → breaker → retries → deadline; fallback None
            └── customers.py      ← same layers, no fallback: failure throws, stream retries
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a0d8f097-adb7-4d03-b2b9-92bd5fb7867b -->

1. **Counting every error.** A `NOT_FOUND` opens the breaker for a healthy service. Count only "service is unwell" codes.
2. **Retries outside the breaker.** One message counts as three failures; the breaker opens during brief blips it should ride out.
3. **A breaker with no equilibrium.** Cool-down too short flaps; make the trial single-flight (half-open admits exactly one).
4. **Fallbacks where correctness matters.** Phone numbers have no fallback. Plainer wording does.
5. **Assuming the other subject's counting rule.** In-a-row vs in-window is a *choice*; this subject's is the window, written in the class docstring. Check any ported breaker for which one it implements.

## Check your understanding
<!-- bite: 82717597-9f30-48f1-b376-b27e6aa0d267 -->

Try each one before you open the answer.

1. <!-- q: exact id="153d01ae" answer="5" -->
   This subject's breaker opens after how many counted failures within the window? (Answer with the number.)

   <details><summary>Answer</summary>

   5 failures within a rolling 10-second window (cool-down 15 s). That's the window rule — stated aloud because Axum's subject counts in-a-row instead; the choice is this subject's, not imported.

   </details>

2. <!-- q: mcq id="b28c6ed8" -->
   Calls fail steadily: every fifth call returns `UNAVAILABLE`, never five in a row. In-a-row counting never opens. What does this subject's window rule do?

   - [x] Opens within about 10 seconds: five counted failures fall inside the window
   - [ ] Also never opens; the rules agree here
   - [ ] Opens only if a sixth arrives
   - [ ] Needs a restart to notice

   <details><summary>Answer</summary>

   Opens. Sustained 20% failure puts five counted failures inside any 10-second window at this call rate, which is why the window rule was chosen: it catches steady sickness, not just total failure.

   </details>

3. <!-- q: open id="677900af" -->
   Why does `CircuitBreaker` use no lock, and when would that stop being true?

   <details><summary>Answer</summary>

   On one event loop, coroutines switch only at `await` points, and every state mutation here happens in await-free stretches — so no read-modify-write can interleave. It stops being true the moment the code runs on multiple threads (or the breaker is shared across processes, where each process rightly keeps its own).

   </details>

4. <!-- q: mcq id="863e8ffa" -->
   Retries are placed *inside* the breaker. One logical call fails all 3 attempts. How many failures does the breaker record?

   - [x] 1
   - [ ] 3
   - [ ] 0 (retries hide failures)
   - [ ] 2

   <details><summary>Answer</summary>

   1. The breaker wraps the whole retrying attempt as one logical call. Outside placement would count the same message three times and open the breaker on single blips.

   </details>

5. <!-- q: open id="0b2b73b4" -->
   `GetDish` fails for a "ready" text; `GetContact` fails for the same text. What does each handler do, and why the difference?

   <details><summary>Answer</summary>

   Dish name: falls back to "Your order 42 is ready" (and a 10-minute cache usually avoids the call). Phone number: throws, no ack, the stream retries later — without a number there is no text to send, and no acceptable fallback exists.

   </details>

## Practice
<!-- bite: 52a1e704-beeb-4db0-8b6e-312f8a7e0624 -->

1. Implement the breaker with a fake clock: 5 failures in-window open it, calls fail at once, one trial after 15 s, success closes, failure reopens.
2. Wrap both clients breaker-outside-retry-inside; give `GetContact` no fallback and `GetDish` the cache-plus-None fallback.
3. Add a bulkhead `asyncio.Semaphore` around a parallel fan-out in a scratch client and watch the in-flight count cap.

**Done when** the fake-clock walk opens/closes exactly as the diagram shows; a `NOT_FOUND` storm never opens the breaker; one failed message counts once; and stopping the API makes notifications fail fast (breaker open, logs quiet) instead of piling up 300 ms waits.

## Before moving on
<!-- bite: c64a9c5d-ef5d-4dac-ac2b-51c975693f56 -->

Notifications now calls the API briefly, carefully, and stops entirely while the API is down — with plainer messages where a name is optional and hard retries where it isn't.

But careful is not the same as *known*. The API still answers anyone who can reach its gRPC port, including reading customers' phone numbers. Part 3 makes services prove who they are.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3: Who's Calling?]]. Short-lived service tokens per service, scopes per call, TLS, and testing failure on purpose.

## Related
<!-- bite: adfc57ce-6209-42e6-aa05-2a1b23952878 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/067-calling-services-safely-1|Previous: Calling Other Services Safely 1]]
- [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — semaphores and claims, the same one-loop concurrency habits

## About this lesson
<!-- bite: 6c24b938-8e24-4845-a915-b91678659cdc -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] in FastAPI/asyncio idiom, and not run. Adaptations pinned: the breaker is a hand-built async class whose **counting rule is stated aloud as this subject's choice — 5 counted failures within a rolling 10-second window (Express's rule), cool-down 15 s, single half-open trial** — explicitly *not* Axum's in-a-row counting, with the steady-40%-failure case as the stated reason; only `UNAVAILABLE`/`DEADLINE_EXCEEDED`/`INTERNAL` count (`NOT_FOUND` proves the service answered). No lock is used and the reason is taught (await-free mutation stretches on one loop; thread/process sharing would need one). Fallbacks are per-call-site (dish name: cache + None; phone number: none), retries sit inside the breaker, bulkheads are `asyncio.Semaphore`s, and the same habits wrap the Paystack `httpx` client. Live-check risks: fake-clock breaker walk timing, half-open single-trial behaviour under concurrent callers, `AioRpcError` code extraction in the installed grpcio, and semaphore fairness under contention.
- **Level:** Advanced. Lesson 68, part 2 of 3 on calling other services safely, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the three-state circuit breaker with this subject's window-counting rule stated aloud, breaker-outside-retry-inside ordering, per-call fallbacks, semaphore bulkheads, and applying the same habits to Paystack over HTTP.
