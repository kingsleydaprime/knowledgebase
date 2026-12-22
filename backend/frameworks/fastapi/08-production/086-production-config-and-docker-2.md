---
id: b7a63253-f5a1-4c03-8f1f-b2e3621cd2f2
---

# Production Config and Docker 2: Least Power and the Dockerfile

**A Docker image is a packaged filesystem plus a command: everything a program needs to run, frozen, so it runs identically anywhere.**

## Before you start
<!-- bite: 22f618c4-af5d-4a56-a9de-7e2f4e17fc4b -->

You should have checked config and polite shutdown from [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and the migrations runner from [[backend/frameworks/fastapi/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Split database users: a migrator that owns the schema, an app user that can only read and write rows.
2. Run migrations as their own one-shot step, never at app start-up.
3. Write a multi-stage, uv-based Dockerfile whose cache survives code-only changes, running non-root with exec-form `CMD`.

## What a Docker image is
<!-- bite: 9d959f99-28ab-4b56-8120-42d6ae5017f3 -->

Security 2 promised: give each part the least power it needs. So far the app has connected as `postgres`, which can do anything. So how does the running app lose the power to drop tables — and how does its image stay small, safe and fast to rebuild? **A container is one running instance of an image.** Production Config 1 made the *program* start safely; this lesson makes the *package* it ships in small, safe, and rebuildable in seconds.

This is part 2 of 3. Here: least-power database users, migrations as a step, and the Dockerfile line by line. Part 3 assembles everything in Compose.

## Where we stopped
<!-- bite: cebbd0ac-5a46-4f3c-a375-0639ce05b410 -->

The app connects as the Postgres superuser. A bug, or an SQL injection anywhere in raw asyncpg SQL, inherits the power to drop every table, read every database, and create users. Our migration runner runs as part of getting started on a laptop, which is fine there and wrong here: three copies starting together would race migrations, and the running app should never hold DDL power at all.

## Terms used in this lesson
<!-- bite: d62fdb0e-0202-4eeb-baa9-4d88965df691 -->

1. **Least privilege**: This is giving each identity only the permissions its job needs — the app user reads and writes rows; only the migrator creates or drops tables.
2. **Default privileges**: This is Postgres's rule that objects a role creates from now on automatically grant chosen rights to another role — so migrations need no follow-up grants.
3. **Multi-stage build**: This is building in one stage (with compilers and caches) and copying only the result into a clean final stage.
4. **Build cache**: This is Docker reusing each Dockerfile step's result when its inputs haven't changed — copy order decides how often that happens.
5. **Exec form**: This is `CMD ["uvicorn", ...]` with brackets: the program is the container's main process and receives `SIGTERM` directly, instead of a shell/npm middleman.

## Step 1: a database user that can't drop tables
<!-- bite: abc2a735-50ad-4789-b40d-75b12c793546 -->

Two database users instead of one superuser for everything:

1. **`migrator`** owns the schema. Migrations run as it. It can create and change tables.
2. **`mama_put_app`** is what the running API and worker use. It can read and write rows, and nothing else: no `CREATE`, no `DROP`, no `ALTER`.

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

`ALTER DEFAULT PRIVILEGES` means "every table `migrator` creates from now on, `mama_put_app` may read and write". So new migrations need no extra grants. The notifications user owns its own database and can't connect to `mama_put` at all (Splitting Out 3's rule, now enforced by Postgres grants rather than by politeness).

And migrations become **their own step**, run before the new version starts, as `migrator` (Compose's one-shot `migrate` service in the next lesson): the API never runs migrations at start-up. With three copies starting at once, three would try to migrate together, and the app user couldn't anyway. The ledger tables from Payments and Webhooks 4 get their extra protection here too: revoke `UPDATE`/`DELETE` on `ledger_movements`/`ledger_entries` from `mama_put_app`, as that lesson promised — even a bug can't rewrite history.

Ledger append-only grants, added to the same init script:

```sql
REVOKE UPDATE, DELETE ON ledger_movements, ledger_entries FROM mama_put_app;
```

## Seeing the three database users
<!-- bite: d1cc03a9-2e2e-405e-92c6-a173d42e9d18 -->

Who can do what in Postgres after Step 1.

![migrator owns mama_put and runs migrations, so it can create, alter and drop tables; mama_put_app, which the API and worker use, can only select, insert, update and delete rows, through default privileges, and cannot update or delete ledger entries; notifications owns its own database and can't connect to mama_put at all](../../../images/fa-db-users.svg)

## Step 2: the Dockerfile — uv-based, multi-stage
<!-- bite: 1802dcc8-512d-46d6-83d9-de9e1f4cd29b -->

One image per service. The build runs from the top of the monorepo, because each service needs `proto/`, `contracts/` and the shared uv workspace. `api/Dockerfile`:

```dockerfile
# syntax=docker/dockerfile:1

# 1. Resolve and install the workspace into a venv (cacheable layer).
FROM python:3.13-slim AS deps
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY api/pyproject.toml api/
COPY notifications/pyproject.toml notifications/
COPY contracts/pyproject.toml contracts/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# 2. The image we run: code + the built venv, nothing else.
FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 VIRTUAL_ENV=/app/.venv PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY --from=deps /app/.venv ./.venv
COPY proto ./proto
COPY contracts ./contracts
COPY api ./api
WORKDIR /app/api
USER appuser
EXPOSE 8000 50051 9464
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

(in the final stage a non-root `appuser` is created with `useradd` before `USER appuser` — shown in the line-by-line below.)

## Step 2 (continued): the Dockerfile, line by line
<!-- bite: bbe70473-f71d-45fc-a317-f504ab69bf1e -->

Every line of that file is a decision. Here they are.

1. **`python:3.13-slim`**: the runtime from batch 1's toolchain lesson, slim variant (no compiler toolchain, smaller attack surface). Pin it more exactly (patch version or digest) in real use, so builds don't change under you. Runtime choice, stated: **slim over distroless** for Mama Put — distroless (no shell, no package manager) is smaller and safer still, but debugging a Python app inside it (no `psql`-style shell-inside access, harder `py-spy` attaches from Profiling) costs more than the megabytes save at our scale; slim + non-root is the honest middle. Revisit when the image count grows.
2. **Two stages** ([[devops/03-docker/04-multi-stage-builds|multi-stage builds]]). The first resolves and installs dependencies into a venv; the second copies only the venv and the code. Nothing from the install step (uv's cache, the uv binary itself) ends up in the final image.
3. **`pyproject.toml` files copied before the code.** Docker caches each step. If only your code changed, the `uv sync` step is reused from cache, and builds take seconds. Copy the code first, and every code change reinstalls everything.
4. **`uv sync --frozen --no-dev`**: install exactly what the lockfile says (`--frozen`, never re-resolve), production dependencies only, no project install yet (the project arrives with the code copy). The `--mount=type=cache` for uv's cache makes repeated *dependency* installs fast too without baking the cache into any layer.
5. **No build step for our code.** There's nothing to compile: Python runs the `.py` files; byte-compilation happens in CI (type checks, the test suite), not here. Generated gRPC stubs arrive as committed files from `proto/` (gRPC 1's rule), copied with the code.
6. **`USER appuser`**: don't run as root. Create the user in the final stage (`RUN useradd --create-home appuser` before `USER`), own the uploads directory for it, and the process that gets exploited doesn't get root inside the container.
7. **`CMD ["uvicorn", ...]`**, in brackets (the exec form). Uvicorn is then the main process and receives `SIGTERM` directly, so the lifespan drain from Production Config 1 actually runs. `CMD uv run uvicorn ...` would put `uv` in between, and signal forwarding through wrappers is exactly the unreliable part.
8. **One image, several commands**: the worker is this image with `CMD ["python", "-m", "app.worker"]` overridden in Compose — no separate build, as the next lesson shows. Notifications gets the same Dockerfile shape with its own `pyproject.toml`, port and entry point.

## Step 3: what stays out of the image
<!-- bite: 8e2a9b3f-bbdc-46aa-862e-e403f8467ba8 -->

Add `.dockerignore` at the top, so the build never copies things it shouldn't:

```text
**/.venv
**/__pycache__
**/.env
**/.env.*
!**/.env.example
.git
**/uploads
**/tests
scenarios/
load/
```

The `.env` lines matter most: without them, `COPY api ./api` would copy your local secrets into the image, and anyone who gets the image gets them. (`load/` and `scenarios/` stay out too: test harnesses and their seed credentials have no business in a production image.)

**Build-cache behaviour**, asserted in the diagram script from the shared model: change only code → only the last copy step reruns (seconds); change a `pyproject.toml` → the sync step reruns too (minutes the first time, cache-assisted after).

## The Python in this lesson
<!-- bite: cfe54258-2927-4cb8-abb6-e2569b5c0a90 -->

1. **`ALTER DEFAULT PRIVILEGES`**: grants that apply to future objects — the mechanism that lets least-privilege survive new migrations without a grant script to forget.
2. **`uv sync --frozen`**: lockfile-exact installs. `--frozen` fails rather than re-resolving, so a build can never silently drift from the committed lock.
3. **`COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/`**: borrowing the uv binary from its official image in the deps stage only — it never reaches the final image.
4. **Exec-form `CMD`**: JSON-array command, no shell. PID 1 is uvicorn itself, so `SIGTERM` lands on the lifespan directly.
5. **`REVOKE UPDATE, DELETE` on ledger tables**: least privilege applied to history itself — the app role physically cannot rewrite the ledger its own bugs might want to.

## Your project so far
<!-- bite: 338185ab-6c7e-43b6-ba4c-cbf3923ceb65 -->

```text
mama-put/
├── .dockerignore                    ← NEW: no venv, no .env, no tests/load/scenarios in images
├── ops/postgres-init/01-users.sh    ← NEW: migrator / mama_put_app / notifications roles + default privileges
├── api/Dockerfile                   ← NEW: uv multi-stage, slim final, non-root, exec-form CMD
├── notifications/Dockerfile         ← NEW: same shape, own port/entry
└── gateway/Dockerfile               ← NEW: same shape (next lesson wires Compose)
```

Only the new files are shown.

## Common mistakes
<!-- bite: ad618357-4708-4737-893c-cd9c7259c8b7 -->

1. **App connects as superuser.** One injection away from `DROP TABLE`. Migrator owns schema; app role gets rows only, via default privileges.
2. **Migrations at app start-up.** Racing copies, and the app user couldn't run them anyway. One-shot migrate step, before start, as migrator.
3. **Code copied before manifests.** Every edit invalidates the dependency layer; builds take minutes. Manifests first, code last.
4. **Root in the container.** `USER appuser` costs one line. Anything the process writes (uploads) gets a named volume with matching ownership.
5. **Shell-form CMD through a wrapper.** Signals die in intermediaries (`uv run`, `npm start`, `sh -c`). Exec form, the server *is* PID 1.
6. **Secrets copied into images.** `.dockerignore` for `.env*` is load-bearing. Anyone with the image has its contents, forever.

## Check your understanding
<!-- bite: 7404248d-e2ae-4711-9a17-a05bbaaef16f -->

Try each one before you open the answer.

1. <!-- q: mcq id="f0ed8121" -->
   The running API, compromised via an injection bug, tries `DROP TABLE orders`. What happens?

   - [x] Postgres refuses: `mama_put_app` has row privileges only, no DDL
   - [ ] It succeeds; the app owns the database
   - [ ] It succeeds if the bug is clever enough
   - [ ] Postgres asks the migrator first

   <details><summary>Answer</summary>

   Refused. `mama_put_app` gets SELECT/INSERT/UPDATE/DELETE via default privileges and no CREATE/ALTER/DROP; only `migrator` owns the schema. Least privilege turns a would-be disaster into a permission error in the log.

   </details>

2. <!-- q: exact id="31615805" answer="1" -->
   A Dockerfile copies `pyproject.toml` files before installing dependencies, and copies code last. You change only Python code. How many layer steps rerun? (Answer with the number.)

   <details><summary>Answer</summary>

   1: only the final code copy reruns — the shared model's `rebuilt({'src'})` returns just the last step. Change a `pyproject.toml` instead and the sync step reruns too (the whole tail), which is why manifests go first.

   </details>

3. <!-- q: open id="d89ba7cf" -->
   Why must exec-form `CMD ["uvicorn", ...]` be used instead of `CMD uv run uvicorn ...`?

   <details><summary>Answer</summary>

   With exec form, uvicorn *is* PID 1 and receives SIGTERM directly, so the lifespan drain runs. Through `uv run` (or a shell), signals must be forwarded by the wrapper — unreliable — and the polite shutdown may never execute.

   </details>

4. <!-- q: gap id="8ec5a6ab" answers="default privileges" -->
   New tables created by future migrations automatically grant row access to the app user because of Postgres ___ set in the init script.

   <details><summary>Answer</summary>

   `ALTER DEFAULT PRIVILEGES FOR ROLE migrator ... GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mama_put_app` — every future migrator-created table inherits the grant, so least privilege survives schema evolution with no extra steps.

   </details>

5. <!-- q: mcq id="4136f960" -->
   Why run migrations as a separate one-shot step instead of in the API's lifespan?

   - [x] Three copies starting together would race migrations, and the app user shouldn't hold DDL power anyway
   - [ ] Lifespans can't run SQL
   - [ ] Migrations are too slow for start-up logging
   - [ ] Postgres requires a separate process

   <details><summary>Answer</summary>

   Concurrency and power: parallel copies racing one migration history is corruption-prone, and the running app's credentials deliberately lack DDL rights. A one-shot `migrate` service (as migrator, before start) makes ordering explicit.

   </details>

## Practice
<!-- bite: da403b23-ea31-4feb-a0db-1cab1d5ab72a -->

1. Write the init script, switch local Compose-less runs to the three users, and revoke ledger mutation from the app role.
2. Write the three Dockerfiles (uv multi-stage, non-root, exec-form), build each, and run the API image standalone with env from a file.

**Done when** `mama_put_app` gets `permission denied` on `DROP TABLE` and on `DELETE FROM ledger_entries` in psql; a new migration's tables are readable by the app with no grant edits; only-code rebuilds finish in seconds (cache hit shown); the container process runs as `appuser` and receives SIGTERM into the lifespan drain; and `.dockerignore` keeps `.env` and `scenarios/` out of every layer (`docker history` shows no secrets).

## Before moving on
<!-- bite: 9823e116-5823-42d7-bb4f-c7f3f607be46 -->

The machine side is least-power now: schema owned by a migrator nobody runs as, rows owned by an app that can't drop them, images built from manifests-first layers and run as nobody in particular.

Last assembly step: every service in one Compose file, starting in the right order, with exactly one door open to the outside — the gateway's.

**Next:** [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]]. One file and one command for everything, in order, with one door open.

## Related
<!-- bite: 4c3c6c0e-e9ba-41ac-a1db-33f53ce392cf -->

- [[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Previous: Production Config and Docker 1]]
- [[devops/03-docker/04-multi-stage-builds|Multi-stage Builds]] — the build-cache mechanics under this Dockerfile
- [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] — the ledger whose tables the app role now cannot rewrite

## About this lesson
<!-- bite: ea545d7e-591c-4e02-8a5f-5406d01901b4 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] in FastAPI/uv idiom, and not run. Adaptations pinned: least privilege is enforced by Postgres itself — `migrator` owns both databases' schema and runs migrations as a separate one-shot step (never at app start-up: racing copies plus no-DDL app credentials), `mama_put_app` gets row-only access via `ALTER DEFAULT PRIVILEGES` (surviving future migrations) and an explicit `REVOKE UPDATE, DELETE` on the ledger tables promised in Payments and Webhooks 4, and `notifications` cannot connect to `mama_put` at all; images are multi-stage **uv** builds (`uv sync --frozen --no-dev` in a deps stage with manifest-first copying for cache reuse, slim Python final stage chosen over distroless for debuggability at this scale, non-root `appuser`, exec-form `CMD ["uvicorn", ...]` so SIGTERM reaches the lifespan, one image reused for worker by command override). Live-check risks: uv workspace resolution inside the container build context, default-privileges inheritance for sequences and new schemas, exec-form signal delivery to uvicorn under `docker stop`, and `.dockerignore` completeness for workspace artifacts (`.venv`, lockfiles, caches).
- **Level:** Advanced. Lesson 86, part 2 of 3 on production config and Docker, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers least-privilege database users (migrator vs row-only app role, default privileges, ledger immutability), migrations as a one-shot step, a uv-based multi-stage Dockerfile with cache-friendly layering, non-root exec-form runtime, and keeping secrets and test harnesses out of images.
