---
id: 20e70eab-122d-4189-9854-0d0cf23fe5a3
---

# Querying 1: Commands, Pipelines, Scripts and SCAN

**Querying in Redis is sending exactly-named commands whose replies are the answer, with no server-side planning at all.**

## Before you start
<!-- bite: 2a0d43a1-5320-4a4a-8255-bc5299d08a70 -->

You need:

- the structures from [[databases/engines/redis/02-modelling-the-data-1|02 — Modelling the Data 1: Keys and the Six Structures]] stored on your scratch server;
- the theory counterpart first: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] teaches asking questions of stored data at all, and [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]] for how a server turns a question into work. This lesson teaches Redis's command shapes for the same job, and links back instead of repeating them. There is no planner and no optimiser here: you are the planner, and the trip count is your plan cost.

**After this lesson you will be able to:**

1. read several keys in one trip with `MGET` and write several commands in one trip with a pipeline, quoting the scratch trip counts;
2. run a Lua script with `EVAL` so a read, a check and a write happen atomically, and say what that costs;
3. walk a key space with `SCAN` instead of the blocking `KEYS`, and count what each visited;
4. publish and subscribe for fire-and-forget messages, and state exactly what is lost when nobody listens.

**How to study it:** count trips before commands in every example. Every reply quoted was run on scratch Redis 7.4.9 and is labelled scratch; elapsed times belong to that machine.

## What querying in Redis is
<!-- bite: aa04f84e-cd1e-4ea4-8fca-77e2e4cb9df3 -->

One GET is a round trip, a hundred pipelined commands are also one, so how do you ask Redis questions that stay fast under a lunch rush? There is no `WHERE` clause to optimise and no join to reorder: the key you name is the question, and the structure you chose in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] decides which verbs exist. What you optimise instead is the conversation itself — how many round trips a page of answers costs, whether a multi-step check runs atomically inside one script, and whether a key-space walk blocks every other client while it runs. The home lesson's query ideas (ask for what you need, no more) survive; their Redis form is trip arithmetic.

This lesson queries the fast lane built in [[databases/engines/redis/02-modelling-the-data-1|lesson 02]]: dish hashes, counters, the leaderboard and the events stream, plus the two bulk shapes (pipelines and scans) every busy Redis eventually needs.

## Think of it like this
<!-- bite: c4facdd6-3f5c-4f86-b14f-04b47d00e555 -->

Think of each round trip as walking to the counter and back. Three separate questions are three walks. Writing all three questions on one slip is one walk, and the clerk answers them in order on the same slip — that is a pipeline. A Lua script is handing the clerk the whole slip with instructions ("count this call, and only refuse the fourth") so no other customer interrupts between reading your slip and acting on it.

**Where the picture stops working.** Paper slips do not block the queue. `KEYS *` does: one command that makes the clerk stop serving everyone behind it while the whole key space is searched. The worked examples count walks and find the one command that empties the shop.

## Where we stopped
<!-- bite: 64cf4b5f-b0a3-4a8e-b923-c1a37ef60213 -->

[[databases/engines/redis/02-modelling-the-data-1|Lesson 02]] ended with dish hashes, an expiring counter at 3, the leaderboard headed by jollof at 7500, a duplicate-refusing visitors set, and a two-entry order stream with a kitchen group holding 2 pending. This lesson asks those structures questions: batched reads, one-trip pipelines, an atomic rate-limit script, a safe key walk, and a published message with one listener.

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

Every [[databases/engines/redis/02-modelling-the-data-1|lesson 02]] structure answers its native question in one command: `HGETALL` for a form, `SISMEMBER` for a badge test, `ZREVRANK` for a rank, `XLEN` for a log length. The reply is the whole answer because the structure was chosen for that question. When a page needs several independent keys, the next two shapes — `MGET` for reads and pipelines for mixed commands — collapse the trips without changing the answers.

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

Client libraries offer the same shape (`pipeline()` in the reference's Node examples, corrected to today's `redis` package in [[databases/engines/redis/18-from-a-backend-1|lesson 18]]); the trip arithmetic is identical whatever sends the bytes.

## 3. Lua scripts: decide on the server
<!-- bite: 9e25becd-a812-4af1-9d59-f2d35b8adac7 -->

A Lua script runs inside the server as one atomic step: `redis.call` inside the script is a command other clients cannot interleave with. The rate limiter is the teaching shape — increment, set the window expiry on the first call, refuse past the limit — written once and run for every request:

```lua
local c = redis.call('INCR', KEYS[1])
if c == 1 then redis.call('EXPIRE', KEYS[1], ARGV[2]) end
if c > tonumber(ARGV[1]) then return 0 end
return 1
```

Sent as `EVAL script 1 rate:ada 3 60`, five calls on scratch answered 1, 1, 1, 0, 0: three allowed, then refused, with the counter and its window held together by the script's atomicity. Scripts that read a value, decide, and write a different value are the standard tool; [[databases/engines/redis/08-transactions-and-concurrency-1|lesson 08]] builds the guarded portions take and the lock release on exactly this shape. Scripts are cached by the server under a hash (`SCRIPT LOAD` then `EVALSHA` exist for that, from the reference), and long scripts block every other client while they run — keep them short, a rule [[databases/engines/redis/16-operating-it-1|lesson 16]] prices.

## 4. Walking the key space: SCAN, never KEYS
<!-- bite: c58d5293-729d-42f2-ba93-d06ee484af0e -->

`KEYS pattern` returns every matching key in one reply and blocks the server start to finish. On a teaching key space that is merely rude; on 200,000 production keys it is an outage with a command name. `SCAN cursor MATCH pattern COUNT n` walks incrementally: each reply carries a batch of matches and the next cursor, `"0"` ends the walk, and `COUNT` is a sizing hint for the slice, not a promise. Duplicates may appear across a walk that runs while keys change, and a key present for the whole walk is guaranteed to appear — the contract is "visit everything stable", not "visit each exactly once".

```text
SCAN 0 MATCH dish:* COUNT 100
SCAN 17 MATCH dish:* COUNT 100
```

## 5. Pub/sub: messages with no mailbox
<!-- bite: 19306527-f64f-4f82-ac0c-3f23882a6d5f -->

`SUBSCRIBE channel` parks a connection to receive copies of every later `PUBLISH channel message`; the publish reply itself counts the receivers reached, which on scratch answered 1 with one subscriber listening. The corollary is the lesson: a message published with zero subscribers answers 0 and is gone. Pub/sub is a doorbell, not a mailbox — anything that must survive a missed moment belongs in a stream ([[databases/engines/redis/02-modelling-the-data-1|lesson 02]]) or a list queue, and pub/sub handles only "tell whoever is listening right now". A connection that has subscribed can do nothing else until it unsubscribes, which is why real backends keep a dedicated subscriber connection ([[databases/engines/redis/18-from-a-backend-1|lesson 18]]).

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

## Before moving on
<!-- bite: e308fec3-d737-4f5b-87f9-fdd6185f9238 -->

You can say when to pipeline, when to script, why SCAN replaces KEYS and what pub/sub drops. **Next:** [[databases/engines/redis/05-querying-2|05 — Querying 2: Commands, Pipelines, Scripts and SCAN, Worked]], which counts it on real commands: trips saved, a rate limit in one script, KEYS against SCAN, and one subscriber.

## Related
<!-- bite: fa9a7034-2114-4c46-b797-624a8e925520 -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] for asking questions at all, and [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]] for the planner Redis conspicuously lacks.
- Backend use: [[backend/09-caching/01-redis-1/index|Redis 1]] for the same commands met from application code.
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: d417412d-55bc-4fe1-add7-87c91c874cc4 -->

**Level:** Beginner. Part of the Redis subject, part 1 of 2 on querying. Covers single-key commands, `MGET`/`HMGET`, pipelines priced in round trips, Lua `EVAL` scripts (single-node, scratch-verified), the `SCAN` cursor walk against blocking `KEYS`, and pub/sub delivery with no store. Folded from the former NoSQL reference section 4.3 (pub/sub), section 4.4 (Lua scripting and `SCRIPT LOAD`/`EVALSHA` shapes, taught as shapes here) and the pipeline passage of section 4.9 (corrected to today's client in [[databases/engines/redis/18-from-a-backend-1|lesson 18]]), adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the `MGET` array, the 100-command pipeline ending at 100, the five-call rate-limit answers `1, 1, 1, 0, 0`, the 200-key `KEYS` count and `SCAN` walk, and the publish receiver count of 1 were reproduced there and are labelled scratch; elapsed time (0.7 ms) is a machine example. Cluster-mode script restrictions are queued for the live list in [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]'s About.
