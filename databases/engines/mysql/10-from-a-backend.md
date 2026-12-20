---
id: 7ae9bddc-a7e5-4835-9529-7d95b44fb7e7
---

# From a Backend

**Using MySQL from a backend is an application process keeping a pool of open connections to the server, sending parameterised SQL over those connections, and evolving the schema through numbered migrations the server applies in order.**

## Before you start
<!-- bite: 0496cfe4-0129-4a9d-86c9-a96647d9698e -->

You need:

- the operated server from [[databases/engines/mysql/09-operating-it|09 — Operating It]], with its connection budget and instruments;
- the theory counterpart [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]] and the migrations reference linked in Related. This lesson is the MySQL-facing side of backend work: what the server sees from an application, which this subject can show you in SQL even where no app framework is present.

**After this lesson you will be able to:**
1. read a connection configuration part by part and keep its password out of code and version control;
2. budget pooled connections per process against `max_connections`, with headroom named;
3. prove with bound parameters that an injection-shaped string stays data, while the real value matches;
4. run an expand-contract migration that respects implicit commits: add nullable, backfill in `LIMIT` batches, then contract.

**How to study it:** treat every driver snippet as a labelled shape, not a run program. This subject had no MySQL server and no drivers installed, so the counts below are asserted models and every driver behaviour is queued for the first live run — say so wherever you quote the code.

## What using MySQL from a backend is
<!-- bite: ce9da523-0eb1-423f-93e6-f70c095542cb -->

An app connects, pools and migrates against MySQL, so how do connection settings, pool budgets, bound parameters and expand-contract migrations keep the database yours instead of the other way round? The pool is the budget lesson 09 computed, spent by code: each process holds a fixed number of sessions, checks one out per unit of work, and must return it — committed or rolled back — promptly. Parameters are placeholders such as `?` where values travel separately from the command text, so a value can never become syntax. Migrations are SQL files with numbers, applied exactly once per database and recorded, so laptop, tests and production converge on one schema — with the MySQL twist, from lesson 05, that DDL commits implicitly and a migration is a choreography, not a transaction.

## Think of it like this
<!-- bite: 212c3114-9edc-4799-962d-abfff58f5c2e -->

Think of the pool as Mama's counter stools: a fixed number of seats at the pass. A customer seated — a checked-out connection — places an order; when the order is done, the stool frees for the next customer. Bound parameters are the order ticket handed across the pass: the kitchen reads the dish name off the ticket and does not reinterpret the ticket as a new kind of order. Migrations are repainting the kitchen between services, never mid-rush with customers seated.

**Where the picture stops working.** Stools do not hold transactions hostage. A checked-out connection left mid-transaction by a crashed request holds its snapshot and locks until timeout or termination, which is why lesson 09's timeouts and pool checkout discipline are backend concerns, not server trivia. And a repaint during service is exactly what expand-contract exists to avoid.

## Where we stopped
<!-- bite: 2a72f85d-476b-41fc-9940-1ab4e8e6383a -->

Lesson 09 ended with the server instrumented and budgeted by hand: a 151-connection ceiling in the textbook model, holders named, totals ranked. This lesson spends that budget from the application's side and changes the schema the safe way, on the seeded `dishes` table: one new nullable column, backfilled in batches of two. The backend frameworks' own subjects run full applications on other engines; the MySQL-and-Flyway project linked in Related is where this subject's contract meets a real Java backend, and this lesson is the database contract they all share, shown in SQL and driver shapes.

## Terms used in this lesson
<!-- bite: 452acc67-0b23-4ac1-9cf7-000ef4095484 -->

1. **Connection settings**: This is the bundle naming host, port, database, user and password, held in the environment such as `DB_HOST`, `DB_USER` and `DB_PASSWORD`. It is secret-bearing and lives in the environment, never in code.
2. **Pool**: This is a fixed set of open connections one process maintains, lending them to units of work and taking them back. Pool size times process count is the lesson 09 budget.
3. **Parameterised statement**: This is a SQL statement with placeholders such as `?`, where values travel separately from the command text. Every driver in this lesson sends values this way; the server-side `PREPARE` spelling is the mechanism's visible form.
4. **Migration**: This is a numbered SQL file changing the schema, applied exactly once per database and recorded in a bookkeeping table. Editing an applied migration is forbidden; write the next number.
5. **Expand-contract**: This is the safe choreography for live schema change: add the new shape (expand), write and read both during the transition, then remove the old shape (contract) in a later deploy.
6. **Checkout**: This is one pool connection lent to one unit of work for exactly that unit's duration, transactions included. The same connection begins, runs and ends the transaction, then returns.

## 1. Connection settings and pools, as the server sees them
<!-- bite: ea4fe255-1ff2-409e-b5fd-457902f99d1d -->

In Node with `mysql2`, the reference's pool shape — trimmed to its load-bearing parts — is a settings object read from the environment:

```javascript
const pool = mysql.createPool({
  host: process.env.DB_HOST || 'localhost',
  port: 3306,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  database: process.env.DB_NAME,
  waitForConnections: true,
  connectionLimit: 10,
  charset: 'utf8mb4',
  timezone: '+00:00',
});
```

Keep the real values in `.env` (gitignored) and a placeholder twin in `.env.example`, the discipline the backend canon drills; the previous lesson's `mama_app` account is the user this configuration connects as, never root. The charset line is lesson 02's utf8mb4 decision arriving at the driver, and the timezone line is a convention decision to make deliberately against lesson 02's wall-clock `DATETIME` columns: what the driver hands back for those columns is queued for the live check, and the application's stated convention — not a driver default discovered in production — must govern it. The Java world's twin shapes appear in the reference as a `PreparedStatement` over JDBC and a Hikari pool capped by a single maximum-pool-size setting; the names differ, the contract is identical: bounded pool, bound parameters, one connection per unit of work.

Pool discipline the server depends on: one checkout per unit of work, always returned in a `finally`-equivalent path; transactions begun and ended on the same checked-out connection; and pool wait treated as a signal to investigate, not as a reason to raise limits blindly. One clock governs the pool's far end: the server closes idle connections at `wait_timeout` — 28800 seconds in the modelled textbook default — so a pool lifetime longer than that earns the classic gone-away error on a quiet Monday morning. The reference's two defences both apply: keep-alive on the connection, or a pool idle lifetime shorter than the server's timeout. Which your driver honours is a live check.

## 2. Parameters: values travel separately
<!-- bite: f49cb29f-edcf-4bd6-a09a-9b682a25bb10 -->

The guarded take from lesson 05 as a parameterised statement, in the `mysql2` spelling:

```javascript
const [result] = await pool.execute(
  'UPDATE dishes SET portions_left = portions_left - ? WHERE id = ? AND portions_left >= ?',
  [take, dishId, take]
);
```

The placeholders receive integers as data; the guard compares numbers, not text. The insert counterpart reads its new id from the same connection's `insertId`, the driver's face of `LAST_INSERT_ID()` — a per-connection value, safe only because the insert and the read share one checkout. Transactions make the checkout explicit, which is where the reference's transfer example earns its keep in skeleton:

```javascript
const conn = await pool.getConnection();
try {
  await conn.beginTransaction();
  // ...statements on conn only...
  await conn.commit();
} catch (err) {
  await conn.rollback();
  throw err;
} finally {
  conn.release();
}
```

Deadlock handling rides on the same skeleton: the deadlock error — 1213 in the textbook numbering — fails the whole transaction, the skeleton rolls it back, and the retry loop reruns the unit from `beginTransaction`, with a growing pause, a bounded attempt count, and business refusals (the guarded take matching zero rows) never retried as if they were contention. Worked example 4 models that schedule.

## 3. Migrations that respect implicit commits
<!-- bite: 082d6ccf-bdba-45da-a60e-b99720fb8f93 -->

Lesson 05's DDL exception designs every migration here: a schema change cannot be wrapped in one atomic transaction, so expand-contract carries the safety instead. The expand step adds the new shape nullable — a new column, a new index — while old code keeps running. The backfill then fills it in `LIMIT` batches, exploiting MySQL's single-table `UPDATE ... ORDER BY ... LIMIT` extension the reference drills: update the next few rows by a stable order, commit the batch, repeat until the still-null count is zero. Each batch is small enough that its locks and redo stay boring, and the loop can stop and resume between deploys. The contract step, in a later deploy after every copy runs the new code, makes the column non-nullable or drops the old one — each its own numbered migration, its own implicit commit, recorded before the next begins.

Index work follows the same respect: modern MySQL performs many index builds in place without fully blocking writes — the `ALGORITHM=INPLACE, LOCK=NONE` options name that intention — but which operations qualify, and at what cost on your table, is a live measurement queued in the practice, never an assumption printed here. And the framework warning from the reference stands verbatim in spirit: an ORM's automatic schema synchronisation (`synchronize` in the TypeORM shape, auto-DDL modes in its Java cousins) is a development convenience that must be off in production, where numbered migrations and a validate-not-generate posture are the contract.

## Worked example 1: spend the pool budget from the app side
<!-- bite: c5ede088-b584-40bb-b3c1-fd39cadf4364 -->

**Formula.** Application-side spend is copies times pool size plus workers, judged against the same ceiling lesson 09 read: used by the app equals the sum of per-process pools, headroom equals ceiling minus that spend, operator sessions aside.

**Knowns:** the modelled ceiling is 151. Three app copies pool 10 connections each. One worker pools 10.

**Want:** the application spend and the remaining headroom $= ?$

## Worked example 1 continued: spend the pool budget from the app side
<!-- bite: 4628590e-f949-4cb0-b1a0-c0e9e289b890 -->

**Put in the values:**

- App copies: $3 \times 10 = \mathbf{30}$ connections.
- Worker pool: $\mathbf{10}$ connections.
- Application spend: $30 + 10 = \mathbf{40}$ of $\mathbf{151}$.
- Headroom: $151 - 40 = \mathbf{111}$ connections for admin sessions, migrations, rollouts and growth.

Lesson 09 arrived at 44 used because it reserved 4 admin sessions by hand; the application-side count is 40 because the app owns only its pools. The script asserts both views from the same stated numbers. The lesson the budget teaches is unchanged from either side of the wire: write the spenders down before the rush writes them for you, and alert on approach to the ceiling rather than at it.

![Modelled pool spend from the application side: three copies and a worker spend 40 of the 151 ceiling.](images/my-10-pool-budget.svg)

## Worked example 2: the parameterised guarded take
<!-- bite: c40a97c3-917e-48fe-a51f-0a158357fcdb -->

**Formula.** A parameterised guarded take binds its values as data: a take within portions returns the row once with portions unchanged by a zero take, and a take beyond portions matches no row.

**Knowns:** for this probe dish 4 stands at 11 portions. Calls, in order: take 0, then take 999, both through the section 2 statement with the take bound in both placeholder places.

**Want:** rows returned and portions after each call $= ?$

## Worked example 2 continued: the parameterised guarded take
<!-- bite: e25617e1-224f-409f-accc-db375e45c9fe -->

**Put in the values:**

- Take 0: $\mathbf{1}$ row lands, portions stay $\mathbf{11}$.
- Take 999: the guard $11 \ge 999$ fails, $\mathbf{0}$ rows match, portions stay $\mathbf{11}$.

The model asserts the pair arithmetically over the stated standing portions. The live version is your driver's affected-row report, queued with the driver itself: this subject ran no Node and no Java against any server, and the snippet in section 2 is a shape to verify, not a program that ran here.

![Modelled parameterised guarded-take results: taking 0 returns the row at 11 portions, taking 999 returns no rows.](images/my-10-prepared-results.svg)

## Worked example 3: the injection-shaped string stays data
<!-- bite: 15edd01f-f578-4a4f-b338-1e261af53b43 -->

**Formula.** A bound value is compared as data: it matches exactly the rows whose column equals the whole string, and no rows when no dish carries that name.

**Knowns:** the lookup binds a name parameter. Two values are tried: the injection-shaped string built from quote, or, quote, one, quote, equals, quote, one, and the real name Jollof rice. Six dishes exist; none is named by the first string.

**Want:** matched rows for each bound value $= ?$

## Worked example 3 continued: the injection-shaped string stays data
<!-- bite: 018c962d-303a-4cd8-be7f-ab786418c843 -->

**Put in the values:**

- Injection-shaped string, bound: $\mathbf{0}$ dishes match — it is a name that matches nothing.
- Jollof rice, bound: $\mathbf{1}$ dish matches.

Concatenating user input into SQL text would have turned the first probe into a true condition over every dish; binding it as a parameter makes it a name. The script asserts the pair over the seeded name list — zero for the shaped string, one for the real name — and the driver behaviour that delivers values in that separate channel is queued for the live run. Every driver in the backend canon sends values this way; string-built SQL is the hole this section exists to close.

![Modelled bound-parameter probe results: the injection-shaped string matches no dishes and the real name matches one.](images/my-10-injection-probe.svg)

## Worked example 4: retry the whole transaction, modelled
<!-- bite: 03e301e3-a3c4-425e-9b76-e3bb460b325d -->

**Formula.** A deadlock fails the whole transaction back to its start. The retry contract reruns the unit from its first statement on the same checkout discipline, up to a bounded attempt count, and commits once.

**Knowns:** attempt 1 deadlocks at its second statement in the model and is rolled back. Attempt 2 rerunning the identical unit succeeds.

**Want:** the attempt schedule and the commit count $= ?$

## Worked example 4 continued: retry the whole transaction, modelled
<!-- bite: c433e0a9-2207-42b1-82ae-ce739996d47f -->

**Put in the values:**

- Attempt $\mathbf{1}$: deadlocks at step 2, rolled back, $\mathbf{0}$ commits.
- Attempt $\mathbf{2}$: the whole transaction rerun from its first statement, $\mathbf{1}$ commit at the end.

Two attempts, one commit, nothing half-applied between them — the schedule the script asserts as the modelled pair. The guards around it are the lesson: only contention errors (deadlock, lock-wait timeout) enter this loop; a guarded take matching zero rows is a business answer returned to the caller, never retried into a different one. On your live stack the error identity your driver surfaces is the queued check.

![Modelled deadlock retry: attempt 1 rolls back, attempt 2 reruns the whole transaction and commits once.](images/my-10-retry-schedule.svg)

## Worked example 5: backfill six dishes in three batches
<!-- bite: fc73dc64-47ae-422e-9374-2c1bd8920be7 -->

**Formula.** Batched backfill counts batches as rows divided by batch size, running an ordered update with a limit per batch until no rows remain in the old state.

**Knowns:** the expand step adds a nullable column to the six seeded dishes. The backfill updates at most 2 rows per batch, ordered by id, in the loop of section 3.

**Want:** batch count and the running total after each batch $= ?$

## Worked example 5 continued: backfill six dishes in three batches
<!-- bite: 5cdc4dfd-a56c-44aa-b578-7e23e538f46c -->

**Put in the values:**

- Batch 1 updates the first 2 dishes (Jollof rice, Beans and plantain): running total $\mathbf{2}$.
- Batch 2 updates the next 2 (Pounded yam and egusi, Suya platter): running total $\mathbf{4}$.
- Batch 3 updates the last 2 (Fried rice, Moi moi): running total $\mathbf{6}$.

Six rows at two per batch is $\mathbf{3}$ batches, asserted in the script from the seeded list. The statement shape — the ordered, limited `UPDATE` looped until still-null is zero — is queued for the live run's first syntax and locking check, as is the in-place index option of section 3. After the third batch the contract step may tighten the column, in its own migration, once every running copy reads the new shape.

![Modelled backfill batches of two dishes: three batches take the running count from two to four to six.](images/my-10-backfill-batches.svg)

## Common pitfalls
<!-- bite: e0de6353-fbe4-4939-9103-7df1b512b6dc -->

1. **Releasing a pooled connection mid-transaction.** The next checkout inherits an open transaction, its snapshot and its locks. Return connections only after commit or rollback, in a finally-equivalent path.
2. **Reading LAST_INSERT_ID on a different checkout.** The value is per-connection. A pool that hands the insert and the read different connections hands back someone else's id — or none. Same checkout, always.
3. **Building SQL by string concatenation.** Values belong in placeholders, section 2's whole argument. A concatenated value is syntax waiting for its quote.
4. **Letting pool idle life outlive the server timeout.** Connections closed at `wait_timeout` surface as gone-away on first use after a quiet spell. Shorten the pool's idle lifetime or enable keep-alive, and verify which your driver honours.
5. **Shipping automatic schema synchronisation to production.** ORM auto-DDL shapes the production schema as a side effect of deploys. Migrations own the schema; validation-only modes check it.
6. **Editing an applied migration.** The bookkeeping table says it ran; editing it makes the record a lie and every other database a divergence. Write the next number.

## Limits: where the backend contract bends
<!-- bite: 344af5cd-d700-4d15-925f-f0c3a18653fc -->

- **No driver ran here.** Pool option names, error identities, timezone rendering for wall-clock columns and affected-row reports are shapes from the reference and the drivers' documented forms, queued for the pinned stack's first live run. Compile-risk included.
- **External poolers are named, not exercised.** Multiplexing many client connections onto fewer server sessions is the next rung when copies times pool approaches the ceiling; its session-state caveats belong to that rung's live verification.
- **Implicit commits cap what a migration can promise.** Atomicity across DDL is unavailable by construction; expand-contract and idempotent, resumable steps are the substitute, and each migration must survive being run twice where the tool allows.
- **In-place index builds are measurements, not guarantees.** Which operations qualify for non-blocking builds, and their cost on your table, is a live exercise in the practice — run it on a copy before the Friday deploy.

## Check your understanding
<!-- bite: 9b536bbe-45a5-4254-9510-34ffc0269526 -->

Try each one before you open the answer.

1. <!-- q: mcq id="87d436ac" -->
   Why must an insert and its `LAST_INSERT_ID()` read share one pooled checkout?

   - [ ] The pool rewrites ids between checkouts
   - [x] The value is per-connection, so another checkout can hold a different last insert
   - [ ] Ids are stored in the application instead
   - [ ] The server forbids two checkouts at once

   <details><summary>Answer</summary>

   Per-connection state. The reference's driver shape reads `insertId` from the same connection that inserted, and the pool must not be allowed to interleave another unit of work between the two.
   </details>

2. <!-- q: exact id="7bf847f7" answer="111" -->
   Three app copies pool 10, a worker pools 10, against the modelled ceiling of 151. What headroom remains app-side?

   <details><summary>Answer</summary>

   111 connections: 40 spent of 151, as in worked example 1.
   </details>

3. <!-- q: open id="0b9d69a2" -->
   The injection-shaped string returns every dish in a staging test. What is the likeliest defect?

   <details><summary>Answer</summary>

   Model answer: the value was concatenated into the SQL text instead of bound as a parameter, turning data into a true condition over all rows. Bound correctly it matches zero dishes, worked example 3.
   </details>

4. <!-- q: mcq id="02fd69a6" -->
   A migration wraps a column add and a data backfill in one transaction block. What actually happens at the DDL?

   - [ ] The DDL waits for commit like any statement
   - [x] The DDL commits implicitly, and the block's atomicity ends there
   - [ ] The server refuses the migration outright
   - [ ] The transaction silently extends to both statements

   <details><summary>Answer</summary>

   Implicit commit. The schema change lands on its own, so a later failure leaves the new column behind and the backfill unwritten — the state expand-contract is designed to make safe and resumable.
   </details>

5. <!-- q: exact id="8ecbab05" answer="11" -->
   Dish 4 stands at 11 portions for the prepared probe. A take of 0 lands through the parameterised statement. What do portions read afterwards?

   <details><summary>Answer</summary>

   11 portions, one row returned, as in worked example 2. The paired take of 999 matches zero rows and also leaves 11.
   </details>

## Check your understanding: worked problems
<!-- bite: d7f6fa3e-e572-406c-b1fd-4cd150b8a31c -->

Fresh spends and batches, same methods as the worked examples.

1. <!-- q: exact id="3e4274ba" answer="116" -->
   The worker pool drops to 5 while three app copies keep pooling 10, against 151. What headroom remains?

   <details><summary>Answer</summary>

   116 connections: the spend falls by 5 to 35, and 151 minus 35 is 116, by worked example 1's subtraction.
   </details>

2. <!-- q: exact id="c22d097b" answer="5" -->
   A backfill must fill 10 dish rows in batches of 2. How many batches does the loop run?

   <details><summary>Answer</summary>

   5 batches, by worked example 5's division: ten rows at two per batch.
   </details>

3. <!-- q: exact id="21fe00e0" answer="7" -->
   Portions stand at 11 for a parameterised take of 4, guard passing. What remains afterwards?

   <details><summary>Answer</summary>

   7 portions, with one row affected — the guarded-take arithmetic of worked example 2 with fresh numbers.
   </details>

4. <!-- q: open id="6fac196a" -->
   Attempt 1 deadlocks and rolls back; attempt 2 commits. State the retry rules this lesson insists on, in three short clauses.

   <details><summary>Answer</summary>

   Model answer: retry only contention errors, rerun the whole transaction from its first statement on a fresh checkout discipline, and stop after a bounded number of attempts with a growing pause — worked example 4's schedule, never a single-statement retry.
   </details>

## Practice: the backend contract, in SQL
<!-- bite: d9dbc788-0a0f-4649-8765-5e4f9aeb024c -->

1. Write your deployment's connection budget — copies, pool per copy, worker, headroom — against your server's `max_connections`, and where you would alert.
2. Run the parameterised guarded take and name lookup in your stack's SQL form: take 0, take 999, the injection-shaped probe, and the real name. Record rows returned each time.
3. Run the expand step on a scratch copy: add the nullable column, backfill with the ordered limited update in batches of 2 until still-null is zero, and only then contract it in a second migration.
4. Build one index with the in-place intention on a scratch copy and time it against a plain build; record which options your version accepted.

**Done when** your sheet shows a named-headroom budget, parameter probes answering 1, 0, 0 and 1 rows in that order (take 0, take 999, injection string, real name), a backfill whose still-null count reaches zero in batches, and an index build whose accepted options your version confirmed by name.

## Before moving on
<!-- bite: c3399000-f6bf-4333-bed1-05b0d7af38f7 -->

You are ready to close the subject when you can, without looking:

- parse a connection configuration and budget a pool against `max_connections`;
- bind every value as a parameter on one checkout and say why;
- expand, backfill in limited batches, and contract — respecting implicit commits throughout.

**Recap:** the backend spends lesson 09's budget through pools, keeps values in the parameter channel (0 rows for the injection-shaped string, 1 for the real name), retries deadlocks as whole transactions, and changes schema by expand-contract with batched backfills (3 batches of 2 on the seed). Your project is now the complete Mama Put data layer, driven from a backend's side of the wire: four tables modelled, queried, indexed, transacted, stored, replicated, backed up, operated — and pooled.

**Previous:** [[databases/engines/mysql/09-operating-it|09 — Operating It]].

**Next:** none in this subject; the MySQL subject closes here. For the theory each lesson linked, return to the [[databases/index|databases subject]]; for the same Mama Put data layer with no server at all, continue in [[databases/engines/sqlite/index|SQLite]], or compare it line by line with [[databases/engines/postgresql/index|PostgreSQL]].

## Related
<!-- bite: 8bea9940-ac95-4aa1-b8b2-3f50084a8f5e -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], and the [[databases/migrations-reference|Migrations reference]].
- A MySQL backend in the vault: [[projects/record-id-generator-java/learning/04-database-mysql-flyway|04 — MySQL and Flyway]], where migrations run inside a real Java service.
- Engines index: [[databases/engines/index|Database Engines]].

## About this lesson
<!-- bite: 855e6de7-d0cc-48da-a476-c6eff57e2400 -->

**Level:** Intermediate to advanced. Lesson 10 of the MySQL subject, closing it. Covers environment-held connection settings, per-process pool budgeting against the modelled ceiling, parameterised statements with bound values (guarded take and injection-shaped probe as asserted models), checkout discipline with same-connection transaction and last-insert reading, whole-transaction deadlock retry, idle-timeout pool lifetime, and expand-contract migrations with ordered limited backfill batches and implicit-commit honesty, with ORM auto-synchronisation refused for production. Written-not-run throughout: no Node, Java or driver executed against any server in this subject, so pool spends (40 of 151), probe outcomes (1, 0, 0, 1 rows), the retry schedule and the 3-batch backfill are asserted models from `scripts/diagrams/db_engines_mysql.py`, and every driver behaviour on the pinned stack is queued live. Folds section 19 of the former MySQL reference page in trimmed driver shape, its deadlock retry from section 12.4, its batching update form from section 6.2, and its idle-timeout and select-star pitfalls from section 20.
