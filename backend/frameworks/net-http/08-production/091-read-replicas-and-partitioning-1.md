---
id: f3969598-1c4b-4f71-a537-ffc86cc61cbb
---

# Read Replicas and Partitioning 1: A Second Database for Reads

**A read replica is a second database server that receives every change the primary makes and replays it, so it holds the same data a moment later.**

## Before you start
<!-- bite: cf73b0b1-d881-41e0-909a-a36e5dbb77a5 -->

You should have three API copies from [[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2]], the Compose file from [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]], the database users from [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]], and the token version from [[backend/frameworks/net-http/08-production/084-breaking-it-on-purpose-1|Breaking It on Purpose 1]].

The ideas are taught in the core's [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] and [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Run a Postgres replica that streams every change from the primary.
2. Give the API two pools and decide, per read, which one answers.
3. Make sure a customer always sees what they just did ("read your own writes").
4. Watch the replica's lag, stop using it when it falls behind, and know what to do if the primary dies.

## What a read replica is
<!-- bite: 9ed74d85-3e5f-4789-8700-d52118383234 -->

The three-copy breakpoint test came back: Postgres broke first. Most of what it was doing was reading: the menu, "My orders", the kitchen summary, staff reports. Writes were a small share. If a second Postgres could answer the reads, the first would only have to write. But the second one is always a moment behind. Which reads can live with that, and which customer must never notice? **A read replica can answer reads but never accepts writes, which takes read work off the primary.**

"A moment later" is the catch. Postgres's streaming replication is **asynchronous** by default: the primary says "committed" without waiting for the replica. Usually the replica is milliseconds behind; under a big batch, or a long query on the replica, it can be seconds. Every read sent there must be one that's fine being that old.

## Where we stopped
<!-- bite: 96f790aa-4c2a-458d-a491-5aa7663175b2 -->

Every API copy, the worker and the reports talk to one Postgres. After this lesson:

![A read replica: the primary takes every write and streams its write-ahead log to the replica, which replays it and answers reads; the replica was started from a pg_basebackup copy and connects as the replicator user; the API has two pools, one for each](../../../images/nh-replica-setup.svg)

## Think of it like this
<!-- bite: fcb00a14-3a1f-4134-829e-7f7d450144c7 -->

Mama keeps the order book at the counter. Her nephew copies each new line into a second book at the back, where staff look things up so they don't crowd the counter. Usually he's a line or two behind. A staff member checking last week's sales doesn't care. A customer who just paid and asks "did you get my order?" must be answered from the counter's book.

**Where the picture stops working.** The nephew copies line by line. Postgres copies its **write-ahead log**, the exact record of every change to every page, so the replica isn't similar to the primary; it's byte-for-byte the same, just a little later.

## Terms used in this lesson
<!-- bite: e09620ba-9d53-4bc4-897c-efdeb757b206 -->

1. **Primary**: This is the one Postgres server that accepts writes.
2. **Replica (or standby)**: This is a server that replays the primary's changes and answers reads only.
3. **WAL (write-ahead log)**: This is Postgres's record of every change, written before the change itself. Replication sends it to the replica.
4. **Replication lag**: This is how far behind the primary the replica is, in time or in bytes of WAL.
5. **Read your own writes**: This is the promise that once you've changed something, your next read shows the change, even if other people's reads are a little behind.
6. **Promote**: This is turning a replica into a primary, when the old primary is gone.

## Step 1: a replication user on the primary
<!-- bite: bc157daa-03b7-4cd1-94d2-6ed694ef21d9 -->

The replica connects to the primary as a user that may only replicate. `deploy/postgres-replication.sh` makes it, with the password read from the secrets file the way [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]' init script does. It runs once, by hand, as `postgres` on the existing primary (and, on a fresh primary, it is mounted beside the init script so it runs at first boot):

```bash
#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 --username postgres \
  -v pw="$(cat /run/secrets/replicator_password)" <<'SQL'
CREATE ROLE replicator WITH REPLICATION LOGIN PASSWORD :'pw';
SQL
grep -qxF "host replication replicator all scram-sha-256" "$PGDATA/pg_hba.conf" ||
  echo "host replication replicator all scram-sha-256" >> "$PGDATA/pg_hba.conf"
psql -v ON_ERROR_STOP=1 --username postgres -c "SELECT pg_reload_conf();"
```

`replicator` can't read a single table through SQL; it can only stream the WAL. Same rule as Production Config and Docker 2: each user gets exactly the power its job needs.

The primary also gets one setting, in its Compose `command`: `["postgres", "-c", "max_slot_wal_keep_size=10GB"]`. Step 2 explains why.

## Step 2: the replica in Compose
<!-- bite: a9698d7c-1f78-4281-bf1a-3e8ad3cd5849 -->

```yaml
  postgres-replica:
    image: postgres:16-alpine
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
<!-- bite: 5a9c2205-b2f7-46c7-bbef-89f2401a1050 -->

`internal/db/pools.go` makes two pools: `Write` from the API's database URL file, and `Read` from `DATABASE_READ_URL_FILE`, the replica, as the same `mamaput_app` user (it was copied with everything else). Both are `*pgxpool.Pool` from [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]' `db.Open`, so a store built on either is the same type — what changes is which pool a read is handed. The replica has its own 100 connections, so its pools are counted in **its** budget, not the primary's. `LoadAPI` gains a `ReadDatabaseURL` from the read URL file, optional so a laptop with no replica still starts.

Routes ask one method, synchronously except for the freshness check:

```go
// internal/db/pools.go
func (p *Pools) For(ctx context.Context, r *http.Request, primaryOnly bool) *pgxpool.Pool {
	if primaryOnly || !p.replicaOK.Load() {
		return p.Write
	}
	if who, ok := auth.IdentityFrom(r.Context()); ok { // they wrote in the last 5 s (step 5)
		key := "fresh:" + strconv.FormatInt(who.UserID, 10)
		if fresh, err := p.cache.Exists(ctx, key).Result(); err == nil && fresh == 1 {
			return p.Write
		}
	}
	return p.Read
}
```

and a route uses it for its reads, handing the pool to the service:

```go
mux.HandleFunc("GET /v2/orders", func(w http.ResponseWriter, r *http.Request) {
	who, _ := auth.IdentityFrom(r.Context()) // requireUser has already run
	page, err := orders.ListForCustomer(r.Context(), pools.For(r.Context(), r, false), who.UserID, cursorFrom(r))
	if err != nil {
		httpx.WriteError(w, r, err)
		return
	}
	writePage(w, r, page)
})
```

Everything inside a transaction, and every write, uses `Write` as before. A transaction can't be split across two servers.

## Step 4: which reads may be a moment old
<!-- bite: 7914b09a-0a2a-4768-91f6-2139b5bfbef4 -->

The rule: send a read to the replica only if **nobody acts on it straight away**. The list, written in `DECISIONS.md`:

| Read | Pool | Why |
| --- | --- | --- |
| The menu, search, a dish | replica | Already cached for 10 s (Caching with Redis 1); a moment more changes nothing |
| "My orders", order history | replica, unless fresh | Fine, except right after ordering: step 5 |
| Staff reports, kitchen summary, reconciliation reads | replica | Read-only and often heavy: the reason replicas exist |
| The token version on a Redis miss | **primary** | A logout must end the session at once ([[backend/frameworks/net-http/08-production/084-breaking-it-on-purpose-1|Breaking It on Purpose 1]]) |
| Idempotency keys, payment state, the 30-plate check | **primary** | Each is read in order to decide a write |
| Anything inside a transaction | **primary** | One transaction, one server |

The second group is marked in the code with `pools.For(ctx, r, true)`, so the reason is visible where the read happens.

## Step 5: reading your own writes
<!-- bite: 9488cc20-7068-4569-a918-ddc6d8f3e0e0 -->

Ada places an order, and her app at once reloads "My orders". If that read goes to a replica that's 300 ms behind, her new order isn't there, and she taps "Place order" again.

![Ada places an order at 12:00:00.000; the replica is 300 ms behind and has it at 12:00:00.300; her app reloads her orders at 12:00:00.100; from the replica the new order is missing; with the 5-second rule her read goes to the primary and the order is there](../../../images/nh-read-your-writes.svg)

The fix is one middleware, after `Authenticate` ([[backend/frameworks/net-http/04-who-can-do-what/028-authentication-3|Authentication 3]]). It wraps the response in [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]' status recorder so it can see the final status, then marks the customer fresh:

```go
func markFresh(cache *redis.Client, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		rec := &statusRecorder{ResponseWriter: w, status: http.StatusOK}
		next.ServeHTTP(rec, r)
		if r.Method == http.MethodGet || rec.status >= 400 {
			return
		}
		if who, ok := auth.IdentityFrom(r.Context()); ok {
			ctx, cancel := context.WithTimeout(context.WithoutCancel(r.Context()), 2*time.Second)
			defer cancel()
			key := "fresh:" + strconv.FormatInt(who.UserID, 10)
			_ = cache.Set(ctx, key, "1", 5*time.Second).Err() // the answer has already gone
		}
	})
}
```

Any successful change by a customer sends **their** reads to the primary for 5 seconds. Everyone else still reads from the replica. It's stored in the cache Redis, so all three API copies see it; if that Redis is down, `For` treats the check as failed (`err != nil`) and uses the primary, which is slower but never wrong.

## Step 6: when the replica falls behind
<!-- bite: 1a228b35-7c53-4e3c-b0a6-a0eac78333a7 -->

Five seconds only works if the replica is less than 5 seconds behind. So `Pools` checks every 2 seconds, on the replica, in a goroutine started beside the lag gauge `db_replica_lag_seconds`:

```go
func (p *Pools) watchLag(ctx context.Context, gauge prometheus.Gauge) {
	t := time.NewTicker(2 * time.Second)
	defer t.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-t.C:
			var lag float64
			err := p.Read.QueryRow(ctx, `
				SELECT CASE WHEN pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() THEN 0
				            ELSE EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp()) END`).Scan(&lag)
			gauge.Set(lag)
			p.replicaOK.Store(err == nil && lag < 5) // 5 s or more behind, or a failed check: primary only
		}
	}
}
```

(When the replica has replayed everything it received, the query answers 0: caught up, even if nothing has been written for an hour.) Prometheus alerts when the lag stays over 5 seconds for 5 minutes.

![Where a read goes: writes and the routes marked primary-only always go to the primary; a customer who wrote in the last 5 s reads from the primary; otherwise the replica answers, unless it is 5 s or more behind](../../../images/nh-replica-route.svg)

What makes a replica fall behind? A huge batch on the primary (a restock of every dish, a reconciliation run), or a long query **on the replica** that's reading rows a change wants to remove. Postgres waits up to `max_standby_streaming_delay` (30 s by default) for that query, then cancels it with "canceling statement due to conflict with recovery". Staff reports that run long will meet that error; the fix is to make them shorter ([[backend/frameworks/net-http/03-designing-the-api-properly/020-indexes-and-query-plans-1|Indexes and Query Plans 1]] and 2's indexes), not to make the replica wait forever.

## Step 7: if the primary dies
<!-- bite: b0c642e4-86b9-467f-9ee9-2b5420a1bb86 -->

The replica can't take writes, so customers can browse but not order. To recover:

1. **Make sure the old primary is really gone**, and stays gone. Two primaries accepting writes ("split brain") is far worse than a few minutes of downtime.
2. **Promote the replica**: `SELECT pg_promote();` on it. It stops replaying and starts accepting writes.
3. **Point the API at it**: rewrite `secrets/api_database_url` (and the worker's file) with the replica service now primary, and run `ops/roll.sh api-1 api-2 api-3` ([[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]]), and restart the worker.
4. **Build a new replica** from it with `pg_basebackup`, as in step 2. The old primary never rejoins as it was.

Writes from the last moment before the crash that hadn't reached the replica are lost: that's the price of asynchronous replication. Postgres can make commits wait for the replica (`synchronous_standby_names`), which loses nothing, but every write then waits for two servers, and **stops** if the replica is down. Mama Put stays asynchronous, writes this procedure in `RUNBOOK.md`, and practises it once on staging. Managed Postgres services and tools like Patroni do these steps automatically; that's much of what you pay them for.

## The Go in this lesson
<!-- bite: b6dbf27f-4f39-4668-89f8-2551036a6c69 -->

1. **Two `*pgxpool.Pool`s are the same type**: `For` returns either, and a store cannot tell — or care — which server answered, until a transaction pins it to the primary.
2. **`atomic.Bool` (`replicaOK`)**: the lag goroutine sets it, every request reads it; no lock needed for one word.
3. **`context.WithoutCancel`**: `markFresh` writes after the handler returns, when the request's context may already be cancelled by the client going away; `WithoutCancel` keeps its values (the identity) and drops the cancellation, with a fresh 2-second timeout of its own.
4. **`time.NewTicker` with `ctx.Done()`**: the 2-second lag loop, stopping when the program stops.

## Your project so far
<!-- bite: 2c069750-40b1-48cd-afb1-40c5aeb0452d -->

```text
mama-put/
├── compose.yaml                         ← + postgres-replica (pgreplica volume); primary gets max_slot_wal_keep_size
├── deploy/
│   ├── postgres-replication.sh          ← NEW: the replicator role and its pg_hba line
│   └── api.env                          ← DATABASE_READ_URL_FILE (the replica, same app user)
├── RUNBOOK.md                           ← NEW: promoting the replica
├── DECISIONS.md                         ← which reads go where
└── internal/
    ├── config/                          ← ReadDatabaseURL (optional)
    ├── db/pools.go                      ← NEW: Write and Read pools, For, the 2 s lag check, db_replica_lag_seconds
    └── http/fresh.go                    ← NEW: markFresh, 5 s per customer
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 5dd40bdd-a5c4-49b8-99d1-876d65875f48 -->

1. **Sending every read to the replica.** A read that decides a write (a payment's state, a limit) must see the latest data.
2. **Forgetting the customer who just wrote.** Their next read must come from the primary, for a short window.
3. **Trusting a replica that's fallen behind.** Measure the lag, and stop using it past your window.
4. **A replication slot with no limit.** A dead replica fills the primary's disk and stops every write.
5. **Promoting without fencing the old primary.** Make sure it can't come back as a second primary.

## Check your understanding
<!-- bite: 4176dafe-f355-49ad-b165-60ba1879c561 -->

Try each one before you open the answer.

1. <!-- q: mcq id="acf8937d" -->
   Mama Put's rules: a customer who wrote in the last 5 s reads from the primary, and the replica is used only while it is less than 5 s behind. Tunde places an order at 13:00:00 and reloads his orders at 13:00:03. The replica is 0.4 s behind. Where does his read go?

   - [x] The primary, because he wrote 3 s ago
   - [ ] The replica, because it is only 0.4 s behind
   - [ ] The replica, because "My orders" is a replica route
   - [ ] Either, chosen at random

   <details><summary>Answer</summary>

   The primary. His `fresh:` key lives for 5 seconds after his order, and 3 seconds have passed. The replica's small lag doesn't matter: the fresh rule is checked first.

   </details>

2. <!-- q: mcq id="5010e9b9" -->
   Which of these reads must always go to the primary?

   - [x] Checking a payment's state before marking an order paid
   - [ ] Showing the menu
   - [ ] A staff report of last week's sales
   - [ ] A dish's details page

   <details><summary>Answer</summary>

   The payment check. It's read in order to decide a write, so an old copy could mark an order paid twice or not at all. The menu, a week-old report and a dish page are fine a moment old.

   </details>

3. <!-- q: open id="6f8cf690" -->
   The replica's server was deleted by mistake last week, and its replication slot is still on the primary. What happens to the primary over the following days, with and without `max_slot_wal_keep_size=10GB`?

   <details><summary>Answer</summary>

   The slot tells the primary to keep WAL until `replica_1` has received it, which never happens. Without the limit, WAL piles up until the disk is full, and then the primary can't write: every order fails. With the limit, once 10 GB is kept the slot is given up and the WAL is removed as normal; the only cost is that a future replica needs a fresh `pg_basebackup`.

   </details>

4. <!-- q: exact id="1e8540c5" answer="0" -->
   On the replica, `pg_last_wal_receive_lsn()` equals `pg_last_wal_replay_lsn()`, and the last transaction it replayed was 40 minutes ago, because nobody has ordered since. What lag in seconds does Mama Put's check report?

   <details><summary>Answer</summary>

   0. The replica has replayed everything it received, so it's caught up. Without that first test, the check would say 2,400 seconds and stop using a replica that's perfectly up to date, just because the shop is quiet.

   </details>

5. <!-- q: open id="e01d34aa" -->
   The primary has died. Why must you make sure it stays off before running `pg_promote()` on the replica?

   <details><summary>Answer</summary>

   If the old primary comes back while the replica has been promoted, there are two primaries accepting writes. Orders and payments then go to whichever one each copy reaches, and the two databases disagree in ways that can't be merged automatically ("split brain"). A few minutes of downtime is much cheaper than that.

   </details>

## Practice
<!-- bite: 3f970428-53bf-40f1-b271-05c2f5d92b10 -->

1. Add the `replicator` role and `postgres-replica`, and check `pg_stat_replication` shows `streaming`.
2. Add the two pools, `Pools.For`, the table in `DECISIONS.md`, and `true` for primary-only on the deciding reads.
3. Add `markFresh` and the lag check, with its gauge and alert.
4. Write `RUNBOOK.md` and practise it: stop the primary, promote the replica, point the API at it, then build a new replica.

**Done when** `SELECT pg_is_in_recovery()` is `true` on the replica and writes to it fail; under k6's lunch rush most reads show on the replica in `pg_stat_statements`; an order followed at once by "My orders" always shows the new order; pausing replay with `SELECT pg_wal_replay_pause()` on the replica moves all reads to the primary within about 7 seconds (5 s of lag plus one 2-second check); and you've promoted a replica once, following only `RUNBOOK.md`.

## Before moving on
<!-- bite: 0481e77d-6725-4e9e-9520-365b96bbbddd -->

Reads now have a second home: a replica that streams every change, rules for which reads may use it, a 5-second promise to anyone who just wrote, and a lag check that stops using it when it can't keep up. You also know, in writing, what to do on the day the primary dies.

Some tables grow forever, though, and a replica copies them too. The outbox gains a few hundred thousand events every quarter, and CQRS 2's monthly job moves the old ones by copying them row by row into `event_archive` and deleting them. What if a whole month could move at once, without copying anything?

**Next:** [[backend/frameworks/net-http/08-production/092-read-replicas-and-partitioning-2|Read Replicas and Partitioning 2: One Table a Month]]. A partitioned outbox, months moved by detaching them, and the rules partitioning brings with it.

## Related
<!-- bite: 042712a8-36c2-4750-ac57-f9b2233cf20e -->

- [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] in the core: a second database that copies the first
- [[backend/06-data-modelling/08-read-replicas-2/index|Read Replicas 2]] in the core: routing reads, and when the primary dies
- [[backend/frameworks/net-http/08-production/090-scaling-out-2|Previous: Scaling Out 2]]

## About this lesson
<!-- bite: d13511e7-0e83-4e97-919c-73de863d7fb0 -->

- **Not run yet:** written on 2026-12-12 from [[backend/frameworks/express/08-production/090-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1 in Express]] in Go; not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 91, part 1 of 2 on read replicas and partitioning, in [[backend/frameworks/net-http/index|net/http]]. Covers asynchronous streaming replication, a `replicator` role with only replication rights, a Compose replica made by `pg_basebackup -R -X stream -C -S`, replication slots and `max_slot_wal_keep_size`, two pgxpools and `Pools.For`, which reads may be a moment old (and which decide writes), read-your-own-writes with a 5-second `fresh:` key in Redis, a lag check that treats a caught-up idle replica as 0 and stops using it at 5 s, query cancellation on the replica, and promoting the replica by hand with fencing, synchronous replication as the trade-off.
- **History:** the token-version row of the routing table relies on [[backend/frameworks/net-http/08-production/084-breaking-it-on-purpose-1|Breaking It on Purpose 1]]'s session ending.
