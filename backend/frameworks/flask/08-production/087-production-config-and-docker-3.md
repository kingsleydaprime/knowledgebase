---
id: dc2bd22b-6347-4383-bb9d-6ed0af2d2af4
---

# Production Config and Docker 3: The Whole System in Compose

**Docker Compose is a file describing a set of containers that work together, services, networks, volumes, start order and published ports, and one command (`docker compose up`) that runs the whole set.**

## Before you start
<!-- bite: abf55a3e-353e-434f-9b88-1d2c7393e7af -->

You should have least-power users and Dockerfiles from [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Production Config and Docker 2]], the gateway from [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]], and health endpoints from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]].

After this lesson you will be able to:

1. Assemble the whole system in one Compose file: infra, one-shot migrate, api, worker, notifications, gateway, observability, starting in dependency order.
2. Publish exactly one port (the gateway's, on loopback) and keep everything else on the internal network.
3. Keep photos and certificates straight about what volumes can and can't survive scaling.

## What Docker Compose is
<!-- bite: 6e062261-ecac-47ab-bb6b-af38f3b22d17 -->

We have, scattered across the course: a gateway, an API, a worker, notifications, two Redis servers, Postgres, Jaeger, Prometheus, fake Paystack for tests, and three database users with different powers. So how does all of it start, in order, with one command, and exactly one door open? Each service is built from its Dockerfile (Production Config and Docker 2), finds the others by name on the internal network, and starts only when what it needs is ready.

This is part 3 of 3. Here: the whole system in `compose.yaml`, what lives where, photos and certificates, and running it.

## Where we stopped
<!-- bite: ff5870fb-3bf6-4208-9e1c-806e11ee84e8 -->

Individually, everything runs: the API on your laptop, the worker in a second terminal, notifications in a third, infra containers started by hand in the right order (which order? ask whoever set it up last). Nobody can write down "how to start Mama Put" in one command, and the gaps between the pieces, which port is public, which database user runs migrations, live in tribal knowledge.

## Terms used in this lesson
<!-- bite: 074b4836-a7d9-4140-86a7-bdd8e90bd858 -->

1. **Service**: This is one container definition in Compose: an image (built or pulled), environment, volumes, dependencies.
2. **Healthcheck**: This is Compose asking a container "are you ready?" on an interval; `depends_on: condition: service_healthy` gates dependents on the answer.
3. **Volume**: This is durable storage owned by Compose, surviving container replacement: databases, queue data, photos.
4. **Published port**: This is a host binding (`127.0.0.1:8080:8080`): the only way in from outside the Compose network. Unpublished means containers-only.
5. **One-shot service**: This is a service meant to run once and exit (migrations), whose successful exit gates everything after it.

## Step 1: the whole system in Compose
<!-- bite: 0362a4a7-6da8-402f-8a29-188681c1382a -->

`compose.yaml`, at the top of `mama-put/`, the gateway service included (this subject built one in API Gateway; it is the front door, not an afterthought):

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
    command: ["python", "scripts/migrate.py"]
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
    volumes: [photos:/app/uploads/photos]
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
    command: ["python", "worker.py"]
    environment:
      DATABASE_URL: postgres://mama_put_app:${APP_DB_PASSWORD}@postgres:5432/mama_put
      QUEUE_REDIS_URL: redis://queue-redis:6379
      CACHE_REDIS_URL: redis://cache-redis:6379
    volumes: [photos:/app/uploads/photos]
    depends_on:
      migrate: { condition: service_completed_successfully }

  notifications:
    <<: *app
    build: { context: ., dockerfile: notifications/Dockerfile }
    environment:
      NOTIFICATIONS_DATABASE_URL: postgres://notifications:${NOTIFICATIONS_DB_PASSWORD}@postgres:5432/mama_put_notifications
      QUEUE_REDIS_URL: redis://queue-redis:6379
      API_GRPC_URL: api:50051
    depends_on:
      queue-redis: { condition: service_healthy }

  gateway:
    <<: *app
    build: { context: ., dockerfile: gateway/Dockerfile }
    environment:
      API_URL: http://api:8000
      NOTIFICATIONS_URL: http://notifications:8100
      QUEUE_REDIS_URL: redis://queue-redis:6379
      BEHIND_PROXY_HOPS: "0"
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

## Step 1 continued: what the Compose file does
<!-- bite: be515df0-2051-4c5c-9222-cd741f68e54e -->

That file is long, but it does six things.

1. **Every service finds the others by name.** Inside Compose's network, `postgres`, `queue-redis` and `api` are host names. Notifications reaches the API's gRPC server at `api:50051`, and the gateway reaches the API at `api:8000` and notifications at `notifications:8100`. (`ops/prometheus.yml` now scrapes `api:8000` and `notifications:8100` by service name instead of `host.docker.internal`, the Prometheus targets from Observability 2 rewritten for the network they now live on: one line each in that file.)
2. **Only what must be reachable is published**, and only on `127.0.0.1` for now: the gateway's port 8080 (the one front door), and the dashboards for you. The API's 8000 (including its undocumented `/metrics` view and `/livez`/`/readyz` probes), notifications' 8100, Postgres, both Redis servers, gRPC (50051) and the other internal ports aren't published at all; only other containers can reach them. That's gRPC 1's "never expose gRPC" and Observability 2's "metrics are internal", done by the network, with the gateway's `/metrics` refusal row as the second lock on the same door. In CI and Deployment 2, Caddy takes over port 443 in front of the gateway, and only the gateway.
3. **The start-up order is written down.** `migrate` waits for Postgres to be healthy, runs **as migrator** (`python scripts/migrate.py`, the by-path runner from Data with PostgreSQL 1, including its `-- migrate: no-transaction` handling for the concurrent index), and exits. `api` and `worker` wait for `migrate` to *finish successfully*, and the gateway waits for the API to be healthy. A failed migration means the new version never starts, which is exactly what you want. Note the credentials per service: the app processes connect as `mama_put_app` (rows only, Production Config and Docker 2), notifications as its own user through its own `NOTIFICATIONS_DATABASE_URL` (Splitting Out a Microservice 1's factory env var). Compose encodes the least-power split from the previous lesson.
4. **Passwords come from `.env`**, which is never committed. `${POSTGRES_PASSWORD:?...}` makes Compose refuse to start if it's missing: the same "fail fast" as `Settings()` (Production Config and Docker 1), one level up.
5. **`x-app: &app`** is a block of shared settings, merged into each app service with `<<: *app`: `init: true` (a tiny init process that passes signals on and cleans up), `restart: unless-stopped`, the 30-second grace period (Production Config and Docker 1's shutdown needs more than Docker's 10 s default), and the shared `.env`.
6. **Volumes** keep data when containers are replaced: the databases, the queue, and the photos.

One healthcheck detail worth naming: the slim image has no `curl`, so the API's healthcheck probes `/readyz` with the stdlib `urllib` one-liner above, the same readiness route Production Config and Docker 1 defined. One definition of ready, used by platform and humans alike.

## Seeing the system in Compose
<!-- bite: 1b5d774e-eb67-4aa1-86d1-30712d4dbb30 -->

Every container, the order they start in, and the only ports reachable from the machine.

![The whole system in one Compose file: Postgres becomes healthy, then the one-shot migrate runs as the migrator and exits successfully, then the API and worker start, notifications waits for the queue redis and reaches the API by service name, the gateway sends requests to the API and notifications, and only the gateway port and the two dashboard ports are published, all on loopback.](../../../images/fl11a-compose.svg)

## Step 2: photos and certificates
<!-- bite: 10057d3e-72a0-4e8c-afe7-ed767fad96cb -->

Two things a single server hides, and how they change.

**About photos.** A Docker volume works on one server. With two servers, each has its own volume, and half the photos go missing. Real deployments put uploads in **object storage** (Amazon S3, Cloudflare R2, or MinIO, which you can run yourself; see [[devops/minio-guide|MinIO]]). The menu photo code from Security 2 and the worker from Background Jobs 1 would then read and write through an S3 client instead of the file system. One server with a volume is fine for Mama Put today; know that it's the first thing to change when you add a second (Scaling Out 2 does exactly this).

**About TLS between services** (Calling Safely 3): mount the certificate files into the `api` and `notifications` containers as read-only volumes, and point their config at the paths: the `secrets_dir` mechanism from Production Config and Docker 1 is where they land (`/run/secrets`). The private keys are secrets, so they come from the same place as `.env`, never from the image.

## Step 3: running it
<!-- bite: 0ac9cdb2-d19f-4967-abe9-490549451641 -->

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

Now test the shutdown: send some requests in a loop, run `docker compose restart api`, and check that none of them failed (gunicorn's graceful drain plus [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s close order). Then test the config check: remove `JWT_SECRET` from `.env`, `docker compose up -d api`, and read `docker compose logs api`, it should refuse to start, by name, having printed no values.

Honest status, stated plainly as in the previous lesson: this Compose file was **not brought up** while it was written (no image builds were run in scratch). The grants and URLs it encodes were verified piecemeal (the init script's SQL against a scratch Postgres, the `/readyz` probe shape through the test client, the gunicorn flag arithmetic in the diagram script). The first full `docker compose up` is queued (see About this lesson): expect to fix start-period timings and any service-name typos there, in the open, rather than pretending they were verified here.

## The Python in this lesson
<!-- bite: 6ab40098-0a22-475a-837d-7438cc958f87 -->

1. **`depends_on` with conditions**: `service_healthy` gates on healthchecks; `service_completed_successfully` gates the apps on the one-shot migrate exiting 0. Start order is data in the file, reviewed like code, not a wiki page.
2. **Per-service database URLs**: the same file encodes three identities (migrator for migrate, `mama_put_app` for api/worker, `notifications` for its service, the last through its own `NOTIFICATIONS_DATABASE_URL`). Least privilege from Production Config and Docker 2 is *wired here*, not just documented.
3. **`x-app` YAML anchors**: one shared block (`init`, grace period, env file) merged into four services, change the grace period once, everywhere.
4. **Loopback-only published ports**: `127.0.0.1:8080:8080` binds the gateway to this machine only. Publishing is a deliberate, greppable act per port.
5. **Healthcheck via the app's own `/readyz`**, using stdlib `urllib` because slim images carry no `curl`: Compose's probe is an HTTP GET to the same readiness route Production Config and Docker 1 defined.

## Your project so far
<!-- bite: 54734916-87dd-4b2a-8dd1-7c54aab8ff6e -->

```text
mama-put/
├── compose.yaml                  ← NEW: the whole system, in order, one door
├── ops/
│   ├── prometheus.yml            ← scrapes api:8000 / notifications:8100 by service name
│   └── postgres-init/            ← role creation on first boot (from Production Config and Docker 2)
└── gateway/ notifications/ api/  ← each: own Dockerfile from Production Config and Docker 2
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: d08fcb8b-bd6f-4131-b0ee-6b8b0af90388 -->

1. **Publishing every port "temporarily".** Unpublished is the default that keeps gRPC, metrics and Postgres off the internet. Publish the gateway; reach the rest by service name.
2. **Migrations inside the app image's entrypoint.** Racing workers and wrong credentials. One-shot `migrate` service, as migrator, gating start on `service_completed_successfully`.
3. **One database user in the file.** The Compose credentials *are* the least-privilege wiring: migrator only for migrate, app role for serving.
4. **No health gating.** `depends_on` without conditions starts dependents against databases that aren't ready, errors only a window of start-up logs explains. Healthy/completed conditions, always.
5. **Grace period left at Docker's 10 s default.** Production Config and Docker 1's shutdown (readiness off, gunicorn drain, ordered close) doesn't fit. `stop_grace_period: 30s` in the shared block.
6. **Photos on a volume, forever.** Fine on one server; the first thing to change at two. Know it before Scaling Out forces the lesson.

## Check your understanding
<!-- bite: 4ab46d6c-d654-4496-a99b-2ec9ef1739c1 -->

Try each one before you open the answer.

1. <!-- q: exact id="f724897a" answer="8080" -->
   In the Compose file, which host port is the one published front door (bound to 127.0.0.1)?

   <details><summary>Answer</summary>

   8080, the gateway's. Everything else (8000, 8100, 50051, Postgres, both Redis) stays on the internal network, reachable by service name only. Caddy later fronts the gateway alone on 443.

   </details>

2. <!-- q: open id="8c2c97a0" -->
   A deploy's migration fails. Walk what Compose does, and contrast it with migrations running at app start-up.

   <details><summary>Answer</summary>

   `migrate` exits non-zero; `api`/`worker` gated on `service_completed_successfully` never start, so the old version keeps serving and the failure is loud in one place. Start-up migrations instead race between the four workers and run with the app's row-only credentials (which can't DDL anyway).

   </details>

3. <!-- q: mcq id="b5dd9497" -->
   Which credentials does the `api` service use in this file?

   - [x] `mama_put_app`, row privileges only, via default privileges
   - [ ] `migrator`
   - [ ] the `postgres` superuser
   - [ ] `notifications`

   <details><summary>Answer</summary>

   `mama_put_app`. `migrator` appears exactly once in the file, the one-shot migrate service. The superuser appears nowhere in app services; least privilege is encoded in the Compose credentials, not in a README.

   </details>

4. <!-- q: exact id="828bf065" answer="30" -->
   The shared `x-app` block sets `stop_grace_period` to how many seconds, and why that number over Docker's default?

   <details><summary>Answer</summary>

   30 seconds (vs Docker's 10-second default). Production Config and Docker 1's polite shutdown needs readiness-notice time plus gunicorn's graceful drain and the ordered close; 10 s would `SIGKILL` mid-drain.

   </details>

5. <!-- q: gap id="9f06aa8b" answers="volume|volumes" -->
   Photos survive container replacement today because they live on a Compose ___, the first thing that must change when a second server arrives.

   <details><summary>Answer</summary>

   A **volume** (shared by api/worker on one host). Two servers would each see their own volume and lose half the photos, object storage (S3/R2/MinIO) is the fix Scaling Out 2 applies.

   </details>

## Practice
<!-- bite: 2dd8867e-542c-460d-b4cc-f88db0319d06 -->

1. Write `compose.yaml` as above, bring the stack up from empty volumes, and check `docker compose ps` (migrate exited 0, everything else healthy/running).
2. Run the two drills: restart-under-load loses no requests; missing `JWT_SECRET` refuses start-up by name in the logs.

**Done when** one command builds and starts the whole system; only loopback ports are published (verify with `ss`/the host firewall view: no 8000/8100/50051/5432/6379 on the host); a failed migration blocks the new version from starting; and the restart drill completes with zero failed requests in the client log.

## Before moving on
<!-- bite: c6368e90-8c6e-484d-99a9-bf367b020036 -->

One file, one command, ordered start, least-power credentials, one door. Mama Put can now be rebuilt from nothing by anyone who can read a Compose file, which is the actual definition of "deployed".

Next, the system stops being one copy of everything: three API copies behind the gateway, sharing nothing they shouldn't, deploying one at a time.

**Next:** [[backend/frameworks/flask/08-production/088-scaling-out-1|Scaling Out 1: Three Copies Behind the Gateway]]. Three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time.

## Related
<!-- bite: b19c4d3a-72b6-4fbc-a183-123a91667bd6 -->

- [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Previous: Production Config and Docker 2]]
- [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]] — the service this file publishes as the only door
- [[devops/minio-guide|MinIO]] — object storage when the photos volume stops being enough

## About this lesson
<!-- bite: f816140b-8e89-4ee0-93b9-d4d8f2a25c99 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3]] in Flask/Compose idiom, and not run as a whole (no Compose bring-up in scratch). Adaptations pinned: the whole system assembles in one `compose.yaml` with **this subject's gateway service present** (API Gateway's third Flask factory, published alone on `127.0.0.1:8080`, Caddy later fronting the gateway only on 443, `BEHIND_PROXY_HOPS=0` until a proxy fronts it); start order encoded by conditions (`service_healthy` for Postgres/Redis, `service_completed_successfully` for the one-shot migrator-run migrate gating api+worker); per-service credentials wiring [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|lesson 086]]'s least privilege into the file (migrator only for migrate, `mama_put_app` for api/worker, `notifications` for its own database through its `NOTIFICATIONS_DATABASE_URL`); healthchecks probe the same `/readyz` route from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]], via stdlib `urllib` because slim images carry no curl; the shared `x-app` block carries `init`, `restart: unless-stopped`, the 30 s grace period (vs Docker's 10 s default) and the env file; photos stay on a volume with the object-storage migration named as the Scaling Out 2 change. Image pins: `postgres:17`, `redis:7` as everywhere in this subject. No new routes: the pin stays **63**. Live risks queued, first in this batch's entry: a full `docker compose up -d --build` from empty volumes on the pinned images, Compose condition semantics in the installed Compose version, healthcheck `start_period` tuning against cold gunicorn starts, secret-file mounting for `secrets_dir` settings, volume ownership for the non-root app user, and the migrations runner's `-- migrate: no-transaction` path (migration 005) inside the one-shot container.
- **Level:** Advanced. Part 3 of 3 on production config and Docker, in [[backend/frameworks/flask/index|Flask]]. Covers the whole-system Compose file (infra, one-shot migrate as migrator, api, worker, notifications, gateway, Jaeger, Prometheus), dependency-ordered startup via health conditions, loopback-only publishing with the gateway as the one door, per-service least-privilege credentials, volumes (and their scaling limit), and running drills against shutdown and config refusal.
