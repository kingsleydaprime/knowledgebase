---
id: 639c01e1-f7bc-4f1a-9c1a-976c9835bfe9
---

# Scaling Out 2: Everything That Assumed One Copy

**A copy is stateless when any answer it gives is the same whichever copy produced it — all durable state lives outside the process (Postgres, Redis, object storage), and in-process memory is either a cache (rebuildable) or a counter (per-process by design).**

## Before you start
<!-- bite: 45c155a8-af53-4bb1-8409-dcd21613f7b0 -->

You should have three API copies behind the gateway from [[backend/frameworks/flask/08-production/088-scaling-out-1|Scaling Out 1]], the metrics registry from [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]], the shared Redis limiter from [[backend/frameworks/flask/05-what-real-products-need/045-caching-2|Caching with Redis 2]], and the per-process pools from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

After this lesson you will be able to:

1. Scrape every copy's metrics separately and aggregate correctly: sum totals, worst-process health, bucket-combined percentiles.
2. Count this stack's real connection budget — recomputed from its gunicorn workers and pools, not borrowed numbers — and set `DB_POOL_MAX` from it.
3. Move photos to object storage behind the existing store shape, and say which per-process state is fine and why.

## What "stateless" really means
<!-- bite: 7e1f5e2a-a5ee-475d-8b80-fd07847e454e -->

Three API copies work. But Prometheus scrapes one name and sees a different copy each time, Postgres has 100 connections total, photos live on one disk, and notifications' gRPC client pins one address. So what breaks next, and what turns out to be fine per-process after all? Scaling Out 1 got the request path stateless. This lesson audits the rest: the places where "one process" was silently load-bearing — and in Flask, "one process" was never quite true anyway, because one copy already ran four gunicorn workers.

This is part 2 of 2. Metrics, connection budget, photos, the per-process audit, gRPC balancing, and measuring again.

## Where we stopped
<!-- bite: 55ba4ca5-f993-40d6-8e97-280ade2d7a1e -->

Three copies serve behind the gateway. But Prometheus still scrapes `api:8000` — one name, twelve registries taking turns (three copies times four gunicorn workers, each with its own hand-rolled registry from Observability 2). The copies each hold pools nobody budgeted *per worker*. Photos are files on a volume three containers happen to share. And every assumption baked into "the process" is now multiplied by twelve, some harmlessly, some not.

## Think of it like this
<!-- bite: 90ab8bbf-329d-4c55-a728-b3733c0a53c8 -->

Three branches of Mama Put share one john: the central gas supply (Postgres connections), one set of house rules (metrics), and a shared storeroom (photos). Each branch can cook alone, but the storeroom key, the gas meter reading, and who counts the day's sales all assumed one branch. When the second branch opens, the arguments move to those shared things — not to the cooking.

**Where the picture stops working.** Branches share a storeroom by walking over. Copies share nothing by default: each process has its own memory, its own counters, its own disk view. Every shared thing must be *chosen* — a database, a Redis, a bucket — and everything not chosen stays per-process. The audit in Step 4 is deciding which is which, on purpose.

## Terms used in this lesson
<!-- bite: b6d92da2-f6a2-4def-8bb6-e9a85ce0ad5a -->

1. **Instance label**: This is Prometheus's per-target label, identifying which copy a series came from — the thing that breaks naive `rate()` math when scrapes alternate copies. In this subject each series also carries its worker process's pid, because a copy is four processes.
2. **Connection budget**: This is the arithmetic that keeps Σ pools under Postgres's `max_connections` minus its superuser reserve, with headroom for incident `psql` sessions.
3. **Object storage**: This is S3-shaped storage (put/get by key) — MinIO locally, S3/R2 in production — replacing the shared filesystem volume.
4. **Round-robin (gRPC)**: This is gRPC's client-side load balancing policy over a `dns:///` target: pick_first's alternative that spreads calls across resolved addresses.

## Step 1: metrics from every copy (and every worker)
<!-- bite: 7f93c13e-c9dd-43c8-a4b6-d32a18ba58ca -->

`ops/prometheus.yml` scrapes `api:8000` (this subject serves `/metrics` on the app's own port, as Observability 2 built it — there is no internal metrics port here, and the gateway still refuses `/metrics` outright). With three copies under that name, each scrape reaches **whichever copy DNS returned first, handled by whichever of its four workers gunicorn hands it to**. Each of the twelve processes counts only the requests it served, so Prometheus sees twelve different counters taking turns.

When a counter goes down, Prometheus assumes the process restarted and counts the new value as all new. So the rate is nonsense, and the SLO alerts from SLOs and Chaos 1 fire on traffic that never happened. The flatline version is quieter and just as wrong:

![Scraping the alias reaches a different copy each time: every copy served 600 more requests in the window, so three alias scrapes all read 600 for that window and the rate looks flat at zero, while scraping each copy separately and summing the per-process registries gives the true 1,800.](../../../images/fl11b-metrics-scrape.svg)

Two changes fix it. First, let Prometheus discover the copies the same way the gateway does, through DNS, and scrape each one; and have each registry render its worker's pid as a label (one line in the hand-rolled renderer from Observability 2: `pid=str(os.getpid())` on every series, so a worker's own counter is recognisable across scrapes):

```yaml
scrape_configs:
  - job_name: api
    scrape_interval: 15s
    dns_sd_configs:
      - names: [api]
        type: A
        port: 8000
        refresh_interval: 15s
```

Now every series carries `instance` (the copy) and `pid` (the worker). That changes how to read them:

1. **Totals add everything up**: `sum(rate(http_request_duration_seconds_count{job="api"}[5m]))` — or rather `sum without (instance, pid) (rate(...))` in the SLO recording rules, so burn-rate alerts see the whole service.
2. **Health looks at the worst process**: the thread-occupancy alert from Profiling becomes `max by (instance, pid) (worker_threads_in_use)`, because one worker pinned at its thread count is a real problem even when the fleet mean looks fine.
3. **Percentiles are combined from buckets, never averaged**: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`, summed across instances and pids first. Averaging twelve p95s gives a number that isn't the p95 of anything.

## Step 2: counting database connections — this stack's budget, recomputed
<!-- bite: f4f34759-33f9-4445-afb3-bebe60aa5e52 -->

No borrowed numbers, and here the sibling subjects' arithmetic genuinely does not transfer. Their pools are per *copy* (one process each). Ours are per *gunicorn worker process*: Data with PostgreSQL 2's pool caps at `max_size=10` **in one process**, and one copy runs four workers, so a single copy could already open 40 connections. Three copies at that cap would need 120 — over the limit before the worker and notifications connect at all. The old per-process 10 was a laptop number; production needs its own.

Count what this subject actually runs, with the pool cap this lesson sets:

| Process | Workers | Pool cap each | Postgres |
|---|---|---|---|
| Each API copy | 4 gunicorn workers | 3 (`DB_POOL_MAX`) | primary |
| Worker (`worker.py`, one process) | 1 | 5 (its own `DB_POOL_MAX` in Compose) | primary |
| Notifications (one copy) | 2 gunicorn workers, pinned here | 3 | primary (its own database, **same server** — counts toward the same `max_connections`) |
| Gateway | 4 | 0 | no Postgres pool at all (Redis only) |
| Migrate (one-shot, transient) | 1 process | a few | primary, briefly |

Why 3 per worker? Each worker has 4 threads (Production Config and Docker 1's `-w 4 --threads 4`), and most requests touch Postgres briefly: a cap of 3 lets three threads query at once while the fourth waits, bounded, for the first returned connection. Why notifications at 2 workers? Its load is receipts and deliveries, not the lunch rush; the Dockerfile shape from Production Config and Docker 2 left the count unstated, and this lesson pins it so the budget below is checkable.

Postgres allows 100 connections by default and keeps 3 for its superuser, leaving **97 usable**. Each API copy uses at most 4 × 3 = **12**. Three copies use 3 × 12 + 5 + 6 = **47**. Seven copies use 7 × 12 + 11 = **95** — under, but with nothing left for incident `psql`. An eighth would need 8 × 12 + 11 = **107 > 97**: its pools simply cannot all connect. It fails readiness, gets no traffic (Scaling Out 1's rule), which is the safe way to fail — but only if you did this arithmetic *before* the eighth copy existed. (All of it is asserted in this batch's diagram script from the worker and pool counts above, not carried over from any sibling.)

## Seeing the budget
<!-- bite: 0113bd31-a0f0-4cc6-bf12-8e52ef4f0f41 -->

This stack's numbers, counted from its real workers and pools.

![Postgres allows 100 connections and keeps 3 for its superuser, leaving 97 usable: each API copy at most uses 12 from its four gunicorn workers at a pool cap of 3 each, so three copies use 36, plus the worker at 5 and notifications at 6, which is 47 in all, and seven copies use 95 while an eighth would need 107, more than there are.](../../../images/fl11b-budget.svg)

Three changes make the budget a live thing instead of a paragraph:

1. **Pool size is a setting**: `DB_POOL_MAX` in Production Config and Docker 1's `Settings` (default 10 for a laptop, set to 3 for gunicorn services and 5 for the worker in Compose), passed to `create_pool(max_size=settings.db_pool_max)` in every app, with the budget written next to it in `.env.example`: `# copies x 4 workers x DB_POOL_MAX + worker 5 + notifications 6 must stay under 97`.
2. **The budget is a metric**: each process exports its pool's checked-out count as a gauge (`db_pool_in_use`, set at scrape time from this process's pool), and a recording rule sums it across instances and pids. An alert fires when the sum passes 80 — 80% of the 100 default — well before 97 becomes a refusal.
3. **More copies don't mean more connections.** If you need more than seven copies, put **PgBouncer** in transaction mode between the copies and Postgres: hundreds of client connections share a few dozen real ones. It has costs (session settings and `LISTEN` don't survive between transactions — remember Real-time Updates 1's dedicated connection), which is why Mama Put doesn't need it yet.

## Step 3: photos off the disk
<!-- bite: e47e5dff-74d6-4057-9c16-cf418c4d73ad -->

Security 2 saved dish photos in a Docker volume, and Production Config and Docker 3 warned this was the first thing to change. With three copies **on one server**, all three mount the same volume, so photos still work. On two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one is missing on the other.

So photos move to object storage now, while it's easy. The store keeps the shape Security 2's upload code already implies — check the magic bytes, make a random name, then store — behind a sync protocol:

```python
from typing import Protocol


class PhotoStore(Protocol):
    def put(self, name: str, body: bytes, content_type: str) -> None: ...

    def get(self, name: str) -> tuple[bytes, str] | None: ...
```

The implementation choice, stated aloud and opposite to the async sibling's: **boto3, called directly on the request thread**. Threaded Flask has no event loop to block and no thread-hop to apologise for — a photo put is one bounded blocking call (client timeouts set in its config), and the thread it parks is already counted in Profiling's occupancy gauges. boto3 is also the SDK every S3-shaped store speaks to, MinIO included (`PHOTO_STORE_URL`, `PHOTO_BUCKET`, keys in `.env`). `FilePhotoStore` keeps the old behaviour for tests. `save_photo` from Security 2 still checks the magic bytes and makes the random name; only the last line changes, from writing a file to `store.put(...)`. The read route goes through the same store and stays **undocumented** (the Paystack-webhook precedent), so the flasgger pin does not move: it stays **63**. It answers with `Cache-Control: public, max-age=31536000, immutable` — the names are random and never reused, so a phone may keep a photo forever. The old files move across once, with MinIO's client: `mc mirror ./photos local/dish-photos`. See [[devops/minio-guide|MinIO]] for running it.

## Step 4: what's fine as it is, and why
<!-- bite: f7de71aa-2f33-4765-9038-3fd9d85f0623 -->

The rest of Mama Put's memory stays per-process, on purpose. The test for each: does any customer get a wrong answer because there are twelve processes?

1. **Rate limits and the login guard**: *already shared, and that was the point of Caching with Redis 2.* The composition root wires the Redis-backed limiter (one Lua `INCR`) and the login guard onto it whenever `QUEUE_REDIS_URL` is set, which every Compose service has. The in-process fallback buckets from Security 1 survive only for runs with no Redis configured — and there they would silently multiply: twelve processes each allowing their own 600 per 900 seconds. Verdict: fine in every real deployment, *because* the env var is set; treat a production run without it as a misconfiguration, not a fallback.
2. **Single-flight caches** (Caching with Redis 1): the lock-and-`Event` guard is per process, so a cold menu key can be loaded once *per process* — up to twelve Postgres loads for the same key at the same instant, each thread waiting only inside its own process. Correctness is unaffected (every load stores the same generation-versioned value in the shared Redis), and the herd is bounded by the process count, paid once per cold key. Harmless, and now honestly costed.
3. **`LocalCache` for short links** (Short Links 2): each process keeps its own, lock-guarded. A just-disabled link may keep redirecting until each process's entry expires — still at most its TTL in *every* process. A hot link costs up to twelve Postgres reads instead of one. Harmless.
4. **The circuit breakers** (Calling Safely 2): each process opens its own Paystack breaker after its own failures. Paystack may see a few half-open trials instead of one. Harmless.
5. **Click counts written behind** (Short Links 2): each process flushes its own buffer once a second, so up to twelve statements a second instead of one, and a crash loses at most one second of *that* process's clicks. Fine — the flush loop is per web process by design (Short Links 2 rejected `worker.py` for exactly this reason).
6. **The worker loops** (Background Jobs 1, the outbox sender from Payments and Webhooks 3, the saga runner from Sagas 1): these run in `worker.py`'s threads and claim their rows with `FOR UPDATE SKIP LOCKED`. That claim is what makes them safe to run in several processes at once: each row is claimed by exactly one runner, the others skip it. So a second `worker.py` beside the copies — or two, later on Kubernetes — duplicates nothing but idle polling. Loops that do *not* claim rows (the per-process flush above, consumer groups from Splitting Out 3, which are server-side by design) stay per-process on purpose.
7. **Metrics counters themselves**: per-process by design (Step 1 aggregates them correctly); the gateway's in-flight counts are per-gateway-*process* views, and picking is still correct because every gateway process sees all three API copies' readiness.

Each passes the test: no customer gets a wrong answer because there are twelve processes. The ones that needed sharing (limits, caches' values, claims) were already shared before copies arrived — that is why Scaling Out 1 was short.

## Step 5: gRPC and the next single door
<!-- bite: fe0880b1-49bd-4611-8de0-edf53d51110e -->

**Notifications calls the API over gRPC at `api:50051`.** Each API copy runs its own sync gRPC server beside Flask (gRPC 1), and the sync channel's default policy is pick_first: one connection to one copy, forever. One option makes it round-robin across every resolved address:

```python
channel = grpc.insecure_channel(
    "dns:///api:50051",
    options=(("grpc.lb_policy_name", "round_robin"),),
)
```

Round robin is fine here: the calls are short and few, and gRPC drops a copy whose connection fails. (Unlike the gateway's fewest-in-flight, round robin doesn't notice a *slow* copy — acceptable for GetContact/GetDish at this volume; revisit if a copy's slowness ever shows up in the contact-call histogram.) This option spelling is written-not-run in this lesson — no grpcio wheel was available to the author offline — and it is queued live (see About this lesson).

**The gateway is now the one door.** Three API copies don't help if the gateway in front of them stops. In development one gateway container (still four gunicorn workers of its own) is fine. In production (CI and Deployment 2) Caddy runs in front of **two** gateway copies, and balances them with the same ideas: health checks, least busy, and drain before stopping.

## Step 6: measure it again
<!-- bite: cbb7727e-2b30-4fec-a120-227cf015e18b -->

Run Load Testing 2's breakpoint test again with three copies. Don't expect exactly three times one copy's breakpoint: the copies share one Postgres, one queue Redis and one server's cores — twelve worker processes contending for the cores their GILs can use, one core each at most, however many threads park on database waits. Write in `RESULTS.md` the new breakpoint and **what broke first** this time, reading thread occupancy *per worker process* (Profiling's first cliff signal), not fleet means. If it's Postgres (pool waits, `pg_stat_activity` saturation), more API copies won't help; that's what read replicas, next, are for.

## The Python in this lesson
<!-- bite: 4914c4af-1d1c-463f-9494-add2ec2f45a7 -->

1. **DNS service discovery in Prometheus plus a pid label**: per-target `instance` from DNS, per-process `pid` from the renderer — the scrape-side mirror of the gateway's `getaddrinfo`, extended for gunicorn's workers.
2. **`sum without (instance, pid) (rate(...))`**: aggregation across copies *and* workers happens in the query, not by averaging per-process numbers. Percentiles sum *buckets*, never p95s.
3. **`DB_POOL_MAX` per process, budgeted in Compose**: the pool cap is a setting, and the arithmetic that bounds it (workers × cap × copies + worker + notifications < 97) is written beside it in `.env.example` where a person changing it will see it.
4. **Sync boto3 on the request thread**: chosen *because* threaded Flask has no loop to protect; the call blocks one counted thread under explicit timeouts, which is this runtime's honest price for network I/O, paid everywhere else already (Redis, Postgres, httpx).
5. **`dns:///api:50051` with `grpc.lb_policy_name=round_robin`**: the sync channel's DNS resolver returns every copy's address and the named policy spreads calls over them, replacing pick_first's one-copy pin. (Written-not-run; queued live.)

## Your project so far
<!-- bite: 7ed91f31-6bd9-451a-b192-318d2f3b4550 -->

```text
mama-put/
├── compose.yaml                  ← + minio (with a volume); api copies get PHOTO_STORE_URL/PHOTO_BUCKET
├── .env.example                  ← DB_POOL_MAX (3 gunicorn / 5 worker) and the connection budget beside it
├── ops/
│   ├── prometheus.yml            ← dns_sd_configs per copy; SLO rules sum without (instance, pid)
│   └── rules/slo.yml · alerts.yml ← sum without (instance, pid); max by (instance, pid) occupancy; pool budget alert at 80
├── api/
│   ├── app/shared/config.py      ← DB_POOL_MAX added (budget comment beside it)
│   ├── app/shared/metrics.py     ← registry renders pid label; db_pool_in_use gauge per process
│   └── app/photos/store.py       ← NEW: PhotoStore protocol; S3 (boto3) + File impls
└── notifications/                ← gRPC channel: dns:///api:50051 round-robin
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 6b097c1a-a758-4b35-96e9-56d301fa33d2 -->

1. **Scraping the alias.** One name, whichever copy and worker DNS returns: rates read as restarts or flatlines, SLO alerts fire on phantom traffic. Discover per copy, label per pid; aggregate in queries.
2. **Averaging percentiles.** Twelve p95s averaged is a number that means nothing. Sum buckets, then quantile.
3. **Unbudgeted pools — per worker.** The sibling subjects count pools per copy; here every gunicorn worker is a claim on the same 97. Count all twelve processes — worker and notifications included — before adding copy eight.
4. **Photos on a volume, forever.** Works on one server, silently halves on two. Object storage behind the store protocol, now, while it's easy.
5. **pick_first gRPC.** One copy takes every call forever. `dns:///` round-robin, or the gateway's trick doesn't extend to gRPC.
6. **Trusting the in-process limiter fallback in production.** It multiplies the allowance by the process count. `QUEUE_REDIS_URL` set on every service is what makes Step 4's verdict true.

## Check your understanding
<!-- bite: fcfe6a08-b047-4f38-bdbd-5bb42b7e025b -->

Try each one before you open the answer.

1. <!-- q: exact id="179ee500" answer="47" -->
   Three API copies (4 workers each, pool cap 3 per worker) plus the worker (5) plus notifications (2 workers × 3): how many Postgres connections at most, against 97 usable?

   <details><summary>Answer</summary>

   47 (3 × 4 × 3 + 5 + 6). The gateway uses none. Seven copies would use 95 — leaving almost nothing for incident `psql` — and an eighth needs 107 > 97, so its pools can never all connect (which readiness then hides from traffic, the safe failure).

   </details>

2. <!-- q: open id="9709bf32" -->
   Prometheus scrapes `api:8000` through the alias and a window's rate reads flat at zero while traffic clearly flowed. Artefact or outage? Why?

   <details><summary>Answer</summary>

   Artefact. Each scrape lands on a different copy and worker process; if every process served the same increase, every reading is equal and the rate is zero — and when readings differ, drops read as restarts. DNS-based scraping per copy with per-pid series, summed in the query, fixes both.

   </details>

3. <!-- q: mcq id="2f276d89" -->
   Averaging the copies' p95 latencies into one number is wrong because:

   - [x] Percentiles don't average — the combined p95 must be computed from summed histogram buckets (`sum by (le)`)
   - [ ] Prometheus forbids it
   - [ ] Copies may have different clocks
   - [ ] The average is always too high

   <details><summary>Answer</summary>

   A percentile of a union isn't a function of the parts' percentiles. `histogram_quantile(0.95, sum by (le) (rate(_bucket[5m])))` sums the buckets across copies and workers first, then takes the quantile of the true combined distribution.

   </details>

4. <!-- q: exact id="d46c4da7" answer="7" -->
   With 12 connections per API copy at most and 11 used by worker plus notifications, against 97 usable, what is the maximum number of API copies?

   <details><summary>Answer</summary>

   7 (floor((97 − 11) ÷ 12) = 7, using 95; an eighth copy needs 107 total > 97). That's also the ceiling the Kubernetes autoscaler inherits in Kubernetes and Terraform 2 — derived here, recomputed there for its replica counts.

   </details>

5. <!-- q: gap id="6541761b" answers="put|get" -->
   Photo routes stay unchanged because storage sits behind a protocol whose operations are `___` and `get`.

   <details><summary>Answer</summary>

   `put` (and `get`): `PhotoStore.put(name, body, content_type)` / `get(name)`. The boto3 implementation and the file implementation satisfy the same sync protocol, so the magic-byte checks and random naming from Security 2 never moved.

   </details>

## Practice
<!-- bite: e12a19de-938c-4a7c-a3cd-fc56ed018f84 -->

1. Switch Prometheus to `dns_sd_configs` for the api job, add the pid label to the registry render, and update the SLO recording rules to `sum without (instance, pid)` with occupancy as `max by (instance, pid)`.
2. Add `DB_POOL_MAX` to settings and Compose (3 for the gunicorn services, 5 for the worker), export the pool gauge, add the budget alert at 80, and move photos to MinIO behind `PhotoStore` (`mc mirror` the old files).
3. Point notifications' gRPC channel at `dns:///api:50051` round-robin and verify calls land on multiple copies.

**Done when** rates stay sane across scrapes (no phantom restarts, no flatlines); the budget alert fires when you artificially lower Postgres `max_connections` in staging; a photo uploaded via api-1 downloads via api-2; `GetContact` logs show multiple copies answering; and Load Testing 2's breakpoint re-run records the new limit and what broke first.

## Before moving on
<!-- bite: 12aaad86-46ec-49e9-9daf-911823b6120d -->

Every one-copy assumption has been audited: metrics discover per copy and per worker, connections are budgeted at 47 of 97, photos live in a bucket, gRPC round-robins, and the per-process state that remains is shared where it must be (limits, claims) and per-process on purpose elsewhere, with reasons.

The budget also says where the ceiling is: seven copies at most, all reading and writing one Postgres that is now the shared bottleneck. Part 7's first lessons give reads their own database — carefully, because a moment-old read next to a write is its own class of bug.

**Next:** [[backend/frameworks/flask/08-production/090-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1: A Second Database for Reads]]. A streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it.

## Related
<!-- bite: 4fd1c2b7-7d4d-4c74-afc7-48da6838ceab -->

- [[backend/frameworks/flask/08-production/088-scaling-out-1|Previous: Scaling Out 1]]
- [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]] — the registry whose buckets and pid Step 1 aggregates
- [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — where the per-process pool cap came from

## About this lesson
<!-- bite: 024e9d89-ea3e-4792-8371-1d1710e4e1ad -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/089-scaling-out-2|Scaling Out 2]] in Flask idiom, and not run. Adaptations pinned: metrics discovery is Prometheus DNS-based service discovery per copy on this subject's app port 8000 (no internal metrics port exists here), with the hand registry rendering a per-worker `pid` label and aggregation restated for twelve processes — totals summed `without (instance, pid)`, health as worst-process (`max by (instance, pid)`) thread occupancy, percentiles from summed buckets, never averaged; the connection budget is **recomputed from this subject's real shape and differs from every sibling's**: pools are per gunicorn worker (012's per-process cap × `-w 4` from 085/086), the old cap of 10 per worker would need 120 at three copies, so this lesson sets `DB_POOL_MAX=3` per worker (12 per copy), worker process 5, notifications pinned at 2 workers × 3 — 47 of 97 at three copies, a seven-copy Compose ceiling, alert at 80, all asserted in `scripts/diagrams/flask_batch11b.py`; photos move behind a sync `PhotoStore` protocol to **boto3 called directly** (threaded Flask pays no loop-blocking cost for it, the opposite justification from the async sibling's aioboto3, stated aloud), the read route undocumented so the pin stays **63**; the audit verdicts are stated per item — the Redis limiter and login guard already shared since 045 (fallback is per-process and would multiply allowances twelvefold if Redis were unconfigured), single-flight caches per process (bounded twelve-way herd on a cold key, values shared), `SKIP LOCKED` worker loops already safe in several processes. Live risks queued: boto3/MinIO `put`/`get` against the installed boto3 (no wheel offline at authoring), psycopg pool-stats gauge surface, the sync gRPC `round_robin` channel option, DNS-discovery target churn under Compose alias changes, and per-pid series behaviour under gunicorn worker rotation.
- **Level:** Advanced. Lesson 89, part 2 of 2 on scaling out, in [[backend/frameworks/flask/index|Flask]]. Covers per-copy and per-worker metrics discovery and correct aggregation, this stack's recomputed Postgres connection budget (47 of 97 at three copies, seven-copy ceiling) as a setting and an alert, photos in object storage behind a sync protocol (boto3), the per-process audit (what stays local and why), gRPC round-robin over `dns:///`, and re-measuring the breakpoint.
