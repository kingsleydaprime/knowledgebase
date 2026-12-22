---
id: 8e42498b-1f75-448a-ac6d-11bbc5da227b
---

# Scaling Out 2: Everything That Assumed One Copy

**A copy is stateless when any answer it gives is the same whichever copy produced it — all durable state lives outside the process (Postgres, Redis, object storage), and in-process memory is either a cache (rebuildable) or a counter (per-copy by design).**

## Before you start
<!-- bite: 59febc2d-cd69-46ef-b4c2-d3c2707d58c4 -->

You should have three API copies behind the gateway from [[backend/frameworks/fastapi/08-production/088-scaling-out-1|Scaling Out 1]], the metrics endpoint from [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]] (internal port 9464), and the connection pools as built in Data with PostgreSQL 2 (`max_size=10` per process).

After this lesson you will be able to:

1. Scrape every copy's metrics separately (DNS service discovery) and aggregate correctly: sum totals, worst-copy health, bucket-combined percentiles.
2. Count this stack's real connection budget — recomputed from its actual pools, not borrowed numbers — and set `DB_POOL_MAX` from it.
3. Move photos to object storage behind the existing store interface, and say which per-copy state is fine and why.

## What "stateless" really means
<!-- bite: 856b4c86-78a7-405e-b755-6929d07d5920 -->

Three API copies work. But Prometheus scrapes one name and sees a different copy each time, Postgres has 100 connections total, photos live on one disk, and notifications' gRPC client pins one address. So what breaks next, and what turns out to be fine per-copy after all? Scaling Out 1 got the request path stateless. This lesson audits the rest: the places where "one process" was silently load-bearing.

This is part 2 of 2. Metrics, connection budget, photos, the per-copy audit, gRPC balancing, and measuring again.

## Where we stopped
<!-- bite: cf7cfa04-9e35-434d-b99a-630319a0d19c -->

Three copies serve behind the gateway. But Prometheus still scrapes `api:9464` — one name, three counters taking turns. The copies each hold a 10-connection pool nobody budgeted. Photos are files on a volume three containers happen to share. And every assumption baked into "the process" is now multiplied by three, some harmlessly, some not.

## Think of it like this
<!-- bite: d8559baf-c789-4419-b112-da080b8e94a3 -->

Three branches of Mama Put share one john: the central gas supply (Postgres connections), one set of house rules (metrics), and a shared storeroom (photos). Each branch can cook alone, but the storeroom key, the gas meter reading, and who counts the day's sales all assumed one branch. When the second branch opens, the arguments move to those shared things — not to the cooking.

**Where the picture stops working.** Branches share a storeroom by walking over. Copies share nothing by default: each has its own memory, its own counters, its own disk view. Every shared thing must be *chosen* — a database, a Redis, a bucket — and everything not chosen stays per-copy. The audit in Step 4 is deciding which is which, on purpose.

## Terms used in this lesson
<!-- bite: 5142bec0-b33e-4acd-81a3-faed36a52fa4 -->

1. **Instance label**: This is Prometheus's per-target label (`instance="172.18.0.7:9464"`), identifying which copy a series came from — the thing that breaks naive `rate()` math when scrapes alternate copies.
2. **Connection budget**: This is the arithmetic that keeps Σ pools under Postgres's `max_connections` minus its superuser reserve, with headroom for incident `psql` sessions.
3. **Object storage**: This is S3-shaped storage (put/get by key) — MinIO locally, S3/R2 in production — replacing the shared filesystem volume.
4. **Round-robin (gRPC)**: This is gRPC's client-side load balancing policy (`dns:///api:50051` + round_robin): pick_first's alternative that spreads calls across resolved addresses.

## Step 1: metrics from every copy
<!-- bite: f8b40307-40d8-4031-975a-b9ebce7524de -->

`ops/prometheus.yml` still scrapes `api:9464`. With three copies under that name, each scrape reaches **whichever copy DNS returned first**. Each copy counts its own requests, so Prometheus sees three different counters taking turns: scrape sees 1,000, then 430, then 760 — which looks like a restart and an increase of 760 when the real increase was 180.

When a counter goes down, Prometheus assumes the process restarted and counts the new value as all new. So the rate is nonsense, and the SLO alerts from SLOs and Chaos 1 fire on traffic that never happened.

The fix is to let Prometheus discover the copies the same way the gateway does, through DNS, and scrape each one:

```yaml
scrape_configs:
  - job_name: api
    scrape_interval: 15s
    dns_sd_configs:
      - names: [api]
        type: A
        port: 9464
        refresh_interval: 15s
```

Now every series carries an `instance` label, one per copy. That changes how to read them:

1. **Totals add the copies up**: `sum(rate(http_requests_total{job="api"}[5m]))` — or rather `sum without (instance) (rate(...))` in the SLO recording rules, so burn-rate alerts see the whole service. (Our metric names from Observability 2: `http_request_duration_seconds_count` etc. — same shape, summed across instances.)
2. **Health looks at the worst copy**: the loop-lag alert from Profiling becomes `max by (instance) (loop_lag_seconds) > 0.1`, because one copy stuck behind a slow function is a real problem even when the average looks fine.
3. **Percentiles are combined from buckets, never averaged**: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`. Averaging three copies' p95s gives a number that isn't the p95 of anything.

## Step 2: counting database connections — this stack's budget, recomputed
<!-- bite: a1626399-12bd-4114-89bb-c6f121fdad95 -->

No borrowed numbers: count what this subject actually built. Every pool comes from batch 2's `create_pool(database_url, max_size=10)`:

| Process | Pool | Postgres |
|---|---|---|
| Each API copy | 10 | primary |
| Worker (same image, own process) | 10 | primary |
| Notifications | 10 | primary (its own database, **same server** — counts toward the same `max_connections`) |
| Gateway | 0 | no Postgres pool at all (Redis only) |
| Migrate (one-shot, transient) | ~1 | primary, briefly |

Postgres allows 100 connections by default and keeps 3 for its superuser, leaving **97 usable**. Three copies use 3 × 10 + 10 + 10 = **50**. Seven copies use 70 + 20 = **90** — no room left to open `psql` during an incident, or for a migration. An eighth would need 8 × 10 + 20 = **100 > 97**: its pool simply cannot connect. It fails readiness, gets no traffic (Scaling Out 1's rule), which is the safe way to fail — but only if you did this arithmetic *before* the eighth copy existed.

(The diagram asserts this from the shared model: `pg_budget(3) == 50`, max copies 7, `pg_budget(8) == 100 > 97`. The numbers coincide with the Express subject's because our pools genuinely are 10/10/10 as built — recomputed here from batch 2's `max_size=10`, not carried over.)

Three changes make the budget a live thing instead of a paragraph:

1. **Pool size is a setting**: `DB_POOL_MAX` in Production Config 1's `Settings` (default 10), passed to `create_pool(max_size=settings.db_pool_max)` in every app, with the budget written next to it in `.env.example`: `# copies x DB_POOL_MAX + worker 10 + notifications 10 must stay under 97`.
2. **The budget is a metric**: each copy exports asyncpg pool stats (`pool.get_size()`/`get_idle_size()` as gauges); a recording rule sums them across instances, and an alert fires when the sum passes 80% of `max_connections` (80).
3. **More copies don't mean more connections.** If you need more than seven copies, put **PgBouncer** in transaction mode between the copies and Postgres: hundreds of client connections share a few dozen real ones. It has costs (session settings and `LISTEN` don't survive between transactions — remember Real-time Updates 1's dedicated connection), which is why Mama Put doesn't need it yet.

## Seeing the budget
<!-- bite: 10019bf2-55d3-4630-b438-8a1d37561566 -->

This stack's numbers, counted from its real pools.

![Postgres allows 100 connections and keeps 3 for its superuser (97 usable): three API copies with pools of 10 (batch 2's create_pool max_size) plus the worker (10) and notifications (10, its own database on the same server) use 50; the gateway uses none; seven copies use 90, leaving no room for incident psql; an eighth would need 100, three more than there are](../../../images/fa-pg-budget.svg)

## Step 3: photos off the disk
<!-- bite: b7b6f15c-8ab2-418b-8d0f-cb4c2216a90d -->

Security 2 saved dish photos in a Docker volume, and Production Config and Docker 3 warned this was the first thing to change. With three copies **on one server**, all three mount the same volume, so photos still work. On two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one is missing on the other.

So photos move to object storage now, while it's easy. A small protocol keeps the routes the same:

```python
from typing import Protocol


class PhotoStore(Protocol):
    async def put(self, name: str, body: bytes, content_type: str) -> None: ...

    async def get(self, name: str) -> tuple[bytes, str] | None: ...
```

The implementation choice, stated aloud: **aioboto3** (async-native S3 SDK built on aiobotocore/aiohttp) over boto3-in-`asyncio.to_thread`. boto3 everywhere is the safer default in most Python shops and to_thread-ing its sync calls *works* — but photo puts/gets are on the request path (upload route, `GET /photos/...`), and a thread hop per file operation plus thread-pool sizing becomes a second capacity budget to reason about (Load Testing 2's arithmetic, again). aiobotocore speaks async end to end on our loop. The cost, honestly: aioboto3 trails boto3's surface slightly and its config (endpoint, credentials) differs — acceptable for two operations. Pointed at MinIO in Compose and at any S3-compatible store in production (`PHOTO_STORE_URL`, `PHOTO_BUCKET`, keys in `.env`). `FilePhotoStore` keeps the old behaviour for tests. `save_photo` from Security 2 still checks the magic bytes and makes the random name; only the last line changes, from writing a file to `store.put(...)`.

`GET /photos/{name}` reads through the store and answers with `Cache-Control: public, max-age=31536000, immutable`. The names are random and never reused, so a phone may keep a photo forever. The old files move across once, with MinIO's client: `mc mirror ./photos local/dish-photos`. See [[devops/minio-guide|MinIO]] for running it.

## Step 4: what's fine as it is, and why
<!-- bite: 5ba18094-3385-4064-a5e9-ba347536bec5 -->

The rest of Mama Put's memory stays in each copy, on purpose. The test for each: does any customer get a wrong answer because there are three copies?

1. **`LocalCache` for short links** (Short Links 2): each copy keeps its own for 30 seconds. Three copies means a disabled link may keep redirecting for 30 seconds on each — still at most 30 seconds. A hot link costs three Postgres reads instead of one. Harmless.
2. **The circuit breakers** (Calling Safely 2): each copy opens its own Paystack breaker after its own five failures. Paystack may see three half-open probes instead of one. Harmless.
3. **The in-flight counters and loop-delay shedder** (Load Testing 2): they protect each copy, which is what they're for. The service's total capacity is now the sum.
4. **Click counts written behind** (Short Links 2): each copy flushes its own buffer once a second, so 3 statements a second instead of 1, and a crash loses at most one second of **that** copy's clicks.
5. **Metrics counters themselves**: per-copy by design (Step 1 aggregates them correctly); the gateway's in-flight counts are per-gateway-copy views, and picking is still correct because every gateway sees all three API copies' readiness.

Each passes the test: no customer gets a wrong answer because there are three copies.

## Step 5: gRPC and the next single door
<!-- bite: b86eafef-5cff-4b5e-b9ad-1ff046f6e536 -->

**Notifications calls the API over gRPC at `api:50051`.** gRPC's client, by default, uses pick_first: one connection to one copy, forever. One line makes it round-robin across every resolved address (in grpc.aio the channel target does the work):

```python
channel = grpc.aio.insecure_channel("dns:///api:50051")
# round_robin is grpc.aio's default policy for dns:/// targets with multiple addresses;
# assert it in the client test by counting which copies logs show.
```

Round robin is fine here: the calls are short and few, and gRPC drops a copy whose connection fails. (Unlike the gateway's least-in-flight, round robin doesn't notice a *slow* copy — acceptable for GetContact/GetDish at this volume; revisit if a copy's slowness ever shows up in the contact-call histogram.)

**The gateway is now the one door.** Three API copies can't help if the gateway in front of them stops. In development one gateway is fine. In production (CI and Deployment 2) Caddy runs in front of **two** gateway copies, and balances them with the same ideas: health checks, least busy, and drain before stopping.

## Step 6: measure it again
<!-- bite: 555e49ff-c8a3-4abd-b7ae-f7c4d099ec60 -->

Run Load Testing 2's breakpoint test again with three copies. Don't expect exactly three times 200 a second: the copies share one Postgres, one queue Redis and one server's cores (and one loop each in separate processes — CPU-bound Python still totals the machine's cores). Write in `RESULTS.md` the new breakpoint and **what broke first** this time. If it's Postgres (pool waits, `pg_stat_activity` saturation), more API copies won't help; that's what read replicas, next, are for.

## The Python in this lesson
<!-- bite: 981a1cc7-4a58-4524-9250-652499c2c7b6 -->

1. **DNS service-discovery config in Prometheus**: DNS-based discovery returns one target per resolved address, each with its own `instance` label — the scrape-side mirror of the gateway's `getaddrinfo` discovery.
2. **`sum without (instance) (rate(...))`**: aggregation across copies happens in the query, not by averaging per-copy numbers. Percentiles sum *buckets*, never p95s.
3. **`pool.get_size()` / `get_idle_size()`**: asyncpg exposes its pool's live counts; exporting them as gauges makes the connection budget observable instead of a spreadsheet.
4. **aiobotocore under aioboto3**: async-native S3 calls on our loop (no thread hops), chosen over boto3-in-`to_thread` for request-path photo work — at the cost of trailing boto3's surface, stated in Step 3.
5. **`dns:///api:50051` channel targets**: grpc.aio's DNS resolver returns every address; the default policy round-robins them. The `pick_first` default is the one-copy assumption to explicitly replace.

## Your project so far
<!-- bite: f5052cea-0bbe-4ca7-b7d2-94d765dae977 -->

```text
mama-put/
├── ops/prometheus.yml          ← dns_sd_configs per copy (instance labels); SLO rules sum without (instance)
├── api/
│   ├── app/shared/config.py    ← DB_POOL_MAX added (budget comment beside it)
│   ├── app/photos/store.py     ← NEW: PhotoStore protocol; S3 (aiobotocore) + File impls
│   └── app/grpc/client.py      ← dns:///api:50051 round-robin channel
└── notifications/              ← same photo-store shape when it needs files (it doesn't yet)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 186163a9-8f5f-475c-a4a4-051bb54a4c3f -->

1. **Scraping the alias.** One name, whichever copy DNS returns: rates read as restarts, SLO alerts fire on phantom traffic. Discover per copy; aggregate in queries.
2. **Averaging percentiles.** Three p95s averaged is a number that means nothing. Sum buckets, then quantile.
3. **Unbudgeted pools.** Every `create_pool` is a claim on a finite 97. Count them all — worker and notifications included — before adding copy eight.
4. **Photos on a volume, forever.** Works on one server, silently halves on two. Object storage behind the store protocol, now, while it's easy.
5. **pick_first gRPC.** One copy takes every call forever. `dns:///` round-robin, or the gateway's trick doesn't extend to gRPC.

## Check your understanding
<!-- bite: 3d43f378-118b-4838-b3fd-7ce55819b45a -->

Try each one before you open the answer.

1. <!-- q: exact id="77891d9a" answer="50" -->
   Three API copies (pools of 10) plus worker (10) plus notifications (10): how many Postgres connections in total, against 97 usable?

   <details><summary>Answer</summary>

   50 (3 × 10 + 10 + 10). The gateway uses none. Seven copies would use 90 — leaving nothing for incident `psql` — and an eighth needs 100 > 97, so its pool can never connect (which readiness then hides from traffic, the safe failure).

   </details>

2. <!-- q: open id="c0427102" -->
   Prometheus scrapes `api:9464` through the alias and a graph shows a counter dropping from 1,000 to 430. Restart, or artefact? Why?

   <details><summary>Answer</summary>

   Artefact. Each scrape lands on a random copy; the 430 is a younger copy's own counter, and Prometheus reads the drop as a restart, counting 430 as all-new traffic — rates and SLO burn rates become fiction. DNS-based scraping per copy (instance labels) plus aggregation fixes it.

   </details>

3. <!-- q: mcq id="5013ed61" -->
   Averaging the three copies' p95 latencies into one number is wrong because:

   - [x] Percentiles don't average — the combined p95 must be computed from summed histogram buckets (`sum by (le)`)
   - [ ] Prometheus forbids it
   - [ ] Copies may have different clocks
   - [ ] The average is always too high

   <details><summary>Answer</summary>

   A percentile of a union isn't a function of the parts' percentiles. `histogram_quantile(0.95, sum by (le) (rate(_bucket[5m])))` sums the buckets across copies first, then takes the quantile of the true combined distribution.

   </details>

4. <!-- q: exact id="1ec79180" answer="7" -->
   With pools of 10 and 20 used by worker+notifications against 97 usable, what is the maximum number of API copies?

   <details><summary>Answer</summary>

   7 (floor((97 − 20) ÷ 10) = 7, using 90; an eighth copy needs 100 total > 97). That's also the HPA cap's origin in Kubernetes and Terraform 2 — derived here, not guessed there.

   </details>

5. <!-- q: gap id="0fddf5f1" answers="put|get" -->
   Photo routes stay unchanged because storage sits behind a protocol whose operations are `___` and `get`.

   <details><summary>Answer</summary>

   `put` (and `get`): `PhotoStore.put(name, body, content_type)` / `get(name)`. The S3 implementation (aiobotocore) and the file implementation satisfy the same protocol, so the magic-byte checks and random naming from Security 2 never moved.

   </details>

## Practice
<!-- bite: 401524c0-495f-4899-a260-ad4c6be8ebc7 -->

1. Switch Prometheus to `dns_sd_configs` for the api job, update the SLO recording rules to `sum without (instance)`, and set the loop-lag alert to `max by (instance)`.
2. Add `DB_POOL_MAX` to settings, export pool-size gauges, add the 80%-of-100 budget alert, and move photos to MinIO behind `PhotoStore` (`mc mirror` the old files).
3. Point notifications' gRPC channel at `dns:///api:50051` and verify calls land on multiple copies.

**Done when** rates stay sane across scrapes (no phantom restarts in the graph); the budget alert fires when you artificially lower Postgres `max_connections` in staging; a photo uploaded via api-1 downloads via api-2; `GetContact` logs show multiple copies answering; and Load Testing 2's breakpoint re-run records the new limit and what broke first.

## Before moving on
<!-- bite: 6a8d315f-21d2-4d78-95a8-8d7fb9b60648 -->

Every one-copy assumption has been audited: metrics discover per copy, connections are budgeted at 50 of 97, photos live in a bucket, gRPC round-robins, and the per-copy state that remains is per-copy on purpose, with reasons.

The budget also says where the ceiling is: seven copies at most, all reading and writing one Postgres that is now the shared bottleneck. Part 7's first lessons give reads their own database — carefully, because a moment-old read next to a write is its own class of bug.

**Next:** [[backend/frameworks/fastapi/08-production/090-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1: A Second Database for Reads]]. A streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it.

## Related
<!-- bite: 86e10cda-fc02-4a58-a6d9-efc946f948f3 -->

- [[backend/frameworks/fastapi/08-production/088-scaling-out-1|Previous: Scaling Out 1]]
- [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]] — the histogram whose buckets Step 1 aggregates
- [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] — where `max_size=10` came from

## About this lesson
<!-- bite: 0f0644f6-0f5d-4bf6-a895-87ecee373d48 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/089-scaling-out-2|Scaling Out 2]] in FastAPI idiom, and not run. Adaptations pinned: metrics discovery is Prometheus DNS-based service discovery (per-instance series), with aggregation rules restated for this stack — totals summed `without (instance)`, health as worst-copy (`max by (instance)`) loop lag, percentiles from summed buckets, never averaged; the connection budget is **recomputed from this subject's actual pools** (batch 2's `create_pool(max_size=10)` for API copies, worker and notifications — the latter in its own database on the same server, counting toward the same `max_connections`; gateway 0) giving 50 of 97 at three copies and a 7-copy ceiling, coinciding numerically with the Express model because the pool sizes genuinely match, stated as recomputation rather than inheritance; photos move behind a `PhotoStore` Protocol to aioboto3 (async-native, chosen over boto3-in-`to_thread` for request-path work, trade-off stated); gRPC uses `dns:///api:50051` round-robin instead of pick_first. Live-check risks: DNS-discovery target churn under Compose alias changes, asyncpg pool-stat gauge accuracy under load, aioboto3/MinIO compatibility for the two operations used, and grpc.aio DNS policy defaults in the installed version.
- **Level:** Advanced. Lesson 89, part 2 of 2 on scaling out, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers per-copy metrics discovery and correct aggregation, this stack's recomputed Postgres connection budget (50 of 97 at three copies, seven-copy ceiling) as a setting and an alert, photos in object storage behind a protocol (aiobotocore), the per-copy audit (what stays local and why), gRPC round-robin over `dns:///`, and re-measuring the breakpoint.
