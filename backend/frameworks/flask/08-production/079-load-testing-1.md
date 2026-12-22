---
id: 7571fcf7-edb8-4455-a1f8-8d15c280356c
---

# Load Testing 1: k6 and the Lunch Rush

**Load testing is sending your system the traffic you expect (and a bit more), in a place where breaking it is safe, to learn where it bends and where it breaks, with pass/fail thresholds written down before the run.**

## Before you start
<!-- bite: 24803346-3219-4005-9427-f27fc42e8985 -->

You should have the whole system from [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]] running through the gateway, metrics from [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]], and the thread-occupancy gauges from [[backend/frameworks/flask/08-production/078-profiling|Profiling]].

After this lesson you will be able to:

1. Set up a safe load environment: a copy of the system, a fake Paystack, console channels, seeded data.
2. Write smoke and visit tests with thresholds written down *before* the run, in this subject's plain threaded Python generator.
3. Send a lunch rush as an **arrival rate**, and read the results against Prometheus.

## What load testing is
<!-- bite: dec4792e-050b-4bc1-8392-41d40c4c53f3 -->

Mama's lunch rush is real traffic, and it arrives whether our server is ready or not. So how many visits a second can Mama Put actually take, and how would we know before customers do? Load testing is not "hammer it and see". The thresholds come first; the run just answers them.

This is part 1 of 2. Here we build the safe place, write the smoke test and the lunch rush. Part 2 finds the exact cliff, survives a spike, soaks overnight, and loads the chat.

## Where we stopped
<!-- bite: b8ddcbad-110c-4ffe-802b-84c5cfa9908c -->

Every measurement so far came from one request at a time on a laptop. Lunchtime is thousands of them at once, sharing 16 worker threads, one pool of 10 Postgres connections **per worker process**, and one kitchen limit that counts plates across all of them. The numbers that will actually break are the ones nobody has measured under concurrency: thread occupancy, pool waits, the outbox backlog.

## Think of it like this
<!-- bite: 6a25084e-8f07-4eee-8507-98ac1a8a4829 -->

Mama doesn't wait for the December rush to discover her pot is too small. She cooks for 500 people the day before, times everything, and writes down what ran out first: the pot, the plates, the gas, or Mama herself.

A load test is that practice service. The thresholds are the recipe written first: if the jollof is late, the test failed, whatever the excuse.

**Where the picture stops working.** Mama's practice cooks real food that real people then eat. A load test's traffic is synthetic, which is exactly why it must be shaped like real traffic (arrival rates, think time, mixes), or it measures a rush that will never happen.

## Terms used in this lesson
<!-- bite: 8ce7e843-0061-4dad-9697-1e03d9bf9710 -->

1. **Virtual user (VU)**: This is one simulated customer in the generator, running your visit script on its own thread.
2. **Arrival rate**: This is how many *new* visits start per second, whatever earlier ones are doing. The **open model**.
3. **Closed model**: This is a fixed number of threads looping on their own pace. It lies under slowness (Step 6).
4. **Threshold**: This is a pass/fail rule written into the test before the run (`p95 menu < 300 ms`), evaluated when the run ends; a failed threshold exits non-zero.
5. **Think time**: This is the `sleep` between a simulated customer's requests, the human reading the menu.

## Step 1: a safe place to test
<!-- bite: a65ecf3d-0bb3-40d5-838e-3040faea3aaf -->

A load test is a lot of real requests. Before writing one, decide **where** they go, and what they must never touch.

1. **Never production.** A load test is a controlled attack on yourself. It goes to a copy of the system: the whole stack (API, worker, notifications, gateway, Postgres, both Redis) on a machine like production's. Production Config and Docker 3 assembles that stack in Compose; the load environment is the same file with test settings (below).
2. **Never the real Paystack.** Thousands of checkout requests to Paystack's test API would be rude, rate-limited, and would measure Paystack's speed instead of ours. Payments and Webhooks 1's client factory hardcodes `https://api.paystack.co` today, so the load environment first makes one honest change: `create_paystack_client(secret_key, base_url)` reads `PAYSTACK_BASE_URL` from the environment (default the real address), and the load copy points it at a fake. Config formalises this properly in Production Config and Docker 1; here it is a recorded load-environment edit.
3. **Never real messages.** Notifications uses the console channels from Splitting Out a Microservice 4, so 66,000 visits don't send real SMS.
4. **Your laptop's numbers are for comparing, not for promising.** When the generator and the whole system share one laptop, they fight for the same CPU (and in this subject, the same GIL habits). Use laptop runs to compare one change against another; use a separate load machine to say "we handle 40 visits a second".

The fake Paystack is a tiny second Flask app in the load environment (`load/fakes/paystack.py`), started beside the stack in a threaded server, answering like Paystack after a realistic pause. Threaded, so its 300 ms sleep holds one of *its* threads, the way the real service behaves for us:

```python
import secrets
import time

from flask import Flask

app = Flask("fake-paystack")


@app.post("/transaction/initialize")
def initialize():
    time.sleep(0.3)                 # Paystack takes a few hundred ms; so do we
    reference = f"fake-{secrets.token_hex(6)}"
    return {
        "status": True, "message": "Authorization URL created",
        "data": {"authorization_url": f"https://checkout.example/{reference}",
                 "access_code": reference, "reference": reference},
    }
```

(Why a second app and not a test double? Because the load test exercises the *real* client over a real socket: `httpx` timeouts, the factory-built client, the works. A fake transport would measure our test harness instead. The test-client fakes from Testing 1 remain the unit-test tool; load tests want the network included, honestly.)

## Step 2: test data and the test's own settings
<!-- bite: 0ca4e5c1-e535-4feb-bd96-866fed01d9f5 -->

The test needs customers to log in as, and dishes that don't run out.

1. **Customers**: `load/seed.sql` inserts 500 customers, `load-0001@mamaput.test` to `load-0500@mamaput.test`, all with the same password hash (made once with Authentication 1's argon2 hasher in a one-off script), so seeding doesn't spend minutes hashing.
2. **Dishes**: the seed sets `portions_left = 1000000` on every dish. A test that sells out in the first minute measures the sold-out answer, not the order path.
3. **The kitchen limit** from Transactions and Isolation 2 (30 plates waiting) lives in the order path's Serializable check in this subject, not in a setting yet. The load environment's copy raises it, recorded in `load/README.md`, because we're measuring how many orders the **software** can take across Mama's planned branches, not how fast one pot cooks. Production Config and Docker 1 makes such values settings properly.
4. **The rate limits** from Security 1, now shared at the gateway, would stop a test that comes from one address after 600 requests in 15 minutes. The load environment's gateway gets a higher general limit. Never change the login limit, though: the test logs in only once per customer (Step 4), so it never needs to.

Write these down in `load/README.md`. A load result means nothing unless you know what it ran against.

## Step 3: the generator, and a smoke test
<!-- bite: cecdac1d-ae1f-4223-a349-a647e224b8b6 -->

The standard load tool is **k6** (Grafana Labs): tests in JavaScript, thousands of virtual users, arrival-rate executors built in. It is named here as the ecosystem standard, and this subject runs its rises in plain Python instead, for reasons stated aloud: every other executable in this course is a plain Python script with asserts and no pytest (Testing 1's choice), a Python generator needs no second language or tool download to read, review, or run in scratch, and sync threads with one `httpx.Client` per thread are exactly the client shape the system itself uses. The *models* (open vs closed, thresholds first, named routes) are identical either way; only the harness differs.

`load/gen.py` holds both models. Its visit, thresholds and percentile helper are the whole lesson in one file, so here they are in full:

```python
import math
import random
import threading
import time
import uuid

import httpx

BASE = "http://127.0.0.1:8080"          # the gateway: the one door, as in production
LOAD_PASSWORD = "load-test-password"
results = []                            # (name, millis, status)
results_lock = threading.Lock()
dropped = 0


def percentile(vals, p):
    if not vals:
        return 0.0
    ordered = sorted(vals)
    idx = max(0, math.ceil(p / 100 * len(ordered)) - 1)   # nearest-rank
    return ordered[idx]


def login_pool(client):
    pool = []
    for i in range(1, 51):
        email = f"load-{i:04d}@mamaput.test"
        r = client.post(f"{BASE}/auth/login", json={"email": email, "password": LOAD_PASSWORD})
        r.raise_for_status()
        pool.append(r.json()["data"]["access_token"])    # read-only afterwards: thread-safe to share
    return pool


def visit(pool):
    # one sync client per thread: connections return to this thread's pool, nothing shared
    with httpx.Client(timeout=10.0) as client:
        me = random.choice(pool)
        auth = {"Authorization": f"Bearer {me}", "Content-Type": "application/json"}

        def timed(name, fn):
            t0 = time.perf_counter()
            r = fn()
            with results_lock:
                results.append((name, (time.perf_counter() - t0) * 1000, r.status_code))
            return r

        menu = timed("menu", lambda: client.get(f"{BASE}/v2/menu"))
        if menu.status_code != 200:
            return
        dish = random.choice(menu.json()["data"])
        time.sleep(2 + random.random() * 4)               # reading the menu
        timed("dish", lambda: client.get(f"{BASE}/v2/menu/{dish['id']}"))
        time.sleep(1 + random.random() * 2)
        if random.random() >= 0.25:                       # 3 in 4 only look
            return
        order = timed("order", lambda: client.post(
            f"{BASE}/orders", json={"dish_id": dish["id"], "quantity": 1},
            headers={**auth, "Idempotency-Key": str(uuid.uuid4())}))
        if order.status_code != 201:
            return
        order_id = order.json()["data"]["id"]
        timed("pay", lambda: client.post(
            f"{BASE}/orders/{order_id}/payments", json=None,
            headers={**auth, "Idempotency-Key": str(uuid.uuid4())}))
        for _ in range(2):                                # "is my food ready?"
            time.sleep(5)
            timed("order-status", lambda: client.get(
                f"{BASE}/orders/{order_id}", headers=auth))
```

Three habits in there:

1. **Every request has a `name`.** `/orders/42` and `/orders/43` must count as one route, `order-status`, exactly like Observability 2's route label. (Note the paths: menu is versioned in this subject, orders were mounted once, unversioned, from the start, so the generator uses both shapes honestly.)
2. **`sleep` is the customer thinking.** Without it, each visit would hammer the server in a few milliseconds, which no human does.
3. **Each order gets a new idempotency key**, as the real app does for each new tap (Idempotency 1).

The tokens come from `login_pool`, run once before the test: 50 logins, tokens shared read-only across threads. Logging in on every visit would make the test mostly measure argon2 (Load Testing 2 does that on purpose).

The **smoke test** is the closed model at its smallest: one thread, a handful of visits, every important route once, thresholds `checks == all 200s`. Run it after every change to a load test, and before every bigger run. If one thread gets errors, fifty will only make it harder to see why. The same file runs it:

```python
def smoke(pool):
    visit(pool)
    bad = [r for r in results if r[2] >= 400]
    assert not bad, f"smoke failed: {bad[:3]}"
    print(f"smoke ok: {len(results)} requests, all under 400")


def closed(pool, threads=8, seconds=60):
    stop = time.time() + seconds

    def worker():
        while time.time() < stop:
            visit(pool)

    ts = [threading.Thread(target=worker) for _ in range(threads)]
    for t in ts: t.start()
    for t in ts: t.join()
```

## Step 4: the lunch rush, as an arrival rate
<!-- bite: 26e2646b-5fa3-4e3d-8ceb-c4db095817ba -->

The rush needs the **open model**: new visits *start* at a rate, whatever earlier ones are doing. A scheduler thread owns the rate; a semaphore owns the in-flight cap; visits that cannot start are counted as dropped, which is this generator's `dropped_iterations`:

```python
def open_rush(pool, stages, max_inflight=500):
    # stages: ramp 0->40/s over 600 s, hold 40/s for 1200 s, fall to 0 over 300 s
    global dropped
    gate = threading.Semaphore(max_inflight)
    started = time.time()

    def rate_at(t):
        if t < 600: return 40 * t / 600
        if t < 1800: return 40.0
        return max(0.0, 40 * (1 - (t - 1800) / 300))

    def run_visit():
        try:
            visit(pool)
        finally:
            gate.release()

    while True:
        t = time.time() - started
        if t >= 2100:
            break
        if gate.acquire(blocking=False):
            threading.Thread(target=run_visit, daemon=True).start()
        else:
            dropped += 1
        time.sleep(1.0 / max(rate_at(t), 0.5) / 10)      # schedule in tenths of a visit
```

Spawning a thread per visit is the honest Python shape of an open model, with its limit stated: threads are not free (each carries a stack and the sleeper holds it through think time), which is why the semaphore cap exists and why `dropped` must be zero for a pass. k6's virtual users are cheaper per unit; the arithmetic below is what decides the cap either way.

Why 500 in-flight for 40 visits a second? Each visit takes about 12 seconds (the sleeps plus the requests). If 40 visits start every second and each lasts 12, about 40 × 12 = 480 are in progress at any moment, and each needs a thread. If the generator runs out, it can't start visits on time, and counts them in `dropped`. That check (assert `dropped == 0` at the end) makes sure a failing **test** doesn't pass itself off as a passing **system**.

Thresholds, written before the run, evaluated by the generator at the end (non-zero exit on any failure):

```python
THRESHOLDS = {           # (p95 ceiling ms) per route name; failures under 1%
    "menu": 300, "order": 800, "pay": 1500,   # pay includes the fake Paystack's 300 ms
}
```

(The access tokens live 15 minutes and this test runs 35. In `visit`, refresh a token when a request gets 401, or keep the test under 15 minutes. Load Testing 2's token handling does this properly.)

## Seeing the rush
<!-- bite: f0b26294-e32f-4f31-8708-596bddbd01c6 -->

The shape the test sends, and the arithmetic behind its totals.

![The lunch rush generator shape: visits a second rise from zero to forty over ten minutes, hold at forty for twenty minutes, and fall to zero over five, for sixty six thousand visits in all, peaking at ten orders a second because one visit in four orders, with about four hundred eighty visits in flight at the peak so the generator pre-allocates five hundred threads.](../../../images/fl11a-lunch-shape.svg)

## Step 5: why an arrival rate, not a number of threads
<!-- bite: e34ab690-a32c-47da-adb7-2f7e5e27c249 -->

The easy way to write a load test is "8 threads, each looping as fast as they can". That's the **closed model**, and it lies in a particular way: when the server slows down, each thread waits longer for its answer, so it sends fewer requests. The test backs off at exactly the moment the server is struggling. This failure has a name worth knowing, **coordinated omission**: the slow responses are omitted from the offered load, so the queue that should form never does, and the report looks calm.

Ten looping threads send 10 ÷ 0.25 s = 40 requests a second while answers take 250 ms, but only 10 ÷ 2 s = 5 a second when answers take 2 s, so the test eases off just when the server struggles. An arrival rate (open model) keeps sending 40 a second, like real customers who don't know the server is slow.

The closed model's report would say "5 requests a second, all answered", and look fine. Real customers on their phones don't know the server is slow. They keep arriving, 40 a second, and a queue builds. The arrival rate keeps arriving, so the queue shows up in the test, where you want to see it.

Scratch honesty, labelled as scratch: while writing this lesson, the generator's two models were run against a tiny threaded dev server on this laptop (a menu echo and a 120 ms sleeper, not the full stack, not the pinned Postgres). The closed counts backed off in the slow direction (fewer completions in a fixed window when answers slowed), and percentiles computed as the code above computes them. Those laptop latencies are shape checks only; the thresholds in Step 4 are the lesson's targets for the full load environment, to be confirmed there, and the official numbers are queued (see About this lesson).

## Step 6: reading the results, thread occupancy first
<!-- bite: c834587f-67b7-4202-aec9-81e3096c8409 -->

When the test ends, the generator prints each threshold with its measured p95 and a pass/fail, per route name, and exits non-zero if any failed. A run is a **pass** only if every threshold passed *and* `dropped == 0`.

But the summary only says what the customers saw. **Why** is in Prometheus, during the run. Watch, side by side:

1. Observability 2's **RED** graphs, per route;
2. **Thread occupancy** (`worker_threads_in_use` from Profiling), *per worker process*: if one worker pins at its thread count, its customers queue while the fleet mean looks fine. In this threaded subject, occupancy (and its GIL-mate inflation inside that worker) is the first overload signal, ahead of any pool graph, because a saturated worker's threads are the cliff's edge. There is no loop to lag.
3. The **pool**: `db_pool_waiting` above zero for long means the 10 connections per worker from Data with PostgreSQL 2 are the bottleneck;
4. **Postgres**: `pg_stat_activity` for active queries, and slow queries;
5. The **outbox backlog** from Observability 2: if events pile up, the relay can't keep up with the orders.

Then write it down in `load/RESULTS.md`: the date, the commit, where it ran, the settings changed for the test, each threshold's number, and one sentence on what was busiest. Next month's run is only useful if you can compare it with this one.

## The Python in this lesson
<!-- bite: 22e63e42-ff22-405c-a8a5-c7b52ffd901a -->

This generator is plain Python, so its moving parts are worth naming:

1. **One `httpx.Client` per thread**: sync clients are not shared across threads here; each visit thread owns its client and its connection pool for its lifetime. Sharing one client would need its own thread-safety story for no gain, and per-thread clients keep connection counts predictable.
2. **A semaphore as the in-flight cap**: `threading.Semaphore.acquire(blocking=False)` is the open model's admission test. Full means the *generator* is saturated (count it in `dropped`), never a silent queue inside the harness that would reintroduce coordinated omission by the back door.
3. **Nearest-rank percentiles**: `ceil(p/100 × n)`-th value, computed from every recorded duration. The same definition the diagram script asserts (157.6 ms average against a 2 s p95 on the rigged distribution), so the lesson's arithmetic and the generator's reports agree by construction.
4. **Little's law is runtime-independent**: in-flight = arrival rate × time-in-system (40 × 12 ≈ 480). The threaded server changes *where* waiting shows up (thread occupancy, pool waits), never this arithmetic.
5. **Tokens shared read-only**: the login pool is built once and only read afterwards, which is thread-safe without a lock in CPython. The results list, by contrast, is appended under a lock, because appends from 500 threads are exactly where you do not improvise.

## Your project so far
<!-- bite: b4f154fe-c7de-4ddc-8315-b18e52366710 -->

```text
mama-put/
└── load/
    ├── README.md            ← NEW: what the load environment is, settings changed, how to run
    ├── RESULTS.md           ← NEW: every run's numbers, written down
    ├── seed.sql             ← NEW: 500 customers, portions_left = 1000000
    ├── fakes/paystack.py    ← NEW: tiny threaded Flask fake (300 ms pause, real socket)
    └── gen.py               ← NEW: smoke (closed), rush (open arrival rate), thresholds first
    (system changes: PAYSTACK_BASE_URL on the client factory; kitchen limit raised in the load copy only)
```

Only the new files are shown. The system itself gains one setting and one raised limit in the load environment.

## Common mistakes
<!-- bite: c6305759-ce33-40c4-8336-1224e7361fba -->

1. **Testing production, or real Paystack.** A load test is a controlled attack; it goes on a copy, against fakes, with console channels.
2. **Closed-model rushes.** Looping threads back off exactly when the server struggles (coordinated omission), and report success. Arrival rates for the rush, always.
3. **No thresholds, or thresholds invented after.** Write pass/fail first (`menu p95 < 300 ms`), or every result looks fine.
4. **No think time.** A visit with no sleeps is a hammer, not a customer.
5. **Ignoring `dropped`.** If the generator itself couldn't start visits on time, the test measured the generator, not the system.
6. **Not writing results down.** An unwritten run can't be compared, and uncompared numbers are decoration.

## Check your understanding
<!-- bite: 6513c32c-2b96-4a55-9d04-171fabeacd74 -->

Try each one before you open the answer.

1. <!-- q: exact id="2d986af8" answer="66000" accept="66,000" -->
   The rush ramps to 40 visits/s over 10 min, holds 20 min, falls over 5 min. How many visits in all? (10 min avg 20/s, hold 40/s, 5 min avg 20/s.)

   <details><summary>Answer</summary>

   66,000: 600 × 20 + 1,200 × 40 + 300 × 20 = 12,000 + 48,000 + 6,000 = 66,000 visits, peaking at 40 ÷ 4 = 10 orders a second.

   </details>

2. <!-- q: open id="361bdca9" -->
   Why cap in-flight visits at 500 for a test peaking at 40 visits/s, and what does a non-zero `dropped` count mean?

   <details><summary>Answer</summary>

   Each visit lasts about 12 s (sleeps plus requests), so at 40 arrivals/s about 40 × 12 = 480 visits are in flight at once, and each holds a thread. Cap below that and the generator itself saturates: `dropped > 0` means visits never started, so the run measured the harness, not the system, and cannot pass.

   </details>

3. <!-- q: mcq id="7ba52d83" -->
   A closed-model test (10 looping threads) reports "5 requests/s, all answered" while the server is struggling. Why is that report misleading?

   - [x] When answers take 2 s, the same 10 threads can only send 10 ÷ 2 = 5/s: coordinated omission, the test backed off exactly when the server struggled; real customers keep arriving
   - [ ] Percentiles round down
   - [ ] The thresholds were too loose
   - [ ] The fake Paystack was too slow

   <details><summary>Answer</summary>

   Closed-model load is self-throttling: slower answers mean fewer requests, so the overload never materialises in the test. An arrival-rate (open) model keeps offering 40/s and exposes the queue.

   </details>

4. <!-- q: open id="442d9899" -->
   During the rush, menu p95 blows past 300 ms but Postgres is quiet, and one worker's occupancy is pinned at 4 while the fleet mean is calm. What is happening?

   <details><summary>Answer</summary>

   One worker process has every thread busy (its report/GIL-mates or simply overload), so customers routed to it queue, while the other three workers carry on. Fleet means hide it; per-instance occupancy is this subject's first cliff signal. Check that worker's profile next (Profiling).

   </details>

5. <!-- q: gap id="bb79b4ee" answers="threshold" -->
   A load run only counts as a pass if every pre-written ___ passes and nothing was dropped; otherwise the generator exits non-zero.

   <details><summary>Answer</summary>

   Every pre-written **threshold** (menu p95 under 300 ms, order under 800 ms, pay under 1,500 ms, failures under 1%, dropped zero). Thresholds are written before the run, or the run is just weather-watching.

   </details>

## Practice
<!-- bite: a92655c6-0332-4768-91e3-fe50c4d8d1be -->

1. Stand up the load environment (Compose stack + fake Paystack + seed + raised limits), run the smoke test, then the lunch rush.
2. Watch RED, per-worker occupancy, pool waiting and outbox backlog side by side during the run; write `RESULTS.md`.

**Done when** the smoke test passes on a clean stack; the rush completes 66,000 visits with thresholds green (or names exactly which threshold failed and what Prometheus says was busiest); `dropped` is 0; and `RESULTS.md` records date, commit, settings, and numbers for the next comparison.

## Before moving on
<!-- bite: e1e813ab-f6c8-4263-b48c-b08d16c4a1f8 -->

The rush is measurable now: 66,000 visits, thresholds written first, and the reasons behind any failure visible in metrics, with per-worker thread occupancy as this subject's first cliff signal.

But "passes at 40/s" is the beginning of the story. How far past 40 before it breaks, what happens in a spike, and what leaks over eight hours are the questions that actually keep Mama Put safe. Part 2 answers them.

**Next:** [[backend/frameworks/flask/08-production/080-load-testing-2|Load Testing 2: Stress, Spikes, Soaks and WebSockets]]. Finding the limit, surviving the spike, and running long enough to see leaks.

## Related
<!-- bite: 89a060da-1482-49c6-957c-f7ffedc3308c -->

- [[backend/frameworks/flask/08-production/078-profiling|Previous: Profiling]]
- [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]] — the RED graphs read during the run
- [[backend/frameworks/flask/04-who-can-do-what/033-idempotency-2|Idempotency 2]] — the keys every visit-minted order carries

## About this lesson
<!-- bite: 1782498c-6cb5-4059-8bd4-29440571567f -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/079-load-testing-1|Load Testing 1]] in Flask idiom, and not run against the full stack. Adaptations pinned: the standard tool, **k6, is named** as the ecosystem standard, but this subject's generator is a hand-written threaded Python script (sync `httpx` client per thread, semaphore-capped open model) for consistency with its plain-script style and scratch-runnability; the fake Paystack is a tiny threaded Flask app over a real socket, reached by making the client factory's base URL env-driven; the first overload signal is per-worker **thread occupancy** (loop lag does not transfer to threaded WSGI), with coordinated omission named for the closed model. The rush arithmetic (66,000 visits, 480 in flight, 500 cap) is asserted in the diagram script. Verified in scratch while writing, labelled scratch in-lesson: the generator's percentile helper, closed-model counts on a threaded dev server, and the backoff direction when answers slow. The full-environment run (thresholds against the pinned `postgres:17` stack) is queued. No new routes: the pin stays **60**.
- **Level:** Advanced. Lesson 79, part 1 of 2 on load testing, in [[backend/frameworks/flask/index|Flask]]. Covers a safe load environment with a fake Paystack over real sockets, seeded data and raised test-only limits, a hand-written open/closed threaded generator with named routes, think time and thresholds written first, the lunch rush as an arrival rate (66,000 visits), coordinated omission, and reading results against RED, per-worker occupancy, pool waits and outbox backlog.
