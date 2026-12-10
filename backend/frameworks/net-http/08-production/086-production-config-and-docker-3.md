---
id: b75d3ea2-278c-488f-abc0-2f6c1da0cdb6
---

# Production Config and Docker 3: The Whole System in Compose

**This lesson carries on from [[backend/frameworks/net-http/08-production/085-production-config-and-docker-2|Production Config and Docker 2: Least Power and the Dockerfile]].**

## Step 6: the whole system in Compose
<!-- bite: 38d561e8-8550-4828-9611-e36eb622be64 -->

`compose.yaml`, at the root of the repository:

```yaml
name: mama-put

x-go-service: &go-service
  restart: unless-stopped
  stop_grace_period: 30s
  read_only: true
  security_opt: ["no-new-privileges:true"]
  healthcheck:
    test: ["CMD", "/app", "healthcheck"]
    interval: 10s
    timeout: 3s
    retries: 3
    start_period: 10s
  networks: [backend, edge] # backend: the data stores; edge: the internet (Paystack, email, SMS)

services:
  caddy:
    image: caddy:2-alpine
    restart: unless-stopped
    ports: ["80:80", "443:443"]
    volumes:
      - ./deploy/Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy-data:/data
    depends_on:
      api: { condition: service_healthy }
    networks: [edge]

  migrate:
    image: ${IMAGE_PREFIX:-mamaput}-migrate:${VERSION:-dev}
    build: { context: ., args: { CMD: migrate, VERSION: "${VERSION:-dev}" } }
    environment:
      DATABASE_URL_FILE: /run/secrets/migrate_database_url
    secrets: [migrate_database_url]
    depends_on:
      postgres: { condition: service_healthy }
    restart: "no"
    networks: [backend]

  api:
    <<: *go-service
    image: ${IMAGE_PREFIX:-mamaput}-api:${VERSION:-dev}
    build: { context: ., args: { CMD: api, VERSION: "${VERSION:-dev}" } }
    env_file: [deploy/api.env]
    environment:
      DATABASE_URL_FILE: /run/secrets/api_database_url
      JWT_SECRET_FILE: /run/secrets/jwt_secret
      PAYSTACK_SECRET_KEY_FILE: /run/secrets/paystack_secret_key
    secrets: [api_database_url, jwt_secret, paystack_secret_key]
    deploy: { replicas: 2 }
    depends_on:
      migrate: { condition: service_completed_successfully }
      redis-queue: { condition: service_healthy }
      redis-cache: { condition: service_started }
      nats: { condition: service_healthy }

  worker:
    <<: *go-service
    image: ${IMAGE_PREFIX:-mamaput}-worker:${VERSION:-dev}
    build: { context: ., args: { CMD: worker, VERSION: "${VERSION:-dev}" } }
    env_file: [deploy/api.env]
    environment:
      ADMIN_ADDR: ":9101"
      DATABASE_URL_FILE: /run/secrets/api_database_url
      PAYSTACK_SECRET_KEY_FILE: /run/secrets/paystack_secret_key
    secrets: [api_database_url, paystack_secret_key]
    depends_on:
      migrate: { condition: service_completed_successfully }
      redis-queue: { condition: service_healthy }
      nats: { condition: service_healthy }

  notifications:
    <<: *go-service
    image: ${IMAGE_PREFIX:-mamaput}-notifications:${VERSION:-dev}
    build: { context: ., args: { CMD: notifications, VERSION: "${VERSION:-dev}" } }
    env_file: [deploy/notifications.env]
    environment:
      ADMIN_ADDR: ":9102"
      NOTIFICATIONS_DATABASE_URL_FILE: /run/secrets/notifications_database_url
      NOTIFICATIONS_PRIVATE_KEY_FILE: /run/secrets/notifications_private_key
    secrets: [notifications_database_url, notifications_private_key]
    depends_on:
      postgres: { condition: service_healthy }
      nats: { condition: service_healthy }
      api: { condition: service_healthy }

  postgres:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/postgres_password
    secrets: [postgres_password, migrate_db_password, api_db_password, notifications_db_password]
    volumes:
      - pg-data:/var/lib/postgresql/data
      - ./deploy/postgres-init.sh:/docker-entrypoint-initdb.d/10-init.sh:ro
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "postgres"]
      interval: 5s
      retries: 10
    networks: [backend]

  redis-queue:
    image: redis:7-alpine
    restart: unless-stopped
    command: ["redis-server", "--appendonly", "yes", "--maxmemory-policy", "noeviction"]
    volumes: [redis-queue-data:/data]
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
    networks: [backend]

  redis-cache:
    image: redis:7-alpine
    restart: unless-stopped
    command: ["redis-server", "--save", "", "--appendonly", "no", "--maxmemory", "128mb", "--maxmemory-policy", "allkeys-lru"]
    networks: [backend]

  nats:
    image: nats:2-alpine
    restart: unless-stopped
    command: ["-js", "-sd", "/data", "-m", "8222"]
    volumes: [nats-data:/data]
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://127.0.0.1:8222/healthz?js-enabled-only=true"]
      interval: 5s
    networks: [backend]

  jaeger:
    image: jaegertracing/all-in-one:latest
    ports: ["127.0.0.1:16686:16686"]
    networks: [backend, edge] # edge only so its page can be published, on 127.0.0.1

  prometheus:
    image: prom/prometheus:latest
    ports: ["127.0.0.1:9090:9090"]
    volumes:
      - ./deploy/prometheus.yml:/etc/prometheus/prometheus.yml:ro
      - ./deploy/alerts.yml:/etc/prometheus/alerts.yml:ro
      - prometheus-data:/prometheus
    networks: [backend, edge]

networks:
  edge: {}
  backend: { internal: true } # no way in or out except through other containers

volumes:
  pg-data: {}
  redis-queue-data: {}
  nats-data: {}
  prometheus-data: {}
  caddy-data: {}

secrets:
  postgres_password: { file: ./secrets/postgres_password }
  migrate_db_password: { file: ./secrets/migrate_db_password }
  api_db_password: { file: ./secrets/api_db_password }
  notifications_db_password: { file: ./secrets/notifications_db_password }
  migrate_database_url: { file: ./secrets/migrate_database_url }
  api_database_url: { file: ./secrets/api_database_url }
  notifications_database_url: { file: ./secrets/notifications_database_url }
  jwt_secret: { file: ./secrets/jwt_secret }
  paystack_secret_key: { file: ./secrets/paystack_secret_key }
  notifications_private_key: { file: ./secrets/notifications_private_key }
```

`docker compose config --quiet` checks a file like this without starting anything; this one passes. Reading it in parts:

**`x-go-service` and `<<: *go-service`.** Anything starting `x-` is ignored by Compose, so it's a place to keep shared settings. `&go-service` names that block, and `<<: *go-service` pastes it into each Go service. That's YAML's own feature (anchors and merge keys), so the four lines of health check and the security settings are written once.

**Every Go service gets:**

1. **`healthcheck`** in the list form, `["CMD", "/app", "healthcheck"]`, which runs our program directly, no shell needed (step 5).
2. **`stop_grace_period: 30s`** for step 3's polite stop.
3. **`read_only: true`**: the container's files can't be changed. Our programs write nothing to disk (logs go to stdout, data to Postgres), so this costs nothing and stops an attacker from saving anything.
4. **`no-new-privileges`**: a process inside can never gain more rights than it started with.

**Order, with `depends_on` conditions.** `migrate` waits until Postgres is `service_healthy`; the API waits until `migrate` is `service_completed_successfully`, so the API never starts against an old schema. Notifications waits for the API to be healthy, since it calls it. And Caddy waits for the API, so the first visitor doesn't get a 502.

**Migrations as their own container.** `migrate` runs `cmd/migrate` as the owner role, then exits; `restart: "no"` means it isn't restarted when it finishes. The API never runs migrations itself, so two API copies starting together can't race to change the schema, and the API's role doesn't need the power to.

**Two networks.** `backend` is `internal: true`: containers on it can talk to each other, but nothing on it can reach the internet, and nothing outside can reach it. Postgres, both Redis servers and NATS live **only** there. `edge` is ordinary: Caddy is on it to receive visitors, and the Go services are on it too, because the API must reach Paystack and notifications must reach email and SMS providers. Prometheus and Jaeger join `edge` only so their pages can be published, and only on `127.0.0.1`, so they're reachable from the server itself (through an SSH tunnel, lesson 29) and nowhere else.

**Secrets.** Each file in `./secrets/` becomes `/run/secrets/<name>` inside only the containers that list it. The API never sees notifications' private key; notifications never sees Paystack's. The `secrets/` folder is in `.gitignore` and `.dockerignore`; lesson 29 shows how the server gets its copies. Plain settings that aren't secret (`APP_ENV=production`, `PUBLIC_URL`, `NATS_URL=nats://nats:4222`, and so on) go in `deploy/api.env` and `deploy/notifications.env`, which are committed.

**Inside Compose, services find each other by name.** `postgres:5432`, `redis-queue:6379`, `nats:4222`, `api:50051` for gRPC. So `GRPC_ADDR` becomes `:50051` in `api.env` (listening on every interface of the container, which is fine now that the `backend` network is private), and notifications' `API_GRPC_ADDR` is `api:50051`.

**Two copies of the API** (`deploy: { replicas: 2 }`). Everything since lesson 19 was built for this: shared rate limits in Redis, stateless MCP, Redis pub/sub for the kitchen, `SKIP LOCKED` everywhere. One API copy can be replaced while the other serves.

**The two Redis servers** are lesson 19's: the queue one keeps everything on disk and never evicts; the cache one keeps nothing on disk and evicts the least recently used keys when it reaches 128 MB.

### Caddy, in front

`deploy/Caddyfile`:

```text
{
	email ops@mamaput.ng
}

api.mamaput.ng {
	@compressible not path /v2/kitchen/orders/stream /v2/orders/*/stream
	encode @compressible zstd gzip

	reverse_proxy {
		dynamic a {
			name api
			port 8080
			refresh 2s
		}
		lb_policy round_robin
		lb_try_duration 5s
		fail_duration 10s
		flush_interval -1
	}
}
```

1. **`api.mamaput.ng {`**: Caddy gets and renews a free HTTPS certificate for this name from Let's Encrypt, by itself. That's most of why we chose it. (`email` is where Let's Encrypt writes if something's wrong.)
2. **`dynamic a { name api  port 8080  refresh 2s }`**: ask Docker's DNS for every address of `api`, and spread requests across them: both API copies, found by name. **`refresh 2s`** matters more than it looks. Caddy's default is to ask again only once a minute, so during a deploy it would keep sending requests to copies that have already gone, and ignore the new ones for up to a minute. Lesson 29's deploy script waits longer than this before stopping the old copies.
3. **`lb_try_duration 5s` and `fail_duration 10s`**: if a copy refuses a connection (it's in the middle of step 3's shutdown), try the other one for up to 5 seconds, and avoid the failed one for 10. Together with step 3's drain, a deploy drops nothing.
4. **`flush_interval -1`**: pass every byte on at once, without buffering. Lesson 20's server-sent events need it, or the kitchen screen's events would wait in Caddy.
5. **`encode @compressible zstd gzip`**: compress responses for clients that accept it, except on the stream routes. Lesson 20 warned that compression buffers what it compresses, so a stream's events would wait to be squeezed. `@compressible` is a **named matcher**: every path *except* the two streams.

`caddy validate` accepts this file. Caddy only listens on `edge`, and only it publishes ports to the world: 80 (which it redirects to HTTPS) and 443. Nothing else in the system can be reached from the internet. Not the admin ports, not gRPC, not Postgres.

### Prometheus, with two API copies

Lesson 27's `prometheus.yml` pointed at `host.docker.internal`. Inside Compose, use the service names, and DNS discovery so both API copies are scraped:

```yaml
scrape_configs:
  - job_name: api
    dns_sd_configs: [{ names: ["api"], type: A, port: 9100 }]
  - job_name: worker
    static_configs: [{ targets: ["worker:9101"] }]
  - job_name: notifications
    static_configs: [{ targets: ["notifications:9102"] }]
rule_files: ["/etc/prometheus/alerts.yml"]
```

`OTEL_ENDPOINT=jaeger:4317` in the env files sends traces to Jaeger.

## Step 7: running it
<!-- bite: 3ae9de94-e8e6-42f5-b009-6ff9615a6018 -->

Make the secrets once (random passwords and keys; never reuse a real one on a laptop):

```bash
mkdir -p secrets
for name in postgres_password migrate_db_password api_db_password notifications_db_password; do
  openssl rand -base64 24 | tr -d '/+=' > "secrets/$name"
done
openssl rand -base64 48 > secrets/jwt_secret
echo "sk_test_your_paystack_test_key" > secrets/paystack_secret_key
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out secrets/notifications_private_key
echo "postgres://mamaput_migrate:$(cat secrets/migrate_db_password)@postgres:5432/mamaput" > secrets/migrate_database_url
echo "postgres://mamaput_app:$(cat secrets/api_db_password)@postgres:5432/mamaput" > secrets/api_database_url
echo "postgres://notifications:$(cat secrets/notifications_db_password)@postgres:5432/mamaput_notifications" > secrets/notifications_database_url
```

(The database URL files repeat the passwords. A small script, `deploy/make-secrets.sh`, keeps them in step; lesson 29's server uses the same script.)

Then:

```bash
docker compose build                # build the four Go images
docker compose up -d                # start everything, in order, in the background
docker compose ps                   # each service and its health
docker compose logs -f api          # follow the API's logs (both copies)
```

`docker compose ps` should show `migrate` as `exited (0)` and every Go service as `healthy` within half a minute. On a laptop, `api.mamaput.ng` won't point at you, so add a `compose.override.yaml` (Compose reads it automatically, and it stays out of git) that publishes the API's port directly for development:

```yaml
services:
  api:
    deploy: { replicas: 1 }
    ports: ["127.0.0.1:8080:8080"]
```

```bash
curl -s localhost:8080/
```

Okay!!!!! "Mama Put is open!", from a 10 MB container, with the whole system behind it.

Now try the things this lesson was for:

1. **Stop politely.** `docker compose stop api` while running `curl` in a loop against it: no failed requests. Look at the logs: `stopping: no longer ready`, then `stopped`, well inside 30 seconds.
2. **A broken setting.** Set `DB_MAX_CONNS=500` in `deploy/api.env` and `docker compose up -d api`: it refuses to start, and `docker compose logs api` shows exactly why.
3. **A dependency down.** `docker compose stop nats`: the API stays *alive* (no restarts), and `/readyz` on its admin port says `{"nats":"unavailable"}`. Start NATS again, and it's ready again.
4. **Data survives.** `docker compose down` then `docker compose up -d`: orders are still there, because the volumes stay. (`docker compose down -v` **deletes the volumes**, and every order with them. On a server, never.)

## The Go in this lesson
<!-- bite: 9df7c599-38b0-4dd6-b603-3c82d8f82efc -->

1. **`errors.Join(errs...)`** (Go 1.20): One error made of many, printed one per line; `nil` if the list is empty.
2. **A named string type with methods, `type Secret string`**: Costs nothing, behaves like a string, but prints, logs and marshals as `[secret]`.
3. **`fmt.Stringer`, `fmt.GoStringer`, `slog.LogValuer`, `encoding.TextMarshaler`**: The four interfaces that decide how a value is shown by `fmt`, slog and `encoding/json`.
4. **`atomic.Bool`**: A true/false many goroutines can read and set safely; here, "ready".
5. **`sync.WaitGroup` with `Add` and `Done`**: Waits for a group of goroutines, here the health checks running at once. (Go 1.25 adds `wg.Go(func)`, which does both for you.)
6. **`signal.NotifyContext(ctx, os.Interrupt, syscall.SIGTERM)`**: A context cancelled when the program is asked to stop.
7. **`errgroup.WithContext`**: Runs goroutines that live and die together: the first error cancels the shared context, and `Wait` returns it.
8. **`http.Server.Shutdown(ctx)`** and **`RegisterOnShutdown(f)`**: Stop accepting, wait for running requests until `ctx` ends; run `f` the moment shutdown starts, to end streams.
9. **`http.ErrServerClosed`**: What `Serve` returns after `Shutdown`: the normal ending.
10. **`os.Args`**: The program's command-line words; `os.Args[1] == "healthcheck"` makes a subcommand.
11. **`-ldflags "-X main.version=..."`**: Sets a package-level string variable when building.
12. **`CGO_ENABLED=0`**: A pure-Go binary with no C libraries, so it runs on an empty image.

## Your project so far
<!-- bite: cafbad9f-4079-40a3-b36c-1cd148e79ccd -->

```text
mama-put/
├── Dockerfile                     ← NEW: two stages, any cmd/ by build argument, distroless nonroot
├── .dockerignore                  ← NEW: no .git, tests, .env or keys in images
├── compose.yaml                   ← NEW: the whole system: 4 Go services, migrate, Postgres, 2 Redis, NATS, Caddy, Jaeger, Prometheus
├── compose.override.yaml          ← (not committed) one API copy, port 8080 published, for your laptop
├── secrets/                       ← (not committed) one file per secret
├── deploy/
│   ├── Caddyfile                  ← NEW: HTTPS, both API copies, retries during deploys, no buffering for SSE
│   ├── postgres-init.sh           ← NEW: migrate and app roles, default privileges, separate notifications database
│   ├── make-secrets.sh            ← NEW: makes the passwords, keys and URLs together
│   ├── api.env · notifications.env       ← NEW: settings that aren't secret
│   ├── prometheus.yml             ← service names, DNS discovery for the API copies, alert rules
│   └── alerts.yml
├── cmd/
│   ├── api/main.go                ← healthcheck subcommand; NotifyContext; config.LoadAPI; health.Serve with stops in order
│   ├── worker/main.go · notifications/main.go · migrate/main.go   ← the same shape
└── internal/
    ├── config/                    ← NEW: Reader (every problem at once), Secret, LoadAPI, LoadWorker, LoadNotifications
    ├── health/                    ← NEW: /livez, /readyz, Serve: ready off, drain, shutdown, stops, admin last
    └── kitchen/hub.go             ← CloseAll, for RegisterOnShutdown
```

## Common mistakes
<!-- bite: 77d2ee28-178d-438d-885a-52a56612ef8c -->

1. **Reading the environment all over the code.** Mistakes show up on the first request that needs the setting. Load and check everything at the top of `run`.
2. **Stopping at the first config error.** Fix, restart, repeat. Collect them all.
3. **Logging the config with secrets in it.** Give secrets a type that can't print itself.
4. **A liveness check that checks the database.** A database blip restarts every container. Liveness checks only the process.
5. **Shutting the listener the instant `SIGTERM` arrives.** Requests still on their way get connection errors. Stop being ready, wait, then shut down.
6. **No timeout on shutdown, or a grace period shorter than it.** Either it hangs forever on a stream, or `SIGKILL` lands mid-shutdown.
7. **Streams left open on shutdown.** They hold `Shutdown` for its whole timeout. `RegisterOnShutdown`.
8. **The app connecting as the database owner.** One injection and the tables can be dropped. A role for rows, another for schema.
9. **Migrations run by the API at start-up.** Two copies race, and the app role needs schema power. A separate one-off container.
10. **A Go compiler, a shell and root in the production image.** Two stages, distroless, `nonroot`.
11. **`HEALTHCHECK CMD curl ...` on a distroless image.** There's no curl and no shell. The program checks itself, in the list form.
12. **Private keys copied into images.** `.dockerignore` them, and hand them over as secrets.
13. **Data stores on a network the internet can reach.** Keep them on an `internal` network.
14. **`docker compose down -v` on a server.** It deletes the volumes, and the data with them.

## Check your understanding
<!-- bite: 6b8104b4-bb9c-4b73-80e7-0de2bf3231a5 -->

1. Why does `LoadAPI` keep reading settings after it finds a problem, and how does the caller get all of them?
2. Name three ways `Secret` stops a password being printed, and the one way to get it out on purpose.
3. NATS is down for two minutes. What should `/livez` and `/readyz` say, and what would go wrong if `/livez` checked NATS?
4. Walk through what happens between Docker sending `SIGTERM` to an API container and the process exiting, for a request that arrives one second after the signal.
5. Why does `migrate` run as its own container, with a different database role from the API?
6. Why is there no `HEALTHCHECK` line in the Dockerfile?
7. Which services are on the `backend` network only, and what can't happen because of it?

<details>
<summary>Answers, after your attempt</summary>

1. So one start reports every problem, instead of one per restart. Each `Reader` method records a problem and returns a value anyway; `r.Err()` at the end joins them all with `errors.Join`, which prints one per line.
2. Any three of: `String()` (and so `%v`, `%s`, `Println`), `GoString()` (`%#v`), `LogValue()` (slog), `MarshalText()` (`encoding/json`), all printing `[secret]`. `Reveal()` is the one way to get the real value, and it's easy to search for.
3. `/livez` should say 200: the process is fine. `/readyz` should say 503 with `{"nats":"unavailable"}`, so work goes elsewhere if it can. If `/livez` checked NATS, Docker would restart every API container during the outage, adding load and start-up work, and they'd all come back to the same missing NATS.
4. `signal.NotifyContext` cancels `ctx`; `health.Serve` sets `ready` to false, so `/readyz` says `stopping`, and waits the drain delay. The request arriving one second in is still accepted and answered normally, because the listener is still open. After the drain, `Shutdown` closes the listener, `RegisterOnShutdown` ends the kitchen streams, and `Shutdown` waits for running requests (including that one, if it's still going). Then gRPC, the consumers and the tracer are stopped, the admin server last, and `run` returns. All inside the 30-second grace period, so `SIGKILL` never comes.
5. So schema changes happen once, before any API copy starts (the `service_completed_successfully` condition), instead of two copies racing to migrate. And so the API's own role only needs row powers: a bug or injection in the API can't drop or change tables.
6. Because newer Docker builders write OCI-format images, which have no place for a health check, so the line is dropped; and its shell form needs `/bin/sh`, which distroless doesn't have. The check goes in `compose.yaml` instead, in the list form that runs `/app healthcheck` directly.
7. Postgres, both Redis servers and NATS. Because `backend` is `internal`, nothing on the internet can connect to them, and they can't connect out to the internet either: only the other containers on `backend` can reach them.

</details>

## Practice
<!-- bite: e2a9ee2e-a761-4fce-b44e-a4876942caa0 -->

1. Write `internal/config` with `Int`, `Float`, `URL` and `OneOf`, `LoadAPI`, `LoadWorker` and `LoadNotifications`, and a test that a messy environment reports every problem and a logged config shows no secret.
2. Write `internal/health` and the shutdown test from step 3, using `net.Listen("tcp", "127.0.0.1:0")`, a slow route and a stream.
3. Add `hub.CloseAll` to lesson 20's hub and register it with `RegisterOnShutdown`; check a `curl -N` kitchen stream ends straight away when you `docker compose stop api`.
4. Build all four images and compare their sizes. Then try `FROM scratch` instead of distroless for one of them: what breaks (try a Paystack call), and why?
5. Write `deploy/make-secrets.sh` from step 7's commands, so it refuses to overwrite existing secrets.
6. Bring the whole system up with `docker compose up -d`, pay for an order with lesson 17's signed webhook, and find the receipt line in `docker compose logs notifications` and the trace in Jaeger.

**Done when** `docker compose up -d` starts everything with every Go service `healthy`; a broken setting stops a service with a message naming every problem; no log line contains a secret; `docker compose stop api` during a `curl` loop drops no requests; the app's database role can't drop a table; the images are around 10 to 20 MB each; and nothing but Caddy can be reached from outside.

## Before moving on
<!-- bite: 928f9a9a-425a-41e6-9cac-fe22d864d9b2 -->

Mama Put is packaged. Each program checks its settings before it does anything, tells machines whether it's alive and whether it can take work, stops politely in a fixed order inside its grace period, connects to the database with only the powers it needs, and ships as a 10 MB image with nothing in it to attack. One `docker compose up -d` brings up the entire system, in order, on two private networks, with secrets that only reach the containers that need them.

One step left: getting it from your laptop to a real server, safely, every time. Tests run on every push, images are built and published, a server pulls the new version and replaces the old one without dropping an order, migrations run in the right order, and when something goes wrong, going back to the last good version is one command. That's the last lesson.

## Related
<!-- bite: 5e88509d-6fb7-4d07-b2fe-7c8882a1e0ec -->

- [[backend/frameworks/net-http/08-production/091-ci-and-deployment-1|Next: CI and Deployment]]
- [[backend/frameworks/express/08-production/084-production-config-and-docker-1|The same lesson in Express]] — zod-checked config and a Node image
- [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|What net/http Is]] — the server timeouts that started this
- [[backend/frameworks/net-http/05-what-real-products-need/047-real-time-1|Real-time Updates]] — the streams that shutdown must end
- [[backend/frameworks/net-http/08-production/074-observability-1|Observability]] — the admin port the health checks share

## About this lesson
<!-- bite: 88e6f5d2-04e4-4918-9e1f-9519bbd45a5c -->

**Level:** Advanced. Lesson 28 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, Docker with BuildKit, and Docker Compose v2 or later. Covers typed config loaded once with every problem reported via `errors.Join`, a `Secret` type that can't print, log or marshal itself, secrets from `_FILE` paths, liveness versus readiness with concurrent checks, a self-check subcommand for images with no tools, graceful shutdown with `signal.NotifyContext`, a readiness flag, a drain delay, `http.Server.Shutdown`, `RegisterOnShutdown` for streams, a time-limited `GracefulStop`, and `errgroup`, matching Docker's grace period, separate migrate and app database roles with default privileges, a two-stage Dockerfile with cache mounts, `CGO_ENABLED=0`, `-trimpath`, `-ldflags` and a distroless nonroot image, why the health check lives in Compose, a Compose file with anchors, ordered `depends_on` conditions, a one-off migrate container, internal and edge networks, file secrets, read-only containers and two API replicas, Caddy with automatic HTTPS, DNS-discovered upstreams and unbuffered streams, and running and checking the whole system.

Split from the old lesson *Production Config and Docker* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/08-production/084-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]], [[backend/frameworks/net-http/08-production/085-production-config-and-docker-2|Production Config and Docker 2: Least Power and the Dockerfile]].
