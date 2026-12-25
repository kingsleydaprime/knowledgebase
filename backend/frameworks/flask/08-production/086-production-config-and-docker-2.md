---
id: eee5220c-24a8-46cc-97c7-d50ddef86ffc
---

# Production Config and Docker 2: Least Power and the Dockerfile

**A Docker image is a packaged filesystem plus a command: everything a program needs to run, frozen, so it runs identically anywhere.**

## Before you start
<!-- bite: b8e1b762-a7fc-4903-a58f-da4e47ee06fa -->

You should have checked config and polite shutdown from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]], and the migrations runner from [[backend/frameworks/flask/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]] (`uv run python scripts/migrate.py`, by path).

After this lesson you will be able to:

1. Split database users: a migrator that owns the schema, an app user that can only read and write rows.
2. Run migrations as their own one-shot step, never at app start-up.
3. Write a multi-stage, uv-based Dockerfile whose cache survives code-only changes, running non-root with exec-form gunicorn.

## What a Docker image is
<!-- bite: 16784daf-87b3-40b2-826a-ac3e6cdcf0dc -->

Security 2 promised: give each part the least power it needs. So far the app has connected as `postgres`, which can do anything. So how does the running app lose the power to drop tables, and how does its image stay small, safe and fast to rebuild? **A container is one running instance of an image.** Production Config and Docker 1 made the *program* start safely; this lesson makes the *package* it ships in small, safe, and rebuildable in seconds.

This is part 2 of 3. Here: least-power database users, migrations as a step, and the Dockerfile line by line. Part 3 assembles everything in Compose.

## Where we stopped
<!-- bite: 908c2600-191c-4e46-a067-a05022210a98 -->

The app connects as the Postgres superuser. A bug, or an SQL injection anywhere in raw psycopg SQL, inherits the power to drop every table, read every database, and create users. Our migration runner runs as part of getting started on a laptop, which is fine there and wrong here: four gunicorn workers starting together would race migrations (each process building its own pool), and the running app should never hold DDL power at all.

## Terms used in this lesson
<!-- bite: 0b7e75e2-34ff-4c07-bca5-56c178e0db52 -->

1. **Least privilege**: This is giving each identity only the permissions its job needs, the app user reads and writes rows; only the migrator creates or drops tables.
2. **Default privileges**: This is Postgres's rule that objects a role creates from now on automatically grant chosen rights to another role, so migrations need no follow-up grants.
3. **Multi-stage build**: This is building in one stage (with compilers and caches) and copying only the result into a clean final stage.
4. **Build cache**: This is Docker reusing each Dockerfile step's result when its inputs haven't changed. Copy order decides how often that happens.
5. **Exec form**: This is `CMD ["gunicorn", ...]` with brackets: gunicorn is the container's main process family and receives `SIGTERM` directly, instead of a shell or `uv run` middleman.

## Step 1: a database user that can't drop tables
<!-- bite: 0398a20b-982e-4932-ab9f-f92d4e7da425 -->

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

`ALTER DEFAULT PRIVILEGES` means "every table `migrator` creates from now on, `mama_put_app` may read and write". So new migrations need no extra grants. The notifications user owns its own database and can't connect to `mama_put` at all (Splitting Out a Microservice 1's rule, now enforced by Postgres grants rather than by politeness; that lesson's scratch already caught the `GRANT CREATE ON SCHEMA public` its private database needed, which this init script keeps for the notifications database's own schema).

And migrations become **their own step**, run before the new version starts, as `migrator` (Compose's one-shot `migrate` service in the next lesson, running `python scripts/migrate.py`): the API never runs migrations at start-up. With four workers starting at once, four would try to migrate together, and the app user couldn't anyway. The ledger tables from Payments and Webhooks 4 get their extra protection here too: revoke `UPDATE`/`DELETE` on `ledger_movements`/`ledger_entries` from `mama_put_app`, as that lesson promised, so even a bug can't rewrite history:

```sql
REVOKE UPDATE, DELETE ON ledger_movements, ledger_entries FROM mama_put_app;
```

All of it verified in scratch while writing, against a throwaway Postgres (locally-present `postgres:16-alpine`; the lessons pin `postgres:17`): the app user inserts and selects into a brand-new migrator-created table with no extra grant (default privileges working), `DROP TABLE` as the app user is refused with "must be owner of table", `DELETE` on a ledger table is refused with "permission denied", and the notifications user cannot so much as connect to `mama_put` ("permission denied for database").

## Seeing the three database users
<!-- bite: 538255bd-5a9b-4e27-b344-ea7cc4b6dc21 -->

Who can do what in Postgres after Step 1.

![Three database users after the split: the migrator owns the schema and runs migrations so it can create, alter and drop tables; the app user used by the API and worker can only select, insert, update and delete rows through default privileges and cannot update or delete ledger entries; the notifications user owns its own database and cannot connect to the API database at all.](../../../images/fl11a-db-users.svg)

## Step 2: the Dockerfile, uv multi-stage for this layout
<!-- bite: daf9ccd5-13d1-4aa8-bdfb-c801dafb6b6b -->

One image shape per service, all built from the repo root, because this subject is still **one uv project** (Splitting Out a Microservice 1 deliberately deferred the workspace restructure to practice, with the boundary proved without it). The Dockerfile below is written for that real layout: root `pyproject.toml`/`uv.lock`, code in `app/`, `notifications/`, `gateway/`, `contracts/`, committed gRPC stubs under `app/grpc/`. If you later do the workspace practice, the same file gains per-member manifest copies; the layering logic does not change.

`api/Dockerfile`:

```dockerfile
# syntax=docker/dockerfile:1

# 1. Resolve and install the project into a venv (cacheable layer).
FROM python:3.13-slim AS deps
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# 2. The image we run: code + the built venv, nothing else.
FROM python:3.13-slim
RUN useradd --create-home appuser
ENV PYTHONUNBUFFERED=1 VIRTUAL_ENV=/app/.venv PATH="/app/.venv/bin:$PATH"
WORKDIR /app
COPY --from=deps /app/.venv ./.venv
COPY app ./app
COPY notifications ./notifications
COPY gateway ./gateway
COPY contracts ./contracts
COPY scripts ./scripts
COPY worker.py ./
RUN mkdir -p uploads/photos && chown -R appuser:appuser uploads
USER appuser
EXPOSE 8000 50051
CMD ["gunicorn", "-w", "4", "--threads", "4", "-k", "gthread", \
     "--timeout", "30", "--graceful-timeout", "30", "--keep-alive", "2", \
     "--bind", "0.0.0.0:8000", "app.main:create_app()"]
```

## Step 2 continued: the Dockerfile, line by line
<!-- bite: 83d899fb-d18e-423d-bb4c-e84042e805a7 -->

Every line of that file is a decision. Here they are.

1. **`python:3.13-slim`**: the runtime from batch 1's toolchain lesson, slim variant (no compiler toolchain, smaller attack surface). Pin it more exactly (patch version or digest) in real use, so builds don't change under you. Runtime choice, stated: **slim over distroless** for Mama Put. Distroless (no shell, no package manager) is smaller and safer still, but debugging a Python app inside it (no shell-inside access, harder `py-spy` attaches from Profiling) costs more than the megabytes save at our scale; slim + non-root is the honest middle. Revisit when the image count grows.
2. **Two stages** ([[devops/03-docker/04-multi-stage-builds|multi-stage builds]]). The first resolves and installs dependencies into a venv; the second copies only the venv and the code. Nothing from the install step (uv's cache, the uv binary itself) ends up in the final image.
3. **Manifests copied before code.** Docker caches each step. If only your code changed, the `uv sync` step is reused from cache, and builds take seconds. Copy the code first, and every code change reinstalls everything.
4. **`uv sync --frozen --no-dev`**: install exactly what the lockfile says (`--frozen`, never re-resolve), production dependencies only, no project install yet (the project arrives with the code copy). The `--mount=type=cache` for uv's cache makes repeated *dependency* installs fast too without baking the cache into any layer.
5. **No build step for our code.** There's nothing to compile: Python runs the `.py` files; byte-compilation happens in CI (type checks, the test suite), not here. Generated gRPC stubs arrive as committed files under `app/grpc/` (gRPC 1's rule), copied with the code.
6. **`USER appuser`**: don't run as root. The user is created in the final stage, owns the uploads directory, and the process that gets exploited doesn't get root inside the container.
7. **Exec-form `CMD ["gunicorn", ...]`**, in brackets. Gunicorn is then the container's main process and receives `SIGTERM` directly, so Production Config and Docker 1's signal-plus-`atexit` shutdown actually runs (`--graceful-timeout 30` is its deadline). `CMD uv run gunicorn ...` would put `uv` in between, and signal forwarding through wrappers is exactly the unreliable part. The flags also encode [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s budgets in the image itself: 4 workers × 4 `gthread` threads, the timeouts Breaking It on Purpose 2 graded at the gateway.
8. **One image, several commands**: the worker is this image with `CMD ["python", "worker.py"]` overridden in Compose, and migrations are this image with `CMD ["python", "scripts/migrate.py"]`. No separate builds. Notifications gets the same Dockerfile shape with its own entry (`gunicorn ... "notifications.app:create_notifications_app()"`), the gateway its own (`"gateway.app:create_gateway_app()"`), all from the same root context.

## Seeing the build cache
<!-- bite: 96fa5c87-91ff-4dec-9eac-f776a104f36a -->

Why copy order is a build-time decision, asserted in the diagram script from a small layer model.

![Layer reuse in the image build: copying manifests before installing dependencies means a code-only change rebuilds just the final copy step in seconds, while a manifest change rebuilds the sync step and everything after it, which is why manifests go first and code goes last.](../../../images/fl11a-build-cache.svg)

## Step 3: what stays out of the image
<!-- bite: acea605a-9ead-4575-94f8-105c13669692 -->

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

The `.env` lines matter most: without them, `COPY app ./app` and its siblings would copy your local secrets into the image, and anyone who gets the image gets them. (`load/` and `scenarios/` stay out too: test harnesses and their seed credentials have no business in a production image.)

## The Python in this lesson
<!-- bite: 2d5c65f7-88d6-4759-9f6f-dbf541bc5859 -->

1. **`ALTER DEFAULT PRIVILEGES`**: grants that apply to future objects, the mechanism that lets least privilege survive new migrations without a grant script to forget. Scratch-verified: a table created by `migrator` after the init script is immediately readable and writable by `mama_put_app`.
2. **`uv sync --frozen`**: lockfile-exact installs. `--frozen` fails rather than re-resolving, so a build can never silently drift from the committed lock.
3. **`COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/`**: borrowing the uv binary from its official image in the deps stage only. It never reaches the final image.
4. **Exec-form `CMD`**: JSON-array command, no shell. Gunicorn is PID 1, so `SIGTERM` lands on the workers (and [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s handler) directly.
5. **`REVOKE UPDATE, DELETE` on ledger tables**: least privilege applied to history itself. The app role physically cannot rewrite the ledger its own bugs might want to (scratch-verified: permission denied).

## Your project so far
<!-- bite: 007d7c36-c305-4e48-abc1-3d90c30bb27a -->

```text
mama-put/
├── .dockerignore                    ← NEW: no venv, no .env, no tests/load/scenarios in images
├── ops/postgres-init/01-users.sh    ← NEW: migrator / mama_put_app / notifications roles + default privileges
├── api/Dockerfile                   ← NEW: uv multi-stage, slim final, non-root, exec-form gunicorn
├── notifications/Dockerfile         ← NEW: same shape, own entry point
└── gateway/Dockerfile               ← NEW: same shape (next lesson wires Compose)
```

Only the new files are shown.

## Common mistakes
<!-- bite: 5232d990-e924-4760-8245-a1dbadfb817e -->

1. **App connects as superuser.** One injection away from `DROP TABLE`. Migrator owns schema; app role gets rows only, via default privileges.
2. **Migrations at app start-up.** Racing workers, and the app user couldn't run them anyway. One-shot migrate step, before start, as migrator.
3. **Code copied before manifests.** Every edit invalidates the dependency layer; builds take minutes. Manifests first, code last.
4. **Root in the container.** `USER appuser` costs one line. Anything the process writes (uploads) gets a named volume with matching ownership.
5. **Shell-form CMD through a wrapper.** Signals die in intermediaries (`uv run`, shell wrappers). Exec form, gunicorn *is* PID 1.
6. **Secrets copied into images.** `.dockerignore` for `.env*` is load-bearing. Anyone with the image has its contents, forever.

## Check your understanding
<!-- bite: d06b11e9-be53-454f-b8f2-41041ec23eae -->

Try each one before you open the answer.

1. <!-- q: mcq id="f93ed19f" -->
   The running API, compromised via an injection bug, tries `DROP TABLE orders`. What happens?

   - [x] Postgres refuses: `mama_put_app` is not the owner and holds row privileges only, no DDL
   - [ ] It succeeds; the app owns the database
   - [ ] It succeeds if the bug is clever enough
   - [ ] Postgres asks the migrator first

   <details><summary>Answer</summary>

   Refused. `mama_put_app` gets SELECT/INSERT/UPDATE/DELETE via default privileges and no CREATE/ALTER/DROP; only `migrator` owns the schema. Scratch-verified: the refusal arrives as "must be owner of table", turning a would-be disaster into a permission error in the log.

   </details>

2. <!-- q: exact id="2e6b25d3" answer="1" -->
   A Dockerfile copies `pyproject.toml` files before installing dependencies, and copies code last. You change only Python code. How many layer steps rerun? (Answer with the number.)

   <details><summary>Answer</summary>

   1: only the final code copy reruns, the shared model's `rebuilt({'src'})` returns just the last step. Change a `pyproject.toml` instead and the sync step reruns too (the whole tail), which is why manifests go first.

   </details>

3. <!-- q: open id="df127063" -->
   Why must exec-form `CMD ["gunicorn", ...]` be used instead of `CMD uv run gunicorn ...`?

   <details><summary>Answer</summary>

   With exec form, gunicorn *is* PID 1 and receives SIGTERM directly, so [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s signal handler and graceful drain run. Through `uv run` (or a shell), signals must be forwarded by the wrapper, which is unreliable, and the polite shutdown may never execute.

   </details>

4. <!-- q: gap id="19741937" answers="default privileges" -->
   New tables created by future migrations automatically grant row access to the app user because of Postgres ___ set in the init script.

   <details><summary>Answer</summary>

   `ALTER DEFAULT PRIVILEGES FOR ROLE migrator ... GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO mama_put_app`, every future migrator-created table inherits the grant (scratch-verified on a new table), so least privilege survives schema evolution with no extra steps.

   </details>

5. <!-- q: mcq id="d969b392" -->
   Why run migrations as a separate one-shot step instead of in `create_app`?

   - [x] Four workers starting together would race migrations, and the app user shouldn't hold DDL power anyway
   - [ ] Factories can't run SQL
   - [ ] Migrations are too slow for start-up logging
   - [ ] Postgres requires a separate process for DDL

   <details><summary>Answer</summary>

   Concurrency and power: parallel workers racing one migration history is corruption-prone, and the running app's credentials deliberately lack DDL rights. A one-shot `migrate` service (as migrator, before start) makes ordering explicit.

   </details>

## Practice
<!-- bite: 38c98067-38b8-43ac-8d37-7126b2bb0bac -->

1. Write the init script, switch local runs to the three users, and revoke ledger mutation from the app role.
2. Write the three Dockerfiles (uv multi-stage, non-root, exec-form), build each, and run the API image standalone with env from a file.

**Done when** `mama_put_app` gets refused on `DROP TABLE` and on `DELETE FROM ledger_entries` in psql; a new migration's tables are readable by the app with no grant edits; only-code rebuilds finish in seconds (cache hit shown); the container process runs as `appuser` and receives SIGTERM into the graceful drain; and `.dockerignore` keeps `.env` and `scenarios/` out of every layer (`docker history` shows no secrets).

## Before moving on
<!-- bite: 0bc9d545-36d9-4750-aa0a-0bd5c62b2ecd -->

The machine side is least-power now: schema owned by a migrator nobody runs as, rows owned by an app that can't drop them, images built from manifests-first layers and run as nobody in particular.

Last assembly step: every service in one Compose file, starting in the right order, with exactly one door open to the outside, the gateway's.

**Next:** [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]]. One file and one command for everything, in order, with one door open.

## Related
<!-- bite: 11c270f8-f185-4323-9cfc-e915c68821e5 -->

- [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Previous: Production Config and Docker 1]]
- [[devops/03-docker/04-multi-stage-builds|Multi-stage Builds]] — the build-cache mechanics under this Dockerfile
- [[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4]] — the ledger whose tables the app role now cannot rewrite

## About this lesson
<!-- bite: 2d3759b0-60b8-4b36-93e3-f62673d065f5 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] in Flask/uv idiom, and not run as a whole. Adaptations pinned: least privilege is enforced by Postgres itself, `migrator` owns the schema and runs migrations as a separate one-shot step (`python scripts/migrate.py`, Data with PostgreSQL 1's by-path runner), `mama_put_app` gets row-only access via `ALTER DEFAULT PRIVILEGES` and an explicit `REVOKE UPDATE, DELETE` on the ledger tables promised in Payments and Webhooks 4, and `notifications` cannot connect to `mama_put` at all; images are multi-stage **uv** builds for this subject's current single-project layout (the workspace restructure from Splitting Out a Microservice 1 remains practice, stated in-lesson), slim Python final stage chosen over distroless for debuggability, non-root `appuser`, exec-form `CMD ["gunicorn", ...]` encoding [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s budgets so SIGTERM reaches the workers, one image reused for worker and migrate by command override. Verified in scratch while writing, against a throwaway Postgres (locally-present `postgres:16-alpine`; lessons pin `postgres:17`): default-privileges inheritance on a new table, app-role DROP refusal ("must be owner of table"), ledger DELETE refusal ("permission denied"), and notifications' refused connection. Docker builds themselves (uv cache mounts, layer reuse timings, exec-form signal delivery to gunicorn) are written-not-run and queued. No new routes: the pin stays **63**.
- **Level:** Advanced. Part 2 of 3 on production config and Docker, in [[backend/frameworks/flask/index|Flask]]. Covers least-privilege database users (migrator vs row-only app role, default privileges, ledger immutability), migrations as a one-shot step, a uv-based multi-stage Dockerfile with cache-friendly layering for the single-project layout, non-root exec-form gunicorn encoding the deployment budgets, and keeping secrets and test harnesses out of images.
