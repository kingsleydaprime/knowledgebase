---
id: 3b5855ac-3aa7-4856-b109-a577b7742bad
---

# Transactions and Concurrency

**A Redis transaction is a queued block of commands the server runs back-to-back at `EXEC`, with no other client's commands interleaved — and with no rollback if one of them fails at run time.**

## Before you start
<!-- bite: d3ec203d-77ce-4d7d-8108-249f59ca73c3 -->

You need:

- the guarded structures and Lua scripts from [[databases/engines/redis/03-querying|03 — Querying]], and the dual-write problem from [[databases/engines/redis/04-indexes|04 — Indexes]];
- the theory counterparts first: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] for what together-or-not-at-all means, and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]] for snapshots. This lesson teaches Redis's three narrower tools — `MULTI`/`EXEC`, `WATCH`, and atomic scripts — and links back instead of repeating ACID theory. The headline, stated now: Redis transactions are not rollback transactions, and the scratch replies below prove it.

**After this lesson you will be able to:**

1. queue commands with `MULTI` and run them with `EXEC`, and state which failures abort the block and which sit inside it;
2. guard a read-decide-write sequence with `WATCH` optimistic locking, and read a nil `EXEC` as "someone touched your keys";
3. make read-check-write atomic with a Lua script on one node, for the guarded portions take and the token-checked lock release;
4. say why single-threaded execution removes whole race classes and leaves the multi-step ones to you.

**How to study it:** predict each `EXEC` reply before reading it, especially the two failure shapes. Every reply quoted was run on scratch Redis 7.4.9 with two connections where the story needs a rival, and is labelled scratch.

## What transactions in Redis are
<!-- bite: cb304990-535f-47f8-8445-17bdeb64d68f -->

Queues inside `MULTI` run together until one errors, so what does Redis actually promise when two tills act at once? Atomicity here means isolation of the block, not all-or-nothing durability of its effects: a queued syntax error aborts the whole block before anything runs (`EXECABORT`), while a run-time error (say, incrementing text) is reported inside the `EXEC` array and its neighbours still apply. Two further tools cover the cases `MULTI` cannot: `WATCH` makes an `EXEC` refuse to run if a watched key changed since you read it (optimistic concurrency, retried by your code), and a Lua script makes a read-decide-write sequence one uninterruptible step on the server. Neither tool gives you snapshots, isolation levels or rollback; [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] is where those promises live, and this lesson is honest about living without them.

Underneath all three tools sits the execution model: one thread runs every command to completion before the next, so single commands — `INCR`, `HINCRBY`, `SADD` — never race at all. Concurrency trouble in Redis begins exactly where one command stops being enough.

## Think of it like this
<!-- bite: 82e88189-8061-4566-890e-2397b0d157d1 -->

Think of `MULTI` as writing several slips and handing them over together: the clerk processes your whole stack before the next customer's, but if slip two is written on the wrong form, slips one and three have already been stamped. A Lua script is handing over one slip with the decision written on it ("only stamp if portions cover three"), so the clerk never has to ask you mid-slip. `WATCH` is photocopying the stock card first and checking, before stamping your stack, that nobody inked over your copy meanwhile.

**Where the picture stops working.** Paper stamps are all-or-nothing per slip. Redis `EXEC` is all-together-or-error-inside: the run-time error case stamps the neighbours anyway, which no paper queue would do. The worked examples count those stamps.

## Where we stopped
<!-- bite: 3d51c046-802b-4350-9d46-cfaf2a763bd6 -->

Lesson 04 ended with maintained trays whose dual writes could leave a secondary structure stale by $t$ entries when a crash landed between writes. This lesson supplies the tools for making multi-step changes safe: queueing, watching, and scripting. The portions counter and the rate limiter from earlier lessons return as the test cases.

## Terms used in this lesson
<!-- bite: 824a7645-31cf-4a67-95b0-b15d4105e973 -->

1. **MULTI**: This is the command that starts queueing: following commands answer `QUEUED` and run only at `EXEC`.
2. **EXEC**: This is the command that runs the queued block back-to-back and answers one reply per command, or nil when a `WATCH` was tripped, or an abort error when queueing itself failed.
3. **EXECABORT**: This is the error reply when a command failed while queueing (unknown command, wrong arity), discarding the whole block before anything ran.
4. **WATCH**: This is the optimistic lock: name keys to watch, read them, then `MULTI`/`EXEC` only applies if none changed since; a change makes `EXEC` answer nil and apply nothing.
5. **Atomic**: This describes a script or command that runs to completion with no other client's command interleaved, such as one Lua rate-limit `EVAL`.

## More terms used in this lesson
<!-- bite: af31b1d9-4f2e-46aa-95bf-8c7a24eea394 -->

6. **Optimistic locking**: This is assuming no rival, proceeding, and checking at commit time — `WATCH` aborting your `EXEC` — then retrying the whole read-decide-write sequence.
7. **Discard**: This is abandoning a queued block with `DISCARD`, running nothing, the queue-time cousin of a rollback that never started.

## 1. MULTI and EXEC: together, or with errors inside
<!-- bite: 067e1a6a-da3e-4d91-b5bb-eb21b866f2a2 -->

`MULTI` opens the queue. Each following command is validated enough to answer `QUEUED` or an error immediately; if any fails at this stage, `EXEC` answers `EXECABORT` and nothing runs — the one all-or-nothing case the block offers. If queueing succeeds, `EXEC` runs the block with no interleaving and answers an array with one entry per command. A run-time error (incrementing a text value) occupies its own array slot as an error and the remaining commands still run: the block isolates, it does not roll back. There is no `ROLLBACK` verb, because there is nothing to roll back to; compensation is your code's next commands (lesson 10 returns to that honesty).

```text
MULTI
INCR counter
EXPIRE counter 60
EXEC            # (1, 1) on scratch: new value, expiry result
```

## 2. WATCH: check that nobody moved your keys
<!-- bite: 7e1c304d-52c0-4668-a7a8-5e4b9d833689 -->

`WATCH key...` marks keys on this connection. Read them, decide, then `MULTI` … `EXEC`: if any watched key changed — by any client, including yourself on another connection — since the `WATCH`, `EXEC` answers nil (null) and applies nothing. The caller retries the whole sequence with fresh reads. This is optimistic locking: cheap when contention is rare, a retry loop when two tills fight over the last portions. The scratch trace below shows the watcher reading portions $11$, a rival decrementing to $8$, and the watcher's prepared decrement refused with nil — its decrement never applied, leaving the rival's $8$ intact.

```text
# connection 2
WATCH portions:suya
GET portions:suya        # 11
# connection 1, meanwhile
INCRBY portions:suya -3  # 8
# connection 2 resumes
MULTI
DECRBY portions:suya 3
EXEC                     # nil: watched key changed
```

## 3. Lua scripts: the decision moves to the server
<!-- bite: 15ed116c-86f0-42b0-a090-83f9d4a231b0 -->

A Lua script (lesson 03) reads, decides and writes in one uninterruptible step — the tool for every read-check-write sequence, including lesson 04's dual writes (hash write and tray `SADD` in one script, so the crash window inside one node closes). Two Mama Put shapes carry this lesson. The guarded take: read portions, decrement only if they cover the order, answer $1$ or $0$. The lock release: delete the lock key only if its token is still yours, answering $1$ or $0$:

```lua
-- guarded take, KEYS[1]=portions key, ARGV[1]=quantity
if tonumber(redis.call('GET', KEYS[1])) >= tonumber(ARGV[1]) then
  redis.call('DECRBY', KEYS[1], ARGV[1]); return 1
end
return 0
```

```lua
-- lock release, KEYS[1]=lock key, ARGV[1]=your token
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0
```

Both were scratch-verified below, including the wrong-token refusal. Note the boundary honestly: single-node scripts are atomic; in cluster mode a script may only touch keys sharing one hash tag (lesson 07), and long scripts stall every client behind them.

## 4. The single thread, stated plainly
<!-- bite: 534fd2f9-3e6f-4ddf-8a5e-be0a2b109f87 -->

Every command runs to completion before the next begins, on one thread. That is why `INCR` needs no lock, why taken portions cannot be double-sold by two single decrements that each checked first (the take must still be guarded — two separate read-then-decrement commands from two clients can interleave, which is exactly the Lua shape above), and why `MULTI` blocks need no interleaving rule beyond "yours runs whole". The race classes Redis removes are the intra-command ones; the inter-command ones — read, decide, write across separate trips — are yours to script or watch. [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]]'s snapshot machinery answers a different question (steady pictures for readers) that this engine answers by simply having one writer thread and no versions at all.

## Worked example 1: the happy block
<!-- bite: 3da5a220-fc95-4094-b1be-186e1638fda9 -->

**Formula.** `EXEC` replies $=$ queued commands, in order, each the command's own result. Queueing reply per command $=$ `QUEUED`.

**Knowns:** `MULTI`, then `INCR counter`, then `EXPIRE counter 60`, on scratch.

**Want:** the queueing replies and the `EXEC` array $= ?$

## Worked example 1 continued: the happy block
<!-- bite: 92c34670-951d-4847-9ec7-c7059f38873d -->

**Put in the values:** `MULTI` answered `OK`; both commands answered `QUEUED` and nothing had run yet — `counter` between queueing and `EXEC` does not exist for other clients. `EXEC` answered the array $\mathbf{(1, 1)}$: the increment's new value $1$, then the expiry's result $1$. Two commands, one uninterruptible run, two honest replies.

![A two-command MULTI block applied together at EXEC, replies in order.](images/rd-05-multi-exec.svg)

## Worked example 2: a queueing error aborts everything
<!-- bite: 0dabd75d-69ea-4c7c-9d3e-f8df53deeeb3 -->

**Formula.** If any command fails while queueing, `EXEC` answers `EXECABORT` and runs $0$ of the queued commands.

**Knowns:** `MULTI`, then an unknown command name, then `INCR counter2`, on scratch.

**Want:** the `EXEC` reply, and `counter2` afterwards $= ?$

## Worked example 2 continued: a queueing error aborts everything
<!-- bite: 0bc9a8de-f4aa-4bb0-abe3-cb859079b1a0 -->

**Put in the values:** the unknown command answered an error at queue time, the `INCR` still answered `QUEUED`, and `EXEC` answered `EXECABORT` — transaction discarded because of previous errors. Afterwards `GET counter2` answered nil: the block ran $\mathbf{0}$ commands, including the innocent queued increment. This is the only all-or-nothing the block offers, and it protects against malformed slips, not against run-time surprises — the next example.

## Worked example 3: a run-time error stamps the neighbours anyway
<!-- bite: a748c26d-4904-47d2-830e-1b9361b89821 -->

**Formula.** Run-time errors occupy their own `EXEC` array slot; sibling commands before and after still apply. Applied count $=$ queued commands minus the erroring ones, with no rollback of the applied ones.

**Knowns:** `str1` holds the text `notanumber`. Block: `INCR ran:first`, `INCR str1`, `INCR ran:last`, on scratch.

**Want:** the `EXEC` array, and both neighbour keys afterwards $= ?$

## Worked example 3 continued: a run-time error stamps the neighbours anyway
<!-- bite: 9abd8d42-9bf0-44e0-aedb-2123eae7c509 -->

**Put in the values:** `EXEC` returned $\mathbf{(1, error, 1)}$ — an error slot between two successes, exactly as run. Afterwards `GET ran:first` answered $\mathbf{1}$ and `GET ran:last` answered $\mathbf{1}$: both neighbours applied and stayed applied. Whoever expected a rollback would now have to compensate by hand (decrement both back), because the server kept the partial stamps. This single scratch trace is the lesson's headline: `MULTI`/`EXEC` is isolation without rollback, and designs that need together-or-not-at-all must reach for a script that checks before it writes (next examples), or for PostgreSQL.

![One bad command inside EXEC does not roll back its neighbours on either side.](images/rd-05-runtime-error.svg)

## Worked example 4: the watcher refuses to stamp
<!-- bite: 183d6aae-ce36-4ddb-af65-854534fe3d1a -->

**Formula.** With a watched key changed by a rival between `WATCH` and `EXEC`, the block applies $0$ commands and `EXEC` answers nil. The retry re-reads and re-decides from scratch.

**Knowns:** portions start at $11$. Connection 2 `WATCH`es and reads $11$. Connection 1 decrements by $3$ to $8$. Connection 2 queues a decrement by $3$.

**Want:** connection 2's `EXEC` reply, and the final portions value $= ?$

## Worked example 4 continued: the watcher refuses to stamp
<!-- bite: 3d480672-e38f-4603-97f5-696f5064fca9 -->

**Put in the values:** the rival's write touched the watched key, so connection 2's `EXEC` answered $\mathbf{nil}$ and applied nothing. Portions remain $\mathbf{8}$ — the rival's $11 - 3$, unmolested by the aborted block. The watcher retries: re-read $8$, re-decide (still covers 3), re-queue, and this time `EXEC` applies. Optimism won the common case (no rival on the retry) and lost honestly on the contended one, with the retry loop as the stated price.

![The watcher aborts because a rival wrote first: EXEC answers nil and nothing applies.](images/rd-05-watch-abort.svg)

## Worked example 5: guarded take and token-checked release
<!-- bite: 506e8dc5-aae3-4224-aa15-7ddfc11a93f1 -->

**Formula.** Take returns $1$ and subtracts the quantity iff portions $\ge$ quantity, else $0$ and subtracts nothing. Release returns $1$ and deletes iff the stored token equals the caller's, else $0$ and keeps the key.

**Knowns:** portions $8$ (after the worked example 4 rival). Lock `lock:order:42` set `NX PX 30000` with token `tok1`; a rival `NX` attempt followed.

**Want:** take-3 result and portions after, take-99 result, and both release answers $= ?$

## Worked example 5 continued: guarded take and token-checked release
<!-- bite: 57cc3f95-b173-42a9-b0d2-8f76e9d64217 -->

**Put in the values:** take $3$ returned $\mathbf{1}$ and left portions at $8 - 3 = \mathbf{5}$. Take $99$ returned $\mathbf{0}$ and left $\mathbf{5}$ unchanged — the guard refused before any write, one script, no interleaving window. For the lock: the second `SET ... NX` answered nil (already held), release with the wrong token returned $\mathbf{0}$ (key kept), release with `tok1` returned $\mathbf{1}$ (key deleted). The token check is what stops an expired-then-renewed lock being deleted by its previous, timed-out holder; a bare `DEL` would have passed any of these tests wrongly.

![Guarded take from 8 portions: taking 3 leaves 5; taking 99 is refused and leaves 5.](images/rd-05-guarded-take.svg)

![Releasing a lock only with the owning token: wrong token keeps the key, owning token deletes it.](images/rd-05-lock-release.svg)

## Common pitfalls
<!-- bite: 684593aa-0154-4231-b9e6-01b33cd29458 -->

1. **Expecting rollback from `EXEC`.** A run-time error leaves applied neighbours applied (worked example 3). Compensation is application code, or the check moves into a script before any write.
2. **Reading after `WATCH` on the wrong connection.** `WATCH` binds to one connection; watching on connection A and queueing on B watches nothing. Watch, read and execute on the same connection, or use a script.
3. **Testing a lock with bare `DEL`.** If your lock expired and a rival took it during your pause, bare `DEL` deletes the rival's lock. Delete only through the token-checking script (worked example 5).
4. **Guarding with read-then-write across trips.** Two clients reading portions $5$ both pass a client-side check for $3$; one decrement lands on $2$, the other on $-1$. Guard inside one script or one `WATCH`ed block.
5. **Writing long Lua loops believing they are free.** Atomic means everyone waits. A script sorting a million-member set stalls the single thread; paginate or precompute instead.
6. **Treating `EXEC` nil as an error to retry blindly.** Nil means a watched key moved: re-read fresh state and re-decide — blindly re-sending the same writes can oversell the very portions the abort protected.

## Limits: where these tools bend
<!-- bite: cb480c15-ef82-4199-9c88-660b531e288f -->

- **No rollback, no snapshots, no isolation levels.** `MULTI` isolates a block's execution; it cannot undo partial application, and readers have no steady picture beyond "the latest value". ACID-shaped needs belong to PostgreSQL; see [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]].
- **Scripts are single-node atomic.** Cluster mode restricts a script to keys sharing one hash tag (lesson 07); multi-slot scripts are refused, and no cluster was run for this subject's script claims beyond the statements above.
- **The single thread is a ceiling.** Atomic scripts and long commands block all clients behind them. Throughput is the thread's speed, which lesson 09 monitors as latency, not as a lock queue.
- **WATCH retries can starve under contention.** A hot key watched by many tills aborts most attempts; the guarded-take script, deciding on the server, is the better tool when contention is the norm.
- **Compensation is a design, not a verb.** Where partial application must be undone, the application writes the undo commands and the audit trail (lesson 10). Nothing in Redis tracks what your block meant.

## Check your understanding
<!-- bite: b7ed4114-e621-4b11-95fa-8c8ca48f5e69 -->

Try each one before you open the answer.

1. <!-- q: mcq id="82a9f6bb" -->
   Inside `EXEC`, the second of three queued commands errors at run time. What is true of the first and third?

   - [ ] Both are rolled back
   - [x] Both still applied; only the erroring slot failed
   - [ ] Both are skipped
   - [ ] The whole block retries automatically

   <details><summary>Answer</summary>

   Both applied. Run-time errors occupy their own array slot and roll nothing back — worked example 3's `(1, error, 1)`. Only queue-time errors abort the block (`EXECABORT`).
   </details>

2. <!-- q: open id="0c012e74" -->
   Why does a lock release need the token-checking script rather than a plain `DEL`?

   <details><summary>Answer</summary>

   Model answer: your lock may have expired during a pause and a rival may now hold the key; plain `DEL` would delete the rival's valid lock. The script deletes only if the stored token is still yours, worked example 5.
   </details>

3. <!-- q: exact id="4e1f9e92" answer="13" -->
   Portions stand at 20. A guarded Lua take of 7 runs. What remains?

   <details><summary>Answer</summary>

   13. The guard passes ($20 \ge 7$), the script decrements, and $20 - 7 = \mathbf{13}$ remains, worked example 5's shape.
   </details>

4. <!-- q: mcq id="3840d2ac" -->
   Your `EXEC` answers nil after a `WATCH`. What happened, and what is the correct next step?

   - [ ] The server crashed; reconnect and resend blindly
   - [x] A watched key changed; re-read, re-decide, retry the block
   - [ ] A queued command was malformed; fix its syntax
   - [ ] The transaction committed early

   <details><summary>Answer</summary>

   A watched key changed between `WATCH` and `EXEC`, so the block applied nothing. Re-read the fresh value and re-decide before retrying — worked example 4. Malformed queueing is `EXECABORT`, not nil.
   </details>

5. <!-- q: open id="93d1bb3d" -->
   Two tills each read portions 5 on their own screens, check "covers 3", then decrement. What goes wrong without one of this lesson's tools, and which two tools fix it?

   <details><summary>Answer</summary>

   Model answer: both checks pass against the same $5$, both decrements land, and portions end at $5 - 3 - 3 = -1$ — three orders promised against five plates. A Lua guarded take makes read-check-decrement one server step (worked example 5), or `WATCH` makes the loser's `EXEC` answer nil for a retry against fresh state (worked example 4).
   </details>

## Check your understanding: worked problems
<!-- bite: 18975203-7c6d-45d3-bb75-17d9fcf38f1a -->

Fresh numbers, same methods. The first two answers are asserted in the diagram script's quiz checks.

1. <!-- q: exact id="015aba95" answer="13" -->
   Portions stand at 20 and a guarded Lua take of 7 succeeds. How many portions remain?

   <details><summary>Answer</summary>

   13. $20 - 7 = \mathbf{13}$, the take returning 1 with the decrement applied in one script, worked example 5.
   </details>

2. <!-- q: exact id="85fb7de5" answer="0" -->
   Portions stand at 20 and a guarded Lua take of 25 runs against a limit-style guard ("decrement only if portions cover the take"). What does the script return?

   <details><summary>Answer</summary>

   0. $20 < 25$, so the guard refuses before any write and returns $\mathbf{0}$, portions still 20 — worked example 5's take-99 shape.
   </details>

3. <!-- q: open id="5cdfe0ad" -->
   A block queues `INCR a`, an unknown command, `INCR b`. State the `EXEC` reply and both keys afterwards.

   <details><summary>Answer</summary>

   Model answer: `EXECABORT`, and neither `a` nor `b` exists afterwards — queue-time failure discards the whole block before anything runs, worked example 2. (Contrast worked example 3's run-time partial apply.)
   </details>

4. <!-- q: open id="65b464db" -->
   A `WATCH`ed block reads portions 9, a rival takes 4 (portions 5), then your block tries to take 9. State your `EXEC` reply, the portions value, and your correct retry decision.

   <details><summary>Answer</summary>

   Model answer: `EXEC` answers nil and applies nothing (portions $5$, from the rival alone). The retry re-reads $5$, decides $5$ does not cover $9$, and refuses the order — the abort protected you from overselling against a stale read, worked example 4.
   </details>

## Practice: queue, abort, watch, guard
<!-- bite: df829002-a8b5-4786-b988-36f69f444ba1 -->

1. `MULTI`, `INCR counter`, `EXPIRE counter 60`, `EXEC` — predict the `(1, 1)` array before running.
2. Queue an unknown command between two increments; confirm `EXECABORT` and that neither key was created.
3. Queue `INCR ran:first`, an increment of a text key, `INCR ran:last`; confirm both neighbours stand at 1 and explain why no rollback undid them.
4. In two terminals: `WATCH` portions at 11 on one, decrement to 8 on the other, then `EXEC` on the watcher — observe nil. Finish with the Lua guarded take (3 succeeds from 8 leaving 5; 99 refused) and the token-checked lock release (wrong token 0, owning token 1).

**Done when** the happy block answers `(1, 1)`, the malformed block aborts whole, the run-time block leaves both neighbours at 1, the watcher aborts to nil, and the script's take-99 returns 0 with portions unchanged.

## Before moving on
<!-- bite: 90fdea4b-0f62-4c82-9035-406ac0f17c0d -->

You are ready for the next note when you can, without looking:

- recite the two failure shapes (`EXECABORT` whole, run-time partial) and which verb answers each;
- run a `WATCH` read-decide-execute and read a nil `EXEC` correctly;
- write the guarded-take and token-release scripts from memory, and say what atomicity they buy.

**Recap:** commands are atomic because one thread runs them whole; `MULTI`/`EXEC` queues a block that runs uninterruptible but never rolls back; `WATCH` adds optimistic refusal with caller retries; Lua scripts move the decision to the server for read-check-write sequences. Together-or-not-at-all with undo remains PostgreSQL's promise, borrowed here only where the fast lane truly needs it.

**Previous:** [[databases/engines/redis/04-indexes|04 — Indexes]].

**Next:** [[databases/engines/redis/06-how-it-stores-data|06 — How It Stores Data]]. In-memory speed meets its bills: snapshots, the append-only file, the memory cap and eviction when the counter's RAM fills.

## Related
<!-- bite: 7e04b048-ef83-4a54-9b4d-0809d9765faa -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], for the promises this lesson deliberately does not make.
- Indexed dual writes made atomic: [[databases/engines/redis/04-indexes|04 — Indexes]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 18881196-c0e0-451d-b18e-d57e226321af -->

**Level:** Intermediate. Lesson 05 of the Redis subject. Covers `MULTI`/`EXEC` queueing with its two failure shapes (`EXECABORT` at queue time, partial apply with an error slot at run time), `WATCH` optimistic locking with two-connection traces, Lua atomic scripts for the guarded take and the token-checked lock release, and the single-threaded execution model. Folded from the former NoSQL reference section 4.4 (Lua scripting), section 4.5 (distributed lock shapes, with the Redlock algorithm's multi-node argument not carried — the single-node NX-plus-token script here is what was scratch-verified) and section 4.1's single-threaded claim, adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the `(1, 1)` block, the `EXECABORT` discard leaving its key absent, the `(1, error, 1)` partial apply leaving both neighbours at 1, the two-connection `WATCH` abort to nil, the guarded take 8 to 5 with take-99 refused, and the lock release answers 0 then 1 were reproduced there and are labelled scratch. Cluster-mode script limits are modelled in lesson 07 and queued live; no multi-node Redlock behaviour is claimed.
