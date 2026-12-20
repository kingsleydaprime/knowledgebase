---
id: ff4c7c24-8fff-49c4-95e7-3ffdbc5b00a2
---

# Modelling the Data

**Modelling data in Redis is naming keys after the lookup path and choosing, for each key, the structure whose commands answer that path directly.**

## Before you start
<!-- bite: 23d52f5e-9730-4fc6-9fbd-de56513c903c -->

You need:

- the running container and connection from [[databases/engines/redis/01-installing-redis-and-connecting|01 — Installing Redis and Connecting]];
- the home-subject theory first: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]] owns key-value as an idea — exact key in, value out, lifetime by TTL (time to live) — and already counted a session's remaining life. This lesson teaches Redis's specific structures for that same idea, and never re-teaches the survey. The job each structure does below is the per-structure trade-off, which is this subject's real content.

**After this lesson you will be able to:**

1. store a dish as one hash key and a session as one string with an expiry, each read in one command;
2. count uniques with a set, queue jobs with a list, and rank dishes with a sorted set, quoting the scratch replies;
3. append order events to a stream and read them back through a consumer group;
4. say plainly which Mama Put facts Redis must not hold as the system of record.

**How to study it:** read each structure slowly, predict the replies in the worked examples before reading the answers, and keep the relational tables from the PostgreSQL subject beside you. Every command reply quoted here was run on scratch Redis 7.4.9 (`redis:7-alpine`, present locally) and is labelled scratch.

## What modelling data in Redis is
<!-- bite: 8eafa753-edf5-4f86-be2e-fe1942fbf5fc -->

A menu page, a login session, a rate limiter and a leaderboard all ask Redis for data, so which structure answers each question in one command? There is no table, no row and no column type to declare: a key holds a string, a hash, a list, a set, a sorted set or a stream, and the first write fixes which one until the key is deleted. The home lesson's coat-check ticket survives — exact key in, value out — but Redis extends the ticket stub into a small workshop: the value itself can be counted, incremented, ranked and streamed. Mama Put uses Redis beside PostgreSQL for the fast lane (menu cache, sessions, counters, leaderboard, order events); PostgreSQL remains the system of record for orders, payments and money, and nothing in this lesson moves those facts here.

This is the Mama Put data layer taking its Redis shape: the same six dishes and prices as the other engine subjects, cached as hashes; sessions and rate counters as expiring strings; takings as sorted-set scores; order events as a stream.

## Think of it like this
<!-- bite: e9a35715-be54-4383-84fc-98ab627a9d90 -->

Think of a Redis key as one labelled drawer in the shop counter. A string drawer holds one slip of paper. A hash drawer holds a small form with named boxes — name, price, heat — and you can read one box without pulling the whole form. A list drawer is a ticket roll: take from the front, add at the back. A set drawer holds badges with no duplicates allowed. A sorted-set drawer holds badges pinned in score order, so the highest badge is always findable. A stream drawer is the day's order pad itself, every slip kept in arrival order.

**Where the picture stops working.** Paper drawers have no timers, no memory limit and no rival clerk reading while you write. Every interesting Redis modelling question begins where the copies disagree, the counters race, or the drawer must empty itself — and the worked examples count those cases before choosing a structure.

## Where we stopped
<!-- bite: 419145df-9b10-427d-a6b9-5c6b705e26e3 -->

Lesson 01 ended with an empty database 0 and a proven connection. Nothing is stored yet: `DBSIZE` answered 0. This lesson creates the keys every later lesson in this subject uses: the dish hashes, the session and counter strings, the leaderboard sorted set, the tag sets that lesson 04 turns into indexes, and the order-events stream.

## Terms used in this lesson
<!-- bite: 1ef9be67-7663-4cf9-9b34-c8c8040f9c02 -->

1. **Key**: This is the exact name used to find one stored value, such as `dish:1`. Finding by key needs the whole key, never a search inside values.
2. **String**: This is a key holding one byte string, such as a session id mapped to its user. Numbers stored as strings can be incremented atomically.
3. **TTL**: This stands for time to live. It is how long a key may live before Redis deletes it on its own, set with `EX` seconds or `PX` milliseconds; `TTL` reporting $-2$ means the key is absent and $-1$ means it has no expiry.
4. **Hash**: This is a map of field-value pairs stored under one key, such as a dish with `name`, `price` and `portions` fields read field by field.
5. **List**: This is an ordered collection of strings under one key, pushed and popped at either end, such as a job queue taken from the head.
6. **Set**: This is an unordered collection of unique strings under one key, such as today's unique visitors, where adding a duplicate changes nothing.

## More terms used in this lesson
<!-- bite: 8e47b6fe-f36c-44e2-875e-6a2e5492326e -->

7. **Sorted set**: This is a set where every member carries a numeric score, such as a dish takings score, ordered by score so ranks and ranges are single commands.
8. **Stream**: This is an append-only log of entries under one key, each entry holding named fields and a generated id, such as order events consumed by a worker group.
9. **Consumer group**: This is a set of named workers sharing one stream, each entry delivered to one worker until acknowledged, such as the kitchen group reading order events.
10. **HyperLogLog**: This is a probabilistic structure estimating how many distinct members were added, using about 12 kilobytes for any count, such as approximate daily uniques where exactness is not worth the memory.

## 1. Strings: sessions, counters and prices that expire
<!-- bite: 754184ba-4fbc-4770-844f-21818c5d33c7 -->

A string key holds one value. With `EX` it gains a lifetime; with `NX` (set only if absent) it becomes a lock or a create-once record; as a number it supports atomic `INCR` and friends. Mama Put uses strings for login sessions (`session:<id>` holding the user id and role), for rate-limit counters (`rate:<phone>` incremented per request and expiring with the minute), and for the cached menu price while PostgreSQL still owns the true price.

```text
SET session:ada-42 user:1 EX 1800
SET rate:+2348030000001 0 EX 60
INCR rate:+2348030000001
```

Money, when it must be counted in Redis at all, stays whole naira in an integer-shaped string, incremented exactly, never as a floating value: the same discipline as the relational subject's whole-naira columns, for the same reason that totals must add exactly.

## 2. Hashes: one dish, one key
<!-- bite: 9a780f61-0652-4cb0-901c-e4d68e67d659 -->

A dish is read as one form on the menu page, so it stores as one hash key `dish:<id>` whose fields are the dish's facts. One `HGETALL` returns the whole form; one `HGET` returns one box; `HINCRBY` moves a numeric field such as portions left without reading the form first:

```text
HSET dish:1 name "Jollof rice" price 1500 kcal 640 protein 18 portions 12
HGET dish:1 price
HINCRBY dish:1 portions -2
```

The seed dishes keep the canonical names and prices from the other subjects: Jollof rice 1500, Beans and plantain 1200, Pounded yam and egusi 2500, Suya platter 2000, Fried rice 1800 and Moi moi 900. The hash is a cache of the menu page, rebuilt from PostgreSQL whenever it expires or is invalidated; the authoritative dish row never lives here alone.

## 3. Lists and sets: queues and uniques
<!-- bite: 0d0404f6-f061-48f9-af11-a8fc3f155521 -->

A list answers "what is next?" Push with `RPUSH`, take with `LPOP` for a queue (first in, first out), or `LPUSH` with `LPOP` for a stack (last in, first out). Index access in the middle is the expensive end, so lists earn their keep at the ends. A set answers "who, without duplicates?" `SADD` ignores repeats, `SCARD` counts members, `SISMEMBER` tests one, and `SINTER`, `SUNION` and `SDIFF` combine sets — the raw material lesson 04 builds its secondary structures from.

For approximate unique counting at scale, a HyperLogLog (in the reference material's structure tour) trades exactness for a fixed small footprint: adding the same visitor twice still counts once, and the estimate carries roughly a one percent error the reference names. Mama Put uses exact sets for today's visitors and would reach for the probabilistic counter only when the set itself becomes the memory problem.

## 4. Sorted sets: the leaderboard
<!-- bite: 6a79da16-087f-4a32-9e9f-b835796f34c1 -->

Every member of a sorted set carries a score, members stay unique, and the set stays ordered by score. Rank commands read from either end: `ZREVRANK` answers position counting down from the top score, `ZRANGE ... REV` lists highest first (the older `ZREVRANGE` spelling still works and is what the scratch replies below used), and `ZINCRBY` adds takings to a member atomically. The dish leaderboard stores each canonical order's takings as scores: Jollof 7500 across its live orders, Suya 6000, Fried rice 3600, Moi moi 3600 and Beans and plantain 1200.

The same shape answers "due now" questions elsewhere: a delayed-job queue stores the due time as the score and reads everything due with a range read. One structure, two orderings jobs.

## 5. Streams: the order pad kept
<!-- bite: df0fc5c6-9ffb-4c3f-bbb1-3f17eb0c1b98 -->

A stream is an append-only log. `XADD events:orders * order 1 status paid` appends an entry with a server-generated id and named fields; `XLEN` counts entries; `XRANGE` reads a span. Consumer groups turn the log into work sharing: `XGROUP CREATE` starts a group at a starting id, each worker reads unprocessed entries with `XREADGROUP`, and `XACK` marks an entry done. Entries read but not acknowledged stay pending and visible to `XPENDING`, which is how a crashed kitchen worker's orders get seen again instead of lost.

Streams are the one structure here that behaves like a record of what happened — and even they are a notification-and-replay lane beside PostgreSQL, not the order book of record. If the stream and the orders table disagree, the orders table wins and the stream is rebuilt or trimmed.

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

- **No record is the record.** Every structure here is a cache, counter, queue or notification lane beside PostgreSQL. Loss of Redis must be survivable by rebuilding from the record; lesson 08 prices that rebuild.
- **One structure per key, fixed by the first write.** Writing a string command against a hash key is refused. Renaming a structure means a new key and a cutover, which lesson 10 treats as a migration.
- **Wrong type of string numbers refuse.** `INCR` on `notanumber` errors. The structure trusts its writers; there is no column type to catch a badly shaped value.
- **Sets and lists grow without a bound you set.** A visitors set for a year, or a queue nobody drains, grows until eviction chooses for you in lesson 06. Bound them with expiries and trims on purpose.
- **Redis Search and JSON modules exist but are not this subject.** The core server taught here has no secondary indexes natively; lesson 04 builds them from sets and sorted sets instead of importing a module's answers.

## Check your understanding
<!-- bite: 5184a6d2-c2e1-405e-94b0-71284a3f889c -->

Try each one before you open the answer.

1. <!-- q: mcq id="fd907b9f" -->
   A dish is read whole on every menu page and its portions field is decremented by two tills at once. Which structure fits?

   - [ ] One string per field, four keys per dish
   - [x] One hash key per dish, portions moved by `HINCRBY`
   - [ ] One sorted set of all dishes
   - [ ] One stream entry per dish view

   <details><summary>Answer</summary>

   Hash. One key carries the whole form (`HGETALL` in one command, worked example 2), and `HINCRBY` decrements atomically, so the two tills cannot lose each other's update.
   </details>

2. <!-- q: open id="ec02e299" -->
   Why does a rate-limit counter live as a string with `EX`, rather than as a field in a hash?

   <details><summary>Answer</summary>

   Model answer: the limit is per phone per minute, so the whole key is the window — `INCR` counts atomically and `EX 60` deletes the window on schedule. As a hash field it would share one key's lifetime with unrelated fields and need manual window bookkeeping.
   </details>

3. <!-- q: exact id="d355984a" -->
   `SADD visitors:today ada bola ada chidi bola` runs on scratch. What does `SCARD visitors:today` answer?

   <details><summary>Answer</summary>

   3. Duplicates are refused by the set itself: ada, bola and chidi are the $\mathbf{3}$ unique members, as in worked example 4.
   </details>

4. <!-- q: mcq id="c44fc942" -->
   A kitchen group has read two stream entries and acknowledged none. What does `XPENDING` report?

   - [ ] 0 pending, because reading is delivering
   - [x] 2 pending, owned by the reading worker
   - [ ] The group is deleted
   - [ ] Only acknowledged entries count as pending

   <details><summary>Answer</summary>

   2 pending. Delivery transfers ownership, not completion; `XACK` is the completion signal, and pending entries are exactly how a crashed worker's work stays visible — worked example 5.
   </details>

5. <!-- q: open id="b8724d48" -->
   Which Mama Put facts must never make Redis their only home, and what wins when copies disagree?

   <details><summary>Answer</summary>

   Model answer: orders, payments and money — the PostgreSQL record. Redis copies (menu cache, streams, leaderboard scores) are rebuildable lanes; on any disagreement the PostgreSQL row wins and the Redis copy is refreshed from it.
   </details>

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
<!-- bite: 8a05dcd1-16f8-4a2c-bf18-4ecaf7d3f719 -->

You are ready for the next note when you can, without looking:

- name the structure for a session, a dish, a queue, a unique count, a ranking and an event log, and say which command reads each in one trip;
- state the three `TTL` answers and what each proves;
- say which Mama Put facts stay in PostgreSQL no matter how fast Redis feels.

**Recap:** keys are named after the lookup path; strings expire and count, hashes carry one form per key, lists queue at their ends, sets refuse duplicates, sorted sets rank by score, and streams keep the order pad with pending work visible. Everything here is a rebuildable lane beside the PostgreSQL record.

**Previous:** [[databases/engines/redis/01-installing-redis-and-connecting|01 — Installing Redis and Connecting]].

**Next:** [[databases/engines/redis/03-querying|03 — Querying]]. The structures get their query shapes: batched reads, pipelines that cut round trips, scans that never block, and atomic Lua scripts.

## Related
<!-- bite: 472e0445-32a9-4391-9b59-53a14a2f8c2e -->

- Home subject for the key-value model: [[databases/40-nosql-models-1|40 — NoSQL Models 1: Documents and Wide Columns]], whose session lifetime this lesson turns into Redis commands.
- Relational starting point: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]], and the same six dishes as tables in [[databases/engines/postgresql/02-modelling-the-data|PostgreSQL 02 — Modelling the Data]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 6f95c28e-7e23-49ee-ac88-f9ef5a5dbf81 -->

**Level:** Beginner. Lesson 02 of the Redis subject. Covers strings with TTL (time to live) and atomic counters, hashes for dishes, lists as queues, sets for uniques with a HyperLogLog mention, sorted sets for the takings leaderboard, and streams with consumer groups for order events, plus the plain statement that Redis is not the system of record for orders or money. Folded from the former NoSQL reference section 4.2 (strings, lists, sets, sorted sets, hashes, HyperLogLog and streams) and section 2.2's key-value framing, adapted to Mama Put and credited here rather than copied; the older `HMSET` spelling and `ZREVRANGE` family are flagged in-lesson as older forms, with `ZREVRANGE` retained because the scratch replies used it. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): counter and TTL answers, the hash field count and decrement, leaderboard ranks and increment, set cardinality and queue order, stream length, group read and pending count were reproduced there and are labelled scratch; canonical-seed counts (Ada's orders, the full takings table) are modelled in Python in `scripts/diagrams/db_engines_redis.py` and say so.
