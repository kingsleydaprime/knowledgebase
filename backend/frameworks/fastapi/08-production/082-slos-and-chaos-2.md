---
id: 863d41b5-2554-489f-897c-e40500905e16
---

# SLOs and Chaos 2: Breaking Things on Purpose

**Chaos testing (chaos engineering) is deliberately injecting faults into a system copy — latency, hangs, cuts — under load, with a written hypothesis about what should happen, and comparing.**

## Before you start
<!-- bite: c54191c3-6e03-4e86-80a4-268c37387895 -->

You should have SLOs, budgets and burn alerts from [[backend/frameworks/fastapi/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]], the load environment from [[backend/frameworks/fastapi/08-production/079-load-testing-1|Load Testing 1]], and the defences from Calling Safely 1–3 (deadlines, retries, breaker, tokens).

After this lesson you will be able to:

1. Run chaos experiments with Toxiproxy, driven by an `httpx` Python script, one fault at a time, hypothesis first.
2. Read each result in SLO terms: how much budget would this have cost?
3. Fix what the experiments find — in FastAPI idioms: `httpx` deadlines exploited, pool acquire timeouts, the breaker around the cache, a consumer-lag gauge over Redis Streams.

## What chaos testing is
<!-- bite: b969f936-60db-47c9-9c66-b4d9bec88025 -->

The budget says how much failure we can afford. So how do we find out whether our defences actually defend — before a real Friday does? By breaking things ourselves, on purpose, in staging, with a hypothesis written down first. **The point is not to break things; it's to discover which defences are imaginary before reality tests them for you.** Every experiment ends either in "as predicted" or in a finding worth more than the afternoon it cost.

This is part 2 of 2. Four experiments: Paystack hangs, the database slows, the cache vanishes two ways, notifications stops. Three found real problems.

## Where we stopped
<!-- bite: b3e36ba3-e675-40aa-b955-d0cc467cd05d -->

SLOs 1 defined the promises and the budgets. Defences exist on paper everywhere: Paystack calls have a 10-second timeout, the cache falls through to Postgres, events wait in the stream for a stopped consumer. "Exist on paper" is doing a lot of work in that sentence.

## Think of it like this
<!-- bite: dc2bf79e-a044-445c-b46a-792990a5ba53 -->

Mama's fire drill: she pulls the alarm during lunch, not to scare anyone, but to learn whether the back door is stuck *before* there's smoke. The drill that finds a stuck door is a success, not an embarrassment — the embarrassment is learning during the fire.

**Where the picture stops working.** A fire drill is over in minutes and everyone goes home. A chaos experiment runs under load for ten minutes and reports in budget burned. And unlike a drill, a chaos finding you predicted wrong is the *point*: the hypothesis is the thing being tested.

## Terms used in this lesson
<!-- bite: 5236f978-fd52-4d56-bd5b-28ab95541696 -->

1. **Toxiproxy**: This is a small TCP proxy (from Shopify) built for injecting faults: latency, timeouts, bandwidth limits and connection cuts between a client and its dependency, controlled over an HTTP API.
2. **Toxic**: This is one named fault on one proxy, e.g. "add 5 s latency downstream". Adding and removing toxics is the whole control surface.
3. **Hypothesis**: This is the written prediction, before the experiment: what should happen, measured how. The experiment's job is to prove you wrong.
4. **Steady state**: This is the load and SLI levels before injection, read from Prometheus so "during" has a baseline.
5. **Blast radius**: This is how much damage the experiment itself can do — bounded by staging-only, one fault at a time, and an always-available stop.

## Step 1: rules before anything breaks
<!-- bite: e8bc22a9-ff76-4fc5-b151-e6218689f035 -->

Write the rules in `chaos/README.md`, and keep to them:

1. **Staging first, always.** Experiments run against the load-test environment from Load Testing 1, a full copy of the system, under the lunch-rush load. Production experiments come much later, if ever, and only with a tiny blast radius.
2. **One thing at a time.** One toxic, one dependency. Two at once and you can't tell which caused what.
3. **Hypothesis first, in writing.** Afterwards, compare with what happened. A result you didn't predict is a finding.
4. **A way to stop.** Every experiment removes its toxic in a `finally`, and can be stopped with one command (`uv run python -m chaos stop`), which removes every toxic.
5. **Everything is written up**, in `chaos/FINDINGS.md`: what was broken, what was expected, what happened in SLO terms, and what will change.

## Step 2: Toxiproxy
<!-- bite: 542b9d58-a076-404e-bfce-4adcbdf81d32 -->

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

(Pin a version tag in real use.) Then the load environment's API `.env` points at the proxies instead of the real services: `DATABASE_URL=postgres://...@localhost:25432/mama_put`, `CACHE_REDIS_URL=redis://localhost:26379`, `PAYSTACK_BASE_URL=http://localhost:24010`. Nothing else changes; the API doesn't know.

## Seeing where Toxiproxy sits
<!-- bite: 428b3c58-81cc-4d80-acf1-d987b4ff0768 -->

Between the API and each of its dependencies, controlled from the side.

![Toxiproxy sits between the API and what it depends on: the API reaches Postgres at localhost:25432, the cache Redis at localhost:26379 and the fake Paystack at localhost:24010; a chaos script adds a toxic — latency, timeout or cut — through Toxiproxy's own API on 8474 (driven with httpx), while k6 sends the lunch rush; pool arithmetic: 10 connections / (5 trips x 0.21 s) = 9.52 orders/s at +200 ms, below the rush's 10/s](../../../images/fa-toxiproxy.svg)

## Step 3: the experiment runner, in Python with httpx
<!-- bite: e934c1d0-1bc8-4592-8453-8d83a952740d -->

Toxiproxy has an HTTP API on port 8474. `chaos/toxi.py` wraps the three calls we need on one lifespan-style `httpx.AsyncClient`:

```python
import httpx

TOXI = "http://localhost:8474"


class Toxi:
    def __init__(self):
        self._client = httpx.AsyncClient(base_url=TOXI, timeout=5.0)

    async def add(self, proxy: str, name: str, type_: str, attributes: dict) -> None:
        r = await self._client.post(f"/proxies/{proxy}/toxics", json={
            "name": name, "type": type_, "stream": "downstream", "toxicity": 1, "attributes": attributes})
        r.raise_for_status()

    async def remove(self, proxy: str, name: str) -> None:
        await self._client.delete(f"/proxies/{proxy}/toxics/{name}")

    async def set_enabled(self, proxy: str, enabled: bool) -> None:
        await self._client.post(f"/proxies/{proxy}", json={"enabled": enabled})

    async def stop_all(self) -> None:
        proxies = (await self._client.get("/proxies")).json()
        for proxy in proxies:
            await self._client.post(f"/proxies/{proxy['name']}", json={"enabled": True})
            for toxic in proxy.get("toxics", []):
                await self.remove(proxy["name"], toxic["name"])
```

And `chaos/run.py` runs one experiment the same way every time, while the lunch rush runs at a steady 40 visits a second (`constant-arrival-rate`):

```python
async def experiment(name: str, hypothesis: str, inject, undo) -> None:
    print(f"{name}\nhypothesis: {hypothesis}")
    before = await slis("5m")                  # steady state, read from Prometheus's HTTP API
    try:
        await inject()
        await asyncio.sleep(10 * 60)           # 10 minutes broken
        print("during", await slis("10m"))
    finally:
        await undo()                           # always, even on Ctrl+C or an error
    await asyncio.sleep(5 * 60)
    print("before", before, "after", await slis("5m"))
```

`slis()` asks Prometheus (`GET /api/v1/query` via the same httpx client) for part 1's recording rules: the error ratio and burn rate of each SLI over the window. So every experiment is reported in the same words as an incident: **how much budget would this have cost?**

## Step 4: experiment 1, Paystack hangs
<!-- bite: 60f3529e-eebc-4713-b205-e59c4b7ebe45 -->

**Hypothesis**: "With Paystack answering after 5 seconds, Calling Safely 2's breaker opens, and checkout answers `payments-unavailable` quickly. Orders themselves are unaffected."

```python
inject = lambda: toxi.add("paystack", "slow", "latency", {"latency": 5000})
undo = lambda: toxi.remove("paystack", "slow")
```

**What happens**: the breaker **never opens**. Calling Safely 2's Paystack client waits up to **10 seconds** (batch 1's `httpx.Timeout(10.0)` on the lifespan client — the knob Payments and Webhooks 1 planted on purpose), and Paystack answers in 5. Every call succeeds, slowly. The breaker counts failures, and there aren't any. So every checkout takes over 5 seconds, every one is "bad" for the order SLI (over 800 ms), and since one in two order-SLI requests is a checkout, about half the SLI is bad: a burn rate around 0.5 ÷ 0.005 = 100. The fast-burn alert fires in minutes. The defence was there, and it didn't defend.

**The finding**: slow is worse than down (Calling Safely 1's own lesson), and the Paystack client's deadline was too generous. Paystack normally answers in well under a second.

**The fix**: the Paystack deadline becomes **2 seconds** (`httpx.Timeout(2.0)` on that client's calls — one number, in the client factory), and a timeout counts as a breaker failure (timeout → `upstream` AppError already maps in gRPC terms; on the HTTP side the breaker now counts `httpx.TimeoutException` explicitly). Run it again: the first few checkouts wait 2 seconds, the breaker opens after 5 timeouts, and from then on checkout answers `502 payments-unavailable` at once. The SLI is still burning (a customer who can't pay can't order), but the answer is fast and honest, the event loop isn't holding thousands of waiting calls, and the breaker's half-open probe notices the moment Paystack recovers.

## Step 5: experiment 2, a slow database
<!-- bite: 6ad635c5-6586-4c15-9a7a-d6d2a0f74270 -->

**Hypothesis**: "With 200 ms added to every Postgres round trip, orders slow down but stay within 800 ms at lunch."

```python
inject = lambda: toxi.add("postgres", "slow", "latency", {"latency": 200})
```

**What happens**: the lunch rush falls over. Not slowly: the order latency climbs and keeps climbing for the whole ten minutes. The arithmetic shows why:

Placing an order makes 5 round trips while holding a pool connection (`BEGIN`, the stock update, the insert, the outbox row, `COMMIT`). At 10 ms each, a connection is held 50 ms, so 10 connections do 10 ÷ 0.05 = 200 orders a second: plenty. At 210 ms each, it's held 5 × 0.21 s = 1.05 seconds, and 10 connections do 10 ÷ 1.05 = 9.52 a second. The lunch rush sends 10. That's Load Testing 2's cliff, reached from the other side: the capacity fell below the load. And a pooled `fetch` with no acquire limit waits for a connection indefinitely, so the queue grows until clients give up.

At +100 ms the pool still keeps up (10 ÷ (5 × 0.11) = 18.18 a second), so the hypothesis was right about small slowdowns and wrong about big ones. A database 200 ms away isn't fanciful: it's what you get if the database is in Europe and the API in Lagos.

**The fixes**:

1. **An acquire timeout on the pool**: `asyncpg.create_pool(..., timeout=2.0)` (asyncpg's timeout is the acquire wait) — a request that can't get a connection in 2 seconds fails fast with our existing `kitchen-full`-style 503/`busy-try-again` outcome instead of waiting forever. (Load Testing 2's shedding, for the pool.) Note the honest shape: asyncpg's timeout produces `asyncio.TimeoutError` on acquire; map it at the repository boundary, never let it surface as a 500.
2. **Fewer round trips** on the busiest path: the stock update, the order insert and the outbox row become one statement with CTEs (`WITH taken AS (UPDATE ... RETURNING ...), placed AS (INSERT ... ) INSERT INTO outbox ...`). Two round trips instead of five lifts the +200 ms capacity from 9.52 to about 24 orders a second (10 ÷ (2 × 0.21) ≈ 23.8).
3. A ticket alert on pool-waiting above zero for 5 minutes: the cause behind this kind of burn.

## Step 6: experiment 3, the cache, two ways
<!-- bite: 7dbb98bb-eb6c-4117-adf1-b1ff6bb5777f -->

**Hypothesis**: "With the cache Redis gone, the menu is served from Postgres (Caching with Redis 1's fallback), and stays under 300 ms."

There are two very different ways for Redis to be "gone", and this experiment runs both:

```python
# 3a: refused. Connections are rejected at once, like a crashed server.
inject = lambda: toxi.set_enabled("cache-redis", False)

# 3b: hanging. Connections stay open but no data comes back, like a network fault.
inject = lambda: toxi.add("cache-redis", "hang", "timeout", {"timeout": 0})
```

**What happens**:

1. **Refused**: exactly as hoped. redis-py fails at once, `get_or_load` falls through to Postgres, and the menu answers in about 20 ms. The SLI doesn't move.
2. **Hanging**: every menu request waits for Caching with Redis 1's **200 ms** socket timeout before falling through. The menu's p95 goes from about 5 ms to about 230 ms. Still under 300, so the SLI survives, but only just: any other slowness on top of it and the menu misses its target. And every one of those 200 ms waits is a request held in memory.

**The finding**: a fallback that runs **after** a timeout makes every request pay the timeout. **The fix**: wrap the cache in Calling Safely 2's breaker. After 5 timeouts in 10 seconds it opens, and for 15 seconds `get_or_load` skips Redis entirely and goes straight to Postgres. With the breaker, a hanging Redis costs a few hundred slow requests, not ten minutes of them.

## Step 7: experiment 4, notifications stops
<!-- bite: 163383ae-c309-4e3f-9465-7b21e5d415f1 -->

**Hypothesis**: "With notifications stopped for 5 minutes, no SLI moves; receipts arrive late, not never."

This one needs no proxy: stop the notifications process to inject, start it again to undo (in the script, SIGTERM by pid).

**What happens**: just that, which is the good news. The API keeps writing events to the outbox, the relay keeps putting them on the stream, and they wait there for notifications' consumer group. At 2 order events a second for 5 minutes, 2 × 300 = 600 events wait; when it comes back it handles 50 a second while 2 more arrive per second, so it catches up in 600 ÷ (50 − 2) = 12.5 s. Receipts arrive late, not never.

That's Splitting Out a Microservice 2's whole reason for events and the outbox, seen working: one service down, the others don't notice.

**The finding** is about watching, not about the code: **no alert fired**. `outbox_unpublished` stayed at zero (the relay was fine; it's the consumer that stopped), and nothing measured how far behind a consumer group is. If notifications had stayed down all afternoon, the first sign would have been customers asking where their receipts were.

**The fix**: a gauge in the worker, `stream_consumer_lag{group}`, set every 15 seconds from Redis `XINFO GROUPS events:orders` (its `lag` field, read with redis-py), and a ticket alert when any group is more than 500 events behind for 10 minutes. (If `lag` support is absent in your Redis version, derive it: last-delivered-id vs `XLEN` minus pending — the honest fallback, stated because versions differ.)

## Step 8: making it a habit
<!-- bite: f2cbdcc3-add2-493a-815d-e5a859de5182 -->

Four experiments found three real problems that every review had missed. That's typical, and it's why experiments aren't a one-off:

1. **Keep them as scripts**: `uv run python -m chaos paystack-slow`, `db-slow`, `cache-refused`, `cache-hang`, `notifications-down`. Each is a file in `chaos/experiments/`.
2. **Run one before every big release**, and all of them after any change to a defence (a timeout, a breaker setting, a pool size).
3. **A game day each quarter**: the team runs them together in staging, and whoever is on call practises the runbook for each alert that fires. Time how long it took to notice and to explain.
4. **Add experiments when incidents teach you something.** Every real outage is a hypothesis you didn't think to test.

## The Python in this lesson
<!-- bite: f445f641-33e8-4962-8848-ec1dbb871386 -->

1. **`httpx.AsyncClient` driving Toxiproxy's REST API**: the chaos runner is async like everything else; `await client.post(...)` with `raise_for_status()` — a failed toxic injection must abort the experiment loudly, never run silently unbroken.
2. **`finally: await undo()`**: the stop guarantee is structural. Ctrl+C (asyncio cancellation) still runs the `finally`, so the toxic comes off even when the experimenter panics.
3. **`asyncpg.create_pool(timeout=2.0)`**: the acquire deadline raises `asyncio.TimeoutError`; mapping it to our busy outcome at the repository boundary converts an unbounded queue into Load Testing 2's fast refusal.
4. **Breaker around the cache `get`**: the same `CircuitBreaker` from Calling Safely 2, counted on timeouts — one mechanism, three defended dependencies (gRPC, Paystack, cache).
5. **`XINFO GROUPS` lag via redis-py**: consumer-group lag is server-side bookkeeping; reading it costs one command per group per scrape interval.

## Your project so far
<!-- bite: bdc760a2-e0bf-40a0-8663-581ccf278240 -->

```text
mama-put/
└── chaos/
    ├── README.md             ← NEW: rules (staging, one fault, hypothesis, stop, write-up)
    ├── FINDINGS.md           ← NEW: the four experiments, three findings, fixes
    ├── toxiproxy.json        ← NEW: postgres / cache-redis / paystack proxies
    ├── toxi.py               ← NEW: httpx wrapper (add/remove/enable/stop-all)
    ├── run.py                ← NEW: the experiment runner (steady state, inject, undo in finally)
    └── experiments/          ← NEW: paystack-slow, db-slow, cache-refused, cache-hang, notifications-down
    (system fixes: Paystack deadline 2 s + timeout counts; pool acquire timeout 2 s; cache breaker; consumer-lag gauge)
```

Only the new files are shown, plus the defences the experiments changed.

## Common mistakes
<!-- bite: 0346c043-9e4c-4288-b547-882f0f4e2bd2 -->

1. **Chaos in production first.** Staging, under load, one fault — production experiments come much later, if ever, with a tiny blast radius.
2. **No written hypothesis.** Without a prediction, every result looks "interesting" and nothing is a finding. Write it, then try to be wrong.
3. **Two faults at once.** Unattributable results. One toxic, one dependency, one variable.
4. **No guaranteed undo.** Toxics removed in `finally`, plus a one-command stop-all. A forgotten toxic is an outage you scheduled yourself.
5. **Trusting failure-counting breakers against slowness.** Slow-but-successful calls never trip them. Deadlines must count, and be short enough to matter (2 s, not 10 s).
6. **Watching producers, not consumers.** `outbox_unpublished` was zero while notifications was down. Lag lives on the consumer side; gauge it there.

## Check your understanding
<!-- bite: 72ddec92-3a0a-49c8-89d5-f7ba7adcbefb -->

Try each one before you open the answer.

1. <!-- q: exact id="2cc494f9" answer="2" -->
   Experiment 1's fix sets the Paystack deadline to how many seconds?

   <details><summary>Answer</summary>

   2 seconds (from the original 10). At 5-second latency the first few checkouts time out at 2 s, the breaker opens after 5, and checkouts then fail fast with 502 instead of succeeding slowly for ten minutes.

   </details>

2. <!-- q: open id="ee5454ec" -->
   Why did the breaker never open during the hanging-Paystack experiment, in one sentence?

   <details><summary>Answer</summary>

   The breaker counts *failures*, and 5-second answers are successes — slow is not failure to a failure counter, so every call succeeded its way past the defence while holding the loop's callers for seconds each.

   </details>

3. <!-- q: exact id="a808f105" answer="9.52" -->
   Pool capacity at +200 ms/trip, 5 trips/order, 10 connections: how many orders a second? (10 ÷ (5 × 0.21).)

   <details><summary>Answer</summary>

   About 9.52 orders/s (10 ÷ 1.05) — below the rush's 10/s, so the queue grows without limit. At +100 ms it's 10 ÷ 0.55 = 18.18/s and survives; the cliff is arithmetic, not mood.

   </details>

4. <!-- q: mcq id="2ebd7e1a" -->
   Notifications is stopped for 5 minutes at 2 events/s, then returns handling 50/s. What happens to the 600 waiting events, and which gauge was missing?

   - [x] Nothing lost; they drain in 600 ÷ (50 − 2) = 12.5 s once it returns — but no alert fired, because consumer lag (`stream_consumer_lag{group}`) wasn't gauged
   - [ ] They're lost; streams drop unread events
   - [ ] The outbox backlog alert fires at once
   - [ ] The API slows while notifications is down

   <details><summary>Answer</summary>

   Events wait in the stream and drain in ~12.5 s. The finding was observability: `outbox_unpublished` stayed zero (the relay was fine), so the fix is a per-group lag gauge from `XINFO GROUPS` with a >500-for-10-minutes ticket.

   </details>

5. <!-- q: open id="a581653a" -->
   Cache-hang experiment: the menu still passes its 300 ms SLI, barely. What is the general finding, and the fix?

   <details><summary>Answer</summary>

   A fallback that runs *after* a 200 ms timeout makes every request pay the timeout (p95 ≈ 230 ms), so any extra slowness breaks the SLI while holding requests in memory. Fix: wrap the cache in the circuit breaker — after 5 timeouts it opens for 15 s and `get_or_load` goes straight to Postgres, costing a few hundred slow requests instead of ten minutes of them.

   </details>

## Practice
<!-- bite: 2de2d55b-d73e-410e-8511-f0f7df000b24 -->

1. Stand up Toxiproxy against the load environment, write the runner and the four experiments, and run each one under the lunch rush.
2. Apply the three fixes (Paystack 2 s deadline + timeout counting, pool acquire timeout, cache breaker) and the consumer-lag gauge; re-run all four.

**Done when** each experiment has a written hypothesis and an SLO-words verdict in `FINDINGS.md`; the db-slow run shows the acquire-timeout 503s instead of an unbounded queue; cache-hang recovers via the breaker within a minute; notifications-down raises the lag ticket; and `uv run python -m chaos stop` always leaves every proxy clean.

## Before moving on
<!-- bite: eb26a571-522a-4c79-a32f-24003882d53e -->

Four experiments, three real findings, all fixed in the idioms this subject already had: a shorter deadline, a bounded pool wait, a breaker around a cache, and a gauge where nobody was looking. The promises from SLOs 1 survived contact with faults — because we checked.

Next: stop reviewing defences in the abstract and attack the system the way customers (and attackers) actually will — accounts, sessions, inputs, money, networks — with scenarios written as tests.

**Next:** [[backend/frameworks/fastapi/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1: Accounts and Sessions]]. Your scenarios as tests, password reset, and sessions that end at once.

## Related
<!-- bite: 2347b5a7-fbee-4b69-8896-62635d3c738c -->

- [[backend/frameworks/fastapi/08-production/081-slos-and-chaos-1|Previous: SLOs and Chaos 1]]
- [[backend/frameworks/fastapi/07-more-than-one-service/068-calling-services-safely-2|Calling Other Services Safely 2]] — the breaker two findings lean on
- [[backend/frameworks/fastapi/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] — the client whose 10 s timeout experiment 1 exploits

## About this lesson
<!-- bite: 02afa77e-1d64-403c-a6e2-a1c42d18cc3c -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/082-slos-and-chaos-2|SLOs and Chaos 2]] in FastAPI/httpx idiom, and not run. Adaptations pinned: Toxiproxy is driven by an `httpx.AsyncClient` chaos runner (toxic add/remove/enable over its REST API, undo in `finally`, steady-state and verdicts read from Prometheus's HTTP API in SLO/burn-rate words); experiment 1 exploits batch 1/7's planted Payments-and-Webhooks-1 knob — the Paystack client's `httpx.Timeout(10.0)` is tightened to 2 s with timeouts counted by the breaker (slow-but-successful calls never trip a failure counter); experiment 2's fixes are asyncpg's acquire `timeout=2.0` mapped to the existing busy outcome at the repository boundary (never a raw 500) and one-CTE fewer round trips (capacity 10 ÷ (5 × 0.21) ≈ 9.52/s asserted in-diagram); experiment 3 wraps the cache in Calling Safely 2's breaker so a hanging Redis stops taxing every request its 200 ms; experiment 4 adds a `stream_consumer_lag{group}` gauge from `XINFO GROUPS` (with the `lag`-field version caveat stated). Live-check risks: Toxiproxy API shapes in the pinned image version, asyncpg acquire-timeout exception type and mapping points, breaker-counting of `httpx.TimeoutException`, and Prometheus query equivalence for the burn verdicts.
- **Level:** Advanced. Lesson 82, part 2 of 2 on SLOs and chaos, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers chaos rules, Toxiproxy between the API and its dependencies driven by an httpx runner, four experiments (hanging Paystack, slow database pool arithmetic, cache refused vs hanging, notifications stopped) with SLO-worded verdicts, the resulting fixes in FastAPI idiom, and making experiments a habit.
