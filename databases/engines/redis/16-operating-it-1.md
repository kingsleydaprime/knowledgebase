---
id: eb9a88cf-f568-4793-a15d-a2492fc6e820
---

# Operating It 1: INFO, Connections, Slow Commands and Memory

**Operating Redis is watching four dials — memory against its cap, connections against `maxclients`, commands against the slow threshold, and counters against their own start times — and acting before the single thread becomes the queue.**

## Before you start
<!-- bite: 0688ff00-ed30-4e34-a275-6069547bbb3f -->

You need:

- the configured server of [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] and [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] (snapshots or AOF on, a stated `maxmemory` you chose);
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

Think of the server as the one-clerk counter from [[databases/engines/redis/04-querying-1|lesson 04]], now with a dashboard: a queue-length lamp (connected clients), a counter-edge ruler (memory against cap), a slow-slip tray (the slow log) where any slip the clerk spent too long on gets pinned, and a ledger of everything thrown off the counter since opening (evictions, hits, misses). Operating is glancing at the dashboard often enough that the tray never surprises you at lunch.

**Where the picture stops working.** Dashboards in shops do not reset their ledgers at midnight or change meaning under load. Server counters do both — since-start totals and load-shaped ratios — so the operator's skill is dividing by uptime and comparing like with like, which the worked examples practise.

## Where we stopped
<!-- bite: 9aebbdd6-1f93-49cd-a636-255410e49cd9 -->

[[databases/engines/redis/14-backups-and-recovery-1|Lesson 14]] ended with verified restores: a 149-byte snapshot counted true in a fresh server, and an AOF folder restarted to exact contents. The data is safe against process death at the priced windows. What remains is the slower danger — the server degrading in place: memory filling toward the cap, clients queuing, one command shape eating the thread. This lesson instruments exactly that.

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

Every app copy pools its own connections, so the server sees copies times pool size, plus workers, plus subscribers ([[databases/engines/redis/18-from-a-backend-1|lesson 18]] parks one per process), plus your `redis-cli` sessions. The budget is stated arithmetic against the live-read cap: at the scratch-read `maxclients` of 10000, twenty copies pooling 100 each claim 2000, leaving 8000 headroom — comfortable, and exactly the kind of headroom that evaporates when someone raises a pool "just in case" times twelve copies. Pools are per process ([[databases/engines/redis/18-from-a-backend-1|lesson 18]] prices the backend side); the server's ceiling is shared. Budget before scaling copies, and count the parked subscriber connections everyone forgets.

## 3. Slow commands: thresholds and total time
<!-- bite: ff9335e1-86aa-466b-b026-e5638a380a8f -->

The slow log records commands slower than `slowlog-log-slower-than` microseconds, newest remembered up to `slowlog-max-len`. On scratch, `SLOWLOG RESET` answered OK and `SLOWLOG GET` then answered an empty list — a verified baseline, and a boundary: making a deliberately slow command on purpose was refused there (`DEBUG SLEEP` needs the debug command enabled), so the duration sets below are modelled, labelled as such, the way the theory lesson models its slow-query sets. The discipline is the theory's: pick a threshold you can justify (100 ms in the model), count what meets it, then rank shapes by total time — per-call milliseconds times calls per day — because the rarest slowest call is rarely the day's thief. `LATENCY LATEST` complements the log with per-event latency maxima; on the idle scratch server it answered an empty list, which is itself a reading (nothing has spiked yet).

## 4. Memory readings: fragmentation and eviction deltas
<!-- bite: 2d2ff022-16a6-4734-93de-9ef744fd6f5c -->

`INFO memory` reported on scratch: near-empty, `used_memory_human` 2.46M with `mem_fragmentation_ratio` 3.84; under the [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]] fill, 10.00M used with ratio 1.68. The ratio is resident over attributed bytes — allocator weather that moves with load (worked example 4 prices the division shape on stated model bytes). Operating rules: compare ratios at similar load; alarm on dataset growth against the cap and on eviction deltas between polls, not on the ratio's value; and remember `evicted_keys` counts since process start ([[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]'s 1047 carried an earlier birthday). `INFO stats` hit/miss counters (scratch: `keyspace_hits` 48, `keyspace_misses` 3 across the checks) similarly need uptime division before they mean a rate — the hit ratio near-empty is a property of the checks run, not of your traffic.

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

## Before moving on
<!-- bite: 264031bc-49e1-4813-a759-9d8c9d462a11 -->

You can read INFO, budget connections, find slow commands and read memory. **Next:** [[databases/engines/redis/17-operating-it-2|17 — Operating It 2: INFO, Connections, Slow Commands and Memory, Worked]], which reads them on real numbers: a connection budget, a slow log and a memory report.

## Related
<!-- bite: 4350bca4-eb09-4527-bca3-94067208445d -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], for budgets and slow-query discipline as ideas.
- Eviction measured at the cap: [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: f33d1465-ab5b-4a17-9452-bd9c4bed7693 -->

**Level:** Intermediate. Part of the Redis subject, part 1 of 2 on operating it. Covers the `INFO` sections and live `CONFIG GET` reads, connection budgeting against the server ceiling, slow-log threshold discipline with total-time ranking, and honest handling of fragmentation ratios and since-start counters. Folded from the former NoSQL reference section 4.8's eviction-policy operating advice and section 4.1's single-threaded framing (extended here into queue terms), credited to the theory counterpart [[databases/35-operating-a-database-1|Operating a Database]] for the budget/threshold discipline; the reference carries no `INFO`/slow-log instrument section, so the panel shapes are this subject's own, verified where stated. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): `CONFIG GET maxclients` answering 10000, `connected_clients` 3, `keyspace_hits` 48 and `keyspace_misses` 3 across the checks, `SLOWLOG RESET` OK with an empty `SLOWLOG GET`, an empty `LATENCY LATEST`, and fragmentation ratios 3.84 near-empty and 1.68 under fill were reproduced there and are labelled scratch. The 1000-command slow set and the A/B/C total-time shapes are Python models asserted in `scripts/diagrams/db_engines_redis.py`; a deliberately slow command could not be manufactured on scratch (`DEBUG SLEEP` refused without the debug command enabled) and is queued for the first live operating run. Client pooling behaviour in production shapes is queued with [[databases/engines/redis/18-from-a-backend-1|lesson 18]].
