---
id: 24a87b88-a30f-4c8b-8950-2f0bd4a26472
---

# Production Config and Docker 2: Least Power and the Dockerfile

**A Docker image is a packed, read-only file system with your app and everything it needs to run: the right Node, the dependencies, the code.**

## Before you start
<!-- bite: 1367e9c8-f834-4f32-922a-c5ecc8a8832f -->

You should have `config.ts`, the health checks and the shutdown from [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and Docker (or Podman) installed. If containers, images and volumes are new to you, read [[devops/03-docker/index|Docker]] first; this lesson uses them rather than teaching them from zero.

After this lesson you will be able to:

1. Give the app a database user that can't change the schema, and run migrations as their own step.
2. Write a small, safe Dockerfile for a Node service in a monorepo.
3. Keep secrets and tests out of the image with `.dockerignore`.

## What a Docker image is
<!-- bite: ba25e566-1a00-4b5d-88dd-9653c68cfd63 -->

Part 1 made the app check itself and stop politely. But it still connects to Postgres as a user that can drop every table, and it only runs where Node is installed. So how little power can the app have, and how do we pack it to run the same everywhere? **A container is a running copy of an image.** Every machine that runs the image runs exactly the same thing.

This is part 2 of 3. First we take power away from the app's database user, then we pack each service into an image. Part 3 starts all the images together with Docker Compose.

## Where we stopped
<!-- bite: cafee046-2423-4f0c-9b7a-84be7eced0b1 -->

Part 1 gave the API one checked config, liveness and readiness, and a shutdown in order. It still connects to Postgres as `postgres`, runs migrations by hand, and needs Node installed on whatever machine runs it.

## Terms used in this lesson
<!-- bite: ddd2fd50-4fb1-4d16-b9b5-7c907c63741e -->

1. **Image**: This is a packed, read-only file system with your app and everything it needs. A **container** is a running copy of an image.
2. **Dockerfile**: This is the recipe for building an image.
3. **Least privilege**: This means giving each part of a system only the power it needs to do its job, and nothing more.

## Step 1: a database user that can't drop tables
<!-- bite: 15a1f57f-df7f-4b4d-913d-2fb101337951 -->

Security 2 promised: give each part the least power it needs. So far the app has connected as `postgres`, which can do anything: drop every table, read every database, create users. A bug or an SQL injection with those powers is a disaster.

Two database users instead:

1. **`migrator`** owns the schema. Migrations run as it. It can create and change tables.
2. **`mama_put_app`** is what the running API uses. It can read and write rows, and nothing else: no `CREATE`, no `DROP`, no `ALTER`.

`ops/postgres-init/01-users.sh`, run by the Postgres container the first time it starts with an empty volume:

```bash
#!/bin/bash
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-SQL
  CREATE ROLE migrator      LOGIN PASSWORD '${MIGRATOR_PASSWORD}';
  CREATE ROLE mama_put_app  LOGIN PASSWORD '${APP_DB_PASSWORD}';
  CREATE ROLE notifications LOGIN PASSWORD '${NOTIFICATIONS_DB_PASSWORD}';
  CREATE DATABASE mama_put               OWNER migrator;
  CREATE DATABASE mama_put_notifications OWNER notifications;
  REVOKE ALL ON DATABASE mama_put FROM PUBLIC;
  GRANT CONNECT ON DATABASE mama_put TO mama_put_app;
SQL

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname mama_put <<-SQL
  GRANT USAGE ON SCHEMA public TO mama_put_app;
  ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mama_put_app;
  ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO mama_put_app;
SQL
```

`ALTER DEFAULT PRIVILEGES` means "every table `migrator` creates from now on, `mama_put_app` may read and write". So new migrations need no extra grants. The notifications user owns its own database and can't connect to `mama_put` at all (Splitting Out a Microservice 3's rule, enforced by Postgres).

And migrations become **their own step**, run before the new version starts, as `migrator`. The API never runs migrations at start-up: with three copies starting at once, three would try to migrate together, and the app user couldn't anyway.

## Seeing the three database users
<!-- bite: f17d95a6-2fb3-470e-9e08-7f2f14b6fd12 -->

Who can do what in Postgres after step 1.

![migrator owns the mama_put database and runs the migrations, so it can create, alter and drop tables; mama_put_app, which the API and worker use, can only select, insert, update and delete rows, through default privileges; notifications owns its own database and can't connect to mama_put at all](../../../images/ex-db-users.svg)

## Step 2: the Dockerfile
<!-- bite: f03f0191-3e1b-430b-899a-676595983f9b -->

One image per service. The build runs from the top of the monorepo, because each service needs `proto/`, `contracts/` and the shared lockfile.

`api/Dockerfile`:

```dockerfile
# syntax=docker/dockerfile:1

# 1. Install production dependencies only.
FROM node:24-slim AS deps
WORKDIR /app
COPY package.json package-lock.json ./
COPY api/package.json api/
COPY notifications/package.json notifications/
COPY contracts/package.json contracts/
RUN npm ci --omit=dev --workspace api

# 2. The image we run.
FROM node:24-slim
ENV NODE_ENV=production
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY proto ./proto
COPY contracts ./contracts
COPY api ./api
WORKDIR /app/api
USER node
EXPOSE 3000 50051 9464
CMD ["node", "--import", "@opentelemetry/auto-instrumentations-node/register", "src/server.ts"]
```

## Step 2: the Dockerfile, line by line
<!-- bite: 735e1925-9239-433a-9c0f-f49d7629e892 -->

Every line of that file is a decision. Here they are.

1. **`node:24-slim`**: Node 24 runs our TypeScript directly, like 23.6 did, and it's a long-term support release. `slim` leaves out tools we don't need, so the image is smaller and has less to attack. Pin it more exactly (`node:24.11-slim`, or a digest) in real use, so builds don't change under you.
2. **Two stages** ([[devops/03-docker/04-multi-stage-builds|multi-stage builds]]). The first installs dependencies; the second copies only the result. Nothing from the install step (npm's cache, build tools) ends up in the final image.
3. **`package.json` files copied before the code.** Docker caches each step. If only your code changed, the `npm ci` step is reused from the cache, and builds take seconds instead of minutes. Copy the code first, and every code change reinstalls everything.
4. **`npm ci --omit=dev --workspace api`**: install exactly what the lockfile says (`ci`, not `install`), without test tools, for the `api` workspace only. `sharp` gets its Linux build, because this runs in Linux.
5. **No build step.** There's nothing to compile: Node runs the `.ts` files. Type *checking* still matters, but it happens in CI (CI and Deployment 1), not here.
6. **`USER node`**: don't run as root. The official Node image has a `node` user for exactly this. If someone breaks into the app, they don't get root inside the container.
7. **`CMD ["node", ...]`**, in brackets (the "exec form"). Node is then the main process and receives `SIGTERM` directly. `CMD npm start` would put npm in between, and npm doesn't reliably pass signals on, so your polite shutdown would never run.
8. **The OpenTelemetry `--import` is in the command**, so tracing is loaded before the app, as Observability 3 required.

## Seeing the build cache
<!-- bite: 54be4c99-8e1d-4cba-bfea-cdb27dc26e5b -->

Why the `package.json` files are copied before the code.

![The Dockerfile's steps in order: the base image, the package.json files and lockfile, npm ci, then the code; when only the code changes, every step up to npm ci comes from the cache and only the last copy runs again; when a package.json changes, npm ci runs again too](../../../images/ex-docker-cache.svg)

## Step 3: what stays out of the image
<!-- bite: 6f2c60f6-eb20-40b8-b605-701b51022757 -->

Add `.dockerignore` at the top, so the build never copies things it shouldn't:

```text
**/node_modules
**/.env
**/.env.*
!**/.env.example
.git
**/uploads
**/*.test.ts
**/test
```

The `.env` lines matter most: without them, `COPY api ./api` would copy your local secrets into the image, and anyone who gets the image gets them.

`notifications/Dockerfile` is the same with `notifications` in place of `api`, `EXPOSE 9465`, and `src/main.ts`. The worker doesn't need its own image: it's the API image with a different command.

## Your project so far
<!-- bite: 6e4cf5ea-ab7e-402e-9105-ade8d96f10a0 -->

```text
mama-put/
├── .dockerignore                         ← NEW: no node_modules, no .env, no tests in images
├── ops/
│   └── postgres-init/01-users.sh         ← NEW: migrator, mama_put_app, notifications; databases; grants
├── api/
│   └── Dockerfile                        ← NEW: two stages, slim, non-root, exec-form CMD
└── notifications/
    └── Dockerfile                        ← NEW
```

Only the new files are shown.

## Common mistakes
<!-- bite: 19a00c35-a45b-4cc7-b193-2b32e3c43f71 -->

1. **`CMD npm start`.** Signals don't reach Node, and shutdown never runs.
2. **Running as root in the container**, or copying `.env` into the image.
3. **The app connecting as the database owner.** One injection and the tables can be dropped.
4. **Migrations at app start-up.** Several copies race, and a half-applied migration takes everything down.

## Check your understanding
<!-- bite: 950bb7d1-1612-467f-b0f0-91844266cc8d -->

Try each one before you open the answer.

1. <!-- q: open id="98bf277e" -->
   Why copy the `package.json` files into the image before the source code?

   <details><summary>Answer</summary>

   Docker caches each step. Dependencies change rarely; code changes all the time. With the `package.json` files first, a code-only change reuses the cached `npm ci` step and the build is fast.

   </details>

2. <!-- q: open id="ce7434ef" -->
   The API connects as `mama_put_app`. An SQL injection gets through somewhere. What can't the attacker do that they could have done as `postgres`?

   <details><summary>Answer</summary>

   Create, change or drop tables, create users, or touch other databases such as notifications'. They're limited to reading and writing rows in `mama_put`'s tables, which is still bad, but far smaller and easier to recover from.

   </details>

3. <!-- q: mcq id="951d26a7" -->
   Why does the Dockerfile end with `CMD ["node", ...]` and not `CMD npm start`?

   - [x] So Node gets `SIGTERM` itself, and the polite shutdown runs
   - [ ] Because npm isn't installed in `slim` images
   - [ ] So the image is smaller
   - [ ] Because `npm start` runs the tests

   <details><summary>Answer</summary>

   In the exec form, Node is the main process and gets `SIGTERM` directly. npm in between doesn't reliably pass signals on, so part 1's polite shutdown would never run.

   </details>

4. <!-- q: mcq id="c5b97b14" -->
   Three copies of the API start at once. Why don't they run the migrations themselves?

   - [x] They would race, and `mama_put_app` isn't allowed to change the schema anyway
   - [ ] Migrations only run on Mondays
   - [ ] Node can't run SQL files
   - [ ] The health check would fail

   <details><summary>Answer</summary>

   They would race, three migrating together, and a half-applied migration could take everything down. Besides, `mama_put_app` can't change the schema. Migrations run once, as `migrator`, as their own step before the new version starts.

   </details>

5. <!-- q: gap id="cd3b3751" answers="node" -->
   The line `USER ___` in the Dockerfile makes the app run as the official Node image's non-root user.

   <details><summary>Answer</summary>

   `node`.

   </details>

6. <!-- q: open id="e98e2f68" -->
   Why do the `.env` lines in `.dockerignore` matter most?

   <details><summary>Answer</summary>

   Without them, `COPY api ./api` would copy your local `.env`, with real secrets, into the image. Anyone who gets the image would get the secrets. Secrets come from the platform when the container runs, never from the image.

   </details>

## Practice
<!-- bite: 773d4164-d74c-4e65-aa79-c29d48adffa0 -->

1. Write `ops/postgres-init/01-users.sh`, start a fresh Postgres with it, and run the migrations as `migrator`.
2. Write both Dockerfiles and `.dockerignore`, and build both images.
3. Look at their sizes (`docker images`). Then remove `.dockerignore` and build again, and see what changed (and check whether your `.env` got in).

**Done when** both images build; `docker run --rm <api image> whoami` prints `node`; no `.env` is inside either image; and connected as `mama_put_app`, `DROP TABLE orders` is refused while `SELECT` works.

## Before moving on
<!-- bite: 7c4db70d-9a67-4a11-ac1b-dc02b6e4e1e2 -->

Each service is now an image: small, non-root, with no secrets inside. And Postgres gives the app only the power to read and write rows.

But the images still have to be started in the right order, with Postgres, two Redis servers, Jaeger and Prometheus, each wired to the others, and with only one door open to the outside.

**Next:** [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]]. One file and one command for the whole system.

## Related
<!-- bite: ce36fa91-1071-45f9-84f0-cb67732d7270 -->

- [[devops/03-docker/index|Docker]]: images, containers, networks and volumes in more depth
- [[backend/frameworks/express/04-who-can-do-what/031-security-2|Security 2]]: least power, here applied to the database user
- [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Previous: Production Config and Docker 1]]

## About this lesson
<!-- bite: a197c0f1-9eff-437d-8032-d137a9834bfc -->

**Level:** Advanced. Lesson 86, part 2 of 3 on production config and Docker, in [[backend/frameworks/express/index|Express]]. Covers separate migrator and app database users with default privileges, migrations as their own step, a two-stage Dockerfile for a monorepo with cached dependency installs, a non-root user and exec-form `CMD`, and `.dockerignore`. Split from the single "Production Config and Docker" lesson on 2026-12-10.
