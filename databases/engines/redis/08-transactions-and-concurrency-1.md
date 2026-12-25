---
id: a18440b9-98dc-4e98-a2c2-339999c34eb1
---

# Transactions and Concurrency 1: MULTI, WATCH and Lua

**A Redis transaction is a queued block of commands the server runs back-to-back at `EXEC`, with no other client's commands interleaved — and with no rollback if one of them fails at run time.**

## Before you start
<!-- bite: 5f5c19cb-a80f-4d9c-abca-5dd3590d7abd -->

You need:

- the guarded structures and Lua scripts from [[databases/engines/redis/04-querying-1|04 — Querying 1: Commands, Pipelines, Scripts and SCAN]], and the dual-write problem from [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]];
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

[[databases/engines/redis/06-indexes-1|Lesson 06]] ended with maintained trays whose dual writes could leave a secondary structure stale by $t$ entries when a crash landed between writes. This lesson supplies the tools for making multi-step changes safe: queueing, watching, and scripting. The portions counter and the rate limiter from earlier lessons return as the test cases.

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

`MULTI` opens the queue. Each following command is validated enough to answer `QUEUED` or an error immediately; if any fails at this stage, `EXEC` answers `EXECABORT` and nothing runs — the one all-or-nothing case the block offers. If queueing succeeds, `EXEC` runs the block with no interleaving and answers an array with one entry per command. A run-time error (incrementing a text value) occupies its own array slot as an error and the remaining commands still run: the block isolates, it does not roll back. There is no `ROLLBACK` verb, because there is nothing to roll back to; compensation is your code's next commands ([[databases/engines/redis/18-from-a-backend-1|lesson 18]] returns to that honesty).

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

A Lua script ([[databases/engines/redis/04-querying-1|lesson 04]]) reads, decides and writes in one uninterruptible step — the tool for every read-check-write sequence, including [[databases/engines/redis/06-indexes-1|lesson 06]]'s dual writes (hash write and tray `SADD` in one script, so the crash window inside one node closes). Two Mama Put shapes carry this lesson. The guarded take: read portions, decrement only if they cover the order, answer $1$ or $0$. The lock release: delete the lock key only if its token is still yours, answering $1$ or $0$:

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

Both were scratch-verified below, including the wrong-token refusal. Note the boundary honestly: single-node scripts are atomic; in cluster mode a script may only touch keys sharing one hash tag ([[databases/engines/redis/12-replication-and-scaling-1|lesson 12]]), and long scripts stall every client behind them.

## 4. The single thread, stated plainly
<!-- bite: 534fd2f9-3e6f-4ddf-8a5e-be0a2b109f87 -->

Every command runs to completion before the next begins, on one thread. That is why `INCR` needs no lock, why taken portions cannot be double-sold by two single decrements that each checked first (the take must still be guarded — two separate read-then-decrement commands from two clients can interleave, which is exactly the Lua shape above), and why `MULTI` blocks need no interleaving rule beyond "yours runs whole". The race classes Redis removes are the intra-command ones; the inter-command ones — read, decide, write across separate trips — are yours to script or watch. [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]]'s snapshot machinery answers a different question (steady pictures for readers) that this engine answers by simply having one writer thread and no versions at all.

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

## Before moving on
<!-- bite: d2ee77bf-1911-4263-b6de-aadb9990c23c -->

You can group commands, guard them with `WATCH` and move a decision into a script. **Next:** [[databases/engines/redis/09-transactions-and-concurrency-2|09 — Transactions and Concurrency 2: MULTI, WATCH and Lua, Worked]], which runs a happy block, both kinds of error, a watcher that refuses and a guarded take.

## Related
<!-- bite: 9c40c3f9-ed45-4e3a-8bf8-36e86c7bd9d7 -->

- Theory counterparts: [[databases/23-transactions-and-acid-1/index|23 — Transactions and ACID 1: Transactions and the Anomalies]] and [[databases/26-mvcc-and-concurrency-control-1/index|26 — MVCC and Concurrency Control 1: How MVCC Works]], for the promises this lesson deliberately does not make.
- Indexed dual writes made atomic: [[databases/engines/redis/06-indexes-1|06 — Indexes 1: Sets and Sorted Sets as Indexes]].
- Subject home: [[databases/engines/redis/index|Redis]].

## About this lesson
<!-- bite: b8f1a685-8b36-47d0-ab92-fde4721bda8b -->

**Level:** Intermediate. Part of the Redis subject, part 1 of 2 on transactions and concurrency. Covers `MULTI`/`EXEC` queueing with its two failure shapes (`EXECABORT` at queue time, partial apply with an error slot at run time), `WATCH` optimistic locking with two-connection traces, Lua atomic scripts for the guarded take and the token-checked lock release, and the single-threaded execution model. Folded from the former NoSQL reference section 4.4 (Lua scripting), section 4.5 (distributed lock shapes, with the Redlock algorithm's multi-node argument not carried — the single-node NX-plus-token script here is what was scratch-verified) and section 4.1's single-threaded claim, adapted to Mama Put and credited here rather than copied. Checked on scratch Redis 7.4.9 (`redis:7-alpine`): the `(1, 1)` block, the `EXECABORT` discard leaving its key absent, the `(1, error, 1)` partial apply leaving both neighbours at 1, the two-connection `WATCH` abort to nil, the guarded take 8 to 5 with take-99 refused, and the lock release answers 0 then 1 were reproduced there and are labelled scratch. Cluster-mode script limits are modelled in [[databases/engines/redis/12-replication-and-scaling-1|lesson 12]] and queued live; no multi-node Redlock behaviour is claimed.
