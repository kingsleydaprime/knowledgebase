---
id: 7044943b-7890-4417-a8dc-4ae2fa58366d
---

# From a Backend

**Using PostgreSQL from a backend is an application process keeping a pool of open connections to the server, sending parameterised SQL over those connections, and evolving the schema through numbered migrations the server applies in order.**

## Before you start
<!-- bite: b35dd62c-11bd-407f-8443-85f7892f7543 -->

You need:

- the operated database from [[databases/engines/postgresql/09-operating-it|09 — Operating It]], with its connection budget and instruments;
- the theory counterparts [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] and the migrations reference linked in Related. This lesson is the PostgreSQL-facing side of backend work: what the server sees from an application, which this subject can show you in SQL even where no app framework is present.

**After this lesson you will be able to:**
1. read a connection string part by part and keep its password out of code and version control;
2. budget pooled connections per process against `max_connections`, with headroom named;
3. prove with `PREPARE` that a bound parameter treats an injection-shaped string as data, while the real value matches;
4. run an expand-contract migration: add nullable, backfill in batches, validate a `NOT VALID` constraint, and build an index concurrently outside a transaction.

## What using PostgreSQL from a backend is
<!-- bite: 7748dfdc-2e59-4c2a-837a-a33d32bc18f3 -->

An app connects, pools and migrates against PostgreSQL, so how do connection strings, pool budgets, bound parameters and expand-contract migrations keep the database yours instead of the other way round? The pool is the budget [[databases/engines/postgresql/09-operating-it|lesson 09]] computed, spent by code: each process holds a fixed number of backends, checks one out per unit of work, and must return it (committed or rolled back) promptly. Parameters are the server-side placeholders, written `$1`, `$2` in prepared statements, that keep values and SQL commands in separate channels. Migrations are SQL files with numbers, applied exactly once per database and recorded, so laptop, tests and production converge on one schema.

## Think of it like this
<!-- bite: 2a981553-16fa-4a4d-84bf-6d78bcfeea7e -->

Think of the pool as Mama's counter stools: a fixed number of seats at the pass. A customer seated (a checked-out connection) places an order; when the order is done, the stool frees for the next customer. Bound parameters are the order ticket handed across the pass: the kitchen reads the dish name off the ticket, it does not reinterpret the ticket as a new kind of order. Migrations are repainting the kitchen between services, never mid-rush with customers seated.

**Where the picture stops working.** Stools do not hold transactions hostage. A checked-out connection left mid-transaction by a crashed request holds its snapshot and locks until timeout or termination, which is why [[databases/engines/postgresql/09-operating-it|lesson 09]]'s timeouts and pool checkout discipline are backend concerns, not server trivia. And a repaint during service is exactly what expand-contract exists to avoid.

## Where we stopped
<!-- bite: 5ea05dc5-94d5-49ef-8e70-6289d6bdb77f -->

[[databases/engines/postgresql/09-operating-it|Lesson 09]] ended with the server instrumented and budgeted by hand: 100 connections, holders named, totals ranked. This lesson spends that budget from the application's side and changes the schema the safe way, on the seeded `dishes` table: one new nullable column, backfilled in batches of two, one constraint validated after the fact, and one concurrent index. The backend frameworks' own subjects run the full applications; this lesson is the database contract they all share, shown in SQL.

## Terms used in this lesson
<!-- bite: 6fb08983-3be5-4133-9770-f44119ab36c9 -->

1. **Connection string**: This is the single setting naming host, port, database, user and password, for example `postgres://postgres:password@localhost:5433/mama_put`. It is a secret-bearing value and lives in the environment, never in code.
2. **Pool**: This is a fixed set of open connections one process maintains, lending them to units of work and taking them back. Pool size times process count is the [[databases/engines/postgresql/09-operating-it|lesson 09]] budget.
3. **Parameterised statement**: This is a prepared SQL statement with placeholders such as `$1`, where values travel separately from the command text. `PREPARE` and `EXECUTE` in `psql` show the shape drivers use.
4. **Migration**: This is a numbered SQL file changing the schema, applied exactly once per database and recorded in a bookkeeping table. Editing an applied migration is forbidden; write the next number.
5. **Expand-contract**: This is the safe choreography for live schema change: add the new shape (expand), write and read both during the transition, then remove the old shape (contract) in a later deploy.
6. **Concurrent index build**: This is `CREATE INDEX CONCURRENTLY`, which builds an index without blocking writes for the whole build, at the price of running outside any transaction block.

## 1. Connection strings and pools, as the server sees them
<!-- bite: 62d7c84d-dc00-4fbd-b5fc-96fde0b3b897 -->

The string parses left to right: scheme, user, password, host, port, database. The lesson's form uses the published host port from [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]]:

```text
DATABASE_URL=postgres://postgres:mamaput@localhost:5433/mama_put
```

Keep the real value in `.env` (gitignored) and a placeholder twin in `.env.example`, the exact discipline the backend canon drills. The server side of the pool is [[databases/engines/postgresql/09-operating-it|lesson 09]]'s arithmetic, spent per process: three app copies pooling 10 each claim 30 backends, a worker 10 more, total **40 of 100**, leaving 60 of headroom for admin sessions, migrations and growth. A pooler such as PgBouncer, which multiplexes many client connections onto fewer server backends in transaction mode, enters the design when copies times pool approaches the budget; its trade-offs (prepared-statement and session-state caveats) belong to the live-run list for the pinned stack, because this subject proves the budget, not a specific pooler's behaviour on version 17.

Pool discipline the server depends on: one checkout per unit of work, always returned in a `finally`-equivalent path; transactions begun and ended on the same checked-out connection; and pool wait treated as a signal to investigate, not as a reason to raise limits blindly.

## 2. Parameters: values travel separately
<!-- bite: d290cd7c-7ce0-465e-a7f0-54b6611ca6e2 -->

`psql` shows the mechanism drivers use, with the guarded take from [[databases/engines/postgresql/05-transactions-and-concurrency|lesson 05]] as a prepared statement:

```sql
PREPARE take_dish(bigint, integer) AS
  UPDATE dishes
  SET portions_left = portions_left - $2
  WHERE id = $1 AND portions_left >= $2
  RETURNING id, portions_left;
EXECUTE take_dish(4, 0);
EXECUTE take_dish(4, 999);
DEALLOCATE take_dish;
```

Scratch stood dish 4 at 11 portions for this probe: taking 0 returned the row still at $\mathbf{11}$; taking 999 returned **0 rows** and changed nothing. The placeholders `$1` and `$2` received integers as data; the guard compared numbers, not text.

The injection-shaped probe is the proof that matters:

```sql
PREPARE find_dish(text) AS SELECT id, name FROM dishes WHERE name = $1;
EXECUTE find_dish('x'' OR ''1''=''1');
EXECUTE find_dish('Jollof rice');
```

Scratch answered **0 rows** for the injection-shaped string (it is a dish name that matches nothing) and exactly **1 row**, Jollof rice, for the real name. Concatenating user input into SQL text would have turned the first probe into a true condition over every dish; binding it as a parameter makes it a name. Every driver in the backend canon sends values this way; string-built SQL is the hole this section exists to close.

## 3. Migrations that respect the locks you have seen
<!-- bite: 5d6fe057-af16-4e3b-b797-6cad3f5f6521 -->

[[databases/engines/postgresql/09-operating-it|Lesson 09]] showed a waiting `ALTER` stall a queue. Migrations are written so that stall never forms:

- **Additive first.** `ALTER TABLE dishes ADD COLUMN description text;` is nullable, so old code keeps working (expand).
- **Backfill in batches.** One giant `UPDATE` holds row locks and bloats WAL; batches of a bounded size commit between steps:

```sql
UPDATE dishes
SET description = 'Mama Put menu dish'
WHERE description IS NULL
  AND id IN (SELECT id FROM dishes WHERE description IS NULL ORDER BY id LIMIT 2);
```

Scratch ran this shape three times: UPDATE 2, UPDATE 2, UPDATE 2, covering all 6 dishes, with a final count showing 0 rows still null. On a million-row table the same loop is hundreds of small commits, each ending its locks.

- **Validate without a long exclusive lock.** Add the length check as `NOT VALID` (applies to new writes immediately, existing rows unchecked), backfill, then `VALIDATE CONSTRAINT`, which scans under a weaker lock than the add would have held. Scratch showed `convalidated` moving from `f` to `t` in `pg_constraint`, then the constraint (and finally the column, in the throwaway probe) dropped again.
- **Indexes concurrently, outside transactions.** Scratch proved both halves: inside `BEGIN`, `CREATE INDEX CONCURRENTLY` failed with `ERROR:  CREATE INDEX CONCURRENTLY cannot run inside a transaction block`; outside, it built fine. The migration runner therefore needs a no-transaction mode for such files, which the backend canon's runners provide.

A constant default added to a big table is the fast path worth knowing: scratch added `channel text NOT NULL DEFAULT 'counter'` to the 50000-row `orders_big` and all **50000** rows read `counter` immediately, because PostgreSQL 11 and later stores the default as metadata rather than rewriting the table. Version-shaped note: that fast-default behaviour is present in the pinned 17 line as well as scratch 16, and is a documented engine behaviour of both; your own version check from [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]] still governs.

## Worked example 1: spend the pool budget from the app side
<!-- bite: d5a017fc-1f03-4c38-af92-2de2c24584de -->

**Formula.** Backends claimed $=$ app copies $\times$ pool per copy $+$ worker pool; headroom $=$ `max_connections` $-$ claimed.

**Knowns:** scratch `max_connections` 100. Three app copies at pool 10, one worker at pool 10.

**Want:** claimed, and headroom $= ?$

## Worked example 1 continued: spend the pool budget from the app side
<!-- bite: 4abbbacd-d5ba-4485-8404-2650b86e0a89 -->

**Put in the values:**

- App copies: $3 \times 10 = 30$.
- Plus worker: $30 + 10 = \mathbf{40}$ claimed.
- Headroom: $100 - 40 = \mathbf{60}$ connections left for admin, migrations, mistakes and growth.

[[databases/engines/postgresql/09-operating-it|Lesson 09]]'s budget reached 50 by adding a notifications pool of 10; this lesson's app-side spend is the 40 without it, and the method is the same subtraction. Write the budget where the deploy reads it, and alert at four fifths spent: the failure at 100 is a cliff, not a slope.

![A backend connection budget: 30 for three app copies, 10 for the worker, and 60 of headroom left.](images/pg-10-pool-budget.svg)

## Worked example 2: the prepared guarded take
<!-- bite: 6545fad7-25a5-43ff-bb0e-81fa87e25ad8 -->

**Formula.** The guard decides: rows changed $= 1$ where portions $\ge$ asked, else $0$; returned portions $=$ old $-$ asked when changed.

**Knowns:** dish 4 stands at 11 portions for the probe. Calls: take 0, then take 999. The statement is the section 2 `PREPARE take_dish`.

**Want:** rows and portions after each call $= ?$

## Worked example 2 continued: the prepared guarded take
<!-- bite: 2e9204e3-32c5-4785-a057-267eed932bb3 -->

**Put in the values:**

- Take 0: guard $11 \ge 0$ true; portions $11 - 0 = \mathbf{11}$; returned rows $\mathbf{1}$.
- Take 999: guard $11 \ge 999$ false; returned rows $\mathbf{0}$; portions unchanged at $\mathbf{11}$.

Scratch printed exactly that pair. Note what the probe cannot do: there is no call shape, through parameters, that takes more than the guard allows, because the asked quantity is compared as a number inside the server, not interpreted as SQL by the client.

![Prepared statement results on scratch: taking 0 returns the row at 11 portions, taking 999 returns no rows.](images/pg-10-prepared-results.svg)

## Worked example 3: the injection-shaped string stays data
<!-- bite: ad426101-a9cb-4c7e-bb77-61050386b0b1 -->

**Formula.** A bound parameter is compared as a value: matches $=$ rows whose name equals the bound string exactly.

**Knowns:** dish names on the seeded menu include `Jollof rice`. Probes: the string `x' OR '1'='1` and the string `Jollof rice`, both bound as `$1`.

**Want:** rows returned by each $= ?$

## Worked example 3 continued: the injection-shaped string stays data
<!-- bite: 4a217ce2-d5a0-43ad-8a4a-823ec31fad5f -->

**Put in the values:**

- Injection-shaped string: no dish carries that name, so matches $= \mathbf{0}$.
- `Jollof rice`: exactly one dish carries it, so matches $= \mathbf{1}$, dish id 1.

Scratch answered 0 and then the single Jollof row. Had the same strings been concatenated into the SQL text, the first probe would have become a tautology returning every dish; that counterfactual is the entire reason drivers bind parameters, and why `psql` variables interpolated into SQL text are a lesson-ending habit to unlearn.

![Expand and contract in four deployable steps: add, backfill, switch both writes and reads, then contract later.](images/pg-10-expand-contract.svg)

## Worked example 4: backfill six dishes in three batches, then validate
<!-- bite: e6851be4-0654-4de8-8829-1cef1c66b139 -->

**Formula.** Batches $=$ rows to fill $\div$ batch size, rounded up; each batch is one `UPDATE` committing its own locks. A `NOT VALID` constraint reports `convalidated` false until `VALIDATE CONSTRAINT` scans it true.

**Knowns:** 6 dishes need `description` filled. Batch size 2. The check is length at most 300, added `NOT VALID` before validation.

**Want:** batch count, and the validation flag path $= ?$

## Worked example 4 continued: backfill six dishes in three batches, then validate
<!-- bite: b3e217bf-d34c-41cf-96f0-ecc3c6284703 -->

**Put in the values:**

- Batches: $6 / 2 = \mathbf{3}$ updates, scratch answering UPDATE 2 three times, ending with still-null count $\mathbf{0}$ of 6.
- Constraint added `NOT VALID`: `convalidated` $= \mathbf{f}$.
- After `VALIDATE CONSTRAINT`: `convalidated` $= \mathbf{t}$.

The same shape at production scale is the partitioning and backfill arithmetic of the backend canon: bound the batch, commit between batches, and let the constraint scan run under its weaker lock while traffic flows. The old column is dropped only in a later contract deploy, after every running copy has stopped reading it.

![Backfilling six dishes two at a time: three batches of two rows each, committing between batches.](images/pg-10-backfill-batches.svg)

## Common pitfalls
<!-- bite: 224f53bd-f889-4e30-85dd-5461fac9fdae -->

1. **Building SQL by concatenating user input.** Worked example 3 is the whole argument: bound parameters or nothing. Interpolated `psql` variables have the same hole.
2. **Editing an applied migration.** Every other database skips it forever, and schemas silently diverge. Write the next number.
3. **One giant backfill `UPDATE`.** It locks rows in bulk, floods WAL, and cannot be paused. Batch, commit, breathe.
4. **Running `CREATE INDEX CONCURRENTLY` inside the runner's transaction.** PostgreSQL refuses it verbatim. Concurrent files need the no-transaction mode.
5. **Borrowing pool connections without returning them on error paths.** One leaked checkout per request becomes a pool exhaustion with healthy-looking code. Return in `finally`-equivalent code, every path.
6. **Committing the connection string.** Passwords in version control live in history forever. Rotate the password after any leak; deleting the file is not remediation.

## Limits: where the backend contract bends
<!-- bite: a0eebbd2-33d7-4136-bb6c-911cadd6569a -->

- **Pools hide costs until they cliff.** A pool wait looks like patience until the budget arithmetic of [[databases/engines/postgresql/09-operating-it|lesson 09]] arrives all at once at lunch.
- **Prepared statements have session lives.** A pooler in transaction mode must handle named prepared statements carefully; that live behaviour is queued for the pinned stack rather than claimed from scratch.
- **Expand-contract has a long middle.** Dual-write windows last as long as the slowest deploy, and contract too early breaks the old copies still serving.
- **Migrations record names, not intentions.** A runner that only tracks applied files cannot tell you why 003 exists; commit messages and lesson text carry the why.

## Check your understanding
<!-- bite: 02394f80-ab77-4170-8936-513742633b7f -->

Try each one before you open the answer.

1. <!-- q: exact id="98771995" answer="40" -->
   Three app copies pool 10 each and a worker pools 10, against 100 max connections. How many backends are claimed?

   <details><summary>Answer</summary>

   40: $3 \times 10 + 10$, leaving 60 headroom, as in worked example 1.
   </details>

2. <!-- q: mcq id="66d8e0c5" -->
   The string `x' OR '1'='1` is sent as a bound parameter `$1` in a name lookup. What happens?

   - [ ] It returns every dish, because OR is true
   - [x] It matches dishes literally named that string: none seeded, so 0 rows
   - [ ] The server rejects the connection
   - [ ] It deletes the dishes table

   <details><summary>Answer</summary>

   0 rows. The parameter channel keeps values as data, as worked example 3 proved on scratch.
   </details>

3. <!-- q: open id="d75dacee" -->
   Why must a migration runner support running some files outside a transaction?

   <details><summary>Answer</summary>

   Model answer: `CREATE INDEX CONCURRENTLY` cannot run inside a transaction block, and PostgreSQL refuses it there verbatim. The runner needs a no-transaction mode for concurrent index files.
   </details>

4. <!-- q: exact id="12c4abda" answer="3" -->
   Backfilling 6 rows in batches of 2 takes how many batch updates?

   <details><summary>Answer</summary>

   3, by $6 / 2$, as in worked example 4.
   </details>

5. <!-- q: open id="a19d400d" -->
   A pool checkout is leaked on an error path in one request handler. What does the server eventually show, and which [[databases/engines/postgresql/09-operating-it|lesson 09]] instrument finds it?

   <details><summary>Answer</summary>

   Model answer: backends stuck idle in transaction holding snapshots and locks, visible in `pg_stat_activity` by state and transaction age. The pool drains request by request until checkouts time out.
   </details>

## Check your understanding: worked problems
<!-- bite: 975ddfe8-f0fa-410f-9cf4-cd1b22cc32a1 -->

Fresh deployments, same contract arithmetic.

1. <!-- q: exact id="6846d881" answer="50" -->
   Four app copies pool 10 each, worker 10, budget 100. How much headroom remains?

   <details><summary>Answer</summary>

   50. Claimed is $4 \times 10 + 10 = 50$, so headroom is $100 - 50 = 50$, one copy more than worked example 1's 40 claimed and 60 left.
   </details>

2. <!-- q: open id="b0139534" -->
   Write the prepared statement that finds a dish by exact name through a bound parameter.

   <details><summary>Answer</summary>

   Model answer: `PREPARE find_dish(text) AS SELECT id, name FROM dishes WHERE name = $1;` then `EXECUTE find_dish('Jollof rice');` returns dish 1, as in section 2.
   </details>

3. <!-- q: exact id="a5d6eaa0" answer="t" accept="true" -->
   `convalidated` shows `f` for a `NOT VALID` check you just added. After a successful `VALIDATE CONSTRAINT`, what does it show?

   <details><summary>Answer</summary>

   t (true). The flag moves `f` to `t` only after the validating scan passes, as in worked example 4.
   </details>

4. <!-- q: open id="70fa39ca" -->
   Your migration adds a column with a constant default to a 50000-row table. What does scratch say about the rewrite cost, and which version note applies?

   <details><summary>Answer</summary>

   Model answer: no table rewrite on scratch 16.14: all 50000 rows read the default immediately, because the default is stored as metadata. The behaviour is documented for both 16 and the pinned 17 line; confirm with your [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]] version check.
   </details>

## Practice: the backend contract, in SQL
<!-- bite: f7bf249c-05c8-4611-ba08-e822c2d041e3 -->

1. Write your deployment's connection budget (copies, pool per copy, worker, headroom) against your server's `max_connections`, and where you would alert.
2. Prepare the guarded take and the name lookup; run the 0, the 999, the injection-shaped probe and the real name. Record rows returned each time.
3. Run the expand step on a scratch copy: add the nullable column, backfill in batches of 2 until still-null is 0, add the `NOT VALID` check, validate it, then try the concurrent index inside `BEGIN` (expect the refusal) and outside it (expect success). Drop your scratch index and column afterwards.
4. Add a constant-default column to a 50000-row scratch table and confirm all rows read the default without a long rewrite; drop it afterwards.

**Done when** your sheet shows a named-headroom budget, parameter probes answering 1, 0, 0 and 1 rows in that order (take 0, take 999, injection string, real name), a convalidated flag moving `f` to `t`, and the concurrent-index refusal quoted from your own session.

## Before moving on
<!-- bite: a15a3e2a-4b92-44a0-a1eb-5dfebb675cd8 -->

You are ready to close the subject when you can, without looking:

- parse a connection string and budget a pool against `max_connections`;
- bind every value as a parameter and say why;
- expand, backfill in batches, validate, and index concurrently outside transactions.

**Recap:** the backend spends [[databases/engines/postgresql/09-operating-it|lesson 09]]'s budget through pools, keeps values in the parameter channel (0 rows for the injection-shaped string, 1 for the real name), and changes schema by expand-contract: nullable add, batched backfill (3 batches of 2 on scratch), `NOT VALID` then validated, and concurrent indexes outside transaction blocks. Your project so far is the complete Mama Put data layer, operated and evolved: four tables from [[databases/engines/postgresql/02-modelling-the-data|lesson 02]], queried, indexed, transacted, stored, replicated, backed up, monitored, and now driven from a backend's side of the wire.

**Previous:** [[databases/engines/postgresql/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the PostgreSQL subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the same Mama Put data layer in another relational engine, continue in [[databases/engines/mysql/index|MySQL]], or in documents with [[databases/engines/mongodb/index|MongoDB]].

## Related
<!-- bite: 0361acee-294d-4b7f-a483-cce5c6628086 -->

- Theory counterparts: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] and the [[databases/migrations-reference|Migrations reference]].
- The full applications: [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]] and its sequels in the Express subject, where pools and migrations run inside a real service.
- Engines index: [[databases/engines/index|Database Engines]].

## About this lesson
<!-- bite: d215f3e9-d50a-4a0b-b77c-d525607ae0c3 -->

**Level:** Intermediate to advanced. Part of the PostgreSQL subject, closing it. Covers connection strings and environment discipline, per-process pool budgeting against `max_connections`, prepared statements with bound parameters (guarded take and injection-shaped probe, both executed on scratch PostgreSQL 16.14), and expand-contract migrations: nullable adds, batched backfills (6 rows in 3 batches of 2), `NOT VALID` to validated constraints, constant-default column adds on a 50000-row scratch table, and `CREATE INDEX CONCURRENTLY` failing inside a transaction block and succeeding outside it. Pool sizes per app copy are modelled from the backend canon; PgBouncer-mode and driver-level pool behaviour on the pinned `postgres:17` stack are queued in the subject's live-run list rather than claimed from scratch. The subject's SQL, plans, replication, backup and recovery mechanisms were each reproduced on scratch 16.14 and labelled as such; your pinned 17 server is the final authority, checked with [[databases/engines/postgresql/01-installing-postgresql-and-connecting|lesson 01]]'s three proof statements.
