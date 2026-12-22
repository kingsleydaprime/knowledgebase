---
id: f5c9b6c9-1b48-4f05-b0c4-9a6846a9fc03
---

# Read Replicas and Partitioning 1: A Second Database for Reads

**A read replica is a second database server that receives every change the primary makes and replays it, so it holds the same data a moment later.**

## Before you start
<!-- bite: 27b1259e-0a5e-4292-b686-ccceed716ff2 -->

You should have three API copies from [[backend/frameworks/express/08-production/089-scaling-out-2|Scaling Out 2]], the Compose file from [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], the database users from [[backend/frameworks/express/08-production/086-production-config-and-docker-2|Production Config and Docker 2]], and the token version from [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-1|Breaking It on Purpose 1]].

The ideas are taught in the core's [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] and [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run a Postgres replica that streams every change from the primary.
2. Give the API two pools and decide, per read, which one answers.
3. Make sure a customer always sees what they just did ("read your own writes").
4. Watch the replica's lag, stop using it when it falls behind, and know what to do if the primary dies.

## What a read replica is
<!-- bite: 1827ebfd-18d6-4386-9981-94a03319eafb -->

The three-copy breakpoint test came back: Postgres broke first. Most of what it was doing was reading: the menu, "My orders", the kitchen summary, staff reports. Writes were a small share. If a second Postgres could answer the reads, the first would only have to write. But the second one is always a moment behind. Which reads can live with that, and which customer must never notice? **A read replica can answer reads but never accepts writes, which takes read work off the primary.**

"A moment later" is the catch. Postgres's streaming replication is **asynchronous** by default: the primary says "committed" without waiting for the replica. Usually the replica is milliseconds behind; under a big batch, or a long query on the replica, it can be seconds. Every read sent there must be one that's fine being that old.

## Where we stopped
<!-- bite: 5d97944f-324d-49cf-9dc4-ec4e5bd21626 -->

Every API copy, the worker and the reports talk to one Postgres. After this lesson:

![A read replica: the primary takes every write and streams its write-ahead log to the replica, which replays it and answers reads; the replica was started from a pg_basebackup copy and connects as the replicator user; the API has two pools, one for each](../../../images/ex-replica-setup.svg)

## Think of it like this
<!-- bite: 63bdb67b-737d-44f8-9a5e-c2ed998a6aa8 -->

Mama keeps the order book at the counter. Her nephew copies each new line into a second book at the back, where staff look things up so they don't crowd the counter. Usually he's a line or two behind. A staff member checking last week's sales doesn't care. A customer who just paid and asks "did you get my order?" must be answered from the counter's book.

**Where the picture stops working.** The nephew copies line by line. Postgres copies its **write-ahead log**, the exact record of every change to every page, so the replica isn't similar to the primary; it's byte-for-byte the same, just a little later.

## Terms used in this lesson
<!-- bite: 724f0ac3-ebc2-4269-9e3f-87c252b39300 -->

1. **Primary**: This is the one Postgres server that accepts writes.
2. **Replica (or standby)**: This is a server that replays the primary's changes and answers reads only.
3. **WAL (write-ahead log)**: This is Postgres's record of every change, written before the change itself. Replication sends it to the replica.
4. **Replication lag**: This is how far behind the primary the replica is, in time or in bytes of WAL.
5. **Read your own writes**: This is the promise that once you've changed something, your next read shows the change, even if other people's reads are a little behind.
6. **Promote**: This is turning a replica into a primary, when the old primary is gone.

## Step 1: a replication user on the primary
<!-- bite: 78cc03cc-fd44-494f-9d45-5944a5e04279 -->

The replica connects to the primary as a user that may only replicate. `ops/postgres-init/02-replication.sh` (it runs on a fresh primary; on the existing one, run the same commands once by hand as `postgres`):

```bash
#!/bin/bash
set -euo pipefail
psql -v ON_ERROR_STOP=1 -U postgres -c \
  "CREATE ROLE replicator WITH REPLICATION LOGIN PASSWORD '${REPLICATOR_PASSWORD}';"
echo "host replication replicator all scram-sha-256" >> "$PGDATA/pg_hba.conf"
```

`replicator` can't read a single table through SQL; it can only stream the WAL. Same rule as Production Config and Docker 2: each user gets exactly the power its job needs.

The primary also gets one setting, in its Compose `command`: `postgres -c max_slot_wal_keep_size=10GB`. Step 2 explains why.

## Step 2: the replica in Compose
<!-- bite: a48fbd52-9b29-4a3e-be7e-0f63761b70af -->

```yaml
  postgres-replica:
    image: postgres:17
    user: postgres
    environment:
      PGPASSWORD: ${REPLICATOR_PASSWORD:?}
    command: >
      bash -c "if [ ! -s /var/lib/postgresql/data/PG_VERSION ]; then
                 pg_basebackup -h postgres -U replicator -D /var/lib/postgresql/data -R -X stream -C -S replica_1;
                 chmod 0700 /var/lib/postgresql/data;
               fi;
               exec postgres"
    volumes: [pgreplica:/var/lib/postgresql/data]
    depends_on:
      postgres: { condition: service_healthy }
    healthcheck:
      test: ["CMD-SHELL", "pg_isready"]
      interval: 5s
```

On its first start the data folder is empty, so it runs **`pg_basebackup`**: a full copy of the primary, taken while the primary keeps working. Its flags:

1. **`-R`** writes the settings that make this server a standby: where the primary is, and a `standby.signal` file.
2. **`-X stream`** also copies the WAL written during the copy, so nothing falls in the gap.
3. **`-C -S replica_1`** creates a **replication slot**: the primary keeps WAL until `replica_1` has received it, so a replica that's down for a minute catches up instead of needing a new copy.

The slot is why `max_slot_wal_keep_size` matters. A replica that's gone for good would make the primary keep WAL forever, until its disk fills and **writes stop**. With the limit, after 10 GB the slot is given up: the replica needs a fresh `pg_basebackup`, but the primary keeps working.

Check it's streaming, on the primary:

```sql
SELECT application_name, state, replay_lag FROM pg_stat_replication;
--  application_name | state     | replay_lag
--  replica_1        | streaming | 00:00:00.000412
```

## Step 3: two pools
<!-- bite: 15e92bd0-3e01-42b7-b8b7-9280fa50a2c6 -->

`api/src/db/pools.ts` makes two pools: `writePool` from `DATABASE_URL`, and `readPool` from `DATABASE_READ_URL`, the replica, as the same `mama_put_app` user (it was copied with everything else). The replica has its own 100 connections, so its pools are counted in **its** budget, not the primary's.

Repositories stay as they are: they take a `Queryable` (Data with PostgreSQL 2), which either pool is. What changes is who passes which. Routes ask one function:

```ts
// api/src/db/choose.ts
export async function poolFor(req: Request, opts: { primaryOnly?: boolean } = {}): Promise<pg.Pool> {
  if (opts.primaryOnly || !replica.usable) return writePool;
  if (req.user && (await cache.exists(`fresh:${req.user.id}`))) return writePool;   // they wrote in the last 5 s
  return readPool;
}
```

and a route uses it for its reads:

```ts
router.get("/", requireUser, async (req, res) => {
  const page = await ordersService.listForCustomer(await poolFor(req), req.user!.id, cursorFrom(req));
  res.json(presentPage(page));
});
```

Everything inside a transaction, and every write, uses `writePool` as before. A transaction can't be split across two servers.

## Step 4: which reads may be a moment old
<!-- bite: 19e18e6b-9e71-44a4-987a-39fcfc886401 -->

The rule: send a read to the replica only if **nobody acts on it straight away**. The list, written in `DECISIONS.md`:

| Read | Pool | Why |
| --- | --- | --- |
| The menu, search, a dish | replica | Already cached for 10 s (Caching with Redis 1); a moment more changes nothing |
| "My orders", order history | replica, unless fresh | Fine, except right after ordering: step 5 |
| Staff reports, kitchen summary, reconciliation reads | replica | Read-only and often heavy: the reason replicas exist |
| The token version on a Redis miss | **primary** | A logout must end the session at once (Breaking It 1) |
| Idempotency keys, payment state, the 30-plate check | **primary** | Each is read in order to decide a write |
| Anything inside a transaction | **primary** | One transaction, one server |

The second group is marked in the code with `poolFor(req, { primaryOnly: true })`, so the reason is visible where the read happens.

## Step 5: reading your own writes
<!-- bite: f25322c3-cc55-408e-950a-c33403e5c3f1 -->

Ada places an order, and her app at once reloads "My orders". If that read goes to a replica that's 300 ms behind, her new order isn't there, and she taps "Place order" again.

![Ada places an order at 12:00:00.000; the replica is 300 ms behind and has it at 12:00:00.300; her app reloads her orders at 12:00:00.100; from the replica the new order is missing; with the 5-second rule her read goes to the primary and the order is there](../../../images/ex-read-your-writes.svg)

The fix is one middleware, after `authenticate`:

```ts
export function markFresh(req: Request, res: Response, next: NextFunction) {
  if (req.method !== "GET" && req.user) {
    res.on("finish", () => {
      if (res.statusCode < 400) void cache.set(`fresh:${req.user!.id}`, "1", "PX", 5_000);
    });
  }
  next();
}
```

Any successful change by a customer sends **their** reads to the primary for 5 seconds. Everyone else still reads from the replica. It's stored in the cache Redis, so all three API copies see it; if that Redis is down, `poolFor` treats the check as failed and uses the primary, which is slower but never wrong.

## Step 6: when the replica falls behind
<!-- bite: 31701677-637c-4146-95dc-69e5683e472f -->

Five seconds only works if the replica is less than 5 seconds behind. So each API copy checks every 2 seconds, on the replica:

```sql
SELECT CASE WHEN pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() THEN 0
            ELSE EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp()) END AS lag_seconds;
```

(When the replica has replayed everything it received, it's caught up: lag 0, even if nothing has been written for an hour.) The answer goes into a gauge, `db_replica_lag_seconds`, and sets `replica.usable`: lag of **5 seconds or more**, or a failed check, and every read goes to the primary until it recovers. Prometheus alerts when the lag stays over 5 seconds for 5 minutes.

![Where a read goes: writes and the routes marked primary-only always go to the primary; a customer who wrote in the last 5 s reads from the primary; otherwise the replica answers, unless it is 5 s or more behind](../../../images/ex-replica-route.svg)

What makes a replica fall behind? A huge batch on the primary (a restock of every dish, a reconciliation run), or a long query **on the replica** that's reading rows a change wants to remove. Postgres waits up to `max_standby_streaming_delay` (30 s by default) for that query, then cancels it with "canceling statement due to conflict with recovery". Staff reports that run long will meet that error; the fix is to make them shorter (Indexes and Query Plans 1 and 2's indexes), not to make the replica wait forever.

## Step 7: if the primary dies
<!-- bite: 0d95a7e9-6ea8-4641-8e09-aba74dab1689 -->

The replica can't take writes, so customers can browse but not order. To recover:

1. **Make sure the old primary is really gone**, and stays gone. Two primaries accepting writes ("split brain") is far worse than a few minutes of downtime.
2. **Promote the replica**: `SELECT pg_promote();` on it. It stops replaying and starts accepting writes.
3. **Point `DATABASE_URL` at it** and run `ops/roll.sh api-1 api-2 api-3` (Scaling Out 1), and restart the worker and notifications.
4. **Build a new replica** from it with `pg_basebackup`, as in step 2. The old primary never rejoins as it was.

Writes from the last moment before the crash that hadn't reached the replica are lost: that's the price of asynchronous replication. Postgres can make commits wait for the replica (`synchronous_standby_names`), which loses nothing, but every write then waits for two servers, and **stops** if the replica is down. Mama Put stays asynchronous, writes this procedure in `RUNBOOK.md`, and practises it once on staging. Managed Postgres services and tools like Patroni do these steps automatically; that's much of what you pay them for.

## The TypeScript in this lesson
<!-- bite: adafe942-ac02-4b71-b1e7-7ebef332c7cf -->

1. **`opts: { primaryOnly?: boolean } = {}`**: an options object that may be left out entirely; the `?` after `primaryOnly` and the default `{}` mean `opts.primaryOnly` is just `undefined` when nobody passes it.
2. **`res.on("finish", ...)`**: runs after the answer has been sent, when `res.statusCode` is final.
3. **`void cache.set(...)`**: starts the promise without waiting for it, and says so on purpose; the customer's answer has already gone.

## Your project so far
<!-- bite: 60e57088-8551-451d-a796-90728457d312 -->

```text
mama-put/
├── compose.yaml                         ← + postgres-replica (pgreplica volume); primary gets max_slot_wal_keep_size
├── .env.example                         ← REPLICATOR_PASSWORD, DATABASE_READ_URL
├── ops/postgres-init/02-replication.sh  ← NEW: the replicator role and its pg_hba line
├── RUNBOOK.md                           ← NEW: promoting the replica
├── DECISIONS.md                         ← which reads go where
└── api/src/
    ├── db/pools.ts                      ← NEW: writePool and readPool
    ├── db/choose.ts                     ← NEW: poolFor; the lag check every 2 s; db_replica_lag_seconds
    ├── http/fresh.ts                    ← NEW: markFresh, 5 s per customer
    └── orders/ · menu/ · reports/       ← reads take poolFor(req); deciding reads say primaryOnly
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 97fb7a07-6e98-403e-b031-6fb06b45811a -->

1. **Sending every read to the replica.** A read that decides a write (a payment's state, a limit) must see the latest data.
2. **Forgetting the customer who just wrote.** Their next read must come from the primary, for a short window.
3. **Trusting a replica that's fallen behind.** Measure the lag, and stop using it past your window.
4. **A replication slot with no limit.** A dead replica fills the primary's disk and stops every write.
5. **Promoting without fencing the old primary.** Make sure it can't come back as a second primary.

## Check your understanding
<!-- bite: 8e8512aa-306a-4897-a4a3-bde5b479dd1a -->

Try each one before you open the answer.

1. <!-- q: mcq id="2d3e40a0" -->
   Mama Put's rules: a customer who wrote in the last 5 s reads from the primary, and the replica is used only while it is less than 5 s behind. Tunde places an order at 13:00:00 and reloads his orders at 13:00:03. The replica is 0.4 s behind. Where does his read go?

   - [x] The primary, because he wrote 3 s ago
   - [ ] The replica, because it is only 0.4 s behind
   - [ ] The replica, because "My orders" is a replica route
   - [ ] Either, chosen at random

   <details><summary>Answer</summary>

   The primary. His `fresh:` key lives for 5 seconds after his order, and 3 seconds have passed. The replica's small lag doesn't matter: the fresh rule is checked first.

   </details>

2. <!-- q: mcq id="36d2dabb" -->
   Which of these reads must always go to the primary?

   - [x] Checking a payment's state before marking an order paid
   - [ ] Showing the menu
   - [ ] A staff report of last week's sales
   - [ ] A dish's details page

   <details><summary>Answer</summary>

   The payment check. It's read in order to decide a write, so an old copy could mark an order paid twice or not at all. The menu, a week-old report and a dish page are fine a moment old.

   </details>

3. <!-- q: open id="8d1b50bd" -->
   The replica's server was deleted by mistake last week, and its replication slot is still on the primary. What happens to the primary over the following days, with and without `max_slot_wal_keep_size=10GB`?

   <details><summary>Answer</summary>

   The slot tells the primary to keep WAL until `replica_1` has received it, which never happens. Without the limit, WAL piles up until the disk is full, and then the primary can't write: every order fails. With the limit, once 10 GB is kept the slot is given up and the WAL is removed as normal; the only cost is that a future replica needs a fresh `pg_basebackup`.

   </details>

4. <!-- q: exact id="8ce3e1f8" answer="0" -->
   On the replica, `pg_last_wal_receive_lsn()` equals `pg_last_wal_replay_lsn()`, and the last transaction it replayed was 40 minutes ago, because nobody has ordered since. What lag in seconds does Mama Put's check report?

   <details><summary>Answer</summary>

   0. The replica has replayed everything it received, so it's caught up. Without that first test, the check would say 2,400 seconds and stop using a replica that's perfectly up to date, just because the shop is quiet.

   </details>

5. <!-- q: open id="fc9cec8d" -->
   The primary has died. Why must you make sure it stays off before running `pg_promote()` on the replica?

   <details><summary>Answer</summary>

   If the old primary comes back while the replica has been promoted, there are two primaries accepting writes. Orders and payments then go to whichever one each copy reaches, and the two databases disagree in ways that can't be merged automatically ("split brain"). A few minutes of downtime is much cheaper than that.

   </details>

## Practice
<!-- bite: 05c1ea5f-960a-4ff6-ada1-4c537dc1d09f -->

1. Add the `replicator` role and `postgres-replica`, and check `pg_stat_replication` shows `streaming`.
2. Add the two pools, `poolFor`, the table in `DECISIONS.md`, and `primaryOnly` on the deciding reads.
3. Add `markFresh` and the lag check, with its gauge and alert.
4. Write `RUNBOOK.md` and practise it: stop the primary, promote the replica, point the API at it, then build a new replica.

**Done when** `SELECT pg_is_in_recovery()` is `true` on the replica and writes to it fail; under k6's lunch rush most reads show on the replica in `pg_stat_statements`; an order followed at once by "My orders" always shows the new order; pausing replay with `SELECT pg_wal_replay_pause()` on the replica moves all reads to the primary within about 7 seconds (5 s of lag plus one 2-second check); and you've promoted a replica once, following only `RUNBOOK.md`.

## Before moving on
<!-- bite: 1e8af30e-2dfd-42c0-be57-78bff20658b0 -->

Reads now have a second home: a replica that streams every change, rules for which reads may use it, a 5-second promise to anyone who just wrote, and a lag check that stops using it when it can't keep up. You also know, in writing, what to do on the day the primary dies.

Some tables grow forever, though, and a replica copies them too. The outbox gains a few hundred thousand events every quarter, and CQRS 2's monthly job moves the old ones by copying them row by row into `event_archive` and deleting them. What if a whole month could move at once, without copying anything?

**Next:** [[backend/frameworks/express/08-production/091-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2: One Table a Month]]. A partitioned outbox, months moved by detaching them, and the rules partitioning brings with it.

## Related
<!-- bite: 5c1744a6-8953-40bd-82a7-6d275d48a70e -->

- [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] in the core: a second database that copies the first
- [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]] in the core: routing reads, and when the primary dies
- [[backend/frameworks/express/08-production/089-scaling-out-2|Previous: Scaling Out 2]]

## About this lesson
<!-- bite: e7ab65da-cc64-4418-872f-f0cd1ad1348f -->

**Level:** Advanced. Lesson 90, part 1 of 2 on read replicas and partitioning, in [[backend/frameworks/express/index|Express]]. Covers asynchronous streaming replication, a `replicator` role with only replication rights, a Compose replica made by `pg_basebackup -R -X stream -C -S`, replication slots and `max_slot_wal_keep_size`, two pools and `poolFor`, which reads may be a moment old (and which decide writes), read-your-own-writes with a 5-second `fresh:` key in Redis, a lag check that treats a caught-up idle replica as 0 and stops using it at 5 s, query cancellation on the replica, and promoting the replica by hand with fencing, synchronous replication as the trade-off. Added on 2026-12-10 as one of the missing Mama Put steps. Not run yet (see the subject's live-run list).
