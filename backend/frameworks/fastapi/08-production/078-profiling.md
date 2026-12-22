---
id: 08213e06-6d17-4513-8dac-938bd1ea7aef
---

# Profiling: Where Lunchtime's Time Goes

**Profiling is measuring where a program actually spends its time (CPU profile) or holds its memory (heap snapshot), instead of guessing.**

## Before you start
<!-- bite: cc6cbcac-68c6-410d-8bb8-4f3dfb0c6c7a -->

You should have metrics from [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]] (including its process collectors) and traces from [[backend/frameworks/fastapi/08-production/077-observability-3|Observability 3]].

After this lesson you will be able to:

1. Measure event-loop lag and recognise the signature of code blocking the loop — the single-threaded Python cliff: one blocked loop stalls every awaiter at once.
2. Tell blocking work from waiting work, and know the escape hatches (`asyncio.to_thread` for library calls, a worker process for CPU work).
3. Profile CPU with `cProfile`/`py-spy` flames, and hunt leaks with `tracemalloc` snapshots — watching the floor, not the peaks.

## What profiling is
<!-- bite: 4d596154-58f9-468a-813e-dda0e30c9dc2 -->

At 12:40 every day, the menu takes 2 seconds to answer — for three seconds at a time, three times a minute. The database is idle. So where does the time go, and why does one slow function make *every* customer wait? **A CPU profile samples what the interpreter is doing many times a second; a flame graph draws those samples so the widest box is the biggest consumer. A heap snapshot lists what objects exist and what is still referring to them.** Metrics tell you the server is slow. Profiling tells you which line.

This is a standalone lesson in the production part. It uses Observability 2's metrics as its starting signal and ends with the general async pitfalls that cause most of what it finds.

## Where we stopped
<!-- bite: 88a641eb-45a3-44e9-909c-204baaa79825 -->

The staff tablet refreshes the sales report every 20 seconds. Since last week, the menu's p95 graph shows three 2-second spikes a minute, at :00, :20 and :40, like clockwork. Requests don't get slower gradually; they stall in steps, then recover. Postgres shows nothing. Redis shows nothing.

That pattern — regular, rectangular, everything-at-once — is a program stopping to do something by itself. In Python that something runs on the one event loop thread, and while it runs, *nothing else in the process moves*: no other request, no timer, no heartbeat. This is sharper than in threaded runtimes: there is no second thread to absorb the stall. One blocked loop is every customer's stall.

## Think of it like this
<!-- bite: 0637190f-0399-415d-acbf-d7fcaee4aec2 -->

Mama is one person at the counter (one event loop, one thread). Ada's order, Bayo's payment, the kitchen tablet's refresh — she handles them one at a time, but each takes only a moment, so nobody waits long.

Then she picks up a sack of rice to count, grain by grain, to write a report. For three seconds she does nothing else. The queue doesn't get rude; it just stands there. When she finishes, everyone she skipped asks at once.

**Where the picture stops working.** Mama could count rice *between* customers. The loop can't pause a running function to serve a request — Python code runs to completion unless it `await`s. `await` is putting the sack down. CPU work that never puts anything down is the whole subject of this lesson.

## Terms used in this lesson
<!-- bite: 115ce7b1-0874-4e29-9fee-f6cf236c96c2 -->

1. **Event loop lag**: This is how late the loop is running its scheduled callbacks. Healthy is low milliseconds; a blocked loop shows up as lag spikes.
2. **Blocking work**: This is code that runs without awaiting — computation, sync library calls, `time.sleep` — during which the loop cannot switch to anything else.
3. **Flame graph**: This is a CPU profile drawn as stacked bars: width is time, height is call depth, so the widest box near the top is where time went.
4. **Heap snapshot**: This is a dump of what objects exist in memory and what refers to them, for finding leaks (things nothing will ever free).
5. **Loop lag probe**: A tiny coroutine that sleeps a known interval and measures how late it woke — the poor-man's lag meter when no collector provides one.

## Step 1: measure the delay
<!-- bite: 89ce2e2d-b482-46c5-883d-ca59707161a8 -->

The first question isn't "which function?" It's "is the loop blocked at all?" Python makes this measurable two ways. The process collector in Observability 2 gives memory/CPU; for lag, run a probe task beside the app — it costs nothing and is honest about what it measures:

```python
import asyncio
import time

lag_seconds = Gauge("loop_lag_seconds", "How late the event loop's probe woke, in seconds")


async def loop_lag_probe(stop: asyncio.Event) -> None:
    while not stop.is_set():
        await asyncio.sleep(0.1)
        started = time.perf_counter()
        await asyncio.sleep(0)                     # yield once; if the loop was busy, this wake is late
        lag_seconds.set(max(0.0, time.perf_counter() - started - 0.1))
```

Ask Prometheus for the lag over the lunch hour. A healthy API stays in the low milliseconds. Mama Put's graph sits near 0.002 s, then jumps to about 3 s three times a minute, every minute, since last week. That pattern, a regular spike, says: **something runs on a timer and blocks the loop**. The staff tablet refreshes every 20 seconds.

Add an alert next to Observability 3's, because a blocked loop is a cause that hurts every route at once:

```yaml
- alert: EventLoopBlocked
  expr: loop_lag_seconds > 0.1
  for: 5m
  annotations:
    summary: "API event loop is more than 100 ms late. Every request waits. Take a CPU profile."
```

## Seeing one minute of lunch
<!-- bite: b75f0c48-525a-4f0d-ab55-5bb8bf045fe8 -->

What three runs of the report do to everyone else's menu requests.

![One minute of menu requests at 50 a second while the sales report runs three times, 3 s each: 450 of 3,000 requests arrive during a run and wait for the rest of it (3 runs x 3 s x 50/s); the median stays 2 ms, the p95 becomes 2 s and the p99 2.8 s; one run a minute (150 of 3,000 = 5%) lets the p95 just escape while the p99 shows it; in Python one blocked loop stalls every awaiter on the single event loop](../../../images/fa-loop-block.svg)

Look at what the picture says about averages and medians. **Half the customers were fine.** The median is still 2 ms. But 450 of the 3,000 requests in that minute (15%) arrived while the report was running, and each one waited for the rest of the run. That's enough to make the p95 2 seconds.

And if the report ran only once a minute, 150 of 3,000 would wait: exactly 5%, so the p95 would just escape and only the p99 would show it. A problem can hide under one percentile and appear in the next.

## Step 2: what blocks, and what doesn't — the pitfalls catalogue
<!-- bite: d7f12cc3-8e12-4c72-8fd5-5aff42ebb2a3 -->

Not every slow thing blocks the loop. This is worth getting straight before you go looking — and it generalises the argon2 lesson from Authentication 1 into the full pitfalls list for async Python:

1. **Waiting doesn't block.** `await pool.fetch(...)` while Postgres works for 500 ms costs the loop nothing: asyncpg sends the query and the loop serves other requests until the answer comes. Same for redis-py, `httpx`, gRPC.
2. **Computing blocks.** Loops over big lists, `json.dumps` of large payloads, sorting 30,000 rows to count them, regexes on long text, cryptography on big buffers — anything that runs Python bytecode without an `await` in between stops the world for its duration.
3. **Synchronous library calls block.** A sync database driver, a sync HTTP client, `open().read()` on a slow filesystem, `time.sleep()` (the curse of the debugging session), PIL image work inline (Background Jobs 1 moved thumbnails to a worker for exactly this). The fix that batch 5 already taught for argon2: `await asyncio.to_thread(fn, ...)` — the call runs in the default executor's thread pool, the loop stays free. CPU-bound *and* long, though, belongs in a process (Step 4), not a thread.
4. **A lock held across an `await` serialises — or deadlocks.** `async with lock:` around code that awaits something which needs the same lock from another task is a self-deadlock that looks like a hang. Even benign lock-across-await turns parallel work sequential: two tasks that could overlap now queue. Keep critical sections await-free (the breaker lesson's rule, generalised).
5. **Sequential awaits that could overlap.** Two independent calls awaited one after another take t1 + t2; `asyncio.gather` takes max(t1, t2). At lunchtime arithmetic that is the difference between two round trips and one wait. (`asyncio.gather` also propagates the first exception and cancels the rest — know that before using it around payments.)
6. **Cancellation mid-transaction.** `asyncio.wait_for` (and client disconnects) cancel coroutines at their next `await`. Inside `async with conn.transaction():`, cancellation raises `CancelledError` at the await point and the transaction rolls back — safe *if* the code treats `CancelledError` as fatal-to-the-operation and never swallows it with a bare `except Exception` + retry. A swallowed cancellation that then *commits* is how half-applied work happens.
7. **Unreferenced background tasks vanish.** `asyncio.create_task(...)` keeps only a weak reference inside the loop; if nothing else references the task object, CPython can garbage-collect it mid-run — the task silently stops, no error, no warning (newer Pythons warn in debug mode, which is why the warning exists). The flush loop, relay and saga runners all keep their task handles in the lifespan state for this reason: **store every task you create, or the loop owns its grave.**
8. **CPU-bound Python does not scale with threads.** The GIL means `to_thread` helps only for work that releases it (argon2's C code, I/O, PIL's encoders). Pure-Python computation in threads takes turns. When the profile says Python bytecode is the cost, the answers are: less work (SQL), another process (worker), or `ProcessPoolExecutor`. Async is for waiting; it was never for computing.

## Step 2 (continued): a CPU profile
<!-- bite: f1444674-638b-48e2-815b-28382c0ec1f5 -->

Now find the line. **Locally**, `cProfile` is built in and good enough to find a 3-second function:

```bash
uv run python -m cProfile -s cumulative -o /tmp/prof.out -m app.main   # or run under py-spy for a live attach
```

`py-spy` (install it as a dev tool) attaches to a *running* process without restarting it — `py-spy record -o flame.svg --pid <pid>` — which is how you profile a server you can't restart. In production, add a profile route to the internal metrics app (Observability 2's port 9464, never published) that runs `cProfile` around a handler call on demand for a few seconds, one at a time. Profiling costs a little CPU while it runs, so it's on demand, never always on.

A flame graph of the report handler reads: 100% handler; grouping in Python 92%; a date-formatting call inside it 70%, the widest box at the top; list filtering 20%; JSON 5%; the database query too small to see (40 ms of *waiting* barely registers — CPU profiles only find work the loop itself does).

## Step 3: the fix — don't do it on the loop
<!-- bite: e47a8d67-46f2-4b13-8ee0-855b266af4c9 -->

Three ways to fix blocking code, in the order you should try them.

**1. Do less work, or put the work where it belongs.** Grouping and counting is what databases are built for. The whole report becomes one query:

```sql
SELECT (o.paid_at AT TIME ZONE 'Africa/Lagos')::date AS day, d.name, sum(o.quantity)::int AS plates
FROM orders o JOIN dishes d ON d.id = o.dish_id
WHERE o.paid_at >= now() - make_interval(days => $1)
GROUP BY 1, 2
ORDER BY 1, 2
```

Postgres works out each Lagos day once per row, inside its own process, and sends back 30 days × about 40 dishes = about 1,200 small rows instead of 30,000. Python only shapes them. And since the numbers for past days don't change, Caching with Redis 1's `get_or_load` caches the answer for 60 seconds, so three tablets refreshing every 20 seconds cost one query a minute.

**2. Move it out of the request.** Work that really is heavy Python (making a PDF statement, resizing a batch of photos) belongs in a background job (Background Jobs 1). The worker is a separate process with its own loop, so it can be busy without making customers wait.

**3. Run it in a thread or a process.** `asyncio.to_thread` for library calls that release the GIL or block on I/O (argon2, PIL); a `ProcessPoolExecutor` for pure-Python CPU that must answer within the request. Mama Put needs the first two; the third is for when the profile proves it.

The rule to remember: **no request should keep the loop busy for more than about 10 ms.** A profile is how you find the ones that do.

## Step 4: memory that never comes back
<!-- bite: 9125d8d5-d8d7-479e-934c-011ec50a1278 -->

Memory problems show up differently. Here's one that happened in a refactor. Real-time Updates 2's kitchen stream subscribes each connection to a hub listener set, and unsubscribes when the tablet goes away:

```python
unsubscribe = hub.subscribe(queue.put_nowait)
try:
    pass    # yield each event as it arrives
finally:
    unsubscribe()          # a refactor dropped this line
```

Without the `finally`, every closed connection leaves its queue (and everything queued in it) referenced by the hub's listener set forever. Nothing ever lets go of them. The garbage collector can't free what is still referred to. In Python the same shape wears other clothes: an unbounded `dict` cache (Splitting Out 4's local caches are capped for this reason), tasks appended to a list nobody prunes, `functools.lru_cache` without `maxsize` on an unbounded key space.

## Seeing a leak
<!-- bite: 41563e5e-65fd-429c-beeb-bb5b9bef5957 -->

Two APIs over eight hours: one healthy, one losing about 50 KB every time a kitchen tablet reconnects.

![Used heap over 8 hours: a healthy API saws between 90 and 130 MB as garbage is collected and always comes back down; with 300 kitchen reconnects an hour each leaking about 50 KB, the floor climbs 300 x 50 KB = 15 MB an hour, 15 x 8 = 120 MB in 8 hours, and a 512 MB container dies about 34 hours after starting (512 / 15); watch the floor (min over time), not the peaks](../../../images/fa-heap-leak.svg)

A healthy heap is a saw: it climbs as requests make objects, and drops when the garbage collector runs. **Don't watch the peaks. Watch the floor.** If the lowest point keeps rising hour after hour, something is holding on.

## Step 5: finding what's holding on
<!-- bite: 6b63f6d8-cb59-4dc0-b5ee-05a71e87ff7a -->

To find *what* is leaking, compare snapshots. Python's built-in tool is `tracemalloc`:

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
2. The leak is the site that grows in step with traffic: here, the subscribe call inside the stream handler, one queue per dead connection.
3. Read the retainer story the same way: what still references these objects? The hub's listener set. That's the line that lost its `finally`.

Two warnings about snapshots. Writing one **pauses the process** (longer as memory grows), and needs spare memory. Take them on one copy, at a quiet time, never in a loop. And a snapshot contains everything in memory, including customers' data and secrets, so treat the file like a database dump: never attach it to a ticket or commit it.

## The Python in this lesson
<!-- bite: bd9b4b6c-f94c-418f-af00-a8d6c46fcdd7 -->

1. **A lag probe coroutine**: `await asyncio.sleep(0)` after a timed sleep measures how late the loop woke — the honest, dependency-free lag signal (the probe's own wake-up is delayed by exactly the blocking work you're hunting).
2. **`asyncio.to_thread(fn, ...)`**: Runs a blocking callable in the executor and awaits it without occupying the loop. Right for argon2/PIL-style GIL-releasing work; wrong for pure Python (GIL) at scale.
3. **`asyncio.gather(a, b)`**: Overlaps independent awaits (max, not sum, of their times) — but the first exception cancels the siblings, which the payments path must not do blindly.
4. **Task references kept by the owner**: `create_task` returns a handle the loop only weakly references; storing it (lifespan state, a set with `add_done_callback(discard)`) is what keeps background loops alive. Unreferenced tasks can be garbage-collected mid-run.
5. **`tracemalloc.compare_to(before, "lineno")`**: Allocation-site diffing — growth ranked by where it was allocated, the first thing to open when the floor climbs.

## Your project so far
<!-- bite: fc993d42-5050-43e1-99ce-10fc49b5c076 -->

```text
mama-put/
└── api (and each app)/
    ├── app/shared/
    │   ├── lagprobe.py     ← NEW: loop-lag probe task + gauge (started in lifespan)
    │   └── profiling.py    ← NEW: on-demand cProfile route on the internal metrics app
    └── app/kitchen/stream.py ← finally-unsubscribe restored; listener count is a gauge
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a8e3ea72-973b-49f0-b59a-3c82cc6264ee -->

1. **Sync calls in async handlers.** Sync drivers, `time.sleep`, inline image work — each blocks every other request for its full duration. `to_thread` or a worker, never inline.
2. **Locks held across awaits.** Serialises independent work or self-deadlocks. Critical sections stay await-free.
3. **Sequential independent awaits.** `gather` what can overlap; know its cancel-siblings semantics before wrapping payments.
4. **Swallowing `CancelledError`.** A bare `except Exception` that retries after cancellation can commit half-applied work. Cancellation is fatal to the operation, always.
5. **Fire-and-forget tasks.** An unreferenced `create_task` can be garbage-collected silently. Keep the handle.
6. **Watching heap peaks.** Leaks live in the floor. `min_over_time` or it didn't happen.

## Check your understanding
<!-- bite: e6400362-7c59-4ec9-8800-0e045c1f7b16 -->

Try each one before you open the answer.

1. <!-- q: exact id="34559775" answer="450" -->
   Menu requests arrive at 50/s. A report blocks the loop for 3 s, three times in the minute. How many requests arrive during a block and wait?

   <details><summary>Answer</summary>

   450 (3 runs × 3 s × 50/s = 450 of 3,000 = 15%). The median stays 2 ms because half the minute is unblocked, but the p95 becomes ~2 s — which is why percentiles, not averages, carry this story.

   </details>

2. <!-- q: open id="65e0e402" -->
   A handler does `time.sleep(0.5)` "just while debugging". What happens to every other request during that half second, and what's the async-native way to wait half a second?

   <details><summary>Answer</summary>

   Everything: `time.sleep` blocks the loop thread, so no other coroutine runs — requests, timers, heartbeats all stall for the full 500 ms. The native wait is `await asyncio.sleep(0.5)`, which suspends the coroutine and frees the loop.

   </details>

3. <!-- q: mcq id="68ac5609" -->
   Two independent gRPC calls take 200 ms and 300 ms. Awaited sequentially vs `asyncio.gather`: how long does the handler wait?

   - [x] Sequential: 500 ms. `gather`: about 300 ms (the slower of the two)
   - [ ] Both: 500 ms
   - [ ] Sequential: 300 ms. `gather`: 500 ms
   - [ ] `gather` waits in parallel threads, so both numbers double

   <details><summary>Answer</summary>

   Sequential is the sum (200 + 300 = 500); `gather` overlaps them on one loop, so the wait is the max (300). Caveat: the first exception cancels the sibling — never wrap a payment in the two calls blindly.

   </details>

4. <!-- q: open id="d9b1587c" -->
   Months later, a handler's `asyncio.create_task(flush_loop())` result is discarded. The flush loop sometimes just... stops, with no error. Explain, using CPython's actual behaviour.

   <details><summary>Answer</summary>

   The loop holds only a *weak* reference to tasks. Once the creating frame drops the handle and nothing else references it, the garbage collector can collect the task mid-run — it is cancelled silently (debug mode warns; production doesn't). Store the handle (lifespan state, or a set pruned via `add_done_callback`), and the loop can't collect what you own.

   </details>

5. <!-- q: exact id="08ca3856" answer="120" -->
   300 reconnects/hour leak 50 KB each. How many MB does the heap floor rise in 8 hours? (300 × 50 KB = 15 MB/h.)

   <details><summary>Answer</summary>

   120 MB (15 × 8). Invisible in a 10-minute test, fatal in a 512 MB container after ~34 hours (512 ÷ 15) — daily deploys can hide it for months, which is why soaks exist (Load Testing 2).

   </details>

## Practice
<!-- bite: 335aad86-f193-49e1-87e6-315b16055805 -->

1. Add the lag probe + alert, run the report-refresh drill, and watch the lag gauge spike on the minute marks.
2. Profile the report handler with `cProfile` (or `py-spy record` against the running app) and confirm the flame's widest box, then apply the SQL fix and re-profile.
3. Introduce the leak drill: remove the unsubscribe in a scratch copy, reconnect tablets 300 times, and diff `tracemalloc` snapshots.

**Done when** the lag alert fires only during the drill; the profile names the grouping function (not the database); the SQL version's profile is flat; and the snapshot diff points at the subscribe site, fixed by restoring the `finally`.

## Before moving on
<!-- bite: 770d059b-5795-4b3e-9e49-db43bd04159e -->

You can now measure the loop stalling, name the function causing it, and distinguish the work that blocks from the work that merely waits — plus the catalogue of async pitfalls that create both.

One question remains unanswered by profiles: how much traffic can the whole system actually take before lag, pools and queues become the story? Eyeballing peaks won't say. Load tests will.

**Next:** [[backend/frameworks/fastapi/08-production/079-load-testing-1|Load Testing 1: k6 and the Lunch Rush]]. A smoke test and a realistic lunch rush, with pass and fail written down first.

## Related
<!-- bite: 99ee9b16-7c1d-49e3-88ae-fcab13146d19 -->

- [[backend/frameworks/fastapi/08-production/077-observability-3|Previous: Observability 3]]
- [[backend/frameworks/fastapi/04-who-can-do-what/025-authentication-1|Authentication 1]] — argon2 via `to_thread`, the pattern Step 2 generalises
- [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — worker processes for CPU work that must not touch the loop

## About this lesson
<!-- bite: 6d95cee8-88a4-4420-9730-904793bff250 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Profiling and the Event Loop]] in FastAPI/asyncio idiom, and not run. Adaptations pinned: the loop-stall story is taught in Python's sharper shape (**one blocked loop stalls every awaiter** — there is no second thread to absorb it); lag is measured by a dependency-free probe coroutine (timed sleep + `sleep(0)` wake-up lateness as a gauge, alerting like the Express event-loop-lag metric); the pitfalls catalogue generalises batch 5's argon2 lesson (sync calls, `time.sleep`, locks across awaits, sequential-vs-`gather` awaits with cancel-siblings semantics, cancellation inside transactions, unreferenced `create_task` handles being garbage-collected mid-run — stated as CPython's real weak-reference behaviour, and CPU-bound work belonging in processes not threads); profiling is `cProfile`/`py-spy` behind the internal metrics app; leaks are found with `tracemalloc` snapshot diffs watching the heap floor (15 MB/h ⇒ 120 MB/8 h arithmetic asserted in-diagram). Marked-wait numbers (450/3,000 waiting, p95 2 s, 120 MB floor) are imported from the shared Express model. Live-check risks: probe overhead and false positives under load, `py-spy` sampling permissions in the container, `tracemalloc` snapshot pause times, and `create_task` GC behaviour varying by Python version/debug mode.
- **Level:** Advanced. Lesson 78 on profiling, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers measuring event-loop lag and the blocked-loop signature, the async pitfalls catalogue (blocking sync work, locks across awaits, gather vs sequential awaits, cancellation safety, unreferenced task GC, CPU-bound work in processes), CPU profiles and flame graphs, moving work off the loop (SQL, worker, `to_thread`), and heap-floor leak hunting with `tracemalloc`.
