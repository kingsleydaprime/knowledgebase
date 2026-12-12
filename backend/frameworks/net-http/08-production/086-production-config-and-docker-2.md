---
id: e032a07b-041e-466d-92d5-7fd54a43675d
---

# Production Config and Docker 2: Least Power and the Dockerfile

The API connects to Postgres as the user that owns every table: one missed SQL injection, one bug, one stolen password, and whoever holds it can `DROP TABLE orders`. And the program still runs from `go run` with the whole toolchain in the room. What would each program actually need if all it could do was its own job?

## Before you start
<!-- bite: 33283909-a31c-44e6-b18a-dc8ac002de9e -->

You should have:

1. Checked config, health endpoints and the polite shutdown from [[backend/frameworks/net-http/08-production/085-production-config-and-docker-1|Production Config and Docker 1]].
2. Docker running (from [[backend/frameworks/net-http/01-getting-set-up/001-installing-and-setting-up-net-http|Installing and Setting Up net/http]]), since this lesson builds images.

After this lesson you will be able to:

1. Give the app a database role that can change rows but never drop tables, and a migrate role that runs only as its own step.
2. Build each program into a tiny distroless image from one parameterized `Dockerfile`.
3. Keep secrets and test files out of the image, and rebuilds fast through layer caching.

## What least power is
<!-- bite: df862c44-bba0-4647-afd5-62ae9c5744bc -->

**Least power means every part of the system holds only the permissions its job needs: the app's database user can read and write rows but cannot change the schema, the migrator that owns the tables runs as its own short step, and the shipped image contains the program and nothing else — no shell, no package manager, no secrets.** If a piece is compromised, what it can reach is already decided, and it's small.

This is part 2 of 3. [[backend/frameworks/net-http/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] checked the settings and the shutdown. This part shrinks what each program can do and what it ships in. [[backend/frameworks/net-http/08-production/087-production-config-and-docker-3|Production Config and Docker 3]] starts the whole system with one command.

## Terms used in this lesson
<!-- bite: 10f5ce91-2f9d-4be9-84e1-e5ed0565bcf9 -->

1. **Role**: This is a Postgres user with a set of permissions. `mamaput_migrate` owns the tables; `mamaput_app` may only change rows.
2. **Grant**: This is permission given to a role: `GRANT SELECT, INSERT ON …`. **Default privileges** extend one to every table a role creates in future.
3. **Image**: This is a packaged program and everything it needs to run, built from a `Dockerfile` in layers. A **container** is one running copy of an image.
4. **Multi-stage build**: This is a `Dockerfile` that builds in one image (with the Go compiler) and copies only the result into a second, small image.
5. **Layer cache**: This is Docker reusing a build step whose inputs haven't changed, so only the steps after the first change rerun.
6. **Distroless**: This is a base image with no shell, no package manager and no tools: just what a program needs to run, and nothing an attacker could use.

## Step 4: a database user that can't drop tables
<!-- bite: 8a5b3be8-04e9-4cfa-9c40-49422e4e5a40 -->

Since [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]], the API has connected to Postgres as a user that owns everything and could `DROP TABLE orders`. A SQL injection we missed, a bug, or a stolen password would have the same power. The app only ever needs to read and write **rows**; changing the **schema** is migrations' job.

So we use two roles. `deploy/postgres-init.sh`, which the Postgres image runs once, when its data volume is first created:

```sh
#!/bin/sh
# Runs once, when the Postgres volume is first created. Makes the databases and the roles that use them.
set -eu

psql -v ON_ERROR_STOP=1 --username postgres \
  -v migrate_pw="$(cat /run/secrets/migrate_db_password)" \
  -v api_pw="$(cat /run/secrets/api_db_password)" \
  -v notifications_pw="$(cat /run/secrets/notifications_db_password)" <<'SQL'
-- The API's database: one role that owns the tables and runs migrations, one that the app uses.
CREATE ROLE mamaput_migrate LOGIN PASSWORD :'migrate_pw';
CREATE ROLE mamaput_app LOGIN PASSWORD :'api_pw';
CREATE DATABASE mamaput OWNER mamaput_migrate;
REVOKE ALL ON DATABASE mamaput FROM PUBLIC;
GRANT CONNECT ON DATABASE mamaput TO mamaput_app;

\connect mamaput
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO mamaput_app;
-- Every table and sequence mamaput_migrate creates from now on: read and write rows, nothing more.
ALTER DEFAULT PRIVILEGES FOR ROLE mamaput_migrate IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mamaput_app;
ALTER DEFAULT PRIVILEGES FOR ROLE mamaput_migrate IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO mamaput_app;

-- The notifications service's own database, which nobody else can open.
\connect postgres
CREATE ROLE notifications LOGIN PASSWORD :'notifications_pw';
CREATE DATABASE mamaput_notifications OWNER notifications;
REVOKE ALL ON DATABASE mamaput_notifications FROM PUBLIC;
SQL
```

1. **`mamaput_migrate` owns the database** and runs `cmd/migrate`. It creates every table.
2. **`mamaput_app`** is what the API and the worker connect as. **`ALTER DEFAULT PRIVILEGES`** means every table the migrate role creates *in future* automatically gives the app role `SELECT, INSERT, UPDATE, DELETE`, and nothing else. No grant to remember in each migration. (`USAGE, SELECT ON SEQUENCES` is what `bigserial` IDs need.)
3. **`REVOKE CREATE ON SCHEMA public FROM PUBLIC`**: by default, anyone may create tables in `public`. Not any more.
4. **`REVOKE ALL ... FROM PUBLIC`** on each database: by default every role can connect to every database. Now the app role can't open notifications' database, and notifications can't open the API's ([[backend/frameworks/net-http/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]' rule, enforced by Postgres).
5. **Passwords as psql variables** (`-v api_pw=...` and `:'api_pw'` in the SQL): psql quotes them correctly, so a password with a `'` in it can't break the SQL. The quoted `<<'SQL'` stops the shell touching anything inside.

## Seeing the three users
<!-- bite: 1e774ad7-26fd-4a7d-8d15-deeb71975bd2 -->

![Three database users: mamaput_migrate owns mamaput and runs migrations; mamaput_app, used by the API and worker, can only read and write rows; notifications owns mamaput_notifications and can't connect to mamaput](../../../images/nh-db-users.svg)

I ran this script against a real Postgres and tried each role:

```text
mamaput_migrate: CREATE TABLE dishes ...                    → CREATE TABLE
mamaput_app:     INSERT INTO dishes ... RETURNING id        → INSERT 0 1
mamaput_app:     DROP TABLE dishes                          → ERROR:  must be owner of table dishes
mamaput_app:     CREATE TABLE x ...                         → ERROR:  permission denied for schema public
mamaput_app:     connect to mamaput_notifications           → User does not have CONNECT privilege.
notifications:   connect to mamaput                         → User does not have CONNECT privilege.
```

Exactly the powers each needs, and no more.

One catch: [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]]' sweeper and the other clean-up jobs use `DELETE`, which the app role has. [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]' migration runner keeps its own bookkeeping table, which it creates as the migrate role, so the app never needs to touch it.

## Step 5: the Dockerfile
<!-- bite: 11ffb246-24d3-4b48-8d9a-5652bece266c -->

One `Dockerfile` builds any of our programs, chosen with a build argument:

```dockerfile
# syntax=docker/dockerfile:1

# ---- build: compile one of the programs in cmd/ ----
FROM golang:1.26-alpine AS build
WORKDIR /src

# Dependencies first: this layer is reused until go.mod or go.sum change.
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download

COPY . .
ARG CMD=api
ARG VERSION=dev
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -X main.version=${VERSION}" -o /out/app ./cmd/${CMD}

# ---- run: just the program, on an image with nothing else in it ----
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/app /app
USER nonroot:nonroot
EXPOSE 8080 9100
ENTRYPOINT ["/app"]
```

Two stages:

1. **The build stage** has the Go compiler (`golang:1.26-alpine`, about 300 MB). It's thrown away afterwards.
2. **The run stage** gets one file: our program. `gcr.io/distroless/static-debian12:nonroot` contains CA certificates (so HTTPS to Paystack works), time zone data, a `/etc/passwd` with a `nonroot` user, and **nothing else**: no shell, no package manager, no `curl`. If someone breaks into the container, there are no tools to use.

The build line, flag by flag:

1. **`CGO_ENABLED=0`**: build pure Go, with no C libraries linked in, so the program runs on an image that has no C libraries. Every library we use is pure Go.
2. **`-trimpath`**: leave the build machine's folder names out of the binary, so builds are the same everywhere.
3. **`-ldflags="-s -w"`**: leave out the debugging symbol tables, which makes the binary about a third smaller. (Stack traces from panics still have function names and line numbers.)
4. **`-X main.version=${VERSION}`**: sets the string variable `version` in package `main` at build time. Each `main.go` has `var version = "dev"`, which [[backend/frameworks/net-http/08-production/075-observability-1|Observability 1]]' logs and traces report. [[backend/frameworks/net-http/08-production/092-ci-and-deployment-1|CI and Deployment 1]] passes the git commit.
5. **`./cmd/${CMD}`**: `--build-arg CMD=notifications` builds notifications; the default builds the API.

And the speed tricks:

1. **`COPY go.mod go.sum` before `COPY .`**, with `go mod download` in between. Docker reuses a step if nothing it depends on changed, so downloading modules is skipped until the dependencies change, not every time you change a line of code.
2. **`--mount=type=cache`** keeps Go's module and build caches between builds, so rebuilding after a small change takes seconds.

## Seeing the cache work
<!-- bite: 895574a9-1437-401f-81de-f14b008ed3b9 -->

![The Dockerfile's build steps in order; when only the code changes, the module download comes from the cache and only COPY . and the build rerun; when go.mod changes, the download runs again too](../../../images/nh-docker-cache.svg)

A `.dockerignore` keeps things out of the build that don't belong:

```text
.git
**/*_test.go
*.md
.env*
*.pem
secrets/
```

`*.pem` and `secrets/` matter most: [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]]' private keys must never be copied into an image, where anyone who can pull it can read them.

Build and look:

```bash
docker build --build-arg CMD=api --build-arg VERSION=dev -t mamaput-api:dev .
docker images mamaput-api:dev
```

The test image I built this way was **9.81 MB**. The whole program, with everything it needs to run. (If Docker says "No output specified with docker-container driver", your builder is the newer `buildx` one; add `--load` to put the image into Docker's image list.)

**Time zones.** [[backend/frameworks/net-http/05-what-real-products-need/041-background-jobs-3|Background Jobs 3]]' `time.LoadLocation("Africa/Lagos")` needs time zone data. Distroless has it, and that lesson also imported `time/tzdata`, which embeds a copy in the binary (about 450 KB), so it works even on an empty `scratch` image. Belt and braces, for the one thing (shop hours, Lagos days for the scheduler's slots) that would silently go wrong without it.

**No `HEALTHCHECK` line.** You might expect one in the Dockerfile. I added one while testing, and two things went wrong. Newer Docker builders write images in the standard OCI format, which has no place for a health check, so the line was quietly dropped. And the short form (`HEALTHCHECK CMD /app healthcheck`) runs through `/bin/sh`, which distroless doesn't have, so the check failed every time. So health checks go in `compose.yaml` ([[backend/frameworks/net-http/08-production/087-production-config-and-docker-3|Production Config and Docker 3]]), in the list form that runs the program directly. There, I checked, the container goes `healthy`.

## The Go in this lesson
<!-- bite: 114663a6-ce01-4767-b81c-542ccf68bab5 -->

There is little new Go here — the work is SQL and Docker — but three Go facts carry it:

1. **`CGO_ENABLED=0`**: a pure-Go binary needs no C libraries, so it runs on an image with nothing in it. Every library Mama Put uses is pure Go.
2. **`-X main.version=${VERSION}`**: sets a `string` variable in package `main` at link time. No flag file, no environment variable read at runtime.
3. **`go mod download` on just `go.mod`/`go.sum`**: the module cache layer depends only on those two files, which is what makes the Docker layer cache below possible. `--mount=type=cache` then keeps the download cache across builds entirely.

## Your project so far
<!-- bite: 4279d83b-8821-4707-8506-b86f64c5f7e8 -->

```text
mama-put/
├── Dockerfile                       ← NEW: one parameterized multi-stage build (CMD=api|worker|notifications|gateway|migrate)
├── .dockerignore                    ← NEW: tests, .env, *.pem, secrets/ never enter an image
├── deploy/
│   └── postgres-init.sh             ← NEW: the three roles, default privileges
└── compose.yaml                     ← health checks in list form (Production Config and Docker 3)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: a89fcece-7dc4-4543-bcc9-35e77fad141b -->

1. **The app connecting as the table owner.** It needs rows, not schema. `DROP TABLE` should fail for the role that serves traffic.
2. **`COPY . .` before copying `go.mod`.** Every code change then re-downloads every module. Dependencies first, code second.
3. **Secrets in the image.** `COPY` carries whatever is in the folder, `*.pem` and `secrets/` included, to anyone who can pull the image. `.dockerignore` is a security boundary — check what the image actually contains.
4. **Expecting `curl` in the image.** Distroless has no shell and no curl; health checks run the program itself (`/app healthcheck`, list form) from Production Config and Docker 1.
5. **Building one image per program by hand.** One parameterized `Dockerfile` with `CMD=` keeps four programs' builds identical.

## Check your understanding
<!-- bite: 9fba0dab-db4b-4c76-ad93-28f128e2ff8f -->

Try each one before you open the answer.

1. <!-- q: mcq id="66ae2181" -->
   An attacker finds a SQL injection in the menu search and runs `DROP TABLE dishes` through the API's connection. What happens?

   - [ ] The table drops; that's what the injection is for
   - [x] Postgres refuses it: `mamaput_app` can `SELECT, INSERT, UPDATE, DELETE` rows, but only the owner can drop
   - [ ] The query is rewritten by pgx
   - [ ] The API restarts and the table comes back

   <details><summary>Answer</summary>

   `ERROR: must be owner of table dishes`. The app role's grants are row-level only (via default privileges), and `REVOKE CREATE ON SCHEMA public FROM PUBLIC` stops it making new tables either. Schema changes belong to `mamaput_migrate`, which only the migrate step connects as.

   </details>

2. <!-- q: open id="73143329" -->
   Next month a migration creates a new table, `dish_tags`. The API needs to read and write its rows. Why does it already have permission, with no `GRANT` in the migration?

   <details><summary>Answer</summary>

   `ALTER DEFAULT PRIVILEGES FOR ROLE mamaput_migrate … GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mamaput_app` was set in the init script: every table the migrate role creates in future automatically grants the app role row access (and sequences their `USAGE, SELECT`). The migration adds the table; the privileges arrive with it.

   </details>

3. <!-- q: mcq id="4c3c5b1b" -->
   You change one line of handler code and rebuild. The Dockerfile copies `go.mod go.sum`, runs `go mod download`, then `COPY . .`, then builds. What reruns?

   - [ ] Everything, including the download
   - [x] Only `COPY . .` and the build; the download layer is reused
   - [ ] Nothing; Docker notices the file is the same size
   - [ ] The whole build stage, but not the run stage

   <details><summary>Answer</summary>

   Docker reuses each layer until the first whose inputs changed. `go.mod`/`go.sum` didn't change, so the download is cached (and `--mount=type=cache` makes it fast even when it reruns); only the code copy and the compile run again — seconds, not minutes.

   </details>

4. <!-- q: open id="0052a6a6" -->
   The image has no `HEALTHCHECK` line, and `docker ps` still shows the container become `healthy`. How, and why would the obvious `HEALTHCHECK CMD curl …` have failed here?

   <details><summary>Answer</summary>

   Production Config and Docker 1 put a `healthcheck` subcommand in each `main`: `/app healthcheck` makes one HTTP request to the program's own admin port and exits 0 or 1. Compose declares it in list form, which runs the binary directly. The curl form needs a shell to run `curl` — distroless has neither, and newer builders silently drop the unparsed instruction anyway.

   </details>

5. <!-- q: mcq id="760f6580" -->
   Why are `*.pem` and `secrets/` in `.dockerignore`, when the build only copies the Go source it needs?

   - [ ] To make the build faster
   - [x] `COPY . .` copies the whole folder, keys included, into an image anyone who can pull it can read
   - [ ] Docker refuses to build with keys present
   - [ ] The compiler would embed them

   <details><summary>Answer</summary>

   The context is everything in the folder; `.dockerignore` is the only thing standing between `secrets/` and the image layers. Service-token private keys belong to the runtime (mounted secrets), never to a layer that gets pushed around.

   </details>

## Practice
<!-- bite: f0ad9949-6d96-497a-93f8-0eb738f8ce4f -->

1. Write `deploy/postgres-init.sh`, start a throwaway Postgres on a fresh volume with it, and run the role table from step 4 by hand: each role tries `CREATE`, `INSERT`, `DROP`, and connecting to the other database.
2. Write the `Dockerfile` and `.dockerignore`; build `CMD=api` and `CMD=worker`, and compare sizes with `docker images`. Rebuild after a one-line code change and watch which layers rerun.
3. `docker run` the api image with Production Config and Docker 1's config in its environment, and `curl` the menu on its published port; then try to find a shell or curl inside it.

**Done when** `mamaput_app` gets `ERROR: must be owner of table dishes` on `DROP` and `permission denied for schema public` on `CREATE TABLE`, while its `INSERT … RETURNING id` works; the api and worker images are each about ten megabytes and contain only `/app`; a code-only rebuild reuses the download layer; and no `.env`, key or `secrets/` file appears in `docker history` or the image's file list.

## Before moving on
<!-- bite: 05de1a6a-b28c-4f98-a9c3-353c95242296 -->

Every program now holds only the power its job needs, and ships as one small binary with nothing beside it. What remains is the pile of `docker run`s and terminals from Production Config and Docker 1's *Where we stopped*: Postgres, two Redis, NATS, Jaeger, Prometheus, four programs, each with flags to remember, started in an order that matters, behind one door.

**Next:** [[backend/frameworks/net-http/08-production/087-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]]. One file, one command, health checks in order, and only the gateway's port open to the outside.

## Related
<!-- bite: 6d32f0df-10c7-4a35-8958-84a0d756412c -->

- [[backend/frameworks/net-http/08-production/085-production-config-and-docker-1|Previous: Production Config and Docker 1]]
- [[backend/frameworks/express/08-production/085-production-config-and-docker-2|The same lesson in Express]] — npm layers where Go has the module cache
- [[backend/frameworks/net-http/02-the-core-backend/005-structuring-a-go-service|Structuring a Go Service]] — the `cmd/` layout the `CMD` build argument selects from

## About this lesson
<!-- bite: c98ca1b4-ac23-4e8c-873c-209eb42625d0 -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged; not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 86, part 2 of 3 on production config and Docker, in [[backend/frameworks/net-http/index|net/http]]. Covers three database roles (`mamaput_migrate` owns and migrates, `mamaput_app` changes rows only via default privileges, `notifications` is walled into its own database, passwords quoted through psql variables), one parameterized multi-stage `Dockerfile` (dependencies before code, cache mounts, `CGO_ENABLED=0`, `-trimpath`, `-X main.version`), a distroless final image with nothing but the program, `.dockerignore` as a security boundary, and tool-less health checks. Written for Go 1.24 or later and Docker with BuildKit.
- **History:** part 2 of the old lesson *Production Config and Docker*, split on 2026-12-10; brought to the standard on 2026-12-12. Parts 1 and 3: [[backend/frameworks/net-http/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] and [[backend/frameworks/net-http/08-production/087-production-config-and-docker-3|Production Config and Docker 3]].
