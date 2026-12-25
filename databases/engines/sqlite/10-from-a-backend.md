---
id: 66beaef5-b6d7-480b-8229-6d2bd3078321
---

# From a Backend

**Using SQLite from a backend is opening file connections inside your own processes, with no server, no network hop and no pool-side queue: each connection is library state in its process, writers serialize on the one file with busy refusals or waits, and values travel as bound parameters.**

## Before you start
<!-- bite: 71b37c09-025a-4f91-8f35-7fe6d6c0c36c -->

You need:

- the pragma ledger and per-connection functions from [[databases/engines/sqlite/09-operating-it|09 — Operating It]];
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for connection budgeting and migration discipline in general. This lesson teaches the SQLite-facing side of backend work: connections without a server, bound parameters, guarded updates, and `user_version` migrations, and links back instead of repeating the theory.

**After this lesson you will be able to:**
1. explain why a connection pool cannot multiply writers on one SQLite file, with the busy refusal as evidence;
2. give each thread and process its own connection, and quote the driver's cross-thread refusal;
3. bind values by question mark and by name, and show an injection-shaped string staying data;
4. run a guarded take by parameters and an expand-contract migration tracked by `PRAGMA user_version`.

**How to study it:** every claim here ends in a row count, a refusal, or a pragma reading. Where a backend habit from server engines does not translate, the lesson says so plainly instead of borrowing its vocabulary.

## What using SQLite from a backend is
<!-- bite: edc9e6ab-de16-4ce9-b34f-e69c0160839c -->

A backend pool assumes a server with many connections, so what replaces the pool when the database is a file, and how do parameters, guarded takes and migrations behave honestly? The connection string is a file path. Authentication is the operating-system account's file permission. Session state (foreign keys on, busy timeout, registered functions) is re-established by each connection's own setup code, every time, because none of it lives anywhere else. That is not a diminished version of the server story; it is a different story, and this lesson teaches it as-is.

## Think of it like this
<!-- bite: d2424ea5-5b20-4483-a568-a973e2b2cf86 -->

Think of each app process as a clerk with its own key to Mama's ledger book. A pool of clerks does not create more chopping boards: there is still one board, and a clerk who cannot claim it is told so at once (or waits out a busy timeout you configured). Handing your key to another clerk mid-shift is refused by the driver; each clerk carries their own key, set up the same way.

**Where the picture stops working.** Keys here are connection objects with thread rules enforced by the driver, and the board queue is a lock-and-retry policy in your code, not a clerk with a ticket roll. The picture also hides that reports can read copies ([[databases/engines/sqlite/07-replication-and-scaling|lesson 07]]) while orders write the one file: reads and writes part ways at the copy, which a kitchen counter never does.

## Where we stopped
<!-- bite: 090d7daa-c11e-43c8-818b-a5a812f361b8 -->

[[databases/engines/sqlite/09-operating-it|Lesson 09]] ended with the ledger sorted (journal mode stored, switches per-connection), busy timeouts read at 0 and 5000 ms, `ANALYZE` statistics refreshed, and a formatter function living on exactly one connection. This closing lesson puts connections to work: pool honesty, thread honesty, parameters, the guarded take under binding, and a migration that expands, backfills in batches, and contracts, tracked by the file's own version number.

## Terms used in this lesson
<!-- bite: c9133d93-bb4d-40a0-a03e-21f2048b786b -->

1. **Connection**: This is one open library conversation with a file, created per process or thread by a `connect` call naming a path. It carries its own pragma switches, timeouts and registered functions.
2. **Pool**: This is a cache of reusable connections a server engine hands to requests. On SQLite a pool can cache per-thread connections, but it cannot multiply writers: the file still admits one at a time.
3. **Bound parameter**: This is a value sent separately from the SQL text, written `?` positionally or `:name` by name. The engine treats it as data, never as SQL syntax.
4. **Guarded update**: This is an `UPDATE` whose `WHERE` clause carries the precondition (portions available), so the affected row count is the verdict: 1 row taken, 0 rows refused.
5. **user_version**: This is `PRAGMA user_version`, an integer stored in the file and used here as the schema-step ledger: read it to know which migrations have run, write it as each step lands.
6. **Expand-contract**: This is the migration shape taught here: add a nullable column (expand), backfill it in small batches, switch reads and writes to it, then drop the old shape (contract), each step deployable on its own.

## 1. Connections without a server: pooling honesty
<!-- bite: cf1b9997-40ca-4910-bfb8-8bcfe0685035 -->

There is no `max_connections` to budget against, because there is no server counting sessions. The budget that replaces it is processes and writers: each app process opens its own connection (per thread, see below), sets its own switches (`foreign_keys` on, a chosen `busy_timeout`, WAL where reads must run beside writes), and all of them contend for the one writer's seat on the file.

Scratch proved the seat singular inside one process: A held `BEGIN IMMEDIATE` updating Suya portions; B's write on a timeout-zero connection was refused, code 5. A pool of ten yields nine refusals (or waits), never a second writer: writers allowed stays $\mathbf{1}$ for pools of 1, 2 or 10 and for 1 or 3 processes.

Thread honesty came from the driver, run on scratch: using a Python connection created in one thread from another was refused with `ProgrammingError` — objects created in a thread can only be used in that same thread (wording paraphrased only for its thread ids). The operating rule follows: one connection per thread (or a serialized connection with the driver's thread-sharing explicitly enabled by the program, a choice this lesson names without running). Sharing casually is not a grey area the file tolerates; it is an error before SQL begins.

## 2. Parameters travel separately
<!-- bite: b8739a57-78f2-4be7-80b5-53b7ee9803bf -->

Bind every value; interpolate none:

```python
con.execute("SELECT id FROM dishes WHERE name = ?", ("Jollof rice",))
con.execute("SELECT id FROM dishes WHERE name = :n", {"n": "Jollof rice"})
```

Scratch answered dish 1 under both spellings. The injection-shaped string `x' OR '1'='1`, bound as a value, returned $\mathbf{0}$ dishes: to the engine it is a name nobody has, not syntax anybody wrote. That is the entire defence, and it works because the value never becomes part of the statement text.

The guarded take rides on the same binding, with the verdict in the row count ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s shape, now parameterised):

```sql
UPDATE dishes
SET portions_left = portions_left - ?
WHERE id = ? AND portions_left >= ?
RETURNING portions_left;
```

Scratch, on the seeded pot after section 1's one-portion update (12 down to 11): taking 3 returned the row at $\mathbf{8}$ left; taking 999 returned $\mathbf{0}$ rows and changed nothing. No read-then-write window exists for a second writer to enter, because the guard and the change are one statement by the one writer.

## 3. Migrations by user_version, expand then contract
<!-- bite: c824d681-b0ad-4006-9684-30fd9f361608 -->

SQLite stores one integer the application may use as its schema-step ledger: `PRAGMA user_version`. Scratch read $\mathbf{0}$ on the fresh canonical file. Each migration step bumps it as it lands; a connection can read it at startup and refuse to run against a file from the wrong step. It is bookkeeping you maintain, not a migration framework: no runner, history table or locking helper comes with it.

The expand-contract shape ran end to end on scratch. Expand: `ALTER TABLE dishes ADD COLUMN description TEXT` (nullable, no default tricks). Backfill in small batches: six dishes updated two at a time, three batches, each a tiny transaction a live file can interleave with readers. Contract: `ALTER TABLE dishes DROP COLUMN description`, dishes still counting 6. `user_version` was set to $\mathbf{2}$ as the step's receipt.

What was not run, stated plainly: bigger surgery (renaming keys, changing types, splitting tables) needs the table-rebuild procedure — create the replacement table, copy, drop the old, rename, rebuild indexes, all with foreign keys handled explicitly. That procedure is named here as the honest route; its full multi-step choreography under live writers is queued for live runs, and no lesson sentence claims it as demonstrated. Add-column, backfill and drop-column are the demonstrated core.

## Worked example 1: a pool cannot multiply writers
<!-- bite: 9c4b6f26-fd9a-428a-96f3-72805c0103c1 -->

**Formula.** Writers admitted per file $= 1$ regardless of connections held: $\text{writers} = 1$ for pools of 1, 2 or 10 connections and for 1 or 3 processes; the rest wait or are refused.

**Knowns:** scratch ran two connections in one process. A held `BEGIN IMMEDIATE` and updated Suya portions from 12. B, timeout zero, wrote the same row.

**Want:** B's outcome, and the writer count for larger pools $= ?$

## Worked example 1 continued: a pool cannot multiply writers
<!-- bite: f0b7ef38-778c-4d79-bd32-05d66256811b -->

**Put in the values:** B was refused with code $\mathbf{5}$, `database is locked`, on scratch. Extrapolating the run shape, not inventing a new measurement: a pool of 10 connections in that posture yields 1 writer and 9 waiters-or-refusals; 3 processes yield 1 writer per file and 2 processes waiting-or-refused. The multiplier the pool changes is patience (busy timeout policy, [[databases/engines/sqlite/09-operating-it|lesson 09]]), never writer count.

The cross-thread run beside it raised `ProgrammingError` before any SQL. One connection per thread, each fully set up, is the shape this engine asks for.

![Writers admitted stay at one while connections and processes multiply around the file.](images/sq-10-one-writer.svg)

## Worked example 2: the injection-shaped string stays data
<!-- bite: 6da61f78-66ec-4337-a047-1eac808e4d51 -->

**Formula.** Bound values are data: a lookup by bound name returns rows whose stored name equals the value, $\text{rows} = |\{\text{dishes} : \text{name} = \text{value}\}|$.

**Knowns:** dishes hold `Jollof rice` (id 1) among six names. Two bound values are tried: the text `x' OR '1'='1` and the real name `Jollof rice`, positionally and by name.

**Want:** rows returned for each $= ?$

## Worked example 2 continued: the injection-shaped string stays data
<!-- bite: b6a3ac6b-09de-4842-9683-2aadfe3e65ba -->

**Put in the values:** the injection-shaped value returned $\mathbf{0}$ dishes on scratch; the real name returned exactly $\mathbf{1}$ dish (id 1), by question-mark binding and again by named binding `:n`.

The string never reached the parser as syntax because it never travelled inside the SQL text. Interpolating values into statement strings would have executed the `OR`, turning a name lookup into a match-everything scan; binding is the whole fix, and it costs one `?`.

![Bound parameters return zero dishes for an injection-shaped value and dish 1 for the real name.](images/sq-10-parameter-probe.svg)

## Worked example 3: the guarded take, parameterised
<!-- bite: 750e99d8-5166-415b-9615-5caf50e35adf -->

**Formula.** Take $n$ if and only if the guard holds: rows returned $= 1$ when $\text{portions} \ge n$ (with $\text{portions} - n$ returned), else $\mathbf{0}$ rows and no change.

**Knowns:** Suya portions stood at 11 after worked example 1's update. Attempts: take 3 with id and guard bound; then take 999 likewise.

**Want:** rows returned and portions afterwards for each attempt $= ?$

## Worked example 3 continued: the guarded take, parameterised
<!-- bite: 63421b7e-320b-4845-a584-5fe609f7cb4b -->

**Put in the values:** taking 3 returned $\mathbf{1}$ row, `RETURNING` portions at $\mathbf{8}$ ($11 - 3$). Taking 999 returned $\mathbf{0}$ rows, portions unchanged at $\mathbf{8}$.

One statement decided both: the `WHERE` guard made the second attempt match no row instead of driving the pot negative, and the first attempt's row count was the application's licence to tell the customer the plate is coming. [[databases/engines/sqlite/05-transactions-and-concurrency|Lesson 05]]'s take needed literal values; lesson 10's needs only binding.

![A guarded take of 3 returns the row at 8 portions left, while a take of 999 returns no rows and changes nothing.](images/sq-10-guarded-take.svg)

## Worked example 4: expand, backfill in batches, contract
<!-- bite: c6e51b4e-5595-4912-a217-3e7de73738bc -->

**Formula.** A `user_version`-tracked expand-contract lands in deployable steps: $\text{batches} = \lceil 6 / 2 \rceil = 3$ batches of 2 dishes, with the ledger bumped $0 \to 2$ as the receipt.

**Knowns:** six dishes, `user_version` reading 0. Expand adds nullable `description`; backfill writes two descriptions per batch; contract drops the column.

**Want:** batch count, the ledger readings, and the final dish count $= ?$

## Worked example 4 continued: expand, backfill in batches, contract
<!-- bite: abae9a94-7575-4bb5-9e5e-dabeda61c12f -->

**Put in the values:** batches ran $2 + 2 + 2 = 6$ dishes across $\mathbf{3}$ batches on scratch, after which the description column counted 6 non-null values. `ALTER TABLE ... DROP COLUMN description` then contracted the schema, dishes still counting $\mathbf{6}$, and `PRAGMA user_version` read $\mathbf{2}$.

The shape is the point more than the column: every step (add nullable, backfill small, drop) is safe to deploy and safe to resume, with `user_version` as the file's own progress marker. The bigger table-rebuild surgery for type or key changes is named in section 3 and queued, not demonstrated; nothing here claims otherwise.

![Expand with a nullable column, backfill six dishes two at a time, then contract by dropping the column.](images/sq-10-migration-steps.svg)

## Common pitfalls
<!-- bite: c8f1c836-c991-41e7-bd8a-c080b07ce8ac -->

1. **Budgeting a server pool against a file.** There is no `max_connections`; a pool of 10 still admits 1 writer. Budget processes, patience (busy timeouts), and read copies instead.
2. **Sharing one connection across threads.** Scratch's driver refused it with `ProgrammingError` before SQL ran. One connection per thread, each fully set up.
3. **Interpolating values into SQL text.** The injection-shaped probe returned all rows only in that imagined world; bound, it returned 0. Bind everything, always.
4. **Read-then-write takes.** The window between statements is where races live on server engines; here the guarded `UPDATE` closes it in one statement with the row count as verdict.
5. **Forgetting per-connection setup in pooled code.** Foreign keys, busy timeout and registered functions are connection state ([[databases/engines/sqlite/02-modelling-the-data|lesson 02]] and [[databases/engines/sqlite/09-operating-it|lesson 09]]); a fresh pooled connection without setup is unpoliced.
6. **Running migrations as one giant step.** Expand, backfill in small batches (2 at a time here), then contract, with `user_version` recording progress, so any step can resume.

## Limits: where the backend contract bends
<!-- bite: ec41a24d-cebe-42f5-8763-5d821bfd29ed -->

- **One writer per file is the ceiling.** Scaling writes means sharding files or moving engines; pooling, WAL and patience rearrange waiting, they do not raise the ceiling.
- **Table-rebuild migrations are queued.** Key or type surgery needs the create-copy-drop-rename procedure with explicit foreign-key handling; only add, backfill and drop columns were run here.
- **Functions are backend code.** Application-defined functions ([[databases/engines/sqlite/09-operating-it|lesson 09]]) must be registered by every connection that calls them, and their cost lands in your process.
- **Shell-driven operations are labelled.** `.import`, `.backup` and friends were not run without the shell; the Python equivalents quoted are the measured path.

## Check your understanding
<!-- bite: 1a425434-d95e-4e61-8dbb-22409c56b989 -->

Try each one before you open the answer.

1. <!-- q: exact id="eac99fc4" answer="1" -->
   A pool holds 10 connections to one SQLite file. How many simultaneous writers does the file admit, as demonstrated with 2 connections on scratch?

   <details><summary>Answer</summary>

   1. The second connection was refused with code 5 while the first wrote; ten connections change the waiting count, not the writer count.
   </details>

2. <!-- q: mcq id="85009293" -->
   A bound parameter carries the text `x' OR '1'='1` into a name lookup. What happens on scratch?

   - [ ] Every dish is returned, because the OR executes
   - [x] Zero dishes: the value is data, and no dish has that name
   - [ ] The statement is refused as malformed SQL
   - [ ] The first dish is returned as a fallback

   <details><summary>Answer</summary>

   Zero dishes. Binding keeps the value out of the SQL text entirely, so the injection shape is just an unmatched name.
   </details>

3. <!-- q: open id="f3807229" -->
   Your pooled connections intermittently accept bad foreign keys. Name the likely cause in one sentence.

   <details><summary>Answer</summary>

   Model answer: `PRAGMA foreign_keys` is per-connection and off by default, so pooled connections created without the setup step are unpoliced until each one sets it on.
   </details>

4. <!-- q: exact id="c0934765" answer="8" -->
   Suya portions stand at 11 (after one pooling-probe update from 12). A guarded take of 3 succeeds. How many portions remain?

   <details><summary>Answer</summary>

   8, by $11 - 3$, the value the scratch `RETURNING` clause produced.
   </details>

5. <!-- q: mcq id="1eceeb3d" -->
   A connection object created in the main thread is used from a worker thread in Python. What did scratch show?

   - [ ] It works, threads share connections safely
   - [x] `ProgrammingError`, before any SQL runs
   - [ ] A `database is locked` refusal with code 5
   - [ ] Silent corruption of the file

   <details><summary>Answer</summary>

   `ProgrammingError`: SQLite objects created in a thread can only be used in that same thread. Give the worker its own connection.
   </details>

## Check your understanding: worked problems
<!-- bite: d4e319b1-96a9-4e29-9810-aeda57d75dd0 -->

Fresh backends, same methods.

1. <!-- q: exact id="4a266934" answer="3" -->
   Six dishes are backfilled two at a time. How many batches is that, as in worked example 4?

   <details><summary>Answer</summary>

   3, by $6 / 2$: two dishes per batch across three batches.
   </details>

2. <!-- q: open id="6eeb44c8" -->
   Write the guarded-take statement shape with bound parameters and name the verdict signal.

   <details><summary>Answer</summary>

   Model answer: `UPDATE dishes SET portions_left = portions_left - ? WHERE id = ? AND portions_left >= ? RETURNING portions_left;` The verdict is the returned row count: 1 row taken, 0 rows refused.
   </details>

3. <!-- q: exact id="cb4c93df" answer="2" -->
   `PRAGMA user_version` starts at 0 and a migration step sets it. What does it read after the expand-contract of worked example 4?

   <details><summary>Answer</summary>

   2, the stamped receipt of the completed step, readable by the next connection at startup.
   </details>

4. <!-- q: open id="dbb6fd3e" -->
   A proposal says "raise the pool to 50 connections so writes scale". Give the honest one-paragraph correction.

   <details><summary>Answer</summary>

   Model answer: writes do not scale with connections on one file; the file admits one writer at a time and the rest wait (busy timeout) or are refused (code 5). Raise patience or shard files/engines if write throughput is the goal; the pool only rearranges who waits.
   </details>

## Practice: the backend contract, in SQL
<!-- bite: 42385dc1-0ab5-426c-a8a8-e2aed7b5f231 -->

1. Open two connections to one seeded file in one process; reproduce the code-5 writer refusal, then the cross-thread `ProgrammingError` with a worker thread.
2. Run both parameter probes (question-mark and named, injection-shaped and real) and record 0 and 1.
3. Run the parameterised guarded takes of 11-to-8 and the 999 refusal.
4. Run the expand-contract: read `user_version`, add the column, backfill in three batches of two, drop it, stamp the version, and recount.

**Done when** your second writer is refused by name, your worker thread is refused by the driver, the injection shape matches nothing, the pot moves 12 to 11 to 8 and refuses 999, and `user_version` reads 2 over six intact dishes.

## Before moving on
<!-- bite: 437fc88d-a3e5-4667-9bc9-33853321b563 -->

This lesson closes the SQLite subject. You are ready to operate it when you can, without looking:

- explain the one-writer file and per-thread connections without borrowing server-pool vocabulary;
- bind every value and decide takes by row count;
- run an expand-contract migration stamped by `user_version`, and name the rebuild procedure you have not run.

**Recap:** connections are per-process library state with no server pool behind them: pools multiply waiting, never writers (1 writer beside code-5 refusals on scratch); threads get their own connections or a driver refusal; parameters keep injection-shaped text as data (0 rows) while real names match (1 row); the guarded take moved Suya portions 12 to 11 to 8 and refused 999 by row count; and the expand-contract backfilled 6 dishes in 3 batches under `user_version` 0 to 2. Across the subject, every SQL result, plan detail, lock refusal, page count and byte size was run on scratch library 3.51.2 through Python's `sqlite3` module, with shell-only forms, Litestream behaviour, table-rebuild choreography and multi-process contention labelled or queued rather than claimed.

**Previous:** [[databases/engines/sqlite/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the SQLite subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for another database you never run a server for, continue in [[databases/engines/dynamodb/index|DynamoDB]], or see the same data layer in documents with [[databases/engines/mongodb/index|MongoDB]].

## Related
<!-- bite: 426b0307-cd8e-4b19-b190-5e318e20eac5 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Subject home: [[databases/engines/sqlite/index|SQLite]].

## About this lesson
<!-- bite: 000cc01f-3ba0-49db-ab27-972e58fc03a1 -->

**Level:** Intermediate to advanced. Part of the SQLite subject, closing it. Covers connection pooling honesty for a server-less file (one writer, busy refusals, per-thread connections with the driver's cross-thread refusal), bound parameters by position and name with the injection-shaped probe returning 0 rows, parameterised guarded takes decided by row count, and `user_version`-tracked expand-contract migrations (add column, three batches of two, drop column). Every claim was run on scratch library 3.51.2 through Python: the two-connection code-5 refusal, the thread `ProgrammingError`, parameter results 0 and 1, the guarded take 12 to 11 to 8 beside a 0-row take of 999, and `user_version` 0 to 2 over six dishes. Table-rebuild migrations, shell dot-command operations, deterministic-function flags, and multi-process contention beyond these demos are named and queued in the subject's live-run list rather than claimed.
