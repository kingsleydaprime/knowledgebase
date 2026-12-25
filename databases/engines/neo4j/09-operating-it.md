---
id: 4ef1ba23-1b18-454f-a144-4b761f050e1c
---

# Operating It

**Operating Neo4j is reading three instruments — query plans, query logs and cache counters — and one budget, connections, so that slowness is diagnosed from evidence rather than from vibes.**

## Before you start
<!-- bite: 9adb5433-b1e6-430e-a306-4e09cd42e00b -->

You need:

- the backups drill of [[databases/engines/neo4j/08-backups-and-recovery|08 — Backups and Recovery]];
- the theory counterpart first: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] owns operating discipline in the large. This lesson teaches Neo4j's operating panel — `PROFILE` plan reading, the slow query log, page-cache pressure and connection limits — and links back instead of repeating operations theory.

**After this lesson you will be able to:**

1. read a `PROFILE` plan's operator shapes and DB-hit story, modelled: label scan against index seek, expand, filter, aggregate;
2. apply a stated slow-query threshold and say which modelled queries land in the log;
3. read page-cache pressure as hit arithmetic ($750$ of $1000$ in the model) and name its remedy honestly;
4. budget connections from the server side — copies times pools plus workers against a stated limit — ready for [[databases/engines/neo4j/10-from-a-backend|lesson 10]]'s backend side.

**How to study it:** every operator name, threshold spelling and counter here is written-not-run with stated model numbers. Predict DB hits and log verdicts before reading them; the Python model asserts the arithmetic.

**Written-not-run honesty for this whole subject:** no `neo4j:5` image was present in the local `docker images` list when these lessons were written, and nothing was pulled or installed. Every Cypher reply, Browser result, driver shape and server output below is therefore labelled **written-not-run** and modelled in Python in `scripts/diagrams/db_engines_neo4j.py`, which asserts the canonical seed counts before drawing. Where a later sentence says a count or a path length, that number comes from that model, never from a quoted server run.

## What operating Neo4j is
<!-- bite: fb67cd5b-ab3d-400e-9fda-0d718d8e3efe -->

The graph is seeded, indexed, transactional and backed up — what do you watch at 2 a.m. when a query slows, the cache thrashes, or connections run out? `PROFILE <query>` prefixes a forecast of the plan the query will run, with per-operator row and database-hit counts: a label scan leaning on every dish looks different, in that printout, from an index seek touching one. The **slow query log** records statements crossing a stated duration threshold, turning "the evening report hung" into named queries with durations. The **page cache** ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]) reports hits against misses, and its pressure announces itself as a falling hit rate long before it becomes user-visible pain.

This is the Mama Put graph under its operator's eyes, all instruments labelled written-not-run: operator shapes and hit counts modelled from the seeded graph ($6$ dishes scanned against $1$ sought, $750$ hits in $1000$ accesses), thresholds stated as $2$ seconds for the teaching model, and connection limits budgeted against a stated server ceiling of $1000$. The host lesson's discipline carries the specifics: name the instrument, read the number, change one thing, re-read.

## Think of it like this
<!-- bite: 83848c73-7bb1-42ed-97a8-9737fa313d72 -->

Think of the server room as Mama Put's kitchen at the dinner rush, with three dials on the wall. The `PROFILE` dial shows, for one dish ticket, the route the cook will walk: fetch every menu card from the drawer (scan), or pull the one filed card (seek), then follow strings outward. The slow-log dial is the kitchen's complaints book, only tickets slower than the agreed two minutes get written in it — this subject's threshold — so the book stays short and readable. The cache dial shows how often the cook found ingredients already on the bench instead of returning to the store-room shelves.

**Where the picture stops working.** Kitchen dials are read by eyes in the room, at human speed, with the rush audible. Server instruments are counters in logs and metrics endpoints, sampled by tools, and a dial's number without its baseline ("$750$ hits of $1000$ — good or bad against last Tuesday?") teaches nothing. The worked examples therefore always pair the number with its comparison: seek against scan, logged against threshold, claimed against ceiling.

## Where we stopped
<!-- bite: 537409f2-315c-4f0c-9357-bc65b9e61fd6 -->

[[databases/engines/neo4j/08-backups-and-recovery|Lesson 08]] ended with the graph protected: dumped, restored under a second name, verified at $26$ nodes and $23$ relationships. This lesson operates that same graph — plans read, slow queries caught, cache watched, connections budgeted — before [[databases/engines/neo4j/10-from-a-backend|lesson 10]] hands the panel to application code.

## Terms used in this lesson
<!-- bite: 95025aac-3bf8-41ea-bf94-839aba9387cc -->

1. **PROFILE**: This is the plan-prefixing keyword: `PROFILE MATCH …` prints the operator tree the query will run, with rows and database hits per operator (modelled here).
2. **Operator**: This is one step of a query plan, such as a label scan, an index seek, an expand along relationships, a filter, or an aggregation.
3. **DB hits**: This is the modelled count of record-access operations an operator performs, the unit that separates a seek (one) from a scan over a whole label.
4. **Slow query log**: This is the log of statements crossing a stated duration threshold, with their durations, the complaints book of the server.
5. **Page-cache pressure**: This is the state where the working set exceeds cache memory, read as a falling hit rate against accesses.

## 1. Reading PROFILE: operators, rows and DB hits
<!-- bite: 19c60dce-26e3-4e22-9d0d-1824cf63f47c -->

Prefix any query with `PROFILE` and Neo4j prints the plan it will execute as an operator tree, each node annotated with rows produced and DB hits (database hits: record accesses) spent. The shapes this subject models, written-not-run spellings for the 5.x planner:

```cypher
PROFILE MATCH (d:Dish {name: 'Jollof rice'}) RETURN d.priceNaira
PROFILE MATCH (o:Order)-[r:CONTAINS]->(d:Dish)
WHERE o.status <> 'cancelled'
RETURN d.name, sum(r.quantity * r.priceNaira) AS takings
```

Read top-down as the walk's invoice: a `NodeByLabelScan` over Dish touching $6$ entries against a `NodeIndexSeek` touching $1$; an `Expand` following chains ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]) whose hits scale with degree, not graph size; a `Filter` spending rows to keep live orders; an `Aggregate` producing the grouped sums. The lesson-03 report's invoice — scan, expand, filter, aggregate — is worked example 1. Operator names on your live server may be spelled by a newer planner; the counts are the story, and they are modelled here.

## 2. The slow query log: a threshold and a short book
<!-- bite: 3f002e0a-d4ef-4d07-b484-fdc3c725bdd5 -->

Set a duration threshold (teaching value here: $2$ seconds; the configuration spelling, written-not-run, is queued for the first live panel read) and every statement slower than it is written to the query log with its duration and text. Below threshold, silence — by design. The log's virtue is brevity: on a healthy evening it stays nearly empty, and when the report job starts landing in it, the entries name the exact statements (often [[databases/engines/neo4j/03-querying|lesson 03]]'s unindexed or unbounded patterns) to take to `PROFILE`.

```text
threshold (stated model)    2.0 s
modelled 2.5 s query        logged
modelled 0.4 s query        silent
```

A threshold is a policy, not a fact of nature: too low and the book becomes the haystack; too high and the first complaint is a user. This subject states $2$ s, logs one modelled offender against it, and carries the habit to [[databases/engines/neo4j/10-from-a-backend|lesson 10]]'s backend alarming.

## 3. Page-cache pressure: hits against accesses
<!-- bite: 72d2c230-bd38-4a9e-9f62-f0ba65b66032 -->

[[databases/engines/neo4j/06-how-it-stores-data|Lesson 06]]'s cache, watched: accesses counted, misses counted, hits derived by subtraction, and the hit rate as their ratio. The stated model here — $1000$ accesses, $250$ misses, $750$ hits, a $75$ percent hit rate — is healthy-shaped arithmetic, and its pressure story is the trend: the same graph, a squeezed cache, and the misses climb while accesses hold still. Nothing about the graph changed; the bench got smaller than the day's ingredients.

Remedies, in the host lesson's order: confirm the working set really grew (queries changed? data grew?), then give the cache memory sized to the working set, then re-read the rate. Pattern heroics against a starved cache only move the pain between dials — worked example 3 prices the subtraction that tells you which dial is lying.

## 4. Connections: the budget every copy spends
<!-- bite: 6d8266c9-7be1-4b7f-b0f1-24444d54a11f -->

A server accepts a stated maximum of simultaneous connections (teaching ceiling here: $1000$, configuration-shaped and live-read in your own panel). Every application copy's pool spends against it, every worker pool too, and [[databases/engines/neo4j/10-from-a-backend|lesson 10]]'s backend sum is this section seen from the other side of the wire. The modelled claim: $4$ copies pooling $50$, plus one worker pooling $50$, claims $250$ — headroom $750$ against the ceiling, comfortable until a scaling change multiplies copies and discovers the sum at the worst hour.

Operating rule, carried from the host subject: write the budget where scaling decisions are made, re-derive it per copy added, and treat "the pool felt innocent" as the finding that precedes the outage. `PROFILE` tells you what a query costs; the connection budget tells you how many costs can queue at once.

## Worked example 1: scan against seek, in DB hits
<!-- bite: 71dae14c-b661-442e-aed4-f938f83d6589 -->

**Formula.** Modelled DB hits: label scan over Dish $= 6$ dish entries; index seek on name $= 1$. Difference $= 5$.

**Knowns:** six seeded dishes; the name index of [[databases/engines/neo4j/04-indexes|lesson 04]] declared. Operator shapes written-not-run; hit counts asserted by the model.

**Want:** both hit counts and the difference $= ?$

## Worked example 1 continued: scan against seek, in DB hits
<!-- bite: bccfbc37-bd12-4fd1-863a-d0f82615c87c -->

**Put in the values:** Scan invoice: pull every dish entry, test name, keep one:

$$\text{DB hits (scan)} = \mathbf{6}$$

Seek invoice: pull the name index entry, follow to its dish:

$$\text{DB hits (seek)} = \mathbf{1}$$

$$6 - 1 = \mathbf{5 \text{ DB hits saved}}$$

The plan tree's top operator changes shape (scan against seek) and its hit counter drops by the modelled $5$. Scale the label to a real menu and the same subtraction is the difference between a report that breathes and lesson 09's slow log filling up — which is why the tree, not the elapsed time, is the first thing read.

![A flow shows modelled PROFILE operators scanning dishes, expanding relationships, filtering cancelled orders and aggregating takings.](images/neo-09-profile-operators.svg)

## Worked example 2: the threshold verdicts
<!-- bite: bf4f532f-1fec-4bea-84e2-ebcca53f46cd -->

**Formula.** Logged iff duration $>$ threshold. Threshold (stated) $= 2.0$ s; modelled durations $2.5$ s and $0.4$ s.

**Knowns:** the teaching threshold of section 2, applied to two modelled query durations.

**Want:** each verdict $= ?$

## Worked example 2 continued: the threshold verdicts
<!-- bite: 60f9d151-d27b-4dfb-a212-74ea2600b4b1 -->

**Put in the values:** First query: $2.5 > 2.0$, so it is **logged** — one entry with duration and text for `PROFILE` to explain next.

Second query: $0.4 > 2.0$ is false, so it is **silent** (no entry).

$$\mathbf{1 \text{ logged, } 1 \text{ silent}}$$

The book stays short precisely because most evening queries live under $2$ s. When entries appear nightly, lower the threshold only after profiling the logged statement — the log names suspects, `PROFILE` proves them, and the index or pattern fix ([[databases/engines/neo4j/03-querying|lesson 03]]–[[databases/engines/neo4j/04-indexes|lesson 04]]) closes the case.

![A table shows a modelled 2.5 second query logged against a 2 second threshold while a 0.4 second query stays silent.](images/neo-09-slow-log.svg)

## Worked example 3: cache pressure in one subtraction
<!-- bite: 422e70f7-e5da-4a61-8629-043c590735bf -->

**Formula.** Hits $=$ accesses $-$ misses; hit rate $=$ hits $\div$ accesses. Model: $1000$ accesses, $250$ misses.

**Knowns:** stated teaching model over the seeded graph's walks ([[databases/engines/neo4j/06-how-it-stores-data|lesson 06]]'s smaller $120/20$ model scaled up).

**Want:** hits and hit rate $= ?$

## Worked example 3 continued: cache pressure in one subtraction
<!-- bite: 6cb4acad-386e-4edb-b63b-cb3896425d64 -->

**Put in the values:** Subtract once:

$$\text{hits} = 1000 - 250 = \mathbf{750}$$

Divide once:

$$\text{hit rate} = 750 \div 1000 = \mathbf{0.75}$$

Three quarters of accesses answered from memory; $250$ page loads paid to disk. Read against baseline, the story sharpens: yesterday's same workload at $950$ hits says today's cache or working set changed — and the remedy conversation (memory sized to the working set) starts from this subtraction, not from a feeling that the server "got slow".

![Bars show the modelled page cache with 750 hits against 250 misses in 1000 accesses.](images/neo-09-page-cache-pressure.svg)

## Worked example 4: the connection budget, server side
<!-- bite: ef173a37-da8e-4e59-b0ee-af4e03633039 -->

**Formula.** Claimed $=$ copies $\times$ pool $+$ worker pool $= 4 \times 50 + 50$; headroom $=$ stated ceiling $-$ claimed $= 1000 - 250$.

**Knowns:** stated server ceiling $1000$ (teaching model); $4$ app copies pooling $50$ each; $1$ worker pooling $50$.

**Want:** claimed and headroom $= ?$

## Worked example 4 continued: the connection budget, server side
<!-- bite: 0c4641fa-8b64-48a8-8cb9-0bd93ceabcf1 -->

**Put in the values:** Claimed:

$$4 \times 50 = 200, \qquad 200 + 50 = \mathbf{250}$$

Headroom:

$$1000 - 250 = \mathbf{750 \text{ connections spare}}$$

Comfortable — until copies double in a scaling change nobody re-budgeted: $8 \times 50 + 50 = 450$, then $16$ copies claim $850$, and the ceiling stops being trivia. The budget written before the copies (section 4) is the whole defence, and [[databases/engines/neo4j/10-from-a-backend|lesson 10]] reads the same sum from the code's side.

![A table budgets 250 claimed connections from four pools of fifty plus a worker against a stated limit of one thousand.](images/neo-09-connections.svg)

## Common pitfalls
<!-- bite: 3e05b1c7-936a-487f-bc5e-8e32f9517f3c -->

1. **Optimising elapsed time before reading the plan.** Times are machine-shaped weather ([[databases/engines/neo4j/01-installing-neo4j-and-connecting|lesson 01]]); operator hits are the portable invoice. `PROFILE` first, stopwatch second — worked example 1.
2. **Setting the slow-log threshold to zero "to be safe".** Then the log is the workload, and suspects hide in volume. A stated threshold ($2$ s here) keeps the book readable; profile what it catches.
3. **Calling a cache slow when the workload changed.** Hit rate is accesses against misses (worked example 3). A new unbounded walk ([[databases/engines/neo4j/03-querying|lesson 03]]) can halve the rate with the cache innocent.
4. **Sizing pools per copy, forgetting copies.** One pool of $50$ is innocent; sixteen copies claim $800$ plus workers (worked example 4). Budget the product, serverside.
5. **Quoting operator spellings as live fact.** Planner operator names here are modelled shapes for the 5.x line, written-not-run. Read your own server's tree and correct the spelling list from it.
6. **Watching one dial.** A slow query can be plan-shaped (scan), cache-shaped (misses) or queue-shaped (connections). This lesson's three instruments exist because the dials disagree informatively.

## Limits: where this lesson bends
<!-- bite: 64ac3370-9600-42fd-851a-8872c7a731e0 -->

- **All panel numbers are stated models.** DB hits, durations, cache counters and the $1000$ ceiling are teaching values asserted by arithmetic in the diagram script. Live counters replace them on first contact; the reading order does not change.
- **Only one slow-log threshold is taught.** $2$ s is a stated policy for this subject's seed scale. Production thresholds follow SLOs (service-level objectives) the host subject owns; the log's habit transfers whole.
- **Connection ceilings are configuration-shaped.** The $1000$ here is a stated assumption to price against, not a server default claimed from observation. Read your own limit before budgeting.
- **PROFILE explains one query at a time.** Fleet-wide pain needs aggregated metrics the host operations lesson owns. This lesson's panel is the per-query and per-pool evidence those metrics are built from.

## Check your understanding
<!-- bite: ed706545-fccb-4559-8321-1c47be2afd0b -->

Try each one before you open the answer.

1. <!-- q: mcq id="0b57210c" -->
   A PROFILE label scan over Dish against an index seek models DB hits as…

   - [x] 6 against 1, difference 5
   - [ ] 1 against 6, scans are cheaper
   - [ ] 0 against 0, hits are free
   - [ ] Hits are not shown by PROFILE

   <details><summary>Answer</summary>

   $\mathbf{6}$ scan against $\mathbf{1}$ seek — difference $5$, worked example 1.
   </details>

2. <!-- q: mcq id="ee58d94d" -->
   Against a stated 2.0 s threshold, a modelled 2.5 s query is…

   - [ ] Silent, logs store only errors
   - [x] Logged in the slow query log
   - [ ] Rejected by the server
   - [ ] Counted as a cache miss only

   <details><summary>Answer</summary>

   $2.5 > 2.0$: **logged**. A $0.4$ s query stays silent — worked example 2.
   </details>

3. <!-- q: mcq id="2188f625" -->
   1000 accesses with 250 misses model a hit rate of…

   - [ ] 0.25
   - [x] 0.75 (750 hits)
   - [ ] 1.00
   - [ ] 250 hits

   <details><summary>Answer</summary>

   Hits $= 1000 - 250 = \mathbf{750}$; rate $750 \div 1000 = \mathbf{0.75}$ — worked example 3.
   </details>

4. <!-- q: mcq id="7a220b79" -->
   Four copies pooling 50 plus a worker pooling 50 claim, against a stated 1000 ceiling…

   - [ ] 50 connections, headroom 950
   - [x] 250 connections, headroom 750
   - [ ] 1000 connections, no headroom
   - [ ] 400 connections, headroom 600

   <details><summary>Answer</summary>

   $4 \times 50 + 50 = \mathbf{250}$ claimed; $1000 - 250 = \mathbf{750}$ spare — worked example 4.
   </details>

5. <!-- q: mcq id="2adaf01e" -->
   The first instrument to read when a named query slows is…

   - [ ] The stopwatch
   - [x] PROFILE's operator tree and DB hits
   - [ ] The dump file
   - [ ] A bigger pool

   <details><summary>Answer</summary>

   The plan invoice: scan against seek, expand scale, filter rows — portable evidence before machine-shaped timings (section 1).
   </details>

## Check your understanding: worked problems
<!-- bite: af2ce1f7-3114-46e7-b558-71d5f6da064e -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="59bf5f0f" answer="600" -->
   A cache model records 800 accesses and 200 misses. How many hits?

   <details><summary>Answer</summary>

   600. $800 - 200 = \mathbf{600}$ — worked example 3's subtraction at fresh sizes.
   </details>

2. <!-- q: open id="cb84b46c" -->
   A PROFILE tree shows a NodeByLabelScan over a six-dish label for an exact-name lookup, while [[databases/engines/neo4j/04-indexes|lesson 04]] declared a name index. State the modelled DB-hit saving the seek would give and the first check.

   <details><summary>Answer</summary>

   Model answer: seek $1$ hit against scan $6$, saving $\mathbf{5}$ (worked example 1). First check why the planner scanned despite the declared index — pattern and property spelling against the index declaration shapes, [[databases/engines/neo4j/04-indexes|lesson 04]].
   </details>

3. <!-- q: open id="0ada9e3b" -->
   Threshold is a stated 2.0 s. Verdicts for modelled durations 3.1 s and 1.9 s?

   <details><summary>Answer</summary>

   Model answer: $3.1 > 2.0$ is **logged**; $1.9 > 2.0$ is false, so **silent** — worked example 2, fresh durations either side of the line.
   </details>

4. <!-- q: open id="c96ac571" -->
   Eight copies pool 50 each and one worker pools 50, against a stated ceiling of 1000. State claimed and headroom, and the operating lesson.

   <details><summary>Answer</summary>

   Model answer: claimed $8 \times 50 + 50 = \mathbf{450}$; headroom $1000 - 450 = \mathbf{550}$. Lesson: pools multiply per copy, so the budget is written before the copies are added (worked example 4).
   </details>

## Practice: read the panel
<!-- bite: 2855f51e-ff46-41ca-964a-9ce666081901 -->

1. PROFILE the by-name dish lookup and the live takings aggregation; predict scan $6$ against seek $1$ before reading either tree.
2. Apply the stated $2$ s threshold to three durations of your choosing and write the log verdicts before checking them.
3. Price a cache model of your own accesses and misses; state hits and hit rate, and one baseline you would compare against.
4. Write your backend's connection budget (copies, pools, workers) against your server's stated ceiling, subscribers and sessions included.

**Done when** the plan comparison reads 6 DB hits scanned against 1 sought, threshold verdicts split logged from silent at 2.0 s, the cache model reports 750 hits in 1000 accesses, and the connection claim totals 250 against a 1000 ceiling with the multiplication named.

## Before moving on
<!-- bite: ea3bed3b-79a5-4d83-b438-5e4619b92ed0 -->

You are ready for the next note when you can, without looking:

- read a plan tree as an invoice of operators and hits;
- verdict a duration against a stated threshold without hesitating;
- budget connections per copy and spot cache pressure in one subtraction.

**Recap:** `PROFILE` invoices a query by operator ($6$ scanned against $1$ sought in the model); the slow log catches what crosses the stated $2$ s; the cache announces pressure as hits fall from accesses ($750$ of $1000$ modelled); and connections are a product, not a pool ($250$ claimed, $750$ spare). Evidence first, remedies second — the host operations lesson, Neo4j instruments.

**Previous:** [[databases/engines/neo4j/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/neo4j/10-from-a-backend|10 — From a Backend]]. The panel meets its author: driver sessions, `executeRead`/`executeWrite`, parameterised Cypher and backend pool budgets.

## Related
<!-- bite: e2ba9d0a-6363-4250-b224-cb923ee98cc6 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], whose discipline this panel spells.
- Plans and panels in rows: [[databases/engines/postgresql/09-operating-it|PostgreSQL 09 — Operating It]].
- Subject home: [[databases/engines/neo4j/index|Neo4j]].

## About this lesson
<!-- bite: f5c01b79-ddca-42fc-9667-fc7723423ba8 -->

**Level:** Intermediate. Part of the Neo4j subject. Covers `PROFILE` plan reading with modelled operator shapes and DB-hit counts (label scan 6 against index seek 1), a stated slow-query-log threshold (2 s model), page-cache pressure as hit arithmetic (750 of 1000), and server-side connection budgeting (250 claimed against a stated 1000). Folded from the former NoSQL reference §6's query patterns read operationally and §8's production framing, adapted to the canonical seed and credited here in plain text rather than copied. **Written-not-run:** no `neo4j:5` image was present locally and nothing was pulled, so operator spellings, threshold configuration names and counters are written shapes with stated model numbers asserted in `scripts/diagrams/db_engines_neo4j.py`; your own live panel replaces every number here.
