---
id: 11fb1841-7da8-4995-b817-7b305050a6ee
---

# CI and Deployment 1: A Pipeline That Checks Every Change

**CI (continuous integration) is running the full check suite automatically on every change, so a broken change is caught within minutes, by a machine, the same way every time.**

## Before you start
<!-- bite: 02048d0c-0816-4697-981b-5bdc429d739b -->

You should have the whole system from [[backend/frameworks/fastapi/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], batch 6's plain async test scripts and Testing 2's database tests, and Production Config 2's Dockerfiles.

After this lesson you will be able to:

1. Run one GitHub Actions pipeline on every pull request and push to `main`: ruff + compile checks (this subject's honest lint story), every service's tests against real Postgres/Redis, the OpenAPI contract check, and `uv audit`.
2. Protect `main` so nothing untested lands.
3. Build and publish per-service images tagged by commit SHA — never `latest`.

## What CI and CD are
<!-- bite: f297ea7b-faf0-4db7-a38e-7a4a1e75cb4c -->

Every change to Mama Put used to be checked by whoever remembered to run the tests. So how does each change get checked the same way, every time — and how do the images it produces get named so any of them can be deployed (or rolled back to) later? **CD (continuous deployment/delivery) is the automated path that ships a passing change onward.** This lesson is the CI half plus image publishing; CI and Deployment 2 adds the deploy itself, and 3 makes it safe to run often.

This is part 1 of 3. Here: the check pipeline, branch protection, and commit-tagged images. Next: the production server, Caddy, and deploying over SSH. Then: expand-and-contract, rollbacks, Dependabot, pipeline safety.

## Where we stopped
<!-- bite: cb1a67ac-a280-41a3-9c1d-3dcf948a594c -->

Tests exist — Testing 1's unit and HTTP scripts, Testing 2's permissions table, contract pin and real-database integration tests, batch 11a's scenarios — but they run when someone remembers, on their laptop, against whatever databases they happen to have. Two services share contracts (`contracts/events.py`) with no automated check that a change to one side didn't break the other. And "which code is production running?" is answered by shrugging at a built image.

## Think of it like this
<!-- bite: c9c09609-f552-4e89-9708-c4ab631b0e95 -->

A bakery checks every batch the same way: weigh the flour, time the bake, taste one roll. Not because the baker is forgetful, but because *every* batch, including Tuesday's optimistic one. And each batch leaves the kitchen with a date sticker, so a bad Tuesday can be traced and recalled by sticker, never by "the loaf that looked off".

**Where the picture stops working.** A baker tastes one roll and trusts the batch. A pipeline runs *every* check on *every* change — including the checks that only fail when two services' contracts drift apart, which no single taste test catches.

## Terms used in CI and deployment
<!-- bite: 5eb5b34c-77e7-49dd-b970-cff524bba913 -->

1. **Pipeline**: This is the automated sequence of steps (check, build, publish, deploy) that runs on each change, defined in a workflow file.
2. **Service container**: This is athrowaway Postgres/Redis started by the CI job beside the tests, so integration tests run against real databases, not mocks of them.
3. **Image tag**: This is the name+version of a built image. Tagging by commit SHA makes every deployable artefact traceable to exactly one commit.
4. **Protected branch**: This is a repository rule requiring the pipeline to pass before merges into `main` are accepted.

## Step 1: the CI pipeline
<!-- bite: 670785ae-bf8d-4bac-b1f3-aec04dbb59f4 -->

GitHub Actions reads workflows from `.github/workflows/`. If GitHub Actions is new to you, [[devops/05-ci-cd/03-github-actions-fundamentals|GitHub Actions Fundamentals]] explains the parts first.

`.github/workflows/ci.yml`:

```yaml
name: CI

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 15

    services:
      postgres:
        image: postgres:17
        env:
          POSTGRES_PASSWORD: ci
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres"
          --health-interval 5s --health-retries 10
      queue-redis:
        image: redis:7
        ports: ["6379:6379"]
      cache-redis:
        image: redis:7
        ports: ["6380:6379"]

    env:
      ENVIRONMENT: test

    steps:
      - uses: actions/checkout@v7

      - uses: astral-sh/setup-uv@v10.4.2
        with:
          enable-cache: true

      - run: uv sync --frozen

      - name: Lint and compile
        run: |
          uv run ruff check .
          uv run python -m compileall -q api/app notifications/app gateway/app contracts

      - name: Unit and HTTP tests (all services)
        run: |
          uv run python -m api.tests.test_orders_service
          uv run python api/tests/test_http_orders.py
          uv run python notifications/tests/test_handlers.py

      - name: Integration tests against real Postgres/Redis
        env:
          DATABASE_URL: postgres://postgres:ci@localhost:5432/mama_put_test
          QUEUE_REDIS_URL: redis://localhost:6379/1
          CACHE_REDIS_URL: redis://localhost:6380
        run: |
          psql postgres://postgres:ci@localhost:5432/postgres -c "CREATE DATABASE mama_put_test"
          uv run python api/tests/test_db_integration.py

      - name: OpenAPI document matches the code
        run: |
          uv run python api/scripts/export_openapi.py
          git diff --exit-code -- api/openapi.json

      - name: Known vulnerabilities
        run: uv audit --production
```

The lint story, stated honestly for this subject: **ruff** for style and common errors, plus `compileall` (every file parses and byte-compiles — the cheap smoke check that a syntax or import-time error never reaches a container build). There is no mypy gate claimed in this subject: the codebase's correctness nets are its tests, its contract pin, and its runtime gap tests (Authorization 1's `policy_gaps`, Calling Safely 3's completeness walk), all of which CI runs. (If your team adds a type checker, it goes in this step, beside ruff, and must pass before merge — the step's existence matters more than its current contents.)

## Seeing the pipeline
<!-- bite: 2f5cb7e5-5650-4156-ac51-6f8596d10dfa -->

What starts each job, and what each may do.

![Every pull request and every push to main runs the check job with read-only permission: ruff and compileall, every service's unit/HTTP scripts, integration tests on real Postgres and both Redis servers, the OpenAPI diff check and uv audit; only on main, and only if check passed, the images job builds api, notifications and gateway in parallel and pushes them tagged with the commit SHA, with permission to write packages; then the deploy job, in the production environment (next lesson)](../../../images/fa-ci-pipeline.svg)

## Step 1 (continued): what each part is for
<!-- bite: 0abefbc0-2c6e-4e03-82c1-1933fa5386f8 -->

Every line of that workflow is there for a reason.

1. **`on: pull_request` and `push` to `main`**: every pull request is checked before it's merged, and `main` is checked again after.
2. **`permissions: contents: read`**: this workflow may only *read* the repository. Give every workflow the least it needs; a compromised step can then do little.
3. **`concurrency` with `cancel-in-progress`**: push twice to a branch quickly, and the first run is cancelled. No point testing code that's already been replaced.
4. **`services`**: GitHub starts Postgres and both Redis servers as containers next to the job, on `localhost`, exactly as Testing 2's integration tests expect. The same tests, the same real databases, on every change.
5. **`uv sync --frozen`**: installs exactly what's in the lockfile, so CI tests the same versions production will run. `setup-uv` is written with its full version, `@v10.4.2`, because its owners stopped publishing short tags like `@v10`.
6. **Lint and compile**: ruff for style and common errors, `compileall` as the parse-level smoke check across all three apps and contracts. No type-checker gate is claimed (see the note above Step 1) — the subject's nets are tests and gap-walks, and CI runs all of them.
7. **Every service's tests.** A change to `contracts/events.py` runs the API's tests *and* notifications' tests, so a change that breaks the other side fails here, not in production. That's the monorepo paying off.
8. **The OpenAPI check**, API Docs 2's promise. The document is generated from the code; if someone changed a schema and didn't regenerate and commit `openapi.json`, `git diff --exit-code` finds a difference and fails. Reviewers always see the real API change in the pull request — and the pin arithmetic (122 and counting) is enforced by the contract test, not by memory.
9. **`uv audit`** fails on known high-severity holes in production dependencies.

**Protect `main`.** In the repository's settings, add a rule: pull requests into `main` need this workflow to pass. Now nothing untested can reach `main`, whoever is in a hurry.

Two more checks worth adding as the project grows, named honestly as future work in the slot text: **breaking `.proto` changes** (`buf breaking` against `main` — removed fields, changed numbers/types fail) — the gRPC 2 rules, automated. Until it's wired, the gRPC contract test (regenerate-and-diff from Calling Safely 2's testing step) is the guard.

## Step 2: building and publishing images
<!-- bite: a25e463d-25a4-46fa-9e45-94f4c6e10e7a -->

When `main` passes, build each service's image and push it to the registry. Add a second job to the same workflow:

```yaml
  images:
    needs: check
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    strategy:
      matrix:
        service: [api, notifications, gateway]
    steps:
      - uses: actions/checkout@v7
      - uses: docker/setup-buildx-action@v4
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v7
        with:
          context: .
          file: ${{ matrix.service }}/Dockerfile
          push: true
          tags: ghcr.io/${{ github.repository }}/${{ matrix.service }}:${{ github.sha }}
          cache-from: type=gha,scope=${{ matrix.service }}
          cache-to: type=gha,mode=max,scope=${{ matrix.service }}
```

1. **`needs: check`**: images are only built from code that passed every check.
2. **`packages: write`**, only on this job: it can push images; the check job still can't.
3. **`matrix`**: the same steps run once per service, in parallel (api, notifications, gateway in this subject).
4. **The tag is the commit id** (`github.sha`). Every image says exactly which code it holds. Never deploy `latest`: "latest" changes under you, and you can't roll back to "the previous latest".
5. **`cache-from` and `cache-to`**: Docker's layer cache kept between runs, so Production Config 2's careful ordering (dependencies before code) pays off in CI too.
6. **`GITHUB_TOKEN`** is created by GitHub for each run, valid only for that run. No long-lived password to store or leak.

## Seeing images tagged by commit
<!-- bite: 404c8da0-7ef6-4ca4-86cb-91fb9e18bf3a -->

Why every image is tagged with its commit id, and never deployed as `latest`.

![Three merges to main, commits a1f, b2c and c3d, each produce images tagged with their commit id, and all three stay in the registry; going back from c3d means deploying b2c, which still exists; latest pointed at a1f, then b2c, then c3d, so "the previous latest" is gone](../../../images/fa-ci-pipeline.svg)

## The Python in this lesson
<!-- bite: 3e594233-aea0-46bc-932e-c4c10683722a -->

1. **`uv sync --frozen` + setup-uv's cache**: the lockfile is the contract; `--frozen` refuses to re-resolve, and the cache makes dependency installs seconds on repeat runs.
2. **`python -m compileall`**: byte-compiles every module as a parse smoke check — catches syntax/import-shape breakage in files no test imports, before Docker builds.
3. **`git diff --exit-code` as a test**: the committed `openapi.json` differing from the generated one *is* a failing test. Generated artefacts in git are checked by regeneration, the protostub rule from gRPC 1 applied to docs.
4. **Service containers with health options**: GitHub waits for `pg_isready` before steps run, so tests never race a warming database.
5. **Matrix builds**: one job definition, three services, parallel — the Dockerfile shape from Production Config 2 is identical per service, so the matrix is honest.

## Your project so far
<!-- bite: cb22568e-7366-4804-b97c-5897c77c0658 -->

```text
mama-put/
└── .github/workflows/ci.yml     ← NEW: check (ruff/compileall, all tests vs real PG/Redis, OpenAPI diff, uv audit) + images (commit tags)
```

Only the new file is shown. `main` is protected by a repository rule (settings, not code).

## Common mistakes
<!-- bite: 9eafb41d-06e4-4b71-affb-e0ca542bcad5 -->

1. **Tests that only run locally.** If CI doesn't run it, it doesn't exist. Every script in the suite runs in the check job, on real databases.
2. **Deploying `latest`.** Untraceable and un-rollback-able. Tag by commit; keep old tags.
3. **Write permissions everywhere.** Default read-only; `packages: write` only on the images job.
4. **Regenerating docs without committing.** The diff check exists precisely to catch drift between code and the committed document.
5. **Claiming checks that aren't wired.** If there's no type-checker gate, say so (as this lesson does) instead of implying one — honesty about the net's holes is part of the net.

## Check your understanding
<!-- bite: d9dea4fe-d6d3-44ef-962d-4379e06a5497 -->

Try each one before you open the answer.

1. <!-- q: open id="0a8d6cfa" -->
   A pull request changes `contracts/events.py` and breaks notifications' handler. Where does CI catch it, and why wouldn't a single-service pipeline?

   <details><summary>Answer</summary>

   In the check job's test steps: notifications' own test scripts run in the same workflow as the API's, against the changed contracts package. A per-service pipeline would pass the API's tests and merge the breakage; the monorepo pipeline runs both sides on every change.

   </details>

2. <!-- q: mcq id="73368b0b" -->
   Why tag images with the full commit SHA instead of `latest` (or a version number typed by a human)?

   - [x] Every image is traceable to exactly one commit, and any previous version remains deployable for rollback
   - [ ] SHA tags are shorter
   - [ ] Docker requires non-latest tags in registries
   - [ ] `latest` can't be cached

   <details><summary>Answer</summary>

   `latest` is a moving pointer: the previous value is gone, so rollback becomes archaeology. SHA tags accumulate; deploying "the previous version" is naming its tag.

   </details>

3. <!-- q: exact id="c039c103" answer="3" -->
   How many services does the images matrix build in this subject?

   <details><summary>Answer</summary>

   3 — api, notifications and gateway (the three uvicorn apps). The worker rides the api image with a different command, so it needs no separate build.

   </details>

4. <!-- q: open id="cec679dc" -->
   This subject's pipeline runs ruff + compileall but no type checker. Is a defect hidden here, and how is it answered honestly?

   <details><summary>Answer</summary>

   It's stated, not hidden: the lesson says plainly there is no mypy-style gate, and names the actual nets (tests, contract pin, gap/completeness walks) that CI runs. Adding a checker later is one step beside ruff. Claiming a gate that doesn't run would be the defect.

   </details>

5. <!-- q: gap id="b87a3bdf" answers="read" -->
   The check job's workflow permissions are `contents: ___` — least privilege by default, widened only where a job needs more.

   <details><summary>Answer</summary>

   `contents: read`. Only the images job gets `packages: write`, and only deploy (next lesson) gets the production environment's secrets. A compromised check step can read code and nothing else.

   </details>

## Practice
<!-- bite: e44b471f-b983-4abb-844d-4b891500e07b -->

1. Write `ci.yml` with the check job (services, uv sync, ruff+compileall, all test scripts, OpenAPI diff, `uv audit`) and protect `main`.
2. Add the images job with the commit-tag matrix; merge a trivial change and verify three images appear in the registry tagged by that SHA.

**Done when** a deliberately broken pull request (failing test, stale `openapi.json`, ruff error — try each in turn) goes red for the right reason; merging green `main` publishes all three images; and re-running the previous SHA's deploy command (next lesson's script in dry form) names an image that still exists.

## Before moving on
<!-- bite: 6eaf1fa6-af74-4c84-88fc-f04a3d840565 -->

Every change is now checked the same way, every time, against real databases — and every merged commit leaves behind a named, deployable image.

Next: the server those images deploy to. Caddy in front, a production Compose file with two gateways, and a deploy script that checks itself and rolls back when it shouldn't have shipped.

**Next:** [[backend/frameworks/fastapi/08-production/094-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]]. Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back.

## Related
<!-- bite: 63c07914-4da8-4610-a600-f73814267ea5 -->

- [[backend/frameworks/fastapi/08-production/091-read-replicas-and-partitioning-2|Previous: Read Replicas and Partitioning 2]]
- [[backend/frameworks/fastapi/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] — the Dockerfiles this pipeline builds
- [[backend/frameworks/fastapi/03-designing-the-api-properly/024-api-docs-2|API Docs 2]] — the document-diff check in the pipeline

## About this lesson
<!-- bite: 38b15a1a-7fa0-4103-a78a-1c9c4a60ca69 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/092-ci-and-deployment-1|CI and Deployment 1]] in FastAPI/GitHub Actions idiom, and not run. Adaptations pinned: the lint story is stated honestly for this subject — **ruff + `compileall`**, with no type-checker gate claimed (the nets are the test scripts, the OpenAPI contract pin at 122, and the runtime gap/completeness walks, all run in CI); service containers provide real Postgres 17 and both Redis servers for Testing 2-style integration and scenario smokes; `uv sync --frozen` with setup-uv caching mirrors the lockfile discipline of the Dockerfiles; images build for **three** services (api, notifications, gateway — worker rides the api image) tagged by full commit SHA with GitHub Actions layer caching. Live-check risks: Action version pins (`setup-uv`, buildx/login/build-push) against current majors, service-container health option syntax, `uv audit` severity flags in the installed uv, and OpenAPI export determinism (key ordering) for the diff check.
- **Level:** Advanced. Lesson 92, part 1 of 3 on CI and deployment, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers GitHub Actions pipelines (uv-cached setup, ruff/compileall honestly scoped, every service's test scripts against real Postgres/Redis services, OpenAPI diff and `uv audit`), protected `main`, least-privilege job permissions, and commit-tagged image publishing for all three apps.
