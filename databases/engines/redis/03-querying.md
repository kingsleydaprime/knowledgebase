---
id: 6eeeb234-23a5-482d-8366-2ba9d9aca1e9
---

# Querying

**Querying in Redis is sending exactly-named commands whose replies are the answer, with no server-side planning at all.**

## Before you start
<!-- bite: f8bd2f73-e2e7-45ad-ae48-bb73fe8ec514 -->

You need:

- the structures from [[databases/engines/redis/02-modelling-the-data|02 — Modelling the Data]] stored on your scratch server;
- the theory counterpart first: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] teaches asking questions of stored data at all, and [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]] for how a server turns a question into work. This lesson teaches Redis's command shapes for the same job, and links back instead of repeating them. There is no planner and no optimiser here: you are the planner, and the trip count is your plan cost.

**After this lesson you will be able to:**

1. read several keys in one trip with `MGET` and write several commands in one trip with a pipeline, quoting the scratch trip counts;
2. run a Lua script with `EVAL` so a read, a check and a write happen atomically, and say what that costs;
3. walk a key space with `SCAN` instead of the blocking `KEYS`, and count what each visited;
4. publish and subscribe for fire-and-forget messages, and state exactly what is lost when nobody listens.

**How to study it:** count trips before commands in every example. Every reply quoted was run on scratch Redis 7.4.9 and is labelled scratch; elapsed times belong to that machine.

## What querying in Redis is
<!-- bite: aa04f84e-cd1e-4ea4-8fca-77e2e4cb9df3 -->

One GET is a round trip, a hundred pipelined commands are also one, so how do you ask Redis questions that stay fast under a lunch rush? There is no `WHERE` clause to optimise and no join to reorder: the key you name is the question, and the structure you chose in lesson 02 decides which verbs exist. What you optimise instead is the conversation itself — how many round trips a page of answers costs, whether a multi-step check runs atomically inside one script, and whether a key-space walk blocks every other client while it runs. The home lesson's query ideas (ask for what you need, no more) survive; their Redis form is trip arithmetic.

This lesson queries the fast lane built in lesson 02: dish hashes, counters, the leaderboard and the events stream, plus the two bulk shapes (pipelines and scans) every busy Redis eventually needs.

## Think of it like this
<!-- bite: c4facdd6-3f5c-4f86-b14f-04b47d00e555 -->

Think of each round trip as walking to the counter and back. Three separate questions are three walks. Writing all three questions on one slip is one walk, and the clerk answers them in order on the same slip — that is a pipeline. A Lua script is handing the clerk the whole slip with instructions ("count this call, and only refuse the fourth") so no other customer interrupts between reading your slip and acting on it.

**Where the picture stops working.** Paper slips do not block the queue. `KEYS *` does: one command that makes the clerk stop serving everyone behind it while the whole key space is searched. The worked examples count walks and find the one command that empties the shop.

## Where we stopped
<!-- bite: 64cf4b5f-b0a3-4a8e-b923-c1a37ef60213 -->

Lesson 02 ended with dish hashes, an expiring counter at 3, the leaderboard headed by jollof at 7500, a duplicate-refusing visitors set, and a two-entry order stream with a kitchen group holding 2 pending. This lesson asks those structures questions: batched reads, one-trip pipelines, an atomic rate-limit script, a safe key walk, and a published message with one listener.

## Terms used in this lesson
<!-- bite: 008935a2-3b84-4e51-8a1d-54154d95a6f9 -->

1. **Command**: This is one verb with its arguments sent to the server, such as `GET dish:1`. Every command runs atomically on its own.
2. **Round trip**: This is one command (or one pipelined batch) sent and its reply read back. Trip count, not command count, prices a query shape here.
3. **Pipeline**: This is many commands written before any reply is read, so they travel in one trip and answer in order, such as 100 `INCR` commands ending at 100.
4. **Lua script**: This is a small program sent with `EVAL` that runs on the server as one atomic unit, reading and writing keys between its own lines with no other client interleaved.
5. **Cursor**: This is the position marker a `SCAN` reply returns, such as `"0"` for done, telling the caller where the walk resumes.

## More terms used in this lesson
<!-- bite: b55068a4-7596-4b5b-8f43-1c111ab83a5b -->

6. **SCAN**: This is the incremental key-space walk: each call visits a slice of the key space and returns the next cursor, so no single call monopolises the server.
7. **KEYS**: This is the one-shot key-space search returning every match in a single reply, blocking the server for its whole duration.
8. **Pub/sub**: This stands for publish and subscribe. A `PUBLISH` delivers a message to whoever is subscribed at that instant; there is no store, no replay and no pending list.
9. **EVAL**: This is the command that runs a Lua script text with declared keys and arguments, answering with the script's return value.

## 1. One key, one command: the base shape
<!-- bite: 8e6cc65c-3d67-470e-8c24-0db31d7ec27b -->

Every lesson 02 structure answers its native question in one command: `HGETALL` for a form, `SISMEMBER` for a badge test, `ZREVRANK` for a rank, `XLEN` for a log length. The reply is the whole answer because the structure was chosen for that question. When a page needs several independent keys, the next two shapes — `MGET` for reads and pipelines for mixed commands — collapse the trips without changing the answers.

```text
MGET dish:1 dish:2 dish:3
HMGET dish:1 name price portions
```

`MGET` is one command reading several string keys. `HMGET` is its hash cousin, reading named fields of one form. Both return arrays in argument order, with a nil placeholder for each missing key.

## 2. Pipelines: many commands, one trip
<!-- bite: 14da1861-2929-4227-a1be-f8738c84c76d -->

A pipeline writes commands before reading replies. The server still executes them one at a time, in order, on its single thread — nothing about the answers changes and nothing becomes atomic. What changes is the network: one trip's latency instead of $n$. That is the whole mechanism, and it is also the limit: a pipeline cannot branch on a reply, because the replies are read only after every command is sent. Decisions belong in scripts (section 3), bulk traffic belongs in pipelines.

```python
# shape only (stdlib socket, as the scratch checks ran it): send all, then read all
sendall(encode(INCR pipe:c) * 100)
replies = read_reply() * 100          # last reply is 100
```

Client libraries offer the same shape (`pipeline()` in the reference's Node examples, corrected to today's `redis` package in lesson 10); the trip arithmetic is identical whatever sends the bytes.

## 3. Lua scripts: decide on the server
<!-- bite: 9e25becd-a812-4af1-9d59-f2d35b8adac7 -->

A Lua script runs inside the server as one atomic step: `redis.call` inside the script is a command other clients cannot interleave with. The rate limiter is the teaching shape — increment, set the window expiry on the first call, refuse past the limit — written once and run for every request:

```lua
local c = redis.call('INCR', KEYS[1])
if c == 1 then redis.call('EXPIRE', KEYS[1], ARGV[2]) end
if c > tonumber(ARGV[1]) then return 0 end
return 1
```

Sent as `EVAL script 1 rate:ada 3 60`, five calls on scratch answered 1, 1, 1, 0, 0: three allowed, then refused, with the counter and its window held together by the script's atomicity. Scripts that read a value, decide, and write a different value are the standard tool; lesson 05 builds the guarded portions take and the lock release on exactly this shape. Scripts are cached by the server under a hash (`SCRIPT LOAD` then `EVALSHA` exist for that, from the reference), and long scripts block every other client while they run — keep them short, a rule lesson 09 prices.

## 4. Walking the key space: SCAN, never KEYS
<!-- bite: c58d5293-729d-42f2-ba93-d06ee484af0e -->

`KEYS pattern` returns every matching key in one reply and blocks the server start to finish. On a teaching key space that is merely rude; on 200,000 production keys it is an outage with a command name. `SCAN cursor MATCH pattern COUNT n` walks incrementally: each reply carries a batch of matches and the next cursor, `"0"` ends the walk, and `COUNT` is a sizing hint for the slice, not a promise. Duplicates may appear across a walk that runs while keys change, and a key present for the whole walk is guaranteed to appear — the contract is "visit everything stable", not "visit each exactly once".

```text
SCAN 0 MATCH dish:* COUNT 100
SCAN 17 MATCH dish:* COUNT 100
```

## 5. Pub/sub: messages with no mailbox
<!-- bite: 19306527-f64f-4f82-ac0c-3f23882a6d5f -->

`SUBSCRIBE channel` parks a connection to receive copies of every later `PUBLISH channel message`; the publish reply itself counts the receivers reached, which on scratch answered 1 with one subscriber listening. The corollary is the lesson: a message published with zero subscribers answers 0 and is gone. Pub/sub is a doorbell, not a mailbox — anything that must survive a missed moment belongs in a stream (lesson 02) or a list queue, and pub/sub handles only "tell whoever is listening right now". A connection that has subscribed can do nothing else until it unsubscribes, which is why real backends keep a dedicated subscriber connection (lesson 10).

## Worked example 1: three values, three trips or one
<!-- bite: e849a087-a0d7-44a5-8103-36ee8561723d -->

**Formula.** Separate reads cost $n$ round trips for $n$ values; one `MGET` of the same $n$ values costs $1$ trip. Answers are identical.

**Knowns:** keys `a`, `b`, `c` hold `1`, `2`, `3`. Scratch `MGET a b c` answered the array `1, 2, 3`.

**Want:** trips for three separate `GET`s, and trips for the one `MGET` $= ?$

## Worked example 1 continued: three values, three trips or one
<!-- bite: 3ffdc317-3c32-4de4-b3a0-3190eee58007 -->

**Put in the values:** three `GET`s cost $\mathbf{3}$ trips, one per value. The `MGET` cost $\mathbf{1}$ trip and returned the same three values in argument order. Nothing about the data changed; only the walking did. At lunch-rush scale this is the difference between a menu page that asks six times and one that asks once — lesson 10 turns the same arithmetic on six dish hashes with one pipeline.

![Three separate reads cost three round trips; one MGET costs one.](images/rd-03-round-trips.svg)

## Worked example 2: one hundred increments in one trip
<!-- bite: 54d79802-3789-4f91-b460-018ea41fe483 -->

**Formula.** A pipeline of $n$ commands costs $1$ round trip and returns $n$ replies in send order. The last reply for $n$ increments from $0$ is $n$.

**Knowns:** 100 `INCR pipe:c` commands pipelined on scratch, replies read after all were sent. Elapsed $0.7$ ms on that machine.

**Want:** trips, replies returned, and the last reply value $= ?$

## Worked example 2 continued: one hundred increments in one trip
<!-- bite: 59b01771-27f3-4996-bec4-fe620078db4d -->

**Put in the values:** trips $= \mathbf{1}$, replies $= \mathbf{100}$, last value $= 100 - 99 + 99$ steps of one each from $0$, which is $\mathbf{100}$. The $0.7$ ms is the scratch machine's shape and will differ on yours; the count $100$ and the trip count $1$ are the portable facts the lesson is built on. Note what the pipeline did not do: no reply was read in time to branch on it. The moment a command's argument depends on an earlier reply, the pipeline ends and a script begins.

![One hundred pipelined increments return one hundred replies ending at 100, in a single trip.](images/rd-03-pipeline-hundred.svg)

## Worked example 3: a rate limit decided inside one script
<!-- bite: b41e6adb-d90c-4809-ab67-34b7c9c28d9e -->

**Formula.** Allowed $= 1$ while the incremented counter $c \le limit$, else $0$, with the counter, the check and the window expiry executed as one atomic script. The window key is born on the first call and dies $60$ seconds later.

**Knowns:** limit $3$, five `EVAL` calls against `rate:ada` on scratch, counter starting absent (read as $0$, first `INCR` makes it $1$).

**Want:** the five answers in order $= ?$

## Worked example 3 continued: a rate limit decided inside one script
<!-- bite: 04e87ded-55ef-47e3-8b88-9931d9460ac4 -->

**Put in the values:** the calls answered $\mathbf{1, 1, 1, 0, 0}$: counters $1, 2, 3$ within the limit of $3$ answered allow, counters $4$ and $5$ answered refuse. The decisive property is not the arithmetic — a client could count to 3 — it is that no rival client interleaved between the `INCR` and the check, so the sixth caller at a busy minute cannot slip between the reading and the refusing. That atomicity is what lesson 05 spends on portions and locks.

![Five rate-limit script calls against a limit of three: three allowed, then refused.](images/rd-03-lua-rate-limit.svg)

## Worked example 4: KEYS blocks, SCAN walks
<!-- bite: df3a2623-afc9-4484-b538-6441a3ead31f -->

**Formula.** Keys to visit is the same either way; the difference is blocking. `KEYS` visits all matches in $1$ reply while blocking; `SCAN` with `COUNT 50` visits the same matches across many replies, never blocking longer than one slice.

**Knowns:** 200 keys `scan:0` to `scan:199` seeded on scratch. `KEYS scan:*` and a `SCAN` loop with `MATCH scan:* COUNT 50` both ran.

**Want:** keys returned by `KEYS`, replies it took, and keys visited by the `SCAN` loop $= ?$

## Worked example 4 continued: KEYS blocks, SCAN walks
<!-- bite: 40b5838f-e741-4c69-a663-f6f666523c9c -->

**Put in the values:** `KEYS` returned $\mathbf{200}$ keys in $\mathbf{1}$ blocking reply — correct, complete, and the reason it is banned in production shapes. The `SCAN` loop visited the same $\mathbf{200}$ keys across multiple cursor replies (the loop ran until the cursor returned to `"0"`), each slice small enough that other clients kept being served between slices. Same answer, different manners: one shout that stops the shop, or a walk that lets everyone through.

![Two hundred seeded keys: one blocking KEYS reply against a SCAN walk over the same keys.](images/rd-03-scan-keys.svg)

## Worked example 5: one subscriber hears the doorbell
<!-- bite: 726fd4ff-694b-4d8f-8220-fc945d327cad -->

**Formula.** Receivers reached $=$ subscribers present at the publish instant. With one subscriber, `PUBLISH` answers $1$ and that subscriber gets one message; with none, it answers $0$ and the message exists nowhere.

**Knowns:** one connection subscribed to `chat:room:1` on scratch; the publisher sent `hello kitchen`.

**Want:** the publish reply, and the subscriber's received message $= ?$

## Worked example 5 continued: one subscriber hears the doorbell
<!-- bite: a5d2f153-dadb-4fa2-8d13-644fab51588b -->

**Put in the values:** `PUBLISH` answered $\mathbf{1}$ receiver, and the subscriber received the message `chat:room:1` / `hello kitchen` — one doorbell ring, heard once. Publish the same text with the subscriber gone and the reply is $\mathbf{0}$: the ring happened in an empty shop. That zero is the safety property of pub/sub and its limit in one number, which is why order events that must not be missed live in the stream instead.

![One subscriber and one published message: the reply counts the single receiver reached.](images/rd-03-pubsub.svg)

## Common pitfalls
<!-- bite: 5789e304-760f-4a2d-b19f-78288710263c -->

1. **Counting commands instead of trips.** A hundred `GET`s in a client loop is a hundred trips however tidy the code looks. Price the conversation, then collapse it with `MGET` or a pipeline.
2. **Branching inside a pipeline.** Replies are read after every command is sent, so "increment only if the read said so" cannot live in a pipeline. That decision belongs in a Lua script.
3. **Using `KEYS` in production shapes.** One blocking reply over the whole key space stalls every other client. `SCAN` with a cursor is the walk; see worked example 4.
4. **Writing long Lua scripts.** A script runs atomically, which also means it blocks everyone else for its whole duration. Short read-check-write scripts are the tool; loops over thousands of keys are not.
5. **Expecting pub/sub to keep messages.** Publish with no subscriber, lose the message, explain the zero. Anything owed to a future reader goes to a stream or a list.
6. **Sharing a subscribed connection for queries.** A connection parked in `SUBSCRIBE` cannot run other commands. Real backends dedicate one connection to listening (lesson 10).

## Limits: where this querying bends
<!-- bite: ceaf4937-2c27-45b4-b3b1-53f156a99b82 -->

- **No planner to save you.** There is no optimiser choosing between access paths; the key you name is the path. A question your keys cannot hear is answered by a scan you wrote, or not at all — lesson 04 builds the structures that make questions hearable.
- **Pipelines are not transactions.** Replies come back in order, but a rival client's commands can land between yours. Atomic decisions are scripts (lesson 05), not batches.
- **Scripts block while they run.** Atomicity is bought with the single thread. A script over a huge structure is a stall with a stack trace.
- **SCAN promises coverage, not uniqueness.** Keys changed mid-walk can repeat. Deduplicate in the caller, or accept the walk as a best-effort census.
- **Single-node scripts were scratch-verified; cluster scripts are queued.** A script touching keys in several hash slots is refused in cluster mode unless the keys share a hash tag (lesson 07). That constraint is modelled there, not run here.

## Check your understanding
<!-- bite: 804be87c-d505-4eba-9c65-612c0454e56d -->

Try each one before you open the answer.

1. <!-- q: mcq id="95d034f0" -->
   A menu page reads six dish hashes one `HGETALL` at a time, six trips. What collapses it to one trip without changing the answers?

   - [ ] A Lua script sorting the dishes
   - [x] One pipeline of the six `HGETALL` commands
   - [ ] `KEYS dish:*`
   - [ ] Six connections at once

   <details><summary>Answer</summary>

   One pipeline: six commands sent before any reply is read travel in one trip and answer in order, worked examples 1 and 2. Sorting is the script's job only if a reply must decide the next command.
   </details>

2. <!-- q: open id="cdbec938" -->
   Why can a pipeline not implement "increment the counter only if it is under 3"?

   <details><summary>Answer</summary>

   Model answer: every command is sent before any reply is read, so the increment cannot depend on the read's answer. The read-check-write decision must run on the server as one Lua script, worked example 3's shape.
   </details>

3. <!-- q: exact id="6372ccbc" answer="5" -->
   Five values are read with five separate `GET` commands. How many round trips does that cost?

   <details><summary>Answer</summary>

   5. One trip per command: $5$ separate `GET`s cost $\mathbf{5}$ trips, against $1$ for one `MGET` or one pipeline, worked example 1.
   </details>

4. <!-- q: mcq id="19337fae" -->
   A `PUBLISH` answers 0 receivers. What happened to the message?

   - [ ] It waits for the next subscriber
   - [x] It is gone; nobody was listening at that instant
   - [ ] It is queued in the channel
   - [ ] The server errored

   <details><summary>Answer</summary>

   Gone. Pub/sub keeps no mailbox: zero receivers at the publish instant means the message exists nowhere, worked example 5. Durable delivery belongs in a stream.
   </details>

5. <!-- q: open id="9f454446" -->
   `SCAN` with `COUNT 50` visited 200 keys. Why is that not 4 replies of exactly 50?

   <details><summary>Answer</summary>

   Model answer: `COUNT` is a sizing hint for each slice's internal work, not a batch-size promise; slices return however many matches their buckets held, and the walk ends only when the cursor returns `"0"`. The guarantee is coverage of stable keys, worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 44975b15-db7b-457a-852e-985cf3fc3165 -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="4cb36677" answer="5" -->
   A rating widget reads five values with five separate `GET` commands, unchanged. How many round trips does one page load cost?

   <details><summary>Answer</summary>

   5. One trip per command: $5$ separate `GET`s cost $\mathbf{5}$ trips, against $1$ for one `MGET` — worked example 1's arithmetic, with the saving available being those 4 trips.
   </details>

2. <!-- q: exact id="f9a638dd" answer="2" -->
   The rate-limit script runs with limit 2. Calls arrive one, two, three. What does the third call answer?

   <details><summary>Answer</summary>

   0 refused. Counters 1 and 2 satisfy $c \le 2$ and answer allow; the third call makes $c = 3 > 2$ and answers $\mathbf{0}$, worked example 3 with a smaller limit.
   </details>

3. <!-- q: open id="d90b82d4" -->
   A job must delete every `tmp:*` key from a database holding 200,000 keys. Name the walk, the danger avoided, and the one `KEYS` fact that makes it wrong here.

   <details><summary>Answer</summary>

   Model answer: a `SCAN` cursor loop with `MATCH tmp:*`, deleting in slices, so other clients are served between slices. `KEYS tmp:*` would return matches in one reply that blocks the single thread for the whole search, worked example 4.
   </details>

4. <!-- q: open id="26677c49" -->
   A subscriber is connected to `chat:room:1`, then disconnects. A message is published, then a new subscriber connects. State both publish outcomes and what the new subscriber holds.

   <details><summary>Answer</summary>

   Model answer: the publish with nobody listening answers 0 and the message is gone (worked example 5); the new subscriber holds nothing until the next publish, because pub/sub has no replay. Anything owed later belongs in a stream.
   </details>

## Practice: batch, script, walk, ring
<!-- bite: fddfe88c-6696-4efd-aa7d-7b9196cb11c3 -->

1. Seed three string keys and read them three ways: three `GET`s, one `MGET`; count the trips of each.
2. Pipeline 100 `INCR` commands with `redis-cli --pipe` (or your client) and confirm the last reply is 100.
3. Run the rate-limit `EVAL` from section 3 five times against a fresh key with limit 3; predict `1, 1, 1, 0, 0` before running.
4. Seed 200 `scan:*` keys, then walk them with `SCAN ... COUNT 50` until the cursor returns `"0"`; count the keys visited, then compare one `KEYS scan:*` reply.

**Done when** the trip counts are 3 against 1, the pipeline ends at 100, the script answers `1, 1, 1, 0, 0`, the walk visits 200 keys without a single blocking reply, and a publish to a subscribed room answers 1 receiver.

## Before moving on
<!-- bite: af8a1ad9-dced-411a-8d1a-6a44fbf84d07 -->

You are ready for the next note when you can, without looking:

- price any read pattern in round trips, and collapse it with `MGET` or a pipeline;
- say when a decision must move into a Lua script, and what atomicity buys;
- walk a key space with `SCAN` and explain why `KEYS` never belongs in a busy path.

**Recap:** Redis querying is exact-name commands priced in trips: batch reads with `MGET`, batch writes with pipelines, decide atomically with short Lua scripts, walk with `SCAN`, and ring the doorbell with pub/sub knowing nothing is kept.

**Previous:** [[databases/engines/redis/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/redis/04-indexes|04 — Indexes]]. With no secondary indexes natively, findable data is a design problem: key naming and sets and sorted sets maintained beside the primary keys.

## Related
<!-- bite: 5a98511d-8973-42b2-b071-5c9bc6e24a6e -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] for asking questions at all, and [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]] for the planner Redis conspicuously lacks.
- Backend use: [[backend/09-caching/01-redis-1/index|Redis 1]] for the same commands met from application code.
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 06c84d15-29ef-48c6-a741-d63d27a09ce6 -->

**Level:** Beginner. Lesson 03 of the Redis subject. Covers single-key commands, `MGET`/`HMGET`, pipelines priced in round trips, Lua `EVAL` scripts (single-node, scratch-verified), the `SCAN` cursor walk against blocking `KEYS`, and pub/sub delivery with no store. Folded from the former NoSQL reference section 4.3 (pub/sub), section 4.4 (Lua scripting and `SCRIPT LOAD`/`EVALSHA` shapes, taught as shapes here) and the pipeline passage of section 4.9 (corrected to today's client in lesson 10), adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the `MGET` array, the 100-command pipeline ending at 100, the five-call rate-limit answers `1, 1, 1, 0, 0`, the 200-key `KEYS` count and `SCAN` walk, and the publish receiver count of 1 were reproduced there and are labelled scratch; elapsed time (0.7 ms) is a machine example. Cluster-mode script restrictions are queued for the live list in lesson 07's About.
