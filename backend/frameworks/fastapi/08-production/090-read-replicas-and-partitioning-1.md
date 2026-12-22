---
id: 75b44268-1217-475a-ae49-2d4c8e20f3f6
---

# Read Replicas and Partitioning 1: A Second Database for Reads

**A read replica is a second copy of the database that receives every write from the primary as a stream of changes (the write-ahead log, WAL) and replays them.**

## Before you start
<!-- bite: 9fc8308e-c381-47b8-baed-dbd000c52234 -->

You should have the connection budget from [[backend/frameworks/fastapi/08-production/089-scaling-out-2|Scaling Out 2]], pools from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], and `fresh:`-style thinking from Caching with Redis 2's generations.

After this lesson you will be able to:

1. Stand up a streaming replica (`pg_basebackup`, replication slot, WAL streaming) beside the primary in Compose.
2. Route reads through a `Pools` object — two asyncpg pools behind `pool_for(identity)` — reusing batch 5's auth identity, with a lag gauge and a 5-second fall-back to the primary.
3. Promote the replica by hand, knowing exactly which writes that can lose.

## What a read replica is
<!-- bite: 7434770e-0762-4970-963d-700af6d55128 -->

Scaling Out 2 ended with Postgres as the shared ceiling: every copy, every read, one primary. Some reads are heavy and don't care about being a moment old. So how do we give reads their own database — without ever showing Ada a stale version of her own order? **A read replica takes no writes of its own, so it can serve reads — possibly a moment behind — without touching the primary's capacity.** Reads that must be current, and all writes, still go to the primary.

This is part 1 of 2 on replicas and partitioning. Here: the replica, two pools, routing rules, read-your-own-writes, lag, and promotion. Part 2 partitions the outbox by month.

## Where we stopped
<!-- bite: bad38471-5696-4a7b-bf8b-3e5a937baabd -->

Scaling Out 2's budget: 50 of 97 connections at three copies, ceiling seven copies, and every read — menu browsing, staff reports, kitchen summaries, reconciliation sweeps — competing with order writes for the same primary's CPU and connections. The heavy read-only questions are exactly the ones a replica is for, if only staleness could be made safe.

## Think of it like this
<!-- bite: 71521150-05d7-47d9-90ef-0feb29026232 -->

Mama keeps the order book at the counter (the primary). Kemi in the kitchen keeps a copy of today's pages, updated whenever Mama shouts a change across. Cooks read Kemi's pages — fast, and nobody queues behind the counter. But if Ada asks "did *my* order just go in?", Kemi's page might be one shout behind. So for Ada's own order, the counter checks the book itself, for a few seconds after she wrote in it.

**Where the picture stops working.** Kemi hears shouts in order and instantly. Our replica replays a log with variable delay — usually milliseconds, sometimes seconds under load — and can fall arbitrarily behind if it stalls. Hence the lag gauge and the fall-back rules, which a human Kemi doesn't need.

## Terms used in this lesson
<!-- bite: a5f5cec7-4afa-4029-89fb-9db94b557572 -->

1. **Primary**: This is the database that takes every write; sources, queues and job claims run here.
2. **Replica**: This is the standby replaying the primary's WAL; read-only, possibly a moment behind.
3. **WAL streaming**: This is the primary sending its write-ahead log to the replica continuously over a replication connection.
4. **Replication slot**: This is the primary's promise to keep WAL until a named replica has received it — so a briefly-down replica catches up instead of needing a fresh copy.
5. **Lag**: This is how far behind the replica is, in seconds of primary time it hasn't replayed yet.
6. **Read-your-own-writes**: This is the rule that after you write, your reads see it — enforced here by routing fresh writers to the primary for a few seconds.

## Step 1: a replication user on the primary
<!-- bite: 2cd31c00-5572-428c-9020-29fe7db2bef7 -->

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

## Step 2: the replica in Compose — pg_basebackup bootstrap
<!-- bite: d87ec3c9-9434-4e61-bcb1-c66bd6b76582 -->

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

## Step 3: two pools behind a `Pools` object
<!-- bite: c07e21b4-0826-4f5c-aef9-2700b7d58b81 -->

The API makes two pools: `write_pool` from `DATABASE_URL`, and `read_pool` from `DATABASE_READ_URL` (the replica, as the same `mama_put_app` user — it was copied with everything else). The replica has its **own** 100 connections, so its pools are counted in **its** budget, not the primary's (Scaling Out 2's arithmetic, applied per server).

Repositories stay as they are: they take a pool/connection and don't care which. What changes is who passes which. One `Pools` object owns both and the routing decision, reusing batch 5's identity (the `Depends` chain's `AuthUser`, threaded exactly as services already receive the actor):

```python
class Pools:
    def __init__(self, write_pool, read_pool, cache_redis):
        self.write_pool = write_pool
        self.read_pool = read_pool
        self._cache = cache_redis
        self.replica_usable = True
        self.lag_seconds = 0.0

    async def pool_for(self, identity: AuthUser | None, *, primary_only: bool = False):
        if primary_only or not self.replica_usable or identity is None:
            return self.write_pool
        try:
            fresh = await self._cache.exists(f"fresh:{identity.id}")
        except redis.RedisError:
            return self.write_pool          # cache down: slower, never wrong (Step 5's rule)
        return self.write_pool if fresh else self.read_pool
```

and a route uses it for its reads:

```python
@app.get("/orders", response_model=Envelope[...])
async def list_mine(user: AuthUser = Depends(require_user)):
    pool = await pools.pool_for(user)
    page = await orders_service.list_mine(pool, user, cursor_from(request))
    ...
```

Everything inside a transaction, and every write, uses `write_pool` as before. A transaction can't be split across two servers.

## Seeing where a read goes
<!-- bite: f0cddda7-14db-4823-9651-cfa425d60943 -->

Writes and fresh reads to the primary; everything else follows the lag gauge.

![Where a read goes: writes and the routes marked primary-only always go to the primary; a customer who wrote in the last 5 s (fresh:<user> key in Redis) reads from the primary; replica lag of 5 s or more, or a failed probe, sends everything to the primary; otherwise the replica answers. The routing model asserts: no write 0.3 s lag -> replica; wrote 0.1 s ago -> primary; wrote 6 s ago -> replica; lag 7 s -> primary; primary-only route -> primary](../../../images/fa-replica-route.svg)

## Step 4: which reads may be a moment old
<!-- bite: 322371c0-2ed5-4855-9c74-edc459bb15c2 -->

The rule: send a read to the replica only if **nobody acts on it straight away**. The list, written in `DECISIONS.md`:

| Read | Pool | Why |
| --- | --- | --- |
| The menu, search, a dish | replica | Already cached for 10 s (Caching 1); a moment more changes nothing |
| "My orders", order history | replica, unless fresh | Fine, except right after ordering: Step 5 |
| Staff reports, kitchen summary, reconciliation reads | replica | Read-only and often heavy: the reason replicas exist |
| The token version on a Redis miss | **primary** | A logout must end the session at once (Breaking It 1) |
| Idempotency keys, payment state, the 30-plate check | **primary** | Each is read in order to decide a write |
| Anything inside a transaction | **primary** | One transaction, one server |

The second group is marked in the code with `pool_for(..., primary_only=True)`, so the reason is visible where the read happens.

## Step 5: reading your own writes — the fresh key
<!-- bite: 10c60c75-8c41-43ab-b17b-938e9777fd40 -->

Ada places an order, and her app at once reloads "My orders". If that read goes to a replica that's 300 ms behind, her new order isn't there, and she taps "Place order" again.

The fix is one middleware, after the auth peek (batch 6's stack): any successful non-GET by a logged-in user sets `fresh:<userId>` in the **cache Redis** for 5 seconds (`SET ... EX 5` via redis-py). Any successful change by a customer sends **their** reads to the primary for 5 seconds. Everyone else still reads from the replica. It's stored in Redis, so all three API copies see it; if that Redis is down, `pool_for` treats the check as failed and uses the primary, which is slower but never wrong.

(The 5-second value is the same number as the lag limit below, deliberately: if the replica is ever allowed to serve, it is by construction less than 5 seconds behind, so a writer's 5-second window always covers the gap. The diagram runner asserts `LAG_LIMIT_S <= FRESH_S` — the invariant that makes the two numbers one design, not two coincidences.)

## Step 6: when the replica falls behind
<!-- bite: f51e517e-4ad9-4252-95e7-d04cd648c97b -->

Five seconds only works if the replica is less than 5 seconds behind. So each API copy checks every 2 seconds, on the replica, with one short asyncpg query:

```sql
SELECT CASE WHEN pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() THEN 0
            ELSE EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp()) END AS lag_seconds;
```

(When the replica has replayed everything it received, it's caught up: lag 0, even if nothing has been written for an hour.) The answer goes into a gauge, `db_replica_lag_seconds`, and sets `pools.replica_usable`: lag of **5 seconds or more**, or a failed check, and every read goes to the primary until it recovers. Prometheus alerts when the lag stays over 5 seconds for 5 minutes.

What makes a replica fall behind? A huge batch on the primary (a restock of every dish, a reconciliation run), or a long query **on the replica** that's reading rows a change wants to remove. Postgres waits up to `max_standby_streaming_delay` (30 s by default) for that query, then cancels it with "canceling statement due to conflict with recovery". Staff reports that run long will meet that error; the fix is to make them shorter (Indexes 1–2's indexes), not to make the replica wait forever.

## Step 7: if the primary dies
<!-- bite: 53b8e10b-3026-40d9-9881-0468bc7ea245 -->

The replica can't take writes, so customers can browse but not order. To recover:

1. **Make sure the old primary is really gone**, and stays gone. Two primaries accepting writes ("split brain") is far worse than a few minutes of downtime.
2. **Promote the replica**: `SELECT pg_promote();` on it. It stops replaying and starts accepting writes.
3. **Point `DATABASE_URL` at it** and run `ops/roll.sh api-1 api-2 api-3` (Scaling Out 1), and restart the worker and notifications.
4. **Build a new replica** from it with `pg_basebackup`, as in Step 2. The old primary never rejoins as it was.

Writes from the last moment before the crash that hadn't reached the replica are lost: that's the price of asynchronous replication. Postgres can make commits wait for the replica (`synchronous_standby_names`), which loses nothing, but every write then waits for two servers, and **stops** if the replica is down. Mama Put stays asynchronous, writes this procedure in `RUNBOOK.md`, and practises it once on staging. Managed Postgres services and tools like Patroni do these steps automatically; that's much of what you pay them for.

## The Python in this lesson
<!-- bite: a738681a-8c15-47c8-a5b1-f0c5e1d6a4f0 -->

1. **Two `asyncpg.create_pool` objects, one `Pools`**: write and read pools are just pools; *routing* is the new code. Repositories never learn which server they talked to.
2. **`pool_for(identity, primary_only=...)`**: batch 5's `AuthUser` is the routing key — the fresh check is `exists(f"fresh:{identity.id}")` on the cache Redis, one round trip, fail-to-primary on error.
3. **Lag probe as one `fetchval`**: `pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn()` means caught-up (lag 0 even when idle); otherwise epoch seconds since the last replayed transaction. Cheap enough every 2 s per copy.
4. **`replica_usable` as a plain bool on the loop**: flipped by the probe task between awaits — the same one-loop mutation rule as the breaker and gateway counters. Tasks that read it read a consistent value.
5. **Promotion is SQL + config, not code**: `pg_promote()` plus repointing `DATABASE_URL` and rolling — a runbook procedure, practised, not a code path that happens by itself.

## Your project so far
<!-- bite: 3cb7b732-6830-4382-8194-5a5c2dd8a77d -->

```text
mama-put/
├── compose.yaml                ← gains postgres-replica (pg_basebackup bootstrap, slot replica_1)
├── ops/postgres-init/
│   └── 02-replication.sh       ← NEW: replicator role (WAL streaming only)
└── api/app/
    ├── db/pools.py             ← NEW: Pools (write/read), pool_for(identity) with fresh-key rule
    ├── db/lagprobe.py          ← NEW: 2 s lag probe -> gauge + replica_usable
    └── (routes unchanged except pool_for call sites; primary-only reads marked)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 763d4921-1827-4e37-9901-5e5648210b20 -->

1. **Reads that decide writes, on the replica.** Token version, idempotency, payment state, the plate check: primary, always. A moment-old answer to "may I proceed?" is a wrong answer.
2. **No fresh window.** Ada orders, reloads, sees nothing, orders again. Five seconds of primary reads after her write, keyed by user in shared Redis.
3. **Trusting the replica blindly.** Lag ≥ 5 s or a failed probe must route everything primary, automatically, with an alert — degraded reads beat wrong reads.
4. **A slot with no size limit.** A dead replica fills the primary's disk with retained WAL until writes stop. `max_slot_wal_keep_size`, always.
5. **Promoting without certainty.** Split-brain (two primaries) is worse than downtime. Confirm the old primary is gone and stays gone first.

## Check your understanding
<!-- bite: c1317a67-1434-4624-9f6f-936b9645c69a -->

Try each one before you open the answer.

1. <!-- q: exact id="aca781e0" answer="primary" -->
   Ada wrote an order 0.1 s ago; replica lag is 0.3 s. Her "My orders" reload goes to which pool?

   <details><summary>Answer</summary>

   The **primary**: the `fresh:<ada>` key (set by her write, 5 s TTL) routes her reads there until it expires — read-your-own-writes by construction, not by hope about lag.

   </details>

2. <!-- q: open id="c331d3f5" -->
   The lag probe returns 7 s. What changes immediately, and what does the alert rule wait for?

   <details><summary>Answer</summary>

   Immediately: `replica_usable` flips false, so *every* read goes to the primary (slower, never wrong) and the gauge shows 7. The alert waits for lag >5 s sustained 5 minutes — a brief spike is the probe doing its job, not a page.

   </details>

3. <!-- q: mcq id="693fb9f1" -->
   Why must the token-version check (Redis miss → database) be primary-only?

   - [x] A logout must end the session at once; a replica a moment behind would keep accepting the old `tv`
   - [ ] The replica can't read the users table
   - [ ] Token checks need transactions
   - [ ] Redis misses only happen on the primary

   <details><summary>Answer</summary>

   Correctness of revocation: Breaking It 1's `tv` bump in Postgres must be visible to the very next check. Any staleness window re-opens the 15-minute copied-token hole the version exists to close.

   </details>

4. <!-- q: exact id="bcd8fa9c" answer="10" -->
   The primary's `max_slot_wal_keep_size` is set to how many GB in this lesson, and what does exceeding it cost the replica?

   <details><summary>Answer</summary>

   10 GB. Past it, the slot is dropped and the replica needs a fresh `pg_basebackup` — but the primary keeps accepting writes instead of filling its disk with retained WAL for a dead replica.

   </details>

5. <!-- q: open id="113239a1" -->
   The primary dies. Walk the promotion, naming the one irreversible mistake to avoid.

   <details><summary>Answer</summary>

   Confirm the old primary is really gone and stays gone (never let it rejoin as a primary — split-brain), `SELECT pg_promote()` on the replica, repoint `DATABASE_URL`, roll the copies, then base-backup a new replica from the promoted one. Writes not yet replayed are lost; that's asynchronous replication's stated price.

   </details>

## Practice
<!-- bite: cad1cdde-6995-4bd9-bb21-83895aa46abd -->

1. Add the replicator role, the replica service, the `Pools` routing with the fresh-key middleware, and the lag probe + gauge.
2. Lag drill: run a heavy write batch against the primary while reading the menu, and watch `replica_usable` flip and recover.
3. Promotion drill on staging: kill the primary container, promote, roll, and verify the runbook end to end.

**Done when** menu reads serve from the replica (visible in `pg_stat_activity` per server) while Ada's post-order reload hits the primary within 5 s; lag ≥5 s routes everything primary with the alert after 5 minutes; a long replica report gets cancelled by recovery conflict rather than blocking replay indefinitely; and the promotion drill completes with only the expected trailing writes lost.

## Before moving on
<!-- bite: d97dbf57-ae52-4d9d-81a6-a48d91490c81 -->

Reads now have their own database: streaming, lag-gauged, routable per identity, with promotion a practised runbook instead of a hope.

One table still grows without bound on the primary: the outbox. A few hundred thousand rows is nothing today — and the thing that makes it "nothing" is keeping old months out of the way. Part 2 does that with partitioning, using the machinery the job queue already taught.

**Next:** [[backend/frameworks/fastapi/08-production/091-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2: One Table a Month]]. A partitioned outbox, months moved by detaching them, and when not to partition.

## Related
<!-- bite: 13000724-c6af-4c4e-9630-b44d06e09526 -->

- [[backend/frameworks/fastapi/08-production/089-scaling-out-2|Previous: Scaling Out 2]]
- [[backend/frameworks/fastapi/04-who-can-do-what/027-authentication-3|Authentication 3]] — the identity `pool_for` routes on
- [[backend/frameworks/fastapi/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] — the users and grants the replicator joins

## About this lesson
<!-- bite: d92e970a-81ee-4c45-b2b5-0160a14c97fe -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/090-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1]] in FastAPI/asyncpg idiom, and not run. Adaptations pinned: replica bootstrap is `pg_basebackup -R -X stream -C -S replica_1` in the Compose command (slot-bounded by `max_slot_wal_keep_size=10GB` so a dead replica can never fill the primary's disk); routing lives in one `Pools` object over two asyncpg pools, keyed on batch 5's `AuthUser` identity with the `fresh:<userId>` 5-second Redis rule (fail-to-primary on cache errors) and primary-only marking for decision reads (token version, idempotency, payment state, plate check, transactional reads); lag is probed every 2 s by the `pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn()` query into a gauge + `replica_usable` flag (≥5 s routes everything primary, the `LAG_LIMIT_S <= FRESH_S` invariant asserted from the shared model), with promotion as a practised runbook (`pg_promote()`, repoint, roll, re-base-backup). Live-check risks: `pg_basebackup` flags against the pinned Postgres image, slot behaviour across primary restarts, asyncpg pool behaviour against a standby that rejects writes, and probe-query cost under load.
- **Level:** Advanced. Lesson 90, part 1 of 2 on read replicas and partitioning, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the streaming replica (replicator role, pg_basebackup bootstrap, slot-bounded WAL), two asyncpg pools behind one routing object, which reads may be a moment old, read-your-own-writes via a fresh key, lag gauging with automatic fall-back, and promoting the replica by runbook.
