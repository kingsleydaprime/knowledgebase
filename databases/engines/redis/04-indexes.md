---
id: 5a0003aa-699e-4dce-828e-bbdcda68c22d
---

# Indexes

**Indexes in Redis are structures you maintain yourself beside the primary keys: one set or sorted set per question, written at the same moment as the data it describes.**

## Before you start
<!-- bite: ff9e6233-1dea-4393-9045-7aa55621df60 -->

You need:

- the dish hashes, tag-ready sets and leaderboard from [[databases/engines/redis/02-modelling-the-data|02 — Modelling the Data]];
- the theory counterpart first: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]] explains what an index is and why sorted entries turn a scan into a search. This lesson teaches the Redis-shaped answer — maintained sets and sorted sets beside the primary keys — and links back instead of repeating B-tree theory. A Redis sorted set is ordered by score; it is not a B-tree you asked the server to build.

**After this lesson you will be able to:**

1. state plainly what "no secondary indexes natively" means in core Redis, and name the module exception honestly;
2. keep a secondary structure per question — a tag set for dishes, an orders set per customer, a sorted set by price — and read answers from it in one command;
3. price the maintenance: exact dual-write counts for keeping primary and secondary structures in step, and the stale-by-one failure when a crash lands between writes;
4. choose key names that are themselves the lookup path, so the common questions are primary-key reads.

**How to study it:** for each question below, first write the scan version in your head ("read every key, keep the matches"), then the maintained-structure version, and count keys examined in both. Commands quoted were scratch-verified on Redis 7.4.9; counts on the canonical seed are asserted in the diagram script.

## What indexes in Redis are
<!-- bite: 3b6f487c-e5b3-4275-9523-16653500ffdc -->

Redis core has no secondary indexes, so how does a question like "all rice dishes" or "Ada's orders" avoid scanning every key? Core Redis has no planner, no `CREATE INDEX` and no secondary index the server keeps in step for you — asking by a fact inside a value means scanning keys in application code. (A separate search module exists in the wider Redis ecosystem; it is not core Redis, is not in the pinned `redis:7` image, and this subject does not teach it: the honest core answer is the hand-maintained structure.) The design moves the index work from query time to write time: every dish write also adds the dish id to its tag sets, every order write also adds the order id to its customer's set, and reads become one set or range command instead of a scan.

This lesson builds those structures for Mama Put's standing questions — dishes by tag, orders by customer, dishes by price band — and prices the extra writes they cost.

## Think of it like this
<!-- bite: 8dd43809-bbb5-4e9f-afe2-4011153d5ecd -->

Think of the primary keys as the shop's stock shelves, one form per dish. A secondary structure is a labelled tray on the counter kept beside the shelves: the `rice` tray holds the shelf-tags of rice dishes, the `ada` tray holds her order slips. Serving a question means reaching for the tray, not walking every shelf — but somebody must keep the trays honest every time a shelf changes.

**Where the picture stops working.** Paper trays cannot fall half out of step with the shelves. Computer writes can crash between updating the shelf and updating the tray, leaving exactly one tray entry stale, as worked example 4 counts. Keeping tray and shelf in step is the whole discipline of this lesson, and its atomic tool is lesson 05.

## Where we stopped
<!-- bite: 11be54aa-7c28-473a-b560-131205a005ce -->

Lesson 03 ended able to batch reads, pipeline writes, script decisions atomically, and walk keys with `SCAN`. The dish hashes from lesson 02 are on the server, but nothing yet answers "which dishes carry rice?" except by reading all six hashes. This lesson builds the trays.

## Terms used in this lesson
<!-- bite: e435062b-edac-4f0b-ab31-ef3a273e9293 -->

1. **Primary key**: This is the exact name of the stored value itself, such as `dish:1`. Reading it needs no structure at all — the key is the lookup.
2. **Secondary structure**: This is a set or sorted set maintained beside primary keys to answer a question the primary key cannot hear, such as `tag:rice` holding dish ids.
3. **Dual write**: This is writing the primary key and its secondary structure as separate writes that must agree, such as `HSET dish:1 ...` then `SADD tag:rice dish:1`.
4. **Key naming**: This is choosing key names after the lookup path, such as `session:ada` or `orders:customer:ada`, so the common question is a primary-key read.
5. **Scan**: This is reading keys one by one and keeping matches in application code, such as reading all six dish hashes to find the two rice dishes.

## More terms used in this lesson
<!-- bite: 47ff2d79-2af5-4581-baf1-d8e3b4539981 -->

6. **Hash tag**: This is the `{...}` namespaced substring of a key — written with braces in the key name — whose content decides the cluster slot in lesson 07, such as `{ada}` in `{ada}:orders`.
7. **Module**: This is separately-loaded server code extending core Redis, such as a search module. Absent from the pinned image; named here so its absence is a stated boundary, not a surprise.

## 1. The honest headline: no native secondary indexes
<!-- bite: a6d8e838-c279-4a66-a60b-1135cb9d9ce4 -->

Core Redis answers exactly one addressing question natively: give the whole key, get the value. There is no way to ask "keys whose hash field `price` is under 2000" to the server; the server cannot hear it. Three honest responses exist. First, design the primary key as the question (`orders:customer:ada` is itself the answer to "Ada's orders" if the business question is always per-customer). Second, maintain a secondary structure per question (sets for membership questions, sorted sets for range-and-order questions). Third, scan with `SCAN` in application code when the question is rare enough that its cost is acceptable — a nightly report can afford a walk a menu page cannot.

What does not exist in core is the fourth thing relational instincts reach for: a declared index the server maintains. Every structure below is therefore your code's job to keep true, forever, on every write path. That sentence is the lesson.

## 2. Sets as secondary structures: tags and membership
<!-- bite: ceb8e8d3-02aa-48ac-8e5e-5b76c1e003cd -->

A membership question ("which dishes are rice dishes?") maintains one set per value: `tag:rice` holds the ids of dishes carrying the tag, written when the dish is written. The menu question then reads one set:

```text
SADD tag:rice dish:1 dish:5      # at dish-write time
SMEMBERS tag:rice                # at menu time: dish:1, dish:5 on scratch
SCARD tag:rice                   # 2
```

On the canonical six-dish seed the counts are: rice names 2 dishes (Jollof rice, Fried rice), vegan names 2 (Beans and plantain, Moi moi), and each other tag names 1. Reading the matches still costs one primary read per hit to show the dish — the index bought the narrowing from 6 examinations to 2, not the display of the dishes themselves. Combinations come free from set algebra: `SINTER tag:rice tag:party` names dishes that are both, a question no single primary key could hear.

## 3. Sorted sets as secondary structures: ranges and order
<!-- bite: 9e1895bc-e203-4e23-884b-50dce4197971 -->

A range-and-order question ("dishes between 1000 and 2000 naira, cheapest first") maintains one sorted set with the field as the score: `dishes:byprice` holds each dish id scored by its price. The range read is the index:

```text
ZADD dishes:byprice 1500 dish:1 1200 dish:2 2500 dish:3 2000 dish:4 1800 dish:5 900 dish:6
ZRANGEBYSCORE dishes:byprice 1000 2000   # dish:2, dish:1, dish:5, dish:4 on scratch
ZCOUNT dishes:byprice 1000 2000          # 4
```

Scratch-verified on the six seed dishes: the band 1000 to 2000 names 4 dishes (1200, 1500, 1800, 2000 in ascending order) and excludes Moi moi at 900 and Pounded yam and egusi at 2500. A price change rewrites one score with `ZADD` re-scoring the member — the maintenance write for this structure is one command, and it is still a second write beside the hash update, with the same crash window as section 2.

## 4. Per-customer sets: the key is the question
<!-- bite: 6107a39d-3105-4c57-bba5-1707fc34db43 -->

Some questions are better answered by the primary key itself. "Ada's orders" is a standing per-customer question; naming the set `cust:ada:orders` makes the primary read the answer, with a per-customer secondary set only if orders also live under order-id keys. On the canonical eight orders, Ada's set holds orders 1, 2 and 8 — 3 of 8 keys examined instead of all 8 order keys scanned, and the set command (`SMEMBERS`, `SISMEMBER`) was scratch-verified in lesson 02's shapes. The lesson here is naming discipline: prefixes are the query plan. `dish:<id>` for identity reads, `tag:<tag>` for membership, `cust:<customer>:orders` for per-customer history, `dishes:byprice` for the band — a reader who can guess the key from the question needs no index documentation, and a reader who cannot has a naming bug, not an engine limit.

## 5. Keeping the structures true: the dual-write bill
<!-- bite: 7617a2f3-431a-4cd2-9428-0386739f0e9c -->

Every structure above doubles a fact: the dish exists in its hash and in each of its tag sets; the order exists under its id and in its customer's set. The bill is exact — a dish with $t$ tags costs $1 + t$ writes (one hash write, one `SADD` per tag), a price change costs $2$ (hash field plus score), an order placement costs $2$ (order key plus customer set) — and the failure mode is exact too: a crash between the writes leaves the secondary structure stale by precisely the writes not yet done, usually 1. Reads from a stale structure answer confidently and wrongly, which is worse than a scan's honest slowness.

Three disciplines keep the bill honest. Write both structures in one pipeline (still two writes, but sent together, lesson 03). Write both inside a Lua script (lesson 05 makes them atomic on one node, removing the window). Or rebuild structures periodically from the primary store and treat them as disposable caches — always available, since PostgreSQL can regenerate every tray from the shelves. Mama Put uses the first two; the third is the safety net under both.

## Worked example 1: rice dishes without reading every dish
<!-- bite: 4db4a1a7-2e86-45b2-996b-1e3a26fd5a71 -->

**Formula.** Keys examined by scan $=$ all dishes $= 6$. Keys examined by tray $=$ members of `tag:rice` $= 2$. Examined saved $= 6 - 2 = 4$ on the seed menu.

**Knowns:** six dish hashes; `tag:rice` maintained at write time holds `dish:1` and `dish:5`. Scratch `SMEMBERS tag:rice` answered those two ids and `SCARD` answered $2$.

**Want:** dishes examined by each method, and the saving $= ?$

## Worked example 1 continued: rice dishes without reading every dish
<!-- bite: fd173d1b-0227-493e-bc46-3bc1dd80e761 -->

**Put in the values:** the scan reads $\mathbf{6}$ dish hashes and keeps 2. The tray reads $\mathbf{2}$ ids, then the menu reads those 2 dish hashes to display them — $2$ examinations to decide, against $6$ to decide by scanning. Saving on the decision: $6 - 2 = \mathbf{4}$ examinations per menu load. The saving grows with the menu (200 rice dishes among 20000 would be 200 against 20000); on six teaching dishes it is small, named, and real — the structure pays exactly when the menu does.

![Dishes examined for rice: all six hashes against the two members of one tag set.](images/rd-04-tag-reduction.svg)

## Worked example 2: the price band as one range read
<!-- bite: 729e9e2e-d2b1-4eae-a613-273edb4e83b8 -->

**Formula.** In-band count $=$ members with $1000 \le score \le 2000$, one `ZCOUNT`; out-of-band $= total - in\text{-}band$.

**Knowns:** six dishes scored by price in `dishes:byprice`: 900, 1200, 1500, 1800, 2000, 2500. Scratch range and count commands ran on exactly this seed.

**Want:** in-band dishes by name, and the count $= ?$

## Worked example 2 continued: the price band as one range read
<!-- bite: 9b730aaf-0a32-44f2-a9fb-cb202eb6e8aa -->

**Put in the values:** the band holds **Beans and plantain (1200), Jollof rice (1500), Fried rice (1800) and Suya platter (2000)** — $\mathbf{4}$ dishes, as `ZCOUNT` answered on scratch. Outside the band sit 2: Moi moi at 900 below, Pounded yam and egusi at 2500 above. `ZRANGEBYSCORE` returned them cheapest-first with no sorting step, because the sorted set was already in score order from the moment each `ZADD` wrote it. Sorted entries are the index; the read is a slice.

![Four of six seed dishes fall in the 1000 to 2000 naira band; two fall outside.](images/rd-04-price-range.svg)

## Worked example 3: Ada's three orders from eight
<!-- bite: 2d21e70b-57c7-4957-9d48-9f5cfb467ed4 -->

**Formula.** Orders examined by per-customer set $= |customer\ orders|$; by scan $= |all\ orders|$. Ada's canonical orders are 1, 2 and 8.

**Knowns:** eight canonical orders; Ada Okafor holds orders 1 (Jollof, ready), 2 (Suya, collected) and 8 (Moi moi, collected). The set membership commands were scratch-verified in lesson 02's shapes.

**Want:** keys examined by scan, and by her set $= ?$

## Worked example 3 continued: Ada's three orders from eight
<!-- bite: f0ddbae6-5088-4f22-a4a5-bccd5fcd35f7 -->

**Put in the values:** the scan reads $\mathbf{8}$ order keys to find hers. Her set names $\mathbf{3}$ ids — 1, 2 and 8 — so the decision examines 3 keys, saving $8 - 3 = \mathbf{5}$ examinations on this seed. The structure cost 3 extra writes when those orders were placed (one `SADD` each beside the order write), the standing bill of section 5. At eight orders the saving is a teaching number; at eight hundred thousand orders it is the difference between a page and an outage report.

![Ada's orders found by her set: three ids named instead of eight order keys scanned.](images/rd-04-customer-orders.svg)

## Worked example 4: the crash between the writes
<!-- bite: 04e0bece-b20f-452a-b741-1a4c2699ca67 -->

**Formula.** Stale entries after a crash $=$ secondary writes not yet done when the crash lands. Writing the hash first and $t$ tag sets after, crashed after the hash but before any tag write, leaves $t$ stale absences for that dish.

**Knowns:** a new dish carrying tags rice and party: 1 hash write, then 2 `SADD` writes. The script, process or machine dies between the hash write and the `SADD`s.

**Want:** tray entries missing for this dish, and orders question answers affected $= ?$

## Worked example 4 continued: the crash between the writes
<!-- bite: 579c7234-1861-49d5-b3d8-de3e8ffc9b9e -->

**Put in the values:** both tag writes are missing, so the dish is absent from `tag:rice` and `tag:party` while its hash exists — stale by $\mathbf{2}$ tray entries for one dish ($t = 2$, the rice-and-party dish from the seed). The rice question now answers 2 dishes while the menu can display 3 rice forms if asked by id: the tray and shelf disagree by exactly the interrupted writes. This is a modelled crash in Python (no process was killed mid-write for this count); the fix shapes are the pipeline, the atomic Lua write of lesson 05, and the periodic rebuild from PostgreSQL of section 5.

![The gap a crash can leave between a dish write and its tag writes: stale by the unwritten entries.](images/rd-04-dual-write.svg)

## Common pitfalls
<!-- bite: 77512f5d-dc53-491e-b3a0-165f9a2eab1c -->

1. **Waiting for `CREATE INDEX`.** Core Redis has none to wait for. Every question needs a named structure or a scan budget, decided at modelling time.
2. **Maintaining the tray on some write paths only.** A dish edited through an admin path that skips the `SADD` is invisible to the tag question forever. Secondary writes belong in the one write function every path uses.
3. **Reading the tray and trusting it absolutely.** Between the dual writes, the tray can be stale by the in-flight writes. If the business question cannot tolerate that window, the writes must be one Lua script (lesson 05).
4. **Promising the search module's answers from core.** Naming the module exception in design docs while running the pinned core image is how "the index" becomes a scan in production.
5. **Naming keys by entity instead of by question.** `orders` holding everything forces scans; `cust:ada:orders` answers natively. Prefixes are the query plan.
6. **Skipping `SISMEMBER` checks into scans.** Membership of one id in one set is one command; re-deriving it by reading every member invents the scan the set exists to remove.

## Limits: where this index story bends
<!-- bite: 090d58f1-05ca-4656-a405-9ef0bc464c1c -->

- **Maintenance is forever and on every path.** Each new writer must know every tray. Miss one path and the structure silently rots; rebuilds from PostgreSQL are the cure, not the excuse.
- **Combinations cost algebra, not magic.** `SINTER` of two large sets computes the intersection at read time over both sets' sizes. Precompute hot combinations into their own sets, written at write time.
- **No uniqueness, no foreign keys.** Nothing stops two dishes claiming one id in a tray, or a tray naming a deleted dish. Application discipline and rebuilds hold the line the server will not.
- **Range fractions still cost their hits.** A band naming 19,800 of 20,000 dishes examines 19,800 ids however it is read. Indexes narrow; they do not repeal the size of the answer.
- **The relational index is still the right tool for unplanned questions.** This lesson's structures serve standing questions. Ad-hoc joins and filters belong to PostgreSQL, per [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]].

## Check your understanding
<!-- bite: a80d5d62-6604-495f-be6b-1247c704b085 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6b58e213" -->
   Which statement about core Redis indexes is correct?

   - [ ] `CREATE INDEX` maintains a secondary index on a hash field
   - [x] There are no native secondary indexes; you maintain sets or sorted sets yourself
   - [ ] `HGETALL` searches all hashes by field value
   - [ ] The planner picks between scan and index per query

   <details><summary>Answer</summary>

   The second. Core Redis has no planner and no declared secondary index; findability is a maintained structure per question, or a `SCAN` you budgeted for — section 1.
   </details>

2. <!-- q: open id="65b5028a" -->
   A dish is written with tags rice and party. How many writes keep the trays true, and what is each?

   <details><summary>Answer</summary>

   Model answer: $1 + 2 = 3$ writes — one `HSET` for the dish hash, one `SADD tag:rice`, one `SADD tag:party` — section 5's bill with $t = 2$.
   </details>

3. <!-- q: exact id="32825935" answer="4" -->
   Of the six seed dishes, `ZCOUNT dishes:byprice 1000 2000` answered 4. How many dishes fall outside the band?

   <details><summary>Answer</summary>

   2. Outside $= 6 - 4 = \mathbf{2}$: Moi moi at 900 and Pounded yam and egusi at 2500, worked example 2.
   </details>

4. <!-- q: mcq id="98518127" -->
   A crash lands after the dish hash write but before its tag writes. What does the rice tray answer until repair?

   - [ ] The correct menu, because hashes are searched
   - [x] A menu missing that dish; the tray is stale by the unwritten writes
   - [ ] An error naming the missing write
   - [ ] Only the new dish, without the old ones

   <details><summary>Answer</summary>

   Missing that dish. The tray was never told; it answers confidently from stale membership, by exactly $t$ entries — worked example 4.
   </details>

5. <!-- q: open id="14f1c1dd" -->
   Why is `cust:ada:orders` a better primary naming than one `orders` key holding every order?

   <details><summary>Answer</summary>

   Model answer: the per-customer set is itself the answer to the standing question "Ada's orders", read by `SMEMBERS` alone (worked example 3). One `orders` key would force a scan over every order to find hers; the prefix is the query plan.
   </details>

## Check your understanding: worked problems
<!-- bite: 3b679812-cd6f-4b74-a38d-f152b326233b -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="7a93e001" answer="19800" -->
   A tag set names 200 dishes among 20000. Reading the tray instead of scanning decides by examining 200 keys. How many non-matching dishes does the scan still examine?

   <details><summary>Answer</summary>

   19800. Scan examines all 20000 and keeps 200, so non-matches examined $= 20000 - 200 = \mathbf{19800}$, worked example 1 at production size.
   </details>

2. <!-- q: exact id="16ff902e" answer="2" -->
   A price band keeps 4 of the 6 seed dishes. How many dishes lie outside it?

   <details><summary>Answer</summary>

   2. $6 - 4 = \mathbf{2}$ dishes outside the band — Moi moi below at 900 and Pounded yam and egusi above at 2500, worked example 2.
   </details>

3. <!-- q: open id="7927221f" -->
   A dish with three tags is written (hash, then three `SADD`s). The process dies after the first `SADD`. By how many tray entries is the dish stale, and which views are wrong?

   <details><summary>Answer</summary>

   Model answer: stale by $3 - 1 = 2$ tray entries (the two unwritten tag sets lack the dish; the first tag set is correct). Menu questions by those two tags miss the dish until the writes are replayed or the trays rebuilt, worked example 4's rule.
   </details>

4. <!-- q: open id="a1d6aa2f" -->
   Name the maintained structure and key for each question: (a) dishes under 2000 naira; (b) customers who ordered Jollof; (c) Ada's orders newest first.

   <details><summary>Answer</summary>

   Model answer: (a) the `dishes:byprice` sorted set, range-read below 2000; (b) a set `dish:1:customers` holding customer ids, maintained at order-placement time, read by `SMEMBERS`; (c) a per-customer structure ordered by time — a sorted set scored by order time under a per-customer key, or the order keys themselves if ids are time-ordered. Each is a standing question with a named tray, sections 2 to 4.
   </details>

## Practice: build the trays
<!-- bite: 694beab0-c44b-4c1b-88f6-7965f4a3b576 -->

1. Write the six dish hashes, adding each dish id to `SADD tag:<tag>` for every tag it carries; confirm `SMEMBERS tag:rice` names 2 dishes and `SCARD tag:vegan` answers 2.
2. Add the six prices to `dishes:byprice`; run the 1000-to-2000 range and count, predicting 4 before running.
3. Build `cust:ada:orders` with orders 1, 2 and 8 (`SADD`), and answer "Ada's orders" with one `SMEMBERS`.
4. Deliberately skip one tray write (write a seventh dish's hash without its tag `SADD`), then find it only by scanning dish ids — the stale tray, felt by hand.

**Done when** `tag:rice` decides 2 dishes against 6 scanned, the price band answers 4 with 2 outside, Ada's set names 3 orders, and the skipped dish is demonstrably missing from its tray while its hash exists.

## Before moving on
<!-- bite: b1bebe89-ec67-4082-9903-b2fb905bf2bc -->

You are ready for the next note when you can, without looking:

- state the no-native-secondary-index headline and its honest module exception;
- name the tray for tag, per-customer and price-band questions, and count keys examined with and without it;
- price the dual-write bill and the stale-by-$t$ crash window in one breath.

**Recap:** Redis core has no secondary indexes; findability is hand-maintained sets and sorted sets beside primary keys, named after the questions, paid for in extra writes and kept true by pipelines, atomic scripts, or rebuilds from PostgreSQL.

**Previous:** [[databases/engines/redis/03-querying|03 — Querying]].

**Next:** [[databases/engines/redis/05-transactions-and-concurrency|05 — Transactions and Concurrency]]. The dual writes of this lesson get their atomic tool, and `MULTI`/`EXEC` and `WATCH` get their honest limits against the transaction theory.

## Related
<!-- bite: c405c423-e91e-4ff7-8aa3-3056e6f5cd6c -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], for what an index buys in engines that maintain one for you.
- Home model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], for why the access pattern names the structure.
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 23fed861-f048-402e-bfa8-0dd48b1bf14b -->

**Level:** Beginner. Lesson 04 of the Redis subject. Covers the absence of native secondary indexes in core Redis (with the separate search module named as an exception outside the pinned image), key naming after the lookup path, tag sets and per-customer sets as secondary structures, a sorted set by price for range questions, and the dual-write maintenance bill with its stale-by-$t$ crash window. Folded from the former NoSQL reference section 4.2's set and sorted-set passages (set algebra, `ZRANGEBYSCORE` and `ZCOUNT` shapes) and section 2.2's key-naming framing from the home lesson's territory, adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the tag `SMEMBERS`/`SCARD` answers, the price-band range and `ZCOUNT` of 4 on the six seed dishes were reproduced there and are labelled scratch; canonical-seed counts (Ada's 3 orders, rice 2 of 6) are modelled in Python in `scripts/diagrams/db_engines_redis.py`, and the mid-dual-write crash is a labelled Python model — no process was killed between writes.
