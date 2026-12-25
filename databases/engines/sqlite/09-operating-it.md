---
id: 86357c48-9350-416c-b546-8f1d4bed289b
---

# Operating It

**Operating SQLite is tending one file and the connections that open it: reading pragmas in honest units, watching page and freelist counts, refreshing planner statistics after bulk changes, proving integrity, and remembering that connections carry their own switches and functions.**

## Before you start
<!-- bite: b0429eb2-7fb1-4170-b7ca-653235fd7e3c -->

You need:

- the plans, locks and checkpoints from [[databases/engines/sqlite/08-backups-and-recovery|08 — Backups and Recovery]] and the lessons before it;
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for monitoring, capacity and incident habits in general. This lesson teaches the SQLite instruments: the pragma ledger, busy timeouts, `ANALYZE` statistics, the `dbstat` table, and application-defined functions.

**After this lesson you will be able to:**
1. read the pragma ledger and sort each setting into stored-in-file versus per-connection, with unit conversions proved;
2. explain busy timeouts from both readings run on scratch (0 and 5000 ms) and choose deliberately;
3. refresh and read `sqlite_stat1` after `ANALYZE`, and count a table's pages through `dbstat` where the build provides it;
4. register an application-defined function on one connection and predict the other connection's refusal by name.

**How to study it:** read every pragma on a fresh connection before changing any of them. Most operating surprises in this engine are a per-connection default wearing a stored setting's clothes.

## What operating SQLite is
<!-- bite: 95cb3032-b149-4bb7-b3e3-407002e98801 -->

Operating SQLite is reading pragmas honestly, because some live in the file and some die with the connection, so which is which, and who owns a function your SQL calls? There is no server process to watch memory graphs for, no session list from a daemon, and no settings file the engine consults at boot beyond what is stored in the database file and header. The operating system's file permissions and the host program's connection code are part of the system being operated, which is why this lesson reads Python connection defaults alongside SQL pragmas and labels each reading with where it came from.

## Think of it like this
<!-- bite: 49411e1c-546c-4bd9-a0d6-a66ff24d5030 -->

Think of the database file as Mama's ledger book with some house rules printed inside the cover (the journal mode is one: it stays switched for anyone who opens the book). Each clerk who picks up the book also carries personal habits: whether they check foreign keys, how long they will wait for the chopping board, how big their scratch pad is. Those habits are per-connection pragmas, and a new clerk starts from the shop defaults, not from the previous clerk's choices.

**Where the picture stops working.** House rules printed in the book can still be rewritten by any clerk with write access, and personal habits include executable code (application-defined functions) that runs inside the host program, at its speed and with its permissions. Both facts need operating discipline, not just reading.

## Where we stopped
<!-- bite: c3e8c0cf-e45d-4c10-8d3d-94b9a3ec094b -->

[[databases/engines/sqlite/08-backups-and-recovery|Lesson 08]] ended with backups proven by reopening: API copies and `VACUUM INTO` twins verified by counts and integrity, and older backups restoring older worlds whole. This lesson instruments the living file: the pragma ledger as read on scratch connections, the busy-wait ladder behind [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s refusals, planner statistics after `ANALYZE`, per-table page counts, and a function that exists on exactly one connection.

## Terms used in this lesson
<!-- bite: f176e586-082f-4c46-aedf-4b5f7ba9601f -->

1. **Pragma ledger**: This is the set of `PRAGMA` readings an operator checks first: page and cache sizes, journal and checkpoint settings, timeouts, and connection switches. Each entry must be labelled stored or per-connection before it can be trusted.
2. **Busy timeout**: This is how long a connection waits and retries for a lock before reporting `SQLITE_BUSY`. It is set per connection (`PRAGMA busy_timeout`, or the connect call's timeout in Python) and reads 0 or 5000 ms in this lesson's two run shapes.
3. **Page cache**: This is the per-connection memory holding recently read pages, sized by `PRAGMA cache_size`. A negative reading means kibibytes (KiB): scratch read -2000, which is 2000 KiB.
4. **ANALYZE statistics**: This is the planner data written by `ANALYZE` into `sqlite_stat1`, one stat string per index, used to choose plans ([[databases/engines/sqlite/04-indexes|lesson 04]]). Stale statistics plan from stale guesses.
5. **dbstat**: This is a virtual table reporting per-object page use, where the build includes it. Scratch counted `orders_big` on 568 distinct pages of 684 total; builds without it answer an error, which is itself information.
6. **Application-defined function**: This is a function a host program registers on one connection with `create_function`, such as a naira formatter. It lives in the connection's process, never in the database file, and other connections answer `no such function` until they register their own.

## 1. The pragma ledger, in honest units
<!-- bite: e3ce98ef-c39a-4b43-aa6e-19622df048bb -->

Read these on a fresh scratch connection before touching anything:

```sql
PRAGMA cache_size;          -- -2000
PRAGMA wal_autocheckpoint;  -- 1000
PRAGMA synchronous;         -- 2
PRAGMA busy_timeout;        -- 5000 under Python default connections
PRAGMA journal_mode;        -- wal after the switch below, delete on a fresh file
```

Conversions, proved: negative `cache_size` counts kibibytes, so -2000 is $2000 \times 1024 = 2048000$ bytes per connection. `wal_autocheckpoint` counts pages: 1000 pages is $1000 \times 4096 = 4096000$ wal bytes before an automatic checkpoint. `synchronous` read 2 (FULL); the WAL-mode NORMAL setting is a common named trade this lesson does not run or price.

The sorting that matters most: switch a file to WAL and the setting persists, stored where the file records its journal preference, so a reopened connection reads `wal` on scratch. Switch nothing else and every fresh connection still reads `foreign_keys` 0 and its own busy timeout, because those were never in the file. [[databases/engines/sqlite/02-modelling-the-data|Lesson 02]]'s policeman and [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s instant refusals were both per-connection choices wearing default clothes.

## 2. Busy timeouts: the wait behind the refusal
<!-- bite: 3bb11cd5-617d-44c5-8033-a199fdc737ca -->

[[databases/engines/sqlite/05-transactions-and-concurrency|Lesson 05]]'s code-5 refusals used connections opened with `timeout=0`, and `PRAGMA busy_timeout` on those read $\mathbf{0}$: fail at once. An ordinary Python connection (default timeout 5.0 seconds) reads `busy_timeout` $\mathbf{5000}$: the engine waits and retries for up to five seconds before reporting busy. Both readings were taken on scratch in this lesson, on connections to the same file family; the setting belongs to the connection, not the file, which is why a fleet can mix fail-fast writers and patient reporters deliberately.

Operating rule: choose the wait per connection role, then read the pragma back to prove it landed. An unexamined default is still a choice: 5000 ms of hidden waiting in a request path is latency nobody budgeted, and 0 in a contended writer is a refusal storm.

## 3. ANALYZE, dbstat, and integrity as instruments
<!-- bite: e33986bc-d841-4523-b8f2-2544853b5d18 -->

After bulk loads, refresh the planner's memory:

```sql
ANALYZE;
SELECT stat FROM sqlite_stat1 WHERE tbl = 'orders_big' AND idx = 'idx_ob_dish';
```

Scratch recorded `50000 8334` for the dish index ([[databases/engines/sqlite/04-indexes|lesson 04]]'s reading). To count where a table's pages live, builds with the `dbstat` virtual table answer directly: scratch counted `orders_big` on $\mathbf{568}$ distinct pages of $\mathbf{684}$ total file pages in that build's ledger. And the file's structural proof remains `PRAGMA integrity_check`, answering `ok` on the big copy in this lesson's runs, exactly as it did for [[databases/engines/sqlite/08-backups-and-recovery|lesson 08]]'s backups. Sizes from [[databases/engines/sqlite/06-how-it-stores-data|lesson 06]] (`freelist_count` after deletes, wal bytes between checkpoints) complete the instrument panel: count pages, count free pages, check integrity, refresh statistics, in that order of cheapness.

## 4. Application-defined functions live on one connection
<!-- bite: 99687645-57b8-4017-8eca-7d9336b0b3d7 -->

A host program can teach a connection new SQL functions:

```python
con.create_function("naira_fmt", 1, lambda v: f"NGN {v}")
con.execute("SELECT naira_fmt(1500)").fetchone()  # ('NGN 1500',)
```

Scratch registered exactly that formatter and got `NGN 1500` back. A second connection asked the same question and was refused with `no such function: naira_fmt`. The function is code in the host process, registered per connection; it is not stored in the file, not shared with other processes, and not available to a shell that never registered it. Naming-not-overclaiming rules follow: call it application-defined, never a database feature; expect every connection that uses it to register it; and remember its cost and its errors are the host program's, paid inside query execution.

## Worked example 1: read the ledger in honest units
<!-- bite: 6bcaa348-7022-4dc6-b06c-4fe1ca27220c -->

**Formula.** Convert units before comparing: $\text{cache bytes} = |\text{cache\_size}| \times 1024$ when negative, and $\text{wal threshold bytes} = \text{wal\_autocheckpoint} \times \text{page\_size}$.

**Knowns:** scratch readings: `cache_size` -2000, `wal_autocheckpoint` 1000, `page_size` 4096, `synchronous` 2.

**Want:** cache bytes and the automatic-checkpoint threshold in bytes $= ?$

## Worked example 1 continued: read the ledger in honest units
<!-- bite: 6eba216c-cf22-4b1d-b653-cad291fde1b7 -->

**Put in the values:**

- Cache: $2000 \times 1024 = \mathbf{2048000}$ bytes per connection (the minus sign means "counted in kibibytes", the reading itself being -2000).
- Checkpoint threshold: $1000 \times 4096 = \mathbf{4096000}$ bytes of wal before an automatic checkpoint.
- `synchronous` read $\mathbf{2}$ (FULL) on the fresh file: quote the reading, then choose deliberately for WAL files rather than inheriting silently.

Growth check for the budget habit: ten such connections hold $10 \times 2048000 = 20480000$ bytes of page cache at most, about 19.5 MiB. The ledger is per connection precisely so this multiplication is the operator's job.

![Scratch pragma readings sorted by scope, with cache and checkpoint settings converted to bytes.](images/sq-09-pragma-ledger.svg)

## Worked example 2: two busy timeouts, one file
<!-- bite: 43ad43ce-6a43-41f7-b88e-e467457d145c -->

**Formula.** The busy wait belongs to the connection: $\text{wait} = \text{its own busy\_timeout}$, read back per connection, $0$ for fail-fast and $5000$ ms for Python's default in these runs.

**Knowns:** scratch opened one connection with `timeout=0` ([[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s refusal shape) and one with Python's ordinary default, to the same file family.

**Want:** both `PRAGMA busy_timeout` readings $= ?$

## Worked example 2 continued: two busy timeouts, one file
<!-- bite: 15f2eaff-fe58-4f56-aa71-0a0c786ea055 -->

**Put in the values:** the timeout-zero connection read $\mathbf{0}$; the default connection read $\mathbf{5000}$. Same file, same engine, opposite patience, because the setting lives on the connection.

That is the whole lesson in miniature: [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]]'s instant code-5 refusals were a chosen zero, not the engine's temperament. Set the wait by role (fail-fast writers, patient reporters), then prove it with the pragma reading rather than remembering what you meant to set.

![Milliseconds waited before SQLITE_BUSY: zero on a fail-fast connection, 5000 under Python defaults on scratch.](images/sq-09-busy-timeout.svg)

## Worked example 3: ANALYZE statistics and dbstat pages
<!-- bite: 92b7cc81-a376-49b7-a0d9-ff9a80205047 -->

**Formula.** After `ANALYZE`, `sqlite_stat1` holds per-index stat strings, and `dbstat` counts distinct pages per object: $\text{table pages} = \text{COUNT(DISTINCT pageno)}$ for the object.

**Knowns:** the 50,000-row `orders_big` with a dish index, freshly analyzed on scratch ([[databases/engines/sqlite/04-indexes|lesson 04]]'s build). `integrity_check` also ran.

**Want:** the dish index statistic, the table's page count out of the file total, and the integrity answer $= ?$

## Worked example 3 continued: ANALYZE statistics and dbstat pages
<!-- bite: 78db0c5c-fc49-4c3a-8d95-bf9501f9c451 -->

**Put in the values:** the statistic read $\mathbf{50000\ 8334}$ (entries, then average rows per distinct dish value). `dbstat` counted `orders_big` on $\mathbf{568}$ distinct pages of $\mathbf{684}$ total pages in the file on scratch, the remainder being indexes and schema pages. `PRAGMA integrity_check` answered $\mathbf{ok}$.

Read the three together as an operating panel: statistics say what the planner believes, `dbstat` says where bytes sit, integrity says the structure is sound. A build without `dbstat` reports an error instead of counts; that absence is version-and-build information to queue live, not a licence to guess page counts.

![The dish index statistic, the table page count from dbstat, and the integrity answer as one instrument panel.](images/sq-09-analyze-dbstat.svg)

## Worked example 4: a function that exists on one connection only
<!-- bite: 1940708e-1668-4bcd-9bf2-f32ea1791aad -->

**Formula.** Application-defined functions are registered per connection: answering connections $= 1$ (the registering one), refusing connections $=$ every other, with the refusal naming the function.

**Knowns:** scratch registered `naira_fmt` (one argument, formatting its input) on one connection and queried `naira_fmt(1500)` there and on a second connection.

**Want:** both outcomes $= ?$

## Worked example 4 continued: a function that exists on one connection only
<!-- bite: dc23c457-782b-4c6a-82f3-d86ba97e730e -->

**Put in the values:** the registering connection answered $\mathbf{NGN\ 1500}$. The second connection was refused with `no such function: naira_fmt`, verbatim on scratch.

Nothing was written into the file by registering the function, and closing the registering connection takes the function with it. Any connection that wants the name must register its own implementation, which is why [[databases/engines/sqlite/10-from-a-backend|lesson 10]] treats application-defined functions as backend code with a SQL spelling, never as schema.

![The formatter answers on its registering connection and is unknown by name on any other connection.](images/sq-09-udf-scope.svg)

## Common pitfalls
<!-- bite: b1430b7e-0212-44dc-9d19-971aa8f2fde2 -->

1. **Reading a per-connection pragma as a file property.** `foreign_keys` and `busy_timeout` reset per connection; `journal_mode` persisted on scratch after switching to WAL. Sort the ledger before trusting it.
2. **Leaving busy timeouts at whatever the driver defaulted.** Scratch read both 0 and 5000 ms deliberately; an unexamined 5-second wait is unbudgeted latency in a request path.
3. **Skipping `ANALYZE` after bulk loads.** The planner keeps the old statistics (or none) until you refresh them, as [[databases/engines/sqlite/04-indexes|lesson 04]]'s `50000 8334` row shows the refreshed shape.
4. **Assuming `dbstat` exists everywhere.** This scratch build provided it (568 pages counted). Builds without it error; label the absence instead of inventing counts.
5. **Expecting registered functions to travel with the file.** `naira_fmt` answered `NGN 1500` on its own connection and `no such function` on the next. The file stores no functions.
6. **Watching only the main file.** Wal bytes between checkpoints and freelist pages after deletes ([[databases/engines/sqlite/06-how-it-stores-data|lesson 06]]) are operating signals; a steady main file can hide a growing wal.

## Limits: where operating bends
<!-- bite: 8be0368d-1e1f-437b-95f1-77eb19ec2ccb -->

- **No server telemetry exists to lean on.** The instruments are pragmas, statistics tables, file sizes and your own timing in the host program; there is no daemon dashboard because there is no daemon.
- **`synchronous` choices are named, not priced here.** Scratch read FULL (2) on a fresh file; the NORMAL-in-WAL trade is stated as a choice to make deliberately, with its costs queued rather than measured.
- **Build-dependent instruments vary.** `dbstat` availability and exact pragma defaults on other 3.4x builds are queued live; this lesson quotes its scratch build (library 3.51.2) only.
- **Application-defined functions are host code.** Their speed, determinism flags and error behaviour belong to the registering program, and were demonstrated here only as existence and scope.

## Check your understanding
<!-- bite: c519d69e-9c60-475c-b28c-48a2cd0a4ecd -->

Try each one before you open the answer.

1. <!-- q: exact id="014c0867" answer="4096000" accept="4,096,000" -->
   `wal_autocheckpoint` reads 1000 pages at 4096 bytes a page. What wal size triggers an automatic checkpoint?

   <details><summary>Answer</summary>

   4096000 bytes, by $1000 \times 4096$, the worked example 1 conversion.
   </details>

2. <!-- q: mcq id="f0a68da2" -->
   You switch a file to WAL, close it, and reopen with a new connection. Which reading persists?

   - [ ] `foreign_keys` stays on because you set it last time
   - [x] `journal_mode` still reads wal, because it is stored in the file
   - [ ] `busy_timeout` keeps your last connection's value
   - [ ] Nothing persists; every pragma resets

   <details><summary>Answer</summary>

   `journal_mode`. Scratch reopened reading `wal` while `foreign_keys` read 0 again on the new connection: stored settings persist, per-connection ones reset.
   </details>

3. <!-- q: open id="736d2f7b" -->
   `naira_fmt` answers on the connection that registered it and refuses elsewhere. Where does the function live?

   <details><summary>Answer</summary>

   Model answer: in the host program's connection, registered with `create_function`. It is never stored in the database file, so every connection that needs it must register its own, as worked example 4 showed.
   </details>

4. <!-- q: exact id="d4ce9460" answer="5000" -->
   An ordinary Python connection (default timeout) reads what `busy_timeout`, in milliseconds, on scratch?

   <details><summary>Answer</summary>

   5000, against 0 on the fail-fast `timeout=0` connections of [[databases/engines/sqlite/05-transactions-and-concurrency|lesson 05]].
   </details>

5. <!-- q: open id="73c1fd79" -->
   After a 50,000-row load, your plans ignore a new index. Which instrument refreshes the planner's memory, and what row proves it ran?

   <details><summary>Answer</summary>

   Model answer: `ANALYZE`, which writes `sqlite_stat1`; for the dish index the refreshed stat string read `50000 8334` on scratch.
   </details>

## Check your understanding: worked problems
<!-- bite: 51c987ab-b391-4361-b43e-131296355563 -->

Fresh ledgers, same methods.

1. <!-- q: exact id="d060f4ea" answer="2048000" accept="2,048,000" -->
   `cache_size` reads -2000. How many bytes of page cache is that per connection?

   <details><summary>Answer</summary>

   2048000, by $2000 \times 1024$: a negative `cache_size` counts kibibytes.
   </details>

2. <!-- q: exact id="44a1b7fc" answer="568" -->
   `dbstat` counts `orders_big` on how many distinct pages in the scratch ledger of worked example 3?

   <details><summary>Answer</summary>

   568, of 684 total file pages, the rest being indexes and schema pages.
   </details>

3. <!-- q: open id="70e5726b" -->
   A fresh connection reads `foreign_keys` 0 although the previous connection turned it on and seeded clean data. One-sentence diagnosis?

   <details><summary>Answer</summary>

   Model answer: `foreign_keys` is per-connection state, never stored in the file, so each new connection must set `PRAGMA foreign_keys = ON` again before its writes are policed.
   </details>

4. <!-- q: exact id="2c64b79c" answer="20480000" accept="20,480,000" -->
   Ten connections each hold the scratch -2000 page cache at most. What is their combined cache ceiling in bytes?

   <details><summary>Answer</summary>

   20480000, by $10 \times 2048000$, the worked example 1 budget multiplication.
   </details>

## Practice: run the instruments
<!-- bite: 34a4b9a4-d832-493e-b366-e680fbb97ccb -->

1. Open a fresh file with an ordinary Python connection and an ordinary timeout-zero connection; record `cache_size`, `wal_autocheckpoint`, `synchronous` and `busy_timeout` from each.
2. Switch the file to WAL, close, reopen, and confirm `journal_mode` persisted while `foreign_keys` reset to 0.
3. Build or reuse the 50,000-row copy, create the dish index, run `ANALYZE`, read `sqlite_stat1`, count pages with `dbstat` (or record its absence), and run `integrity_check`.
4. Register `naira_fmt` on one connection, query both connections, and quote the refusal.

**Done when** your ledger shows -2000, 1000, 2 and both busy readings (0 and 5000) with scopes named, your statistic reads near `50000 8334`, and the second connection refuses the function by name.

## Before moving on
<!-- bite: 55b9e940-c4b9-4798-9021-916cfff26c33 -->

You are ready for the next note when you can, without looking:

- sort any pragma into stored versus per-connection and convert its units;
- explain both busy-timeout readings and choose one per role;
- state where an application-defined function lives and who must register it.

**Recap:** the ledger is the operating system of this engine: cache -2000 is 2048000 bytes per connection, the automatic checkpoint threshold is 4096000 wal bytes, `synchronous` read FULL (2) on scratch, busy timeouts read 0 or 5000 ms by connection choice, `journal_mode` persists in the file while `foreign_keys` resets per connection, `ANALYZE` wrote `50000 8334` and `dbstat` counted 568 pages, and `naira_fmt` existed on exactly one connection. Every reading was taken on scratch library 3.51.2.

**Previous:** [[databases/engines/sqlite/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/sqlite/10-from-a-backend|10 — From a Backend]]. Using the file from application code, honestly: connections without a server pool, parameters, guarded takes, and migrations by `user_version`.

## Related
<!-- bite: 1a11bc76-8780-43d5-b000-7bea92879b52 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Backend connection discipline continues in [[databases/engines/sqlite/10-from-a-backend|10 — From a Backend]].

## About this lesson
<!-- bite: d0c44b83-9212-495f-b6a7-87decfb23978 -->

**Level:** Intermediate to advanced. Part of the SQLite subject. Covers the pragma ledger with unit conversions and stored-versus-per-connection sorting, busy timeouts read at 0 and 5000 ms, `ANALYZE` statistics in `sqlite_stat1`, `dbstat` page counting, `integrity_check`, and application-defined functions registered per connection. Every reading was taken on scratch library 3.51.2 through Python connections: cache -2000 (2048000 bytes), wal_autocheckpoint 1000 pages (4096000 bytes), synchronous 2 on the fresh file, WAL persistence across reopen against `foreign_keys` resetting to 0, the `50000 8334` statistic, 568 of 684 pages by `dbstat`, and `naira_fmt` answering `NGN 1500` on its registering connection while a second connection refused it by name. `synchronous` trade-offs, `dbstat` availability on other builds, and shell-side pragma displays are named and queued, not claimed from this build.
