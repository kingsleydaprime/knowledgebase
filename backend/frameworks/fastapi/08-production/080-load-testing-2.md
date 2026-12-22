---
id: 060832bd-d9b4-4117-936b-e21995999031
---

# Load Testing 2: Stress, Spikes, Soaks and WebSockets

**A stress test raises load in steps past capacity to find where waiting starts.**

## Before you start
<!-- bite: 88dc63e1-f4e0-4e3b-b01d-b7f502b4cb9b -->

You should have the load environment, seed data, visit mix and thresholds from [[backend/frameworks/fastapi/08-production/079-load-testing-1|Load Testing 1]], and the hot-path costs from Authentication 1 (argon2 via `asyncio.to_thread`).

After this lesson you will be able to:

1. Work out capacity on paper (`workers ÷ time per job`) for this subject's two scarce resources: the `to_thread` executor and the Postgres pool.
2. Run a stepped stress test and a breakpoint climb, and read the queue arithmetic at the cliff.
3. Survive a spike by shedding load at the gateway with fast 503s, instead of queueing everything.
4. Soak for eight hours watching floors (heap, pool, tables), and load the rider chat's open connections.

## What stress, spike and soak tests are
<!-- bite: 7ad3ef57-9914-4eb1-9662-02bf9dbc29d0 -->

The lunch rush passes at 40 visits a second. So where exactly is the cliff, what happens in a 30-second spike ten times normal, and what breaks after eight quiet hours? This lesson finds all three on purpose. **A breakpoint test climbs slowly until a threshold breaks and stops there, naming the rate. A spike test asks whether a short burst is survived by shedding instead of queueing. A soak test runs ordinary load for hours to find leaks that only appear slowly.** Each answers a different question; confusing them wastes all four.

This is part 2 of 2. Part 1 built the rush. Here: the login cliff, the system breakpoint, spike shedding at the gateway, the overnight soak, and the chat under load.

## Where we stopped
<!-- bite: 54e2a102-79ec-4db9-ad0f-fd1160c9d754 -->

Part 1 proved 40 visits a second passes, with thresholds. It did not say whether 60 also passes, whether a radio mention (400/s for 30 s) melts the server for a minute afterwards, or whether something leaks an hour at a time. Those are different failure shapes, and each needs its own test.

## Think of it like this
<!-- bite: f0e026ed-6fe4-4645-9c5d-d36b7ae0a7cd -->

Finding a pot's limit isn't done by cooking one plate more each day. Mama fills it past the brim on a quiet afternoon (stress), learns exactly when it boils over (breakpoint), practises the lunch-rush announcement that turns people away politely for two minutes (spike shedding), and leaves it simmering overnight to see if it slowly leaks (soak).

**Where the picture stops working.** A pot boils over visibly. A server queues invisibly: requests wait in pools and sockets while every graph looks "busy but fine" until the wait itself becomes the outage.

## Terms used in this lesson
<!-- bite: 88583393-2bde-466d-97b6-0339ab34ae09 -->

1. **Capacity**: This is the most work per second a fixed resource can do: workers ÷ time each job holds one.
2. **Cliff**: This is the load where waiting starts growing without bound — below it, fine; above it, worse every second the overload lasts.
3. **Load shedding**: This is refusing work fast (503 + `Retry-After`) when the queue would make it wait too long, instead of accepting everything into a growing queue.
4. **Soak test**: This is hours of ordinary load, watching for slow growth — heap floor, pool size, table sizes, disk.
5. **Breakpoint**: This is the arrival rate where a threshold first breaks, found by climbing slowly with `abortOnFail`.

## Step 1: what logins cost — capacity on paper, Python's two pools
<!-- bite: a47c97f6-be39-411d-862d-fd1385246d7e -->

Start with arithmetic, before any test. Authentication 1's argon2id takes about **50 ms** of CPU per hash, run via `asyncio.to_thread` (batch 5) so the loop stays free. `to_thread` runs on the default executor, whose thread count is `min(32, cpu_count + 4)` — on a 4-core box, 8 threads. So:

```text
capacity = threads ÷ time per job = 8 ÷ 0.05 s = 160 hashes a second, per API process
```

Every signup and every login is one hash. So one API process can sign up and log in at most about 160 people a second on that box, however fast the rest of the code is. That number is a guess until it's measured. The stress test measures it. (The honest Python wrinkle, from Profiling: pure-Python CPU work under the GIL would *not* scale with those threads — argon2's C implementation releases the GIL, which is the only reason threads help here. The formula is `workers ÷ time` only for work that actually runs in parallel.)

The same rule works for anything with a fixed number of workers:
**capacity = workers ÷ time each job holds one**. The Postgres pool (10 connections, each order holding one for ~5 round trips), the worker's job concurrency, the notification sender's batch — each has a capacity you can work out on paper first. And above all of them in this subject sits the event loop itself: one loop, one thread, so loop capacity is `1 ÷ loop-time per request`, and a single 3-second blocking call (Profiling) spends the entire loop's budget for three seconds regardless of pools.

## Step 2: a stress test, in steps
<!-- bite: f207a22f-277d-4661-8341-fdfe09fd6894 -->

`load/stress-logins.js` sends signups and logins at a rising rate, two minutes per step (steps around the predicted 160/s cliff for an 8-thread box — adjust to your machine's measured hash time):

```js
export const options = {
  scenarios: {
    newcomers: {
      executor: "ramping-arrival-rate",
      startRate: 40, timeUnit: "1s", preAllocatedVUs: 300, maxVUs: 2000,
      stages: [
        { duration: "10s", target: 40 },  { duration: "2m", target: 40 },
        { duration: "10s", target: 80 },  { duration: "2m", target: 80 },
        { duration: "10s", target: 120 }, { duration: "2m", target: 120 },
        { duration: "10s", target: 160 }, { duration: "2m", target: 160 },
        { duration: "10s", target: 200 }, { duration: "2m", target: 200 },
        { duration: "10s", target: 240 }, { duration: "2m", target: 240 },
      ],
    },
  },
  thresholds: { "http_req_duration{name:login}": ["p(95)<1000"] },
};

export default function () {
  const email = `stress-${__VU}-${__ITER}-${Date.now()}@mamaput.test`;
  const body = JSON.stringify({ email, password: "a-long-test-password", name: "Stress" });
  const params = { headers: { "Content-Type": "application/json" } };
  http.post(`${__ENV.BASE_URL}/v2/auth/signup`, body, { ...params, tags: { name: "signup" } });
  http.post(`${__ENV.BASE_URL}/v2/auth/login`, body, { ...params, tags: { name: "login" } });
}
```

Each visit makes **two** hashes (signup, then login), so the hash rate is twice the arrival rate. Read the results as hashes per second. (The signup limit and login limit are per address, and every request here comes from one address: this test runs with those limits raised in the load environment, and says so in `load/README.md`.)

Read the cliff with the queue arithmetic: below capacity nothing queues; above it, every second adds (arrival − capacity) waiting jobs. At 200 hashes/s against a 160/s capacity, 40 more queue every second — after a 2-minute step, 4,800 waiting, and the newest login waits 4,800 ÷ 160 = 30 seconds. There's no "a bit slow" in between. Under capacity, fine; over it, the wait grows for as long as the overload lasts. Your measured cliff will be where your hashes really are, which is the point of running it.

What to do about it:

1. **Size the executor to the cores**: `asyncio`'s default thread pool follows CPU count; on a many-core box, set the loop's executor explicitly (`loop.set_default_executor(ThreadPoolExecutor(max_workers=cores))`) — more threads than cores doesn't help CPU work like argon2.
2. **Run more copies of the API** behind the gateway (Scaling Out 1). Each has its own loop and pool threads.
3. **Never weaken the hash to go faster.** The cost is what protects passwords (Authentication 1).
4. **Refuse quickly when full** (Step 4), so the queue can't grow without limit.

## Seeing the cliff
<!-- bite: 2be3bfc8-8792-4561-9ee3-672c7cd16bd2 -->

Hashes per second against the queue, one step at a time.

![A promotion brings 400 requests a second for 30 s to a server that does 200: queued, (400 - 200) x 30 = 6,000 are waiting at the end, the last waited 30 s, and it takes 6,000 / (200 - 40) = 37.5 s more to recover at 40 a second; shedding at 1 s of queue keeps 200 waiting, refuses 5,800 at once with 503 and Retry-After, and recovers in 200 / (200 - 40) = 1.25 s; logins cliff the same way at capacity hashes/s, queue growing by the excess every second](../../../images/fa-spike.svg)

## Step 3: the breakpoint
<!-- bite: 58822615-19e3-4cab-ae0d-686c3a26c6ec -->

The stress test shows the cliff for logins. The **breakpoint test** finds the whole system's limit for the ordinary visit mix: raise the arrival rate slowly until a threshold breaks, and stop there.

```js
export const options = {
  scenarios: {
    climb: {
      executor: "ramping-arrival-rate", startRate: 10, timeUnit: "1s",
      preAllocatedVUs: 1000, maxVUs: 5000,
      stages: [{ duration: "30m", target: 400 }],             // slowly, so you can see where
    },
  },
  thresholds: {
    "http_req_duration{name:menu}": [{ threshold: "p(95)<300", abortOnFail: true, delayAbortEval: "1m" }],
    http_req_failed: [{ threshold: "rate<0.01", abortOnFail: true }],
  },
};
```

`abortOnFail` stops the test the moment a threshold breaks; the time it stopped tells you the rate. Write it in `RESULTS.md` along with **what broke first**: in this subject, in order of likelihood, loop lag (one loop, everything queues behind its current coroutine), then the pool's waiting count, then Postgres, then Redis. That's your bottleneck, and the next thing to fix or scale. For the rest of this lesson, say Mama Put's breakpoint is **200 requests a second** per API copy.

## Step 4: surviving a spike — shedding at the gateway
<!-- bite: fd73a345-d405-4d7d-8783-39468848b256 -->

The radio mention: for 30 seconds, 400 requests a second, against a capacity of 200. What happens next depends on one decision: **queue everything**, or **refuse what can't be done in time**.

Queuing everything feels kinder, and it's worse. Every request in that queue waits up to 30 seconds, most of the customers have given up by then (and their phones retried, adding to the queue), and even after the spike ends, normal customers wait over half a minute more while the backlog drains: 6,000 waiting, draining at 200 − 40 = 160/s, takes 6,000 ÷ 160 = 37.5 s.

Shedding keeps the queue short: whatever can be served within about a second is served fast; the rest get an immediate `503 Service Unavailable` with `Retry-After: 2`, which the phone app shows as "Busy, trying again…" and retries with jitter. The system is back to normal 200 ÷ 160 = 1.25 seconds after the spike.

Mama Put sheds in two places, both shaped for this subject:

1. **At the gateway** (batch 10's app): a concurrency middleware counts in-flight requests (`asyncio` counter incremented before proxying, decremented in `finally` — await-free mutation on one loop, so no lock). Past the limit (about one second's worth of capacity), it answers 503 + `Retry-After: 2` itself, without proxying. The kitchen stream and rider chat are exempt paths: long-lived answers must never be shed mid-flight.
2. **At the auth routes**: logins and signups get the same treatment with a smaller in-flight cap (about a second's worth of hashing), because those are the calls whose queue grows 30-second waits (Step 2). The 81st concurrent login gets a fast 503 instead of queueing behind argon2.

Then run the spike, `load/spike.js`: 40 visits a second for 2 minutes, 400 for 30 seconds, back to 40 for 3 minutes. Pass means: the p95 for the visits that weren't shed is under its threshold during the spike, every refused request was a fast `503` (not a timeout), and the p95 is back to normal within 10 seconds of the spike ending.

## Step 5: a soak — and the Python-shaped leak
<!-- bite: 8e948121-95e4-4809-8eaf-9532892b1d2e -->

Some bugs need hours. Here's the Python-shaped one: an unbounded in-process structure. A route (or a hub listener set, or a cache) keeps one entry per request/connection and never evicts — the Splitting Out 4 local-cache lesson's failure mode, at process scale. With no size cap and no TTL on the structure, memory grows by (entry size × rate) forever: invisible at minute ten, fatal at hour eight when the container's memory limit kills the process.

The soak test is the lunch-rush visit at `constant-arrival-rate`, 20 a second, for **8 hours**, overnight. Watch the things that grow:

1. **The heap's floor** (Profiling), not its peaks — `min_over_time` of process memory.
2. **Structure sizes**: expose the lengths that must not grow unbounded (a gauge per in-process cache/hub set) and watch them at hour 8 vs hour 1.
3. **The pool**: connections total/idle/waiting. Total should stay at 10 and waiting at 0.
4. **Redis memory** (`used_memory` from `redis-cli info memory`), for keys written without an expiry.
5. **Table sizes**: `idempotency_keys`, `outbox`, `deliveries`. Anything without a cleanup job grows forever.
6. **Disk**: logs and Docker's own files.

A soak **passes** when the graph of each of those is flat at the end, and **evidence** when something leaks is a `tracemalloc` snapshot pair (Profiling, Step 5): growth ranked by allocation site, not a guess. The fix for the classic shape is the rule from Data with PostgreSQL 3 generalised: every per-request/per-connection structure gets a bound (size cap, TTL, or `finally`-unregister), and every transaction goes through the helper whose `finally` always releases.

(The pool-leak arithmetic from the slot text is worth keeping as the shape of the argument: one connection lost per 50,000 requests at 20/s = 72,000/h ÷ 50,000 = 1.44 lost an hour; a pool of 10 empties after 10 ÷ 1.44 ≈ 6.9 hours. In this subject the equivalent leak is an unreleased pooled connection from a hand-rolled transaction — same arithmetic, same Tuesday-afternoon outage.)

## Step 6: WebSockets under load
<!-- bite: 3f8a2108-5d70-4141-8b3d-32c7389f874e -->

The rider chat (WebSockets 1) is a different kind of load: few requests, many **open connections**, and messages that must arrive quickly. The test, `load/chat.js`, uses k6's WebSockets module. Every pair of virtual users shares one chat: even numbers play the customer, odd ones the rider:

- Each connection first fetches a stream ticket over HTTP (the real flow, backoff and all).
- Then, every 5 seconds, the customer sends a message; the rider echoes a reply. k6 records message round-trip time and errors.
- Connections ramp to 2,000 pairs (4,000 sockets) and hold for 10 minutes.

Pass means: p95 message latency under 1 second at 4,000 sockets, no disconnect storms, and the API's loop-lag gauge flat — chat load is mostly *waiting* (sockets parked), which Python handles well until message rates make the loop itself the bottleneck. Watch the gateway relay too (batch 10): it now carries two pumps per chat socket, and its loop lag is a separate graph from the API's.

## The Python in this lesson
<!-- bite: dbd94dec-6e9a-4428-a11f-566405589723 -->

1. **`capacity = workers ÷ time`**: The same arithmetic as every runtime, with this subject's two worker pools named: the `to_thread` executor (argon2, GIL-releasing C work only) and the asyncpg pool (10 connections × round trips held). Threads only parallelise what releases the GIL.
2. **One loop = one worker for Python bytecode**: loop capacity is `1 ÷ loop-time per request`. A 3 s blocking call spends three seconds of the entire process's capacity — the cliff no pool tuning fixes.
3. **Shedding middleware counters**: in-flight counts mutated in await-free stretches need no lock on one loop; the decrement lives in `finally` so cancellations can't leak slots.
4. **`tracemalloc` snapshots as soak evidence**: allocation-site diffs turn "memory grows" into "this line grows", which is the only form in which the fix is obvious.
5. **Gateway shedding with `Retry-After`**: the 503 is a problem+json body (batch 2's shape) plus the header, so clients retry with the jitter of batch 6/66 rather than instantly.

## Your project so far
<!-- bite: 58d17db5-6e25-4b82-97dc-1b87ab693639 -->

```text
mama-put/
└── load/
    ├── stress-logins.js     ← NEW: stepped arrival rate 40→240/s, login p95 threshold
    ├── spike.js             ← NEW: 40/s, spike 400/s for 30 s, recover; pass = fast 503s only
    ├── soak.js              ← NEW: constant 20/s for 8 h (overnight)
    └── chat.js              ← NEW: 2,000 chat pairs over k6 WebSockets + real ticket flow
    (system changes: gateway + auth shedding middleware; loop-lag + in-flight gauges)
```

Only the new files are shown.

## Common mistakes
<!-- bite: e51dd185-092e-47d6-b4f5-bd38d0359bde -->

1. **Thread-count superstition.** More `to_thread` threads than cores doesn't speed CPU work; and pure-Python work doesn't parallelise under the GIL at all. Measure the cliff; don't guess it.
2. **Queueing everything kindly.** A 30-second queue is a 30-second outage with extra customers. Shed fast with 503 + `Retry-After`.
3. **A 10-minute soak.** The leaks that matter (1.44 connections/hour, 15 MB/hour floors) are invisible at minute ten. Hours, or it didn't happen.
4. **Watching peaks.** Soak graphs must be flat at hour 8 vs hour 1 — floors and totals, not spikes.
5. **Load-testing chat with HTTP tools.** Sockets are a different resource (file descriptors, per-socket pumps, relay tasks). Test them as sockets.

## Check your understanding
<!-- bite: 9d0e3a69-4cd3-43ea-b7d0-db938c59662b -->

Try each one before you open the answer.

1. <!-- q: exact id="4ddecb5b" answer="160" -->
   The executor has 8 threads and each argon2 hash takes 50 ms of CPU. What is the login capacity per API process, in hashes per second?

   <details><summary>Answer</summary>

   160/s (8 ÷ 0.05 s). Each visit makes 2 hashes (signup + login), so arrivals cliff at half that rate. The number is a paper prediction the stress test then measures.

   </details>

2. <!-- q: open id="bbe7817d" -->
   At 200 hashes/s against 160/s capacity for a 2-minute step, how many jobs are waiting at the step's end, and how long does the newest wait?

   <details><summary>Answer</summary>

   40/s × 120 s = 4,800 waiting; the newest waits 4,800 ÷ 160 = 30 s. Below capacity nothing queues; above it the wait grows by the excess every second the overload lasts — there is no "a bit slow" middle.

   </details>

3. <!-- q: exact id="bf8cd4a4" answer="37.5" -->
   Spike: 400/s for 30 s against 200/s capacity, normal load 40/s. Queuing everything, how many seconds to recover after the spike ends?

   <details><summary>Answer</summary>

   37.5 s: backlog (400 − 200) × 30 = 6,000, draining at 200 − 40 = 160/s, so 6,000 ÷ 160 = 37.5 s. Shedding at 1 s of queue refuses 5,800 fast and recovers in 200 ÷ 160 = 1.25 s.

   </details>

4. <!-- q: open id="17f973f7" -->
   In this subject, what breaks *first* as the breakpoint climb passes capacity — and why is it different from a threaded runtime's answer?

   <details><summary>Answer</summary>

   Loop lag: one event loop runs all Python bytecode, so saturating it stalls every awaiter at once — there is no spare thread to absorb requests. In threaded runtimes the pool or CPU saturates per-core first; here `loop_lag_seconds` climbing is the cliff's edge, ahead of pool waits.

   </details>

5. <!-- q: exact id="c1a52954" answer="6.9" -->
   A leak loses 1 connection per 50,000 requests at 20 requests/s (10-connection pool). After about how many hours is the pool empty?

   <details><summary>Answer</summary>

   About 6.9 hours: 20 × 3,600 ÷ 50,000 = 1.44 lost per hour, and 10 ÷ 1.44 ≈ 6.9. A 10-minute test loses 0.24 of a connection and passes — the soak exists to catch exactly this shape.

   </details>

## Practice
<!-- bite: 4468e254-9f2b-413d-9a60-c74adfb7296e -->

1. Run the stepped stress test and record the measured cliff against the paper capacity in `RESULTS.md`.
2. Run the spike with shedding on, then off (scratch config), and compare recovery times and error shapes.
3. Start the 8-hour soak overnight; in the morning, diff `tracemalloc` snapshots and the floor graphs before touching anything.

**Done when** the measured login cliff is written down next to the predicted one; the spike passes with fast 503s and ~1 s recovery (and the queue-everything variant demonstrably fails); the soak ends flat on every watched graph or names its leak by allocation site; and 4,000 chat sockets hold p95 message latency under 1 s.

## Before moving on
<!-- bite: 70ac0d58-5608-4302-9395-bb132d72d252 -->

Mama Put now knows its numbers: where the cliff is, how a spike is survived by shedding, and what eight hours does to its floors. Load testing turned "should be fast enough" into measured capacities with names.

Numbers alone don't decide anything, though. The next two lessons turn them into promises — how reliable is *reliable enough*, how fast may the budget burn, and then they break things on purpose to check the promises hold.

**Next:** [[backend/frameworks/fastapi/08-production/081-slos-and-chaos-1|SLOs and Chaos 1: How Reliable Is Reliable Enough]]. Targets in customers' terms, error budgets, and burn-rate alerts.

## Related
<!-- bite: 1bbb39c3-4424-453c-b60d-a9397d54a03a -->

- [[backend/frameworks/fastapi/08-production/079-load-testing-1|Previous: Load Testing 1]]
- [[backend/frameworks/fastapi/08-production/078-profiling|Profiling]] — loop lag, the first cliff signal here
- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] — where spike shedding lives

## About this lesson
<!-- bite: 18ab9b9c-81c4-4dd0-9d1f-4f76a619337c -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/080-load-testing-2|Load Testing 2]] in FastAPI idiom, and not run. Adaptations pinned: capacity arithmetic is stated for this subject's actual scarce resources — the `asyncio.to_thread` executor (8 threads on 4 cores ⇒ 160 argon2 hashes/s predicted, with the GIL honesty that only GIL-releasing work parallelises) and the 10-connection asyncpg pool — plus the single-loop cliff (`1 ÷ loop-time`, lag as first signal, explicitly different from threaded runtimes); the stepped stress numbers and queue growth (2,400/7,200-style arithmetic scaled to the executor) and spike shedding (6,000 queued / 37.5 s recovery vs 5,800 fast 503s / 1.25 s recovery, asserted in-diagram from the shared Express model) are taught with gateway + auth-route shedding middleware in asyncio shape (await-free counters, `finally` decrements); the soak leak is taught in Python's shape (unbounded in-process structures, pool-connection arithmetic 1.44/h ⇒ pool empty ≈6.9 h retained as the shape of the argument) with `tracemalloc` diffs as evidence; chat load goes through the gateway relay's pumps. Live-check risks: executor sizing defaults in the installed Python, k6 WebSocket module behaviour against the gateway relay, soak-resource observability (structure-size gauges), and single-loop saturation behaviour of the fake Paystack under spike load.
- **Level:** Advanced. Lesson 80, part 2 of 2 on load testing, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers paper capacity for the executor and pool, the stepped login cliff and queue arithmetic, the breakpoint climb, spike shedding at the gateway and auth routes, the 8-hour soak with leak evidence, and WebSocket chat load.
