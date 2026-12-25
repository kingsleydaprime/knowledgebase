---
id: b75d3ea2-278c-488f-abc0-2f6c1da0cdb6
---

# Production Config and Docker 3: The Whole System in Compose

**Docker Compose is one YAML file describing every container in a system — its image, settings, networks, volumes and start order — and one command, `docker compose up -d`, that starts them all, waits for the conditions between them, and keeps them running.**

## Before you start
<!-- bite: 49d9c867-b171-4614-89fa-4fb30ce6114a -->

You should have:

1. Checked config, health endpoints and the polite shutdown from [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]].
2. The three database roles and the distroless `Dockerfile` from [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]], with Docker running.
3. The gateway program from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] — it joins the Compose file here, as one service among the rest.

After this lesson you will be able to:

1. Write one `compose.yaml` describing the whole system: services, networks, volumes, secrets and start order.
2. Start services in order with `depends_on` conditions, and run the migrations as their own one-off container.
3. Keep the data stores unreachable from outside, and hand each secret only to the containers that need it.
4. Put Caddy in front, as the only service that publishes ports, and run the whole thing with `docker compose up -d`.

## What Docker Compose is
<!-- bite: 53cefd92-1d17-41c3-9530-3e866dc400f0 -->

Production Config and Docker 1 gave each program checked settings, health endpoints and a polite shutdown, and [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]] shrank what each program can do and ships in. But starting Mama Put is still a pile of `docker run`s and terminals, in an order that matters, behind no door at all. What would one command that starts everything, in order, with only one port open to the outside look like? Docker Compose is the difference between a list of errands and a recipe: written once, followed the same way every time, by anyone.

This is part 3 of 3. [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]] checked the settings and the shutdown; [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]] shrank each program's power and image. This part starts the whole system with one command. [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]] then runs three API copies behind the gateway it adds here.

## Terms used in this lesson
<!-- bite: 4901fac8-9cc4-44f0-b706-0e740b61e5e3 -->

1. **Compose file**: This is the YAML file (`compose.yaml`) listing every service and how they connect. Anything starting `x-` is a shared block Compose itself ignores.
2. **Service**: This is one named container definition in the file. `docker compose up api` starts just it; `up -d` starts all of them.
3. **Anchor and merge key**: This is YAML's way to write a block once (`x-go-service: &go-service`) and paste it into services with `<<: *go-service`.
4. **`depends_on` condition**: This is more than "start after": `service_healthy` and `service_completed_successfully` wait until a service is healthy, or has finished successfully, before starting the next.
5. **Internal network**: This is a Docker network with `internal: true`: containers on it can talk to each other, but nothing outside can reach in, and they cannot reach the internet.
6. **Secret file**: This is a file under `./secrets/` that Compose mounts into a container at `/run/secrets/<name>`, only for the services that list it. Programs read it through their `_FILE` settings.

## Step 6: the whole system in Compose
<!-- bite: 38d561e8-8550-4828-9611-e36eb622be64 -->

![The whole system in one Compose file: Caddy is the only service that publishes ports (80 and 443); the gateway is the one door inside; Postgres, both Redis servers and NATS live only on the internal backend network; migrate runs once and exits before the API starts](../../../images/nh-compose-system.svg)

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
      gateway: { condition: service_healthy }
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

  gateway:
    <<: *go-service
    image: ${IMAGE_PREFIX:-mamaput}-gateway:${VERSION:-dev}
    build: { context: ., args: { CMD: gateway, VERSION: "${VERSION:-dev}" } }
    env_file: [deploy/gateway.env]
    environment:
      API_URL: http://api:8080
      NOTIFICATIONS_URL: http://notifications:8080
    depends_on:
      api: { condition: service_healthy }
      notifications: { condition: service_healthy }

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

1. **`healthcheck`** in the list form, `["CMD", "/app", "healthcheck"]`, which runs our program directly, no shell needed ([[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]).
2. **`stop_grace_period: 30s`** for step 3's polite stop.
3. **`read_only: true`**: the container's files can't be changed. Our programs write nothing to disk (logs go to stdout, data to Postgres), so this costs nothing and stops an attacker from saving anything.
4. **`no-new-privileges`**: a process inside can never gain more rights than it started with.

**Order, with `depends_on` conditions.** `migrate` waits until Postgres is `service_healthy`; the API waits until `migrate` is `service_completed_successfully`, so the API never starts against an old schema. Plain `depends_on: [postgres]` would only mean "started", not "ready" — the conditions are the point. Notifications waits for the API to be healthy, since it calls it. The gateway waits for both, since it proxies to both. And Caddy waits for the gateway, so the first visitor doesn't get a 502. (For now the gateway sends API traffic to the name `api`; [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]] makes it find, check and choose between three copies itself.)

**Migrations as their own container.** `migrate` runs `cmd/migrate` as the owner role, then exits; `restart: "no"` means it isn't restarted when it finishes. The API never runs migrations itself, so two API copies starting together can't race to change the schema, and the API's role doesn't need the power to.

**Two networks.** `backend` is `internal: true`: containers on it can talk to each other, but nothing on it can reach the internet, and nothing outside can reach it. Postgres, both Redis servers and NATS live **only** there. `edge` is ordinary: Caddy is on it to receive visitors, and the Go services are on it too, because the API must reach Paystack and notifications must reach email and SMS providers. Prometheus and Jaeger join `edge` only so their pages can be published, and only on `127.0.0.1`, so they're reachable from the server itself (through an SSH tunnel, [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]]) and nowhere else.

**Secrets.** Each file in `./secrets/` becomes `/run/secrets/<name>` inside only the containers that list it. The API never sees notifications' private key; notifications never sees Paystack's. The `secrets/` folder is in `.gitignore` and `.dockerignore`; [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]] shows how the server gets its own copies. Plain settings that aren't secret (`APP_ENV=production`, `PUBLIC_URL`, `NATS_URL=nats://nats:4222`, and so on) go in `deploy/api.env` and `deploy/notifications.env`, which are committed.

**Inside Compose, services find each other by name.** `postgres:5432`, `redis-queue:6379`, `nats:4222`, `api:50051` for gRPC. So `GRPC_ADDR` becomes `:50051` in `api.env` (listening on every interface of the container, which is fine now that the `backend` network is private), and notifications' `API_GRPC_ADDR` is `api:50051`.

**Two copies of the API** (`deploy: { replicas: 2 }`). Everything since [[backend/frameworks/net-http/05-what-real-products-need/046-caching-2|Caching with Redis 2]] was built for this: shared rate limits in Redis, stateless MCP, Redis pub/sub for the kitchen ([[backend/frameworks/net-http/05-what-real-products-need/050-real-time-2|Real-time Updates 2]]), `SKIP LOCKED` everywhere. One API copy can be replaced while the other serves.

**The two Redis servers** are [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]] and 2's: the queue one keeps everything on disk and never evicts; the cache one keeps nothing on disk and evicts the least recently used keys when it reaches 128 MB.

### Caddy, in front

`deploy/Caddyfile`:

```text
{
	email ops@mamaput.example
}

api.mamaput.example {
	@compressible not path /v2/kitchen/orders/stream /v2/orders/*/stream
	encode @compressible zstd gzip

	reverse_proxy gateway:8080 {
		lb_try_duration 5s
		fail_duration 10s
		flush_interval -1
	}
}
```

1. **`api.mamaput.example {`**: Caddy gets and renews a free HTTPS certificate for this name from Let's Encrypt, by itself. That's most of why we chose it. (`email` is where Let's Encrypt writes if something's wrong.) [[backend/frameworks/net-http/08-production/094-dns-and-tls|DNS and TLS]] teaches the records behind the name.
2. **`reverse_proxy gateway:8080`**: one upstream, the gateway service from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] — the only door inside. In production ([[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]]) there are two gateway copies and Caddy balances them; here there is one.
3. **`lb_try_duration 5s` and `fail_duration 10s`**: if the gateway refuses a connection (it is mid-shutdown), try again for up to 5 seconds, and avoid a failed upstream for 10. Together with Production Config and Docker 1's drain, a restart drops nothing.
4. **`flush_interval -1`**: pass every byte on at once, without buffering. [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' server-sent events need it, or the kitchen screen's events would wait in Caddy.
5. **`encode @compressible zstd gzip`**: compress responses for clients that accept it, except on the stream routes. Real-time Updates 1 warned that compression buffers what it compresses, so a stream's events would wait to be squeezed. `@compressible` is a **named matcher**: every path *except* the streams.

`caddy validate` accepts this file. Caddy only listens on `edge`, and only it publishes ports to the world: 80 (which it redirects to HTTPS) and 443. The gateway publishes nothing — Caddy reaches it inside Docker. Nothing else in the system can be reached from the internet. Not the admin ports, not gRPC, not Postgres.

### Prometheus, with two API copies

[[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]]' `prometheus.yml` pointed at `host.docker.internal`. Inside Compose, use the service names, and DNS discovery so both API copies are scraped (each copy its own target — the mistake [[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2]] untangles in the rules):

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

(The database URL files repeat the passwords. A small script, `deploy/make-secrets.sh`, keeps them in step; the server in [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]] uses the same script.)

Then:

```bash
docker compose build                # build the four Go images
docker compose up -d                # start everything, in order, in the background
docker compose ps                   # each service and its health
docker compose logs -f api          # follow the API's logs (both copies)
```

`docker compose ps` should show `migrate` as `exited (0)` and every Go service as `healthy` within half a minute. On a laptop, `api.mamaput.example` won't point at you, so add a `compose.override.yaml` (Compose reads it automatically, and it stays out of git) that publishes the API's port directly for development:

```yaml
services:
  api:
    deploy: { replicas: 1 }
  gateway:
    ports: ["127.0.0.1:8080:8080"]   # the one door, published on your laptop only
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
<!-- bite: 46e1d6fc-e0ad-48d2-b442-d2afdc313688 -->

There is no new Go API here — the work is YAML — but one Go fact from [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]] does all the health work a distroless image allows:

1. **The `healthcheck` subcommand** (`os.Args[1] == "healthcheck"`): Compose runs `/app healthcheck` directly, with no shell, and reads its exit code. That is the whole health check of every Go service above.
2. **`_FILE` settings**: each program reads its secrets from the files Compose mounts at `/run/secrets/<name>`, so a password never has to sit in `environment:` in the YAML that git keeps.

Everything else in the file — anchors (`&go-service`, `<<: *go-service`), networks, volumes, `depends_on` conditions — is Compose's own vocabulary, learned in the steps above.

## Your project so far
<!-- bite: cafbad9f-4079-40a3-b36c-1cd148e79ccd -->

```text
mama-put/
├── compose.yaml                         ← NEW: the whole system — migrate, api ×2, gateway, worker, notifications,
│                                          Postgres, 2 Redis, NATS, Caddy, Jaeger, Prometheus; backend + edge networks
├── compose.override.yaml                ← (not committed) one API copy, gateway port 8080 published, for your laptop
├── secrets/                             ← (not committed) one file per secret
└── deploy/
    ├── Caddyfile                        ← NEW: HTTPS to the gateway, unbuffered streams, compression off the streams
    ├── make-secrets.sh                  ← NEW: passwords, keys and database URLs, kept in step
    ├── api.env · gateway.env · notifications.env  ← NEW: settings that are not secret
    ├── prometheus.yml                   ← service names, DNS discovery for the API copies
    └── alerts.yml                       ← from Observability 3
```

## Common mistakes
<!-- bite: b702af7e-a7e6-450f-bce9-c76a22e97fa1 -->

1. **Plain `depends_on` without conditions.** `api` starts when Postgres's container has started, not when Postgres is ready or migrated. Use `service_healthy` and `service_completed_successfully`.
2. **`docker compose down -v` on a server.** It deletes the volumes, and the data with them. On your laptop it is a clean slate; on a server, never.
3. **Secrets in plain `environment:` in a committed file.** Anyone with the repo has them. Secret files under `./secrets/` (gitignored), read through `_FILE` settings, each handed only to the services that list it.
4. **Publishing a service port "just for debugging".** Every published port is a door. Caddy's 80/443 are the only ones; debug from inside (`docker compose exec`, logs, the admin port on the backend network).
5. **Compressing (or buffering) the stream routes in Caddy.** Events wait in the buffer and the kitchen screen looks dead. `flush_interval -1`, and keep the streams out of `encode`.

## Check your understanding
<!-- bite: b8cf6fe2-5825-44ef-8ece-b94ead9ee7af -->

Try each one before you open the answer.

1. <!-- q: mcq id="edbecff0" -->
   Why does `migrate` run as its own container, instead of the API running the migrations at startup?

   - [ ] So the API starts faster
   - [x] So migrations happen once, before any API copy starts, and the API's database role never needs schema power
   - [ ] Because containers cannot run more than one program
   - [ ] So the API can skip the schema check

   <details><summary>Answer</summary>

   The API waits on `service_completed_successfully`, so the schema is current before the first copy serves, and two copies starting together cannot race to migrate. The `mamaput_app` role only has row powers ([[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]); `mamaput_migrate` owns the schema and only this one-off container connects as it.

   </details>

2. <!-- q: open id="20eebef1" -->
   Which services are on the `backend` network only, and what can't happen because of it?

   <details><summary>Answer</summary>

   Postgres, both Redis servers and NATS. Because `backend` is `internal: true`, nothing on the internet can connect to them, and they cannot connect out to the internet either: only the other containers on `backend` can reach them. The Go services join `edge` too, because the API must reach Paystack and notifications must reach email and SMS providers.

   </details>

3. <!-- q: mcq id="901c05f2" -->
   The whole system is up. Which ports can Ada's phone reach from the internet?

   - [ ] 8080 (the gateway) and 9100 (the admin port)
   - [ ] 443 (Caddy) and 9090 (Prometheus)
   - [x] 80 and 443 (Caddy, which redirects 80 to HTTPS) — nothing else is published
   - [ ] 5432, if she knows the password

   <details><summary>Answer</summary>

   Only Caddy's. The gateway, the API and everything else publish no ports; Caddy reaches the gateway inside Docker and is the one door. Prometheus and Jaeger publish only on `127.0.0.1`, reachable from the server itself through an SSH tunnel.

   </details>

4. <!-- q: open id="8535ef37" -->
   Walk through the start order: what must be true before the first customer request can be answered, and which `depends_on` condition enforces each step?

   <details><summary>Answer</summary>

   Postgres is healthy (`migrate` waits, `service_healthy`); the migrations have run to completion (`api` and `worker` wait, `service_completed_successfully`), so no copy serves against an old schema; the queue Redis and NATS are healthy; notifications is healthy, then the gateway (`service_healthy` on both), then Caddy. A plain `depends_on` list would only order container starts, not readiness.

   </details>

5. <!-- q: mcq id="2bb7d35a" -->
   The API's container leaks `jwt_secret` in its environment and someone reads the notifications private key from the same place. What should have stopped both?

   - [ ] Nothing: containers on one host share secrets
   - [x] Secret files listed per service: the API never receives `notifications_private_key`, and no secret sits in the committed YAML
   - [ ] The `backend` network being internal
   - [ ] Read-only containers

   <details><summary>Answer</summary>

   Each secret file is mounted only into the containers that list it: notifications' key goes only to notifications, Paystack's only to the API and worker. The files live in a gitignored `secrets/` folder, and the programs read them through `_FILE` settings — the YAML and env files that git keeps hold no secret values.

   </details>

## Practice
<!-- bite: 74a7a9c5-0de5-43d6-b1aa-f7e34d4929d1 -->

1. Write `deploy/make-secrets.sh` from step 7's commands, so it refuses to overwrite existing secrets.
2. Bring the whole system up with `docker compose up -d` (with the laptop override publishing the gateway on `127.0.0.1:8080`), and pay for an order with [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]' signed webhook; find the receipt line in `docker compose logs notifications` and the trace in Jaeger.
3. While a `curl` loop runs against the gateway, `docker compose stop api` and then start it again: no failed requests, and the logs show `stopping: no longer ready` before `stopped`.
4. Stop NATS (`docker compose stop nats`) and check `/readyz` on the API's admin port says `{"nats":"unavailable"}` while `/livez` still says 200; start it again.
5. `docker compose down`, then `docker compose up -d`: the orders are still there, because the volumes stayed. Notice what `down -v` would have done, and never run it on a server.

**Done when** `docker compose up -d` starts everything with every Go service `healthy` and `migrate` exited 0; a request through Caddy reaches the gateway and then the API; stopping the API during the curl loop drops no requests; and nothing but Caddy's 80/443 can be reached from outside.

## Before moving on
<!-- bite: d784d2b7-6184-4cb3-bc79-76232952c2e3 -->

Mama Put is packaged: one `docker compose up -d` starts the databases, the migrations, four programs and the gateway, in order, on two networks, with secrets that only reach the containers that need them, behind Caddy's one published door. On your laptop the gateway's port is published instead, for development.

But look at the API line: `deploy: { replicas: 2 }` — two copies nobody names. The gateway still just sends to the name `api`, and everything since [[backend/frameworks/net-http/05-what-real-products-need/046-caching-2|Caching with Redis 2]] was built so copies could share. What does it take for named copies to act as one?

**Next:** [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1: Three Copies Behind the Gateway]]. Three named copies, a gateway that finds, checks and picks the least busy, and deploys one copy at a time.

## Related
<!-- bite: 35f623a4-3838-4ca1-a782-9413f45d4f67 -->

- [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Previous: Production Config and Docker 2]]
- [[backend/frameworks/net-http/08-production/089-scaling-out-1|Next: Scaling Out 1]]
- [[backend/frameworks/express/08-production/087-production-config-and-docker-3|The same lesson in Express]] — npm layers where Go has the module cache
- [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]] — the admin port the health checks share
- [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]] — the streams Caddy must not buffer

## About this lesson
<!-- bite: 9f5dbd5a-f78e-4c79-a07a-31737e79eace -->

- **Not run yet:** brought to the standard on 2026-12-12; the Compose file gained the gateway service from [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] (Caddy now proxies to it, as that lesson always said it would), and the old whole-topic quiz, practice and mistakes were split to the parts that teach them. Not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 88, part 3 of 3 on production config and Docker, in [[backend/frameworks/net-http/index|net/http]]. Covers one Compose file for the whole system (anchors, ordered `depends_on` conditions, a one-off migrate container, internal and edge networks, file secrets handed per service, read-only containers), the gateway service joining Compose, Caddy as the only published port with unbuffered streams, DNS-discovered Prometheus targets, and running and checking the whole system.
- **History:** part 3 of the old lesson *Production Config and Docker*, split on 2026-12-10; brought to the standard on 2026-12-12. Parts 1 and 2: [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]] and [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]].
