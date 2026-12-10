---
id: 4f73d8de-85b9-48c5-ac85-baa64d8c2501
---

# Production Config and Docker 3: The Whole System in Compose

Part 2 packed each service into an image. But Mama Put is seven programs, two databases' worth of storage and three kinds of check. So how do we start all of it, in the right order, with one command and one door open?

## Before you start
<!-- bite: e46e1aac-3680-4830-af59-a4f75e3da65f -->

You should have both images, `.dockerignore` and the Postgres init script from [[backend/frameworks/express/08-production/085-production-config-and-docker-2|Production Config and Docker 2]].

After this lesson you will be able to:

1. Run the whole system with Docker Compose, in the right order, with only one port open to the outside.
2. Make a failed migration stop the new version from starting.
3. Say what has to change when there's a second server.

## What Docker Compose is
<!-- bite: 6d5d9acc-a048-4a60-806b-bfa8ca53ec25 -->

**Docker Compose is a tool that starts several containers together from one file, `compose.yaml`, with their settings, networks and volumes.** Instead of typing a `docker run` for each piece, you describe the whole system once and start it with `docker compose up`.

This is part 3 of 3. We write `compose.yaml` for all of Mama Put, see what each part of it does, and then run it and test it.

## Where we stopped
<!-- bite: 1493d2f8-4bd9-4fc9-abd5-d4b80bc14096 -->

Parts 1 and 2 gave us an app that checks its config, reports its health and stops politely, a database with least-power users, and an image for each service. Nothing starts them together yet.

## Terms used in this lesson
<!-- bite: e5ed0708-3a02-40dd-a52f-b3af594a9225 -->

1. **Docker Compose**: This is a tool that starts several containers together from one file, `compose.yaml`, with their settings, networks and volumes.
2. **Volume**: This is storage that lives outside a container, so data survives when the container is replaced.

## Step 1: the whole system in Compose
<!-- bite: d95ed002-70c1-4f76-a954-e428881bec07 -->

`compose.yaml`, at the top of `mama-put/`:

```yaml
name: mama-put

x-app: &app
  init: true
  restart: unless-stopped
  stop_grace_period: 30s
  env_file: [.env]

services:
  postgres:
    image: postgres:17
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD in .env}
      MIGRATOR_PASSWORD: ${MIGRATOR_PASSWORD:?}
      APP_DB_PASSWORD: ${APP_DB_PASSWORD:?}
      NOTIFICATIONS_DB_PASSWORD: ${NOTIFICATIONS_DB_PASSWORD:?}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./ops/postgres-init:/docker-entrypoint-initdb.d:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      retries: 10

  queue-redis:
    image: redis:7
    command: ["redis-server", "--appendonly", "yes", "--maxmemory-policy", "noeviction"]
    volumes: [queuedata:/data]
    healthcheck: { test: ["CMD", "redis-cli", "ping"], interval: 5s }

  cache-redis:
    image: redis:7
    command: ["redis-server", "--maxmemory", "128mb", "--maxmemory-policy", "allkeys-lru", "--save", ""]

  migrate:
    build: { context: ., dockerfile: api/Dockerfile }
    command: ["node", "src/db/migrate.ts"]
    environment:
      DATABASE_URL: postgres://migrator:${MIGRATOR_PASSWORD}@postgres:5432/mama_put
    depends_on:
      postgres: { condition: service_healthy }
    restart: "no"

  api:
    <<: *app
    build: { context: ., dockerfile: api/Dockerfile }
    environment:
      DATABASE_URL: postgres://mama_put_app:${APP_DB_PASSWORD}@postgres:5432/mama_put
      QUEUE_REDIS_URL: redis://queue-redis:6379
      CACHE_REDIS_URL: redis://cache-redis:6379
      OTEL_SERVICE_NAME: api
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
    volumes: [photos:/app/api/uploads/photos]
    depends_on:
      migrate: { condition: service_completed_successfully }
      queue-redis: { condition: service_healthy }
    healthcheck:
      test: ["CMD", "node", "-e", "fetch('http://127.0.0.1:3000/health/ready').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]
      interval: 10s
      start_period: 20s

  worker:
    <<: *app
    build: { context: ., dockerfile: api/Dockerfile }
    command: ["node", "--import", "@opentelemetry/auto-instrumentations-node/register", "src/worker.ts"]
    environment:
      DATABASE_URL: postgres://mama_put_app:${APP_DB_PASSWORD}@postgres:5432/mama_put
      QUEUE_REDIS_URL: redis://queue-redis:6379
      CACHE_REDIS_URL: redis://cache-redis:6379
      OTEL_SERVICE_NAME: api-worker
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
    volumes: [photos:/app/api/uploads/photos]
    depends_on:
      migrate: { condition: service_completed_successfully }

  notifications:
    <<: *app
    build: { context: ., dockerfile: notifications/Dockerfile }
    environment:
      DATABASE_URL: postgres://notifications:${NOTIFICATIONS_DB_PASSWORD}@postgres:5432/mama_put_notifications
      QUEUE_REDIS_URL: redis://queue-redis:6379
      API_GRPC_URL: api:50051
      OTEL_SERVICE_NAME: notifications
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
    depends_on:
      queue-redis: { condition: service_healthy }

  gateway:
    <<: *app
    build: { context: ., dockerfile: gateway/Dockerfile }
    environment:
      API_URL: http://api:3000
      NOTIFICATIONS_URL: http://notifications:3100
      QUEUE_REDIS_URL: redis://queue-redis:6379
      TRUST_PROXY_HOPS: "0"
      OTEL_SERVICE_NAME: gateway
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
    ports: ["127.0.0.1:8080:8080"]
    depends_on:
      api: { condition: service_healthy }
      notifications: { condition: service_started }
      queue-redis: { condition: service_healthy }

  jaeger:
    image: jaegertracing/jaeger
    ports: ["127.0.0.1:16686:16686"]

  prometheus:
    image: prom/prometheus
    volumes: ["./ops/prometheus.yml:/etc/prometheus/prometheus.yml:ro"]
    ports: ["127.0.0.1:9090:9090"]

volumes:
  pgdata:
  queuedata:
  photos:
```

## Step 1: what the Compose file does
<!-- bite: c78b8e51-5a6e-47b4-943a-446f78d56942 -->

That file is long, but it does six things.

1. **Every service finds the others by name.** Inside Compose's network, `postgres`, `queue-redis` and `api` are host names. Notifications reaches the API's gRPC server at `api:50051`, and the gateway reaches the API at `api:3000` and notifications at `notifications:3100`. (`ops/prometheus.yml` now scrapes `api:9464` and `notifications:9465` instead of `host.docker.internal`.)
2. **Only what must be reachable is published**, and only on `127.0.0.1` for now: the gateway's port 8080 (API Gateway's one front door), and the dashboards for you. The API's 3000, notifications' 3100, Postgres, both Redis servers, gRPC (50051) and the metrics ports (9464, 9465) aren't published at all; only other containers can reach them. That's gRPC 1's "never expose gRPC" and Observability 2's "metrics are internal", done by the network. In CI and Deployment 2, Caddy takes over port 443 in front of the gateway.
3. **The start-up order is written down.** `migrate` waits for Postgres to be healthy, runs, and exits. `api` and `worker` wait for `migrate` to *finish successfully*, and the gateway waits for the API to be healthy. A failed migration means the new version never starts, which is exactly what you want.
4. **Passwords come from `.env`**, which is never committed. `${POSTGRES_PASSWORD:?...}` makes Compose refuse to start if it's missing: the same "fail fast" as `loadConfig`, one level up.
5. **`x-app: &app`** is a block of shared settings, merged into each app service with `<<: *app`: `init: true` (a tiny init process that passes signals on and cleans up), `restart: unless-stopped`, the 30-second grace period, and the shared `.env`.
6. **Volumes** keep data when containers are replaced: the databases, the queue, and the photos.

## Seeing the system in Compose
<!-- bite: 7feab78c-9787-40f5-8317-f8d56211512c -->

Every container, the order they start in, and the only ports reachable from the machine.

![postgres becomes healthy, then migrate runs as migrator and exits successfully, then api and worker start; notifications waits for the queue Redis and reaches the API at api:50051; the gateway sends requests to api:3000 and notifications:3100; only the gateway's 8080 and the Jaeger and Prometheus dashboards are published, all on 127.0.0.1; the API, Postgres, both Redis servers, gRPC and the metrics ports stay on the internal network](../../../images/ex-compose.svg)

## Step 2: photos and certificates
<!-- bite: 203b7dc6-6323-4cfe-b8f9-4bcf5725e3f8 -->

Two things a single server hides, and how they change.

**About photos.** A Docker volume works on one server. With two servers, each has its own volume, and half the photos go missing. Real deployments put uploads in **object storage** (Amazon S3, Cloudflare R2, or MinIO, which you can run yourself; see [[devops/minio-guide|MinIO]]). The menu photo code from Security 2 and the worker from Background Jobs and Queues 2 would then read and write through an S3 client instead of the file system. One server with a volume is fine for Mama Put today; know that it's the first thing to change when you add a second.

**About TLS between services** (Calling Other Services Safely 3): mount the certificate files into the `api` and `notifications` containers as read-only volumes, and point their config at the paths. The private keys are secrets, so they come from the same place as `.env`, never from the image.

## Step 3: running it
<!-- bite: 42732122-eb23-4e91-bd9d-8a2a856834f8 -->

```bash
cp .env.example .env          # then fill in real values
docker compose up -d --build
docker compose ps
```

`ps` should show `postgres`, both Redis servers and the app services as running and (where they have checks) healthy, and `migrate` as exited with code 0.

Useful commands:

```bash
docker compose logs -f api notifications     # follow the JSON logs (pipe through npx pino-pretty to read)
docker compose exec postgres psql -U postgres mama_put
docker compose run --rm migrate               # run migrations again, after adding one
docker compose up -d --build api              # rebuild and replace just the API
docker compose down                           # stop everything (volumes are kept)
```

Now test the shutdown: send some requests in a loop, run `docker compose restart api`, and check that none of them failed. Then test the config check: remove `JWT_SECRET` from `.env`, `docker compose up -d api`, and read `docker compose logs api`.

## Your project so far
<!-- bite: d06dfee3-44c7-42cd-83c1-33db494e5126 -->

```text
mama-put/
├── compose.yaml                         ← NEW: the whole system: databases, Redis ×2, migrate, api, worker,
│                                          notifications, gateway, Jaeger, Prometheus
├── gateway/Dockerfile                   ← NEW: same pattern as api/Dockerfile (copies bus/ and contracts/ too)
├── .env.example                         ← NEW: every Compose-level setting, no real values
├── ops/
│   └── prometheus.yml                   ← scrapes api:9464 and notifications:9465
├── api/ · notifications/                ← unchanged since part 2
└── proto/ · contracts/
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: f66d370b-fb04-4264-8c01-dc4253bfc95a -->

1. **Publishing every port.** Databases, Redis, gRPC and metrics belong on the internal network only.
2. **Waiting for a container to start, not to be ready.** Use `condition: service_healthy`, and `service_completed_successfully` for `migrate`, so nothing starts against a database that isn't ready or a schema that isn't migrated.
3. **Keeping uploads on a volume when there are two servers.** Each server gets its own volume, and half the photos go missing. Use object storage.

## Check your understanding
<!-- bite: a84c4bc6-1db8-4fde-81ba-26510f8e900d -->

Try each one before you open the answer.

1. <!-- q: mcq id="4fda7ed1" -->
   Inside Compose, how does notifications reach the API's gRPC server?

   - [x] At `api:50051`
   - [ ] At `localhost:50051`
   - [ ] At `127.0.0.1:3000`
   - [ ] Through `host.docker.internal`

   <details><summary>Answer</summary>

   At `api:50051`. In Compose's network, each service's name is a host name.

   </details>

2. <!-- q: open id="ddebd7b5" -->
   A new migration fails. What happens to `api` and `worker`, and why is that what you want?

   <details><summary>Answer</summary>

   They never start. They wait for `migrate` with `condition: service_completed_successfully`, and a failed migration doesn't complete successfully. Starting new code against a schema it doesn't match would be worse than not starting.

   </details>

3. <!-- q: mcq id="7ec463a2" -->
   Which of these is published on the machine by our `compose.yaml`?

   - [x] The gateway's port 8080
   - [ ] Postgres's port 5432
   - [ ] The gRPC port 50051
   - [ ] The metrics port 9464

   <details><summary>Answer</summary>

   Only the gateway's port 8080 (plus the Jaeger and Prometheus dashboards), and only on `127.0.0.1`. The API's 3000, Postgres, both Redis servers, gRPC and the metrics ports stay inside Compose's network; customers reach the API only through the gateway.

   </details>

4. <!-- q: gap id="27a2e482" answers="refuse|fail|decline" -->
   `${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD in .env}` makes Compose ___ to start when the password is missing.

   <details><summary>Answer</summary>

   Refuse: the same "fail fast" as `loadConfig`, one level up.

   </details>

5. <!-- q: open id="d38a02fc" -->
   Photos live in a Docker volume. Why is that fine today, and what changes with a second server?

   <details><summary>Answer</summary>

   A volume works on one server, and Mama Put has one. With two, each has its own volume, so a photo uploaded to one is missing on the other. Then uploads move to object storage (S3, R2 or MinIO), which both servers read and write.

   </details>

6. <!-- q: mcq id="cf5cb8c8" -->
   `docker compose ps` shows `migrate` as "exited (0)". Is something wrong?

   - [x] No: it ran the migrations and finished successfully
   - [ ] Yes: it crashed
   - [ ] Yes: it should keep running
   - [ ] No: it never started

   <details><summary>Answer</summary>

   No. `migrate` runs the migrations once and exits; code 0 means they succeeded, which is what lets `api` and `worker` start.

   </details>

## Practice
<!-- bite: ff99a89b-7fe4-4c3f-afef-460e65e233a7 -->

1. Write `compose.yaml` and `.env.example`, and start everything with `docker compose up -d --build`.
2. Test the shutdown: send requests in a loop, run `docker compose restart api`, and check that none of them failed. Then remove `JWT_SECRET` from `.env`, run `docker compose up -d api`, and read `docker compose logs api`.
3. Add a `restore-check` to your notes: back up the database with `docker compose exec postgres pg_dump`, and restore it into a fresh database. A backup you've never restored isn't a backup.

**Done when** `docker compose up -d --build` on a clean machine starts everything in order, with migrations run once by `migrator`; `docker compose restart api` under a stream of requests fails none of them; and from outside the machine, only port 3000 (and nothing else) answers.

## Before moving on
<!-- bite: f66dbc7c-477e-4c89-942a-e7d15a429fff -->

Mama Put is now a set of images and one `compose.yaml`. Anyone with Docker can start the whole system, the same way every time, with settings checked, health reported, shutdowns clean, and only one door open.

But it runs one copy of the API. Load Testing 2 found that copy's ceiling, and when it crashes or is replaced, every customer waits. Before it goes onto a real server, it should be able to run as several copies, and Postgres should be able to share out its reads.

**Next:** [[backend/frameworks/express/08-production/087-scaling-out-1|Scaling Out 1: Three Copies Behind the Gateway]]. Three API copies under one name, and a gateway that finds them, checks them and sends each request to the least busy.

## Related
<!-- bite: f515daee-f895-49f1-9c63-fa89b868624b -->

- [[devops/03-docker/index|Docker]]: Compose, networks and volumes in more depth
- [[backend/frameworks/express/06-other-ways-to-talk/053-grpc-1|gRPC 1]]: why port 50051 is never published
- [[backend/frameworks/express/08-production/085-production-config-and-docker-2|Previous: Production Config and Docker 2]]

## About this lesson
<!-- bite: b61a8f3b-3d33-47e1-a266-a9da1dacbe48 -->

**Level:** Advanced. Lesson 86, part 3 of 3 on production config and Docker, in [[backend/frameworks/express/index|Express]]. Covers a Compose file with health checks, start-up order, migrations that gate the app, internal-only ports, shared settings, volumes, object storage for photos, certificates as mounted secrets, and running and testing the whole system. Split from the single "Production Config and Docker" lesson on 2026-12-10.
