---
id: 01d5a1e4-a7e4-4022-af83-316e35fe6244
---

# Scaling Out 2: Everything That Assumed One Copy

**A stateless service keeps nothing in one copy that another copy would need to answer correctly.**

## Before you start
<!-- bite: 807bbe5f-802e-4425-8b95-5e5f2c63b558 -->

You should have three API copies behind the gateway from [[backend/frameworks/express/08-production/088-scaling-out-1|Scaling Out 1]], Prometheus from [[backend/frameworks/express/08-production/076-observability-2|Observability 2]], the SLO rules from [[backend/frameworks/express/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]], and the dish photos from [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]].

The ideas are taught in the core's [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] and [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]]; this lesson applies them to Mama Put.

After this lesson you will be able to:

1. Go through a service for state that breaks when there are several copies, and sort it into "must change" and "fine as it is".
2. Scrape every copy's metrics, and write queries that add them up correctly.
3. Count database connections across copies, and know the most copies Postgres can take.
4. Move uploads off the local disk into object storage.

## What "stateless" really means
<!-- bite: 51a18704-a5fe-4ac2-85fe-d4c707518e96 -->

Three API copies are running, and the gateway shares requests between them. Then Prometheus shows the request rate jumping up and down like a heartbeat, although traffic is steady. Mama uploads a photo and it shows on one refresh and not the next. Somebody suggests "just run ten copies". What else in Mama Put quietly assumed there was only one? **A stateless service can still keep things in memory, like a cache, a breaker or a counter, as long as each copy having its own version is harmless.**

So "is it stateless?" isn't one question. For each thing a copy holds, ask: if three copies each have their own, does any customer get a wrong answer? If not, leave it. If so, move it somewhere they share.

## Where we stopped
<!-- bite: 299ef6f5-9863-4a68-9dff-5e7727e39bd8 -->

Going through Mama Put piece by piece gives two lists:

![Going through Mama Put for things that assume one copy: four needed changing (metrics scraping, the Postgres connection count, photos on a local volume, the gateway as the one door) and five were already fine (per-copy caches and breakers, rate limits in Redis, streams through Redis pub/sub, idempotency, schedules and the outbox in Postgres)](../../../images/ex-one-copy.svg)

Most of the work was done earlier without saying so: Caching with Redis 2 moved the rate limits into Redis "so every server shares them", Real-time Updates 2 sent the kitchen stream through Redis pub/sub, and idempotency keys, schedules and the outbox were in Postgres from the start. This lesson does the four that weren't.

## Think of it like this
<!-- bite: f5544240-7bfa-46c7-b892-68b7338f93c5 -->

When the buka has three counters, some things stay at each counter: each server's own notepad, their own float of change. Other things must be shared: the price list, the record of who's paid. If each counter keeps its own "who's paid" list, a customer who paid at counter 1 gets asked again at counter 2.

**Where the picture stops working.** People at counters can shout across to each other. Copies can't, unless you give them somewhere shared to look, like Postgres or Redis.

## Terms used in this lesson
<!-- bite: 0a882fd9-4003-45ba-9501-d41e3b0693b3 -->

1. **Stateless**: This describes a copy that keeps nothing another copy would need. Any copy can answer any request.
2. **Instance label**: This is the label Prometheus adds to every series it scrapes, naming the target it came from, like `172.18.0.7:9464`.
3. **Connection budget**: This is the total number of database connections every copy of every service may open at once, which must stay under what Postgres allows.
4. **Object storage**: This is a service that stores files by name over HTTP, like Amazon S3, Cloudflare R2 or MinIO. Every copy, on any server, sees the same files.

## Step 1: metrics from every copy
<!-- bite: 49dd1b7b-4a02-4a8a-928c-1175d2b9eb9f -->

`ops/prometheus.yml` still scrapes `api:9464`. With three copies under that name, each scrape reaches **whichever copy DNS returned first**. Each copy counts its own requests, so Prometheus sees three different counters taking turns:

![Scraping the name api reaches a random copy each time: three scrapes see 1,000, then 430, then 760, which looks like a restart and an increase of 760 when the real increase was 180; scraping each copy separately gives three series whose increases add up to exactly 180](../../../images/ex-scrape-random.svg)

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

1. **Totals add the copies up**: `sum(rate(http_requests_total{job="api"}[5m]))`. The SLO recording rules change from `rate(...)` to `sum without (instance) (rate(...))`, so the burn-rate alerts see the whole service.
2. **Health looks at the worst copy**: the event-loop alert from Profiling becomes `max by (instance) (nodejs_eventloop_lag_p99_seconds) > 0.1`, because one copy stuck behind a slow function is a real problem even when the average looks fine.
3. **Percentiles are combined from buckets, never averaged**: `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`. Averaging three copies' p95s gives a number that isn't the p95 of anything.

## Step 2: counting database connections
<!-- bite: a2130436-81ea-47b8-bccd-c542d7800544 -->

Each copy has its own `pg.Pool` with `max: 10` (Data with PostgreSQL 2). Three copies can hold 30 connections, the worker 10 more, and notifications 10 in its own database on the same Postgres server. Postgres allows 100 by default and keeps 3 of them for its superuser.

![Postgres allows 100 connections and keeps 3 for its superuser: three API copies with pools of 10 plus the worker and notifications use 50; seven copies use 90; an eighth would need 100, three more than there are](../../../images/ex-pg-budget.svg)

So "just run ten copies" fails at the eighth: its pool can't connect, its readiness check fails, and (with step 3's choice in Scaling Out 1) it never gets traffic, which is the safe way to fail. The danger is more subtle: at seven copies there's **no room left** for you to open `psql` during an incident, or for a migration to run.

Three changes:

1. **The pool size is a setting**, `DB_POOL_MAX`, checked by `loadConfig` (Production Config and Docker 1), with the budget written next to it in `.env.example`: `# copies × DB_POOL_MAX + worker + notifications must stay under 97`.
2. **The budget is a metric.** Prometheus already has each copy's `pg_pool_total` (Observability 2); a recording rule sums them, and an alert fires when the sum passes 80% of `max_connections`.
3. **More copies don't mean more connections.** If you need more than seven copies, put **PgBouncer** in transaction mode between the copies and Postgres: hundreds of client connections share a few dozen real ones. It has costs (session settings and `LISTEN` don't survive between transactions), which is why Mama Put doesn't need it yet.

## Step 3: photos off the disk
<!-- bite: 12f1c6d8-f3dd-452f-a631-76e68eed1333 -->

Security 2 saved dish photos in a Docker volume, and Production Config and Docker 3 warned this was the first thing to change. With three copies **on one server**, all three mount the same volume, so photos still work. On two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one is missing on the other.

So photos move to object storage now, while it's easy. A small interface keeps the routes the same:

```ts
// api/src/photos/photo-store.ts
export interface PhotoStore {
  put(name: string, body: Buffer, contentType: string): Promise<void>;
  get(name: string): Promise<{ body: NodeJS.ReadableStream; contentType: string } | null>;
}
```

`S3PhotoStore` implements it with `@aws-sdk/client-s3` (`PutObjectCommand`, `GetObjectCommand`), pointed at MinIO in Compose and at any S3-compatible store in production (`PHOTO_STORE_URL`, `PHOTO_BUCKET`, and its keys in `.env`). `FilePhotoStore` keeps the old behaviour for tests. `savePhoto` from Security 2 still checks the magic bytes and makes the random name; only the last line changes, from `writeFile` to `store.put`.

`GET /photos/:name` reads through the store and answers with `Cache-Control: public, max-age=31536000, immutable`. The names are random and never reused, so a phone may keep a photo forever. The old files move across once, with MinIO's client: `mc mirror ./photos local/dish-photos`. See [[devops/minio-guide|MinIO]] for running it.

## Step 4: what's fine as it is, and why
<!-- bite: 12bcc6c3-1af7-4b26-9af2-3d0b4298cb83 -->

The rest of Mama Put's memory stays in each copy, on purpose:

1. **`LocalCache` for short links** (Short Links 2): each copy keeps its own for 30 seconds. Three copies means a disabled link may keep redirecting for 30 seconds on each, still at most 30 seconds. A hot link costs three Postgres reads instead of one. Harmless.
2. **The circuit breakers** (Calling Other Services Safely 2): each copy opens its own Paystack breaker after its own five failures. Paystack may see three half-open probes instead of one. Harmless.
3. **`limitConcurrent` and the loop-delay shedder** (Load Testing 2): they protect each copy, which is what they're for. The service's total capacity is now the sum.
4. **Click counts written behind** (Short Links 2): each copy flushes its own buffer once a second, so 3 statements a second instead of 1, and a crash loses at most one second of **that** copy's clicks.

Each of these passes the test from the start of the lesson: no customer gets a wrong answer because there are three.

## Step 5: gRPC and the next single door
<!-- bite: 6451ea88-90a1-4a29-adea-4dfbab516a45 -->

**Notifications calls the API over gRPC at `api:50051`.** gRPC's client in Node, by default, connects to the first address and stays there (`pick_first`), so one API copy would get every gRPC call. One line of service config makes it open a connection to every address and take turns:

```ts
const api = new ApiClient("dns:///api:50051", credentials, {
  "grpc.service_config": JSON.stringify({ loadBalancingConfig: [{ round_robin: {} }] }),
});
```

Round robin is fine here: the calls are short and few, and gRPC drops a copy whose connection fails.

**The gateway is now the one door.** Three API copies can't help if the gateway in front of them stops. In development one gateway is fine. In production (CI and Deployment 2) Caddy runs in front of **two** gateway copies, and balances them with the same ideas: health checks, least busy, and drain before stopping.

## Step 6: measure it again
<!-- bite: 7958aecd-af1d-4797-8fe9-7c70899a2997 -->

Run Load Testing 2's breakpoint test again with three copies. Don't expect exactly three times 200 a second: the copies share one Postgres, one queue Redis and one server's four cores. Write in `RESULTS.md` the new breakpoint and **what broke first** this time. If it's Postgres, more API copies won't help; that's what read replicas, next, are for.

## The TypeScript in this lesson
<!-- bite: 9f9269c3-934b-4b34-8ce9-d2a930821326 -->

1. **`interface PhotoStore`**: a shape any photo store must have. The routes depend on the interface, so the store can change without touching them.
2. **`NodeJS.ReadableStream`**: a stream of bytes; the route pipes it to the response without holding the whole photo in memory.
3. **`JSON.stringify({ loadBalancingConfig: [{ round_robin: {} }] })`**: gRPC takes its service config as a JSON string, so we build it as an object and turn it into text.

## Your project so far
<!-- bite: 7b4f66bf-3318-4f74-8e9b-19d63e8ef81f -->

```text
mama-put/
├── compose.yaml                         ← + minio (with a volume); api copies get PHOTO_STORE_URL
├── .env.example                         ← DB_POOL_MAX and the connection budget, photo store keys
├── ops/
│   ├── prometheus.yml                   ← dns_sd_configs for api
│   └── rules/slo.yml · alerts.yml       ← sum without (instance); max by (instance) for loop delay; pool budget alert
├── api/src/
│   ├── config.ts                        ← DB_POOL_MAX
│   └── photos/                          ← NEW: photo-store.ts, s3-photo-store.ts, file-photo-store.ts; GET /photos/:name
└── notifications/src/api-client.ts      ← round_robin over api:50051
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: df51d0d8-8daf-46ab-a007-66c3bc645b95 -->

1. **Scraping a service by its shared name.** You get a random copy each time. Discover the copies and scrape each one.
2. **Averaging percentiles across copies.** Add up the buckets, then take the percentile.
3. **Adding copies without counting connections.** Every copy brings a whole pool. Write the budget down and alert on it.
4. **Keeping uploads on a local disk.** It works on one server and breaks quietly on two.
5. **Calling every in-memory thing a bug.** Ask whether three versions of it give a customer a wrong answer. Often they don't.

## Check your understanding
<!-- bite: 0551797f-49b6-4ee8-991e-0df5065d2ad4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8d0117ac" -->
   Prometheus scrapes the shared name `api:9464`. Over three scrapes it sees a request counter of 2,000, then 800, then 1,400, from three different copies. What does Prometheus make of the drop from 2,000 to 800?

   - [x] A restart, so it counts the 800 as new requests
   - [ ] A mistake, so it ignores that scrape
   - [ ] A fall of 1,200 requests
   - [ ] Nothing, because counters can go down

   <details><summary>Answer</summary>

   A restart. A counter only ever goes up in one process, so Prometheus treats any drop as the process starting again from zero and counts the new value as all new. With copies taking turns, the rate becomes nonsense.

   </details>

2. <!-- q: exact id="cb6a2fe7" answer="9" -->
   Postgres allows 100 connections and keeps 3 for the superuser. The worker and notifications use 10 each. Each API copy has a pool of `max: 8`. What is the most API copies that fit?

   <details><summary>Answer</summary>

   9. Usable connections: 100 − 3 = 97. After the worker and notifications: 97 − 20 = 77. 77 ÷ 8 = 9.6, and only whole copies count, so 9: they use 9 × 8 = 72, and 72 + 20 = 92, which fits under 97. A tenth would need 100.

   </details>

3. <!-- q: open id="e9046678" -->
   Each API copy keeps its own 30-second `LocalCache` of short links. Why is that fine with three copies, when keeping "who has paid" in each copy's memory wouldn't be?

   <details><summary>Answer</summary>

   With the cache, three copies each having their own version gives no customer a wrong answer that one copy wouldn't: a disabled link redirects for at most 30 seconds either way, and the worst cost is three database reads instead of one. A "who has paid" list in memory would give different answers from different copies, so a customer who paid through one copy would be treated as unpaid by another. That has to be shared, in Postgres.

   </details>

4. <!-- q: mcq id="3feac190" -->
   Three copies each report a p95 latency: 100 ms, 120 ms and 900 ms. Which is the right way to get the whole service's p95?

   - [x] Add up the three copies' histogram buckets, then take the 95th percentile
   - [ ] Average the three: about 373 ms
   - [ ] Take the largest: 900 ms
   - [ ] Take the middle one: 120 ms

   <details><summary>Answer</summary>

   Combine the buckets first: `histogram_quantile(0.95, sum by (le) (rate(..._bucket[5m])))`. Averaging percentiles gives a number that isn't the 95th percentile of any real set of requests, and the largest or middle copy ignores how much traffic each copy had.

   </details>

5. <!-- q: open id="d95b0cdf" -->
   On one server, all three API copies mount the same `photos` volume and photos work. Why move them to object storage now?

   <details><summary>Answer</summary>

   Because it only works while every copy is on the same machine. As soon as copies run on two servers (Kubernetes, at the end of the subject), each server has its own disk, and a photo uploaded through one copy is missing for customers served by another. Object storage is one place every copy on every server can read and write, and it's easy to move while there are few photos.

   </details>

## Practice
<!-- bite: 189214fc-10a4-4696-91dc-8002b90ad43d -->

1. Change `prometheus.yml` to `dns_sd_configs`, check that Prometheus's Targets page shows three API targets, and fix the SLO rules and alerts.
2. Add `DB_POOL_MAX` to the config, the budget comment, and the pool budget alert.
3. Add MinIO to Compose, write `S3PhotoStore`, switch `savePhoto` to it, add `GET /photos/:name`, and mirror the old photos.
4. Give notifications' gRPC client `round_robin`, and check in Jaeger that its calls reach all three copies.
5. Run the breakpoint test again and record what broke first.

**Done when** Prometheus's request rate stays steady under steady load from k6; `docker compose exec postgres psql -c "SELECT count(*) FROM pg_stat_activity"` stays within the budget at the breakpoint; a photo uploaded through one copy is served by all three, and still there after `docker compose down` and `up`; and `RESULTS.md` has the three-copy breakpoint and its bottleneck.

## Before moving on
<!-- bite: 32c7319c-8584-4b03-83b1-aa24e04786e4 -->

Mama Put now really runs as three: metrics from every copy, a counted connection budget, photos every copy can reach, gRPC shared out, and a clear list of what's fine to keep per copy.

If the breakpoint test said Postgres broke first, more API copies won't help: they all read and write through one database. Most of Mama Put's traffic is reads: the menu, order history, the kitchen board. What if a second database answered those?

**Next:** [[backend/frameworks/express/08-production/090-read-replicas-and-partitioning-1|Read Replicas and Partitioning 1: A Second Database for Reads]]. A replica that copies every change, which reads may use, and the customer who must never see an old copy.

## Related
<!-- bite: c4a5ab30-4d41-4ea8-bfbc-f6369938b768 -->

- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]] in the core: state that stops you scaling
- [[backend/05-database-internals/12-the-connection-pool/index|The Connection Pool]] in the core: why pools exist and how big
- [[devops/minio-guide|MinIO]]: running S3-compatible storage yourself
- [[backend/frameworks/express/08-production/088-scaling-out-1|Previous: Scaling Out 1]]

## About this lesson
<!-- bite: 34cea181-c4e2-4fd9-af94-1ee78320b993 -->

**Level:** Advanced. Lesson 89, part 2 of 2 on scaling out, in [[backend/frameworks/express/index|Express]]. Covers what stateless means (per-copy memory that's harmless versus state that must be shared), the one-copy audit (four changes, five already fine), Prometheus `dns_sd_configs` and why scraping a shared name looks like restarts, summing across `instance`, `max by (instance)` for health, combining histogram buckets for percentiles, the Postgres connection budget (3 copies use 50 of 97; 7 is the most) with `DB_POOL_MAX` and an alert, PgBouncer as the next step, photos moved to S3-compatible storage behind a `PhotoStore` interface with immutable caching, why per-copy caches, breakers, limiters and click buffers are fine, gRPC `round_robin`, the gateway as the next single door, and measuring the breakpoint again. Added on 2026-12-10 as one of the missing Mama Put steps. Not run yet (see the subject's live-run list).
