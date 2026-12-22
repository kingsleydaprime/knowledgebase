---
id: 740bfe4c-7899-4c4e-b9b8-6ce3988d8c74
---

# Profiling and the Event Loop: Where Lunchtime's Time Goes

**Profiling means measuring a running program from inside, to see where its time and memory actually go.**

## Before you start
<!-- bite: 453f4c80-1189-42c2-93ce-0eea2e165b42 -->

You should have metrics and Prometheus from [[backend/frameworks/express/08-production/076-observability-2|Observability 2]], traces and alerts from [[backend/frameworks/express/08-production/077-observability-3|Observability 3]], and the cache-aside helper from [[backend/frameworks/express/05-what-real-products-need/044-caching-1|Caching 1]].

The ideas are taught in the core's [[backend/14-production-engineering/06-profiling/index|Profiling]] and [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Explain why one busy request in Node makes every other request wait.
2. Measure event loop delay, and alert on it.
3. Take a CPU profile of the running API, and read a flame graph to find the slow function.
4. Find a memory leak by watching the heap and comparing heap snapshots.

## What profiling is
<!-- bite: cae437f2-77b5-497a-a770-9f4a24ca2041 -->

At 12:41 the "slow" alert from Observability 3 fires: the p95 is over a second. But it's slow for every route, even `GET /v2/menu`, which only reads the cache. The traces show the menu handler taking 2 ms, and the request taking 2 seconds. Where did the other 1,998 ms go, and why is one route making every route slow? **A CPU profiler looks at which function is running about a thousand times a second, so the functions that use the most time show up the most. A heap snapshot lists every object in memory and what is holding on to it.** Metrics and traces say *that* something is slow, and in which request. A profile says *which line*.

Node runs your JavaScript on **one thread**, the event loop. While one request's code is running, no other request's code can run. So in Node, a slow function isn't only slow for its own request: everyone waits behind it.

## Where we stopped
<!-- bite: 85013c2d-3855-4b35-8bf1-7d0cd39f5fe5 -->

Observability 1–3 gave Mama Put logs, metrics, traces and alerts. Last week a staff page was added for Mama: **plates sold per dish per day**, for the last 30 days, at `GET /v2/admin/reports/dishes?days=30`. It's written quickly, and it works. The staff tablet in the shop shows it, and refreshes it every 20 seconds.

Here is its first version, `api/src/reports/reports.service.ts`:

```ts
export async function dishSales(pool: pg.Pool, days: number) {
  const { rows } = await pool.query(
    `SELECT d.name, o.quantity, o.paid_at FROM orders o JOIN dishes d ON d.id = o.dish_id
     WHERE o.paid_at >= now() - make_interval(days => $1)`, [days]);

  const lagosDay = (t: Date) => t.toLocaleDateString("en-CA", { timeZone: "Africa/Lagos" });  // "2026-12-10"
  const dayList = [...new Set(rows.map((r) => lagosDay(r.paid_at)))];

  return dayList.map((day) => {
    const ofDay = rows.filter((r) => lagosDay(r.paid_at) === day);   // every row, again, for every day
    const plates = new Map<string, number>();
    for (const r of ofDay) plates.set(r.name, (plates.get(r.name) ?? 0) + r.quantity);
    return { day, dishes: [...plates].map(([name, n]) => ({ name, plates: n })) };
  });
}
```

Read the `filter` line again. For each of 30 days it goes through **every** row of the month and works out that row's Lagos day. With 30,000 orders in a month, that's 30 × 30,000 = 900,000 calls to `toLocaleDateString`, and each call builds a date formatter for Lagos time. Say it takes about 3 seconds of CPU. That is 3 seconds in which the event loop runs nothing else.

## Think of it like this
<!-- bite: 98e8b3e9-9bcf-4cdc-9636-42d67727ecc2 -->

Mama has one pair of hands. Customers queue, and each order takes her a few seconds: dish out, wrap, take the money.

Then Kemi asks her to count last month's sales from the order book, right now. Mama stops serving and counts. It takes her three minutes. Nobody in the queue is served during those three minutes, not even the customer who only wants a bottle of water from the cooler.

That is the event loop. Mama's hands are the one thread, and counting the book is a request that does a lot of work without stopping. The fix isn't to make Mama count faster. It's to stop doing the counting at the counter.

**Where the picture stops working.** Mama would notice the queue. Node doesn't: it finishes the count, then serves everyone who arrived meanwhile, and only your measurements can show that they waited.

## Terms used in this lesson
<!-- bite: 098c8620-8870-4320-962e-14e7947a6897 -->

1. **Event loop**: This is Node's one thread, which runs one piece of JavaScript at a time: a handler, a callback, the code after an `await`.
2. **Event loop delay**: This is how late the loop gets round to something it should have run already. When nothing blocks it, the delay is close to zero. While a 3-second function runs, everything waiting is up to 3 seconds late.
3. **Blocking**: This is code that keeps the thread busy for a long time without an `await` that lets anything else run.
4. **CPU profile**: This is a record of which function was running at each moment, sampled about every millisecond.
5. **Flame graph**: This is a picture of a CPU profile. Each box is a function; its width is how much of the time it was on the stack; boxes sit on top of the function that called them.
6. **Heap**: This is the memory where JavaScript keeps its objects. The **garbage collector** frees objects that nothing refers to any more.
7. **Memory leak**: This is memory that is still referred to by something, so it's never freed, even though nobody needs it.

## Step 1: measure the delay
<!-- bite: 2f903585-c32b-49d4-95fb-75bd03f469f0 -->

The first question isn't "which function?" It's "is the event loop blocked at all?" Node measures this itself with `monitorEventLoopDelay`, and Observability 2's `collectDefaultMetrics()` already exports it. So you have these metrics already, without writing anything:

```text
nodejs_eventloop_lag_p99_seconds     ← how late the loop was, at the 99th percentile
nodejs_eventloop_lag_max_seconds
nodejs_heap_size_used_bytes          ← step 5
```

Ask Prometheus for the API's loop delay over the lunch hour:

```text
max_over_time(nodejs_eventloop_lag_max_seconds{job="api"}[1m])
```

A healthy Express API stays in the low milliseconds. Mama Put's graph sits at 0.01 s, and then jumps to about 3 s three times a minute, every minute, since last week. That pattern, a regular spike, says: **something runs on a timer and blocks the loop**. The staff tablet refreshes every 20 seconds.

Add an alert next to Observability 3's, because a blocked loop is a cause that hurts every route at once:

```yaml
- alert: EventLoopBlocked
  expr: nodejs_eventloop_lag_p99_seconds{job="api"} > 0.1
  for: 5m
  annotations:
    summary: "API event loop is more than 100 ms late (p99). Every request waits. Take a CPU profile."
```

## Seeing one minute of lunch
<!-- bite: 3ca59ec2-e50b-4abb-9c9d-1414d63af152 -->

What three runs of the report do to everyone else's menu requests.

![One minute of menu requests at 50 a second while the sales report runs three times, 3 s each: 450 of 3,000 requests arrive during a run and wait for the rest of it; the median stays 2 ms, the p95 becomes 2 s and the p99 2.8 s](../../../images/ex-loop-block.svg)

Look at what the picture says about averages and medians. **Half the customers were fine.** The median is still 2 ms. But 450 of the 3,000 requests in that minute (15%) arrived while the report was running, and each one waited for the rest of the run. That's enough to make the p95 2 seconds.

And if the report ran only once a minute, 150 of 3,000 would wait: exactly 5%, so the p95 would just escape and only the p99 would show it. A problem can hide under one percentile and appear in the next.

## Step 2: what blocks, and what doesn't
<!-- bite: c5f63a6b-eb41-4c70-8443-ff54ca73a11a -->

Not every slow thing blocks the loop. This is worth getting straight before you go looking.

1. **Waiting doesn't block.** `await pool.query(...)` while Postgres works for 500 ms costs the loop nothing: Node sends the query and serves other requests until the answer comes. The same goes for Redis, `fetch`, and gRPC calls.
2. **JavaScript that computes does block**: loops over big arrays, `JSON.parse` and `JSON.stringify` of large data, formatting thousands of dates, regular expressions on long text, sorting big lists.
3. **Some library work runs on a small pool of background threads**, not the loop: argon2's password hashing (Authentication 1) and sharp's photo resizing (Background Jobs and Queues 2). They don't block the loop, but the pool has only 4 threads by default (`UV_THREADPOOL_SIZE`), so many at once queue for those 4. Load Testing 2 finds that limit.

So the suspects for a 3-second blocked loop are always in group 2: our own JavaScript, doing a lot of work in one go.

## Step 3: a CPU profile
<!-- bite: e9ee169c-af16-42ce-bd29-d4eb00bcc307 -->

Now find the line. **Locally**, start the API with the inspector on and use Chrome's own profiler:

```bash
node --inspect --env-file=.env src/server.ts
```

Open `chrome://inspect` in Chrome, click **inspect** under the Node target, go to the **Performance** tab, press record, load the report once, and stop.

**In production**, you can't restart with `--inspect` and attach a browser. Instead, add a route to Observability 2's **internal metrics server** (port 9464, never published) that records a profile on demand with Node's built-in `inspector` module:

```ts
import { Session } from "node:inspector/promises";
import { writeFile } from "node:fs/promises";

let profiling = false;

async function profileFor(seconds: number) {
  if (profiling) throw new Error("a profile is already running");
  profiling = true;
  const session = new Session();
  session.connect();
  try {
    await session.post("Profiler.enable");
    await session.post("Profiler.start");
    await new Promise((r) => setTimeout(r, seconds * 1000));
    const { profile } = await session.post("Profiler.stop");
    const file = `/tmp/api-${Date.now()}.cpuprofile`;
    await writeFile(file, JSON.stringify(profile));
    return file;
  } finally {
    session.disconnect();
    profiling = false;
  }
}
```

The metrics server calls it for `POST /debug/profile?seconds=10` (at most 30, one at a time). Profiling costs a little CPU while it runs, so it's on demand, never always on. Then copy the file off the server and open it: Chrome's Performance tab loads `.cpuprofile` files, and so does `npx speedscope api-….cpuprofile`.

## Seeing the profile
<!-- bite: 63357a9a-7bdf-42f1-8855-91f3142f8115 -->

The report's 3 seconds of CPU, sampled 3,000 times, drawn as a flame graph.

![A CPU profile of the sales report as a flame graph: the handler is 100% of 3,000 samples; grouping in JavaScript is 92%; toLocaleDateString inside it is 70%, the widest box at the top, and Array.filter 20%; JSON is 5%; the database query is too small to see](../../../images/ex-flame.svg)

How to read it:

1. **Width is time.** A box that's 70% as wide as the handler was running (or was called by what was running) in 70% of the samples.
2. **Each box sits on the one that called it.** The bottom row is where the work came from; the top row is what was actually running.
3. **Look for the widest box near the top.** That's `toLocaleDateString`: 70% of the report's CPU is spent working out Lagos days, over and over, for rows it has already seen.

Notice what's **missing**: the database query. It took 40 ms in Postgres, but waiting isn't CPU, so it barely shows. A CPU profile only finds work the loop itself does.

## Step 4: the fix: don't do it on the loop
<!-- bite: aacce1a4-bdfd-4cf7-80c3-c80fadcf4e23 -->

There are three ways to fix blocking code, in the order you should try them.

**1. Do less work, or put the work where it belongs.** Grouping and counting is what databases are built for. The whole report becomes one query:

```sql
SELECT (o.paid_at AT TIME ZONE 'Africa/Lagos')::date AS day, d.name, sum(o.quantity)::int AS plates
FROM orders o JOIN dishes d ON d.id = o.dish_id
WHERE o.paid_at >= now() - make_interval(days => $1)
GROUP BY 1, 2
ORDER BY 1, 2
```

Postgres works out each Lagos day once per row, inside its own process, and sends back 30 days × about 40 dishes = about 1,200 small rows instead of 30,000. The JavaScript only shapes them. And since the numbers for past days don't change, Caching with Redis 1's `getOrLoad` caches the answer for 60 seconds, so three tablets refreshing every 20 seconds cost one query a minute.

**2. Move it out of the request.** Work that really is heavy JavaScript (making a PDF statement, resizing a batch of photos) belongs in a background job (Background Jobs and Queues 1). The worker is a separate process with its own event loop, so it can be busy without making customers wait.

**3. Run it on another thread**, with `node:worker_threads` (or a pool such as `piscina`). That's the right tool for CPU work that has to answer within the request. Mama Put doesn't need it yet.

The rule to remember: **no request should keep the loop busy for more than about 10 ms.** A profile is how you find the ones that do.

## Step 5: memory that never comes back
<!-- bite: 3597b740-7993-42c1-955a-015faa1eb652 -->

Memory problems show up differently. Here's one that happened in a refactor. Real-time Updates 2's kitchen stream subscribes each connection to the Redis pub/sub messages, and unsubscribes when the tablet goes away:

```ts
kitchenEvents.on("change", send);
req.on("close", () => kitchenEvents.off("change", send));   // a refactor dropped this line
```

Without the `off`, every closed connection leaves its `send` function in the listeners list, and `send` holds the dead connection's response object and buffers. Nothing ever lets go of them. The garbage collector can't free what is still referred to.

Node gives you a clue early: `MaxListenersExceededWarning: Possible EventEmitter memory leak detected. 11 change listeners added`. Treat that warning as a bug report. Calling `setMaxListeners(0)` to silence it hides the evidence and keeps the leak.

## Seeing a leak
<!-- bite: fdc3c194-d12d-4157-8f5d-15d248ae384d -->

Two APIs over eight hours: one healthy, one losing about 50 KB every time a kitchen tablet reconnects.

![Used heap over 8 hours: a healthy API saws between 90 and 130 MB as garbage is collected and always comes back down; with 300 kitchen reconnects an hour each leaking about 50 KB, the floor climbs 15 MB an hour, 120 MB in 8 hours, and a 512 MB container dies about 25 hours after starting](../../../images/ex-heap-leak.svg)

A healthy heap is a saw: it climbs as requests make objects, and drops when the garbage collector runs. **Don't watch the peaks. Watch the floor.** If the lowest point keeps rising hour after hour, something is holding on. Graph the floor directly:

```text
min_over_time(nodejs_heap_size_used_bytes{job="api"}[1h])
```

The arithmetic is why leaks are found late: 300 reconnects an hour × 50 KB = 15 MB an hour. That's invisible in a 10-minute test, and in a container limited to 512 MB, the process is killed about a day after each deploy. Daily deploys can hide a leak for months.

## Step 6: finding what's holding on
<!-- bite: 1c8544a8-cba8-464d-b1ea-b6e2993f9423 -->

To find *what* is leaking, compare **heap snapshots**:

1. Take a snapshot after start-up, another after an hour of traffic, a third an hour later. Locally, use the **Memory** tab in Chrome DevTools (with `--inspect`). On a server, add `POST /debug/heap` to the internal metrics server, calling `v8.writeHeapSnapshot()`.
2. Open the last one and choose **Comparison** against the first. Sort by **# Delta** (objects added and never freed).
3. The leak is the type that grows in step with traffic: here, thousands of `ServerResponse` objects. Click one and read its **Retainers** (what refers to it): `send` in `listeners` of `change` on `kitchenEvents`. That's the line that lost its `off`.

Two warnings about snapshots. Writing one **pauses the process** (seconds, for a big heap), and needs spare memory about the size of the heap. Take them on one copy, at a quiet time, never in a loop. And a snapshot contains everything in memory, including customers' data and secrets, so treat the file like a database dump: never attach it to a ticket or commit it.

## The TypeScript in this lesson
<!-- bite: 899c7e0d-13f6-4dbe-92b1-9d1380cc8a2c -->

1. **`new Set(...)` then `[...set]`**: a `Set` keeps one of each value; spreading it into `[...]` turns it back into an array.
2. **`plates.get(r.name) ?? 0`**: `get` gives `undefined` for a name not seen yet; `??` uses 0 instead.
3. **`const { profile } = await session.post("Profiler.stop")`**: the inspector's answers are typed, so TypeScript knows `profile` is a CPU profile object.
4. **`try { ... } finally { ... }`**: the `finally` part runs whether the profile worked or threw, so `profiling` is always set back to `false`.

## Your project so far
<!-- bite: 8beb4f95-530c-43ba-b1a9-eae9643281ac -->

```text
mama-put/
├── ops/
│   └── alerts.yml                       ← EventLoopBlocked added
└── api/
    └── src/
        ├── reports/
        │   ├── reports.service.ts       ← NEW: dish sales per Lagos day, grouped in SQL, cached 60 s
        │   └── reports.routes.ts        ← NEW: GET /v2/admin/reports/dishes (staff only)
        ├── shared/metrics-server.ts     ← POST /debug/profile and /debug/heap, internal port only
        └── kitchen/kitchen.stream.ts    ← off("change") restored on close
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: e5e24cec-86ab-4e7c-9d73-8a6af1f3ada3 -->

1. **Optimising by guessing.** Take a profile first. The slow part is rarely where you'd bet.
2. **Looking for blocking in the database time.** Waiting for Postgres doesn't block the loop. A CPU profile shows only JavaScript work.
3. **Watching averages and peaks.** A blocked loop hides in the median; a leak hides in the peaks. Watch the p95/p99 and the heap's floor.
4. **Silencing `MaxListenersExceededWarning`.** It's usually the first sign of a leak.
5. **Profiles and snapshots on the public port.** They reveal your code and, for snapshots, your customers' data. Internal port, one at a time, on demand.

## Check your understanding
<!-- bite: 534aeeb8-5629-4d80-b3e8-2fbe538dd1f6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a438851d" -->
   An Express API gets 50 requests a second, each normally answered in 2 ms. A staff report blocks the event loop for 4 seconds, once a minute. How many of the minute's 3,000 requests arrive while it's running and have to wait?

   - [x] 200
   - [ ] 4
   - [ ] 50
   - [ ] 3,000

   <details><summary>Answer</summary>

   200: 4 seconds × 50 requests a second. Each one waits for the rest of the 4 seconds before its own 2 ms. That's 200 of 3,000, about 6.7%, which is enough to push the p95 up.

   </details>

2. <!-- q: mcq id="af651c65" -->
   Which of these blocks Node's event loop?

   - [x] Sorting an array of 2 million objects in a handler
   - [ ] Waiting 800 ms for a Postgres query
   - [ ] Waiting 2 s for Paystack's API to answer
   - [ ] Waiting for a Redis `GET`

   <details><summary>Answer</summary>

   Sorting 2 million objects is JavaScript work on the one thread, so nothing else runs until it's done. The other three are waiting for another program to answer, and Node serves other requests meanwhile.

   </details>

3. <!-- q: open id="ac48973f" -->
   A flame graph of a slow route shows: the handler 100% wide; `buildReceipt` on top of it 85%; `JSON.stringify` on top of `buildReceipt` 80%; `pg query` 1%. The trace says the database took 300 ms of the route's 1.2 s. Where should you look first, and why does the database barely show in the profile?

   <details><summary>Answer</summary>

   At `JSON.stringify` inside `buildReceipt`: it's the widest box near the top, 80% of the CPU time, so it's probably stringifying something much bigger than needed. The database barely shows because a CPU profile samples what JavaScript is running, and while Node waits for Postgres it isn't running anything for this request.

   </details>

4. <!-- q: mcq id="a8888596" -->
   Used heap, sampled each hour at its lowest point, reads 92, 93, 91, 92, 93 MB on one API, and 90, 104, 119, 135, 149 MB on another. Which one is leaking, and how fast?

   - [x] The second, about 15 MB an hour
   - [ ] The first, about 1 MB an hour
   - [ ] Both: memory went up and down
   - [ ] Neither: garbage collection frees it all eventually

   <details><summary>Answer</summary>

   The second. Its floor rises about 15 MB every hour (90 → 149 in 4 hours); the first's floor stays flat around 92 MB, which is a healthy saw. Garbage collection can't free memory that something still refers to.

   </details>

5. <!-- q: gap id="707f222e" answers="10|10 ms|ten" -->
   The rule of thumb: no request should keep Node's event loop busy for more than about ___ milliseconds.

   <details><summary>Answer</summary>

   About 10 ms. Anything longer delays every other request that arrives meanwhile; heavy work belongs in the database, a background job, or a worker thread.

   </details>

## Practice
<!-- bite: ab361c88-9e95-457f-9b24-d42d3ad346a3 -->

1. Add the report route with the first version above, seed a month of orders, and load it while `autocannon -c 20 -d 30 http://localhost:3000/v2/menu` runs. Compare the menu's p99 with and without the report refreshing.
2. Take a CPU profile through `POST /debug/profile?seconds=10` while the report runs, open it in speedscope, and find the widest box at the top.
3. Rewrite the report as one `GROUP BY` query with the 60-second cache, and profile again.
4. Remove the `off("change")` line, reconnect a test client 500 times, and find the leak with a heap snapshot comparison. Then put the line back.

**Done when** the event loop delay graph has no regular spikes while the report refreshes; the menu's p99 under autocannon is the same with and without the report; the profile files are saved in your notes with the widest function named; and the heap comparison names `send` on `kitchenEvents` as the retainer.

## Before moving on
<!-- bite: cd704340-edb4-434f-8deb-33e1396ea809 -->

You can now see the event loop's delay, find the function that blocks it with a profile, and find what's holding on to memory with snapshots. Mama Put's report takes milliseconds again, and lunchtime's menu is back to 2 ms for everyone.

But everything so far was found after customers felt it. How many customers can Mama Put serve at once before something gives? Which part gives first: the pool, the password hashing threads, Redis, or the event loop? Finding out at the next promotion is the expensive way.

**Next:** [[backend/frameworks/express/08-production/079-load-testing-1|Load Testing 1: k6 and the Lunch Rush]]. A smoke test and a realistic lunch rush, with pass and fail written down before you run it.

## Related
<!-- bite: cd79ad83-c001-413f-9259-8b7478a5b2ca -->

- [[backend/14-production-engineering/06-profiling/index|Profiling]]: CPU profiles, event loop delay and leaks, measured in a lab
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]]: the event loop itself
- [[backend/frameworks/express/08-production/077-observability-3|Previous: Observability 3]]

## About this lesson
<!-- bite: 982039f5-8d3b-4f87-9283-46aa90b3953f -->

**Level:** Advanced. Observability 3, profiling, in [[backend/frameworks/express/index|Express]]. Covers the one-thread event loop and why one blocking request delays all others, event loop delay from `collectDefaultMetrics` and an alert on it, what blocks and what doesn't (and the 4-thread pool), CPU profiles locally with `--inspect` and on demand through `node:inspector/promises` on the internal port, reading a flame graph, moving work into SQL, a job or a worker thread, the 10 ms rule, a listener leak, watching the heap's floor, and heap snapshot comparison. Added on 2026-12-10 as one of the missing Mama Put steps. Written against Node 24 and prom-client 15; not run yet (see the subject's live-run list), so the 3-second report and the profile's percentages are the expected shape, to be replaced by measured ones.
