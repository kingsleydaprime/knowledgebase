---
id: c3e7041e-03f9-4219-bcfe-bbc513ee965e
---

# Read Replicas and Partitioning 1: A Second Database for Reads

**A read replica is a second database server that receives every change the primary makes and replays it, so it holds the same data a moment later.**

## Before you start
<!-- bite: 99bcff09-7221-40bf-9a7c-0149ffa19d66 -->

You should have three API copies from [[backend/frameworks/axum/08-production/096-scaling-out-2|Scaling Out 2]], the Compose file from [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Production Config and Docker 3]], the database users and least-power settings from [[backend/frameworks/axum/08-production/093-production-config-and-docker-2|Production Config and Docker 2]], and the token version from [[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-1|Breaking It on Purpose 1]].

The ideas are taught in the core's [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] and [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run a Postgres replica that streams every change from the primary.
2. Give the API two pools and decide, per read, which one answers.
3. Make sure a customer always sees what they just did ("read your own writes").
4. Watch the replica's lag, stop using it when it falls behind, and know what to do if the primary dies.

## What a read replica is
<!-- bite: 7d2d098f-601e-4d91-a006-5a8c99af77f7 -->

The three-copy breakpoint test came back: Postgres broke first. Most of what it was doing was reading: the menu, "My orders", the kitchen summary, staff reports. Writes were a small share. If a second Postgres could answer the reads, the first would only have to write. But the second one is always a moment behind. Which reads can live with that, and which customer must never notice? **A read replica can answer reads but never accepts writes, which takes read work off the primary.**

"A moment later" is the catch. Postgres's streaming replication is **asynchronous** by default: the primary says "committed" without waiting for the replica. Usually the replica is milliseconds behind; under a big batch, or a long query on the replica, it can be seconds. Every read sent there must be one that's fine being that old.

## Where we stopped
<!-- bite: 42a3508c-be30-4287-abee-b706a5af3597 -->

Every API copy, the worker and the reports talk to one Postgres. After this lesson:

![A read replica: the primary takes every write and streams its write-ahead log to the replica, which replays it and answers reads; the replica was started from a pg_basebackup copy and connects as the replicator user; the API has two pools, one for each](../../../images/ax-replica-setup.svg)

## Think of it like this
<!-- bite: 8ec630b2-a08c-4e62-af47-e23a93f5345f -->

Mama keeps the order book at the counter. Her nephew copies each new line into a second book at the back, where staff look things up so they don't crowd the counter. Usually he's a line or two behind. A staff member checking last week's sales doesn't care. A customer who just paid and asks "did you get my order?" must be answered from the counter's book.

**Where the picture stops working.** The nephew copies line by line. Postgres copies its **write-ahead log**, the exact record of every change to every page, so the replica isn't similar to the primary; it's byte-for-byte the same, just a little later.

## Terms used in this lesson
<!-- bite: 1595cf82-dbb5-493d-bbfe-48dc91e0cf28 -->

1. **Primary**: This is the one Postgres server that accepts writes.
2. **Replica (or standby)**: This is a server that replays the primary's changes and answers reads only.
3. **WAL (write-ahead log)**: This is Postgres's record of every change, written before the change itself. Replication sends it to the replica.
4. **Replication lag**: This is how far behind the primary the replica is, in time or in bytes of WAL.
5. **Read your own writes**: This is the promise that once you've changed something, your next read shows the change, even if other people's reads are a moment behind.
6. **Promote**: This is turning a replica into a primary, when the old primary is gone.

## Step 1: a replication user on the primary
<!-- bite: 58458943-d267-4c93-8833-d821c845e5a8 -->

The replica connects to the primary as a user that may only replicate. `deploy/postgres-init/02-replication.sh` (it runs on a fresh primary; on the existing one, run the same commands once by hand as `postgres`):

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
<!-- bite: 48c91eb2-3883-472b-860f-abbdf6fec7dd -->

```yaml
  postgres-replica:
    image: postgres:16-alpine        # the same major version as the primary in compose.yaml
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
<!-- bite: 57181854-b605-4ed1-9f50-3ab4ee36acea -->

`src/db.rs` gains the pair. Both are ordinary sqlx `PgPool`s — a pool is a cheap clone of an `Arc` inside, so handing one to a store or cloning it per request plane costs nothing — built in `main` from `DATABASE_URL` (the primary) and `DATABASE_READ_URL` (the replica, as the same `mama` user; it was copied with everything else). With no `DATABASE_READ_URL` set, the read pool **is** the write pool, and this whole lesson is inert:

```rust
/// The two pools every store chooses between. `usable` is the lag check's verdict (step 6).
#[derive(Clone)]
pub struct Pools {
    pub write: PgPool,
    pub read: PgPool,
    /// A replica read is allowed only while this is true.
    pub replica_ok: Arc<AtomicBool>,
}
```

Stores keep taking a `PgPool` (Data with PostgreSQL 2's shape), so they don't change at all. What changes is who passes which. Services ask one function, with the caller's identity — services here already demand the actor ([[backend/frameworks/axum/04-who-can-do-what/034-authorization-2|Authorization 2]]), so the identity is in hand where the read happens:

```rust
impl Pools {
    /// The pool for this read: the replica only when it is allowed, the caller is not
    /// inside their 5-second fresh window, and the read may be a moment old.
    pub async fn pool_for(&self, who: Option<i64>, primary_only: bool) -> PgPool {
        if primary_only || !self.replica_ok.load(Ordering::SeqCst) {
            return self.write.clone();
        }
        if let Some(user_id) = who
            && self.cache_exists(&format!("fresh:{user_id}")).await.unwrap_or(true) {
            return self.write.clone();       // wrote just now (or Redis is unreachable: never wrong, just slower)
        }
        self.read.clone()
    }
}
```

and a handler uses it for its reads:

```rust
// list my orders: replica unless fresh
let pool = state.pools.pool_for(Some(who.id), false).await;
let page = orders.list_for_customer(&pool, who.id, cursor).await?;
```

Everything inside a transaction, and every write, uses the write pool as before. A transaction can't be split across two servers.

## Step 4: which reads may be a moment old
<!-- bite: d7b824f5-a79e-4f62-ba54-4d487f0ecd6c -->

The rule: send a read to the replica only if **nobody acts on it straight away**. The list, written in `DECISIONS.md`:

| Read | Pool | Why |
| --- | --- | --- |
| The menu, search, a dish | replica | Already cached for 10 s (Caching with Redis 1); a moment more changes nothing |
| "My orders", order history | replica, unless fresh | Fine, except right after ordering: step 5 |
| Staff reports, kitchen summary, reconciliation reads | replica | Read-only and often heavy: the reason replicas exist |
| The token version on a Redis miss | **primary** | A logout must end the session at once (Breaking It on Purpose 1) |
| Idempotency keys, payment state, the 30-plate check | **primary** | Each is read in order to decide a write |
| Anything inside a transaction | **primary** | One transaction, one server |

The second group is marked in the code with `pool_for(who, true)`, so the reason is visible where the read happens.

## Step 5: reading your own writes
<!-- bite: 5f96efe6-eda6-4a45-8fc1-182b2343196b -->

Ada places an order, and her app at once reloads "My orders". If that read goes to a replica that's 300 ms behind, her new order isn't there, and she taps "Place order" again.

![Ada places an order at 12:00:00.000; the replica is 300 ms behind and has it at 12:00:00.300; her app reloads her orders at 12:00:00.100; from the replica the new order is missing; with the 5-second rule her read goes to the primary and the order is there](../../../images/ax-read-your-writes.svg)

The fix is one middleware on the v2 router, beside the request-metrics layer. It reuses the same token check the `AuthUser` extractor uses (that check is a function over the header and the keys; the extractor is one caller of it):

```rust
/// After a successful change by a logged-in caller, their reads go to the primary for 5 s.
pub async fn mark_fresh(State(state): State<AppState>, req: Request, next: Next) -> Response {
    let who = identity_of(&req, &state).ok();              // the AuthUser check, without refusing
    let response = next.run(req).await;
    if let Some(user_id) = who
        && response.status().is_success() {
        let key = format!("fresh:{user_id}");
        tokio::spawn(async move { let _ = state.cache.set(&key, "1", 5).await; });  // fire and forget, on purpose
    }
    response
}
```

Any successful change by a customer sends **their** reads to the primary for 5 seconds. Everyone else still reads from the replica. It's stored in the cache Redis, so all three API copies see it; if that Redis is down, `pool_for` treats the check as failed and uses the primary, which is slower but never wrong.

## Seeing where reads go
<!-- bite: cf4a5af2-c065-48ff-b402-5f6506154934 -->

The three rules, in the order they are checked.

![Where a read goes: writes and the routes marked primary-only always go to the primary; a customer who wrote in the last 5 s reads from the primary; otherwise the replica answers, unless it is 5 s or more behind or the lag check failed, in which case the primary answers](../../../images/ax-replica-route.svg)

## Step 6: when the replica falls behind
<!-- bite: bb322abb-6c81-4f1c-81b7-a1b176e15389 -->

Five seconds only works if the replica is less than 5 seconds behind. So each API copy checks every 2 seconds, on the replica — a small spawned loop in `main`, beside the outbox relay's:

```sql
SELECT CASE WHEN pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() THEN 0
            ELSE EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp()) END AS lag_seconds;
```

(When the replica has replayed everything it received, it's caught up: lag 0, even if nothing has been written for an hour.) The answer goes into a gauge, `db_replica_lag_seconds`, and sets `Pools::replica_ok`: lag of **5 seconds or more**, or a failed check, and every read goes to the primary until it recovers. Prometheus alerts when the lag stays over 5 seconds for 5 minutes.

What makes a replica fall behind? A huge batch on the primary (a restock of every dish, a reconciliation run), or a long query **on the replica** that's reading rows a change wants to remove. Postgres waits up to `max_standby_streaming_delay` (30 s by default) for that query, then cancels it with "canceling statement due to conflict with recovery". Staff reports that run long will meet that error; the fix is to make them shorter ([[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-1|Indexes and Query Plans 1]] and 2's indexes), not to make the replica wait forever.

## Step 7: if the primary dies
<!-- bite: a8ca3419-e8f6-4ffd-8142-02d2daf17b18 -->

The replica can't take writes, so customers can browse but not order. To recover:

1. **Make sure the old primary is really gone**, and stays gone. Two primaries accepting writes ("split brain") is far worse than a few minutes of downtime.
2. **Promote the replica**: `SELECT pg_promote();` on it. It stops replaying and starts accepting writes.
3. **Point `DATABASE_URL` at it** and run `ops/roll.sh api-1 api-2 api-3` ([[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1]]), and restart the worker and notifications (their `DATABASE_URL`s too).
4. **Build a new replica** from it with `pg_basebackup`, as in step 2. The old primary never rejoins as it was.

Writes from the last moment before the crash that hadn't reached the replica are lost: that's the price of asynchronous replication. Postgres can make commits wait for the replica (`synchronous_standby_names`), which loses nothing, but every write then waits for two servers, and **stops** if the replica is down. Mama Put stays asynchronous, writes this procedure in `RUNBOOK.md`, and practises it once on staging. Managed Postgres services and tools like Patroni do these steps automatically; that's much of what you pay them for.

## The Rust in this lesson
<!-- bite: 1d1a0fe9-633b-41dc-bbac-2704652df713 -->

1. **`PgPool` clones are cheap**: a pool is an `Arc` inside, so `pool_for` returning a pool by value is a refcount bump, not a new connection. That's what makes a per-request choose-the-pool function free.
2. **`Arc<AtomicBool>` for `replica_ok`**: one flag written by the lag loop and read by every request, no lock held across the choice.
3. **A middleware that reuses an extractor's check function**: `identity_of` parses and verifies exactly what `AuthUser` verifies, minus the refusal — extractors and middleware run at different times in Axum's tower stack, so the shared piece is a plain function both call.
4. **`tokio::spawn` for the fresh-key write**: the customer's answer has already gone; the write is housekeeping. Spawning it (and ignoring its result) says so, where awaiting it would add a Redis round trip to every write for nothing.
5. **`query_scalar!` for the lag**: one `f64` out of the replica, checked every 2 seconds — the cheapest query we run, and the one that decides where everyone else's reads go.

## Your project so far
<!-- bite: d740f786-e3e3-431b-9d8f-1ff0853b0385 -->

```text
mama-put/
├── compose.yaml                         ← + postgres-replica (pgreplica volume); primary gets max_slot_wal_keep_size
├── .env.example                         ← REPLICATOR_PASSWORD, DATABASE_READ_URL
├── deploy/postgres-init/02-replication.sh  ← NEW: the replicator role and its pg_hba line
├── RUNBOOK.md                           ← NEW: promoting the replica
├── DECISIONS.md                         ← which reads go where
└── src/
    ├── db.rs                            ← NEW: Pools (write, read, replica_ok); pool_for with the fresh check
    ├── http/fresh.rs                    ← NEW: mark_fresh middleware, 5 s per customer
    ├── main.rs                          ← both pools from settings; the 2-second lag loop + gauge
    └── orders/ · menu/ · reports/       ← reads take pool_for; deciding reads say primary_only
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: bdd1885c-92f2-4f99-8b99-012b7528c783 -->

1. **Sending every read to the replica.** A read that decides a write (a payment's state, a limit) must see the latest data.
2. **Forgetting the customer who just wrote.** Their next read must come from the primary, for a short window.
3. **Trusting a replica that's fallen behind.** Measure the lag, and stop using it past your window.
4. **A replication slot with no limit.** A dead replica fills the primary's disk and stops every write.
5. **Promoting without fencing the old primary.** Make sure it can't come back as a second primary.

## Check your understanding
<!-- bite: 587eb67e-005a-4a1c-9b54-ac5de2ca539b -->

Try each one before you open the answer.

1. <!-- q: mcq id="069bc3b5" -->
   Mama Put's rules: a customer who wrote in the last 5 s reads from the primary, and the replica is used only while it is less than 5 s behind. Tunde places an order at 13:00:00 and reloads his orders at 13:00:03. The replica is 0.4 s behind. Where does his read go?

   - [x] The primary, because he wrote 3 s ago
   - [ ] The replica, because it is only 0.4 s behind
   - [ ] The replica, because "My orders" is a replica route
   - [ ] Either, chosen at random

   <details><summary>Answer</summary>

   The primary. His `fresh:` key lives for 5 seconds after his order, and 3 seconds have passed. The replica's small lag doesn't matter: the fresh rule is checked first.

   </details>

2. <!-- q: mcq id="ac16092b" -->
   Which of these reads must always go to the primary?

   - [x] Checking a payment's state before marking an order paid
   - [ ] Showing the menu
   - [ ] A staff report of last week's sales
   - [ ] A dish's details page

   <details><summary>Answer</summary>

   The payment check. It's read in order to decide a write, so an old copy could mark an order paid twice or not at all. The menu, a week-old report and a dish page are fine a moment old.

   </details>

3. <!-- q: open id="96d323fb" -->
   The replica's server was deleted by mistake last week, and its replication slot is still on the primary. What happens to the primary over the following days, with and without `max_slot_wal_keep_size=10GB`?

   <details><summary>Answer</summary>

   The slot tells the primary to keep WAL until `replica_1` has received it, which never happens. Without the limit, WAL piles up until the disk is full, and then the primary can't write: every order fails. With the limit, once 10 GB is kept the slot is given up and the WAL is removed as normal; the only cost is that a future replica needs a fresh `pg_basebackup`.

   </details>

4. <!-- q: exact id="ff3f3a58" answer="0" -->
   On the replica, `pg_last_wal_receive_lsn()` equals `pg_last_wal_replay_lsn()`, and the last transaction it replayed was 40 minutes ago, because nobody has ordered since. What lag in seconds does Mama Put's check report?

   <details><summary>Answer</summary>

   0. The replica has replayed everything it received, so it's caught up. Without that first test, the check would say 2,400 seconds and stop using a replica that's perfectly up to date, just because the shop is quiet.

   </details>

5. <!-- q: open id="313113c9" -->
   The primary has died. Why must you make sure it stays off before running `pg_promote()` on the replica?

   <details><summary>Answer</summary>

   If the old primary comes back while the replica has been promoted, there are two primaries accepting writes. Orders and payments then go to whichever one each copy reaches, and the two databases disagree in ways that can't be merged automatically ("split brain"). A few minutes of downtime is much cheaper than that.

   </details>

## Practice
<!-- bite: ffc5ba5c-c627-48bc-902f-32f34d87e621 -->

1. Add the `replicator` role and `postgres-replica`, and check `pg_stat_replication` shows `streaming`.
2. Add the two pools, `pool_for`, the table in `DECISIONS.md`, and `primary_only` on the deciding reads.
3. Add `mark_fresh` and the lag check, with its gauge and alert.
4. Write `RUNBOOK.md` and practise it: stop the primary, promote the replica, point the API at it, then build a new replica.

**Done when** `SELECT pg_is_in_recovery()` is `true` on the replica and writes to it fail; under k6's lunch rush most reads show on the replica in `pg_stat_statements`; an order followed at once by "My orders" always shows the new order; pausing replay with `SELECT pg_wal_replay_pause()` on the replica moves all reads to the primary within about 7 seconds (5 s of lag plus one 2-second check); and you've promoted a replica once, following only `RUNBOOK.md`.

## Before moving on
<!-- bite: 5dbc1bfa-9421-4068-bf4b-2c15c4de25fc -->

Reads now have a second home: a replica that streams every change, rules for which reads may use it, a 5-second promise to anyone who just wrote, and a lag check that stops using it when it can't keep up. You also know, in writing, what to do on the day the primary dies.

Some tables grow forever, though, and a replica copies them too. The outbox gains a few hundred thousand events every quarter, and CQRS 2's monthly job moves the old ones by copying them row by row into `event_archive` and deleting them. What if a whole month could move at once, without copying anything?

**Next:** [[backend/frameworks/axum/08-production/098-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2: One Table a Month]]. A partitioned outbox, months moved by detaching them, and the rules partitioning brings with it.

## Related
<!-- bite: 8a8022f9-20c0-46f4-9fec-484381c15aab -->

- [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] in the core: a second database that copies the first
- [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]] in the core: routing reads, and when the primary dies
- [[backend/frameworks/axum/08-production/096-scaling-out-2|Previous: Scaling Out 2]]

## About this lesson
<!-- bite: 698d9651-5dd4-4e09-8fff-4b53643d8ba2 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/090-read-replicas-and-partitioning-1|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/096-scaling-out-2|Scaling Out 2]] (two sqlx `PgPool`s behind a `Pools` struct whose `pool_for` takes the caller's identity — services here already demand the actor — and clones the cheap pool handle per read; the fresh check reads the cache Redis and falls back to the primary on any error; `mark_fresh` reuses the `AuthUser` check as a plain function because Axum middleware runs before handler extractors; the lag loop is a spawned task setting `replica_ok` and the `db_replica_lag_seconds` gauge), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 97, part 1 of 2 on read replicas and partitioning, in [[backend/frameworks/axum/index|Axum]]. Covers asynchronous streaming replication, a `replicator` role with only replication rights, a Compose replica made by `pg_basebackup -R -X stream -C -S`, replication slots and `max_slot_wal_keep_size`, two pools and `pool_for`, which reads may be a moment old (and which decide writes), read-your-own-writes with a 5-second `fresh:` key in Redis, a lag check that treats a caught-up idle replica as 0 and stops using it at 5 s, query cancellation on the replica, and promoting the replica by hand with fencing, synchronous replication as the trade-off. Written against sqlx 0.9 and Postgres 16; not run yet.
