---
id: 23b37fb8-5e07-47f4-a9cf-38fe3062a3c1
---

# Scaling Out 2: Everything That Assumed One Copy

**A stateless service keeps nothing in one copy that another copy would need to answer correctly.**

## Before you start
<!-- bite: f3db3391-9a1d-4a4f-8ccf-80f08d124093 -->

You should have three API copies behind the gateway from [[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1]], Prometheus from [[backend/frameworks/axum/08-production/084-observability-3|Observability 3]], the SLO rules from [[backend/frameworks/axum/08-production/088-slos-and-chaos-1|SLOs and Chaos 1]], and the dish photos from [[backend/frameworks/axum/04-who-can-do-what/036-security-2|Security 2]].

The ideas are taught in the core's [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] and [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Go through a service for state that breaks when there are several copies, and sort it into "must change" and "fine as it is".
2. Scrape every copy's metrics, and write queries that add them up correctly.
3. Count database connections across copies, and know the most copies Postgres can take.
4. Move uploads off the local disk into object storage.

## What "stateless" really means
<!-- bite: 550bde14-eb18-4875-9a3e-b819fc076be2 -->

Three API copies are running, and the gateway shares requests between them. Then Prometheus shows the request rate jumping up and down like a heartbeat, although traffic is steady. Mama uploads a photo and it shows on one refresh and not the next. Somebody suggests "just run ten copies". What else in Mama Put quietly assumed there was only one? **A stateless service can still keep things in memory, like a cache, a breaker or a counter, as long as each copy having its own version is harmless.**

So "is it stateless?" isn't one question. For each thing a copy holds, ask: if three copies each have their own, does any customer get a wrong answer? If not, leave it. If so, move it somewhere they share.

## Where we stopped
<!-- bite: 69efd636-e34f-4bd0-baed-ab97a68d7980 -->

Going through Mama Put piece by piece gives two lists:

![Going through Mama Put for things that assume one copy: four needed changing (metrics scraping, the Postgres connection count, photos on a local volume, the gateway as the one door) and five were already fine (per-copy caches and breakers, rate limits in Redis, streams through Postgres NOTIFY and Redis pub/sub, idempotency, schedules and the outbox in Postgres)](../../../images/ax-one-copy.svg)

Most of the work was done earlier without saying so: [[backend/frameworks/axum/05-what-real-products-need/050-caching-2|Caching with Redis 2]] moved the shared rate limits into Redis "so every server shares them", [[backend/frameworks/axum/05-what-real-products-need/054-real-time-2|Real-time Updates 2]] sent the kitchen stream through Postgres `NOTIFY`, and idempotency keys, schedules and the outbox were in Postgres from the start. This lesson does the four that weren't.

## Think of it like this
<!-- bite: 0aa697e1-c9d7-451f-8ca1-92f686cec380 -->

When the buka has three counters, some things stay at each counter: each server's own notepad, their own float of change. Other things must be shared: the price list, the record of who's paid. If each counter keeps its own "who's paid" list, a customer who paid at counter 1 gets asked again at counter 2.

**Where the picture stops working.** People at counters can shout across to each other. Copies can't, unless you give them somewhere shared to look, like Postgres or Redis.

## Terms used in this lesson
<!-- bite: 5bdfb7fe-c9c2-4499-9e87-8cc8d530a7d6 -->

1. **Stateless**: This describes a copy that keeps nothing another copy would need. Any copy can answer any request.
2. **Instance label**: This is the label Prometheus adds to every series it scrapes, naming the target it came from, like `172.20.0.7:9100`.
3. **Connection budget**: This is the total number of database connections every copy of every service may open at once, which must stay under what Postgres allows.
4. **Object storage**: This is a service that stores files by name over HTTP, like Amazon S3, Cloudflare R2 or MinIO. Every copy, on any server, sees the same files.

## Step 1: metrics from every copy
<!-- bite: 180a5200-5a1d-414e-9399-5a80a18120d4 -->

`deploy/prometheus.yml` (and its Compose twin) still scrapes `api:9100`. With three copies under that name, each scrape reaches **whichever copy DNS returned first**. Each copy counts its own requests, so Prometheus sees three different counters taking turns:

![Scraping the name api reaches a random copy each time: three scrapes see 1,000, then 430, then 760, which looks like a restart and an increase of 760 when the real increase was 180; scraping each copy separately gives three series whose increases add up to exactly 180](../../../images/ax-scrape-random.svg)

When a counter goes down, Prometheus assumes the process restarted and counts the new value as all new. So the rate is nonsense, and the SLO alerts from SLOs and Chaos 1 fire on traffic that never happened.

The fix is to let Prometheus discover the copies the same way the gateway does, through DNS, and scrape each one:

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

1. **Totals add the copies up**: `sum(rate(http_requests_total{job="api"}[5m]))`. The SLO recording rules from SLOs and Chaos 1 change from `rate(...)` to `sum without (instance) (rate(...))`, so the burn-rate alerts see the whole service.
2. **Health looks at the worst copy**: one copy stuck behind a slow path is a real problem even when the average looks fine, so a health alert takes the worst, as in `max by (instance) (http_requests_in_flight) > 180` — near the gateway shedder's general lane of 200, one copy is drowning while the others are fine.
3. **Percentiles are combined from buckets, never averaged**: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`. Averaging three copies' p95s gives a number that isn't the p95 of anything.

## Step 2: counting database connections
<!-- bite: b7a8876e-a56e-4cfe-82f3-e727321dc85f -->

Each copy has its own sqlx pool with `max_connections(10)` ([[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]). Three copies can hold 30 connections, the worker 10 more, and notifications 5 in its own database on the same Postgres server. Postgres allows 100 by default and keeps 3 of them for its superuser.

![Postgres allows 100 connections and keeps 3 for its superuser: three API copies with pools of 10 plus the worker (10) and notifications (5) use 45; eight copies use 95; a ninth would need 105, eight more than there are](../../../images/ax-pg-budget.svg)

So "just run ten copies" fails at the ninth: its pool can't connect, its readiness check fails, and (with Scaling Out 1's choice) it never gets traffic, which is the safe way to fail. The danger is more subtle: at eight copies there's **no room left** (2 connections) for you to open `psql` during an incident, or for a migration to run.

Three changes:

1. **The pool size is a setting**, `DB_MAX_CONNS`, read by [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]' `Settings` and passed to `PgPoolOptions::max_connections`, with the budget written next to it in `.env.example`: `# copies × DB_MAX_CONNS + worker (10) + notifications (5) must stay under 97`.
2. **The budget is a metric.** Each copy already gauges its pool (`pg_pool_idle` from Load Testing 1, and the pool's size beside it); a recording rule sums the sizes, and an alert fires when the sum passes 80% of `max_connections`.
3. **More copies don't mean more connections.** If you need more than eight copies, put **PgBouncer** in transaction mode between the copies and Postgres: hundreds of client connections share a few dozen real ones. It has costs (session settings and `LISTEN` don't survive between transactions — and Real-time Updates 2's kitchen listener is a session), which is why Mama Put doesn't need it yet.

## Step 3: photos off the disk
<!-- bite: d3488ead-d0bd-4982-b381-3e4e729e45a1 -->

Security 2 saved dish photos in a Docker volume, and Production Config and Docker 3 warned this was the first thing to change. With three copies **on one server**, all three mount the same volume, so photos still work. On two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one is missing on the other.

So photos move to object storage now, while it's easy. A small trait keeps the routes the same:

```rust
// src/photos.rs
#[async_trait]
pub trait PhotoStore: Send + Sync {
    async fn put(&self, name: &str, body: Vec<u8>, content_type: &str) -> Result<(), PhotoError>;
    async fn get(&self, name: &str) -> Result<Option<(Vec<u8>, String)>, PhotoError>;
}
```

`S3PhotoStore` implements it with the `opendal` crate's S3 service (`Operator::new(services::S3::default().endpoint(…).bucket(…).access_key_id(…).secret_access_key(…))`, pointed at MinIO in Compose and at any S3-compatible store in production; settings `PHOTO_STORE_URL`, `PHOTO_BUCKET` and its keys join `Settings`). `FilePhotoStore` keeps the old behaviour for tests, writing under `UPLOAD_DIR` with the same sniffing from Security 2. `save_photo` still checks the magic bytes and makes the random name; only the last step changes, from `tokio::fs::write` to `store.put`. The dish's `photo_url` keeps its `/uploads/<name>` shape, and the route that serves it reads through the store instead of `ServeDir`, answering with `Cache-Control: public, max-age=31536000, immutable` and the same strict headers Security 2 set. The names are random and never reused, so a phone may keep a photo forever. The old files move across once, with MinIO's client: `mc mirror ./uploads local/dish-photos`. See [[devops/minio-guide|MinIO]] for running it.

## Step 4: what's fine as it is, and why
<!-- bite: 14af9008-07cd-4b03-ac85-7c41784416af -->

The rest of Mama Put's memory stays in each copy, on purpose:

1. **`LocalCache` for short links** ([[backend/frameworks/axum/05-what-real-products-need/052-short-links-2|Short Links 2]]): each copy keeps its own for 30 seconds. Three copies means a disabled link may keep redirecting for 30 seconds on each, still at most 30 seconds. A hot link costs three Postgres reads instead of one. Harmless.
2. **The circuit breakers** ([[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-2|Calling Other Services Safely 2]]): notifications' per-service breakers live in that one process; the API has none to multiply. Where a copy does carry a breaker (the gateway shedder's counters, Load Testing 2), each copy opens its own after its own five failures. Harmless.
3. **The shedder and rate limits**: the gateway shedder protects each gateway process, which is what it's for; the shared fixed-window limits already live in Redis (Caching with Redis 2), so the service's total capacity is now the sum.
4. **Click counts written behind** (Short Links 2): each copy flushes its own buffer once a second, so 3 statements a second instead of 1, and a crash loses at most one second of **that** copy's clicks.

Each of these passes the test from the start of the lesson: no customer gets a wrong answer because there are three.

## Step 5: gRPC and the next single door
<!-- bite: d5f50e9e-0d02-4dba-aedd-ac6263c82157 -->

**Notifications calls the API over gRPC at `api:50051`.** A tonic `Channel` connects lazily to one address and reuses it, so one API copy would get every gRPC call. Point it at the DNS name as a `dns:///` endpoint instead, and tonic's resolver returns every address and rotates connections across them:

```rust
let channel = Endpoint::from_shared("dns:///api:50051")?
    .connect_timeout(Duration::from_secs(2))
    .connect_lazy();
```

Round robin is fine here: the calls are short and few, and a refused copy is dropped from the rotation when its connection fails and rejoins when DNS next resolves. (Verify against your tonic version's resolver default when you run this — the live check for this lesson says so.)

**The gateway is now the one door.** Three API copies can't help if the gateway in front of them stops. In development one gateway is fine. In production ([[backend/frameworks/axum/08-production/101-ci-and-deployment-2|CI and Deployment 2]]) Caddy runs in front of **two** gateway copies, and balances them with the same ideas: health checks, least busy, and drain before stopping.

## Step 6: measure it again
<!-- bite: b81df805-c058-49f5-8f0e-19063160d64f -->

Run Load Testing 2's breakpoint test again with three copies. Don't expect exactly three times 200 a second: the copies share one Postgres, one set of Redises and one server's cores. Write in `RESULTS.md` the new breakpoint and **what broke first** this time. If it's Postgres, more API copies won't help; that's what read replicas, next, are for.

## The Rust in this lesson
<!-- bite: 21d6e34a-54fd-4202-a681-452c4e55d03c -->

1. **A trait in the API crate with two impls**, `PhotoStore` behind `Arc<dyn PhotoStore>`: the same testability shape as the stores since Data with PostgreSQL 2 — `FilePhotoStore` in tests, `S3PhotoStore` in Compose and production, chosen in `main` from `PHOTO_STORE_URL`.
2. **`#[async_trait]` on the trait**: the futures cross tasks (handlers on many threads), so they must be `Send`, which the macro makes true by boxing (Async Pitfalls).
3. **`Endpoint::from_shared("dns:///…")`**: tonic treats the `dns:///` scheme as "resolve this name and balance across its addresses" instead of "connect to this one address" — the one-line difference between sticky and shared gRPC.
4. **`sum without (instance)`** is PromQL, not Rust, but the discipline is the lesson's: totals sum, health takes the worst, percentiles combine buckets. Three different verbs for three different questions.

## Your project so far
<!-- bite: 16e87a2f-1dec-4832-a7e9-8229ec2c23ef -->

```text
mama-put/
├── compose.yaml                         ← + minio (with a volume); api copies get PHOTO_STORE_URL/PHOTO_BUCKET
├── .env.example                         ← DB_MAX_CONNS and the connection budget (copies × DB_MAX_CONNS + 10 + 5 < 97)
├── deploy/
│   ├── prometheus.yml · prometheus.compose.yml   ← dns_sd_configs for api
│   └── rules/slo.yml · alerts.yml       ← sum without (instance); max by (instance) for worst-copy health; pool budget alert
├── src/
│   ├── config.rs                        ← DB_MAX_CONNS, PHOTO_STORE_URL, PHOTO_BUCKET settings
│   └── photos.rs                        ← NEW: PhotoStore trait, FilePhotoStore, S3PhotoStore (opendal); /uploads/:name reads through it
└── notifications/src/api.rs             ← gRPC channel over dns:///api:50051
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 20d3b966-5fb1-4966-9a52-b0ccfcaf222b -->

1. **Scraping a service by its shared name.** You get a random copy each time. Discover the copies and scrape each one.
2. **Averaging percentiles across copies.** Add up the buckets, then take the percentile.
3. **Adding copies without counting connections.** Every copy brings a whole pool. Write the budget down and alert on it.
4. **Keeping uploads on a local disk.** It works on one server and breaks quietly on two.
5. **Calling every in-memory thing a bug.** Ask whether three versions of it give a customer a wrong answer. Often they don't.

## Check your understanding
<!-- bite: 7d5d2672-3c6d-4a7e-b4f5-04a1f9403c06 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c6320947" -->
   Prometheus scrapes the shared name `api:9100`. Over three scrapes it sees a request counter of 2,000, then 800, then 1,400, from three different copies. What does Prometheus make of the drop from 2,000 to 800?

   - [x] A restart, so it counts the 800 as new requests
   - [ ] A mistake, so it ignores that scrape
   - [ ] A fall of 1,200 requests
   - [ ] Nothing, because counters can go down

   <details><summary>Answer</summary>

   A restart. A counter only ever goes up in one process, so Prometheus treats any drop as the process starting again from zero and counts the new value as all new. With copies taking turns, the rate becomes nonsense.

   </details>

2. <!-- q: exact id="65aabaf3" answer="9" -->
   Postgres allows 100 connections and keeps 3 for the superuser. The worker and notifications use 10 each. Each API copy has a pool of `max_connections(8)`. What is the most API copies that fit?

   <details><summary>Answer</summary>

   9. Usable connections: 100 − 3 = 97. After the worker and notifications: 97 − 20 = 77. 77 ÷ 8 = 9.6, and only whole copies count, so 9: they use 9 × 8 = 72, and 72 + 20 = 92, which fits under 97. A tenth would need 100.

   </details>

3. <!-- q: open id="92cb2976" -->
   Each API copy keeps its own 30-second `LocalCache` of short links. Why is that fine with three copies, when keeping "who has paid" in each copy's memory wouldn't be?

   <details><summary>Answer</summary>

   With the cache, three copies each having their own version gives no customer a wrong answer that one copy wouldn't: a disabled link redirects for at most 30 seconds either way, and the worst cost is three database reads instead of one. A "who has paid" list in memory would give different answers from different copies, so a customer who paid through one copy would be treated as unpaid by another. That has to be shared, in Postgres.

   </details>

4. <!-- q: mcq id="f2da2076" -->
   Three copies each report a p95 latency: 100 ms, 120 ms and 900 ms. Which is the right way to get the whole service's p95?

   - [x] Add up the three copies' histogram buckets, then take the 95th percentile
   - [ ] Average the three: about 373 ms
   - [ ] Take the largest: 900 ms
   - [ ] Take the middle one: 120 ms

   <details><summary>Answer</summary>

   Combine the buckets first: `histogram_quantile(0.95, sum by (le) (rate(..._bucket[5m])))`. Averaging percentiles gives a number that isn't the 95th percentile of any real set of requests, and the largest or middle copy ignores how much traffic each copy had.

   </details>

5. <!-- q: open id="5d1eba22" -->
   On one server, all three API copies mount the same photo volume and photos work. Why move them to object storage now?

   <details><summary>Answer</summary>

   Because it only works while every copy is on the same machine. As soon as copies run on two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one copy is missing for customers served by another. Object storage is one place every copy on every server can read and write, and it's easy to move while there are few photos.

   </details>

## Practice
<!-- bite: 621c23a7-a89f-4dc9-a95d-28d8558b50b1 -->

1. Change `prometheus.yml` to `dns_sd_configs`, check that Prometheus's Targets page shows three API targets, and fix the SLO rules and alerts.
2. Add `DB_MAX_CONNS` to the config, the budget comment, and the pool budget alert.
3. Add MinIO to Compose, write `S3PhotoStore`, switch `save_photo` to it, add the `/uploads/:name` handler through the store, and mirror the old photos.
4. Give notifications' gRPC channel the `dns:///` endpoint, and check in Jaeger that its calls reach all three copies.
5. Run the breakpoint test again and record what broke first.

**Done when** Prometheus's request rate stays steady under steady load from k6; `docker compose exec postgres psql -c "SELECT count(*) FROM pg_stat_activity"` stays within the budget at the breakpoint; a photo uploaded through one copy is served by all three, and still there after `docker compose down` and `up`; and `RESULTS.md` has the three-copy breakpoint and its bottleneck.

## Before moving on
<!-- bite: ba20f9fe-8061-480f-a6a0-d42dcb9f7e2c -->

Mama Put now really runs as three: metrics from every copy, a counted connection budget, photos every copy can reach, gRPC shared out, and a clear list of what's fine to keep per copy.

If the breakpoint test said Postgres broke first, more API copies won't help: they all read and write through one database. Most of Mama Put's traffic is reads: the menu, order history, the kitchen board. What if a second database answered those?

**Next:** [[backend/frameworks/axum/08-production/097-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1: A Second Database for Reads]]. A replica that copies every change, which reads may use, and the customer who must never see an old copy.

## Related
<!-- bite: 93d39aa3-c301-48cc-ba91-a5026bbf9138 -->

- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] in the core: state that stops you scaling
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] in the core: why pools exist and how big
- [[devops/minio-guide|MinIO]]: running S3-compatible storage yourself
- [[backend/frameworks/axum/08-production/095-scaling-out-1|Previous: Scaling Out 1]]

## About this lesson
<!-- bite: 3eca7385-0f17-4789-b6b8-74c96b22b14d -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/089-scaling-out-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1]] (the connection budget uses this stack's real pools — API 10 per copy, worker 10, notifications **5** — so 3 copies use 45 of 97 and 8 is the most, not Express's 50/7; metrics discovery is Prometheus `dns_sd_configs` against the 9100 ports Observability 3 already serves; photos move behind a Rust `PhotoStore` trait with an opendal S3 implementation, keeping `/uploads/<name>` URLs; gRPC sharing is tonic's `dns:///` endpoint), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 96, part 2 of 2 on scaling out, in [[backend/frameworks/axum/index|Axum]]. Covers what stateless means (per-copy memory that's harmless versus state that must be shared), the one-copy audit (four changes, five already fine), Prometheus `dns_sd_configs` and why scraping a shared name looks like restarts, summing across `instance`, worst-copy health, combining histogram buckets for percentiles, the Postgres connection budget (3 copies use 45 of 97; 8 is the most) with `DB_MAX_CONNS` and an alert, PgBouncer as the next step, photos moved to S3-compatible storage behind a `PhotoStore` trait with immutable caching, why per-copy caches, breakers, limiters and click buffers are fine, gRPC over `dns:///`, the gateway as the next single door, and measuring the breakpoint again. Written against sqlx 0.9, opendal and Prometheus 3; not run yet.
