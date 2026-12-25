---
id: b4941161-263d-4ded-bf68-19f8c2fa45c8
---

# Indexes 2: Sets and Sorted Sets as Indexes, Worked

**A Redis index is a set or sorted set you keep beside the data yourself, so you can answer a question the keys alone can't.**

## Before you start
<!-- bite: fb83e199-00e4-4a5e-be9d-f2335bd83273 -->

You should have read [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]], which covered why Redis has no secondary indexes, and the sets and sorted sets you keep in their place. This lesson carries straight on from it.

## What a hand-built index answers
<!-- bite: abd91813-02be-4f28-ae1f-d8d64b84a468 -->

Indexes 1 built indexes by hand from sets and sorted sets. What does each one answer, and what breaks when a write lands halfway?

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

**Knowns:** eight canonical orders; Ada Okafor holds orders 1 (Jollof, ready), 2 (Suya, collected) and 8 (Moi moi, collected). The set membership commands were scratch-verified in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]]'s shapes.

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

**Put in the values:** both tag writes are missing, so the dish is absent from `tag:rice` and `tag:party` while its hash exists — stale by $\mathbf{2}$ tray entries for one dish ($t = 2$, the rice-and-party dish from the seed). The rice question now answers 2 dishes while the menu can display 3 rice forms if asked by id: the tray and shelf disagree by exactly the interrupted writes. This is a modelled crash in Python (no process was killed mid-write for this count); the fix shapes are the pipeline, the atomic Lua write of [[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]], and the periodic rebuild from PostgreSQL of section 5.

![The gap a crash can leave between a dish write and its tag writes: stale by the unwritten entries.](images/rd-04-dual-write.svg)

## Common pitfalls
<!-- bite: 77512f5d-dc53-491e-b3a0-165f9a2eab1c -->

1. **Waiting for `CREATE INDEX`.** Core Redis has none to wait for. Every question needs a named structure or a scan budget, decided at modelling time.
2. **Maintaining the tray on some write paths only.** A dish edited through an admin path that skips the `SADD` is invisible to the tag question forever. Secondary writes belong in the one write function every path uses.
3. **Reading the tray and trusting it absolutely.** Between the dual writes, the tray can be stale by the in-flight writes. If the business question cannot tolerate that window, the writes must be one Lua script ([[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]]).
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
<!-- bite: 622fc5c2-9536-447f-963b-040c113e7f6f -->

You are ready for the next note when you can, without looking:

- state the no-native-secondary-index headline and its honest module exception;
- name the tray for tag, per-customer and price-band questions, and count keys examined with and without it;
- price the dual-write bill and the stale-by-$t$ crash window in one breath.

**Recap:** Redis core has no secondary indexes; findability is hand-maintained sets and sorted sets beside primary keys, named after the questions, paid for in extra writes and kept true by pipelines, atomic scripts, or rebuilds from PostgreSQL.

**Previous:** [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]].

**Next:** [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]]. The dual writes of this lesson get their atomic tool, and `MULTI`/`EXEC` and `WATCH` get their honest limits against the transaction theory.

## Related
<!-- bite: 9bcc7dde-5434-4830-a897-9c5989572b6f -->
- Previous: [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]] — why Redis has no secondary indexes, and the sets and sorted sets you keep in their place.

- Theory counterpart: [[databases/12-b-trees-and-indexes-1/index|12 — B-Trees and Indexes 1: Why a B-Tree]], for what an index buys in engines that maintain one for you.
- Home model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], for why the access pattern names the structure.
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 5d69d928-8f98-4f8c-b458-89e248d529aa -->

**Level:** Beginner. Part of the Redis subject, part 2 of 2 on indexes. Covers the absence of native secondary indexes in core Redis (with the separate search module named as an exception outside the pinned image), key naming after the lookup path, tag sets and per-customer sets as secondary structures, a sorted set by price for range questions, and the dual-write maintenance bill with its stale-by-$t$ crash window. Folded from the former NoSQL reference section 4.2's set and sorted-set passages (set algebra, `ZRANGEBYSCORE` and `ZCOUNT` shapes) and section 2.2's key-naming framing from the home lesson's territory, adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the tag `SMEMBERS`/`SCARD` answers, the price-band range and `ZCOUNT` of 4 on the six seed dishes were reproduced there and are labelled scratch; canonical-seed counts (Ada's 3 orders, rice 2 of 6) are modelled in Python in `scripts/diagrams/db_engines_redis.py`, and the mid-dual-write crash is a labelled Python model — no process was killed between writes.
