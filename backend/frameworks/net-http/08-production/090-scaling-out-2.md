---
id: 2a400f69-debe-4486-b95f-5ffd456da9f6
---

# Scaling Out 2: Everything That Assumed One Copy

**A stateless service keeps nothing in one copy that another copy would need to answer correctly.**

## Before you start
<!-- bite: 4f865724-72fb-4a40-b8d5-72138655a43d -->

You should have three API copies behind the gateway from [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]], Prometheus from [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]], the SLO rules from [[backend/frameworks/net-http/08-production/082-slos-and-chaos-1|SLOs and Chaos 1]], and the dish photos from [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]].

The ideas are taught in the core's [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] and [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Go through a service for state that breaks when there are several copies, and sort it into "must change" and "fine as it is".
2. Scrape every copy's metrics, and write queries that add them up correctly.
3. Count database connections across copies, and know the most copies Postgres can take.
4. Move uploads off the local disk into object storage.

## What "stateless" really means
<!-- bite: 0801f1e6-b5cc-4d5c-ac94-53c51c592979 -->

Three API copies are running, and the gateway shares requests between them. Then Prometheus shows the request rate jumping up and down like a heartbeat, although traffic is steady. Mama uploads a photo and it shows on one refresh and not the next. Somebody suggests "just run ten copies". What else in Mama Put quietly assumed there was only one? **A stateless service can still keep things in memory, like a cache, a breaker or a counter, as long as each copy having its own version is harmless.**

So "is it stateless?" isn't one question. For each thing a copy holds, ask: if three copies each have their own, does any customer get a wrong answer? If not, leave it. If so, move it somewhere they share.

## Where we stopped
<!-- bite: 9774854a-f300-49f6-9f92-1d7a94be60ee -->

Going through Mama Put piece by piece gives two lists:

![Going through Mama Put for things that assume one copy: four needed changing (metrics scraping, the Postgres connection count, photos on a local volume, the gateway as the one door) and five were already fine (per-copy caches and breakers, rate limits in Redis, streams through Redis pub/sub, idempotency, schedules and the outbox in Postgres)](../../../images/nh-one-copy.svg)

Most of the work was done earlier without saying so: Caching with Redis 2 moved the rate limits into Redis "so every server shares them", Real-time Updates 2 sent the kitchen stream through Redis pub/sub, and idempotency keys, schedules and the outbox were in Postgres from the start. This lesson does the four that weren't.

## Think of it like this
<!-- bite: bcfeaff2-903d-49da-8934-7b03bd9dc51a -->

When the buka has three counters, some things stay at each counter: each server's own notepad, their own float of change. Other things must be shared: the price list, the record of who's paid. If each counter keeps its own "who's paid" list, a customer who paid at counter 1 gets asked again at counter 2.

**Where the picture stops working.** People at counters can shout across to each other. Copies can't, unless you give them somewhere shared to look, like Postgres or Redis.

## Terms used in this lesson
<!-- bite: 41df5c00-e7e3-468b-a5a9-a710990dfab9 -->

1. **Stateless**: This describes a copy that keeps nothing another copy would need. Any copy can answer any request.
2. **Instance label**: This is the label Prometheus adds to every series it scrapes, naming the target it came from, like `172.18.0.7:9100`.
3. **Connection budget**: This is the total number of database connections every copy of every service may open at once, which must stay under what Postgres allows.
4. **Object storage**: This is a service that stores files by name over HTTP, like Amazon S3, Cloudflare R2 or MinIO. Every copy, on any server, sees the same files.

## Step 1: metrics from every copy
<!-- bite: c62c77f9-1fbb-49be-bcd1-6f69e8cf44bd -->

`deploy/prometheus.yml` discovers the copies by DNS (Production Config and Docker 3), so each copy is its own target. Scrape the shared name `api:9100` statically instead and each scrape reaches **whichever copy DNS returned first**. Each copy counts its own requests, so Prometheus sees three different counters taking turns:

![Scraping the name api reaches a random copy each time: three scrapes see 1,000, then 430, then 760, which looks like a restart and an increase of 760 when the real increase was 180; scraping each copy separately gives three series whose increases add up to exactly 180](../../../images/nh-scrape-random.svg)

When a counter goes down, Prometheus assumes the process restarted and counts the new value as all new. So the rate is nonsense, and the SLO alerts from SLOs and Chaos 1 fire on traffic that never happened.

The fix — the one Production Config and Docker 3 already uses — is to let Prometheus discover the copies the same way the gateway does, through DNS, and scrape each one:

```yaml
scrape_configs:
  - job_name: api
    scrape_interval: 15s
    dns_sd_configs:
      - names: [api]
        type: A
        port: 9100
        refresh_interval: 15s
```

Now every series carries an `instance` label, one per copy. That changes how to read them:

1. **Totals add the copies up**: `sum(rate(http_requests_total{job="api"}[5m]))`. The SLO recording rules change from `rate(...)` to `sum without (instance) (rate(...))`, so the burn-rate alerts see the whole service.
2. **Health looks at the worst copy**: the CPU-saturation alert from [[backend/frameworks/net-http/08-production/079-profiling|Profiling]] becomes `max by (instance) (rate(process_cpu_seconds_total[5m])) > 0.9`, because one copy pinned to a core is a real problem even when the average looks fine.
3. **Percentiles are combined from buckets, never averaged**: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`. Averaging three copies' p95s gives a number that isn't the p95 of anything.

## Step 2: counting database connections
<!-- bite: 3e267c05-23d2-469e-abdc-cba5ca414aa4 -->

Each copy has its own pgxpool, sized by `DB_MAX_CONNS` (10 by default, from [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]; [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]] built the pool). Three copies can hold 30 connections, the worker 10 more, and notifications 10 in its own database on the same Postgres server. Postgres allows 100 by default and keeps 3 of them for its superuser.

![Postgres allows 100 connections and keeps 3 for its superuser: three API copies with pools of 10 plus the worker and notifications use 50; seven copies use 90; an eighth would need 100, three more than there are](../../../images/nh-pg-budget.svg)

So "just run ten copies" fails at the eighth: its pool can't connect, its readiness check fails, and (with step 3's choice in Scaling Out 1) it never gets traffic, which is the safe way to fail. The danger is more subtle: at seven copies there's **no room left** for you to open `psql` during an incident, or for a migration to run.

Three changes:

1. **The pool size is already a setting**, `DB_MAX_CONNS`, checked by `LoadAPI` (Production Config and Docker 1). Write the budget next to it in `deploy/api.env`: `# copies × DB_MAX_CONNS + worker + notifications must stay under 97`.
2. **The budget is a metric.** Prometheus already has each copy's pool gauges — the `AcquiredConns` GaugeFunc from [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]]; a recording rule sums them across copies, and an alert fires when the sum passes 80% of `max_connections`.
3. **More copies don't mean more connections.** If you need more than seven copies, put **PgBouncer** in transaction mode between the copies and Postgres: hundreds of client connections share a few dozen real ones. It has costs (session settings and `LISTEN` don't survive between transactions), which is why Mama Put doesn't need it yet.

## Step 3: photos off the disk
<!-- bite: 9169c718-4c2c-4679-8f46-3591a130077a -->

[[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]] saved dish photos in a folder in the container, and that was the first thing to change. With three copies **on one server**, all three mount the same volume, so photos still work. On two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one is missing on the other.

So photos move to object storage now, while it's easy. A small interface keeps the routes the same. [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]] built `internal/menu/photos.go` around a `Photos` type that saves under a random name inside an `os.Root` folder and serves the file back. The folder becomes one implementation behind an interface:

```go
// internal/menu/photos.go
type PhotoStore interface {
	Put(ctx context.Context, name string, body io.Reader, contentType string) error
	Get(ctx context.Context, name string) (io.ReadCloser, string, error) // nil, "", nil when there is no such photo
}
```

`S3PhotoStore` implements it with minio-go, pointed at MinIO in Compose (`PHOTO_STORE_URL`, `PHOTO_BUCKET`, and its keys in `deploy/api.env` and the secrets files) and at any S3-compatible store in production:

```go
obj, err := client.PutObject(ctx, bucket, name, body, int64(len(data)),
	minio.PutObjectOptions{ContentType: contentType})
```

`FilePhotoStore` wraps Security 2's folder code, unchanged, for tests and local runs. The upload handler still checks the magic bytes and the dimensions and makes the random name; only the last step changes, from writing the folder to `store.Put`. MinIO joins Compose with a volume of its own, so photos survive `docker compose down` the way the data does — just not lifetime-guaranteed by one disk.

`GET /photos/{name}` reads through the store (`store.Get`, then copy the stream to the response) and answers with `Cache-Control: public, max-age=31536000, immutable`. The names are random and never reused, so a phone may keep a photo forever. The old files move across once, with MinIO's client: `mc mirror ./uploads/photos local/dish-photos`. See [[devops/minio-guide|MinIO]] for running it.

## Step 4: what's fine as it is, and why
<!-- bite: fadcfecf-893b-4bf9-8ac2-f18d074403aa -->

The rest of Mama Put's memory stays in each copy, on purpose:

1. **`LocalCache` for short links** (Short Links 2): each copy keeps its own for 30 seconds. Three copies means a disabled link may keep redirecting for 30 seconds on each, still at most 30 seconds. A hot link costs three Postgres reads instead of one. Harmless.
2. **The circuit breakers** (Calling Other Services Safely 2): each copy opens its own Paystack breaker after its own five failures. Paystack may see three half-open probes instead of one. Harmless.
3. **The shedder and the CPU check** ([[backend/frameworks/net-http/08-production/081-load-testing-2|Load Testing 2]]): they protect each copy, which is what they're for. The service's total capacity is now the sum of the copies'.
4. **Click counts written behind** (Short Links 2): each copy flushes its own buffer once a second, so 3 statements a second instead of 1, and a crash loses at most one second of **that** copy's clicks.

Each of these passes the test from the start of the lesson: no customer gets a wrong answer because there are three.

## Step 5: gRPC and the next single door
<!-- bite: 86b0bbcd-b617-4c8e-a31b-f0b0a73bf0f7 -->

**Notifications calls the API over gRPC at `api:50051`.** grpc-go by default connects to the first address it is given and stays there (`pick_first`), so one API copy would get every gRPC call. One option makes it open a connection to every address DNS returns and take turns (`round_robin`):

```go
conn, err := grpc.NewClient("dns:///api:50051",
	grpc.WithTransportCredentials(creds),              // as in Calling Other Services Safely 3
	grpc.WithPerRPCCredentials(signer),
	grpc.WithDefaultServiceConfig(`{"loadBalancingConfig":[{"round_robin":{}}]}`))
```

`API_GRPC_ADDR` in `deploy/notifications.env` becomes `dns:///api:50051` to match.

Round robin is fine here: the calls are short and few, and gRPC drops a copy whose connection fails.

**The gateway is now the one door.** Three API copies can't help if the gateway in front of them stops. In development one gateway is fine. In production ([[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]]) Caddy runs in front of **two** gateway copies, and balances them with the same ideas: health checks, least busy, and drain before stopping. Caddy's active check is `GET /readyz` on the gateway's own `:8080` — the gateway answers it itself, from the same readiness its admin port reports, so Caddy never has to reach inside.

## Step 6: measure it again
<!-- bite: a79419e0-5c14-4763-80cd-4155b016c4dc -->

Run Load Testing 2's breakpoint test again with three copies. Don't expect exactly three times 200 a second: the copies share one Postgres, one queue Redis and one server's four cores. Write in `RESULTS.md` the new breakpoint and **what broke first** this time. If it's Postgres, more API copies won't help; that's what read replicas, next, are for. (In Go the copies also share one PgBouncer-less Postgres: the connection budget above is why.)

## The Go in this lesson
<!-- bite: c914c525-b557-43be-9d29-44be88c30e6b -->

1. **`interface PhotoStore`**: a shape any photo store must have. The routes depend on the interface, so the store can change without touching them. `Get` returns an `io.ReadCloser` — the route copies the stream to the response without holding the whole photo in memory.
2. **`grpc.WithDefaultServiceConfig(...)`**: gRPC takes its load-balancing policy as a JSON string, so `round_robin` is passed as text, not a Go value.
3. **`sum without (instance) (...)`** and **`max by (instance) (...)`**: PromQL that adds the copies up, or takes the worst of them, instead of reading one series as if it were the service.

## Your project so far
<!-- bite: 0fe2d08e-d656-4581-816d-eb22b79b5631 -->

```text
mama-put/
├── compose.yaml                         ← + minio (with a volume); api copies get PHOTO_STORE_URL, PHOTO_BUCKET
├── deploy/
│   ├── api.env                          ← DB_MAX_CONNS budget comment, photo store settings
│   ├── prometheus.yml                   ← dns_sd_configs for api (already, from Production Config and Docker 3)
│   └── alerts.yml                       ← sum without (instance); max by (instance) for CPU; pool budget alert
├── internal/menu/
│   └── photos.go                        ← PhotoStore interface; S3 (minio-go) and file stores; GET /photos/{name} through it
└── cmd/notifications/main.go            ← gRPC round_robin over dns:///api:50051
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 18956ec7-a598-4e74-9609-79256f5d1e26 -->

1. **Scraping a service by its shared name.** You get a random copy each time. Discover the copies and scrape each one.
2. **Averaging percentiles across copies.** Add up the buckets, then take the percentile.
3. **Adding copies without counting connections.** Every copy brings a whole pool. Write the budget down and alert on it.
4. **Keeping uploads on a local disk.** It works on one server and breaks quietly on two.
5. **Calling every in-memory thing a bug.** Ask whether three versions of it give a customer a wrong answer. Often they don't.

## Check your understanding
<!-- bite: 759355da-22f4-4ee5-9c4a-941b4726c297 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1cbce439" -->
   Prometheus scrapes the shared name `api:9100`. Over three scrapes it sees a request counter of 2,000, then 800, then 1,400, from three different copies. What does Prometheus make of the drop from 2,000 to 800?

   - [x] A restart, so it counts the 800 as new requests
   - [ ] A mistake, so it ignores that scrape
   - [ ] A fall of 1,200 requests
   - [ ] Nothing, because counters can go down

   <details><summary>Answer</summary>

   A restart. A counter only ever goes up in one process, so Prometheus treats any drop as the process starting again from zero and counts the new value as all new. With copies taking turns, the rate becomes nonsense.

   </details>

2. <!-- q: exact id="83d0940c" answer="9" -->
   Postgres allows 100 connections and keeps 3 for the superuser. The worker and notifications use 10 each. Each API copy has a pool of `max: 8`. What is the most API copies that fit?

   <details><summary>Answer</summary>

   9. Usable connections: 100 − 3 = 97. After the worker and notifications: 97 − 20 = 77. 77 ÷ 8 = 9.6, and only whole copies count, so 9: they use 9 × 8 = 72, and 72 + 20 = 92, which fits under 97. A tenth would need 100.

   </details>

3. <!-- q: open id="12e8d925" -->
   Each API copy keeps its own 30-second `LocalCache` of short links. Why is that fine with three copies, when keeping "who has paid" in each copy's memory wouldn't be?

   <details><summary>Answer</summary>

   With the cache, three copies each having their own version gives no customer a wrong answer that one copy wouldn't: a disabled link redirects for at most 30 seconds either way, and the worst cost is three database reads instead of one. A "who has paid" list in memory would give different answers from different copies, so a customer who paid through one copy would be treated as unpaid by another. That has to be shared, in Postgres.

   </details>

4. <!-- q: mcq id="b6a6bd28" -->
   Three copies each report a p95 latency: 100 ms, 120 ms and 900 ms. Which is the right way to get the whole service's p95?

   - [x] Add up the three copies' histogram buckets, then take the 95th percentile
   - [ ] Average the three: about 373 ms
   - [ ] Take the largest: 900 ms
   - [ ] Take the middle one: 120 ms

   <details><summary>Answer</summary>

   Combine the buckets first: `histogram_quantile(0.95, sum by (le) (rate(..._bucket[5m])))`. Averaging percentiles gives a number that isn't the 95th percentile of any real set of requests, and the largest or middle copy ignores how much traffic each copy had.

   </details>

5. <!-- q: open id="2cd6199a" -->
   On one server, all three API copies mount the same `photos` volume and photos work. Why move them to object storage now?

   <details><summary>Answer</summary>

   Because it only works while every copy is on the same machine. As soon as copies run on two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one copy is missing for customers served by another. Object storage is one place every copy on every server can read and write, and it's easy to move while there are few photos.

   </details>

## Practice
<!-- bite: c318023c-abdd-447a-8f8f-348d4cd2358f -->

1. Check that Prometheus's Targets page shows three API targets (DNS discovery from Production Config and Docker 3), and fix the SLO rules and alerts to sum across copies.
2. Write the connection budget next to `DB_MAX_CONNS` in `deploy/api.env`, and add the pool budget alert.
3. Add MinIO to Compose, write the `PhotoStore` interface and its S3 and file implementations, switch the upload handler to `Put` and `GET /photos/{name}` to `Get`, and mirror the old photos.
4. Give notifications' gRPC client `round_robin` over `dns:///api:50051`, and check in Jaeger that its calls reach all three copies.
5. Run the breakpoint test again and record what broke first.

**Done when** Prometheus's request rate stays steady under steady load from k6; `docker compose exec postgres psql -c "SELECT count(*) FROM pg_stat_activity"` stays within the budget at the breakpoint; a photo uploaded through one copy is served by all three, and still there after `docker compose down` and `up`; and `RESULTS.md` has the three-copy breakpoint and its bottleneck.

## Before moving on
<!-- bite: e8f8f6b9-8791-474d-a447-79a96d89f3d2 -->

Mama Put now really runs as three: metrics from every copy, a counted connection budget, photos every copy can reach, gRPC shared out, and a clear list of what's fine to keep per copy.

If the breakpoint test said Postgres broke first, more API copies won't help: they all read and write through one database. Most of Mama Put's traffic is reads: the menu, order history, the kitchen board. What if a second database answered those?

**Next:** [[backend/frameworks/net-http/08-production/091-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1: A Second Database for Reads]]. A replica that copies every change, which reads may use, and the customer who must never see an old copy.

## Related
<!-- bite: 9d124c1d-04ad-4f4d-9a2f-8bd6bc0b936d -->

- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] in the core: state that stops you scaling
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] in the core: why pools exist and how big
- [[devops/minio-guide|MinIO]]: running S3-compatible storage yourself
- [[backend/frameworks/net-http/08-production/089-scaling-out-1|Previous: Scaling Out 1]]

## About this lesson
<!-- bite: 9c6babf3-f1a8-4fab-9b0f-a2d16aec2d69 -->

- **Not run yet:** written on 2026-12-12 from [[backend/frameworks/express/08-production/089-scaling-out-2|Scaling Out 2 in Express]] in Go; not run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 90, part 2 of 2 on scaling out, in [[backend/frameworks/net-http/index|net/http]]. Covers what stateless means (per-copy memory that's harmless versus state that must be shared), the one-copy audit (four changes, five already fine), Prometheus `dns_sd_configs` and why scraping a shared name looks like restarts, summing across `instance`, `max by (instance)` for health, combining histogram buckets for percentiles, the Postgres connection budget (3 copies use 50 of 97; 7 is the most) with `DB_MAX_CONNS` and an alert, PgBouncer as the next step, photos moved to S3-compatible storage behind a `PhotoStore` interface with immutable caching, why per-copy caches, breakers, the shedder and click buffers are fine, gRPC `round_robin`, the gateway as the next single door, and measuring the breakpoint again.
- **History:** the DNS-discovery scrape itself arrived with Production Config and Docker 3; this lesson fixes the rules written for one series.
