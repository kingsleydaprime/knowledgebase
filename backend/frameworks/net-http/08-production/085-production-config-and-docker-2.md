---
id: e032a07b-041e-466d-92d5-7fd54a43675d
---

# Production Config and Docker 2: Least Power and the Dockerfile

**This lesson carries on from [[backend/frameworks/net-http/08-production/084-production-config-and-docker-1|Production Config and Docker 1: Config, Health and Shutdown]].**

## Step 4: a database user that can't drop tables
<!-- bite: 8a5b3be8-04e9-4cfa-9c40-49422e4e5a40 -->

Since lesson 8, the API has connected to Postgres as a user that owns everything and could `DROP TABLE orders`. A SQL injection we missed, a bug, or a stolen password would have the same power. The app only ever needs to read and write **rows**; changing the **schema** is migrations' job.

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
4. **`REVOKE ALL ... FROM PUBLIC`** on each database: by default every role can connect to every database. Now the app role can't open notifications' database, and notifications can't open the API's (lesson 25's rule, enforced by Postgres).
5. **Passwords as psql variables** (`-v api_pw=...` and `:'api_pw'` in the SQL): psql quotes them correctly, so a password with a `'` in it can't break the SQL. The quoted `<<'SQL'` stops the shell touching anything inside.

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

One catch: lesson 15's and lesson 18's clean-up jobs use `DELETE`, which the app role has. Lesson 8's migration runner keeps its own bookkeeping table, which it creates as the migrate role, so the app never needs to touch it.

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
4. **`-X main.version=${VERSION}`**: sets the string variable `version` in package `main` at build time. Each `main.go` has `var version = "dev"`, which lesson 27's logs and traces report. Lesson 29 passes the git commit.
5. **`./cmd/${CMD}`**: `--build-arg CMD=notifications` builds notifications; the default builds the API.

And the speed tricks:

1. **`COPY go.mod go.sum` before `COPY .`**, with `go mod download` in between. Docker reuses a step if nothing it depends on changed, so downloading modules is skipped until the dependencies change, not every time you change a line of code.
2. **`--mount=type=cache`** keeps Go's module and build caches between builds, so rebuilding after a small change takes seconds.

A `.dockerignore` keeps things out of the build that don't belong:

```text
.git
**/*_test.go
*.md
.env*
*.pem
secrets/
```

`*.pem` and `secrets/` matter most: lesson 26's private keys must never be copied into an image, where anyone who can pull it can read them.

Build and look:

```bash
docker build --build-arg CMD=api --build-arg VERSION=dev -t mamaput-api:dev .
docker images mamaput-api:dev
```

The test image I built this way was **9.81 MB**. The whole program, with everything it needs to run. (If Docker says "No output specified with docker-container driver", your builder is the newer `buildx` one; add `--load` to put the image into Docker's image list.)

**Time zones.** Lesson 4's `time.LoadLocation("Africa/Lagos")` needs time zone data. Distroless has it, and lesson 4 also imported `time/tzdata`, which embeds a copy in the binary (about 450 KB), so it works even on an empty `scratch` image. Belt and braces, for the one thing (shop hours, Lagos days for lesson 24's cap) that would silently go wrong without it.

**No `HEALTHCHECK` line.** You might expect one in the Dockerfile. I added one while testing, and two things went wrong. Newer Docker builders write images in the standard OCI format, which has no place for a health check, so the line was quietly dropped. And the short form (`HEALTHCHECK CMD /app healthcheck`) runs through `/bin/sh`, which distroless doesn't have, so the check failed every time. So health checks go in `compose.yaml` (step 6), in the list form that runs the program directly. There, I checked, the container goes `healthy`.

**Next:** [[backend/frameworks/net-http/08-production/086-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]].

## About this lesson
<!-- bite: c98ca1b4-ac23-4e8c-873c-209eb42625d0 -->

Part 2 of 3 of the old lesson *Production Config and Docker*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/08-production/086-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]] until it is brought to the standard.
