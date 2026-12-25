---
id: c38f798d-22d2-4322-9192-4cc0fd67c2f7
---

# Operating It

**Operating MongoDB is running the server within stated budgets — connections, cache, query time — and reading its counters often enough to change a setting or an index before users change their minds about you.**

## Before you start
<!-- bite: c17b8266-d18d-4890-a2eb-dc1b81ca6f41 -->

You need:

- the indexes from [[databases/engines/mongodb/05-indexes|05 — Indexes]], whose keep-or-drop verdicts this lesson finally audits;
- the theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for budgets, slow-query discipline and keeping indexes honest. This lesson teaches MongoDB's operating instruments, and links back instead of repeating the theory.

**After this lesson you will be able to:**

1. state a connection budget from stated caps and pool sizes, in both directions of overflow;
2. turn a profiler threshold into a slow-query count, and rank query shapes by total time;
3. read modelled index access counters, and state why a zero is a prompt rather than a verdict;
4. name the operating mistakes that take this engine down, before they take yours.

**How to study it:** predict budgets, threshold counts and rankings before each example. No server ran while writing, so instrument readings here are modelled datasets asserted in Python, and the commands are shapes to point at your first live server.

## What operating MongoDB is
<!-- bite: 61b1d400-de0c-402c-b31a-be22d2b3eeeb -->

A server that answered correctly at teaching scale must also answer at rush hour, so which budgets, thresholds and counters tell you it is bending before it breaks? The instruments are the server's own reports: status and statistics commands for sizes and connections, a profiler for slow operations, and per-index access counters for keep-or-drop verdicts. None of them tune anything by being read; each reading ends in one of three acts — accept the budget, change the setting, or change the query or index the counter indicted.

## Think of it like this
<!-- bite: 632df512-837d-4866-b88c-edf15c667875 -->

Think of operating as Mama watching three dials at the counter during the rush: how many customers are inside, how long the current order is taking, and which menu cards the kitchen keeps reaching for. A dial alone changes nothing; the cook glancing at all three decides whether to open a second till, call the slow dish by name, or retire a card nobody orders.

**Where the picture stops working.** Paper dials never reset themselves at midnight, and a kitchen card never reports it was touched zero times since the last restart. Counters that silently reset, thresholds that decide what counts as slow, and budgets multiplied by application copies are machinery above the picture's ceiling, and the worked examples count each.

## Where we stopped
<!-- bite: 015ebc96-c4ca-4dc5-aa20-4341bbf5115e -->

[[databases/engines/mongodb/10-backups-and-recovery|Lesson 10]] ended with modelled dumps, restores and oplog windows, each restore proven by counts to be taken live. The seed and its indexes stand ready: customer-compound and tags indexes declared in [[databases/engines/mongodb/05-indexes|lesson 05]], seven payments under unique references, and a teaching scale where nothing yet bends. This lesson bends the budgets on paper, with modelled datasets, before your live server bends them in fact.

## Terms used in this lesson
<!-- bite: b6b225d5-2351-4317-bb4a-58c2d0552a13 -->

1. **Connection budget**: This is the arithmetic of stated caps against pools per process, deciding how many copies may run before connections queue or fail.
2. **Profiler**: This is the server setting recording operations slower than a stated threshold for later reading.
3. **Slow threshold**: This is the stated duration, here modelled at 100 milliseconds, at or over which an operation counts as slow.
4. **Index stats**: This is the per-index access counting, reported per collection, used to audit which declared indexes earn their keep.
5. **Working set**: This is the data and indexes actively in use, sized against the configured cache in [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]]'s terms.

## 1. Budgets first: connections and cache
<!-- bite: 5e7f6a95-c1f6-4e97-a185-a6d5441d4954 -->

The instruments, as shapes to run live: `db.serverStatus()` for connections and memory reporting, `db.stats()` and collection statistics for sizes, and the current-operation view for what is running now. Read them against budgets you state before reading, or the numbers have nothing to be compared with.

Two modelled budgets organise this lesson. Connections: this subject states a server cap of 500 as a lesson modelling choice, never as a default claim, and [[databases/engines/mongodb/12-from-a-backend|lesson 12]] spends the same cap from the application side. Cache: a stated 2048 megabytes of cache against a modelled working set of 1,600 megabytes of collections and 400 megabytes of indexes fits with 48 megabytes to spare — $1600 + 400 = 2000$, and $2048 - 2000 = 48$ — asserted in the diagram script. Grow the working set past the cache and evictions from [[databases/engines/mongodb/07-how-it-stores-data|lesson 07]] start taxing every pass; shrink the cap or multiply the copies and connections queue. Budgets are multiplication with consequences, which is why they are written down before the rush, not discovered during it.

## 2. The profiler: thresholds decide what slow means
<!-- bite: 132df56f-841e-4a03-91b6-e47b5626a3d6 -->

Enable profiling at a stated slow threshold, then read the recorded operations like a queue of named complaints:

```javascript
db.setProfilingLevel(1, { slowms: 100 })
db.system.profile.find().sort({ ts: -1 }).limit(20)
```

The threshold is an editorial decision dressed as a setting. At 100 milliseconds, worked example 2's modelled thousand queries yield 7 slow ones; move the threshold and the yield moves with it, while the underlying queries sit unchanged. The durable discipline is ranking: group the slow record by query shape and sum durations per shape, because one 900-millisecond outlier in a day of ten thousand daily calls can matter less than a 50-millisecond shape called ten thousand times. Worked example 3 counts that ranking on stated shapes. In production the profiler itself costs a little per operation and grows a collection of evidence; enable it deliberately, read it on a cadence, and clear or cap it by your own policy.

## 3. Index counters: keep, drop, or investigate
<!-- bite: 06a4fe44-0dea-4fca-858c-cc2f52048387 -->

Per-collection index statistics, read through an aggregation over the index-stats view, report accesses since the server last started:

```javascript
db.orders.aggregate([{ $indexStats: {} }])
```

Zero accesses in the window is a prompt, not a verdict, for two reasons this lesson repeats until it sticks. Counters reset on restart, so a quiet window may be a young server. And an index protecting a rare but vital path — a uniqueness guard, a nightly report — may earn its keep at zero accesses most days. Worked example 4 models four counters, two of them zero, and states the honest next act: investigate the zero, check the window's age, and only then drop. Dropping and recreating to test is cheap at teaching scale and is the live habit to build, on labelled scratch copies rather than the evening's only server.

## Worked example 1: the connection budget, both directions
<!-- bite: db1ad821-0be6-4584-bbcb-6e0c49a13fa9 -->

**Formula.** Claimed $=$ copies $\times$ pool size per copy, summed over process kinds; headroom $=$ stated cap $-$ claimed, and copies at the cap solve claimed $=$ cap.

**Knowns:** a stated modelling cap of 500 connections. Each app copy pools 50, and one worker pools 50.

**Want:** claims at 3, 9 and 10 copies, with headroom at 3 $= ?$

## Worked example 1 continued: the connection budget, both directions
<!-- bite: 763f0236-c099-4917-af37-30713396a4b5 -->

**Put in the values:** at 3 copies, $3 \times 50 + 50 = \mathbf{200}$ claimed, headroom $500 - 200 = \mathbf{300}$. At 9 copies, $9 \times 50 + 50 = \mathbf{500}$, exactly the cap. At 10 copies, $10 \times 50 + 50 = \mathbf{550}$ asked of 500, so the excess queues, waits or fails according to the driver's ruled behaviour — the arithmetic only proves the budget ends there. Cap and pool sizes are lesson-stated modelling choices asserted in Python, not server defaults; [[databases/engines/mongodb/12-from-a-backend|lesson 12]] re-spends the same 500 from the client side. The budget's job is to be exceeded on paper first.

![Connections claimed against a stated cap of 500: 200 at three copies, 500 at nine, 550 asked at ten, modelled config.](images/mongo-09-connection-budget.svg)

## Worked example 2: a threshold turns durations into a slow count
<!-- bite: 1939af17-095e-4a2f-856a-c8d5a40b311b -->

**Formula.** Slow count $= |\{d : d \ge \text{threshold}\}|$ over the modelled durations; slow total $= \sum$ of those durations.

**Knowns:** a modelled set of 1,000 queries: 993 at 5 milliseconds, plus slow durations 120, 250, 400, 150, 900, 180 and 300 milliseconds. Threshold $100$ milliseconds.

**Want:** slow count and slow total $= ?$

## Worked example 2 continued: a threshold turns durations into a slow count
<!-- bite: 0eebefde-6a20-4bd1-967e-4e203c598766 -->

**Put in the values:** durations at or over 100 are the seven listed: count $\mathbf{7}$, total $120 + 250 + 400 + 150 + 900 + 180 + 300 = \mathbf{2300}$ milliseconds. The other 993 fall under the threshold and vanish from the slow record, however real their 5-millisecond cost is in aggregate — the threshold's editorial effect in miniature. Try the sensitivity in your head: at a 200-millisecond threshold the count falls to the durations of 250, 400, 900 and 300, which is 4. Same queries, different diary. These durations are a Python dataset, not a profiler capture; the method transfers unchanged to your first live `system.profile` read.

![Profiler threshold on the modelled query set: 7 of 1000 queries at or over 100 milliseconds, totalling 2300 milliseconds.](images/mongo-09-profiler.svg)

## Worked example 3: rank by total time, not by the slowest call
<!-- bite: 92152ba8-b39b-4384-b0c6-7bab025b18f8 -->

**Formula.** Daily total per shape $=$ calls $\times$ milliseconds per call, divided by 1,000 for seconds; rank descending by that total.

**Knowns:** three modelled shapes: A, 500 milliseconds over 200 calls; B, 3 milliseconds over 100,000 calls; C, 50 milliseconds over 10,000 calls.

**Want:** each shape's daily seconds, and the ranking $= ?$

## Worked example 3 continued: rank by total time, not by the slowest call
<!-- bite: 3a09b428-d7c9-4132-b448-7da35bf5ee76 -->

**Put in the values:** A totals $500 \times 200 / 1000 = \mathbf{100}$ seconds. B totals $3 \times 100000 / 1000 = \mathbf{300}$ seconds. C totals $50 \times 10000 / 1000 = \mathbf{500}$ seconds. Ranking by total: **C, B, A** — the reverse of ranking by single-call slowness, where A looks worst and B invisible. Optimisation effort follows the ranking: shaving shape C pays fifty times A's entire daily cost, per millisecond saved. Shapes are modelled illustrations of the profiler method; your live profile groups durations the same way.

![Total seconds per day by modelled query shape: C leads at 500, then B at 300, then A at 100, rank by total not by mean.](images/mongo-09-total-time.svg)

## Worked example 4: index counters and the honest zero
<!-- bite: da35bf5e-6145-42ea-a28d-763ad98922a0 -->

**Formula.** Zero-access indexes in a window $=|\{i : \text{accesses}(i) = 0\}|$; each zero triggers investigation, and counters date from the last restart.

**Knowns:** modelled window accesses: orders-customer-created 1,200; dishes-tags 450; orders-status 0; dishes-price 0.

**Want:** the zero set, with its verdict $= ?$

## Worked example 4 continued: index counters and the honest zero
<!-- bite: c8dacf7f-7a9e-47c9-907c-f6b1e932b6a0 -->

**Put in the values:** the zero set is **orders-status and dishes-price, 2 indexes**. The honest verdict is not "drop both" but "investigate both": when did this window start, which questions were expected to use them, and is a rare-path job among their duties? The customer-compound and tags indexes are visibly earning declared questions, at 1,200 and 450 modelled accesses. All four counters are a Python model of one window; on a live server the same reading follows a restart-aware caveat, and drop decisions additionally re-run the questions the index was declared for, as [[databases/engines/mongodb/05-indexes|lesson 05]]'s practice set up.

![Modelled index access counters in one window: 1200 and 450 earned, two zeros prompting investigation rather than instant drops.](images/mongo-09-index-stats.svg)

## Common pitfalls
<!-- bite: 19b22e6c-d098-4937-82c8-79e9b594b30f -->

1. **Copying modelled caps as defaults.** The 500-connection cap and pool sizes here are stated modelling choices. Your server's actual limits are a settings read, and confusing the two budgets the wrong number.
2. **Leaving the profiler threshold at a slogan.** A threshold nobody justified filters the evidence before you see it. State the number, review its yield, and adjust on purpose.
3. **Dropping indexes on a young window's zero.** Counters reset on restart. Date the window, check expected questions, then decide.
4. **Letting the profile collection grow unread.** Evidence nobody reads is cost without benefit; cap it by policy and read it on a cadence.
5. **Multiplying pools by copies without telling the server side.** Every process is a pool; copies multiply claims exactly as worked example 1 counts, whether or not anyone wrote the budget down.
6. **Tuning by single-call anecdotes.** The slowest call of the day is usually not the largest daily cost. Rank by total time, as worked example 3 counts.

## Limits: where operating bends
<!-- bite: e21c2c2c-a772-41cf-a2ab-60485a10f659 -->

- **Every reading here is a modelled dataset.** Budgets, durations and counters are Python assertions teaching the method; your live status, profile and index-stats reads replace them wholesale.
- **Counters have windows and resets.** A zero-access verdict without a window age is a guess wearing a number.
- **Thresholds edit reality.** Slow records show what the threshold admits; aggregate cost below it remains the profiler method's blind spot, covered here by the total-time ranking habit.
- **Cache arithmetic is only as good as its sizes.** The 2,048-megabyte fit is a stated model over stated megabytes; measure your working set before trusting its headroom of 48.

## Check your understanding
<!-- bite: aae7e8da-439b-4e79-a5a2-c26401a10d6a -->

Try each one before you open the answer.

1. <!-- q: exact id="60aed97b" answer="200" -->
   Against a stated cap of 500, three app copies pooling 50 plus a worker pooling 50 claim how many connections?

   <details><summary>Answer</summary>

   200. $3 \times 50 + 50 = 200$, leaving 300 headroom, and 9 copies with the worker reach exactly 500 on the model.
   </details>

2. <!-- q: mcq id="bd83c8aa" -->
   A profiler at a 100-millisecond threshold records 7 slow operations from a modelled 1,000. What does lowering the threshold to 5 milliseconds mainly change?

   - [ ] The queries themselves become faster
   - [x] Which operations count as slow, and therefore what the profile record shows
   - [ ] The connection budget
   - [ ] The cache size

   <details><summary>Answer</summary>

   The threshold is editorial. Worked example 2's 993 five-millisecond calls are invisible at 100 and would flood the record at 5, with no query changing speed.
   </details>

3. <!-- q: open id="ebbb0597" -->
   Rank shapes A, B and C from worked example 3 by daily total, and say why the slowest single call does not lead.

   <details><summary>Answer</summary>

   Model answer: C at 500 seconds, B at 300, A at 100, from calls times milliseconds. A's 500-millisecond calls are rare enough that their daily total trails C's moderate calls ten thousand strong.
   </details>

4. <!-- q: exact id="44fb6542" answer="2" -->
   In worked example 4's modelled window, how many indexes show zero accesses?

   <details><summary>Answer</summary>

   2: orders-status and dishes-price. The verdict attached is investigate, because counters reset on restart and rare-path indexes can sit at zero honestly.
   </details>

5. <!-- q: mcq id="1bee6ee5" -->
   What is the first honest act on seeing a zero-access index?

   - [ ] Drop it immediately to save writes
   - [x] Investigate: date the window and check which questions it was declared for
   - [ ] Raise the profiler threshold
   - [ ] Add a second index beside it

   <details><summary>Answer</summary>

   A zero in an undated window proves little. Establish when counting started and whether a rare job depends on the index before any drop, exactly as worked example 4 states.
   </details>

## Check your understanding: worked problems
<!-- bite: 53346e00-f284-4af8-98c2-f13391de36f3 -->

Fresh budgets, same instruments. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="5eed58d3" answer="3" -->
   A modelled profiler set holds 500 durations: 497 at 5 milliseconds and three at exactly 100 milliseconds. At a threshold of 100 or over, the slow count is?

   <details><summary>Answer</summary>

   3. Durations meeting $d \ge 100$ are the three threshold values; the 497 short calls stay below the diary line.
   </details>

2. <!-- q: exact id="d1b45490" answer="350" -->
   Six app copies pool 50 each and a worker pools 50, against the stated cap of 500. How many connections are claimed?

   <details><summary>Answer</summary>

   350. $6 \times 50 + 50 = 350$, with 150 of the stated cap remaining on the model.
   </details>

3. <!-- q: open id="126e1f90" -->
   A shape runs 20 milliseconds, 25,000 times a day. Compute its daily total in seconds and say what ranking question it answers.

   <details><summary>Answer</summary>

   Model answer: $20 \times 25000 / 1000 = 500$ seconds a day, tying worked example 3's leader. It answers where optimisation effort pays most, which single-call rankings cannot.
   </details>

4. <!-- q: open id="7afa25a5" -->
   Your index window began at a restart one hour ago and a price index shows zero. State the investigation before any drop decision.

   <details><summary>Answer</summary>

   Model answer: the window is one hour young, so zero proves at most one quiet hour. Check whether price questions exist, when they run, and what the counter says after a representative period, before dropping anything.
   </details>

## Practice: run the instruments
<!-- bite: 1e3a6385-8987-4023-884d-85b19828c43c -->

1. Write your lesson budgets first: a stated connection cap, a pool size per planned copy, and a cache size; then claim against them copies at model counts 3, 9 and 10.
2. Enable the profiler at a stated threshold on a scratch copy, run the lesson queries, and read the slow record against worked example 2's count shape.
3. Rank your recorded shapes by total time and write the top shape's daily seconds beside worked example 3's method.
4. Read index access counters for your declared indexes, date the window, and write keep-or-investigate beside each zero.

**Done when** your budgets are written before your readings, your slow count names its threshold, your ranking is by total seconds, and every zero-access index carries an investigation note instead of a drop order.

## Before moving on
<!-- bite: b37a849d-c716-40d1-901d-18fc9768f297 -->

You are ready for the next note when you can, without looking:

- multiply copies and pools into claims against a stated cap, in both directions;
- turn durations and a threshold into a slow count, and shapes into a total-time ranking;
- read an index zero as a dated prompt, never an instant verdict.

**Recap:** operating is budgets written before readings: 200 claimed connections at three modelled copies against a stated 500, 7 slow of 1,000 modelled queries at a stated 100-millisecond line totalling 2,300 milliseconds, rankings that put the frequent shape first, and counters whose zeros demand a window age. Every dataset here is a Python model for your first live instruments.

**Previous:** [[databases/engines/mongodb/10-backups-and-recovery|10 — Backups and Recovery]].

**Next:** [[databases/engines/mongodb/12-from-a-backend|12 — From a Backend]]. The server-side budgets meet the client that spends them: driver pools, guarded updates in code, and migrations that respect locks and validators.

## Related
<!-- bite: f40dd620-4447-4196-8de7-35f9f016cc7e -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- The cache and journal machinery these budgets protect: [[databases/engines/mongodb/07-how-it-stores-data|07 — How It Stores Data]].
- Measured counterparts in the relational engine: [[databases/engines/postgresql/09-operating-it|PostgreSQL 09 — Operating It]], where settings, budgets and statement totals were read from a scratch server.
- Subject home: [[databases/engines/mongodb/index|MongoDB]].

## About this lesson
<!-- bite: 2633e596-c5d6-4d79-8d5b-382a884671bf -->

**Level:** Intermediate. Part of the MongoDB subject. Covers connection budgets against stated caps, cache fit against a modelled working set, profiler thresholds and slow counts, ranking query shapes by daily total time, and index access counters with restart-aware verdicts. Built on the PostgreSQL subject's lesson 11 operating shape and credited to the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]]; no stretch of the former NoSQL reference covers operating instruments, so its read-preference and write-concern passages from section 3.9 inform the budget framing here. Written, not run: a stated 500-connection budget claimed at 200, 500 and 550, a modelled 1,000-query set with 7 over a stated 100-millisecond line totalling 2,300 milliseconds, total-time shapes of 100, 300 and 500 seconds, two modelled zero-access indexes, and a 2,048-megabyte cache fit are Python models asserted in `scripts/diagrams/db_engines_mongodb.py`; every instrument reading is queued for a first live server on the pinned `mongo:7`.
