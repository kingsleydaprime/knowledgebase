---
id: 3f001fc3-ab6c-4b44-aa12-9984a19c1fd3
---

# Production Config and Docker 3: The Whole System in Compose

**Docker Compose is a file describing a set of containers that work together — services, networks, volumes, start order and published ports — and one command (`docker compose up`) that runs the whole set.**

## Before you start
<!-- bite: 646de9df-0f09-427c-80cb-07640a52ad6b -->

You should have least-power users and Dockerfiles from [[backend/frameworks/fastapi/08-production/086-production-config-and-docker-2|Production Config and Docker 2]], the gateway from [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]], and health endpoints from [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]].

After this lesson you will be able to:

1. Assemble the whole system in one Compose file: infra, one-shot migrate, api, worker, notifications, gateway, observability — starting in dependency order.
2. Publish exactly one port (the gateway's, on loopback) and keep everything else on the internal network.
3. Keep photos and certificates straight about what volumes can and can't survive scaling.

## What Docker Compose is
<!-- bite: e30ce2f7-a612-4279-ae60-408f1a06b258 -->

We have, scattered across the course: a gateway, an API, a worker, notifications, two Redis servers, Postgres, Jaeger, Prometheus, fake Paystack for tests, and three database users with different powers. So how does all of it start, in order, with one command — and exactly one door open? Each service is built from its Dockerfile (Production Config 2), finds the others by name on the internal network, and starts only when what it needs is ready.

This is part 3 of 3. Here: the whole system in `compose.yaml`, what lives where, photos and certificates, and running it.

## Where we stopped
<!-- bite: adbfe5ec-ff6e-4a12-8dd9-f8ddbc849000 -->

Individually, everything runs: the API on your laptop, the worker in a second terminal, notifications in a third, infra containers started by hand in the right order (which order? ask whoever set it up last). Nobody can write down "how to start Mama Put" in one command, and the gaps between the pieces — which port is public, which database user runs migrations — live in tribal knowledge.

## Terms used in this lesson
<!-- bite: d355acc1-cd7c-4f99-bc6b-70e5292fe24a -->

1. **Service**: This is one container definition in Compose: an image (built or pulled), environment, volumes, dependencies.
2. **Healthcheck**: This is Compose asking a container "are you ready?" on an interval; `depends_on: condition: service_healthy` gates dependents on the answer.
3. **Volume**: This is durable storage owned by Compose, surviving container replacement — databases, queue data, photos.
4. **Published port**: This is a host binding (`127.0.0.1:8080:8080`): the only way in from outside the Compose network. Unpublished means containers-only.
5. **One-shot service**: This is a service meant to run once and exit (migrations), whose successful exit gates everything after it.

## Step 1: the whole system in Compose
<!-- bite: e39f7891-304d-43e5-8049-aaf7940d8f2d -->

`compose.yaml`, at the top of `mama-put/` — the gateway service is in the file (this subject built one in batch 10; it is the front door, not an afterthought):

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
    command: ["python", "-m", "app.db.migrate"]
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
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/readyz')\""]
      interval: 10s
      start_period: 20s

  worker:
    <<: *app
    build: { context: ., dockerfile: api/Dockerfile }
    command: ["python", "-m", "app.worker"]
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
      API_URL: http://api:8000
      NOTIFICATIONS_URL: http://notifications:8100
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
    image: jaegertracing/jaeger:2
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

## Step 1 (continued): what the Compose file does
<!-- bite: 9d0c043e-a72b-4293-9232-69632a13f2f7 -->

That file is long, but it does six things.

1. **Every service finds the others by name.** Inside Compose's network, `postgres`, `queue-redis` and `api` are host names. Notifications reaches the API's gRPC server at `api:50051`, and the gateway reaches the API at `api:8000` and notifications at `notifications:8100`. (`ops/prometheus.yml` now scrapes `api:9464` and `notifications:9465` instead of `host.docker.internal`.)
2. **Only what must be reachable is published**, and only on `127.0.0.1` for now: the gateway's port 8080 (the one front door), and the dashboards for you. The API's 8000, notifications' 8100, Postgres, both Redis servers, gRPC (50051) and the metrics ports (9464, 9465) aren't published at all; only other containers can reach them. That's gRPC 1's "never expose gRPC" and Observability 2's "metrics are internal", done by the network. In CI and Deployment 2, Caddy takes over port 443 in front of the gateway — and only the gateway.
3. **The start-up order is written down.** `migrate` waits for Postgres to be healthy, runs **as migrator**, and exits. `api` and `worker` wait for `migrate` to *finish successfully*, and the gateway waits for the API to be healthy. A failed migration means the new version never starts, which is exactly what you want. Note the credentials per service: the app processes connect as `mama_put_app` (rows only, Production Config 2), notifications as its own user — Compose encodes the least-power split from the previous lesson.
4. **Passwords come from `.env`**, which is never committed. `${POSTGRES_PASSWORD:?...}` makes Compose refuse to start if it's missing: the same "fail fast" as `Settings()`, one level up.
5. **`x-app: &app`** is a block of shared settings, merged into each app service with `<<: *app`: `init: true` (a tiny init process that passes signals on and cleans up), `restart: unless-stopped`, the 30-second grace period (Production Config 1's shutdown needs more than Docker's 10 s default), and the shared `.env`.
6. **Volumes** keep data when containers are replaced: the databases, the queue, and the photos.

## Seeing the system in Compose
<!-- bite: 3d8ee8a8-724b-42e2-a5c9-7dfb0f31b804 -->

Every container, the order they start in, and the only ports reachable from the machine.

![postgres becomes healthy, then migrate runs as migrator and exits successfully, then api and worker start; notifications waits for the queue Redis and reaches the API at api:50051; the gateway — a service in this file — sends requests to api:8000 and notifications:8100; only the gateway's 8080 and the Jaeger and Prometheus dashboards are published, all on 127.0.0.1; the API, Postgres, both Redis servers, gRPC and the metrics ports stay on the internal network](../../../images/fa-compose.svg)

## Step 2: photos and certificates
<!-- bite: 6cbfcd6d-df51-46ab-bf8b-134bb9e2fdcb -->

Two things a single server hides, and how they change.

**About photos.** A Docker volume works on one server. With two servers, each has its own volume, and half the photos go missing. Real deployments put uploads in **object storage** (Amazon S3, Cloudflare R2, or MinIO, which you can run yourself; see [[devops/minio-guide|MinIO]]). The menu photo code from Security 2 and the worker from Background Jobs 1 would then read and write through an S3 client instead of the file system. One server with a volume is fine for Mama Put today; know that it's the first thing to change when you add a second (Scaling Out 2 does exactly this).

**About TLS between services** (Calling Safely 3): mount the certificate files into the `api` and `notifications` containers as read-only volumes, and point their config at the paths. The private keys are secrets, so they come from the same place as `.env` — or as mounted secret files read via the `_FILE` convention from Production Config 1 — never from the image.

## Step 3: running it
<!-- bite: 628a0f3b-ba6b-477c-9e59-fb9f243d1540 -->

```bash
cp .env.example .env          # then fill in real values
docker compose up -d --build
docker compose ps
```

`ps` should show `postgres`, both Redis servers and the app services as running and (where they have checks) healthy, and `migrate` as exited with code 0.

Useful commands:

```bash
docker compose logs -f api notifications     # follow the JSON logs (pipe through jq to read)
docker compose exec postgres psql -U postgres mama_put
docker compose run --rm migrate               # run migrations again, after adding one
docker compose up -d --build api              # rebuild and replace just the API
docker compose down                           # stop everything (volumes are kept)
```

Now test the shutdown: send some requests in a loop, run `docker compose restart api`, and check that none of them failed. Then test the config check: remove `JWT_SECRET` from `.env`, `docker compose up -d api`, and read `docker compose logs api` — it should refuse to start, by name, having printed no values.

## The Python in this lesson
<!-- bite: 0ece30d7-ba67-4246-8b14-747414001fc0 -->

1. **`depends_on` with conditions**: `service_healthy` gates on healthchecks; `service_completed_successfully` gates the apps on the one-shot migrate exiting 0. Start order is data in the file, reviewed like code — not a wiki page.
2. **Per-service `DATABASE_URL`**: the same file encodes three identities (migrator for migrate, `mama_put_app` for api/worker, `notifications` for its service). Least privilege from Production Config 2 is *wired here*, not just documented.
3. **`x-app` YAML anchors**: one shared block (`init`, grace period, env file) merged into four services — change the grace period once, everywhere.
4. **Loopback-only published ports**: `127.0.0.1:8080:8080` binds the gateway to this machine only. Publishing is a deliberate, greppable act per port.
5. **Healthcheck via the app's own `/readyz`**: Compose's probe is an HTTP GET to the same readiness route Production Config 1 defined — one definition of ready, used by platform and humans alike.

## Your project so far
<!-- bite: 88d892df-e8a5-4828-85b6-295681102859 -->

```text
mama-put/
├── compose.yaml                  ← NEW: the whole system, in order, one door
├── ops/
│   ├── prometheus.yml            ← scrapes api:9464 / notifications:9465 by service name
│   └── postgres-init/            ← role creation on first boot (from Production Config 2)
└── gateway/ notifications/ api/  ← each: own Dockerfile from Production Config 2
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 0784055f-76f9-4d29-96e2-2e03ef4b4922 -->

1. **Publishing every port "temporarily".** Unpublished is the default that keeps gRPC, metrics and Postgres off the internet. Publish the gateway; reach the rest by service name.
2. **Migrations inside the app image's entrypoint.** Racing copies and wrong credentials. One-shot `migrate` service, as migrator, gating start on `service_completed_successfully`.
3. **One database user in the file.** The Compose credentials *are* the least-privilege wiring: migrator only for migrate, app role for serving.
4. **No health gating.** `depends_on` without conditions starts dependents against databases that aren't ready — errors only a window of start-up logs explains. Healthy/completed conditions, always.
5. **Grace period left at Docker's 10 s default.** Production Config 1's drain (5 s notice + finish) doesn't fit. `stop_grace_period: 30s` in the shared block.
6. **Photos on a volume, forever.** Fine on one server; the first thing to change at two. Know it before Scaling Out forces the lesson.

## Check your understanding
<!-- bite: c298b9d9-c5b9-4d21-afd7-b5729db0bcb5 -->

Try each one before you open the answer.

1. <!-- q: exact id="840d049d" answer="8080" -->
   In the Compose file, which host port is the one published front door (bound to 127.0.0.1)?

   <details><summary>Answer</summary>

   8080 — the gateway's. Everything else (8000, 8100, 50051, 9464, Postgres, both Redis) stays on the internal network, reachable by service name only. Caddy later fronts the gateway alone on 443.

   </details>

2. <!-- q: open id="006e1278" -->
   A deploy's migration fails. Walk what Compose does, and contrast it with migrations running at app start-up.

   <details><summary>Answer</summary>

   `migrate` exits non-zero; `api`/`worker` gated on `service_completed_successfully` never start, so the old version keeps serving and the failure is loud in one place. Start-up migrations instead race between copies and run with the app's row-only credentials (which can't DDL anyway).

   </details>

3. <!-- q: mcq id="d7421bb6" -->
   Which credentials does the `api` service use in this file?

   - [x] `mama_put_app` — row privileges only, via default privileges
   - [ ] `migrator`
   - [ ] the `postgres` superuser
   - [ ] `notifications`

   <details><summary>Answer</summary>

   `mama_put_app`. `migrator` appears exactly once in the file — the one-shot migrate service. The superuser appears nowhere in app services; least privilege is encoded in the Compose credentials, not in a README.

   </details>

4. <!-- q: exact id="ad547db4" answer="30" -->
   The shared `x-app` block sets `stop_grace_period` to how many seconds, and why that number over Docker's default?

   <details><summary>Answer</summary>

   30 seconds (vs Docker's 10-second default). Production Config 1's polite shutdown needs 5 s of readiness notice plus request/stream draining; 10 s would SIGKILL mid-drain.

   </details>

5. <!-- q: gap id="139c9d10" answers="volume|volumes" -->
   Photos survive container replacement today because they live on a Compose ___ — the first thing that must change when a second server arrives.

   <details><summary>Answer</summary>

   A **volume** (shared by api/worker on one host). Two servers would each see their own volume and lose half the photos — object storage (S3/R2/MinIO) is the fix Scaling Out 2 applies.

   </details>

## Practice
<!-- bite: 1febb74b-8d0b-42e1-a09a-d05ca6493d07 -->

1. Write `compose.yaml` as above, bring the stack up from empty volumes, and check `docker compose ps` (migrate exited 0, everything else healthy/running).
2. Run the two drills: restart-under-load loses no requests; missing `JWT_SECRET` refuses start-up by name in the logs.

**Done when** one command builds and starts the whole system; only loopback ports are published (verify with `ss`/the host firewall view — no 8000/8100/50051/5432/6379 on the host); a failed migration blocks the new version from starting; and the restart drill completes with zero failed requests in the client log.

## Before moving on
<!-- bite: 9432af97-4373-4de2-b3d2-27cf06b096ee -->

One file, one command, ordered start, least-power credentials, one door. Mama Put can now be rebuilt from nothing by anyone who can read a Compose file — which is the actual definition of "deployed".

Next, the system stops being one copy of everything: three API copies behind the gateway, sharing nothing they shouldn't, deploying one at a time.

**Next:** [[backend/frameworks/fastapi/08-production/088-scaling-out-1|Scaling Out 1: Three Copies Behind the Gateway]]. Three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time.

## Related
<!-- bite: 630f945e-abd3-4701-a6f7-6a19667d540d -->

- [[backend/frameworks/fastapi/08-production/086-production-config-and-docker-2|Previous: Production Config and Docker 2]]
- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] — the service this file publishes as the only door
- [[devops/minio-guide|MinIO]] — object storage when the photos volume stops being enough

## About this lesson
<!-- bite: 37a594dd-35d2-4fac-9196-c6b54158f862 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3]] in FastAPI/Compose idiom, and not run. Adaptations pinned: the whole system assembles in one `compose.yaml` with **this subject's gateway service present** (batch 10's second FastAPI app, published alone on `127.0.0.1:8080`, Caddy later fronting the gateway only on 443); start order is encoded by conditions (`service_healthy` for Postgres/Redis, `service_completed_successfully` for the one-shot migrator-run migrate gating api+worker); per-service credentials wire Production Config 2's least privilege into the file (migrator only for migrate, `mama_put_app` for api/worker, `notifications` for its own database); healthchecks probe the same `/readyz` route from Production Config 1; the shared `x-app` block carries `init`, `restart: unless-stopped`, the 30 s grace period (vs Docker's 10 s default) and the env file; photos stay on a volume with the object-storage migration named as the Scaling Out 2 change. Live-check risks: Compose condition semantics in the installed Compose version, healthcheck `start_period` tuning against cold starts, secret-file mounting for `_FILE` settings, and volume ownership for the non-root app user.
- **Level:** Advanced. Lesson 87, part 3 of 3 on production config and Docker, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the whole-system Compose file (infra, one-shot migrate as migrator, api, worker, notifications, gateway, Jaeger, Prometheus), dependency-ordered startup via health conditions, loopback-only publishing with the gateway as the one door, per-service least-privilege credentials, volumes (and their scaling limit), and running drills against shutdown and config refusal.
