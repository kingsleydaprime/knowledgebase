---
id: aa7ebb4c-be37-4203-b17d-e6408bb265e8
---

# Production Config and Docker 3: The Whole System in Compose

**Docker Compose is one YAML file that describes a whole system of containers — their images, networks, volumes, secrets and start order — and one command that starts, stops and links them all.**

## Before you start
<!-- bite: cc017e3a-3369-4b17-a858-72315a8e48bf -->

You should have [[backend/frameworks/axum/08-production/093-production-config-and-docker-2|Production Config and Docker 2]]: four images (api, worker, notifications, gateway) built from one Dockerfile, with the query cache committed. You need Docker with Compose (`docker compose version`).

After this lesson you will be able to:

1. Start the whole system — three programs, the gateway, Postgres, two Redises, NATS, Jaeger, Prometheus and Caddy — with one command.
2. Keep the inside of the system unreachable from outside, with one published door.
3. Hand secrets to containers as files, not environment variables.
4. Start services in health-gated order, so nobody meets a database that isn't ready.

## What Docker Compose is
<!-- bite: d0a30934-f7bb-4f82-8f2e-09fca9d30e18 -->

Each program is a sealed image — but Mama Put is twelve containers that must start in the right order, find each other by name, share volumes, keep secrets as files, and expose exactly one door. How does one file start all of it? Each service is reached by its name, its data survives in volumes, and networks decide who may reach whom, so the file is both the startup script and the network diagram.

This is part 3, the last of the production-config lessons. [[backend/frameworks/axum/08-production/093-production-config-and-docker-2|Part 2]] built the images. This part starts everything, sealed inside two networks with the gateway as the one door ahead of Caddy.

## Where we stopped
<!-- bite: 6e48ab51-316f-4092-bcc5-88b667a40cfe -->

Four images build. Running Mama Put still means starting Postgres, two Redises, NATS, Jaeger and Prometheus by hand, exporting each program's settings from its own `.env`, and remembering which port each thing landed on. A server needs the same thing, every time, in one command — and the inside of the system unreachable from outside it.

## Think of it like this
<!-- bite: 34988b32-5d77-4b41-9de9-43ec554ea638 -->

Think of a compound with one gate. The gateman (Caddy, with the gateway beside him — [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]]'s one front door) decides who comes in. Inside the wall, the kitchen, the stores and the boys' corner pass things between themselves by name, and no outsider can reach them directly, knock on the kitchen window, or climb in over the back wall. The keys to the stores hang inside, in files only the named person may read.

**Where the picture stops working.** A compound wall is physical. Ours is two Docker networks declared in YAML: `edge`, which the outside can reach, and `backend`, marked internal, which nothing outside can reach at all. The file below is the wall, written down.

## Terms used in this lesson
<!-- bite: dec4750f-4a28-46f6-bedf-be279b54c848 -->

1. **Service**: This is one container in the Compose file, reached by the other containers under its name.
2. **Volume**: This is storage that lives outside a container and survives its recreation, like Postgres's data and NATS's streams.
3. **Internal network**: This is a Compose network nothing outside can reach: containers on it talk to each other and to nothing else.
4. **Secret file**: This is a file mounted into a container at `/run/secrets/<name>`, read by the program through its `_FILE` setting instead of an environment variable.

## Step 3: the whole system in Compose
<!-- bite: cb2dec35-436d-4e68-a67b-73ab200ea440 -->

`compose.yaml`, in parts. First the shared settings and the stores:

```yaml
# The whole of Mama Put on one machine: docker compose up -d --build
# Two networks: `edge` is what the outside reaches (Caddy, and through it the gateway); `backend` is
# internal only: nothing outside can reach Postgres, Redis, NATS or the other services.

name: mama-put

x-api-env: &common-env
  NATS_URL: nats://nats:4222
  CACHE_REDIS_URL: redis://redis-cache:6379/0
  LIMITS_REDIS_URL: redis://redis-limits:6379/0
  OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4317
  METRICS_ADDR: 0.0.0.0:9100

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: mama
      POSTGRES_PASSWORD_FILE: /run/secrets/postgres_password
      POSTGRES_DB: mamaput
    secrets: [postgres_password]
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./deploy/postgres-init.sql:/docker-entrypoint-initdb.d/10-notifications.sql:ro
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "mama", "-d", "mamaput"]
      interval: 5s
    networks: [backend]

  redis-cache:
    image: redis:7-alpine
    command: ["redis-server", "--maxmemory", "64mb", "--maxmemory-policy", "allkeys-lru", "--save", ""]
    networks: [backend]

  redis-limits:
    image: redis:7-alpine
    command: ["redis-server", "--maxmemory", "64mb", "--maxmemory-policy", "noeviction"]
    networks: [backend]

  nats:
    image: nats:2-alpine
    command: ["-js", "-sd", "/data", "-m", "8222"]
    volumes: [natsdata:/data]
    networks: [backend]

  jaeger:
    image: jaegertracing/jaeger:2.11.0
    ports: ["127.0.0.1:16686:16686"]   # its web page, for this machine only
    networks: [backend]

  prometheus:
    image: prom/prometheus:v3.7.3
    command: ["--config.file=/etc/prometheus/prometheus.yml"]
    volumes:
      - ./deploy/prometheus.compose.yml:/etc/prometheus/prometheus.yml:ro
      - ./deploy/alerts.yml:/etc/prometheus/alerts.yml:ro
    ports: ["127.0.0.1:9090:9090"]
    networks: [backend]
```

1. **`x-api-env`** is a YAML anchor: settings several services share, written once and merged in with `<<: *common-env`.
2. **Each service is reached by its name**: `redis://redis-cache:6379`, `nats://nats:4222`. Compose's network has its own name lookup.
3. **Postgres keeps its data in a volume**, `pgdata`, so it survives the container being recreated. Its password comes from a secret file (`POSTGRES_PASSWORD_FILE`), and `deploy/postgres-init.sql` runs once, on a new volume, making notifications' user and database:

```sql
-- Run once, when the Postgres volume is new: the notifications service's own user and database.
-- Change the password, and put the same one in NOTIFICATIONS_DATABASE_URL.
CREATE USER notifications WITH PASSWORD 'change-me';
CREATE DATABASE mamaput_notifications OWNER notifications;
REVOKE CONNECT ON DATABASE mamaput FROM PUBLIC;
GRANT CONNECT ON DATABASE mamaput TO mama;
```

4. **NATS keeps its streams in a volume too** (`-sd /data`), so events waiting for a reader survive a restart.
5. **Jaeger and Prometheus** publish their pages on `127.0.0.1` only: this machine can look, the internet can't.

The API:

```yaml
  api:
    image: ${REGISTRY:-mama-put}/api:${TAG:-dev}   # built here, or pulled by deploy.sh
    build: { context: ., target: api }
    environment:
      <<: *common-env
      DATABASE_URL_FILE: /run/secrets/database_url
      JWT_SECRET_FILE: /run/secrets/jwt_secret
      STAFF_KEY_FILE: /run/secrets/staff_key
      PAYSTACK_SECRET_KEY_FILE: /run/secrets/paystack_secret_key
      PUBLIC_URL: ${PUBLIC_URL:-http://localhost}
      ALLOWED_ORIGINS: ${ALLOWED_ORIGINS:-http://localhost}
      AUTH_ISSUER: ${AUTH_ISSUER:-http://localhost:9000}
      AUTH_JWKS_URL: ${AUTH_JWKS_URL:-http://localhost:9000/jwks.json}
      SERVICE_KEYS: notifications=/run/secrets/notifications_public_key
      LISTEN_ADDR: 0.0.0.0:8080
      GRPC_ADDR: 0.0.0.0:50051
      APP_ENV: production
      BEHIND_PROXY: "true"
      SHUTDOWN_DRAIN_SECONDS: "5"
      UPLOAD_DIR: /data/uploads
    secrets: [database_url, jwt_secret, staff_key, paystack_secret_key, notifications_public_key]
    volumes: [uploads:/data/uploads]
    depends_on:
      postgres: { condition: service_healthy }
    # No shell or curl in the image: the program checks itself.
    healthcheck:
      test: ["CMD", "/usr/local/bin/mama-put", "healthcheck"]
      interval: 10s
      start_period: 20s
    stop_grace_period: 20s   # the 5 s drain, then requests in progress
    networks: [backend]   # only the gateway (and Caddy through it) can reach the API now
```

1. **Secrets as files**: `JWT_SECRET_FILE: /run/secrets/jwt_secret`, and the `secrets:` list says which files this container may see. [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]' `_FILE` support reads them.
2. **`LISTEN_ADDR: 0.0.0.0:8080`**: every network the container is on, so Caddy can reach it.
3. **`depends_on` with `service_healthy`**: the API waits for Postgres to answer `pg_isready`. The worker and notifications wait for the API's own health check, because the API runs the migrations.
4. **`stop_grace_period: 20s`**: after SIGTERM, 5 seconds of draining, then up to 15 for requests in progress, before Docker kills it.
5. **`image` and `build` together**: `docker compose up --build` builds it here; CI and Deployment 2's `deploy.sh` pulls the one CI built, by commit.

The worker still reads plain environment variables, so its settings come from the shell (`${WORKER_DATABASE_URL}`); moving it to `Settings` and `_FILE` is [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]' first practice.

The gateway, the worker and notifications, in the same file:

```yaml
  gateway:
    image: ${REGISTRY:-mama-put}/gateway:${TAG:-dev}
    build: { context: ., target: gateway }
    environment:
      API_URL: http://api:8080
      NOTIFICATIONS_URL: http://notifications:3100
      GENERAL_RATE_LIMIT: ${GENERAL_RATE_LIMIT:-600}
      LISTEN_ADDR: 0.0.0.0:8080
    depends_on:
      api: { condition: service_healthy }
      notifications: { condition: service_started }
    networks: [edge, backend]   # the one door: reachable from Caddy, reaches both services

  worker:
    image: ${REGISTRY:-mama-put}/worker:${TAG:-dev}
    build: { context: ., target: worker }
    environment:
      <<: *common-env
      DATABASE_URL: ${WORKER_DATABASE_URL:?set WORKER_DATABASE_URL to the API database URL}
      GRPC_ADDR: 0.0.0.0:50051
    depends_on:
      api: { condition: service_healthy }
    networks: [backend]

  notifications:
    image: ${REGISTRY:-mama-put}/notifications:${TAG:-dev}
    build: { context: ., target: notifications }
    environment:
      <<: *common-env
      DATABASE_URL: postgres://notifications:${NOTIFICATIONS_DB_PASSWORD:-change-me}@postgres:5432/mamaput_notifications
      API_GRPC_URL: http://api:50051
      NOTIFICATIONS_HTTP_PORT: "3100"
    depends_on:
      api: { condition: service_healthy }
    networks: [backend]
```

1. **The gateway joins the API's published surface**: Caddy now fronts the gateway, not the API (API Gateway's step 5, made real here). The API leaves the `edge` network; only the gateway sits on both.
2. **The worker waits for the API**, because the API runs the migrations its jobs read and write.
3. **Settings still differ per program** (the worker's plain environment is part 1's practice item, unchanged here); the networks, volumes and secret files are shared.

And Caddy, in front of the gateway:

```text
# Caddy: HTTPS with a free certificate for the real domain, and every request passed to the gateway.
{$SITE_ADDRESS:localhost} {
	encode zstd gzip
	reverse_proxy gateway:8080 {
		# Ask the API's /readyz through the gateway's fallback; while it says "stopping", send nothing new.
		health_uri /readyz
		health_interval 2s
		# Live streams (kitchen events, MCP) must reach the client at once, not in batches.
		flush_interval -1
	}
}
```

Caddy gets HTTPS certificates by itself for a real domain (`SITE_ADDRESS=api.mamaput.example`), and checks the API's `/readyz` (which the gateway's fallback proxies) every 2 seconds, so a draining copy gets nothing new. `flush_interval -1` sends live streams ([[backend/frameworks/axum/05-what-real-products-need/053-real-time-1|Real-time Updates 1]]' kitchen events, MCP) to the client at once instead of in batches.

### Two networks

```yaml
networks:
  edge: {}
  backend: { internal: true }
```

`backend` is **internal**: containers on it can reach each other, and nothing else, in or out. Postgres, Redis, NATS, the API, the worker and notifications live only there. The gateway is on both; Caddy only on `edge`. So the only way in from outside is ports 80 and 443, through Caddy, to the gateway, to the services. The gRPC port, the metrics ports, the databases: none of them are reachable from outside, and that's [[backend/frameworks/axum/04-who-can-do-what/035-security-1|Security 1]]' "on a private network" made real.

![The Compose layout: Caddy alone publishes 80 and 443 on the edge network; the gateway sits on edge and backend as the one door; everything else — the API, worker, notifications, Postgres, both Redises, NATS, Jaeger and Prometheus — lives only on the internal backend network with nothing published](../../../images/ax-compose-networks.svg)

Prometheus reads the containers by name, in `deploy/prometheus.compose.yml`:

```yaml
# The same as prometheus.yml, with the containers' names instead of 127.0.0.1.
global:
  scrape_interval: 15s
rule_files: [alerts.yml]
scrape_configs:
  - job_name: api
    static_configs: [{ targets: ["api:9100"] }]
  - job_name: worker
    static_configs: [{ targets: ["worker:9101"] }]
  - job_name: notifications
    static_configs: [{ targets: ["notifications:9102"] }]
```

## Step 4: running it
<!-- bite: 18db2857-d1d4-4db8-af4e-72475a1d3fc4 -->

Make the secrets once (never in git):

```bash
mkdir -p secrets
openssl rand -hex 32 > secrets/jwt_secret
openssl rand -hex 16 > secrets/staff_key
openssl rand -hex 16 > secrets/postgres_password
echo "postgres://mama:$(cat secrets/postgres_password)@postgres:5432/mamaput" > secrets/database_url
echo "sk_test_your_paystack_key" > secrets/paystack_secret_key
```

Then:

```bash
docker compose up -d --build
docker compose ps
```

`ps` should show every service running, and the API `healthy` once its `healthcheck` has passed. `docker compose logs -f api` shows its JSON lines; `docker compose stop api` should show `stopping` with `SIGTERM` and an exit well inside the grace period.

These runs are listed to do: the image build was started on the laptop, and the Compose run, an order paid through it and the `docker stop` timing are on the list of checks still to run.

## The Rust in this lesson
<!-- bite: d0c42278-88e0-44d3-88d2-a9fa35cf2345 -->

This part is mostly YAML, so the Rust list is short — the offline-build items are [[backend/frameworks/axum/08-production/093-production-config-and-docker-2|part 2]]'.

1. **The `_FILE` settings consumed here**: every `NAME_FILE` in the Compose sections above is read by part 1's `Reader::secret` — the Compose file and the Rust reader are two halves of one convention.
2. **`mama-put healthcheck`** as a Compose `CMD`: the image has no shell, so Docker's health check execs the program itself with the argument part 1 added, and reads its exit code.
3. **YAML anchors** (`x-api-env`, `<<: *common-env`): shared settings written once and merged into each service — the same instinct as one `Settings` struct, in YAML.

## Your project so far
<!-- bite: 676bb3a1-bfeb-4db7-8d05-0cc01a16dfc6 -->

```text
mama-put/
├── Dockerfile                    ← NEW: cargo-chef, distroless nonroot; targets api, worker, notifications, gateway
├── .dockerignore                 ← NEW
├── .sqlx/ · notifications/.sqlx/ ← NEW: the query caches, in git
├── compose.yaml                  ← NEW: the whole system; edge and internal backend networks; secrets
├── secrets/                      ← NEW, not in git: one file per secret
└── deploy/
    ├── postgres-init.sql         ← NEW: notifications' user and database
    ├── prometheus.compose.yml    ← NEW: scrape by container name
    └── Caddyfile                 ← NEW: HTTPS, health checks, streaming
```

## Common mistakes
<!-- bite: 2a30b834-d21c-42c2-9107-7b8323b2fd67 -->

1. **No `.dockerignore`.** `target/` makes every build slow, and `keys/` and `.env` end up in the image.
2. **One `COPY . .` before building dependencies.** Every code change rebuilds every crate. Cook the dependencies first.
3. **A full OS image to run one program.** Distroless, as a non-root user.
4. **Forgetting the query cache.** The offline build fails; refresh `.sqlx` with every query change.
5. **Every container on one network with published ports.** Keep the inside internal; one way in.
6. **Secrets in `environment:`.** `docker inspect` shows them. Secret files.
7. **`depends_on` without a health condition.** "Started" isn't "ready".

## Check your understanding
<!-- bite: 2324adb4-4b47-41a3-8428-8f819c192ef7 -->

Try each one before you open the answer.

1. <!-- q: open id="f907b5b4" -->
   What does cargo-chef change about rebuilding after a one-line code change?

   <details><summary>Answer</summary>

   The dependencies are built in their own layer, from a recipe that only changes when `Cargo.lock` does, so Docker reuses that layer and only our own code is rebuilt.

   </details>

2. <!-- q: open id="a8c2c1ce" -->
   Why can't the API's container use `curl` for its health check, and what does it use instead?

   <details><summary>Answer</summary>

   The distroless image has no shell or curl. It runs `mama-put healthcheck`, which asks the API's own `/readyz` and exits 0 or 1.

   </details>

3. <!-- q: mcq id="e04d5715" -->
   Which containers can the internet reach, and how is that enforced?

   - [x] Only Caddy, on ports 80 and 443: the `backend` network is internal (nothing on it is reachable from outside), only Caddy publishes ports, and the gateway — reachable from Caddy on `edge` — is the one door to the services
   - [ ] Every service, on its own published port
   - [ ] The API directly, with Caddy optional
   - [ ] Postgres, because the API needs it

   <details><summary>Answer</summary>

   Only Caddy, on 80 and 443. The `backend` network is internal, so nothing on it can be reached from outside, and only Caddy publishes ports to the world. The gateway sits on both networks as the one front door.

   </details>

4. <!-- q: open id="05028644" -->
   Why do the worker and notifications wait for the API to be healthy, not just Postgres?

   <details><summary>Answer</summary>

   Because the API runs the database migrations when it starts. Until it's healthy, the tables they need may not be there yet.

   </details>

5. <!-- q: exact id="ea784a9b" answer="20" -->
   The API's service sets `stop_grace_period: 20s`: 5 seconds of draining, then requests in flight. How many seconds of grace does Docker give it in all?

   <details><summary>Answer</summary>

   20 seconds: the 5-second drain (saying "not ready" while still serving, so Caddy stops sending) plus up to 15 for requests in progress to finish, before Docker sends SIGKILL.

   </details>

6. <!-- q: mcq id="c572d72d" -->
   A secret is handed to the API container as `JWT_SECRET_FILE: /run/secrets/jwt_secret`. Why a file, not the environment?

   - [x] Environment variables are visible in `docker inspect`, copied into child processes and collected by crash reporters; a secret file is readable only by the program that mounts it
   - [ ] Files are faster to read
   - [ ] Docker forbids secret-shaped environment variables
   - [ ] The `_FILE` convention is required by Compose

   <details><summary>Answer</summary>

   Environment variables aren't secret: `docker inspect` shows them, they're copied into child processes, and crash reporters love to collect them. A mounted file at `/run/secrets/<name>` is readable only by the program, and part 1's `Reader::secret` reads it through the `_FILE` name.

   </details>

## Practice
<!-- bite: 052a6614-4939-43b5-a544-dca009d1c884 -->

1. Build all three images and compare their sizes with `docker images`.
2. Add a `migrate` service that runs the migrations once and exits, and make the API and worker wait for it (`service_completed_successfully`). Why is that better than the API migrating at start, with two API copies?
3. Run two copies of the API (`docker compose up -d --scale api=2`) and watch Caddy share requests between them.

**Done when** `docker compose up -d --build` starts everything, the API reports `healthy`, an order placed through Caddy gets its receipt in notifications' log, and `docker compose stop api` shows a clean SIGTERM stop.

## Before moving on
<!-- bite: acbda501-5e81-4654-a537-032dc2332005 -->

Mama Put now runs anywhere Docker runs, the same way every time, with the inside sealed off and secrets kept as files. The last step is making that happen by itself: every change tested, built and deployed, safely, without anyone typing these commands on a server. And one copy is still one machine's worth of Mama Put: the next lessons put several API copies behind the gateway's own load balancing.

**Next:** [[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1: Three Copies Behind the Gateway]]. Three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time.

## Related
<!-- bite: e383b77e-83ed-451c-8ef0-5d9b3e377fa6 -->

- [[backend/frameworks/axum/08-production/095-scaling-out-1|Next: Scaling Out 1: Three Copies Behind the Gateway]]
- [[backend/frameworks/axum/08-production/093-production-config-and-docker-2|Previous: Production Config and Docker 2]]
- [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|The same lesson in net/http]] — a static Go binary on distroless, and the same Compose layout
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL]] — the checked queries the cache keeps working

## About this lesson
<!-- bite: 23c1a38f-0889-4b73-8a48-ca1ce61224e6 -->

- **Not run yet:** brought to the standard on 2026-12-13 (question line, Before/"What Docker Compose is"/Where/think/terms front matter, picture, tagged quiz, stale "lesson N" mentions now named links, `**Next:**` hand-off corrected to Scaling Out 1 and Previous added, About corrected) without running the code again. Two alignment fixes against the finished gateway lesson: the Compose file gains the `gateway` service (Caddy fronts the gateway, the API leaves the `edge` network) and the worker/notifications service blocks it previously only described in prose.
- **Level:** Advanced. Lesson 94, part 3 of 3 on production config and Docker, in the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.88 or later, Docker with Compose v2, cargo-chef and distroless images. Covers a Compose file for the whole system — shared settings, health-gated start order, volumes, secret files, two networks (edge and internal backend) with the gateway as the one door and Caddy in front, and Prometheus by container name. The image build, the Compose run and the stop timing are listed to run later.
