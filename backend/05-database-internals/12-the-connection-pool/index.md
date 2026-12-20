---
id: dbdb88e1-0863-4fe2-b692-4c710315f197
---

# The Connection Pool: Sizing It, Waiting for It, Leaking It

**A connection pool keeps a few database connections open and lends them to requests one at a time, so the pool's size is the most requests that can use the database at once, and every other request waits in line.**

## What a connection pool is
<!-- bite: c854377f-8ce9-4095-9122-a3c72c06179d -->

Opening a PostgreSQL connection takes a few milliseconds and starts a whole new process on the database server. Doing that for every request would be slow, and a busy site would start thousands of processes. So the app opens a handful of connections once and keeps them: a **pool**. A request borrows one, runs its queries, and gives it back.

That makes the pool a limit. With 5 connections, 5 requests use the database at a time; the 6th waits. This lesson measures that wait, shows what happens when a request forgets to give its connection back, and works out how big a pool should be.

## Before you start
<!-- bite: ab809eb9-ee40-4b9a-ba8b-9ae2b417d94c -->

You should have finished [[backend/05-database-internals/11-orms-and-n-plus-1/index|ORMs and N+1]].

After this lesson you will be able to:

1. Predict how long requests wait when there are more of them than connections.
2. Show what one leaked connection per request does to a pool.
3. Explain why every app server's pool counts against the database's `max_connections`.
4. Choose a pool size and the settings that stop a pool from hanging forever.

## Where we stopped
<!-- bite: b598966c-3997-433a-af5d-5b5ea079fb8e -->

`store/tx.ts` (from [[backend/05-database-internals/07-transactions-1/index|Transactions 1]]) borrows a client with `pool.connect()` and releases it in `finally`. Today `store/load.ts` sends bursts of requests through pools of different sizes and records how long each one waited for a connection.

## Think of it like this
<!-- bite: 38cfcb39-299e-4140-ae0e-c12fef2c360f -->

Mama Put has 5 plates. Every customer needs a plate while they eat, then gives it back to be washed and handed to the next. With 5 customers, nobody waits. With 20 arriving at once, 15 stand in line, and the last 5 wait for three rounds of eating before they get a plate.

If a customer walks off with a plate, there are 4. If five walk off with plates, nobody else ever eats.

**Where the picture stops working.** Mama could buy more plates. A database can't take unlimited connections: each one is a process using memory on the server, and past a point more connections make everything slower, not faster.

## Terms used in this lesson
<!-- bite: 1b89cc32-5c9b-44cc-b540-416a3267837f -->

1. **Connection**: This is one open session between the app and the database. In PostgreSQL each is a separate server process.
2. **Pool size** (`max`): This is the most connections the pool will open.
3. **Checked out**: This is a connection lent to a request and not yet released.
4. **Waiting**: This is a request queued inside the pool for a connection, which `pg` shows as `waitingCount`.
5. **Leak**: This is a connection checked out and never released, usually because an early `return` or an error skipped the `release()`.
6. **`max_connections`**: This is the database's own limit on connections from all clients together; 100 by default.

## Step 1: a burst of requests
<!-- bite: 3da48d41-1662-431a-a42d-aadc2fe64418 -->

Create `store/load.ts`:

```ts
import pg from "pg";

// `n` requests arrive at once; each needs the database for `ms` milliseconds. Returns, for each request,
// how long it waited for a connection and how long it took in all.
export async function burst(pool: pg.Pool, n: number, ms: number) {
  const start = performance.now();
  return Promise.all(Array.from({ length: n }, async () => {
    const t0 = performance.now();
    const db = await pool.connect();
    const waited = performance.now() - t0;
    try {
      await db.query("SELECT pg_sleep($1)", [ms / 1000]);
    } finally {
      db.release(); // always, even if the query throws
    }
    return { waited, total: performance.now() - start };
  }));
}

// What the pool looks like right now: connections open, connections free, requests queued.
export const poolState = (pool: pg.Pool) =>
  ({ open: pool.totalCount, idle: pool.idleCount, waiting: pool.waitingCount });
```

`pg_sleep` stands in for a request's real database work: a query, or an N+1 page, that keeps the connection busy for a while.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py the-connection-pool/typescript` starts a throwaway PostgreSQL, runs each burst, and checks this page still shows the same code.

## Step 2: predict, then measure the queue
<!-- bite: 7b9c7d4e-6038-4e16-bbf4-ed97be8c7f1f -->

Make a `pg.Pool({ max: 5 })`. Warm it up with `burst(pool, 5, 1)` so the 5 connections are already open. Then run `burst(pool, 20, 100)`: 20 requests, each holding a connection for 100 ms.

Before running it, write down how long the whole burst takes, and the longest any request waits for a connection. Then do the same with `max: 20`.

<details><summary>What you should see</summary>

With 5 connections: about **400 ms** in all, and the longest wait about **300 ms**. Only the first 5 requests get a connection straight away. With 20: about **100 ms** in all, and nobody waits.

</details>

**Done when** you have both bursts' times and can say where the 300 ms came from.

## Four waves
<!-- bite: 5ae5b97d-ef22-4e43-8f0e-b89d5cccfa59 -->

![20 requests of 100 ms through a pool of 5 connections go in 4 waves; the last 5 wait 300 ms](../../images/bd-pool-waves.svg)

The 20 requests ran in 4 waves of 5. Requests 16 to 20 spent 300 ms waiting for a connection before doing 100 ms of work. Their users saw 400 ms, and the database was only busy for 100 ms of it.

## Why not make the pool huge?
<!-- bite: 992c73fa-674b-43ad-8511-58b00eef5ec4 -->

The `max: 20` pool was 4 times faster here because `pg_sleep` does no real work: the database just waits. Real queries use the database server's CPU and disk. Once the server is busy, more connections don't add more CPU; they make the queries take turns on it, and each runs slower. Past that point, a request waiting in the pool loses nothing, because a free connection wouldn't have finished its query any sooner.

A common starting point is a small multiple of the database server's CPU cores (PostgreSQL's wiki suggests about cores × 2 plus the number of disks), then measuring under load. The surprising result many teams find is that a **smaller** pool is often faster, with the queue moved from inside the database to inside the app, where waiting is cheap.

## Every pool counts
<!-- bite: d3ca6955-7d67-4ee3-bb3d-bf7ce118647d -->

Each app server has its own pool, and the database counts every connection from all of them:

![Every app server opens its own pool, and the database counts every connection: 3 servers with pools of 10 use 30 of its 100](../../images/bd-connections.svg)

The lab runs 3 pools of 10 at once: PostgreSQL shows 30 client connections, against `max_connections` of 100. Scale to 10 app servers with pools of 10 and you're at 100: the 101st connection, perhaps your own `psql` during an incident, is refused. Serverless functions are worse: every running copy can open its own pool.

## Staying under the limit
<!-- bite: e7ae2b27-64d2-47ef-8405-f5236397aefb -->

So the sum of all pools must stay under `max_connections`, with room for migrations, admin tools and monitoring. When it can't, put **PgBouncer** (a connection pooler that sits in front of PostgreSQL) between the apps and the database, so thousands of app connections share a few dozen real ones.

## Step 3: a leak
<!-- bite: 49e60678-0592-4153-899a-0c74f7aba9fc -->

Make `pg.Pool({ max: 5, connectionTimeoutMillis: 300 })`. Then, 5 times, check out a client, run `SELECT 1`, and **don't** release it, as an early `return` before `release()` would. Print `poolState(pool)`, then try `pool.query("SELECT 1")`.

Predict before running: what does the state show, and what does the last query do?

<details><summary>What you should see</summary>

`{ open: 5, idle: 0, waiting: 0 }`: 5 connections, all checked out, none free. The last query waits 300 ms and fails: `timeout exceeded when trying to connect`. Every later request fails the same way, until the app restarts. Without `connectionTimeoutMillis` (the default is to wait forever), they'd hang instead.

</details>

**Done when** you've seen the pool fill with leaked clients and the next query time out.

## Stopping leaks and hangs
<!-- bite: 52cc14a0-74fa-4111-aa9d-34636f407051 -->

1. **Release in `finally`**, as `burst` and `withTransaction` do, so errors and early returns still give the connection back. Better still, use `pool.query` for single statements (it borrows and releases for you) and one helper like `withTransaction` for everything else, so request code never calls `connect()` itself.
2. **Set `connectionTimeoutMillis`** (a few seconds), so a full pool gives a fast error you can see, not requests that hang until the load balancer gives up.
3. **Set a `statement_timeout`** on the database role, so one runaway query can't hold a connection for minutes.
4. **Watch the pool**: log `totalCount`, `idleCount` and `waitingCount`, or their equivalent in your library. A `waitingCount` that keeps rising while the database is quiet is the signature of a leak.

## Step 4: your turn
<!-- bite: 16a1a2d5-e2e6-4450-a9c0-0f454bf704dd -->

Mama Put runs 4 app servers and a PostgreSQL with 4 CPU cores and `max_connections` of 100. Midnight jobs, migrations and your own `psql` need about 10 connections. On your own: choose a pool size per server and justify it. Then, with `burst`, measure what a pool of your size does to 40 requests of 50 ms each, and compare with a pool of 25.

<details><summary>What you should see</summary>

A reasonable choice is about 10 per server: 4 × 10 = 40 connections, well under the 90 available. For the database as a whole that's more than the wiki's 4 cores × 2 + 1 = 9, but not every server is busy at once, and 40 leaves room to measure before going higher. With `pg_sleep`, 40 requests of 50 ms take about 200 ms at pool 10 (4 waves) and about 100 ms at 25 (2 waves). But `pg_sleep` doesn't use CPU; with real queries on 4 cores, 25 per server (100 in all) would hit `max_connections` and slow every query down. Measure with your real queries before raising it.

</details>

**Done when** you've chosen a size with a reason and measured both bursts.

## Check your understanding
<!-- bite: c2c07e6e-1e29-4007-9381-99eb87ff3155 -->

Try each one before you open the answer.

1. <!-- q: exact id="d1c6a7f3" answer="300" -->
   A pool has 4 connections. 16 requests arrive at once, each needing a connection for 100 ms. How long (in ms) does the last request wait for a connection?

   <details><summary>Answer</summary>

   300 ms. The requests run in 4 waves of 4; the last wave starts after 3 waves of 100 ms.

   </details>

2. <!-- q: mcq id="5e0b2d84" -->
   An endpoint has `const db = await pool.connect(); if (!user) return res.status(404).end(); …; db.release();`. What happens under traffic with many 404s?

   - [ ] nothing, the pool releases idle clients itself
   - [x] every 404 leaks a connection, until the pool is empty and every request times out or hangs
   - [ ] PostgreSQL closes the connection after the response
   - [ ] the 404s use a separate pool

   <details><summary>Answer</summary>

   The early return skips `release()`, so each 404 keeps a connection checked out forever. Once all are leaked, every request waits for a connection that never comes. Release in `finally`.

   </details>

3. <!-- q: exact id="0f8a4c27" answer="120" -->
   8 app servers each have a pool of 15 connections. How many connections can they open to the database in all?

   <details><summary>Answer</summary>

   120: 8 × 15. That's over PostgreSQL's default `max_connections` of 100, so some would be refused.

   </details>

4. <!-- q: mcq id="9b3e61d0" -->
   The database server has 4 CPU cores and is at 100% CPU. Doubling every app's pool size will most likely:

   - [ ] halve response times
   - [x] not help, and may make each query slower as more of them compete for the same 4 cores
   - [ ] reduce CPU use
   - [ ] fix any N+1 queries

   <details><summary>Answer</summary>

   With the CPU already full, more connections can't do more work at once; they share the same cores and each query takes longer. The queue just moves from the app's pool into the database.

   </details>

5. <!-- q: open id="a47d2e9c" -->
   Your monitoring shows the pool's `waitingCount` climbing steadily over two hours while the database's CPU is nearly idle. What's the most likely cause, and how would you confirm it?

   <details><summary>Answer</summary>

   A connection leak: connections are being checked out and never released, so fewer and fewer are free even though the database has little to do. Confirm by checking `idleCount` (near 0) and `totalCount` (at the pool's max), and in PostgreSQL by looking at `pg_stat_activity` for connections from the app sitting `idle` or `idle in transaction` for a long time. Then find the code path that skips `release()`.

   </details>

## Before moving on
<!-- bite: 1f7d987b-d809-4e7d-8434-ad01a37db0b9 -->

One last thing touches every table in a live app: changing its shape. Adding a column, adding an index, renaming a field, all while orders keep arriving. Done carelessly, one `ALTER TABLE` can line up every request behind it and stop the site. [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]] shows how that happens and how to avoid it.

## Related
<!-- bite: c2c9d3f8-fe87-407d-90e3-c2adbb965d7c -->

- [[databases/35-operating-a-database-1|Operating a database]]: connection limits and monitoring.
- [[backend/05-database-internals/07-transactions-1/index|Transactions 1]]: `withTransaction`, which releases in `finally`.
- [[backend/interview/01-production-debugging|Production debugging]]: pool exhaustion as an interview question.

## About this lesson
<!-- bite: 5a6f5bfd-db89-4070-bff4-fccdf1b1693d -->

- **Level:** intermediate. Backend section 05.
- **Checked:** the lab runs each burst against a throwaway PostgreSQL 18.6 and asserts 20 requests of 100 ms through a warmed pool of 5 taking 400 to 600 ms with the longest wait 290 to 450 ms and exactly 5 requests waiting under 20 ms; through a pool of 20, 100 to 200 ms; 5 leaked clients leaving `{ open: 5, idle: 0, waiting: 0 }` and the next query failing with `timeout exceeded when trying to connect`; and 3 pools of 10 showing 30 client connections against `max_connections` of 100. The pool-sizing rule is PostgreSQL wiki guidance, and "a smaller pool is often faster" is a widely reported result, neither measured here; `pg_sleep` uses no CPU, so the lab can't show contention. Step 4's numbers are worked out, not run.
