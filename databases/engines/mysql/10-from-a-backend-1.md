---
id: f5b4b896-6ad2-4c0f-a41f-12108e530201
---

# From a Backend 1: Pools, Parameters and Migrations

**Using MySQL from a backend is an application process keeping a pool of open connections to the server, sending parameterised SQL over those connections, and evolving the schema through numbered migrations the server applies in order.**

## Before you start
<!-- bite: 35d87e3c-0532-4e43-915e-19b283512142 -->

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

An app connects, pools and migrates against MySQL, so how do connection settings, pool budgets, bound parameters and expand-contract migrations keep the database yours instead of the other way round? The pool is the budget [[databases/engines/mysql/09-operating-it|lesson 09]] computed, spent by code: each process holds a fixed number of sessions, checks one out per unit of work, and must return it — committed or rolled back — promptly. Parameters are placeholders such as `?` where values travel separately from the command text, so a value can never become syntax. Migrations are SQL files with numbers, applied exactly once per database and recorded, so laptop, tests and production converge on one schema — with the MySQL twist, from [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]], that DDL commits implicitly and a migration is a choreography, not a transaction.

## Think of it like this
<!-- bite: 212c3114-9edc-4799-962d-abfff58f5c2e -->

Think of the pool as Mama's counter stools: a fixed number of seats at the pass. A customer seated — a checked-out connection — places an order; when the order is done, the stool frees for the next customer. Bound parameters are the order ticket handed across the pass: the kitchen reads the dish name off the ticket and does not reinterpret the ticket as a new kind of order. Migrations are repainting the kitchen between services, never mid-rush with customers seated.

**Where the picture stops working.** Stools do not hold transactions hostage. A checked-out connection left mid-transaction by a crashed request holds its snapshot and locks until timeout or termination, which is why [[databases/engines/mysql/09-operating-it|lesson 09]]'s timeouts and pool checkout discipline are backend concerns, not server trivia. And a repaint during service is exactly what expand-contract exists to avoid.

## Where we stopped
<!-- bite: 2a72f85d-476b-41fc-9940-1ab4e8e6383a -->

[[databases/engines/mysql/09-operating-it|Lesson 09]] ended with the server instrumented and budgeted by hand: a 151-connection ceiling in the textbook model, holders named, totals ranked. This lesson spends that budget from the application's side and changes the schema the safe way, on the seeded `dishes` table: one new nullable column, backfilled in batches of two. The backend frameworks' own subjects run full applications on other engines; the MySQL-and-Flyway project linked in Related is where this subject's contract meets a real Java backend, and this lesson is the database contract they all share, shown in SQL and driver shapes.

## Terms used in this lesson
<!-- bite: 452acc67-0b23-4ac1-9cf7-000ef4095484 -->

1. **Connection settings**: This is the bundle naming host, port, database, user and password, held in the environment such as `DB_HOST`, `DB_USER` and `DB_PASSWORD`. It is secret-bearing and lives in the environment, never in code.
2. **Pool**: This is a fixed set of open connections one process maintains, lending them to units of work and taking them back. Pool size times process count is the [[databases/engines/mysql/09-operating-it|lesson 09]] budget.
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

Keep the real values in `.env` (gitignored) and a placeholder twin in `.env.example`, the discipline the backend canon drills; the previous lesson's `mama_app` account is the user this configuration connects as, never root. The charset line is [[databases/engines/mysql/02-modelling-the-data|lesson 02]]'s utf8mb4 decision arriving at the driver, and the timezone line is a convention decision to make deliberately against [[databases/engines/mysql/02-modelling-the-data|lesson 02]]'s wall-clock `DATETIME` columns: what the driver hands back for those columns is queued for the live check, and the application's stated convention — not a driver default discovered in production — must govern it. The Java world's twin shapes appear in the reference as a `PreparedStatement` over JDBC and a Hikari pool capped by a single maximum-pool-size setting; the names differ, the contract is identical: bounded pool, bound parameters, one connection per unit of work.

Pool discipline the server depends on: one checkout per unit of work, always returned in a `finally`-equivalent path; transactions begun and ended on the same checked-out connection; and pool wait treated as a signal to investigate, not as a reason to raise limits blindly. One clock governs the pool's far end: the server closes idle connections at `wait_timeout` — 28800 seconds in the modelled textbook default — so a pool lifetime longer than that earns the classic gone-away error on a quiet Monday morning. The reference's two defences both apply: keep-alive on the connection, or a pool idle lifetime shorter than the server's timeout. Which your driver honours is a live check.

## 2. Parameters: values travel separately
<!-- bite: f49cb29f-edcf-4bd6-a09a-9b682a25bb10 -->

The guarded take from [[databases/engines/mysql/05-transactions-and-concurrency|lesson 05]] as a parameterised statement, in the `mysql2` spelling:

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

[[databases/engines/mysql/05-transactions-and-concurrency|Lesson 05]]'s DDL exception designs every migration here: a schema change cannot be wrapped in one atomic transaction, so expand-contract carries the safety instead. The expand step adds the new shape nullable — a new column, a new index — while old code keeps running. The backfill then fills it in `LIMIT` batches, exploiting MySQL's single-table `UPDATE ... ORDER BY ... LIMIT` extension the reference drills: update the next few rows by a stable order, commit the batch, repeat until the still-null count is zero. Each batch is small enough that its locks and redo stay boring, and the loop can stop and resume between deploys. The contract step, in a later deploy after every copy runs the new code, makes the column non-nullable or drops the old one — each its own numbered migration, its own implicit commit, recorded before the next begins.

Index work follows the same respect: modern MySQL performs many index builds in place without fully blocking writes — the `ALGORITHM=INPLACE, LOCK=NONE` options name that intention — but which operations qualify, and at what cost on your table, is a live measurement queued in the practice, never an assumption printed here. And the framework warning from the reference stands verbatim in spirit: an ORM's automatic schema synchronisation (`synchronize` in the TypeORM shape, auto-DDL modes in its Java cousins) is a development convenience that must be off in production, where numbered migrations and a validate-not-generate posture are the contract.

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

## Before moving on
<!-- bite: 1309b21a-12e7-4366-acee-33d2e788cced -->

You can size a pool, pass parameters and write a migration that respects implicit commits. **Next:** [[databases/engines/mysql/11-from-a-backend-2|11 — From a Backend 2: Pools, Parameters and Migrations, Worked]], which spends the pool budget, keeps an injection string as data, retries a transaction and backfills in batches.

## Related
<!-- bite: 72c83dc9-95f0-4dff-aa84-d30492247476 -->

- Theory counterpart: [[databases/35-operating-a-database-1|35 — Operating a Database 1: Migrations on a Live Database]], and the [[databases/migrations-reference|Migrations reference]].
- A MySQL backend in the vault: [[projects/record-id-generator-java/learning/04-database-mysql-flyway|04 — MySQL and Flyway]], where migrations run inside a real Java service.
- Engines index: [[databases/engines/index|Database Engines]].

## About this lesson
<!-- bite: 32f56992-9b49-4d4d-afdd-70da59d76c41 -->

**Level:** Intermediate to advanced. Part of the MySQL subject, part 1 of 2 on using it from a backend. Covers environment-held connection settings, per-process pool budgeting against the modelled ceiling, parameterised statements with bound values (guarded take and injection-shaped probe as asserted models), checkout discipline with same-connection transaction and last-insert reading, whole-transaction deadlock retry, idle-timeout pool lifetime, and expand-contract migrations with ordered limited backfill batches and implicit-commit honesty, with ORM auto-synchronisation refused for production. Written-not-run throughout: no Node, Java or driver executed against any server in this subject, so pool spends (40 of 151), probe outcomes (1, 0, 0, 1 rows), the retry schedule and the 3-batch backfill are asserted models from `scripts/diagrams/db_engines_mysql.py`, and every driver behaviour on the pinned stack is queued live. Folds section 19 of the former MySQL reference page in trimmed driver shape, its deadlock retry from section 12.4, its batching update form from section 6.2, and its idle-timeout and select-star pitfalls from section 20.
