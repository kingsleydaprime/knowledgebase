---
id: 5a0003aa-699e-4dce-828e-bbdcda68c22d
---

# Indexes 1: Sets and Sorted Sets as Indexes

**Indexes in Redis are structures you maintain yourself beside the primary keys: one set or sorted set per question, written at the same moment as the data it describes.**

## Before you start
<!-- bite: ff9e6233-1dea-4393-9045-7aa55621df60 -->

You need:

- the dish hashes, tag-ready sets and leaderboard from [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]];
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

**Where the picture stops working.** Paper trays cannot fall half out of step with the shelves. Computer writes can crash between updating the shelf and updating the tray, leaving exactly one tray entry stale, as worked example 4 counts. Keeping tray and shelf in step is the whole discipline of this lesson, and its atomic tool is [[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]].

## Where we stopped
<!-- bite: 11be54aa-7c28-473a-b560-131205a005ce -->

[[databases/engines/redis/04-querying-1|Lesson 04]] ended able to batch reads, pipeline writes, script decisions atomically, and walk keys with `SCAN`. The dish hashes from [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] are on the server, but nothing yet answers "which dishes carry rice?" except by reading all six hashes. This lesson builds the trays.

## Terms used in this lesson
<!-- bite: e435062b-edac-4f0b-ab31-ef3a273e9293 -->

1. **Primary key**: This is the exact name of the stored value itself, such as `dish:1`. Reading it needs no structure at all — the key is the lookup.
2. **Secondary structure**: This is a set or sorted set maintained beside primary keys to answer a question the primary key cannot hear, such as `tag:rice` holding dish ids.
3. **Dual write**: This is writing the primary key and its secondary structure as separate writes that must agree, such as `HSET dish:1 ...` then `SADD tag:rice dish:1`.
4. **Key naming**: This is choosing key names after the lookup path, such as `session:ada` or `orders:customer:ada`, so the common question is a primary-key read.
5. **Scan**: This is reading keys one by one and keeping matches in application code, such as reading all six dish hashes to find the two rice dishes.

## More terms used in this lesson
<!-- bite: 47ff2d79-2af5-4581-baf1-d8e3b4539981 -->

6. **Hash tag**: This is the `{...}` namespaced substring of a key — written with braces in the key name — whose content decides the cluster slot in [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]], such as `{ada}` in `{ada}:orders`.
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

Some questions are better answered by the primary key itself. "Ada's orders" is a standing per-customer question; naming the set `cust:ada:orders` makes the primary read the answer, with a per-customer secondary set only if orders also live under order-id keys. On the canonical eight orders, Ada's set holds orders 1, 2 and 8 — 3 of 8 keys examined instead of all 8 order keys scanned, and the set command (`SMEMBERS`, `SISMEMBER`) was scratch-verified in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]]'s shapes. The lesson here is naming discipline: prefixes are the query plan. `dish:<id>` for identity reads, `tag:<tag>` for membership, `cust:<customer>:orders` for per-customer history, `dishes:byprice` for the band — a reader who can guess the key from the question needs no index documentation, and a reader who cannot has a naming bug, not an engine limit.

## 5. Keeping the structures true: the dual-write bill
<!-- bite: 7617a2f3-431a-4cd2-9428-0386739f0e9c -->

Every structure above doubles a fact: the dish exists in its hash and in each of its tag sets; the order exists under its id and in its customer's set. The bill is exact — a dish with $t$ tags costs $1 + t$ writes (one hash write, one `SADD` per tag), a price change costs $2$ (hash field plus score), an order placement costs $2$ (order key plus customer set) — and the failure mode is exact too: a crash between the writes leaves the secondary structure stale by precisely the writes not yet done, usually 1. Reads from a stale structure answer confidently and wrongly, which is worse than a scan's honest slowness.

Three disciplines keep the bill honest. Write both structures in one pipeline (still two writes, but sent together, [[databases/engines/redis/04-querying-1|lesson 04]]). Write both inside a Lua script ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]] makes them atomic on one node, removing the window). Or rebuild structures periodically from the primary store and treat them as disposable caches — always available, since PostgreSQL can regenerate every tray from the shelves. Mama Put uses the first two; the third is the safety net under both.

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

## Before moving on
<!-- bite: b1bebe89-ec67-4082-9903-b2fb905bf2bc -->

You can build tag, range and per-customer indexes and say what keeping them true costs. **Next:** [[databases/engines/redis/07-indexes-2|07 — Indexes 2: Sets and Sorted Sets as Indexes, Worked]], which reads through each one and then breaks one with a crash between two writes.

## Related
<!-- bite: c405c423-e91e-4ff7-8aa3-3056e6f5cd6c -->

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], for what an index buys in engines that maintain one for you.
- Home model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], for why the access pattern names the structure.
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 23fed861-f048-402e-bfa8-0dd48b1bf14b -->

**Level:** Beginner. Part of the Redis subject, part 1 of 2 on indexes. Covers the absence of native secondary indexes in core Redis (with the separate search module named as an exception outside the pinned image), key naming after the lookup path, tag sets and per-customer sets as secondary structures, a sorted set by price for range questions, and the dual-write maintenance bill with its stale-by-$t$ crash window. Folded from the former NoSQL reference section 4.2's set and sorted-set passages (set algebra, `ZRANGEBYSCORE` and `ZCOUNT` shapes) and section 2.2's key-naming framing from the home lesson's territory, adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the tag `SMEMBERS`/`SCARD` answers, the price-band range and `ZCOUNT` of 4 on the six seed dishes were reproduced there and are labelled scratch; canonical-seed counts (Ada's 3 orders, rice 2 of 6) are modelled in Python in `scripts/diagrams/db_engines_redis.py`, and the mid-dual-write crash is a labelled Python model — no process was killed between writes.
