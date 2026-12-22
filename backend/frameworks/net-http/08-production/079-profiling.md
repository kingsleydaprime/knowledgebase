---
id: 78969036-7912-4e12-95b3-d572c6cb1bab
---

# Profiling: Where Lunchtime's Time Goes

**Profiling means measuring a running program from inside, to see where its time and memory actually go.**

## Before you start
<!-- bite: a95a555c-ea06-440d-aa54-c538f3754acf -->

You should have:

1. Metrics, the admin port and Prometheus from [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]], and traces and alerts from [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]].
2. The cache-aside helper from [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]], whose `GetOrLoad` the fix will use.

The ideas are taught in the core's [[backend/14-production-engineering/06-profiling/index|Profiling]]; this lesson applies them to Mama Put, in Go.

After this lesson you will be able to:

1. Tell CPU saturation apart from waiting, and measure both.
2. Take a CPU profile of the running API through its admin port, and read a flame graph to find the slow function.
3. Fix hot code by moving the work to SQL, to a job, or to a cache — and say why a goroutine is not a fourth fix for CPU work.
4. Find a memory leak by watching the heap's floor and comparing heap profiles.

## What profiling is
<!-- bite: f7b10de9-f600-4046-a94e-77da434f5aa6 -->

At 12:41 the "slow" alert from [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]] fires: the p95 is over a second. But it's slow for every route, even `GET /v2/menu`, which only reads the cache. The traces show the menu handler taking 2 ms of work and the request taking 2 seconds. Where did the other time go, and why is one route making every route slow? **A CPU profile samples which goroutine is running about a hundred times a second, so the functions that use the most CPU show up most often. A heap profile lists what is holding memory, by the code that allocated it.** Metrics and traces say *that* something is slow, and in which request. A profile says *which line*.

Go has no event loop to block. Every request runs on its own goroutine, and goroutines share the cores between them. So in Go, a busy function doesn't freeze the others: it *outs* them — it takes a core for as long as it runs, and everyone else queues for the cores that are left. On a busy lunchtime, that is the same customer pain by a slower route.

## Where we stopped
<!-- bite: a6d46dd6-9f5d-47d2-ada7-4aad21ba27e0 -->

Observability 1–3 gave Mama Put logs, metrics, traces and alerts. Last week a staff page was added for Mama: **plates sold per dish per day**, for the last 30 days, at `GET /v2/admin/reports/dishes?days=30`. It's written quickly, and it works. The staff tablet in the shop shows it, and refreshes it every 20 seconds.

Here is its first version, `internal/reports/reports.go`:

```go
type orderRow struct {
	Name      string
	Quantity  int
	PaidAt    time.Time
}

func (s *Service) DishSales(ctx context.Context, days int) ([]DayReport, error) {
	rows, err := s.pool.Query(ctx, `
		SELECT d.name, o.quantity, o.paid_at
		  FROM orders o JOIN dishes d ON d.id = o.dish_id
		 WHERE o.paid_at >= now() - make_interval(days => $1)`, days)
	if err != nil {
		return nil, err
	}
	all, err := pgx.CollectRows(rows, pgx.RowToStructByPos[orderRow])
	if err != nil {
		return nil, err
	}

	lagos, _ := time.LoadLocation("Africa/Lagos")
	seen := map[string]bool{}
	var dayList []string
	for _, r := range all {
		day := r.PaidAt.In(lagos).Format("2006-01-02") // "2026-12-10"
		if !seen[day] {
			seen[day] = true
			dayList = append(dayList, day)
		}
	}

	var out []DayReport
	for _, day := range dayList {
		plates := map[string]int{}
		for _, r := range all { // every row, again, for every day
			if r.PaidAt.In(lagos).Format("2006-01-02") == day {
				plates[r.Name] += r.Quantity
			}
		}
		out = append(out, DayReport{Day: day, Dishes: plates})
	}
	return out, nil
}
```

Read the inner loop again. For each of 30 days it goes through **every** row of the month and works out that row's Lagos day, formatting included. With 30,000 orders in a month, that's 30 × 30,000 = 900,000 `Format` calls. Say it takes about 3 seconds of CPU. That is 3 seconds in which one goroutine wants a whole core, three times a minute, at lunchtime.

## Think of it like this
<!-- bite: b5a5ec00-2d22-42d1-a0c8-16620e7a02c2 -->

Mama has one pair of hands. Customers queue, and each order takes her a few seconds: dish out, wrap, take the money.

Then Kemi asks her to count last month's sales from the order book, right now. Mama stops serving and counts. Nobody in the queue is served during those three minutes, not even the customer who only wants a bottle of water from the cooler.

In Go the picture needs one correction, and the correction is most of this lesson: Mama Put's API is not one pair of hands, it's goroutines sharing cores. The counting goroutine doesn't stop the others from moving; it takes a core hostage, and at lunchtime there isn't a spare. The customers who wait are waiting for *CPU*, round-robin, behind the counting.

**Where the picture stops working.** Mama would notice the queue. Go doesn't announce it: it finishes the count, then serves everyone who queued meanwhile for a share of the core, and only your measurements can show that they waited.

## Terms used in this lesson
<!-- bite: 4b68aefe-817a-4f92-bb6b-dbe0da09324e -->

1. **Goroutine**: This is Go's lightweight thread of execution. Every request gets one. Thousands can exist at once; the scheduler runs them on the available cores, preempting each after a short turn.
2. **CPU profile**: This is a record of which goroutine was running at each sample, taken about every 10 ms. Written by `runtime/pprof`, read with `go tool pprof`.
3. **Flame graph**: This is a picture of a CPU profile. Each box is a function; its width is how much of the time it was on the stack; boxes sit on top of the function that called them.
4. **Heap**: This is the memory Go allocates for your objects. The **garbage collector** frees what no goroutine refers to any more, and pays for its work with everyone's CPU.
5. **Memory leak**: This is memory that is still referred to by something, so it's never freed, even though nobody needs it. A leaked goroutine holding its stack and buffers is the Go form of it.
6. **Block profile**: This is the CPU profile's sibling: it records where goroutines *wait* (on a mutex, a channel, a pool connection), which a CPU profile cannot see.

## Step 1: measure the saturation
<!-- bite: d37aad9e-5fdc-4703-b7fd-6a26a814ed3d -->

The first question isn't "which function?" It's "is a core being eaten?" Observability 2's process collector already exports the answer, without writing anything:

```text
rate(process_cpu_seconds_total{job="api"}[1m])   ← cores in use, averaged over the minute
go_goroutines                                     ← step 5
go_memstats_heap_alloc_bytes                      ← step 5
```

A `rate` of 1.0 means one whole core, every second. Ask Prometheus for the last minute and Mama Put's graph sits around 0.3 through the lunch hour — then jumps to about 1.0, three times a minute, every minute, since last week. That pattern, a regular spike to a full core, says: **something runs on a timer and burns CPU**. The staff tablet refreshes every 20 seconds.

Add an alert next to Observability 3's, because a saturated core is a cause that hurts every route at once:

```yaml
- alert: CPUSaturated
  expr: rate(process_cpu_seconds_total{job="api"}[5m]) > 0.9
  for: 5m
  annotations:
    summary: "API is using a whole core (rate ~1.0). Every request queues for CPU. Take a CPU profile."
```

The 0.9 is tuned for Mama Put's deployment, where the API effectively has about one core to spare at lunch. On a bigger machine, scale the threshold by the cores you give it — or better, alert on the p95 symptom (Observability 3's `SlowAPI` already does) and keep this as the cause that explains it.

## Seeing one minute of lunch
<!-- bite: c8f4bdb6-9e6d-4905-875b-49c254d343e3 -->

What three runs of the report do to everyone else's menu requests.

![One minute of menu requests at 50 a second while the sales report burns a core three times, 3 s each: 450 of 3,000 requests arrive during a run and queue for CPU; the median stays 2 ms, the p95 becomes 2 s and the p99 2.8 s](../../../images/nh-cpu-hog.svg)

Look at what the picture says about averages and medians. **Half the customers were fine.** The median is still 2 ms of work. But 450 of the 3,000 requests in that minute (15%) arrived while the report held a core, and each one queued for CPU behind it and behind the other arrivals meanwhile. That's enough to make the p95 2 seconds.

And if the report ran only once a minute, 150 of 3,000 would arrive during a run: exactly 5%, so the p95 would just escape and only the p99 would show it. A problem can hide under one percentile and appear in the next.

## Step 2: what burns CPU, and what doesn't
<!-- bite: 9b03d57f-aee0-4ac7-8aef-0b5525de5379 -->

Not every slow thing burns a core. This is worth getting straight before you go looking.

1. **Waiting doesn't burn CPU.** A goroutine waiting 500 ms for Postgres to answer costs a core nothing: it parks, and the scheduler runs other goroutines. The same goes for Redis, Paystack, and gRPC calls. The trace shows the wait; the CPU profile doesn't.
2. **Computing does**: loops over big slices, `time.Time.Format` in a hot loop (step 0's report), `encoding/json` on large values, regular expressions on long text, sorting big lists. These are the only suspects for a core pinned at 1.0.
3. **Waiting on our own locks and pools** shows up in neither trace self-time nor CPU profile: the goroutine is parked on a mutex, a channel, or the Postgres pool. That is what the **block profile** is for: `runtime.SetBlockProfileRate(1)` at start-up, then `pprof.Lookup("block")` on the admin port, and `go tool pprof` will name the line everyone queues on. (`SetMutexProfileFraction(1)` does the same for mutexes.) If the flame graph shows nothing, this is your next stop.
4. **argon2** (Authentication 1) burns CPU and memory from ordinary goroutines — there is no thread pool to size. Its capacity is cores ÷ time per hash, and its memory is 19 MiB per concurrent login. Load Testing 2 works that arithmetic out.

So the suspects for a saturated core are always in group 2: our own code, computing in one go, instead of waiting.

## Step 3: a CPU profile
<!-- bite: 1d64c326-e0b6-4073-8109-da7219e42d90 -->

Now find the line. In production you can't restart with a profiler attached. Instead, add two routes to Observability 2's **admin server** (port 9100, never published) that record a profile on demand with `runtime/pprof`:

```go
var profiling atomic.Bool

func profileFor(seconds int) (string, error) {
	if !profiling.CompareAndSwap(false, true) {
		return "", errors.New("a profile is already running")
	}
	defer profiling.Store(false)

	name := fmt.Sprintf("/tmp/api-%d.cpu.pprof", time.Now().Unix())
	f, err := os.Create(name)
	if err != nil {
		return "", err
	}
	defer f.Close()
	if err := pprof.StartCPUProfile(f); err != nil {
		return "", err
	}
	defer pprof.StopCPUProfile()
	time.Sleep(time.Duration(seconds) * time.Second)
	return name, nil
}
```

```go
admin.HandleFunc("POST /debug/profile", func(w http.ResponseWriter, r *http.Request) {
	seconds, _ := strconv.Atoi(r.URL.Query().Get("seconds")) // at most 30, one at a time
	if seconds <= 0 || seconds > 30 {
		seconds = 10
	}
	name, err := profileFor(seconds)
	if err != nil {
		http.Error(w, err.Error(), http.StatusConflict)
		return
	}
	http.ServeFile(w, r, name)
})
```

Profiling costs a little CPU while it runs, so it's on demand, never always on. Copy the file off the server and read it: `go tool pprof -top api-….cpu.pprof` for the flat list, or `go tool pprof -http=:8080 api-….cpu.pprof` for the flame graph in a browser. Locally you can skip the route entirely: run one report request and profile the same way, or use `go tool pprof -http=:8080 http://localhost:9100/debug/pprof/profile?seconds=10` against a running API.

## Seeing the profile
<!-- bite: df2a786e-26e2-42a5-a11f-ace5391ee691 -->

The report's 3 seconds of CPU, sampled 3,000 times, drawn as a flame graph.

![A CPU profile of the sales report as a flame graph: the handler is 100% of 3,000 samples; grouping is 92%; time.Time.Format inside it is 70%, the widest box at the top, and the per-day filter 20%; JSON is 5%; the database query is too small to see](../../../images/nh-flame.svg)

How to read it:

1. **Width is time.** A box that's 70% as wide as the handler was running (or was called by what was running) in 70% of the samples.
2. **Each box sits on the one that called it.** The bottom row is where the work came from; the top row is what was actually running.
3. **Look for the widest box near the top.** That's `time.Time.Format` (with `In` to Lagos inside it): 70% of the report's CPU is spent working out Lagos days, over and over, for rows it has already seen.

Notice what's **missing**: the database query. It took tens of milliseconds in Postgres, but waiting isn't CPU, so it barely shows. A CPU profile only finds work the goroutines themselves do. (If the profile had shown nothing and the p95 was still 2 s, step 2's block profile is where the wait would be hiding.)

## Step 4: the fix: don't burn the core
<!-- bite: e4533961-b921-4433-aa2f-67483db0d4b0 -->

There are three ways to fix CPU-bound code, in the order you should try them.

**1. Do less work, or put the work where it belongs.** Grouping and counting is what databases are built for. The whole report becomes one query:

```sql
SELECT (o.paid_at AT TIME ZONE 'Africa/Lagos')::date AS day, d.name, sum(o.quantity)::int AS plates
FROM orders o JOIN dishes d ON d.id = o.dish_id
WHERE o.paid_at >= now() - make_interval(days => $1)
GROUP BY 1, 2
ORDER BY 1, 2
```

Postgres works out each Lagos day once per row, inside its own process, and sends back 30 days × about 40 dishes = about 1,200 small rows instead of 30,000. The Go only shapes them. And since the numbers for past days don't change, [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]]' `GetOrLoad` caches the answer for 60 seconds, so three tablets refreshing every 20 seconds cost one query a minute.

**2. Move it out of the request.** Work that really is heavy computation (building a PDF statement) belongs in a background job ([[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]). The worker is a separate program with its own cores to burn, so it can be busy without making customers wait.

**3. A goroutine is not a fix.** It is tempting to write `go s.computeReport(...)` and carry on. For *waiting* work that is exactly right. For CPU work it only changes who queues: the new goroutine still wants a core for its 3 seconds, now competing with the request that spawned it. There is no worker-thread pool to hide in, and spawning more goroutines than cores just lengthens the queue. Do less, or do it elsewhere.

The rule to remember: **no request should burn a core for seconds.** A few milliseconds of CPU per request is invisible at Mama Put's rates; seconds are stolen from everyone at lunchtime.

## Step 5: memory that never comes back
<!-- bite: 8357fd43-ab0b-4eb1-a369-c1b22983cab4 -->

Memory problems show up differently. Here's one that happened in a refactor. [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' kitchen stream subscribes each connection to the hub, and unsubscribes when the tablet goes away:

```go
events, unsubscribe := h.hub.Subscribe()
defer unsubscribe() // a refactor dropped this line
```

Without the `defer`, every closed tablet leaves its listener channel in the hub's map, holding up to 32 buffered events (copies of orders) that nobody will ever read. `hub.Connected()` — the gauge from Observability 2 — only ever goes up, which Real-time Updates 1 said out loud: *a line that only goes up is a leak*. The garbage collector can't free what the hub still refers to.

Go gives no warning for this one. There is no `MaxListenersExceededWarning` to treat as a bug report; the gauge and the heap are the warning.

## Seeing a leak
<!-- bite: 62e425f5-9a88-4c85-be6e-87bee4bad75e -->

Two APIs over eight hours: one healthy, one losing about 50 KB every time a kitchen tablet reconnects.

![Used heap over 8 hours: a healthy API saws between 90 and 130 MB as garbage is collected and always comes back down; with 300 kitchen reconnects an hour each leaking about 50 KB, the floor climbs 15 MB an hour, 120 MB in 8 hours, and a 512 MB container dies about 25 hours after starting](../../../images/nh-heap-leak.svg)

A healthy heap is a saw: it climbs as requests allocate, and drops when the garbage collector runs. **Don't watch the peaks. Watch the floor.** If the lowest point keeps rising hour after hour, something is holding on. Graph the floor directly:

```text
min_over_time(go_memstats_heap_alloc_bytes{job="api"}[1h])
```

The arithmetic is why leaks are found late: 300 reconnects an hour × 50 KB = 15 MB an hour. That's invisible in a 10-minute test, and in a container limited to 512 MB, the process is killed about a day after each deploy. Daily deploys can hide a leak for months.

## Step 6: finding what's holding on
<!-- bite: 4f373a4f-9244-4abf-a3fa-5d330ca6b0c4 -->

To find *what* is leaking, take heap profiles at two moments and compare them. Add the second admin route beside the first:

```go
admin.HandleFunc("POST /debug/heap", func(w http.ResponseWriter, r *http.Request) {
	f, err := os.Create(fmt.Sprintf("/tmp/api-%d.heap.pprof", time.Now().Unix()))
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	defer f.Close()
	if err := pprof.Lookup("heap").WriteTo(f, 0); err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	http.ServeFile(w, r, f.Name())
})
```

1. Take a profile after start-up, another after an hour of traffic, a third an hour later. (`pprof.Lookup("goroutine")` written as text is worth taking alongside: it lists every goroutine's stack, and a leak of parked goroutines shows there first.)
2. Compare the last against the first: `go tool pprof -top -base=first.pprof third.pprof`. The leak is what grew: here, `kitchen.Hub.Subscribe` channels and their buffered events, in step with reconnects.
3. Read the code the profile names: `Subscribe` is innocent; its caller is not, because nothing removed the listener. That's the line that lost its `defer unsubscribe()`.

Two warnings about profiles. Taking one **pauses the world briefly** (a heap profile forces a collection cycle to count what is live), and needs disk and memory spare for the file. Take them on one copy, at a quiet time, never in a loop. And a profile reveals your code and your traffic's shape, so treat the file like evidence from a production incident: internal port, named when taken, never committed or attached to a public ticket.

## The Go in this lesson
<!-- bite: 89b14f9d-f3e6-42ec-a623-c7a2f7fb97da -->

1. **`pprof.StartCPUProfile(w)` / `StopCPUProfile`**: records CPU samples to a writer; starting it twice is an error, hence the `atomic.Bool` guard.
2. **`pprof.Lookup("heap").WriteTo(f, 0)`**: `Lookup` finds a named profile (heap, goroutine, block, mutex, threadcreate); each knows how to write itself.
3. **`atomic.Bool.CompareAndSwap`**: claims the one profiling slot atomically, so two simultaneous requests can't both start a profile.
4. **`runtime.SetBlockProfileRate(1)`**: turns on block profiling at a sample per nanosecond of waiting; without it, `Lookup("block")` is empty.
5. **`pgx.CollectRows(rows, pgx.RowToStructByPos[T])`**: reads all rows into a slice of `T` — used by the first version, and by the SQL fix with 1,200 rows instead of 30,000.
6. **`time.Time.In(loc).Format("2006-01-02")`**: convert to Lagos, then format. The layout is Go's reference-time format, not `yyyy-MM-dd`.

## Your project so far
<!-- bite: 9227dcb0-33c7-4d95-b594-12eb9744639b -->

```text
mama-put/
├── deploy/alerts.yml                  ← CPUSaturated added
└── internal/
    ├── reports/
    │   ├── reports.go                 ← NEW: dish sales per Lagos day, grouped in SQL, cached 60 s
    │   └── handlers.go                ← NEW: GET /v2/admin/reports/dishes (staff only)
    ├── obs/
    │   └── admin.go                   ← POST /debug/profile and /debug/heap on the admin port
    └── kitchen/
        └── stream.go                  ← defer unsubscribe() restored
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: f5216af6-bd5b-4ca6-9abc-90bf4766cb2f -->

1. **Optimising by guessing.** Take a profile first. The slow part is rarely where you'd bet.
2. **Looking for CPU burn in database time.** Waiting for Postgres doesn't burn a core. A CPU profile shows only work the goroutines do; a block profile shows the waiting.
3. **Watching averages and peaks.** A saturated core hides in the median; a leak hides in the peaks. Watch the p95/p99 and the heap's floor.
4. **Fixing CPU work with `go`.** A goroutine shares cores; it does not create them.
5. **Profiles on the public port.** They reveal your code and your traffic. Internal admin port, one at a time, on demand.

## Check your understanding
<!-- bite: ec3711ad-ecbc-45c2-a4f0-3a62594411ee -->

Try each one before you open the answer.

1. <!-- q: mcq id="e9a4d562" -->
   An API gets 50 requests a second, each normally answered in 2 ms. A staff report burns a whole core for 4 seconds, once a minute, on a server with about one core to spare. About how many of the minute's 3,000 requests arrive while it's running and queue for CPU?

   - [x] 200
   - [ ] 4
   - [ ] 50
   - [ ] 3,000

   <details><summary>Answer</summary>

   200: 4 seconds × 50 requests a second arrive during the run. Each one waits its turn for CPU behind the report and the other arrivals, then does its own 2 ms. That's 200 of 3,000, about 6.7%, which is enough to push the p95 up — while the median stays 2 ms.

   </details>

2. <!-- q: mcq id="b391cc7c" -->
   Which of these burns a core in Go?

   - [x] Sorting a slice of 2 million orders in a handler
   - [ ] Waiting 800 ms for a Postgres query
   - [ ] Waiting 2 s for Paystack's API to answer
   - [ ] Waiting for a Redis `GET`

   <details><summary>Answer</summary>

   Sorting is computation: the goroutine runs flat-out and the scheduler must timeshare its core with everyone else. The other three park the goroutine while another program works; other goroutines run meanwhile, and a CPU profile barely shows them.

   </details>

3. <!-- q: open id="c1b006b6" -->
   A flame graph of a slow route shows: `DishSales` 100% wide; `groupByDay` on top of it 92%; `time.Time.Format` inside `groupByDay` 70%; the database query 1%. The trace says the database took 300 ms of the route's 1.2 s. Where should you look first, and why does the database barely show in the profile?

   <details><summary>Answer</summary>

   At `time.Time.Format` inside `groupByDay`: it's the widest box near the top, 70% of the CPU time, formatting Lagos days for rows already seen. The database barely shows because a CPU profile samples what goroutines are running, and while this goroutine waits for Postgres it isn't running anything.

   </details>

4. <!-- q: mcq id="792bda58" -->
   Used heap, sampled each hour at its lowest point, reads 92, 93, 91, 92, 93 MB on one API, and 90, 104, 119, 135, 149 MB on another. Which one is leaking, and how fast?

   - [x] The second, about 15 MB an hour
   - [ ] The first, about 1 MB an hour
   - [ ] Both: memory went up and down
   - [ ] Neither: garbage collection frees it all eventually

   <details><summary>Answer</summary>

   The second. Its floor rises about 15 MB every hour (90 → 149 in 4 hours); the first's floor stays flat around 92 MB, which is a healthy saw. Garbage collection can't free memory that something still refers to — here, hub listeners nobody unsubscribed.

   </details>

5. <!-- q: gap id="c5ed3a97" answers="milliseconds|ms" -->
   The rule of thumb: no request should burn a core for more than a few ___ at a time.

   <details><summary>Answer</summary>

   Milliseconds. Anything longer delays every other request that needs the core meanwhile; heavy computation belongs in SQL, in a background job, or behind a cache — not spread thinner with `go`.

   </details>

## Practice
<!-- bite: ea63175c-5e6e-4e7f-920e-339961d0079b -->

1. Add the report route with the first version above, seed a month of orders, and load it while timing `GET /v2/menu` repeatedly. Compare the menu's timings with and without the report refreshing.
2. Take a CPU profile through `POST /debug/profile?seconds=10` on the admin port while the report runs, open it with `go tool pprof -http=:8080`, and find the widest box at the top.
3. Rewrite the report as one `GROUP BY` query behind `GetOrLoad` (60 s), and profile again.
4. Remove the `defer unsubscribe()` line, reconnect a test tablet 500 times, and find the leak by comparing two heap profiles. Then put the line back.

**Done when** the CPU rate graph has no regular spikes to a full core while the report refreshes; menu timings are the same with and without the report; the profile files are saved in your notes with the widest function named; and the heap comparison names the hub's listeners as the growth.

## Before moving on
<!-- bite: c338777a-4487-44dd-8d2c-203f98d9c49b -->

You can now see a core saturate, find the function burning it with a profile, and find what's holding on to memory with heap profiles. Mama Put's report takes milliseconds again, and lunchtime's menu is back to 2 ms for everyone.

But everything so far was found after customers felt it. How many customers can Mama Put serve at once before something gives? Which part gives first: the pool, the password hashing, Redis, or the cores? Finding out at the next promotion is the expensive way.

**Next:** [[backend/frameworks/net-http/08-production/080-load-testing-1|Load Testing 1: k6 and the Lunch Rush]]. A smoke test and a realistic lunch rush, with pass and fail written down before you run it.

## Related
<!-- bite: 0d37cf61-33b4-41c3-90d0-544459107195 -->

- [[backend/14-production-engineering/06-profiling/index|Profiling]]: CPU profiles, saturation and leaks, measured in a lab
- [[backend/frameworks/net-http/08-production/078-observability-3|Previous: Observability 3]]
- [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|The same lesson in Express]] — one thread, loop delay, and worker threads where Go has cores

## About this lesson
<!-- bite: fd56b374-44a3-42fd-bc55-ed14eae44182 -->

- **Not run yet:** written from the Express version in Go on 2026-12-12, not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 79 on profiling, in [[backend/frameworks/net-http/index|net/http]]. Covers CPU saturation instead of loop-blocking (goroutines share cores; a busy goroutine queues everyone else for CPU), `process_cpu_seconds_total` and a saturation alert, what burns CPU and what merely waits (with block and mutex profiles for the waiting), on-demand CPU and heap profiles through `runtime/pprof` on the admin port, reading a flame graph, moving work into SQL, a job, or a cache — and why `go` is not a fix for computation — the dropped `defer unsubscribe()` leak, and the heap's floor. Written for Go 1.24 or later; not run yet, so the 3-second report and the profile's percentages are the expected shape, to be replaced by measured ones.
- **History:** written on 2026-12-12 from [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Profiling and the Event Loop in Express]], with `runtime/pprof` profiles in place of the inspector, one core's saturation in place of the blocked loop, and `go_goroutines`/`hub.Connected()` in place of the listener warning.
