---
id: 3d22d3fa-7db7-4e53-85ce-c5af5c514af5
---

# Profiling: Where Lunchtime's Time Goes

**Profiling is measuring where a program actually spends its time (CPU profile) or holds its memory (heap snapshot), instead of guessing.**

## Before you start
<!-- bite: eb4ffbb4-8648-41d6-ab97-435b0e3baed3 -->

You should have metrics from [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]] and traces from [[backend/frameworks/flask/08-production/077-observability-3|Observability 3]], plus the threaded deployment arithmetic waiting in Production Config and Docker 1 (4 workers × 4 threads).

After this lesson you will be able to:

1. Tell blocking work from waiting work in a threaded WSGI server, and measure both (thread occupancy for the first, profiles for the second).
2. Profile CPU with stdlib `cProfile`, and know what `py-spy` adds when it is installed.
3. Hunt leaks with `tracemalloc` snapshots, watching the floor, not the peaks.

## What profiling is
<!-- bite: cf7ca9d6-2386-41cb-959e-6876c2b43435 -->

At 12:40 every day, the menu in one worker gets slow for three seconds at a time, three times a minute. The database is idle. So where does the time go, and why does one slow function make *some* customers wait and others not at all? **A CPU profile records what the interpreter was doing; a flame graph draws those samples so the widest box is the biggest consumer. A heap snapshot lists what objects exist and what is still referring to them.** Metrics tell you the server is slow. Profiling tells you which function.

This is a standalone lesson in the production part. It uses Observability 2's metrics as its starting signal.

## Where we stopped
<!-- bite: ebc5b329-4a17-4d31-99a2-ffe0e7fcb98f -->

The staff tablet refreshes the sales report every 20 seconds. Since last week, one worker's menu p95 shows three 2-second bumps a minute, at :00, :20 and :40, like clockwork. The other three workers look fine. Postgres shows nothing. Redis shows nothing.

That pattern, regular, in one process, recovering at once, is a program stopping to do something by itself **on its worker threads**. And here the Flask story needs its own telling, because it is not the siblings' story: there is no event loop to stall. A threaded WSGI server degrades by *occupancy*: a busy thread serves nobody, and pure-Python work additionally shares its worker's GIL with its process-mates. One slow function hurts the customers routed to its worker, and leaves the rest alone, which is both better than a stalled loop and easier to miss in fleet-wide averages.

## Think of it like this
<!-- bite: 5383f970-043f-4e45-a640-a20617ed96c7 -->

Mama Put's kitchen has four workers (processes), each with four hands (threads). Anyone's order goes to whichever hands are free.

Then one cook picks up a sack of rice to count, grain by grain, to write a report. For three seconds *her* hands do nothing else. Her three bench-mates share the counting table (the GIL), so they count slower too, but the other three benches answer orders at full speed. When she finishes, the orders her bench delayed ask at once.

**Where the picture stops working.** Mama's cooks could help each other across benches. Worker processes cannot: a request pinned to a busy worker process waits for *its* threads, and the gateway's least-busy routing is the only thing that spreads load away from the busy bench. Occupancy is per-process truth, averaged away in fleet graphs.

## Terms used in this lesson
<!-- bite: 0223e150-3604-47a2-9517-407151bcdebd -->

1. **Thread occupancy**: This is how many of a worker's threads are busy right now. In threaded Flask it replaces loop lag as the saturation signal.
2. **Blocking work**: This is work that holds a thread: computation, sync library calls, `time.sleep`. While it runs, that thread serves nobody else.
3. **Waiting work**: This is time spent expecting an answer (a database query, a provider call). It occupies a thread too, but it is not where CPU went, and profiles must read it differently.
4. **Flame graph**: This is a CPU profile drawn as stacked bars: width is time, height is call depth, so the widest box near the top is where time went.
5. **Heap snapshot**: This is a dump of what objects exist in memory and what refers to them, for finding leaks (things nothing will ever free).

## Step 1: measure the occupancy, not a loop that does not exist
<!-- bite: 0da8671a-a05a-49ab-87bf-e2fdb10f2818 -->

The first question isn't "which function?" It's "is this worker's thread pool saturated, shared, or idle?" Flask has no event loop, so the siblings' loop-lag probe has nothing to measure here, and copying it would measure your own scheduling noise. The honest Flask signals are three gauges from a tiny probe in the factory, honestly named:

```python
threads_in_use = metrics.gauge("worker_threads_in_use", "Request threads busy in this process")
pool_waiting = metrics.gauge("db_pool_waiting", "Threads waiting for a pool connection")
```

The measure hook from Observability 2 already sees every request in this process: increment `threads_in_use` on entry, decrement in the after hook's `finally`-equivalent path, and set `pool_waiting` from the pool's internals on a scrape. Read them **per worker process** (each gunicorn worker exports its own series; Prometheus' `instance` label keeps them apart). Mama Put's lunch graph then reads: one worker's in-use pinned at 4 (all its threads busy) for three seconds, three times a minute, while the fleet average stays boring under 1. Fleet averages are how a one-worker stall hides.

Add an alert beside Observability 3's, because a saturated worker is a cause that hurts every route that worker serves:

```yaml
- alert: WorkerThreadsSaturated
  expr: worker_threads_in_use >= 4
  for: 1m
  annotations:
    summary: "One worker has every thread busy for a minute. Take a CPU profile of that process."
```

## Seeing one minute of lunch, threaded
<!-- bite: f01a0cb5-8b9a-4400-a9ee-d024713b62d1 -->

What three runs of the report do in a four-worker, four-thread deployment.

![In threaded Flask the three second sales report three times a minute occupies one of sixteen worker threads for nine thread-seconds a minute, under one percent of fleet thread time, while its three process-mates share its worker GIL and slow somewhat, and the other three workers carry on untouched, unlike a single event loop where the same report stalls everything.](../../../images/fl11a-thread-stall.svg)

Do the arithmetic the picture asserts: 3 s × 3 runs = 9 thread-seconds a minute, out of 16 threads × 60 s = 960 thread-seconds, under 1%. If that were the whole story, nobody would notice. The bite is the *sharing*: the report's grouping is pure Python, so while it runs, its three process-mates in worker 1 take turns on the GIL and their requests inflate, while workers 2 to 4 (12 threads) answer at full speed and the gateway keeps sending some customers to the slow bench anyway. Small fleet numbers, one worker's bad minute.

And the cliff shape from Load Testing 2 applies with threads in place of the loop: occupancy is fine until the busy threads are *all* busy, then waiting starts (in the listen backlog and the pool), and grows by the excess every second overload lasts. Thread saturation, not loop lag, is this subject's saturation story, and Load Testing 2 measures it directly.

## Step 2: what blocks a thread, and what merely waits
<!-- bite: f16b2d53-f202-428a-962f-1f837392b25e -->

Not every slow thing burns CPU. This is worth getting straight before you go looking, and it generalises Authentication 1's argon2 lesson into the full pitfalls list for threaded Flask:

1. **Waiting occupies a thread but burns no CPU.** A psycopg query that takes 500 ms, an `httpx` call to Paystack, a Redis round trip: the thread waits, other threads in the process run (the GIL is released during I/O in the blocking calls themselves). Slow is not the same as blocking-the-interpreter, and a CPU profile will show the wait under the *call*, not under your function.
2. **Computing occupies a thread and contends for the GIL.** Loops over big lists, `json.dumps` of large payloads, sorting 30,000 rows in Python, regexes on long text: pure-Python bytecode runs one thread at a time per process however many threads you have. Four busy computing threads in one worker do not quadruple throughput; they take turns. That is why the report hurts its mates.
3. **GIL-releasing work parallelises.** argon2's C code, Pillow's encoders, compression, and I/O release the GIL, so threads genuinely overlap them. Authentication 1's hash cost is the standing example: each login's ~60 ms of C work runs beside other threads' Python. Threads help exactly the work that lets go.
4. **A lock held across slow work serialises everyone.** Calling Safely 2's breaker rule, generalised: never hold a lock across a database call, an HTTP call, or a sleep. Our own registries hold locks for arithmetic only (Security 1, Observability 2). A lock held across I/O turns parallel threads into a queue with extra steps.
5. **Sequential sync calls sum; overlapping needs a thread pool you own.** Two independent 200 ms and 300 ms calls in one handler take 500 ms sequentially. There is no `gather` here: overlapping them means submitting both to a `ThreadPoolExecutor` and joining, which pays only when the calls release the GIL. Around payments, know that a failed sibling does **not** cancel the other: both run to completion, and both results are yours to reconcile.
6. **A connection borrowed and not returned starves the pool.** Data with PostgreSQL 2's rule: borrow only through `with pool.connection()`, whose `finally` always returns the connection. A hand-rolled borrow-and-release that forgets the error path loses one connection per failure until the pool (10 per worker) empties, which is Load Testing 2's soak arithmetic in a trench coat.

## Step 2 continued: a CPU profile
<!-- bite: 0fc247b9-8ad6-4883-9faa-a5026dcc01cd -->

Now find the line. Locally, `cProfile` is built in and good enough to find a 3-second function. In Flask the honest way to profile a handler is through the test client in a script, because the file-as-program only builds the app object (Your First Flask Server's lesson):

```bash
uv run python scripts/profile_report.py
```

```python
# scripts/profile_report.py: profile the report handler exactly as customers reach it
import cProfile
import pstats

app = create_app(**fake_services())
client = app.test_client()

profiler = cProfile.Profile()
profiler.enable()
for _ in range(3):
    client.get("/admin/sales-report?days=30")
profiler.disable()
pstats.Stats(profiler).sort_stats("tottime").print_stats(12)
```

Read `tottime` (time in the function itself), not only cumulative: the wide `tottime` box is the grouping loop, the database fetch shows under its own name as *waiting*, and a `time.sleep` shows as sleep. A flame graph of the report handler reads the same way: grouping in Python dominates, a date-formatting call inside it is the widest box at the top, list filtering follows, JSON is small, and the database query is too small to see, because 40 ms of *waiting* barely registers as CPU. CPU profiles find work the interpreter does; waiting needs the occupancy gauges from Step 1.

`py-spy` attaches to a *running* process without restarting it (`py-spy record -o flame.svg --pid <pid>`), which is how you profile a gunicorn worker you can't restart. It is the standard tool for that job and it is **named, not installed, in this lesson's scratch**: say so in your own write-up too, rather than pasting a flame graph nobody produced. In a container it also needs permission to read the target process, which is a deployment decision, not a flag to flip at lunch.

## Step 3: the fix, do less work in Python
<!-- bite: 41d8cf56-711b-4424-8ec0-216e67069dec -->

Three ways to fix thread-holding code, in the order you should try them.

**1. Do less work, or put the work where it belongs.** Grouping and counting is what databases are built for. The whole report becomes one query, in this subject's sync psycopg idiom:

```sql
SELECT (o.paid_at AT TIME ZONE 'Africa/Lagos')::date AS day, d.name, sum(o.quantity)::int AS plates
  FROM orders o JOIN dishes d ON d.id = o.dish_id
 WHERE o.paid_at >= now() - make_interval(days => %s)
 GROUP BY 1, 2
 ORDER BY 1, 2
```

Postgres works out each Lagos day once per row, inside its own process, and sends back 30 days × about 40 dishes, about 1,200 small rows, instead of 30,000. Python only shapes them. And since the numbers for past days don't change, Caching with Redis 1's `get_or_load` caches the answer for 60 seconds, so three tablets refreshing every 20 seconds cost one query a minute.

**2. Move it out of the request.** Work that really is heavy Python (making a PDF statement, resizing a batch of photos) belongs in a background job (Background Jobs 1). The worker is a separate process: it can be busy without holding any request thread at all.

**3. Overlap only what releases.** For library calls that release the GIL or block on I/O (argon2, Pillow), a few threads genuinely help. For pure-Python CPU that must answer inside the request, the answers are less work (SQL) or another process, never more threads in the same worker.

The rule to remember: **no request should hold its thread's interpreter for more than about 10 ms of pure-Python work.** A profile is how you find the ones that do.

## Step 4: memory that never comes back
<!-- bite: 0e4edc08-bf81-4196-9cdd-027ef2a54c7c -->

Memory problems show up differently. Here is one that happened in a refactor. Real-time's kitchen stream subscribes each connection to a hub listener set, and unsubscribes when the tablet goes away:

```python
def stream_events(hub, queue):
    unsubscribe = hub.subscribe(queue.put_nowait)
    try:
        yield from queue_events(queue)   # each event as it arrives
    finally:
        unsubscribe()                    # a refactor dropped this line
```

Without the `finally`, every closed connection leaves its queue (and everything queued in it) referenced by the hub's listener set forever. Nothing ever lets go of them, and the garbage collector cannot free what is still referred to. In Python the same shape wears other clothes: an unbounded `dict` cache (our local caches are capped and TTL'd for this reason), listener lists nobody prunes, `functools.lru_cache` without `maxsize` on an unbounded key space, a span ring without `maxlen` (Observability 3 already capped its own for exactly this reason).

## Seeing a leak
<!-- bite: 974a10c1-07e1-49ed-9b07-05cad4fafdd5 -->

Two APIs over eight hours: one healthy, one losing about 50 KB every time a kitchen tablet reconnects.

![Used heap over eight hours: a healthy process saws between ninety and one hundred thirty megabytes as garbage is collected and always comes back down, while three hundred kitchen reconnects an hour each leaking about fifty kilobytes raise the floor by fifteen megabytes an hour, one hundred twenty megabytes in eight hours, and a five hundred twelve megabyte container dies about thirty four hours after starting, so watch the floor and not the peaks.](../../../images/fl11a-heap-floor.svg)

A healthy heap is a saw: it climbs as requests make objects, and drops when the garbage collector runs. **Don't watch the peaks. Watch the floor.** If the lowest point keeps rising hour after hour, something is holding on.

## Step 5: finding what's holding on
<!-- bite: 409f26c2-10e8-4caf-bc9a-80d2903b4f20 -->

To find *what* is leaking, compare snapshots. Python's built-in tool is `tracemalloc`, available in every environment with no install:

```python
import tracemalloc

tracemalloc.start()
before = tracemalloc.take_snapshot()
# ...an hour of traffic (or the reconnect drill)...
after = tracemalloc.take_snapshot()
for stat in after.compare_to(before, "lineno")[:10]:
    print(stat)          # where the growth lives, by allocation site
```

1. Take a snapshot after start-up, another after traffic, a third later. `compare_to(..., "lineno")` ranks allocation sites by growth.
2. The leak is the site that grows in step with traffic: here, the subscribe call inside the stream handler, one queue per dead connection. Verified in scratch while writing: three hundred broken subscriptions show as the top growth site, exactly the line that lost its `finally`.
3. Read the retainer story the same way: what still references these objects? The hub's listener set. That's the line that lost its `finally`.

Two warnings about snapshots. Taking one **pauses the process** (longer as memory grows), and needs spare memory. Take them on one worker, at a quiet time, never in a loop. And a snapshot contains everything in memory, including customers' data and secrets, so treat the file like a database dump: never attach it to a ticket or commit it.

## The Python in this lesson
<!-- bite: 0025b92a-0c47-43b8-b133-4c1864785732 -->

1. **`cProfile` through the test client**: profiling the handler as customers reach it, in a script, because running the app file as a program only builds the object. `tottime` separates computing from waiting; cumulative time alone blames the caller for its children's waits.
2. **Thread occupancy gauges, per process**: the threaded server's honest saturation signal, replacing any loop-lag copy. Prometheus' `instance` label (serialised per gunicorn worker by the scrape) keeps one worker's bad minute from averaging away.
3. **The GIL as a sharing rule**: pure-Python threads in one process take turns; GIL-releasing calls (argon2, Pillow, I/O) overlap. `ThreadPoolExecutor` buys parallelism only for the second kind.
4. **`with pool.connection()`, always**: the context manager's `finally` returns the connection on every path. Hand-rolled borrow/release is how pools empty one failure at a time.
5. **`tracemalloc.compare_to(before, "lineno")`**: allocation-site diffing, growth ranked by where it was allocated, the first thing to open when the floor climbs. Stdlib, no install, in every scratch run this lesson describes.

## Your project so far
<!-- bite: d8f060ca-4ec1-456f-9079-1fa2c9370c6d -->

```text
mama-put/
└── api (and each app)/
    ├── app/shared/
    │   ├── occupancy.py     ← NEW: threads-in-use + pool-waiting gauges (per worker process)
    │   └── profiling.py     ← NEW: profile_report script shape (test-client cProfile)
    ├── scripts/profile_report.py  ← NEW: profiles the report handler as customers reach it
    └── app/kitchen/stream.py ← finally-unsubscribe restored; listener count is a gauge
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 9e831e5b-a8ae-42b1-9d10-91bc8276fa18 -->

1. **Fleet averages hiding one worker.** A saturated worker is invisible in a four-worker mean. Alert and graph per `instance`.
2. **Copying loop-lag thinking onto threads.** There is no loop to stall; there are threads to occupy and a GIL to share. Measure occupancy.
3. **Reading cumulative time as blame.** Waiting hides under callers. `tottime` first, cumulative second.
4. **More threads for pure Python.** Inside one process they take turns on the GIL. Less work, or another process.
5. **Locks held across I/O.** Serialises independent threads into a queue. Arithmetic only, under locks.
6. **Watching heap peaks.** Leaks live in the floor. `min_over_time` or it didn't happen.

## Check your understanding
<!-- bite: d233faf0-2160-45f5-a11b-a263b1c939c7 -->

Try each one before you open the answer.

1. <!-- q: exact id="ec49912c" answer="9" -->
   The report holds one thread for 3 s, three times a minute. How many thread-seconds a minute is that, out of a 4-worker × 4-thread fleet?

   <details><summary>Answer</summary>

   9 thread-seconds a minute (3 × 3), out of 16 × 60 = 960, under 1% of fleet thread-time. The damage is local: its GIL-mates in the same worker slow while it runs, which is why per-worker graphs matter more than the fleet mean.

   </details>

2. <!-- q: open id="904a1a68" -->
   A handler does `time.sleep(0.5)` "just while debugging". In threaded Flask, what happens to every other request during that half second, and how does that differ from the single-loop subjects?

   <details><summary>Answer</summary>

   The sleeping thread serves nobody for 500 ms, but the other 3 threads in its worker (and 12 in the fleet) keep answering, slowed only if they need the GIL the sleeper has released by sleeping. On one event loop the same sleep stalls *every* request in the process. Threaded degradation is occupancy; loop degradation is total.

   </details>

3. <!-- q: mcq id="a2c6057b" -->
   Four threads in one worker each run pure-Python grouping over 30,000 rows. What does adding threads buy?

   - [x] Almost nothing: pure-Python bytecode takes turns on the one GIL per process, so the four share one interpreter's worth of CPU
   - [ ] Four times the throughput, one core per thread
   - [ ] Nothing at all, threads are disabled in Flask
   - [ ] Double throughput, capped by the pool

   <details><summary>Answer</summary>

   The GIL serialises pure-Python execution within a process. Threads parallelise only GIL-releasing work (argon2, Pillow, I/O). For pure-Python CPU the levers are less work (SQL) or more processes.

   </details>

4. <!-- q: open id="34e4e1a6" -->
   Your `cProfile` output shows the report handler's cumulative time dominated by one database call. Why might that be *waiting*, and which sort order tells you?

   <details><summary>Answer</summary>

   Cumulative time includes everything the handler waited on. Sort by `tottime` (time in the function itself): the grouping loop shows a wide own-time box if computing is the cost, while a waiting call shows its time under the callee. CPU profiles find interpreter work; waits need the occupancy gauges.

   </details>

5. <!-- q: exact id="28bb3d4d" answer="120" -->
   300 reconnects/hour leak 50 KB each. How many MB does the heap floor rise in 8 hours? (300 × 50 KB = 15 MB/h.)

   <details><summary>Answer</summary>

   120 MB (15 × 8). Invisible in a 10-minute test, fatal in a 512 MB container after about 34 hours (512 ÷ 15). Daily deploys can hide it for months, which is why soaks exist (Load Testing 2).

   </details>

## Practice
<!-- bite: cd103e41-827c-4766-bc56-4ead909f60ca -->

1. Add the occupancy gauges + alert, run the report-refresh drill, and watch one worker's in-use pin at its thread count on the minute marks.
2. Profile the report handler with the test-client `cProfile` script and confirm the grouping box dominates `tottime`, then apply the SQL fix and re-profile.
3. Introduce the leak drill: remove the unsubscribe in a scratch copy, reconnect tablets 300 times, and diff `tracemalloc` snapshots.

**Done when** the saturation alert fires only during the drill and only for the drilled worker; the profile names the grouping function (not the database); the SQL version's profile is flat; and the snapshot diff points at the subscribe site, fixed by restoring the `finally`.

## Before moving on
<!-- bite: 344aec48-c122-4c92-9d76-d0666410561e -->

You can now measure a worker saturating, name the function occupying its threads, and separate the work that contends for the GIL from the work that merely waits, plus the catalogue of threaded pitfalls that create both.

One question remains unanswered by profiles: how much traffic can the whole system actually take before threads, pools and queues become the story? Eyeballing peaks won't say. Load tests will.

**Next:** [[backend/frameworks/flask/08-production/079-load-testing-1|Load Testing 1: k6 and the Lunch Rush]]. A smoke test and a realistic lunch rush, with pass and fail written down first.

## Related
<!-- bite: 24afcaac-8157-4beb-be21-a7a454dac319 -->

- [[backend/frameworks/flask/08-production/077-observability-3|Previous: Observability 3]]
- [[backend/frameworks/flask/04-who-can-do-what/025-authentication-1|Authentication 1]] — argon2's GIL-releasing cost, the pattern Step 2 generalises
- [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — worker processes for CPU work that must not hold request threads

## About this lesson
<!-- bite: d008b891-a129-4dbe-9db8-29d3869cb714 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Profiling and the Event Loop]] in Flask-threaded idiom, and not run as a whole. Adaptations pinned: the siblings' event-loop-lag story does **not** transfer (there is no loop); saturation is taught as per-worker **thread occupancy** plus GIL sharing among process-mates, with the report's fleet cost recomputed as 9 thread-seconds a minute out of 960, under 1%, the damage being local to its worker. Profiling is stdlib `cProfile` driven through `app.test_client()` in a script (the app file as a program only builds the object), with `py-spy` named for live attach and explicitly not installed here; leaks are found with `tracemalloc` snapshot diffs watching the heap floor (15 MB/h, 120 MB in 8 h, asserted in-diagram). Verified in scratch while writing: `cProfile` naming the grouping function over synthetic 30,000-row data, a `tracemalloc` diff whose top growth site is the subscribe line after 300 broken subscriptions, and a threaded dev server answering ordinary requests during one thread's CPU burn. No new routes: the pin stays **60**. Live risks queued: occupancy-gauge wiring under gunicorn's per-worker scrapes, `py-spy` permissions inside containers, snapshot pause times at production heap sizes, and GIL-contention magnitudes on the deployment hardware.
- **Level:** Advanced. Lesson 78 on profiling, in [[backend/frameworks/flask/index|Flask]]. Covers thread occupancy and GIL sharing as the threaded saturation signals (loop-lag explicitly not transferred), the threaded pitfalls catalogue (blocking vs waiting, locks across I/O, sequential sync calls, pool borrowing), CPU profiles via `cProfile` through the test client with `py-spy` named, moving work to SQL/cache/worker, and heap-floor leak hunting with `tracemalloc`.
