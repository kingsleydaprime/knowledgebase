---
id: 019b764d-157a-419b-a27e-c6a2da7c89ea
---

# Operating It

**Operating PostgreSQL is reading its built-in statistics views as instruments: who is connected and waiting on what, which tables carry dead tuples, which query shapes have spent the most total time, and which settings the planner is actually using.**

## Before you start
<!-- bite: ddaef671-b71b-4318-b6db-53bf4ddb608a -->

You need:

- the seeded database plus the big copies from [[databases/engines/postgresql/08-backups-and-recovery|08 — Backups and Recovery]] still running;
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] for total-time ranking and the lock-queue shape. This lesson is PostgreSQL's own instruments: `pg_stat_activity`, `pg_stat_database`, `pg_stat_user_tables`, `pg_stat_statements`, settings from `pg_settings`, and the session timeouts that keep accidents short.

**After this lesson you will be able to:**
1. convert the settings that matter from `pg_settings` units into MB and counts, from the real rows;
2. build a connection budget against `max_connections` before an outage builds it for you;
3. find a blocked backend and its holder with `pg_blocking_pids`, and a long transaction by its age;
4. rank queries by total time with `pg_stat_statements`, after enabling it correctly (preload, restart, create extension).

## What operating PostgreSQL is
<!-- bite: d5300a25-7238-4074-8256-ac0aab854df9 -->

PostgreSQL tells you what it is doing if you ask the right views, so how do you find the slow query, the blocked writer and the connection that will run out first? The server keeps these counters itself; your job is to ask in the right units, rank by total time rather than by the scariest single call, and act on the holder of a lock rather than on the waiter shouting loudest.

## Think of it like this
<!-- bite: e7be4b83-6ac3-4cf1-86c9-3c9d8f08e8b1 -->

Think of the server room as Mama's kitchen at lunch. `pg_stat_activity` is the order rail: each ticket shows what is cooking and who is waiting. The holder of the pass is the transaction everyone queues behind; shouting at the queue does nothing. `pg_stat_statements` is the day's tally by dish: the dish that ate the most total labour minutes, not the one plate that took longest once.

**Where the picture stops working.** A kitchen tally is written by hand at close. These counters update continuously and reset on restart (and `pg_stat_statements` resets accumulate only since it was enabled), so a number without its window is a rumour. State the window when you quote a total.

## Where we stopped
<!-- bite: 1e74ccfc-966b-4b8e-b649-d7f6bd8583f6 -->

[[databases/engines/postgresql/08-backups-and-recovery|Lesson 08]] ended with recovery proven and the archive configured. This lesson turns the instruments on the same servers: first the settings ledger, then the connection budget the backend lessons will spend, then blocking, then total-time ranking with the extension enabled the honest way (preload library, restart, create extension, then read).

## Terms used in this lesson
<!-- bite: 1df122d9-7845-4685-b70b-23c8c414cf8a -->

1. **Backend**: This is one server process serving one client connection. Its pid appears in `pg_stat_activity`; killing a backend ends that connection's work.
2. **pg_stat_activity**: This is the view of every backend: database, user, state, wait event, current query, and transaction start. It is the first view to open in any incident.
3. **pg_blocking_pids**: This is the function returning which pids block a given pid. The holder is the member of that set; the waiter is the pid you asked about.
4. **pg_stat_statements**: This is the extension keeping per-query-shape statistics: calls, total and mean execution time, rows. Query texts are normalised, so literals become parameters.
5. **Total time**: This is calls multiplied by mean time, equivalently `total_exec_time`. Ranking by total time finds the shapes eating the day; ranking by mean finds rare slowpokes.
6. **Idle in transaction**: This is the state of a backend inside a transaction but not running a statement, typically a human or a leaked connection. Its snapshot and locks persist while it idles.

## 1. The settings ledger, in honest units
<!-- bite: 9c91a1d3-9ef9-46b8-aad5-e23d4e6ba83c -->

`pg_settings` reports some values in pages of 8 kB, some in kB, and some as counts. Reading the unit column is not pedantry; it is the difference between 16384 and 128MB. Scratch rows, converted by arithmetic you can check:

```sql
SELECT name, setting, unit FROM pg_settings
WHERE name IN ('shared_buffers','work_mem','effective_cache_size',
               'maintenance_work_mem','max_connections');
```

answers: `shared_buffers` 16384 in 8kB units, `work_mem` 4096 kB, `effective_cache_size` 524288 in 8kB units, `maintenance_work_mem` 65536 kB, `max_connections` 100. Converted: shared buffers $\mathbf{128}$ MB, work memory $\mathbf{4}$ MB per sort or hash operation, effective cache size $\mathbf{4096}$ MB as the planner's assumption about everything cached (memory plus OS cache), maintenance work $\mathbf{64}$ MB for vacuum and index builds, and 100 backends. Refresh `SHOW` output on your own server before quoting any of these numbers about it; the lesson's are one scratch server's defaults, labelled as such.

Two planner costs complete the ledger: `seq_page_cost` 1 and `random_page_cost` 4 on scratch, the relative prices the planner assigns to sequential and random page reads. They are estimates to tune against measured plans ([[databases/engines/postgresql/04-indexes|lesson 04]]), not readings.

## 2. The connection budget, before it budgets you
<!-- bite: 5e1075dc-6c26-424d-b738-f1108bb11bce -->

Each backend is a process with its own memory, so `max_connections` is a hard budget shared by every client of the server: app copies, workers, migration runners, your own `psql` sessions, monitoring. Scratch default stands at 100.

The modelling from the backend canon, recomputed for this subject: an api copy pooling 10, three copies, plus a worker at 10 and notifications at 10, claim $3 \times 10 + 10 + 10 = \mathbf{50}$ of 100. Eight copies claim $8 \times 10 + 20 = \mathbf{100}$, exactly the budget, leaving nothing for an admin session. Nine copies ask for 110 and the ninth copy's pool starts failing. The arithmetic is four multiplications; the failure mode when skipped is a lunch-hour error string about remaining connection slots.

Your handles, in order of preference: count pools per process and copies honestly; shrink per-copy pools; only then raise `max_connections`, remembering each backend also costs memory (work_mem slices multiply under load). A transaction-mode pooler such as PgBouncer belongs in the conversation once copies multiply, and [[databases/engines/postgresql/10-from-a-backend|lesson 10]] prices it.

## 3. Blocking: blame the holder, in one query
<!-- bite: fbbd2aec-a2be-422e-955e-8311cbd6b16c -->

While session A holds dish 5 `FOR UPDATE` and session B's update waits, scratch `pg_stat_activity` showed the pair plainly: pid 37, state `active`, wait event type `Lock`, wait event `transactionid`, blocked by pid $\mathbf{39}$; pid 39, state `idle in transaction`, waiting on `ClientRead` for the next statement. The one-line verdict:

```sql
SELECT pid, state, wait_event_type, wait_event,
       pg_blocking_pids(pid) AS blocked_by, left(query, 50) AS query_head
FROM pg_stat_activity
WHERE datname = 'mama_put' AND pid <> pg_backend_pid();
```

`pg_blocking_pids(pid)` returns the holder set for a waiter: fix the holder (finish or roll back that transaction), and the queue behind it, including anything queued behind a waiting `ALTER TABLE`, drains at once. This is the lock queue from the theory counterpart, with PostgreSQL's own pid labels.

Age is the other axis. The same capture showed transaction ages of about 1.2 and 1.6 seconds for the pair, measured by `now() - xact_start`. In incidents, hunt `idle in transaction` backends whose `xact_start` is minutes old: they pin snapshots ([[databases/engines/postgresql/06-how-it-stores-data|lesson 06]]'s dead tuples stop being reclaimable) and they hold row locks hostage.

## 4. Total time: enable pg_stat_statements the honest way
<!-- bite: bb04d586-db4f-443c-acd4-a48f791b1c28 -->

The extension is available on scratch but not installed, and installing it is a three-step ceremony worth learning once:

```sql
ALTER SYSTEM SET shared_preload_libraries = 'pg_stat_statements';
-- restart the server here
CREATE EXTENSION pg_stat_statements;
```

The preload list only takes effect at server start, which is why `ALTER SYSTEM` alone changes nothing until the restart; scratch verified the restart, the creation, and then the normalised rows. Two calls of the lesson's dish count appeared as one shape, `SELECT count(*) FROM orders_big WHERE dish_id=$1`, calls 2, total 3.1 milliseconds, mean 1.562 milliseconds on that machine. Literals became `$1` because the extension normalises them; that is what lets it group a shape's calls at all.

Rank by `total_exec_time`, never by mean alone, with the modelled example from the theory counterpart recomputed in the worked examples: the shape with the smaller mean can own the day. Resetting statistics (`pg_stat_statements_reset()`) starts a fresh window; quote totals with their window or do not quote them.

The slow-query log is the other instrument: setting `log_min_duration_statement` to 0 in a session made scratch log `duration: 200.627 ms statement: SELECT pg_sleep(0.2);` on the server log. In production set a threshold (for example 1000) server-wide and ship those logs; per-session zeroes flood.

Timeouts are the seatbelts behind all of this, verified names on scratch: `statement_timeout` (per statement), `lock_timeout` (per lock wait), and `idle_in_transaction_session_timeout` (per idle-in-transaction stretch), all answering 0 (disabled) by default. Production sets finite values so a leaked transaction dies by policy instead of by incident.

## Worked example 1: read the ledger in MB
<!-- bite: 748ef038-57a0-407e-ac72-5d45bc3df1df -->

**Formula.** Bytes $=$ setting $\times$ unit size, with `shared_buffers` and `effective_cache_size` stored in 8 kB pages: MB $=$ pages $\times 8$ kB $\div 1024$.

**Knowns:** scratch rows: shared_buffers 16384 (8kB), effective_cache_size 524288 (8kB), work_mem 4096 kB, maintenance_work_mem 65536 kB.

**Want:** each in MB $= ?$

## Worked example 1 continued: read the ledger in MB
<!-- bite: 59190d29-ad00-4fbb-9511-50e976078efb -->

**Put in the values:**

- shared_buffers: $16384 \times 8 = 131072$ kB, then $131072 / 1024 = \mathbf{128}$ MB.
- effective_cache_size: $524288 \times 8 = 4194304$ kB, then $/1024 = \mathbf{4096}$ MB.
- work_mem: $4096$ kB $= \mathbf{4}$ MB.
- maintenance_work_mem: $65536$ kB $= \mathbf{64}$ MB.
- max_connections: a count, $100$, no conversion.

Every conversion checks against `pg_size_pretty` style output the server prints elsewhere. The one to internalise is shared_buffers: the setting counts pages, and 16384 pages is 128MB of server memory already allocated before any query runs.

![The settings ledger converted: shared buffers 128 MB, work memory 4 MB, effective cache 4096 MB, and 100 connections.](images/pg-09-settings.svg)

## Worked example 2: the connection budget at three, eight and nine copies
<!-- bite: ae1a24a5-0007-4cbf-9439-5b9914a933b1 -->

**Formula.** Total backends $=$ copies $\times$ pool per copy $+$ worker pool $+$ notifications pool, against `max_connections` $= 100$ on scratch defaults.

**Knowns:** pool 10 per copy, worker 10, notifications 10.

**Want:** totals at 3, 8 and 9 copies $= ?$

## Worked example 2 continued: the connection budget at three, eight and nine copies
<!-- bite: f9d07fed-c579-40bb-b252-6e75a48c9b84 -->

**Put in the values:**

- Three copies: $3 \times 10 = 30$, then $30 + 10 + 10 = \mathbf{50}$ of 100. Headroom 50.
- Eight copies: $8 \times 10 = 80$, then $80 + 20 = \mathbf{100}$ of 100. Headroom 0: the next `psql` session is the one refused.
- Nine copies: $9 \times 10 = 90$, then $90 + 20 = \mathbf{110}$ of 100. Ten over: pool creation failures begin.

Scratch verified the denominator (`max_connections` 100); the numerators are the backend canon's pool sizes, modelled here as the subject's budget arithmetic. The live-run list queues confirming pool defaults of the app stacks against PostgreSQL 17; the budget method itself needs no server.

![Connection claims against a budget of 100: 50 at three copies, exactly 100 at eight, and 110 at nine.](images/pg-09-connection-budget.svg)

## Worked example 3: who blocks whom
<!-- bite: c78d8cb9-96b7-4b00-afba-f47e2a086642 -->

**Formula.** For each backend, `pg_blocking_pids(pid)` names its holders; the remediation target is any pid in that set, never the waiter itself.

**Knowns:** scratch capture during a two-session hold: the waiting UPDATE ran as pid 37 with wait type Lock, and `pg_blocking_pids` for it returned pid 39. Pid 39's last statement was the `SELECT ... FOR UPDATE`, state idle in transaction.

**Want:** the holder, and the action $= ?$

## Worked example 3 continued: who blocks whom
<!-- bite: d1c06e5a-4edc-4e79-8faf-57fb999845ac -->

**Put in the values:**

- Waiter: pid $\mathbf{37}$, blocked_by $= \{ \mathbf{39} \}$.
- Holder: pid $\mathbf{39}$, idle in transaction, xact age about a second and a half in the capture and growing.
- Action: end pid 39's transaction (commit or rollback, or terminate that backend as the last resort). Pid 37's update then proceeds with no change to pid 37 at all.

The waited-for row was dish 5 in the capture, and the waited update was B's write to the same row. Nothing about the waiter was wrong; every minute spent tuning the waiter's query would have been wasted. Read `blocked_by` before reading query text.

![One waiting update and its holder: the waiter in active lock wait, the holder idle in transaction.](images/pg-09-blocking.svg)

## Worked example 4: rank by total time, not by mean
<!-- bite: acb96cb9-2bee-460a-935b-e7b34caddad8 -->

**Formula.** Total seconds per day $=$ mean milliseconds $\times$ calls $\div 1000$. Rank descending by that product.

**Knowns:** modelled shapes: A, 500 ms mean at 200 calls; B, 3 ms at 100000 calls; C, 50 ms at 10000 calls.

**Want:** each total, and the ranking $= ?$

## Worked example 4 continued: rank by total time, not by mean
<!-- bite: f792f466-c496-4452-a126-28f760ae701e -->

**Put in the values:**

- A: $500 \times 200 = 100000$ ms, then $/1000 = \mathbf{100}$ s.
- B: $3 \times 100000 = 300000$ ms, then $/1000 = \mathbf{300}$ s.
- C: $50 \times 10000 = 500000$ ms, then $/1000 = \mathbf{500}$ s.

Ranking by total time: $\mathbf{C, B, A}$. Ranking by mean would have started with A, the shape eating the least of the day. Scratch's own `pg_stat_statements` rows showed the same shape discipline at small scale: two calls of the dish count summarised to one normalised row, total 3.1 ms and mean 1.562 ms, ready to be multiplied against a real day's calls.

![Total seconds per day per query shape: the 50 millisecond shape at 10000 calls eats the most time.](images/pg-09-total-time.svg)

## Common pitfalls
<!-- bite: 6505cf8e-6093-4be9-bb37-c7ac20dc4687 -->

1. **Quoting a setting without its unit.** `shared_buffers = 16384` is pages. The unit column is the sentence's other half.
2. **Canceling the waiter instead of the holder.** `pg_blocking_pids` names the target; the waiter is innocent, however loud its error looks.
3. **Creating `pg_stat_statements` without the preload restart.** The extension errors or sits inert until `shared_preload_libraries` includes it and the server restarts.
4. **Ranking by mean time.** Rare 500 ms calls lose to a 3 ms shape called 100000 times. Total time is the budget that matters.
5. **Leaving the three timeouts at 0.** Statement, lock and idle-in-transaction timeouts are what stop one leaked session from owning the lunch rush.
6. **Running `VACUUM FULL` or a big `ALTER` mid-incident without the queue picture.** A waiting exclusive lock stalls everything behind it, which the activity view shows before you add your own lock to the queue.

## Limits: where operating bends
<!-- bite: b1d74bff-4a2e-4f3d-82cd-140d791841c5 -->

- **Counters are windows, not truths.** `pg_stat_database` and friends reset at restart and accumulate since enablement; a total without its since-when is unauditable.
- **`max_connections` headroom is also memory headroom.** Each backend carries work_mem slices per operation; 100 idle backends and 100 sorting backends are different machines.
- **Statistics can lag.** [[databases/engines/postgresql/06-how-it-stores-data|Lesson 06]]'s counters trailed updates by a breath; incident queries re-read in fresh sessions before concluding.
- **Tuning knobs interact.** Raising `work_mem` speeds sorts and multiplies memory under concurrency; every knob in section 1 spends something the budget in section 2 owns.

## Check your understanding
<!-- bite: 45d76612-c137-4406-93ea-63c419403ce2 -->

Try each one before you open the answer.

1. <!-- q: exact id="6467b921" answer="128" -->
   `shared_buffers` reads 16384 with unit 8kB on scratch. How many MB is that?

   <details><summary>Answer</summary>

   128 MB: $16384 \times 8 / 1024 = 128$, as in worked example 1.
   </details>

2. <!-- q: exact id="3d1a9b97" answer="50" -->
   Three api copies pool 10 each, worker 10, notifications 10. How many of 100 connections are claimed?

   <details><summary>Answer</summary>

   50, by $30 + 10 + 10$, as in worked example 2.
   </details>

3. <!-- q: open id="0edb2194" -->
   A backend's `pg_blocking_pids` returns `{39}`. Which backend do you end, and why not the waiter?

   <details><summary>Answer</summary>

   Model answer: pid 39, the holder. Ending it releases the lock the waiter needs; the waiter has done nothing wrong, as in worked example 3.
   </details>

4. <!-- q: exact id="6b6867e6" answer="500" -->
   A shape averages 50 ms over 10000 calls in a day. What is its total time in seconds?

   <details><summary>Answer</summary>

   500 seconds: $50 \times 10000 / 1000$, the largest total in worked example 4.
   </details>

5. <!-- q: mcq id="e1de2c9e" -->
   To enable `pg_stat_statements` correctly, the order is:

   - [x] Add to `shared_preload_libraries`, restart, then `CREATE EXTENSION`
   - [ ] `CREATE EXTENSION`, restart, then add to preload
   - [ ] `CREATE EXTENSION` alone is always enough
   - [ ] Restart only, no extension creation

   <details><summary>Answer</summary>

   Preload first, restart to load it, then create the extension in the database, as scratch verified step by step.
   </details>

## Check your understanding: worked problems
<!-- bite: 2d25bb10-d586-443c-b5ee-b62b88053ed0 -->

Fresh incidents, same instruments.

1. <!-- q: exact id="c19aada5" answer="110" -->
   Nine copies pool 10 each, plus worker 10 and notifications 10. How many connections are demanded of a 100 budget?

   <details><summary>Answer</summary>

   110: $90 + 20$, ten over budget, as in worked example 2.
   </details>

2. <!-- q: exact id="526d8e7d" answer="4096" -->
   `effective_cache_size` reads 524288 in 8kB units. Convert to MB.

   <details><summary>Answer</summary>

   4096 MB: $524288 \times 8 / 1024$, as in worked example 1.
   </details>

3. <!-- q: open id="07f356f7" -->
   Two shapes: X at 400 ms mean, 100 calls; Y at 20 ms mean, 5000 calls. Which has the larger total time, and which do you fix first for the day's budget?

   <details><summary>Answer</summary>

   Model answer: X totals $400 \times 100 / 1000 = 40$ s; Y totals $20 \times 5000 / 1000 = 100$ s. Fix Y first: the smaller mean owns the larger total, by worked example 4's method.
   </details>

4. <!-- q: exact id="bbefef34" answer="64" -->
   `maintenance_work_mem` reads 65536 kB on scratch. How many MB is that?

   <details><summary>Answer</summary>

   64 MB, by $65536 / 1024$.
   </details>

## Practice: run the instruments
<!-- bite: 1361246a-940a-4d7b-bbe2-c40191a92c73 -->

1. Read the five ledger settings from `pg_settings` on your server and convert each to MB or a count, stating units as you go.
2. Write your own connection budget: copies you run, pool per copy, plus worker and admin headroom, against your `max_connections`.
3. Hold a row `FOR UPDATE` in one session, update it from a second, and capture both rows from `pg_stat_activity` including `pg_blocking_pids`. Release the holder and watch the waiter proceed.
4. Enable `pg_stat_statements` (preload, restart, create extension), run the dish count twice, and read its normalised shape's calls, total and mean. Reset the statistics and confirm the row is gone.

**Done when** your notes hold a converted ledger, a budget with named headroom, a capture naming holder and waiter by pid, and one normalised `pg_stat_statements` row you can multiply into a total.

## Before moving on
<!-- bite: d555501a-9138-4b7d-bca9-714620520eeb -->

You are ready for the next note when you can, without looking:

- convert settings with their units;
- budget connections before copies multiply;
- blame holders via `pg_blocking_pids` and rank shapes by total time.

**Recap:** units first (16384 pages is 128MB), budgets before incidents (100 connections claimed by arithmetic before lunch), holders before waiters, and total time before mean time. Scratch verified every instrument reading used here, including the three-step extension enablement.

**Previous:** [[databases/engines/postgresql/08-backups-and-recovery|08 — Backups and Recovery]].

**Next:** [[databases/engines/postgresql/10-from-a-backend|10 — From a Backend]]. Everything you have operated by hand, now from application code: pools, parameters, and migrations that respect the locks you have seen queue.

## Related
<!-- bite: 429792a3-9a20-4242-805f-f0bac8e54605 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]].
- Storage counters behind the dead-tuple story: [[databases/engines/postgresql/06-how-it-stores-data|06 — How It Stores Data]].
- Application side next: [[databases/engines/postgresql/10-from-a-backend|10 — From a Backend]].

## About this lesson
<!-- bite: df45fc1c-421e-453e-a7b0-e54bc35a33fe -->

**Level:** Intermediate to advanced. Part of the PostgreSQL subject. Covers `pg_settings` ledger conversions, connection budgeting against `max_connections`, `pg_stat_activity` with `pg_blocking_pids` and transaction ages, `pg_stat_statements` enablement (preload, restart, create extension, verified on scratch) with normalised shapes and total-time ranking, the slow-query duration log, and the three session timeouts. Scratch PostgreSQL 16.14 supplied the setting rows (shared_buffers 16384 pages, work_mem 4096 kB, effective_cache_size 524288 pages, maintenance_work_mem 65536 kB, max_connections 100, all three timeouts 0), a blocking capture naming holder pid 39 for waiter pid 37, and a normalised statement row totalling 3.1 ms over 2 calls. Pool sizes per app copy are modelled from the backend canon and queued for live confirmation against the pinned `postgres:17` stack in the subject's live-run list; lesson defaults quoted are scratch defaults, and your own `SHOW` output rules your server.
