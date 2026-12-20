---
id: c83e2170-9623-40e5-9eb1-82eeeaf27d3c
---

# Operating It

**Operating Redis is watching four dials — memory against its cap, connections against `maxclients`, commands against the slow threshold, and counters against their own start times — and acting before the single thread becomes the queue.**

## Before you start
<!-- bite: df923c64-94e2-4217-b27d-d48979a14fa6 -->

You need:

- the configured server of lessons 06 and 08 (snapshots or AOF on, a stated `maxmemory` you chose);
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for budgets, slow-query discipline and keeping readings honest. This lesson teaches Redis's operating instruments — `INFO` sections, `CONFIG GET`, the slow log, latency tracking — and links back instead of repeating that discipline. Where this lesson uses modelled numbers it says so in the sentence.

**After this lesson you will be able to:**

1. read the server's own `INFO` sections (clients, memory, stats, persistence) and name the three readings that gate an alarm;
2. budget connections against the server's stated `maxclients`, with pool multiplication per app copy priced in advance;
3. run slow-command discipline with the slow-log threshold, ranking command shapes by total time, not by their slowest single call;
4. read fragmentation and hit/miss counters as load-shaped numbers with birthdays, and refuse the alarms that ignore both.

**How to study it:** every reading quoted from scratch says which machine and moment produced it, because operating numbers expire. Modelled sets are asserted in the diagram script and labelled where they stand.

## What operating Redis is
<!-- bite: 16a6fa5c-aa5c-4375-ab4b-d19c3476a39c -->

The server answers in microseconds until it does not, so which readings tell you it is filling, slowing or about to fall over? The server is honest machinery while it runs: it reports its clients, its memory (dataset and resident), its evictions and hits since it started, its snapshot health, and a log of any command slower than `slowlog-log-slower-than` microseconds. Operating is believing those instruments on their own terms: a counter since start is not a rate, a fragmentation ratio is not a target, and a `maxclients` read live from `CONFIG GET` is worth more than a remembered default. [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] owns the general discipline (budgets, totals, thresholds justified); this lesson is the Redis instrument panel for it.

## Think of it like this
<!-- bite: 8ffd6522-7a05-495d-9c3d-23544ae030b7 -->

Think of the server as the one-clerk counter from lesson 03, now with a dashboard: a queue-length lamp (connected clients), a counter-edge ruler (memory against cap), a slow-slip tray (the slow log) where any slip the clerk spent too long on gets pinned, and a ledger of everything thrown off the counter since opening (evictions, hits, misses). Operating is glancing at the dashboard often enough that the tray never surprises you at lunch.

**Where the picture stops working.** Dashboards in shops do not reset their ledgers at midnight or change meaning under load. Server counters do both — since-start totals and load-shaped ratios — so the operator's skill is dividing by uptime and comparing like with like, which the worked examples practise.

## Where we stopped
<!-- bite: 9aebbdd6-1f93-49cd-a636-255410e49cd9 -->

Lesson 08 ended with verified restores: a 149-byte snapshot counted true in a fresh server, and an AOF folder restarted to exact contents. The data is safe against process death at the priced windows. What remains is the slower danger — the server degrading in place: memory filling toward the cap, clients queuing, one command shape eating the thread. This lesson instruments exactly that.

## Terms used in this lesson
<!-- bite: 53526c63-deb8-41ec-b068-718efc582c2e -->

1. **INFO**: This is the multi-section status report command, such as `INFO memory` or `INFO stats`, answering named counters for the whole server.
2. **maxclients**: This is the server's connection ceiling returned by `CONFIG GET maxclients`, scratch-read as 10000. Beyond it, new connections are refused.
3. **Slow log**: This is the server's list of recent commands slower than `slowlog-log-slower-than` microseconds, read with `SLOWLOG GET` and cleared with `SLOWLOG RESET`.
4. **Keyspace hit**: This is a successful key lookup counted in `INFO stats`, such as `keyspace_hits` advancing per found key; its sister `keyspace_misses` counts absent keys.
5. **Fragmentation**: This is allocated-but-unused memory inside the allocator, seen as resident memory exceeding dataset memory in `INFO memory`.

## More terms used in this lesson
<!-- bite: 68e9f170-0b12-4bf4-a42f-13d701ac3065 -->

6. **Threshold**: This is the stated line a reading is judged against, such as 100 ms for slow commands. Moving the threshold moves the count; justify the line, not just the count.
7. **Total time**: This is per-call time multiplied by calls per day for a command shape, the ranking that finds the shape actually eating the thread.

## 1. The instrument panel: INFO sections and CONFIG reads
<!-- bite: c845553c-d754-462c-acdf-f02e583bf586 -->

`INFO` answers in sections: `server` (version, uptime), `clients` (`connected_clients`, blocked clients), `memory` (used, resident, fragmentation ratio), `stats` (hits, misses, evictions since start), `persistence` (snapshot times, AOF status, copy-on-write size). `CONFIG GET name` reads any live setting — `maxclients`, `maxmemory`, `maxmemory-policy`, `appendfsync`, `slowlog-log-slower-than` — and is the operator's source for stated caps, preferred over remembered defaults. On scratch, `CONFIG GET maxclients` answered 10000 and `INFO clients` reported `connected_clients: 3` — the check clients themselves, a reading that proves the instrument more than the load. Three readings gate the alarms of this lesson: used memory against the cap (fill), connected clients against `maxclients` (queue), and the slow log's contents (thread theft). Everything else explains them.

## 2. Connection budgets: pools multiply per copy
<!-- bite: fffa6a42-f3c5-4d47-8ba8-0c2ddd2c7ddb -->

Every app copy pools its own connections, so the server sees copies times pool size, plus workers, plus subscribers (lesson 10 parks one per process), plus your `redis-cli` sessions. The budget is stated arithmetic against the live-read cap: at the scratch-read `maxclients` of 10000, twenty copies pooling 100 each claim 2000, leaving 8000 headroom — comfortable, and exactly the kind of headroom that evaporates when someone raises a pool "just in case" times twelve copies. Pools are per process (lesson 10 prices the backend side); the server's ceiling is shared. Budget before scaling copies, and count the parked subscriber connections everyone forgets.

## 3. Slow commands: thresholds and total time
<!-- bite: ff9335e1-86aa-466b-b026-e5638a380a8f -->

The slow log records commands slower than `slowlog-log-slower-than` microseconds, newest remembered up to `slowlog-max-len`. On scratch, `SLOWLOG RESET` answered OK and `SLOWLOG GET` then answered an empty list — a verified baseline, and a boundary: making a deliberately slow command on purpose was refused there (`DEBUG SLEEP` needs the debug command enabled), so the duration sets below are modelled, labelled as such, the way the theory lesson models its slow-query sets. The discipline is the theory's: pick a threshold you can justify (100 ms in the model), count what meets it, then rank shapes by total time — per-call milliseconds times calls per day — because the rarest slowest call is rarely the day's thief. `LATENCY LATEST` complements the log with per-event latency maxima; on the idle scratch server it answered an empty list, which is itself a reading (nothing has spiked yet).

## 4. Memory readings: fragmentation and eviction deltas
<!-- bite: 2d2ff022-16a6-4734-93de-9ef744fd6f5c -->

`INFO memory` reported on scratch: near-empty, `used_memory_human` 2.46M with `mem_fragmentation_ratio` 3.84; under the lesson 06 fill, 10.00M used with ratio 1.68. The ratio is resident over attributed bytes — allocator weather that moves with load (worked example 4 prices the division shape on stated model bytes). Operating rules: compare ratios at similar load; alarm on dataset growth against the cap and on eviction deltas between polls, not on the ratio's value; and remember `evicted_keys` counts since process start (lesson 06's 1047 carried an earlier birthday). `INFO stats` hit/miss counters (scratch: `keyspace_hits` 48, `keyspace_misses` 3 across the checks) similarly need uptime division before they mean a rate — the hit ratio near-empty is a property of the checks run, not of your traffic.

## Worked example 1: the budget against a live-read cap
<!-- bite: c4a5aa64-5a6f-43d9-8977-c545bdf304ad -->

**Formula.** Connections claimed $=$ copies $\times$ pool per copy (plus workers and subscribers). Headroom $=$ `maxclients` $-$ claimed, with the cap read by `CONFIG GET`, never remembered.

**Knowns:** scratch `CONFIG GET maxclients` answered $10000$; modelled pools of 100 per app copy.

**Want:** claimed and headroom at 10, 20 and 100 copies $= ?$

## Worked example 1 continued: the budget against a live-read cap
<!-- bite: 099ef1ae-5bed-45ea-b72c-a57e900ef47d -->

**Put in the values:** 10 copies claim $10 \times 100 = \mathbf{1000}$; 20 copies claim $\mathbf{2000}$, leaving $10000 - 2000 = \mathbf{8000}$ headroom; 100 copies claim $\mathbf{10000}$ — the ceiling itself, refused connections from there. The cap figure is scratch-read fact; the pool sizes are the stated model your deployment must price before it scales. The forgotten claimants (subscribers, workers, your own CLI) belong in the same sum.

![Connections claimed against the scratch-read cap of 10000 at modelled pool sizes of 100.](images/rd-09-connection-budget.svg)

## Worked example 2: seven slow commands in a thousand
<!-- bite: 391a1e12-5229-4264-b79f-991570af0923 -->

**Formula.** Slow count $=$ modelled commands at or over the stated threshold ($100$ ms); slow total $=$ their summed milliseconds. Moving the threshold moves both numbers; the threshold is the decision.

**Knowns:** modelled set of 1000 commands: 993 at 5 ms, and 120, 250, 400, 150, 900, 180, 300 ms. Scratch baseline (separately verified): `SLOWLOG RESET` answered OK, `SLOWLOG GET` answered empty.

**Want:** slow count, slow total, and the threshold's role $= ?$

## Worked example 2 continued: seven slow commands in a thousand
<!-- bite: 106b3c2c-5520-476f-a70a-6c13fa85d9c6 -->

**Put in the values:** at or over 100 ms sit $\mathbf{7}$ modelled commands (120, 150, 180, 250, 300, 400, 900), totalling $120 + 150 + 180 + 250 + 300 + 400 + 900 = \mathbf{2300\ ms}$. Halve the threshold to 50 ms and the count is unchanged on this set (nothing sits between 5 and 120); raise it to 250 ms and the count falls to 4 (250, 300, 400, 900). The set is a Python model — no slow command was manufactured on scratch, and the empty real log after reset is the verified part. Justify the line by what a 100 ms stall costs your p95, then count.

![Slow-log threshold on a modelled set of 1000 commands: 7 at or over 100 ms, totalling 2300 ms.](images/rd-09-slowlog.svg)

## Worked example 3: rank by the day's total, not the slowest call
<!-- bite: dc040db1-3d9d-4d53-a014-3101e6b3ca86 -->

**Formula.** Daily total seconds $=$ per-call ms $\times$ calls per day $\div 1000$ for each shape. Rank descending by total.

**Knowns:** modelled shapes A (500 ms × 200 calls), B (3 ms × 100000 calls), C (50 ms × 10000 calls).

**Want:** each total, and the operating order $= ?$

## Worked example 3 continued: rank by the day's total, not the slowest call
<!-- bite: fc6605e5-ef86-4e25-8865-d691b2b92309 -->

**Put in the values:** A $= 500 \times 200 \div 1000 = \mathbf{100\ s}$; B $= 3 \times 100000 \div 1000 = \mathbf{300\ s}$; C $= 50 \times 10000 \div 1000 = \mathbf{500\ s}$. Ranking by total time: $\mathbf{C, B, A}$ — the shape nobody screenshots (50 ms, unremarkable) eats five times the thread of the dramatic 500 ms call, and the 3 ms shape B eats triple A by sheer count. Fix C's shape (usually one `SCAN` slice too wide or one `KEYS` survivor) before touching A. The shapes are modelled; on scratch, `LATENCY LATEST` answered empty, the idle-server baseline this discipline keeps.

![Total seconds per day by command shape: C eats the thread, then B, then the dramatic A.](images/rd-09-total-time.svg)

## Worked example 4: fragmentation is weather, eviction deltas are climate
<!-- bite: cb701cf8-bc66-41d4-9d77-f848512f14df -->

**Formula.** Ratio (model) $=$ resident bytes $\div$ used bytes. Eviction rate $=$ delta of `evicted_keys` between polls $\div$ poll interval — the only honest use of a since-start counter.

**Knowns:** scratch ratios 3.84 near-empty and 1.68 under fill (observed readings, not model). Model pair: 9200000 resident bytes over 2460000 used bytes.

**Want:** the modelled division shape, and the alarm rule that survives both readings $= ?$

## Worked example 4 continued: fragmentation is weather, eviction deltas are climate
<!-- bite: bd4cccc0-cb6e-410b-be09-e4579fe6be79 -->

**Put in the values:** the model division gives $9200000 \div 2460000 \approx \mathbf{3.74}$, the same neighbourhood as the scratch server's own $3.84$ near-empty — while under load the same server read $1.68$. A ratio alarm at "over 2.0" would have paged on the idle healthy server and slept through the fill. The surviving rule: alarm on used memory approaching the cap, and on `evicted_keys` delta per poll interval (climate), comparing fragmentation only at similar load (weather). Ratios invite division practice; deltas run the operations.

![Fragmentation ratio readings move with load on the scratch server: 3.84 idle, 1.68 under fill.](images/rd-09-fragmentation.svg)

## Common pitfalls
<!-- bite: 82e75ede-f1ef-4fd9-ac92-3d282ea50a0b -->

1. **Alarming on since-start counters.** `evicted_keys` and hit counts carry the process's birthday. Divide by uptime or poll deltas before paging anyone (worked example 4).
2. **Budgeting pools from memory of a default.** `maxclients` is read live (`CONFIG GET` answered 10000 on scratch) because deployments change it. Remembered ceilings refuse connections in production.
3. **Forgetting the parked connections.** Subscribers, workers and operator CLIs all claim the same ceiling pools assume for themselves (section 2). Count every claimant class.
4. **Ranking fixes by single-call drama.** The slowest call (shape A) is rarely the thread's thief; total time C $\gt$ B $\gt$ A on the model is the operating order (worked example 3).
5. **Setting the slow threshold by copying a blog.** The threshold moves the count (worked example 2); justify it from your latency budget, and revisit when traffic shape changes.
6. **Restarting to "fix" fragmentation readings.** The ratio is load-shaped weather; a restart resets every counter's birthday and teaches nothing. Compare like with like first.

## Limits: where this operating bends
<!-- bite: 3b1b0c81-62a0-4c75-98d9-a3482219477f -->

- **Modelled durations here, verified instruments there.** The slow-log set and total-time shapes are Python models; the empty log after `SLOWLOG RESET`, the `LATENCY LATEST` baseline, the `CONFIG GET` cap and both fragmentation readings are scratch-verified. Deliberately slow commands in production shapes are queued (the debug route was refused on scratch).
- **One thread makes latency a queue.** Every slow command's cost is paid by every client behind it — there is no worker pool to absorb it. Threshold discipline is queue discipline.
- **Counters reset on restart.** Any rate spanning a restart is two rates. Poll deltas inside one process lifetime, or record restart times beside the series.
- **A laptop scratch server is not your fleet.** `connected_clients: 3` and hit counts from checks prove the instruments, not your production's weather. Read your own panel before alarming.
- **Security operations live elsewhere.** Passwords, ACLs, TLS and network binding belong to deployment hardening (lesson 01's pitfall 6); this lesson's panel assumes a server already reached only by its friends.

## Check your understanding
<!-- bite: 96651560-be6a-42a8-9e7b-5a2a042f47bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="2c174f44" -->
   `INFO stats` shows `evicted_keys` at 1047. A colleague alarms: "1047 evictions today!" What is wrong?

   - [ ] Nothing; the counter is daily
   - [x] It counts since process start; divide by uptime or poll the delta
   - [ ] Evictions are counted per database reset
   - [ ] The counter only counts volatile keys

   <details><summary>Answer</summary>

   It counts since start, birthdays included — the scratch reading carried earlier probes. Rate $=$ delta between polls over the interval, worked example 4.
   </details>

2. <!-- q: open id="91f9cb75" -->
   Why is `CONFIG GET maxclients` read live instead of budgeting from a documented default?

   <details><summary>Answer</summary>

   Model answer: deployments change the ceiling (scratch read 10000, but the setting is configuration, not law). Budgets computed from a remembered default refuse real connections or waste a ceiling nobody set — worked example 1.
   </details>

3. <!-- q: exact id="8b3ecd27" answer="3" -->
   Of 500 modelled commands, 497 take 5 ms and 3 take 100 ms. At a 100 ms threshold, how many are slow?

   <details><summary>Answer</summary>

   3. At-or-over counts the three 100 ms commands: $\mathbf{3}$ of 500, worked example 2's counting rule.
   </details>

4. <!-- q: mcq id="11011936" -->
   Shape X: 500 ms once a day. Shape Y: 50 ms ten thousand times a day. Which eats more thread?

   - [ ] X, because 500 ms is the slowest single call
   - [x] Y: $50 \times 10000 = 500$ s against X's 0.5 s
   - [ ] Equal
   - [ ] Neither; only latency spikes matter

   <details><summary>Answer</summary>

   Y, by total time: $500000 \div 1000 = \mathbf{500\ s}$ against $0.5$ s. Rank by the day's total, not the screenshot — worked example 3.
   </details>

5. <!-- q: open id="4a91b9fe" -->
   The fragmentation ratio reads 3.84 on an idle server and 1.68 under fill. What alarm rule survives both readings?

   <details><summary>Answer</summary>

   Model answer: none based on the ratio's value — it pages the idle healthy server. Alarm on used memory against the cap and on eviction deltas between polls; compare fragmentation only at similar load, worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 7f0e5f3f-95f3-46bf-9a62-fd18c51fafb2 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="198f2394" answer="3" -->
   500 modelled commands: 497 at 5 ms, 3 at 100 ms. Slow count at a 100 ms threshold?

   <details><summary>Answer</summary>

   3. The three commands at the line count: $\mathbf{3}$, worked example 2.
   </details>

2. <!-- q: exact id="5152c181" answer="350" -->
   Six app copies pool 50 connections each and a worker claims 50, against the scratch-read cap of 10000. Total claimed?

   <details><summary>Answer</summary>

   350. $6 \times 50 + 50 = \mathbf{350}$ connections claimed, leaving 9650 headroom — worked example 1's multiplication with the quiz's pools.
   </details>

3. <!-- q: open id="861bc347" -->
   `evicted_keys` reads 1047 at noon and 1247 at 12:10 on the same process. State the eviction rate and the correct alarm phrasing.

   <details><summary>Answer</summary>

   Model answer: delta $= 200$ evictions in 10 minutes $= 20$ per minute (1200 per hour at this pace). Alarm phrasing: "evicting ~20 keys/minute for ten minutes against a 10 MB cap", a delta with an interval — never the raw since-start 1247, worked example 4.
   </details>

4. <!-- q: open id="3c615a58" -->
   Your slow log's top entry is a 900 ms `KEYS` run once nightly; a 50 ms `SCAN` slice runs 10000 times daily. By this lesson's ranking, which do you fix first and why?

   <details><summary>Answer</summary>

   Model answer: the `SCAN` slice shape first — $50 \times 10000 \div 1000 = 500$ s/day against the nightly 0.9 s, worked example 3's total-time order. Then ban the `KEYS` anyway (lesson 03), because its single stall still queues a minute of clients behind it.
   </details>

## Practice: read your own panel
<!-- bite: 85859025-2e66-4c6b-9be0-f56011a83be8 -->

1. Capture `INFO clients`, `INFO memory`, `INFO stats` and `INFO persistence` from your server; note uptime, `connected_clients`, both fragmentation-relevant memory lines, and `evicted_keys`.
2. `CONFIG GET` `maxclients`, `maxmemory`, `maxmemory-policy` and `slowlog-log-slower-than`; write your connection budget (copies × pools + workers + subscribers + you) against the live cap.
3. `SLOWLOG RESET`, confirm `SLOWLOG GET` is empty, then `LATENCY LATEST`; record both baselines honestly (empty is a reading).
4. Poll `evicted_keys` twice ten minutes apart of your own activity (or note a delta of 0 with its interval stated) and phrase the result as a rate with a birthday.

**Done when** the four INFO sections are captured with uptime attached, the budget sums every claimant class against the live-read cap, both baselines are recorded as found, and the eviction sentence names a delta and an interval.

## Before moving on
<!-- bite: 5a96e33e-8136-4693-8671-4c91c03221c5 -->

You are ready for the next note when you can, without looking:

- name the four dials and the `INFO`/`CONFIG` commands that read each;
- budget connections per copy against a live-read ceiling, subscribers included;
- rank command shapes by daily total and phrase evictions as deltas with intervals.

**Recap:** operate the dials — memory against cap, clients against `maxclients`, commands against a justified slow threshold, counters against their birthdays — reading the live panel, ranking by total time, and alarming on deltas. The server reports honestly; the operator's job is dividing by uptime and comparing like with like.

**Previous:** [[databases/engines/redis/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/redis/10-from-a-backend|10 — From a Backend]]. The instrumented server meets application code: client libraries, pools, cache-aside done honestly, and migrations for a store with no schema to migrate.

## Related
<!-- bite: 0dbc6e45-f597-4d3a-8e47-ae8f9ab8b5d4 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], for budgets and slow-query discipline as ideas.
- Eviction measured at the cap: [[databases/engines/redis/06-how-it-stores-data|06 — How It Stores Data]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 4f9a932b-18c6-45b0-80ff-a1a6e603285a -->

**Level:** Intermediate. Lesson 09 of the Redis subject. Covers the `INFO` sections and live `CONFIG GET` reads, connection budgeting against the server ceiling, slow-log threshold discipline with total-time ranking, and honest handling of fragmentation ratios and since-start counters. Folded from the former NoSQL reference section 4.8's eviction-policy operating advice and section 4.1's single-threaded framing (extended here into queue terms), credited to the theory counterpart [[databases/35-operating-a-database-1|Operating a Database]] for the budget/threshold discipline; the reference carries no `INFO`/slow-log instrument section, so the panel shapes are this subject's own, verified where stated. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): `CONFIG GET maxclients` answering 10000, `connected_clients` 3, `keyspace_hits` 48 and `keyspace_misses` 3 across the checks, `SLOWLOG RESET` OK with an empty `SLOWLOG GET`, an empty `LATENCY LATEST`, and fragmentation ratios 3.84 near-empty and 1.68 under fill were reproduced there and are labelled scratch. The 1000-command slow set and the A/B/C total-time shapes are Python models asserted in `scripts/diagrams/db_engines_redis.py`; a deliberately slow command could not be manufactured on scratch (`DEBUG SLEEP` refused without the debug command enabled) and is queued for the first live operating run. Client pooling behaviour in production shapes is queued with lesson 10.
