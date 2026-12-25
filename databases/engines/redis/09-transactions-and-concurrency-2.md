---
id: 3b5855ac-3aa7-4856-b109-a577b7742bad
---

# Transactions and Concurrency 2: MULTI, WATCH and Lua, Worked

**MULTI and EXEC queue commands and run them together, WATCH cancels the block if a watched key changes, and a Lua script runs as one step.**

## Before you start
<!-- bite: d3ec203d-77ce-4d7d-8108-249f59ca73c3 -->

You should have read [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]], which covered `MULTI`/`EXEC`, `WATCH`, atomic Lua scripts and the single thread. This lesson carries straight on from it.

## What happens inside a transaction
<!-- bite: 04d64ffb-ae23-479a-b52f-f1c284033e87 -->

Transactions and Concurrency 1 gave you `MULTI`/`EXEC`, `WATCH` and Lua. What actually happens when an error or a rival lands inside the block?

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
- **Scripts are single-node atomic.** Cluster mode restricts a script to keys sharing one hash tag ([[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]); multi-slot scripts are refused, and no cluster was run for this subject's script claims beyond the statements above.
- **The single thread is a ceiling.** Atomic scripts and long commands block all clients behind them. Throughput is the thread's speed, which [[databases/engines/redis/16-operating-it-1|lesson 16]] monitors as latency, not as a lock queue.
- **WATCH retries can starve under contention.** A hot key watched by many tills aborts most attempts; the guarded-take script, deciding on the server, is the better tool when contention is the norm.
- **Compensation is a design, not a verb.** Where partial application must be undone, the application writes the undo commands and the audit trail ([[databases/engines/redis/18-from-a-backend-1|lesson 18]]). Nothing in Redis tracks what your block meant.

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

**Previous:** [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]].

**Next:** [[databases/engines/redis/10-how-it-stores-data-1|10 — How It Stores Data 1: Snapshots, the AOF and Eviction]]. In-memory speed meets its bills: snapshots, the append-only file, the memory cap and eviction when the counter's RAM fills.

## Related
<!-- bite: 7e04b048-ef83-4a54-9b4d-0809d9765faa -->
- Previous: [[databases/engines/redis/08-transactions-and-concurrency-1|08 — Transactions and Concurrency 1: MULTI, WATCH and Lua]] — `MULTI`/`EXEC`, `WATCH`, atomic Lua scripts and the single thread.

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], for the promises this lesson deliberately does not make.
- Indexed dual writes made atomic: [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: 18881196-c0e0-451d-b18e-d57e226321af -->

**Level:** Intermediate. Part of the Redis subject, part 2 of 2 on transactions and concurrency. Covers `MULTI`/`EXEC` queueing with its two failure shapes (`EXECABORT` at queue time, partial apply with an error slot at run time), `WATCH` optimistic locking with two-connection traces, Lua atomic scripts for the guarded take and the token-checked lock release, and the single-threaded execution model. Folded from the former NoSQL reference section 4.4 (Lua scripting), section 4.5 (distributed lock shapes, with the Redlock algorithm's multi-node argument not carried — the single-node NX-plus-token script here is what was scratch-verified) and section 4.1's single-threaded claim, adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the `(1, 1)` block, the `EXECABORT` discard leaving its key absent, the `(1, error, 1)` partial apply leaving both neighbours at 1, the two-connection `WATCH` abort to nil, the guarded take 8 to 5 with take-99 refused, and the lock release answers 0 then 1 were reproduced there and are labelled scratch. Cluster-mode script limits are modelled in [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]] and queued live; no multi-node Redlock behaviour is claimed.
