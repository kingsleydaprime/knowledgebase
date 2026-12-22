---
id: 4cebdf3c-33e7-4e57-9221-12fc22a8fcf2
---

# SLOs and Chaos 2: Breaking Things on Purpose

**Chaos testing (chaos engineering) is deliberately injecting faults into a system copy, latency, hangs, cuts, under load, with a written hypothesis about what should happen, and comparing.**

## Before you start
<!-- bite: b556e577-cb9e-4140-baf7-ed28555467fa -->

You should have SLOs, budgets and burn alerts from [[backend/frameworks/flask/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]], the load environment from [[backend/frameworks/flask/08-production/079-load-testing-1|Load Testing 1]], and the defences from Calling Safely 1–3 (deadlines, retries, breaker, tokens).

After this lesson you will be able to:

1. Run chaos experiments with a fault proxy, driven by a sync `httpx` script, one fault at a time, hypothesis first.
2. Read each result in SLO terms: how much budget would this have cost?
3. Fix what the experiments find, in Flask idioms: a 2-second Paystack deadline with timeouts counted, a bounded pool wait, a breaker around the cache, a consumer-lag gauge over the stream.

## What chaos testing is
<!-- bite: 79b602a5-906a-424c-be16-a96c96cda9ab -->

The budget says how much failure we can afford. So how do we find out whether our defences actually defend, before a real Friday does? By breaking things ourselves, on purpose, in staging, with a hypothesis written down first. **The point is not to break things; it's to discover which defences are imaginary before reality tests them for you.** Every experiment ends either in "as predicted" or in a finding worth more than the afternoon it cost.

This is part 2 of 2. Four experiments: Paystack hangs, the database slows, the cache vanishes two ways, notifications stops. Three found real problems.

## Where we stopped
<!-- bite: 9f3ae8da-ee61-4abe-8a58-e25bc2b6632e -->

SLOs 1 defined the promises and the budgets. Defences exist on paper everywhere: Paystack calls have a 10-second timeout, the cache falls through to Postgres, events wait in the stream for a stopped consumer. "Exist on paper" is doing a lot of work in that sentence.

## Think of it like this
<!-- bite: 21815338-c7d8-4fba-bd1c-034ac62a3bbf -->

Mama's fire drill: she pulls the alarm during lunch, not to scare anyone, but to learn whether the back door is stuck *before* there's smoke. The drill that finds a stuck door is a success, not an embarrassment. The embarrassment is learning during the fire.

**Where the picture stops working.** A fire drill is over in minutes and everyone goes home. A chaos experiment runs under load for ten minutes and reports in budget burned. And unlike a drill, a chaos finding you predicted wrong is the *point*: the hypothesis is the thing being tested.

## Terms used in this lesson
<!-- bite: 714463e8-909e-4325-8f18-75b334390f29 -->

1. **Fault proxy**: This is a small TCP proxy (Toxiproxy, from Shopify's toolkit, is this lesson's named tool) built for injecting faults: latency, timeouts, bandwidth limits and connection cuts between a client and its dependency, controlled over an HTTP API.
2. **Toxic**: This is one named fault on one proxy, for example "add 5 s latency downstream". Adding and removing toxics is the whole control surface.
3. **Hypothesis**: This is the written prediction, before the experiment: what should happen, measured how. The experiment's job is to prove you wrong.
4. **Steady state**: This is the load and SLI levels before injection, read from Prometheus so "during" has a baseline.
5. **Blast radius**: This is how much damage the experiment itself can do, bounded by staging-only, one fault at a time, and an always-available stop.

## Step 1: rules before anything breaks
<!-- bite: 96999dc3-0103-4c55-ae57-b92300a763fb -->

Write the rules in `chaos/README.md`, and keep to them:

1. **Staging first, always.** Experiments run against the load-test environment from Load Testing 1, a full copy of the system, under the lunch-rush load. Production experiments come much later, if ever, and only with a tiny blast radius.
2. **One thing at a time.** One toxic, one dependency. Two at once and you can't tell which caused what.
3. **Hypothesis first, in writing.** Afterwards, compare with what happened. A result you didn't predict is a finding.
4. **A way to stop.** Every experiment removes its toxic in a `finally`, and can be stopped with one command (`uv run python chaos/stop.py`), which removes every toxic.
5. **Everything is written up**, in `chaos/FINDINGS.md`: what was broken, what was expected, what happened in SLO terms, and what will change.

## Step 2: the fault proxy
<!-- bite: ddb6872b-95e5-4763-8809-2dcc8d6c9d09 -->

**Toxiproxy** is a small proxy, made by Shopify for exactly this. Each dependency gets a proxy: the API connects to the proxy, the proxy connects to the real thing, and passes everything through untouched until you tell it otherwise.

`chaos/toxiproxy.json` lists the proxies:

```json
[
  { "name": "postgres",    "listen": "0.0.0.0:25432", "upstream": "host.docker.internal:5432", "enabled": true },
  { "name": "cache-redis", "listen": "0.0.0.0:26379", "upstream": "host.docker.internal:6380", "enabled": true },
  { "name": "paystack",    "listen": "0.0.0.0:24010", "upstream": "host.docker.internal:4010", "enabled": true }
]
```

```bash
docker run -d --name toxiproxy --add-host host.docker.internal:host-gateway \
  -p 8474:8474 -p 25432:25432 -p 26379:26379 -p 24010:24010 \
  -v "$PWD/chaos/toxiproxy.json:/config/toxiproxy.json:ro" \
  ghcr.io/shopify/toxiproxy -host=0.0.0.0 -config=/config/toxiproxy.json
```

(Pin a version tag in real use.) Then the load environment's API `.env` points at the proxies instead of the real services: `DATABASE_URL=postgres://...@localhost:25432/mama_put`, `CACHE_REDIS_URL=redis://localhost:26379`, `PAYSTACK_BASE_URL=http://localhost:24010`. Nothing else changes; threaded psycopg doesn't know or care that a proxy forwards its bytes.

Honest status, stated plainly: the fault-proxy image and its control API were **not run** while this lesson was written (no image was present locally and none was pulled). What *was* verified in scratch is the behaviour the experiments rely on, with a thirty-line threaded TCP delay proxy of our own in a test script: passthrough adds nothing measurable, and a 300 ms per-chunk delay adds about 600 ms to a round trip, two chunks. The Toxiproxy-shaped runner below is written against its documented API and queued for its first live run (see About this lesson): treat every toxic name and attribute spelling there as written-not-run until that run confirms it.

## Seeing where the fault proxy sits
<!-- bite: 94c870da-c078-4f3f-b72a-fa7fdea04497 -->

Between the API and each of its dependencies, controlled from the side.

![A fault proxy sits between the API and Postgres, the cache redis and the fake Paystack on local override ports while the load generator sends the lunch rush and a sync client drives the proxy control API, and the pool arithmetic behind the slow-database experiment is ten connections divided by five trips at two hundred ten milliseconds each, about nine point five orders a second, below the rush ten a second.](../../../images/fl11a-toxiproxy.svg)

## Step 3: the experiment runner, sync httpx
<!-- bite: 97771091-3d59-4ec4-998b-b3b09b8f26e1 -->

Toxiproxy has an HTTP API on port 8474. `chaos/toxi.py` wraps the three calls we need on one sync `httpx.Client`, the same client shape the system itself uses. (The sibling subjects drive it from an async client; a chaos script is a plain program with one main thread, and sync is the honest shape here. The `finally` undo guarantee works the same: Ctrl+C raises `KeyboardInterrupt` in the main thread, the `finally` runs, the toxic comes off.)

```python
import httpx

TOXI = "http://localhost:8474"


class Toxi:
    def __init__(self):
        self._client = httpx.Client(base_url=TOXI, timeout=5.0)

    def add(self, proxy: str, name: str, type_: str, attributes: dict) -> None:
        r = self._client.post(f"/proxies/{proxy}/toxics", json={
            "name": name, "type": type_, "stream": "downstream", "toxicity": 1, "attributes": attributes})
        r.raise_for_status()          # a failed injection must abort loudly, never run unbroken

    def remove(self, proxy: str, name: str) -> None:
        self._client.delete(f"/proxies/{proxy}/toxics/{name}")

    def set_enabled(self, proxy: str, enabled: bool) -> None:
        self._client.post(f"/proxies/{proxy}", json={"enabled": enabled})

    def stop_all(self) -> None:
        for proxy in self._client.get("/proxies").json():
            self._client.post(f"/proxies/{proxy['name']}", json={"enabled": True})
            for toxic in proxy.get("toxics", []):
                self.remove(proxy["name"], toxic["name"])
```

And `chaos/run.py` runs one experiment the same way every time, while the lunch rush runs at a steady 40 visits a second (part 1's open generator, constant stage):

```python
def experiment(name: str, hypothesis: str, inject, undo) -> None:
    print(f"{name}\nhypothesis: {hypothesis}")
    before = slis("5m")                  # steady state, read from Prometheus's HTTP API
    try:
        inject()
        time.sleep(10 * 60)              # 10 minutes broken
        print("during", slis("10m"))
    finally:
        undo()                           # always, even on Ctrl+C or an error
    time.sleep(5 * 60)
    print("before", before, "after", slis("5m"))
```

`slis()` asks Prometheus (`GET /api/v1/query`, same sync client) for part 1's recording rules: the error ratio and burn rate of each SLI over the window. So every experiment is reported in the same words as an incident: **how much budget would this have cost?**

## Step 4: experiment 1, Paystack hangs
<!-- bite: 10c35299-4a06-497e-942c-20340925ff60 -->

**Hypothesis**: "With Paystack answering after 5 seconds, Calling Safely 2's breaker opens, and checkout answers `payments-unavailable` quickly. Orders themselves are unaffected."

```python
inject = lambda: toxi.add("paystack", "slow", "latency", {"latency": 5000})
undo = lambda: toxi.remove("paystack", "slow")
```

**What happens**: the breaker **never opens**. Calling Safely 2's Paystack client waits up to **10 seconds** (Payments and Webhooks 1's `httpx.Timeout(10.0)` on the factory client, the knob that lesson planted on purpose), and Paystack answers in 5. Every call succeeds, slowly, holding a request thread for five seconds each. The breaker counts failures, and there aren't any. So every checkout takes over 5 seconds, every one is "bad" for the order SLI (over 800 ms), and since one in two order-SLI requests is a checkout, about half the SLI is bad: a burn rate around 0.5 ÷ 0.005 = 100. The fast-burn alert fires in minutes. The defence was there, and it didn't defend.

**The finding**: slow is worse than down (Calling Safely 1's own lesson), and the Paystack client's deadline was too generous. Paystack normally answers in well under a second.

**The fix**: the Paystack deadline becomes **2 seconds** (`httpx.Timeout(2.0)` in `create_paystack_client`), and a timeout counts as a breaker failure (the breaker from Calling Safely 2 now counts `httpx.TimeoutException` explicitly alongside unreachable). Run it again: the first few checkouts wait 2 seconds, the breaker opens after 5 timeouts, and from then on checkout answers `502 payments-unavailable` at once. The SLI is still burning (a customer who can't pay can't order), but the answer is fast and honest, no request threads are parked for five seconds each, and the breaker's half-open probe notices the moment Paystack recovers.

## Step 5: experiment 2, a slow database
<!-- bite: fe2c62eb-195f-4b66-9aa3-2656fd81ad7f -->

**Hypothesis**: "With 200 ms added to every Postgres round trip, orders slow down but stay within 800 ms at lunch."

This experiment pins the API copy to **one worker process** (the load copy's gunicorn `-w 1`, recorded in `chaos/README.md`), because the arithmetic under test is per-process: that is the copy shape the pool budget was sized for, and the fleet-wide version is just this number times the worker count.

```python
inject = lambda: toxi.add("postgres", "slow", "latency", {"latency": 200})
```

**What happens**: the lunch rush falls over. Not slowly: the order latency climbs and keeps climbing for the whole ten minutes. The arithmetic shows why:

Placing an order makes 5 round trips while holding a pool connection (`BEGIN`, the stock update, the insert, the outbox row, `COMMIT`). At 10 ms each, a connection is held 50 ms, so 10 connections do 10 ÷ 0.05 = 200 orders a second: plenty. At 210 ms each, it's held 5 × 0.21 s = 1.05 seconds, and 10 connections do 10 ÷ 1.05 = 9.52 a second. The lunch rush sends 10. That's Load Testing 2's cliff, reached from the other side: the capacity fell below the load. And in this subject the threads waiting for connections wait in the pool's queue (`create_pool` as written in Data with PostgreSQL 2 sets no acquire timeout, so psycopg's 30-second default governs): the queue grows until clients give up or threads pile up behind them.

At +100 ms the pool still keeps up (10 ÷ (5 × 0.11) = 18.18 a second), so the hypothesis was right about small slowdowns and wrong about big ones. A database 200 ms away isn't fanciful: it's what you get if the database is in Europe and the API in Lagos.

**The fixes**:

1. **A bounded pool wait**: `create_pool(..., timeout=2.0)`. psycopg-pool's `timeout` is the acquire wait, and exceeding it raises `PoolTimeout` (verified in scratch against the installed pool: a second acquire against a held pool of 1 raises it at 0.5 s when so configured). Map `PoolTimeout` at the repository boundary to our existing busy outcome (the `503 busy-try-again` shape the kitchen-limit retry already uses), never a raw 500. Load Testing 2's shedding, for the pool.
2. **Fewer round trips** on the busiest path: the stock update, the order insert and the outbox row become one statement with CTEs (`WITH taken AS (UPDATE ... RETURNING ...), placed AS (INSERT ... ) INSERT INTO outbox ...`). Two round trips instead of five lifts the +200 ms capacity from 9.52 to about 24 orders a second (10 ÷ (2 × 0.21) ≈ 23.8).
3. A ticket alert on pool-waiting above zero for 5 minutes: the cause behind this kind of burn.

## Step 6: experiment 3, the cache, two ways
<!-- bite: ffdafdb8-40b9-4e7d-9706-3076118aa571 -->

**Hypothesis**: "With the cache Redis gone, the menu is served from Postgres (Caching with Redis 1's fallback), and stays under 300 ms."

There are two very different ways for Redis to be "gone", and this experiment runs both:

```python
# 3a: refused. Connections are rejected at once, like a crashed server.
inject = lambda: toxi.set_enabled("cache-redis", False)

# 3b: hanging. Connections stay open but no data comes back, like a network fault.
inject = lambda: toxi.add("cache-redis", "hang", "timeout", {"timeout": 0})
```

**What happens**:

1. **Refused**: exactly as hoped. redis-py's sync client fails at once, `get_or_load` falls through to Postgres, and the menu answers in about 20 ms. The SLI doesn't move.
2. **Hanging**: every menu request waits for Caching with Redis 1's **200 ms** socket timeout before falling through. The menu's p95 goes from about 5 ms to about 230 ms. Still under 300, so the SLI survives, but only just: any other slowness on top of it and the menu misses its target. And every one of those 200 ms waits is a request thread held.

**The finding**: a fallback that runs **after** a timeout makes every request pay the timeout. **The fix**: wrap the cache in Calling Safely 2's breaker. After 5 timeouts in 10 seconds it opens, and for 15 seconds `get_or_load` skips Redis entirely and goes straight to Postgres. With the breaker, a hanging Redis costs a few hundred slow requests, not ten minutes of them.

## Step 7: experiment 4, notifications stops
<!-- bite: 69fa8d5c-f713-46ae-beec-b4cb39dcb713 -->

**Hypothesis**: "With notifications stopped for 5 minutes, no SLI moves; receipts arrive late, not never."

This one needs no proxy: stop the notifications process to inject, start it again to undo (in the script, SIGTERM by pid).

**What happens**: just that, which is the good news. The API keeps writing events to the outbox, the relay keeps putting them on the stream, and they wait there for notifications' consumer group. At 2 order events a second for 5 minutes, 2 × 300 = 600 events wait; when it comes back it handles 50 a second while 2 more arrive per second, so it catches up in 600 ÷ (50 − 2) = 12.5 s. Receipts arrive late, not never.

That's Splitting Out a Microservice 2's whole reason for events and the outbox, seen working: one service down, the others don't notice.

**The finding** is about watching, not about the code: **no alert fired**. `outbox_unpublished` stayed at zero (the relay was fine; it's the consumer that stopped), and nothing measured how far behind a consumer group is. If notifications had stayed down all afternoon, the first sign would have been customers asking where their receipts were.

**The fix**: a gauge in the worker, `stream_consumer_lag{group}`, set every 15 seconds from Redis `XINFO GROUPS events:orders` (its `lag` field, read with the sync redis-py client our consumers already use), and a ticket alert when any group is more than 500 events behind for 10 minutes. (If `lag` support is absent in your Redis version, derive it: last-delivered-id vs `XLEN` minus pending. The honest fallback, stated because versions differ.)

## Step 8: making it a habit
<!-- bite: 7f6185e4-42b7-4259-98d9-b538707cdea7 -->

Four experiments found three real problems that every review had missed. That's typical, and it's why experiments aren't a one-off:

1. **Keep them as scripts**: `uv run python chaos/paystack_slow.py`, `db_slow.py`, `cache_refused.py`, `cache_hang.py`, `notifications_down.py`. Each is a file in `chaos/experiments/`.
2. **Run one before every big release**, and all of them after any change to a defence (a timeout, a breaker setting, a pool size).
3. **A game day each quarter**: the team runs them together in staging, and whoever is on call practises the runbook for each alert that fires. Time how long it took to notice and to explain.
4. **Add experiments when incidents teach you something.** Every real outage is a hypothesis you didn't think to test.

## The Python in this lesson
<!-- bite: e6e9b782-c247-409e-83ef-32bf9f2c4d2d -->

1. **Sync `httpx.Client` driving the proxy's REST API**: the chaos runner is a plain script on one main thread. `raise_for_status()` on injection means a failed toxic aborts the experiment loudly, never runs silently unbroken; `finally: undo()` means Ctrl+C still removes the toxic.
2. **`create_pool(..., timeout=2.0)`**: psycopg-pool's acquire deadline raises `PoolTimeout`. Mapping it to our busy outcome at the repository boundary converts an unbounded in-pool queue into Load Testing 2's fast refusal. Verified in scratch: the exception exists under that name and fires at the configured wait.
3. **Breaker around the cache `get`**: the same threaded `CircuitBreaker` from Calling Safely 2 (injected clock, lock never held across work), counted on timeouts. One mechanism, three defended dependencies (gRPC, Paystack, cache).
4. **`XINFO GROUPS` lag via sync redis-py**: consumer-group lag is server-side bookkeeping; reading it costs one command per group per scrape interval, on the consumer's own client shape.
5. **SIGTERM-by-pid for experiment 4**: stopping a process is the honest injection for "stopped", and the undo is starting it again, no proxy needed.

## Your project so far
<!-- bite: 0f1373cf-797f-41f5-8e12-c5095ccd8895 -->

```text
mama-put/
└── chaos/
    ├── README.md             ← NEW: rules (staging, one fault, hypothesis, stop, write-up)
    ├── FINDINGS.md           ← NEW: the four experiments, three findings, fixes
    ├── toxiproxy.json        ← NEW: postgres / cache-redis / paystack proxies
    ├── toxi.py               ← NEW: sync httpx wrapper (add/remove/enable/stop-all)
    ├── run.py                ← NEW: the experiment runner (steady state, inject, undo in finally)
    └── experiments/          ← NEW: paystack-slow, db-slow, cache-refused, cache-hang, notifications-down
    (system fixes: Paystack deadline 2 s + timeout counts; pool timeout 2 s; cache breaker; consumer-lag gauge)
```

Only the new files are shown, plus the defences the experiments changed.

## Common mistakes
<!-- bite: 5ad17bb9-5d0c-43bd-ac9d-d27c0217003c -->

1. **Chaos in production first.** Staging, under load, one fault. Production experiments come much later, if ever, with a tiny blast radius.
2. **No written hypothesis.** Without a prediction, every result looks "interesting" and nothing is a finding. Write it, then try to be wrong.
3. **Two faults at once.** Unattributable results. One toxic, one dependency, one variable.
4. **No guaranteed undo.** Toxics removed in `finally`, plus a one-command stop-all. A forgotten toxic is an outage you scheduled yourself.
5. **Trusting failure-counting breakers against slowness.** Slow-but-successful calls never trip them. Deadlines must count, and be short enough to matter (2 s, not 10 s).
6. **Watching producers, not consumers.** `outbox_unpublished` was zero while notifications was down. Lag lives on the consumer side; gauge it there.

## Check your understanding
<!-- bite: f76413de-effa-41eb-9a7b-78524a9f6b2d -->

Try each one before you open the answer.

1. <!-- q: exact id="7da826da" answer="2" -->
   Experiment 1's fix sets the Paystack deadline to how many seconds?

   <details><summary>Answer</summary>

   2 seconds (from the original 10). At 5-second latency the first few checkouts time out at 2 s, the breaker opens after 5, and checkouts then fail fast with 502 instead of succeeding slowly for ten minutes while holding request threads.

   </details>

2. <!-- q: open id="5e33c7dc" -->
   Why did the breaker never open during the hanging-Paystack experiment, in one sentence?

   <details><summary>Answer</summary>

   The breaker counts *failures*, and 5-second answers are successes: slow is not failure to a failure counter, so every call succeeded its way past the defence while holding a request thread for seconds each.

   </details>

3. <!-- q: exact id="b3706aea" answer="9.52" -->
   Per-process pool capacity at +200 ms/trip, 5 trips/order, 10 connections: how many orders a second? (10 ÷ (5 × 0.21).) Why does the experiment pin one worker process?

   <details><summary>Answer</summary>

   About 9.52 orders/s (10 ÷ 1.05), below the rush's 10/s, so the queue grows without limit. At +100 ms it's 10 ÷ 0.55 = 18.18/s and survives. The one-process pin isolates the per-worker arithmetic the pool budget was sized for; fleet-wide, capacity multiplies by worker count, which the write-up states rather than assumes.

   </details>

4. <!-- q: mcq id="d443a8c6" -->
   Notifications is stopped for 5 minutes at 2 events/s, then returns handling 50/s. What happens to the 600 waiting events, and which gauge was missing?

   - [x] Nothing lost; they drain in 600 ÷ (50 − 2) = 12.5 s once it returns, but no alert fired because consumer lag was not gauged
   - [ ] They're lost; streams drop unread events
   - [ ] The outbox backlog alert fires at once
   - [ ] The API slows while notifications is down

   <details><summary>Answer</summary>

   Events wait in the stream and drain in about 12.5 s. The finding was observability: `outbox_unpublished` stayed zero (the relay was fine), so the fix is a per-group lag gauge from `XINFO GROUPS` with a >500-for-10-minutes ticket.

   </details>

5. <!-- q: open id="fc840ed2" -->
   Cache-hang experiment: the menu still passes its 300 ms SLI, barely. What is the general finding, and the fix?

   <details><summary>Answer</summary>

   A fallback that runs *after* a 200 ms timeout makes every request pay the timeout (p95 ≈ 230 ms), so any extra slowness breaks the SLI while holding request threads. Fix: wrap the cache in the circuit breaker: after 5 timeouts it opens for 15 s and `get_or_load` goes straight to Postgres, costing a few hundred slow requests instead of ten minutes of them.

   </details>

## Practice
<!-- bite: 62cbb49c-ca8b-4d90-9b75-cb6fda694ea2 -->

1. Stand up the fault proxy against the load environment, write the runner and the four experiments, and run each one under the lunch rush.
2. Apply the three fixes (Paystack 2 s deadline + timeout counting, pool acquire timeout, cache breaker) and the consumer-lag gauge; re-run all four.

**Done when** each experiment has a written hypothesis and an SLO-words verdict in `FINDINGS.md`; the db-slow run shows the acquire-timeout busy answers instead of an unbounded queue; cache-hang recovers via the breaker within a minute; notifications-down raises the lag ticket; and `uv run python chaos/stop.py` always leaves every proxy clean.

## Before moving on
<!-- bite: 55f79d14-f3c6-44be-a2de-1701726249a2 -->

Four experiments, three real findings, all fixed in the idioms this subject already had: a shorter deadline, a bounded pool wait, a breaker around a cache, and a gauge where nobody was looking. The promises from SLOs 1 survived contact with faults, because we checked.

Next: stop reviewing defences in the abstract and attack the system the way customers (and attackers) actually will: accounts, sessions, inputs, money, networks, with scenarios written as tests.

**Next:** [[backend/frameworks/flask/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1: Accounts and Sessions]]. Your scenarios as tests, password reset, and sessions that end at once.

## Related
<!-- bite: a0c062e5-dc7d-456e-a2bc-c8b3d020d04e -->

- [[backend/frameworks/flask/08-production/081-slos-and-chaos-1|Previous: SLOs and Chaos 1]]
- [[backend/frameworks/flask/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] — the breaker two findings lean on
- [[backend/frameworks/flask/05-what-real-products-need/036-payments-and-webhooks-1|Payments and Webhooks 1]] — the client whose 10 s timeout experiment 1 exploits

## About this lesson
<!-- bite: 0431e719-3f65-4b3e-a186-85020386ed35 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/082-slos-and-chaos-2|SLOs and Chaos 2]] in Flask idiom, and not run. Adaptations pinned: the fault proxy (Toxiproxy by name) is driven by a **sync** `httpx` chaos runner (undo in `finally` on the script's main thread), because a chaos script is a plain program, unlike the siblings' async runners; experiment 1 exploits this subject's planted Payments and Webhooks 1 knob (`httpx.Timeout(10.0)` tightened to 2 s with timeouts counted by Calling Safely 2's breaker); experiment 2 is pinned to **one worker process** so its per-process pool arithmetic (10 ÷ (5 × 0.21) ≈ 9.52/s, asserted in-diagram) is the quantity under test, with the fix as psycopg-pool's `timeout=2.0` raising `PoolTimeout` mapped to the busy outcome (exception name and firing verified in scratch) and a CTE cutting round trips to two (≈23.8/s); experiment 3 wraps the cache in the breaker so a hanging Redis stops taxing every request its 200 ms; experiment 4 adds a `stream_consumer_lag{group}` gauge from `XINFO GROUPS` on the sync client. Verified in scratch, labelled in-lesson: a threaded delay-proxy stand-in (passthrough free, 300 ms per chunk ≈ 600 ms round trip) confirms the *behaviour* the experiments rely on; the Toxiproxy image, its toxic names/attributes and control-API spellings are **written-not-run** and first in this batch's live queue. No new routes: the pin stays **60**.
- **Level:** Advanced. Lesson 82, part 2 of 2 on SLOs and chaos, in [[backend/frameworks/flask/index|Flask]]. Covers chaos rules, a fault proxy between the API and its dependencies driven by a sync httpx runner, four experiments (hanging Paystack, slow database pool arithmetic per process, cache refused vs hanging, notifications stopped) with SLO-worded verdicts, the resulting fixes in Flask idiom, and making experiments a habit.
