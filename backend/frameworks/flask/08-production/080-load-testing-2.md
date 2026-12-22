---
id: 6caf2969-0122-4565-8c76-e8f7386563fa
---

# Load Testing 2: Stress, Spikes, Soaks and WebSockets

**A stress test raises load in steps past capacity to find where waiting starts.**

## Before you start
<!-- bite: 91c29c1b-3ec7-4f27-a029-fdc05891d3b9 -->

You should have the load environment, seed data, visit mix and thresholds from [[backend/frameworks/flask/08-production/079-load-testing-1|Load Testing 1]], and the hot-path costs from Authentication 1 (argon2's ~60 ms, GIL-releasing C work).

After this lesson you will be able to:

1. Work out capacity on paper (`workers ÷ time per job`) for this subject's two scarce resources: request threads and the Postgres pool, with CPU cores as the second cap.
2. Run a stepped stress test and a breakpoint climb, and read the queue arithmetic at the cliff.
3. Survive a spike by shedding load at the gateway with fast 503s, instead of queueing everything.
4. Soak for eight hours watching floors (heap, structures, pool, tables), and load the rider chat's open connections as sockets holding threads.

## What stress, spike and soak tests are
<!-- bite: de6ad958-de93-4e3f-9101-80e3c65e469d -->

The lunch rush passes at 40 visits a second. So where exactly is the cliff, what happens in a 30-second spike ten times normal, and what breaks after eight quiet hours? This lesson finds all three on purpose. **A breakpoint test climbs slowly until a threshold breaks and stops there, naming the rate. A spike test asks whether a short burst is survived by shedding instead of queueing. A soak test runs ordinary load for hours to find leaks that only appear slowly.** Each answers a different question; confusing them wastes all four.

This is part 2 of 2. Part 1 built the rush. Here: the login cliff, the system breakpoint, spike shedding at the gateway, the overnight soak, and the chat under load.

## Where we stopped
<!-- bite: ebfec120-1f89-4824-996f-ce25844db7b3 -->

Part 1 proved 40 visits a second passes, with thresholds. It did not say whether 60 also passes, whether a radio mention (400/s for 30 s) melts the server for a minute afterwards, or whether something leaks an hour at a time. Those are different failure shapes, and each needs its own test.

## Think of it like this
<!-- bite: 47923d92-fcbd-4826-8a06-241767ccd67d -->

Finding a pot's limit isn't done by cooking one plate more each day. Mama fills it past the brim on a quiet afternoon (stress), learns exactly when it boils over (breakpoint), practises the lunch-rush announcement that turns people away politely for two minutes (spike shedding), and leaves it simmering overnight to see if it slowly leaks (soak).

**Where the picture stops working.** A pot boils over visibly. A server queues invisibly: requests wait in thread backlogs and pools while every graph looks "busy but fine" until the wait itself becomes the outage.

## Terms used in this lesson
<!-- bite: 4d5daf24-9184-427a-8e89-390b140c3a95 -->

1. **Capacity**: This is the most work per second a fixed resource can do: workers ÷ time each job holds one.
2. **Cliff**: This is the load where waiting starts growing without bound: below it, fine; above it, worse every second the overload lasts.
3. **Load shedding**: This is refusing work fast (503 + `Retry-After`) when the queue would make it wait too long, instead of accepting everything into a growing queue.
4. **Soak test**: This is hours of ordinary load, watching for slow growth: heap floor, structure sizes, pool size, table sizes, disk.
5. **Breakpoint**: This is the arrival rate where a threshold first breaks, found by climbing slowly and stopping there.

## Step 1: what logins cost, capacity on paper for threaded Flask
<!-- bite: bf8994af-3c67-4d3f-a1fa-742d06c3f8de -->

Start with arithmetic, before any test. Authentication 1 measured argon2id at about **60 ms** of CPU per hash. A hash is GIL-releasing C work, so threads genuinely overlap it, and this deployment has 16 request threads (4 gunicorn workers × 4 threads, Production Config and Docker 1) in 4 processes. Two caps, and the smaller one wins:

```text
thread cap  = 16 threads ÷ 0.06 s ≈ 266 hashes a second (fleet)
core cap    = 4 cores ÷ 0.06 s ≈ 66 hashes a second (fleet, on a 4-vCPU box)
capacity    = min(thread cap, core cap) ≈ 66 hashes a second
```

Every signup and every login is one hash, so on that box the fleet can sign up and log in at most about 66 people a second however fast the rest of the code is, and each single worker process caps lower still: 4 threads ÷ 0.06 ≈ 66 hashes a second by threads, but roughly one core's worth, about 16 a second, by CPU when its three process-mates are busy too. Those numbers are paper predictions until measured. The stress test measures them, and the honest wrinkle from Profiling stands behind the core cap: pure-Python work under the GIL would *not* scale with threads at all. The formula `workers ÷ time` holds only for work that actually runs in parallel.

The same rule works for anything with a fixed number of workers: **capacity = workers ÷ time each job holds one**. Each worker's Postgres pool (10 connections, each order holding one for ~5 round trips), the worker job runner's threads, the notification sender's batch, each has a paper capacity. And above them all in this subject sits thread occupancy itself: 16 threads fleet-wide, so a single 3-second CPU burn (Profiling) spends one thread for three seconds and inflates its GIL-mates, and sixteen simultaneous burns spend the fleet.

## Step 2: a stress test, in steps
<!-- bite: ac6f79d5-8aff-4732-8056-112d95e539e9 -->

`load/stress.py` reuses part 1's open generator with stepped stages (stages around the predicted cliff: arrivals making two hashes each, so hash rate is twice the visit rate):

```python
STAGES = [(40, 120), (80, 120), (120, 120), (160, 120), (200, 120), (240, 120)]
# (visits per second, seconds): two minutes per step, read results as hashes/s
```

Each visit makes **two** hashes (signup, then login), so the hash rate is twice the arrival rate. Read the results as hashes per second. (The signup limit and login limit are per address, and every request here comes from one address: this test runs with those limits raised in the load environment, and says so in `load/README.md`.)

Read the cliff with the queue arithmetic: below capacity nothing queues; above it, every second adds (arrival − capacity) waiting jobs. Worked example with a measured capacity of 160 hashes/s on your box: at 200 hashes/s, 40 more queue every second, after a 2-minute step 4,800 waiting, and the newest login waits 4,800 ÷ 160 = 30 seconds. There's no "a bit slow" in between. Under capacity, fine; over it, the wait grows for as long as the overload lasts. Your measured cliff will be where your hashes really are, which is the point of running it.

What to do about it:

1. **Size threads to cores, per process**: more threads than cores doesn't speed CPU work like argon2, and past the core cap extra threads only deepen the queue. Four workers on four cores is the honest starting shape.
2. **Run more copies of the API** behind the gateway (Scaling Out 1). Each process brings its own cores' share, pool and threads.
3. **Never weaken the hash to go faster.** The cost is what protects passwords (Authentication 1).
4. **Refuse quickly when full** (Step 4), so the queue can't grow without limit.

## Seeing the cliff
<!-- bite: 4a3f9524-fba2-4c29-b9f1-d8b05d8810d5 -->

Hashes per second against the queue, one step at a time, and the spike arithmetic from Step 4 made visible.

![Above capacity the queue grows by the excess every second: at two hundred hashes a second against a capacity of one hundred sixty, forty eight hundred jobs wait after a two minute step and the newest waits thirty seconds, and in the spike four hundred a second for thirty seconds against a capacity of two hundred queues everything to recover in thirty seven point five seconds while shedding at one second of queue refuses fifty eight hundred fast and recovers in one point two five seconds.](../../../images/fl11a-cliff.svg)

## Step 3: the breakpoint
<!-- bite: 6d09454b-55a3-4aa1-be6f-0c5ce45390cc -->

The stress test shows the cliff for logins. The **breakpoint test** finds the whole system's limit for the ordinary visit mix from part 1: raise the arrival rate slowly until a threshold breaks, and stop there. In the generator, that is `open_rush` with one long ramp (10/s climbing to 400/s over 30 minutes) plus a results check every minute: the first minute whose menu p95 breaks 300 ms (or failures cross 1%) stops the run, and the rate at that minute is the breakpoint. Write it in `RESULTS.md` along with **what broke first**: in this subject, in order of likelihood, one worker's thread occupancy pinning at its thread count, then pool waiting above zero, then Postgres, then Redis. That's your bottleneck, and the next thing to fix or scale. For the rest of this lesson, say Mama Put's breakpoint is **200 requests a second** for the deployment.

## Step 4: surviving a spike, shedding at the gateway
<!-- bite: 5d219dfb-ea0a-489c-8926-3d5f68d217cb -->

The radio mention: for 30 seconds, 400 requests a second, against a capacity of 200. What happens next depends on one decision: **queue everything**, or **refuse what can't be done in time**.

Queuing everything feels kinder, and it's worse. Every request in that queue waits up to 30 seconds, most of the customers have given up by then (and their phones retried, adding to the queue), and even after the spike ends, normal customers wait over half a minute more while the backlog drains: 6,000 waiting, draining at 200 − 40 = 160/s, takes 6,000 ÷ 160 = 37.5 s.

Shedding keeps the queue short: whatever can be served within about a second is served fast; the rest get an immediate `503 Service Unavailable` with `Retry-After: 2`, which the phone app shows as "Busy, trying again…" and retries with jitter. The system is back to normal 200 ÷ 160 = 1.25 seconds after the spike.

Mama Put sheds in two places, both shaped for threaded Flask:

1. **At the gateway** (API Gateway's factory): a concurrency guard counts in-flight proxied requests. Threaded Flask has no single loop to mutate counters on, gateway threads share one process, so the counter is a plain int behind the same `threading.Lock` arithmetic-only rule as Security 1's buckets, incremented before proxying and decremented in a `finally` (API Gateway's streaming generator already taught that shape). Past the limit (about one second's worth of capacity), it answers 503 + `Retry-After: 2` itself, without proxying. The kitchen stream and rider chat route rows are exempt: long-lived answers must never be shed mid-flight, and under threaded Flask they hold threads by design, which Step 6 measures.
2. **At the auth routes**: logins and signups get the same treatment with a smaller in-flight cap (about a second's worth of hashing), because those are the calls whose queue grows 30-second waits (Step 2).

Then run the spike: 40 visits a second for 2 minutes, 400 for 30 seconds, back to 40 for 3 minutes, as `open_rush` stages. Pass means: the p95 for the visits that weren't shed is under its threshold during the spike, every refused request was a fast `503` (not a timeout), and the p95 is back to normal within 10 seconds of the spike ending.

## Step 5: a soak, and the threaded leak catalogue
<!-- bite: 6e449999-9e11-4c21-89c9-c69b6cfb8321 -->

Some bugs need hours. Here are this subject's shapes, all unbounded in-process structures: a hub listener set that keeps one entry per dead connection (Profiling's missing `finally`), a click counter dict keyed by links nobody aggregates away, a cache that forgot its cap. With no size cap and no TTL on the structure, memory grows by (entry size × rate) forever: invisible at minute ten, fatal at hour eight when the container's memory limit kills the process.

The soak test is the lunch-rush visit at a constant 20 arrivals a second for **8 hours**, overnight. Watch the things that grow:

1. **The heap's floor** (Profiling), not its peaks: `min_over_time` of process memory, per worker.
2. **Structure sizes**: expose the lengths that must not grow unbounded (a gauge per hub listener set, per pending-click dict, per local cache) and watch them at hour 8 vs hour 1.
3. **Thread occupancy and the pool**: in-use should saw and return, waiting should stay at 0, pool total should stay at its configured size per worker.
4. **Redis memory** (`used_memory` from `redis-cli info`), for keys written without an expiry.
5. **Table sizes**: `idempotency_keys`, `outbox`, `deliveries`. Anything without a cleanup job grows forever.
6. **Disk**: logs and Docker's own files.

A soak **passes** when the graph of each of those is flat at the end, and **evidence** when something leaks is a `tracemalloc` snapshot pair (Profiling, Step 5): growth ranked by allocation site, not a guess. The fix for the classic shapes is the rule from Data with PostgreSQL 3 generalised: every per-request/per-connection structure gets a bound (size cap, TTL, or `finally`-unregister), and every borrowed connection goes through `with pool.connection()`, whose `finally` always releases.

(The pool-leak arithmetic from the slot text is worth keeping as the shape of the argument: one connection lost per 50,000 requests at 20/s = 72,000/h ÷ 50,000 = 1.44 lost an hour; a pool of 10 empties after 10 ÷ 1.44 ≈ 6.9 hours. In this subject the equivalent leak is an unreleased pooled connection from a hand-rolled borrow that skipped its `finally`: same arithmetic, same Tuesday-afternoon outage, per worker.)

## Step 6: the chat under load, sockets holding threads
<!-- bite: c9453faf-94c8-4e66-9269-5906bde7cb42 -->

The rider chat (WebSockets 1) is a different kind of load: few requests, many **open connections**, and messages that must arrive quickly. And here threaded Flask differs from its siblings in a way the test exists to expose: in the single-loop subjects a parked socket costs a coroutine; in Flask-Sock each open chat holds its handler **thread** for the life of the connection. Sockets are threads here. Count them as threads.

The test, `load/chat.py`, extends the generator with a sync WebSocket client (the `websockets` package's sync API, named here as the client, installed for the load environment only): every pair of threads shares one chat, even numbers play the customer, odd ones the rider. Each connection first fetches its ticket over HTTP (the real flow, backoff and all), then every 5 seconds the customer sends a message and the rider echoes a reply. Connections ramp up and hold for 10 minutes.

Do the socket arithmetic before running anything: 2,000 pairs = 4,000 sockets = 4,000 handler threads, plus one open file descriptor each. Sixteen API threads cannot hold that, and are not meant to: chat connections belong on dedicated chat capacity (their own worker processes with large thread counts, and a raised open-file limit, since 4,000 sockets alone exceed a default 1,024 limit). The API workers' occupancy must stay flat during the chat test precisely because chat threads are not theirs. That separation is the Flask-shaped finding of this step, pinned against the siblings aloud: there, chat load probes loop lag; here, it probes thread and descriptor budgets, and the pass criteria are socket-capacity criteria.

Pass means: p95 message latency under 1 second at the chat capacity under test, no disconnect storms, the API workers' occupancy flat, and the gateway relay's own threads accounted (the gateway carries chat traffic earlier than the API does; its occupancy is a separate graph from the API's).

## The Python in this lesson
<!-- bite: 0f3dbe1f-40a1-44ff-a0ea-c966e09f4dfc -->

1. **`capacity = min(thread cap, core cap)`**: threaded Flask's paper capacity needs both caps. Threads parallelise only parallel work (argon2's C code, I/O); pure-Python work caps at one core per process however many threads you stack.
2. **Lock-guarded counters in shedding middleware**: gateway threads share a process, so in-flight counts are ints behind `threading.Lock`, held for arithmetic only. The decrement lives in `finally` so a crashed proxy call can't leak a slot forever.
3. **503 + `Retry-After` as a problem response**: the shed answer is this subject's problem shape plus the header, so clients retry with jitter (Calling Safely 1) rather than instantly, and refuse-fast is measurable as fast, not as timeouts.
4. **`tracemalloc` snapshots as soak evidence**: allocation-site diffs turn "memory grows" into "this line grows", which is the only form in which the fix is obvious.
5. **Sockets are threads here**: each flask-sock handler thread plus one file descriptor per connection. Socket capacity is thread-count and `ulimit -n` arithmetic, not loop arithmetic.

## Your project so far
<!-- bite: c56fa1f4-db77-423a-870a-539075027c2a -->

```text
mama-put/
└── load/
    ├── stress.py              ← NEW: stepped arrivals 40->240/s (2 hashes each), login thresholds
    ├── spike.py               ← NEW: 40/s, spike 400/s for 30 s, recover; pass = fast 503s only
    ├── soak.py                ← NEW: constant 20/s for 8 h (overnight)
    └── chat.py                ← NEW: chat pairs over real sockets + real ticket flow
    (system changes: gateway + auth shedding guards; occupancy, pool-waiting and structure-size gauges)
```

Only the new files are shown.

## Common mistakes
<!-- bite: f459a7d3-97a3-4524-85ae-51ee40074dfb -->

1. **Thread-count superstition.** More threads than cores doesn't speed CPU work like argon2; and pure-Python work doesn't parallelise under the GIL at all. Measure both caps; don't guess either.
2. **Queueing everything kindly.** A 30-second queue is a 30-second outage with extra customers. Shed fast with 503 + `Retry-After`.
3. **A 10-minute soak.** The leaks that matter (1.44 connections/hour, 15 MB/hour floors) are invisible at minute ten. Hours, or it didn't happen.
4. **Watching peaks.** Soak graphs must be flat at hour 8 vs hour 1: floors and totals, not spikes.
5. **Loading chat with HTTP assumptions.** Sockets here hold threads and file descriptors. Test them as sockets, on their own capacity, with the API's occupancy watched for flatness.

## Check your understanding
<!-- bite: 0348e8aa-f222-487d-8752-f59584d813c5 -->

Try each one before you open the answer.

1. <!-- q: exact id="23210e4e" answer="66" accept="67" -->
   4 cores, each argon2 hash takes 60 ms of one core. What is the fleet core-capacity in hashes per second, and why might the thread cap (about 266/s) mislead?

   <details><summary>Answer</summary>

   About 66/s (4 ÷ 0.06). The 16-thread cap assumes 16 hashes run truly in parallel, but CPU-bound hashes share 4 cores: capacity is the minimum of the caps, so the core cap binds first. (Your box's measured hash time moves both numbers; the rule is the lesson's.)

   </details>

2. <!-- q: open id="a1a45a93" -->
   At 200 hashes/s against 160/s capacity for a 2-minute step, how many jobs are waiting at the step's end, and how long does the newest wait?

   <details><summary>Answer</summary>

   40/s × 120 s = 4,800 waiting; the newest waits 4,800 ÷ 160 = 30 s. Below capacity nothing queues; above it the wait grows by the excess every second the overload lasts. There is no "a bit slow" middle.

   </details>

3. <!-- q: exact id="d0d6dabd" answer="37.5" -->
   Spike: 400/s for 30 s against 200/s capacity, normal load 40/s. Queuing everything, how long to recover after the spike ends?

   <details><summary>Answer</summary>

   37.5 s: backlog (400 − 200) × 30 = 6,000, draining at 200 − 40 = 160/s, so 6,000 ÷ 160 = 37.5 s. Shedding at 1 s of queue refuses 5,800 fast and recovers in 200 ÷ 160 = 1.25 s.

   </details>

4. <!-- q: open id="8eaca053" -->
   Why does the chat step count sockets differently in Flask than in the single-loop subjects, and what three budgets does 2,000 pairs stress here?

   <details><summary>Answer</summary>

   Each flask-sock connection holds a handler thread for its lifetime (a parked coroutine there, a parked thread here). 2,000 pairs = 4,000 sockets stress thread count (4,000 handler threads, on dedicated chat capacity, not the 16 API threads), open file descriptors (above default limits, so `ulimit -n` is part of the design), and message-path latency through the gateway relay.

   </details>

5. <!-- q: exact id="12702e06" answer="6.9" -->
   A leak loses 1 connection per 50,000 requests at 20 requests/s (10-connection pool, per worker). After about how many hours is the pool empty?

   <details><summary>Answer</summary>

   About 6.9 hours: 20 × 3,600 ÷ 50,000 = 1.44 lost per hour, and 10 ÷ 1.44 ≈ 6.9. A 10-minute test loses 0.24 of a connection and passes, which is why the soak exists.

   </details>

## Practice
<!-- bite: dce79fdb-1c7e-4346-b122-b3bfccb3b112 -->

1. Run the stepped stress test and record the measured cliff against both paper caps in `RESULTS.md`.
2. Run the spike with shedding on, then off (scratch config), and compare recovery times and error shapes.
3. Start the 8-hour soak overnight; in the morning, diff `tracemalloc` snapshots and the floor graphs before touching anything.

**Done when** the measured login cliff is written down next to the predicted caps; the spike passes with fast 503s and about 1 s recovery (and the queue-everything variant demonstrably fails); the soak ends flat on every watched graph or names its leak by allocation site; and the chat holds its socket capacity at p95 message latency under 1 s with API occupancy flat.

## Before moving on
<!-- bite: 1615fe87-6c15-4ac3-b382-01b514a3b2f6 -->

Mama Put now knows its numbers: where the cliff is, how a spike is survived by shedding, and what eight hours does to its floors. Load testing turned "should be fast enough" into measured capacities with names.

Numbers alone don't decide anything, though. The next two lessons turn them into promises: how reliable is *reliable enough*, how fast may the budget burn, and then they break things on purpose to check the promises hold.

**Next:** [[backend/frameworks/flask/08-production/081-slos-and-chaos-1|SLOs and Chaos 1: How Reliable Is Reliable Enough]]. Targets in customers' terms, error budgets, and burn-rate alerts.

## Related
<!-- bite: 607692b7-a751-460a-9a4e-da323dcebf18 -->

- [[backend/frameworks/flask/08-production/079-load-testing-1|Previous: Load Testing 1]]
- [[backend/frameworks/flask/08-production/078-profiling|Profiling]] — occupancy and GIL sharing, the signals read at the cliff
- [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]] — where spike shedding lives

## About this lesson
<!-- bite: c15d7171-e2c6-407c-bd94-ccaa00e0db68 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/080-load-testing-2|Load Testing 2]] in Flask-threaded idiom, and not run against the full stack. Adaptations pinned: paper capacity is stated as **min(thread cap, core cap)** for this deployment (16 threads ≈ 266 hashes/s by threads against ≈66/s by 4 cores at Authentication 1's ~60 ms, GIL honesty included), with the login-cliff queue arithmetic (4,800 waiting, 30 s newest wait at the worked 160/s example) and spike shedding (6,000 queued / 37.5 s recovery vs 5,800 fast 503s / 1.25 s, asserted in-diagram) carried in threaded shapes (lock-guarded gateway counters, `finally` decrements); the soak leak catalogue is threaded Python's (unbounded structures, unreturned pool connections, 1.44/h ⇒ ≈6.9 h). The chat step is taught Flask-honestly: each socket holds a handler **thread** and a file descriptor, so 2,000 pairs are thread/descriptor budget arithmetic on dedicated chat capacity with API occupancy watched flat, unlike the siblings' loop-lag criteria. Queue and spike arithmetic verified in scratch (pure formulas asserted in the diagram script); the stepped runs themselves are queued. No new routes: the pin stays **60**.
- **Level:** Advanced. Lesson 80, part 2 of 2 on load testing, in [[backend/frameworks/flask/index|Flask]]. Covers paper capacity as min(thread cap, core cap), the stepped login cliff and queue arithmetic, the breakpoint climb, spike shedding at the gateway and auth routes in threaded idiom, the 8-hour soak with leak evidence, and chat load as socket/thread/descriptor budgets.
