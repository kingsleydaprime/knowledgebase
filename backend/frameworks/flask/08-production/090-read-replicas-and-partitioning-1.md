---
id: 1a99db78-974d-4b4d-b21a-81e18f6453a7
---

# Read Replicas and Partitioning 1: A Second Database for Reads

**A read replica is a second copy of the database that receives every write from the primary as a stream of changes (the write-ahead log, WAL) and replays them.**

## Before you start
<!-- bite: 7b8a5a79-0829-49ba-b8ac-8e50339d1ab0 -->

You should have the connection budget from [[backend/frameworks/flask/08-production/089-scaling-out-2|Scaling Out 2]], pools from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], the current user on `g` from [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3]], and `fresh:`-style thinking from Caching with Redis 2's generations.

After this lesson you will be able to:

1. Stand up a streaming replica (`pg_basebackup`, replication slot, WAL streaming) beside the primary in Compose.
2. Route reads through a sync `Pools` object — two psycopg pools behind `pool_for(actor)` — reusing the `g.current_user` identity, with a lag gauge and a 5-second fall-back to the primary.
3. Promote the replica by hand, knowing exactly which writes that can lose.

## What a read replica is
<!-- bite: 4e676469-7683-473c-ab61-fcce7fb1e298 -->

Scaling Out 2 ended with Postgres as the shared ceiling: seven copies at most, every read and every write on one primary. Some reads are heavy and don't care about being a moment old. So how do we give reads their own database — without ever showing Ada a stale version of her own order? **A read replica takes no writes of its own, so it can serve reads — possibly a moment behind — without touching the primary's capacity.** Reads that must be current, and all writes, still go to the primary.

This is part 1 of 2 on replicas and partitioning. Here: the replica, two pools, routing rules, read-your-own-writes, lag, and promotion. Part 2 partitions the outbox by month.

## Where we stopped
<!-- bite: af33bab9-bea3-4782-ac65-d3cd6c8929bc -->

Scaling Out 2's budget: 47 of 97 connections at three copies, ceiling seven copies, and every read — menu browsing, staff reports, kitchen summaries, reconciliation sweeps — competing with order writes for the same primary's CPU and connections. The heavy read-only questions are exactly the ones a replica is for, if only staleness could be made safe.

## Think of it like this
<!-- bite: 2e0c749a-509a-4529-80a5-ee3b4c7683aa -->

Mama keeps the order book at the counter (the primary). Kemi in the kitchen keeps a copy of today's pages, updated whenever Mama shouts a change across. Cooks read Kemi's pages — fast, and nobody queues behind the counter. But if Ada asks "did *my* order just go in?", Kemi's page might be one shout behind. So for Ada's own order, the counter checks the book itself, for a few seconds after she wrote in it.

**Where the picture stops working.** Kemi hears shouts in order and instantly. Our replica replays a log with variable delay — usually milliseconds, sometimes seconds under load — and can fall arbitrarily behind if it stalls. Hence the lag gauge and the fall-back rules, which a human Kemi doesn't need.

## Terms used in this lesson
<!-- bite: 86484e78-bc0b-4235-9592-76f3f463f48e -->

1. **Primary**: This is the database that takes every write; sources, queues and job claims run here.
2. **Replica**: This is the standby replaying the primary's WAL; read-only, possibly a moment behind.
3. **WAL streaming**: This is the primary sending its write-ahead log to the replica continuously over a replication connection.
4. **Replication slot**: This is the primary's promise to keep WAL until a named replica has received it — so a briefly-down replica catches up instead of needing a fresh copy.
5. **Lag**: This is how far behind the replica is, in seconds of primary time it hasn't replayed yet.
6. **Read-your-own-writes**: This is the rule that after you write, your reads see it — enforced here by routing fresh writers to the primary for a few seconds.

## Step 1: a replication user on the primary
<!-- bite: 6096d9cc-befe-4e8f-8107-19806fe1433c -->

The replica connects to the primary as a user that may only replicate. `ops/postgres-init/02-replication.sh` (it runs on a fresh primary through the init directory Production Config and Docker 3 already mounts; on the existing one, run the same commands once by hand as `postgres`):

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
<!-- bite: cec8fe96-7749-4f08-8ce8-90787238bd83 -->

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
SELECT state, replay_lag FROM pg_stat_replication;
--  state    | replay_lag
--  streaming | 00:00:00.000412
```

This bootstrap was exercised in scratch while this lesson was written, against two local `postgres:16-alpine` containers (the pins above stay `postgres:17`, as everywhere in this subject): the base backup completed, the replica entered standby and streamed, a row written on the primary appeared on the replica within the second, the lag query in Step 6 answered 0 once caught up, and an `INSERT` on the replica was refused as read-only. First run on the pinned 17 image is queued live (see About this lesson).

## Step 3: two pools behind a sync `Pools` object
<!-- bite: 5236b24f-773a-4249-a578-d251eaf05f57 -->

The API makes two pools: `write_pool` from `DATABASE_URL`, and `read_pool` from `DATABASE_READ_URL` — a new optional setting in [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s `Settings` model (`.env` on a laptop leaves it unset, and `read_pool` is then the write pool itself: one database, today's behaviour). In production it points at the replica, as the same `mama_put_app` user — that role was copied with everything else. The replica has its **own** 100 connections, so its pools are counted in **its** budget, not the primary's: at `DB_POOL_MAX=3` per worker, three copies hold at most 36 read connections there, and the primary's 47 from Scaling Out 2 is unchanged because writes are the only thing it serves now.

Everything inside a transaction, and every write, uses `write_pool` as before — a transaction can't be split across two servers. What changes is who hands read paths their pool. One `Pools` object owns both pools and the routing decision, keyed on the actor the service already receives (Authentication 3's `g.current_user`, threaded into services exactly as before):

```python
import threading

import redis


class Pools:
    def __init__(self, write_pool, read_pool, cache_redis):
        self.write_pool = write_pool
        self.read_pool = read_pool
        self._cache = cache_redis
        self._lock = threading.Lock()
        self._replica_usable = True
        self._lag_seconds = 0.0

    def set_lag(self, seconds: float | None) -> None:       # called by the probe thread
        with self._lock:
            self._replica_usable = seconds is not None and seconds < 5.0
            self._lag_seconds = seconds or 0.0

    def pool_for(self, actor, *, primary_only: bool = False):
        if primary_only or actor is None:
            return self.write_pool
        with self._lock:
            usable = self._replica_usable
        if not usable or self.read_pool is self.write_pool:
            return self.write_pool
        try:
            fresh = self._cache.exists(f"fresh:{actor.id}")
        except redis.RedisError:
            return self.write_pool          # cache down: slower, never wrong (Step 5's rule)
        return self.write_pool if fresh else self.read_pool
```

Read paths take their pool from `pools.pool_for(actor)` instead of the factory's single pool; write paths and anything transactional keep the write pool they have today. Note the threaded spelling, stated plainly against the siblings: the usable flag and lag are guarded by a `threading.Lock` because the probe thread flips them while request threads read them. There is no event loop for the mutation to hide between awaits in.

![The primary takes every write and streams its write-ahead log to the replica, which was started from a pg_basebackup copy with the slot named replica_1 and replays it while answering reads; the API holds a write pool and a read pool per worker process.](../../../images/fl11b-replica-setup.svg)

## Seeing where a read goes
<!-- bite: 89da8bc4-ff5e-4d45-b7f3-b87069e00a0b -->

Writes and fresh reads to the primary; everything else follows the lag gauge. Every case below is asserted from the routing function above in this batch's diagram script.

![Where a read goes: writes and decision reads marked primary-only always go to the primary; a customer who wrote within the last 5 seconds reads from the primary; replica lag of 5 seconds or more, a failed probe, or a dead cache sends everything to the primary; otherwise the replica answers.](../../../images/fl11b-replica-route.svg)

## Step 4: which reads may be a moment old
<!-- bite: e07e140f-b460-4f8d-afce-bdf12c594f3d -->

The rule: send a read to the replica only if **nobody acts on it straight away**. The list, written in `DECISIONS.md`:

| Read | Pool | Why |
| --- | --- | --- |
| The menu, search, a dish | replica | Already cached for 10 s (Caching with Redis 1); a moment more changes nothing |
| "My orders", order history | replica, unless fresh | Fine, except right after ordering: Step 5 |
| Staff reports, kitchen summary, reconciliation reads | replica | Read-only and often heavy: the reason replicas exist |
| The token version on a Redis miss | **primary** | A logout must end the session at once (Breaking It on Purpose 1) |
| Idempotency keys, payment state, the 30-plate check | **primary** | Each is read in order to decide a write |
| Anything inside a transaction | **primary** | One transaction, one server |

The second group is marked in the code with `pool_for(actor, primary_only=True)`, so the reason is visible where the read happens.

## Step 5: reading your own writes — the fresh key
<!-- bite: 4e1abf66-f68e-40e2-846b-54d0bda971d8 -->

Ada places an order, and her app at once reloads "My orders". If that read goes to a replica that's 300 ms behind, her new order isn't there, and she taps "Place order" again.

The fix is one `after_request` hook in the API factory, registered after the auth hook that fills `g.current_user` (Authentication 3): any successful non-GET by a logged-in user sets `fresh:<user id>` in the **cache Redis** for 5 seconds:

```python
@app.after_request
def mark_fresh(response):
    user = getattr(g, "current_user", None)
    if (user is not None and request.method not in ("GET", "HEAD")
            and 200 <= response.status_code < 400):
        try:
            cache_redis.set(f"fresh:{user.id}", "1", ex=5)
        except redis.RedisError:
            pass                    # the read side falls back to the primary anyway
    return response
```

Any successful change by a customer sends **their** reads to the primary for 5 seconds. Everyone else still reads from the replica. It's stored in Redis, so all three API copies — and all twelve worker processes — see it; if that Redis is down, `pool_for` treats the check as failed and uses the primary, which is slower but never wrong.

(The 5-second value is the same number as the lag limit below, deliberately: if the replica is ever allowed to serve, it is by construction less than 5 seconds behind, so a writer's 5-second window always covers the gap. The diagram runner asserts lag limit ≤ fresh window — the invariant that makes the two numbers one design, not two coincidences.)

## Step 6: when the replica falls behind
<!-- bite: 1e78deec-49e5-4396-a168-9d6bcd4b92e4 -->

Five seconds only works if the replica is less than 5 seconds behind. So each API *process* runs one probe thread (factory-started, real-services path only — the consumer-thread pattern again, since there is no lifespan task to hold): every 2 seconds it runs one short query on the **read** pool:

```sql
SELECT CASE WHEN pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() THEN 0
            ELSE EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp()) END AS lag_seconds;
```

(When the replica has replayed everything it received, it's caught up: lag 0, even if nothing has been written for an hour — scratch-verified on the replica above.) The answer sets the `db_replica_lag_seconds` gauge in this process's registry (Observability 2), and calls `pools.set_lag(seconds)`: lag of **5 seconds or more**, or a failed probe (`seconds` is `None`), and every read goes to the primary until it recovers. Prometheus alerts when the summed lag stays over 5 seconds for 5 minutes. Note what readiness does *not* do here: `/readyz` still answers 200 with the replica dead, because reads fall back to the primary — a lagging replica degrades reads, it does not make the API unready.

What makes a replica fall behind? A huge batch on the primary (a restock of every dish, a reconciliation run), or a long query **on the replica** that's reading rows a change wants to remove. Postgres waits up to `max_standby_streaming_delay` (30 s by default) for that query, then cancels it with "canceling statement due to conflict with recovery". Staff reports that run long will meet that error; the fix is to make them shorter (Indexes and Query Plans 1 and 2's indexes), not to make the replica wait forever.

## Step 7: if the primary dies
<!-- bite: 9370c198-173d-4c05-a9eb-b640581cedbc -->

The replica can't take writes, so customers can browse but not order. To recover:

1. **Make sure the old primary is really gone**, and stays gone. Two primaries accepting writes ("split brain") is far worse than a few minutes of downtime.
2. **Promote the replica**: `SELECT pg_promote();` on it. It stops replaying and starts accepting writes.
3. **Swap the URLs**: `DATABASE_URL` now points at the promoted server, `DATABASE_READ_URL` at nothing (the single-pool laptop shape) until a new replica exists. Restart the worker and notifications (their databases rode along in the same cluster), and run `ops/roll.sh api-1 api-2 api-3` (Scaling Out 1) so every copy picks up the new settings.
4. **Build a new replica** from it with `pg_basebackup`, as in Step 2. The old primary never rejoins as it was.

Writes from the last moment before the crash that hadn't reached the replica are lost: that's the price of asynchronous replication. Postgres can make commits wait for the replica (`synchronous_standby_names`), which loses nothing, but every write then waits for two servers, and **stops** if the replica is down. Mama Put stays asynchronous, writes this procedure in `RUNBOOK.md`, and practises it once on staging. Managed Postgres services and tools like Patroni do these steps automatically; that's much of what you pay them for.

## The Python in this lesson
<!-- bite: b858af18-9dc3-44a0-a1e9-b32b8e063886 -->

1. **Two psycopg `ConnectionPool` objects, one `Pools`**: write and read pools are just pools; *routing* is the new code. `DATABASE_READ_URL` unset makes the read pool the write pool, so the laptop shape is unchanged.
2. **`pool_for(actor, primary_only=...)`**: the actor is this subject's `g.current_user` identity (Authentication 3) — the fresh check is one sync `exists(f"fresh:{actor.id}")` on the cache Redis, fail-to-primary on error.
3. **Lock-guarded lag state**: the probe thread's `set_lag` and the request threads' reads meet under one `threading.Lock`. Threaded Flask states the synchronisation the loop subjects get from awaits; same rule, spelled for threads.
4. **The probe as one sync query on the read pool**: `pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn()` means caught-up (lag 0 even when idle); otherwise epoch seconds since the last replayed transaction. Bounded by the pool's acquire timeout, like every sync probe in this subject ([[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]).
5. **Promotion is SQL + settings + roll, not code**: `pg_promote()`, swap two env values, roll the copies — a runbook procedure, practised, not a code path that happens by itself.

## Your project so far
<!-- bite: 0c6273f0-5320-4346-8914-fa84e3cf2456 -->

```text
mama-put/
├── compose.yaml                ← gains postgres-replica (pg_basebackup bootstrap, slot replica_1, 10 GB slot cap)
├── .env.example                ← DATABASE_READ_URL (unset on a laptop), REPLICATOR_PASSWORD
├── ops/postgres-init/
│   └── 02-replication.sh       ← NEW: replicator role (WAL streaming only)
└── api/app/
    ├── db/pools.py             ← NEW: Pools (write/read), pool_for(actor) with fresh-key rule, probe thread
    ├── shared/config.py        ← database_read_url added (optional; None means single-pool)
    └── main.py                 ← after_request fresh marker; lag gauge (db_replica_lag_seconds)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 7c2e1a94-5b3d-4e8f-a1c6-2d9b4f7e8053 -->

1. **Reads that decide writes, on the replica.** Token version, idempotency, payment state, the plate check: primary, always. A moment-old answer to "may I proceed?" is a wrong answer.
2. **No fresh window.** Ada orders, reloads, sees nothing, orders again. Five seconds of primary reads after her write, keyed by user in shared Redis.
3. **Trusting the replica blindly.** Lag ≥ 5 s or a failed probe must route everything primary, automatically, with an alert — degraded reads beat wrong reads.
4. **A slot with no size limit.** A dead replica fills the primary's disk with retained WAL until writes stop. `max_slot_wal_keep_size`, always.
5. **Promoting without certainty.** Split-brain (two primaries) is worse than downtime. Confirm the old primary is gone and stays gone first.

## Check your understanding
<!-- bite: a7950d96-4941-4272-b5c1-6bf525a99888 -->

Try each one before you open the answer.

1. <!-- q: exact id="c87ee62a" answer="primary" -->
   Ada wrote an order 0.1 s ago; replica lag is 0.3 s. Her "My orders" reload goes to which pool?

   <details><summary>Answer</summary>

   The **primary**: the `fresh:<ada>` key (set by her write, 5 s TTL) routes her reads there until it expires — read-your-own-writes by construction, not by hope about lag.

   </details>

2. <!-- q: open id="1ec723a1" -->
   The lag probe returns 7 s. What changes immediately, and what does the alert rule wait for?

   <details><summary>Answer</summary>

   Immediately: `replica_usable` flips false, so *every* read goes to the primary (slower, never wrong) and the gauge shows 7. The alert waits for lag over 5 s sustained 5 minutes — a brief spike is the probe doing its job, not a page.

   </details>

3. <!-- q: mcq id="b9569c3b" -->
   Why must the token-version check (Redis miss → database) be primary-only?

   - [x] A logout must end the session at once; a replica a moment behind would keep accepting the old token version
   - [ ] The replica can't read the users table
   - [ ] Token checks need transactions
   - [ ] Redis misses only happen on the primary

   <details><summary>Answer</summary>

   Correctness of revocation: Breaking It on Purpose 1's token-version bump in Postgres must be visible to the very next check. Any staleness window re-opens the copied-token hole the version exists to close.

   </details>

4. <!-- q: exact id="f249f47f" answer="10" -->
   The primary's `max_slot_wal_keep_size` is set to how many GB in this lesson, and what does exceeding it cost the replica?

   <details><summary>Answer</summary>

   10 GB. Past it, the slot is dropped and the replica needs a fresh `pg_basebackup` — but the primary keeps accepting writes instead of filling its disk with retained WAL for a dead replica.

   </details>

5. <!-- q: open id="712afc88" -->
   The primary dies. Walk the promotion, naming the one irreversible mistake to avoid.

   <details><summary>Answer</summary>

   Confirm the old primary is really gone and stays gone (never let it rejoin as a primary — split-brain), `SELECT pg_promote()` on the replica, swap `DATABASE_URL`/`DATABASE_READ_URL`, roll the copies, then base-backup a new replica from the promoted one. Writes not yet replayed are lost; that's asynchronous replication's stated price.

   </details>

## Practice
<!-- bite: 444fc9d2-560d-49cf-a849-65261dbd1ad3 -->

1. Add the replicator role, the replica service, the `Pools` routing with the fresh-key hook, and the probe thread + gauge.
2. Lag drill: run a heavy write batch against the primary while reading the menu, and watch reads fall back to the primary and recover.
3. Promotion drill on staging: kill the primary container, promote, roll, and verify the runbook end to end.

**Done when** menu reads serve from the replica (visible in `pg_stat_activity` per server) while Ada's post-order reload hits the primary within 5 s; lag ≥5 s routes everything primary with the alert after 5 minutes; a long replica report gets cancelled by recovery conflict rather than blocking replay indefinitely; and the promotion drill completes with only the expected trailing writes lost.

## Before moving on
<!-- bite: 560d49cf-86c8-99fa-84f8-4205eaccb013 -->

Reads now have their own database: streaming, lag-gauged, routable per actor, with promotion a practised runbook instead of a hope.

One table still grows without bound on the primary: the outbox. A few hundred thousand rows is nothing today — and the thing that makes it "nothing" is keeping old months out of the way. Part 2 does that with partitioning, using the machinery the job queue already taught.

**Next:** [[backend/frameworks/flask/08-production/091-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2: One Table a Month]]. A partitioned outbox, months moved by detaching them, and when not to partition.

## Related
<!-- bite: a73d93bb-af87-4bdd-af31-118b1a15a05f -->

- [[backend/frameworks/flask/08-production/089-scaling-out-2|Previous: Scaling Out 2]]
- [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3]] — the identity `pool_for` routes on
- [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] — the users and grants the replicator joins

## About this lesson
<!-- bite: f079641a-d43a-4c7c-ab18-d495bc923416 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/090-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1]] in Flask idiom, and not run as a whole. Adaptations pinned: replica bootstrap is `pg_basebackup -R -X stream -C -S replica_1` in the Compose command (slot-bounded by `max_slot_wal_keep_size=10GB` so a dead replica can never fill the primary's disk); routing lives in one sync `Pools` object over two psycopg pools, keyed on Authentication 3's actor with the `fresh:<user id>` 5-second Redis rule set by an `after_request` hook (fail-to-primary on cache errors) and primary-only marking for decision reads (token version, idempotency, payment state, plate check, transactional reads); the **lag state is lock-guarded for threads** and the probe is a factory-started daemon thread per process (no lifespan task exists to hold it — stated aloud, where the loop siblings flip a plain bool between awaits); lag ≥5 s routes everything primary, with the `LAG_LIMIT ≤ FRESH` invariant asserted from this batch's diagram model. The replica bootstrap, streaming, lag query (0 when caught up) and read-only refusal were scratch-verified on two local `postgres:16-alpine` containers while writing (nothing pulled); the lesson pins `postgres:17`. No new documented routes (the replica wiring is settings and pools, not endpoints): the pin stays **63**. Live risks queued: `pg_basebackup` against the pinned `postgres:17` image, slot behaviour across primary restarts, psycopg pool behaviour against a standby that rejects writes, probe-thread lifetime under gunicorn worker recycling, and the promotion drill on staging.
- **Level:** Advanced. Part 1 of 2 on read replicas and partitioning, in [[backend/frameworks/flask/index|Flask]]. Covers the streaming replica (replicator role, pg_basebackup bootstrap, slot-bounded WAL), two psycopg pools behind one routing object, which reads may be a moment old, read-your-own-writes via a fresh key, lag gauging with automatic fall-back, and promoting the replica by runbook.
