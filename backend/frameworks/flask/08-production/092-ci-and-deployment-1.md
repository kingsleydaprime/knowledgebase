---
id: 01fea69d-4f42-4c93-9ded-ebfd100e35a7
---

# CI and Deployment 1: A Pipeline That Checks Every Change

**CI (continuous integration) is running the full check suite automatically on every change, so a broken change is caught within minutes, by a machine, the same way every time.**

## Before you start
<!-- bite: 423195c4-6a67-4602-aab2-d9c75c5d87f8 -->

You should have the whole system from [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], Testing 1's plain test scripts and Testing 2's real-database tests from [[backend/frameworks/flask/04-who-can-do-what/035-testing-2|Testing 2]], the committed OpenAPI document from [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|API Docs 2]], and Production Config 2's Dockerfiles.

After this lesson you will be able to:

1. Write one GitHub Actions pipeline on every pull request and push to `main`: compile checks (this subject's honest lint story), every service's tests against real Postgres/Redis, the OpenAPI contract check at pin 63, and `uv audit`.
2. Protect `main` so nothing untested lands.
3. Build and publish per-service images tagged by commit SHA — never `latest`.

## What CI and CD are
<!-- bite: 6a7c3b8f-c8e8-416f-88b9-629338ecd7b9 -->

Every change to Mama Put used to be checked by whoever remembered to run the tests. So how does each change get checked the same way, every time — and how do the images it produces get named so any of them can be deployed (or rolled back to) later? **CD (continuous deployment/delivery) is the automated path that ships a passing change onward.** This lesson is the CI half plus image publishing; CI and Deployment 2 adds the deploy itself, and 3 makes it safe to run often.

This is part 1 of 3. Here: the check pipeline, branch protection, and commit-tagged images. Next: the production server, Caddy, and deploying over SSH. Then: expand-and-contract, rollbacks, Dependabot, pipeline safety.

One honesty line before anything else, because it governs the whole lesson: **this workflow has not been run.** There is no GitHub repository for `mama-put` in this course to run it against. The YAML below is taught, parse-checked as YAML, and queued for its first real run (see About this lesson) — treat every step name as "this is what the pipeline will do", never "this is what it did".

## Where we stopped
<!-- bite: 1d66c71d-0f41-4083-973e-a10f20c9ede4 -->

Tests exist — Testing 1's unit and HTTP scripts, Testing 2's permissions table, contract pin and real-database integration tests, batch 11a's scenarios — but they run when someone remembers, on their laptop, against whatever databases they happen to have. Three services share contracts (`contracts/events.py`) with no automated check that a change to one side didn't break the other. And "which code is production running?" is answered by shrugging at a built image.

## Think of it like this
<!-- bite: 2c6576b0-6435-451e-92fd-fdfe3aabb6ae -->

A bakery checks every batch the same way: weigh the flour, time the bake, taste one roll. Not because the baker is forgetful, but because *every* batch, including Tuesday's optimistic one. And each batch leaves the kitchen with a date sticker, so a bad Tuesday can be traced and recalled by sticker, never by "the loaf that looked off".

**Where the picture stops working.** A baker tastes one roll and trusts the batch. A pipeline runs *every* check on *every* change — including the checks that only fail when two services' contracts drift apart, which no single taste test catches.

## Terms used in CI and deployment
<!-- bite: f6a55dee-0fc1-49ca-b06e-54b34e753d95 -->

1. **Pipeline**: This is the automated sequence of steps (check, build, publish, deploy) that runs on each change, defined in a workflow file.
2. **Service container**: This is a throwaway Postgres/Redis started by the CI job beside the tests, so integration tests run against real databases, not mocks of them.
3. **Image tag**: This is the name+version of a built image. Tagging by commit SHA makes every deployable artefact traceable to exactly one commit.
4. **Protected branch**: This is a repository rule requiring the pipeline to pass before merges into `main` are accepted.

## Step 1: the CI pipeline
<!-- bite: b84bfaae-bf43-4761-85a2-992adcf480dd -->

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

      - name: Compile check (every module parses)
        run: uv run python -m compileall -q api/app notifications/app gateway/app contracts tests

      - name: Unit and HTTP tests (all services)
        run: |
          uv run python -m tests.test_orders_service
          uv run python -m tests.test_orders_routes
          uv run python -m tests.test_route_audit
          uv run python -m tests.test_permissions
          uv run python -m tests.test_contracts

      - name: Integration tests against real Postgres/Redis
        env:
          DATABASE_URL: postgres://postgres:ci@localhost:5432/mama_put_test
          QUEUE_REDIS_URL: redis://localhost:6379/1
          CACHE_REDIS_URL: redis://localhost:6380
        run: |
          uv run python tests/integration_db.py
          uv run python -m tests.test_orders_race

      - name: OpenAPI document matches the code (pin 63)
        run: |
          uv run python -m scripts.write_openapi
          git diff --exit-code -- openapi/openapi.json
          uv run python -m tests.test_openapi_contract

      - name: Known vulnerabilities
        run: uv audit
```

The lint story, stated honestly for this subject — and here a disagreement with this lesson's own index blurb must be pinned aloud: the index promises "type-checks", but **this subject has never gated on a type checker**. Wiring Dependencies named mypy as a tool that *checks* the Protocol promises; nothing runs it as a gate, and no lint tool was ever added. So the pipeline's first step is `compileall` — every file parses and byte-compiles — labelled what it is: a compile check, not a type check. The correctness nets CI actually runs are the test scripts, the contract pin at **63**, and the runtime completeness walks (Authorization 1's `policy_gaps`, the route audit). If your team adds mypy or ruff later, it goes in this step, beside `compileall`, and must pass before merge — the step's existence matters more than its current contents, and claiming a gate that doesn't run would be the defect.

## Seeing the pipeline
<!-- bite: 5854c75a-c65f-4d0f-8502-6e9877d7d66f -->

What starts each job, and what each may do.

![Every pull request and every push to main runs the check job with read-only permission: a compile check, every service test script against real Postgres and both Redis servers, the contract test pinning 63 operations against the committed openapi document, and the dependency audit; only on main and only if check passed, the images job builds api, notifications and gateway in parallel and pushes them tagged with the full commit SHA, with permission to write packages.](../../../images/fl11b-ci-pipeline.svg)

## Step 1 (continued): what each part is for
<!-- bite: 470be6df-2a2e-4675-a361-5345e7f8ebce -->

Every line of that workflow is there for a reason.

1. **`on: pull_request` and `push` to `main`**: every pull request is checked before it's merged, and `main` is checked again after.
2. **`permissions: contents: read`**: this workflow may only *read* the repository. Give every workflow the least it needs; a compromised step can then do little.
3. **`concurrency` with `cancel-in-progress`**: push twice to a branch quickly, and the first run is cancelled. No point testing code that's already been replaced.
4. **`services`**: GitHub starts Postgres and both Redis servers as containers next to the job, on `localhost`, exactly as Testing 2's integration tests expect (queue Redis on 6379 with database 1, cache Redis on 6380 — this subject's two-Redis layout, carried over). The same tests, the same real databases, on every change. The database name is a `_test` one, which the integration scripts' own guard demands (Testing 2).
5. **`uv sync --frozen`**: installs exactly what's in the lockfile, so CI tests the same versions production will run. `setup-uv` is written with its full version, `@v10.4.2`, because its owners stopped publishing short tags like `@v10`.
6. **Compile check**: `compileall` as the parse-level smoke check across all three apps, contracts and tests. No type-checker gate is claimed (see the note above Step 1) — the subject's nets are tests and gap-walks, and CI runs all of them.
7. **Every service's tests.** A change to `contracts/events.py` runs the API's tests *and* notifications' tests, so a change that breaks the other side fails here, not in production. That's the monorepo paying off. Testing 1's plain module scripts run as written (`uv run python -m tests.…`) — this subject has no pytest, and CI doesn't invent one.
8. **The OpenAPI check**, API Docs 2's promise. The document is regenerated by its writer script (run as a module, as API Docs 2's lesson insists — by-path running breaks the app imports); if someone changed a schema and didn't regenerate and commit `openapi/openapi.json`, `git diff --exit-code` finds a difference and fails. Then the contract test counts the operations in the committed document and asserts the pin:

```python
import json

spec = json.load(open("openapi/openapi.json"))
operations = sum(len(ops) for ops in spec["paths"].values())
assert operations == 63, operations
```

Reviewers always see the real API change in the pull request — and the pin arithmetic (63 and counting, held since Breaking It on Purpose 1's trio) is enforced by the contract test, not by memory.

9. **`uv audit`** fails on known vulnerabilities in the resolved dependencies.

**Protect `main`.** In the repository's settings, add a rule: pull requests into `main` need this workflow to pass. Now nothing untested can reach `main`, whoever is in a hurry.

Two more checks worth adding as the project grows, named honestly as future work: **breaking `.proto` changes** (`buf breaking` against `main` — removed fields, changed numbers/types fail) — the gRPC 2 rules, automated. Until it's wired, the gRPC contract test (regenerate-and-diff from Calling Safely 2's testing step) is the guard.

## Step 2: building and publishing images
<!-- bite: 7a60583b-7699-4017-b0ce-0baa0d74efc8 -->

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
3. **`matrix`**: the same steps run once per service, in parallel (api, notifications, gateway in this subject — the worker rides the api image with a different command, Production Config and Docker 2's rule, so it needs no third build).
4. **The tag is the commit id** (`github.sha`). Every image says exactly which code it holds. Never deploy `latest`: "latest" changes under you, and you can't roll back to "the previous latest".
5. **`cache-from` and `cache-to`**: Docker's layer cache kept between runs, so Production Config and Docker 2's careful ordering (dependencies before code) pays off in CI too.
6. **`GITHUB_TOKEN`** is created by GitHub for each run, valid only for that run. No long-lived password to store or leak.

## Seeing images tagged by commit
<!-- bite: be5a6cd4-e560-4221-b363-84db853e3c3a -->

Why every image is tagged with its commit id, and never deployed as `latest`: three merges produce three tagged images that all stay in the registry, so going back from the newest means naming the previous tag — which still exists — instead of hunting for what "latest" used to point at. (The pipeline picture above shows the jobs; the tag is the `github.sha` in its images job.)

## The Python in this lesson
<!-- bite: 6ea5a459-1b98-4ae1-9ffe-3a981fa0b5c4 -->

1. **`uv sync --frozen` + setup-uv's cache**: the lockfile is the contract; `--frozen` refuses to re-resolve, and the cache makes dependency installs seconds on repeat runs.
2. **`python -m compileall`**: byte-compiles every module as a parse smoke check — catches syntax breakage in files no test imports, before Docker builds. It is not a type check, and the lesson says so.
3. **`git diff --exit-code` as a test**: the committed `openapi.json` differing from the generated one *is* a failing test. Generated artefacts in git are checked by regeneration, the protostub rule from gRPC 1 applied to docs — with the writer run as a module, the API Docs 2 form.
4. **The contract count as a test**: operations counted from the committed document and asserted at 63 — the pin this subject has held since [[backend/frameworks/flask/08-production/083-breaking-it-on-purpose-1|lesson 083]], enforced by a test anyone can run, not by a number remembered in prose.
5. **Service containers with health options**: GitHub waits for `pg_isready` before steps run, so tests never race a warming database.

## Your project so far
<!-- bite: fa4085b5-1bb8-4dc3-a01d-56b87d16e4ce -->

```text
mama-put/
└── .github/workflows/ci.yml     ← NEW: check (compileall, all tests vs real PG/Redis, OpenAPI diff + pin 63, uv audit) + images (commit tags)
```

Only the new file is shown. `main` is protected by a repository rule (settings, not code). And the reminder from the top of the lesson stands: this file is written, not run — its first run is queued live.

## Common mistakes
<!-- bite: b095472f-2a63-46c2-a5f0-12f09fb3b9a2 -->

1. **Tests that only run locally.** If CI doesn't run it, it doesn't exist. Every script in the suite runs in the check job, on real databases.
2. **Deploying `latest`.** Untraceable and un-rollback-able. Tag by commit; keep old tags.
3. **Write permissions everywhere.** Default read-only; `packages: write` only on the images job.
4. **Regenerating docs without committing.** The diff check exists precisely to catch drift between code and the committed document.
5. **Claiming checks that aren't wired.** If there's no type-checker gate, say so (as this lesson does) instead of implying one — honesty about the net's holes is part of the net.

## Check your understanding
<!-- bite: f72fbdcd-f260-4919-a0f5-17370d395592 -->

Try each one before you open the answer.

1. <!-- q: open id="de47a963" -->
   A pull request changes `contracts/events.py` and breaks notifications' handler. Where does CI catch it, and why wouldn't a single-service pipeline?

   <details><summary>Answer</summary>

   In the check job's test steps: notifications' own test scripts run in the same workflow as the API's, against the changed contracts package. A per-service pipeline would pass the API's tests and merge the breakage; the monorepo pipeline runs both sides on every change.

   </details>

2. <!-- q: mcq id="2890b8d6" -->
   Why tag images with the full commit SHA instead of `latest` (or a version number typed by a human)?

   - [x] Every image is traceable to exactly one commit, and any previous version remains deployable for rollback
   - [ ] SHA tags are shorter
   - [ ] Docker requires non-latest tags in registries
   - [ ] `latest` can't be cached

   <details><summary>Answer</summary>

   `latest` is a moving pointer: the previous value is gone, so rollback becomes archaeology. SHA tags accumulate; deploying "the previous version" is naming its tag.

   </details>

3. <!-- q: exact id="6887e327" answer="3" -->
   How many services does the images matrix build in this subject?

   <details><summary>Answer</summary>

   3 — api, notifications and gateway (the three Flask factory apps). The worker rides the api image with a different command, so it needs no separate build.

   </details>

4. <!-- q: open id="2eacdb32" -->
   This subject's pipeline runs `compileall` but no type checker, though the index blurb promises type-checks. Is a defect hidden here, and how is it answered honestly?

   <details><summary>Answer</summary>

   It's stated, not hidden: the lesson says plainly there is no type-checker gate in this subject (mypy was only ever named as a checker you may run), and names the actual nets (tests, contract pin 63, completeness walks) that CI runs. Claiming a gate that doesn't run would be the defect.

   </details>

5. <!-- q: gap id="8bc2b790" answers="read" -->
   The check job's workflow permissions are `contents: ___` — least privilege by default, widened only where a job needs more.

   <details><summary>Answer</summary>

   `contents: read`. Only the images job gets `packages: write`, and only deploy (next lessons) gets the production environment's secrets. A compromised check step can read code and nothing else.

   </details>

## Practice
<!-- bite: ec93ea02-34d5-4ca2-b6fd-dfc0061ff56a -->

1. Write `ci.yml` with the check job (services, uv sync, compileall, all test scripts, OpenAPI diff + pin count, `uv audit`) and protect `main`.
2. Add the images job with the commit-tag matrix; merge a trivial change and verify three images appear in the registry tagged by that SHA.

**Done when** a deliberately broken pull request (failing test, stale `openapi.json`, syntax error — try each in turn) goes red for the right reason; merging green `main` publishes all three images; and re-running the previous SHA's deploy command (CI and Deployment 2's script in dry form) names an image that still exists. (Until the first live run queued in About this lesson, "red for the right reason" is what the pipeline *should* do — say so in your own notes.)

## Before moving on
<!-- bite: ed81e84c-dcee-43eb-bf50-f5599639e30e -->

Every change is now checked the same way, every time, against real databases — and every merged commit leaves behind a named, deployable image.

Next: the server those images deploy to. Caddy in front, a production Compose file with two gateways, and a deploy script that checks itself and rolls back when it shouldn't have shipped.

**Next:** [[backend/frameworks/flask/08-production/094-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]]. Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back.

## Related
<!-- bite: c7d07a1a-130a-4734-a8ca-3f2c7ad3690b -->

- [[backend/frameworks/flask/08-production/091-read-replicas-and-partitioning-2|Previous: Read Replicas and Partitioning 2]]
- [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Production Config and Docker 2]] — the Dockerfiles this pipeline builds
- [[backend/frameworks/flask/03-designing-the-api-properly/024-api-docs-2|API Docs 2]] — the document-diff check in the pipeline

## About this lesson
<!-- bite: 5030bcdb-5dc6-4776-a1e8-34ededf79587 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/092-ci-and-deployment-1|CI and Deployment 1]] in Flask/GitHub Actions idiom, and not run — no GitHub repository exists for this project in the course, stated at the top of the lesson rather than implied away. The YAML was parse-checked as YAML while writing; its first run is queued live. Adaptations pinned: the lint story is stated honestly for this subject — **`compileall` only, with no type-checker gate claimed** (the lesson's index blurb promises type-checks; the disagreement is pinned aloud in Step 1, with mypy's named-but-ungated status from Wiring Dependencies as the evidence — the nets are the test scripts, the contract pin, and the completeness walks, all run in CI); tests are Testing 1's plain module scripts (`uv run python -m tests.…`, no pytest invented) against service containers providing real Postgres 17 and both Redis servers in this subject's two-Redis layout (queue 6379 db 1, cache 6380); the OpenAPI check regenerates via `python -m scripts.write_openapi` (API Docs 2's module form), diffs `openapi/openapi.json`, and asserts the operation count at **63**; images build for **three** services (api, notifications, gateway — worker rides the api image) tagged by full commit SHA with GitHub Actions layer caching. Live risks queued: the workflow's first run end to end (Action version pins against current majors, service-container health syntax, `uv audit` availability and flags, `compileall` over the whole tree, test-module forms, OpenAPI writer determinism for the diff check), and protecting `main` in repository settings. No new documented routes: the pin stays **63**.
- **Level:** Advanced. Part 1 of 3 on CI and deployment, in [[backend/frameworks/flask/index|Flask]]. Covers GitHub Actions pipelines (uv-cached setup, compileall honestly scoped instead of a claimed type gate, every service's test scripts against real Postgres/Redis services, OpenAPI diff and pin-63 contract count, `uv audit`), protected `main`, least-privilege job permissions, and commit-tagged image publishing for all three apps.
