---
id: 7ab8f1a8-1526-4c7c-a2da-77baf003b364
---

# Modelling the Data 2: Keys and the Six Structures, Worked

**Each Redis structure, string, hash, list, set, sorted set and stream, answers its own kind of question, and its replies show the shape of that answer.**

## Before you start
<!-- bite: 072d3434-6565-4349-b4c1-8dc687bbde9b -->

You should have read [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]], which covered keys and the data structures: strings, hashes, lists, sets, sorted sets and streams. This lesson carries straight on from it.

## What the six structures reply
<!-- bite: a9383cff-0751-4abf-95b0-324559deb6c6 -->

Modelling the Data 1 gave you the six structures and the key that names each one. What do their replies look like when you run them on Mama Put data?

## Worked example 1: a counter with a one-hour life
<!-- bite: 03ae7662-1ae8-4624-9593-af708be9369e -->

**Formula.** $expiry = created + TTL$, all in seconds. A counter started by `SET ... EX 3600` then incremented $k$ times holds $k$, with `TTL` answering the seconds remaining, $-2$ for an absent key and $-1$ for a key with no expiry.

**Knowns:** `SET counter 0 EX 3600` answered `OK` on scratch. Three `INCR` commands followed.

**Want:** the counter value, and the three `TTL` answers for live, absent and expiry-free keys $= ?$

## Worked example 1 continued: a counter with a one-hour life
<!-- bite: dfa94f4b-d4b1-4014-a1fd-21742372f452 -->

**Put in the values:** the three increments answered $1$, $2$ and $\mathbf{3}$. Just after the set, `TTL counter` answered $\mathbf{3600}$ (it ticks down from there, so your later reading will be smaller and still correct). `TTL` on a missing key answered $\mathbf{-2}$, and on `menu:jollof`, a key set with no expiry, $\mathbf{-1}$. The boundary from the home lesson survives intact: at its expiry second a key has no life left, however recently it was incremented.

![Three increments take the expiring counter from 0 to 3 while its one-hour life runs.](images/rd-02-counter-ttl.svg)

## Worked example 2: one dish hash, read whole and by field
<!-- bite: 28f3da86-a8ca-4316-b5da-2dae37359fb7 -->

**Formula.** Fields stored by one `HSET` $=$ fields named; the reply counts them. `HGETALL` returns $2 \times fields$ values (name then value, alternating); `HINCRBY` returns the field's new value.

**Knowns:** Jollof rice hash with `name`, `price`, `kcal`, `protein` and `portions` 12. The scratch run stored the first four fields and decremented portions from 12 by 2.

**Want:** fields stored, values returned by `HGETALL`, and portions after the decrement $= ?$

## Worked example 2 continued: one dish hash, read whole and by field
<!-- bite: 34c0de87-f210-45f8-8d34-7a413d9ddec9 -->

**Put in the values:** `HSET` answered $\mathbf{4}$ fields added on scratch (the four named in the run). `HGETALL dish:1` returned $2 \times 4 = \mathbf{8}$ values: name, Jollof rice, price, 1500, kcal, 640, protein, 18 — the whole form in one command, against up to four separate `HGET` trips. `HINCRBY dish:1 portions -2` answered $\mathbf{10}$: one command moved the field, with no read-modify-write race for two tills counting portions at once.

![One hash key holding the four Jollof fields read back by HGETALL.](images/rd-02-hash-dish.svg)

## Worked example 3: the takings leaderboard
<!-- bite: e32fc5a9-de02-4946-a4d1-277f10c4f1b9 -->

**Formula.** Highest-first order $=$ members sorted by score descending. Rank from the top $\text{ZREVRANK} = $ position counting the top member as $0$; the top member's rank is $0$ by construction check.

**Knowns:** scores jollof 7500, suya 6000, friedrice 3600. One `ZINCRBY friedrice +900` follows.

**Want:** the top member overall, the top member's reverse rank, and friedrice's new score $= ?$

## Worked example 3 continued: the takings leaderboard
<!-- bite: 5e3e7284-1698-41d6-9fc0-80a5b5439b69 -->

**Put in the values:** highest-first order is **jollof, suya, friedrice**, with scores 7500, 6000 and 3600 as `ZREVRANGE ... WITHSCORES` answered on scratch. `ZREVRANK lb jollof` answered $\mathbf{0}$, naming jollof the top member — the same answer counting up from the bottom gave as rank 2 of 3 members, which is the consistency check between the two rank commands. `ZINCRBY` answered $\mathbf{4500}$ for friedrice: $3600 + 900 = 4500$, moving it within sight of suya without any client-side read.

![Dish takings as sorted-set scores, highest first: jollof 7500, suya 6000, friedrice 3600.](images/rd-02-leaderboard.svg)

## Worked example 4: duplicates refused, queue order kept
<!-- bite: b2894748-b5a9-4c75-b05f-73ac0d391d5e -->

**Formula.** Unique members $= |set|$, where adding an existing member changes nothing. Queue length after $p$ pushes and one pop $= p - 1$, head first.

**Knowns:** `SADD visitors:today ada bola ada chidi` on scratch. `RPUSH rq:orders ord1 ord2 ord3`, then one `LPOP`.

**Want:** the unique visitor count, the membership answer for ada, and the queue contents after the pop $= ?$

## Worked example 4 continued: duplicates refused, queue order kept
<!-- bite: e534ab26-07ae-4cc5-aa1a-d456e2440c0b -->

**Put in the values:** `SCARD` answered $\mathbf{3}$ unique visitors — ada was offered twice and stored once, which is the design, not an error. `SISMEMBER visitors:today ada` answered $\mathbf{1}$ (present). The pop returned `ord1`, and `LRANGE` then showed **ord2, ord3** with `LLEN` answering $2$: first in, first out, exactly the queue contract the breakfast rush needs. The probabilistic counter answered `PFCOUNT` $\mathbf{2}$ for ada, bola, ada — same duplicate refused, approximate count.

![One set refusing a duplicate and one list keeping queue order, counted by the scratch server.](images/rd-02-set-list.svg)

## Worked example 5: two order events and one pending read
<!-- bite: 52a87c3f-4827-4f1c-8031-2595ad37a833 -->

**Formula.** Entries held $=$ successful `XADD` count. Pending after a group read of $r$ entries with no acknowledgements $= r$, until `XACK` moves them.

**Knowns:** two `XADD events:orders *` appends on scratch (order 1 paid, order 2 pending), then a group `kitchen` created at 0 read with `COUNT 2`.

**Want:** stream length, entries the group read, and pending count before any acknowledgement $= ?$

## Worked example 5 continued: two order events and one pending read
<!-- bite: 5876373c-a1ad-4450-bac3-b6c550813291 -->

**Put in the values:** `XLEN` answered $\mathbf{2}$. The group's `XREADGROUP` returned $\mathbf{2}$ entries, one per event. `XPENDING` then reported $\mathbf{2}$ pending entries owned by worker w1: read is not done, and until that worker acknowledges, the events are visibly unfinished work — the stream's version of a kitchen ticket still clipped to the rail. Trimming with `XTRIM` later bounds the pad; it does not rewrite the orders table behind it.

![Two order events in one stream, read once by one consumer group and pending until acknowledged.](images/rd-02-stream-events.svg)

## Common pitfalls
<!-- bite: 188f0909-f231-4fbc-bc24-2e05eaed3238 -->

1. **Holding the order book in Redis.** Orders, payments and money are PostgreSQL's to keep. A Redis stream or hash copy that disagrees loses, always; rebuild it from the record, never the reverse.
2. **Reading a whole hash to change one field.** `HINCRBY` and `HSET` on one field are single commands; fetching the form, editing it and writing it back reintroduces the race the structure exists to remove.
3. **Using a list as a random-access array.** Middle indexes are the expensive end. If the question is "the item at position fifty", the structure is wrong, not the command.
4. **Counting uniques with a counter you increment yourself.** Two racing increments both read the same count. Let a set refuse duplicates, or accept a HyperLogLog's stated error on purpose.
5. **Forgetting the expiry on a session or counter.** A session string with no `EX` lives until eviction or deletion. Every fast-lane key gets a lifetime or a named reason to outlive one.
6. **Assuming member order in a set means anything.** Sets answer membership and combination, never sequence. Sequence questions belong to lists, sorted sets and streams.

## Limits: where this modelling bends
<!-- bite: d7cf7f29-e97e-4593-bda1-bf5ae0c7b9ca -->

- **No record is the record.** Every structure here is a cache, counter, queue or notification lane beside PostgreSQL. Loss of Redis must be survivable by rebuilding from the record; [[databases/engines/redis/14-backups-and-recovery-1|lesson 14]] prices that rebuild.
- **One structure per key, fixed by the first write.** Writing a string command against a hash key is refused. Renaming a structure means a new key and a cutover, which [[databases/engines/redis/18-from-a-backend-1|lesson 18]] treats as a migration.
- **Wrong type of string numbers refuse.** `INCR` on `notanumber` errors. The structure trusts its writers; there is no column type to catch a badly shaped value.
- **Sets and lists grow without a bound you set.** A visitors set for a year, or a queue nobody drains, grows until eviction chooses for you in [[databases/engines/redis/10-how-it-stores-data-1|lesson 10]]. Bound them with expiries and trims on purpose.
- **Redis Search and JSON modules exist but are not this subject.** The core server taught here has no secondary indexes natively; [[databases/engines/redis/06-indexes-1|lesson 06]] builds them from sets and sorted sets instead of importing a module's answers.

## Check your understanding: worked problems
<!-- bite: 2967fb7b-e3ad-41e4-bb35-f5db200e472c -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="f360d705" answer="5400" -->
   A session key is created at time 0 with a TTL of 1800 seconds and then refreshed with a further 3600 seconds from creation time 1800. At what time does it expire?

   <details><summary>Answer</summary>

   5400. Expiry $= 1800 + 3600 = \mathbf{5400}$ seconds, worked example 1's addition with the refresh counted from its own start.
   </details>

2. <!-- q: exact id="d81ffece" answer="3" -->
   `SADD today ada bola ada chidi bola` runs. How many unique members does the set hold?

   <details><summary>Answer</summary>

   3. ada, bola and chidi, with both repeats refused: $\mathbf{3}$ unique members, worked example 4's duplicate rule.
   </details>

3. <!-- q: open id="46f00de9" -->
   A sorted set holds jollof 7500, suya 6000 and friedrice 3600. `ZINCRBY` adds 2500 to suya. State the new highest-first order and suya's new score.

   <details><summary>Answer</summary>

   Model answer: suya $6000 + 2500 = 8500$ takes the top, then jollof 7500, then friedrice 3600; `ZREVRANK` for suya would answer 0, worked example 3's ranking read backwards.
   </details>

4. <!-- q: open id="8a00bd7f" -->
   Three events are appended to a stream and a group reads all three without acknowledging. The worker crashes. What does `XPENDING` show, and what is the recovery move?

   <details><summary>Answer</summary>

   Model answer: 3 pending entries owned by the crashed worker, worked example 5's read-is-not-done rule. Recovery is to read the pending entries again (or let them be claimed) and process then acknowledge each one; the events are not lost because the stream kept them.
   </details>

## Practice: build the fast lane
<!-- bite: 384e65cd-253f-414b-b008-3fb6e9f62c1d -->

1. Store the six seed dishes as hash keys `dish:1` to `dish:6` with name, price and portions fields; read Jollof back whole with `HGETALL` and by its price alone with `HGET`.
2. Create `rate:ada` with `EX 60`, increment it three times, and read its `TTL` before and after.
3. Add the five takings scores to `lb:dishes` as a sorted set; list it highest-first and add 900 to friedrice.
4. Append the two order events to `events:orders`, create the `kitchen` group at 0, read both entries, and confirm `XPENDING` shows 2 before acknowledging one.

**Done when** `HGETALL dish:1` shows the Jollof form, `TTL rate:ada` is positive and at most 60, the leaderboard lists jollof first at 7500 before the increment, and `XLEN events:orders` answers 2 with 2 pending until acknowledged.

## Before moving on
<!-- bite: 70cf0366-a231-4aa5-afe7-59e5fbbe3d7b -->

You are ready for the next note when you can, without looking:

- name the structure for a session, a dish, a queue, a unique count, a ranking and an event log, and say which command reads each in one trip;
- state the three `TTL` answers and what each proves;
- say which Mama Put facts stay in PostgreSQL no matter how fast Redis feels.

**Recap:** keys are named after the lookup path; strings expire and count, hashes carry one form per key, lists queue at their ends, sets refuse duplicates, sorted sets rank by score, and streams keep the order pad with pending work visible. Everything here is a rebuildable lane beside the PostgreSQL record.

**Previous:** [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]].

**Next:** [[databases/engines/redis/04-querying-1|04 — Querying 1: Commands, Pipelines, Scripts and SCAN]]. The structures get their query shapes: batched reads, pipelines that cut round trips, scans that never block, and atomic Lua scripts.

## Related
<!-- bite: 094a36de-7ce7-4ea5-bc93-e95cc81697d2 -->
- Previous: [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]] — keys and the data structures: strings, hashes, lists, sets, sorted sets and streams.

- Home subject for the key-value model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose session lifetime this lesson turns into Redis commands.
- Relational starting point: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]], and the same six dishes as tables in [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 3a3d08f3-8e01-4f0e-821e-c75150dc7ddf -->

**Level:** Beginner. Part of the Redis subject, part 2 of 2 on modelling the data. Covers strings with TTL (time to live) and atomic counters, hashes for dishes, lists as queues, sets for uniques with a HyperLogLog mention, sorted sets for the takings leaderboard, and streams with consumer groups for order events, plus the plain statement that Redis is not the system of record for orders or money. Folded from the former NoSQL reference section 4.2 (strings, lists, sets, sorted sets, hashes, HyperLogLog and streams) and section 2.2's key-value framing, adapted to Mama Put and credited here rather than copied; the older `HMSET` spelling and `ZREVRANGE` family are flagged in-lesson as older forms, with `ZREVRANGE` retained because the scratch replies used it. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): counter and TTL answers, the hash field count and decrement, leaderboard ranks and increment, set cardinality and queue order, stream length, group read and pending count were reproduced there and are labelled scratch; canonical-seed counts (Ada's orders, the full takings table) are modelled in Python in `scripts/diagrams/db_engines_redis.py` and say so.
