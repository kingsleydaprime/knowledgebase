---
id: e3e4447c-7148-48ce-adba-9c9d25ff9faf
---

# CI and Deployment 1: A Pipeline That Checks Every Change

**Continuous integration (CI) means every change is automatically checked (type-checked, tested, built) before it can join the main code.**

## Before you start
<!-- bite: aad9fc69-492f-46d3-863c-6f869d031bd4 -->

You should have the whole system running with Docker Compose from [[backend/frameworks/express/08-production/087-production-config-and-docker-3|Production Config and Docker 3]], and the code on GitHub.

After this lesson you will be able to:

1. Write a GitHub Actions pipeline that type-checks, tests (with real Postgres and Redis), and checks the API docs and contracts on every pull request.
2. Protect `main` so nothing untested reaches it.
3. Build and publish Docker images, tagged so every version can be found again.

## What CI and CD are
<!-- bite: 10a61bd8-35ac-4e0a-bba2-2fd51b35eff6 -->

Mama Put now starts with one command. But deploying it would still mean remembering to run the tests, building by hand, and hoping. So how does every change get checked, and built, before anyone has to trust it? **Continuous deployment (CD) means every change that passes is automatically put on the real servers, the same careful way every time, with a quick way back if it goes wrong.** Together they turn "deploying" from a nervous evening of typed commands into something that happens several times a day without anyone holding their breath.

This is part 1 of 3, on CI: the checks every change must pass, and the images built from what passes. Part 2 puts those images on a server. Part 3 covers database changes, rolling back, and keeping it all up to date.

## Where we stopped
<!-- bite: 4f7bdfa3-8639-4b48-8511-1b1ac57dc212 -->

Deploying Mama Put today would mean: run the tests on your laptop (if you remember), build images, copy them to the server somehow, SSH in, run the migration, restart the containers, and hope. Every step is a chance to forget something, and when it breaks at 9 p.m., nobody remembers exactly what was done.

And look at the promises earlier lessons left for this one:

1. Your First Express App: Node runs TypeScript **without checking the types**, so something must.
2. API Docs with OpenAPI 2: "CI fails if the committed `openapi/v2.json` doesn't match the code."
3. Security 2: "a bot opens a pull request when an update is available."
4. gRPC 2: `.proto` changes checked for breaking changes.
5. Splitting Out a Microservice 1: both services' tests on every change, the payoff of the monorepo.

## Think of it like this
<!-- bite: 454d4fbb-1cea-4cb9-ac05-077fd576641c -->

Before any new dish goes on Mama's menu, her sister tastes it. Every time, even if Mama has made it a hundred times. If it's too salty, it doesn't go on the menu, however sure Mama was.

When it passes, the new dish goes on the board. But Mama keeps yesterday's recipe card. If customers hate the new jollof, she can cook yesterday's tomorrow, without having to remember it.

The sister tasting is CI. Putting it on the board is deployment. Yesterday's recipe card is a rollback.

**Where the picture stops working.** Going back to yesterday's jollof is easy because nothing about the kitchen changed. In software, if the new version changed the *database*, going back to old code may not fit the new tables. So database changes need their own careful steps, which is half of this lesson.

## Terms used in CI and deployment
<!-- bite: 55b077b0-b44f-4548-9579-fe1612831dab -->

1. **Pipeline** (or **workflow**): This is the list of automatic steps that run on every change.
2. **Job** and **step**: A job is a group of steps that run on one machine; jobs can run in parallel or wait for each other.
3. **Runner**: This is the machine that runs a job. GitHub provides them.
4. **Artifact**: This is something a pipeline produces and keeps, like a Docker image.
5. **Container registry**: This is a store for Docker images, like GitHub Container Registry (`ghcr.io`).
6. **Image tag**: This is a name for one version of an image. We tag with the git commit id, so every image points to exactly one version of the code.

## Step 1: the CI pipeline
<!-- bite: 1895b3d5-8c6b-420f-80a8-c51d240edcfe -->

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
      NODE_ENV: test

    steps:
      - uses: actions/checkout@v5

      - uses: actions/setup-node@v5
        with:
          node-version: 24
          cache: npm

      - run: npm ci

      - name: Type-check both services
        run: |
          npx tsc --noEmit -p api
          npx tsc --noEmit -p notifications

      - name: Fast tests
        run: |
          npm test -w api
          npm test -w notifications

      - name: Integration tests
        env:
          DATABASE_URL: postgres://postgres:ci@localhost:5432/mama_put_test
          QUEUE_REDIS_URL: redis://localhost:6379/1
          CACHE_REDIS_URL: redis://localhost:6380
        run: |
          psql postgres://postgres:ci@localhost:5432/postgres -c "CREATE DATABASE mama_put_test"
          npm run test:integration -w api

      - name: OpenAPI docs match the code
        run: |
          npm run openapi -w api
          git diff --exit-code -- api/openapi

      - name: Known vulnerabilities
        run: npm audit --omit=dev --audit-level=high
```

## Seeing the pipeline
<!-- bite: 841a7127-5799-4efd-9587-5d1be129d265 -->

The three jobs in `ci.yml`, what starts each one, and what each may do.

![Every pull request and every push to main runs the check job, with read-only permission: type-check, fast tests, integration tests on real Postgres and Redis, the OpenAPI check and npm audit; only on main, and only if check passed, the images job builds api and notifications in parallel and pushes them tagged with the commit id, with permission to write packages; then the deploy job, in the production environment, from part 2](../../../images/ex-ci-pipeline.svg)

## Step 1: what each part is for
<!-- bite: 65c7a56e-5206-45c2-aafb-e78b4b3ea622 -->

Every line of that workflow is there for a reason.

1. **`on: pull_request` and `push` to `main`**: every pull request is checked before it's merged, and `main` is checked again after.
2. **`permissions: contents: read`**: this workflow may only *read* the repository. Give every workflow the least it needs; a compromised step can then do little.
3. **`concurrency` with `cancel-in-progress`**: push twice to a branch quickly, and the first run is cancelled. No point testing code that's already been replaced.
4. **`services`**: GitHub starts Postgres and both Redis servers as containers next to the job, on `localhost`, exactly as Testing 2's integration tests expect. The same tests, the same real databases, on every change.
5. **`npm ci`** installs exactly what's in the lockfile, so CI tests the same versions production will run.
6. **Type-checking.** Node runs our `.ts` files by *removing* the types, without checking them (Your First Express App). A wrong type would sail through to production and fail at runtime. `tsc --noEmit` checks every file and writes nothing. This step is the reason running TypeScript directly is safe.
7. **Both services' tests.** A change to `contracts/events.ts` runs the API's tests *and* notifications' tests, so a change that breaks the other side fails here, not in production. That's the monorepo paying off.
8. **The OpenAPI check**, API Docs with OpenAPI 2's promise. The docs are generated from the code; if someone changed a schema and didn't regenerate and commit `openapi/*.json`, `git diff --exit-code` finds a difference and fails. Reviewers always see the real API change in the pull request.
9. **`npm audit`** fails on known high-severity holes in production dependencies.

## Step 1: more checks, and protecting main
<!-- bite: 7ed8e924-77da-4b7f-8f46-1656ea3e5d5f -->

The workflow is a start. Two checks to add later, and one setting to add now.

Two more checks worth adding as the project grows:

1. **Breaking `.proto` changes** (gRPC 2): `buf breaking` compares the `.proto` files against `main` and fails on removed fields, changed numbers or types. The `bufbuild/buf-action` GitHub Action runs it.
2. **A lint step** (ESLint), so style arguments happen once, in a config file, not in every review.

**Protect `main`.** In the repository's settings, add a rule: pull requests into `main` need this workflow to pass. Now nothing untested can reach `main`, whoever is in a hurry.

## Step 2: building and publishing images
<!-- bite: 158b097c-7cf7-438a-a2f4-6d538cf76289 -->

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
        service: [api, notifications]
    steps:
      - uses: actions/checkout@v5
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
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
3. **`matrix`**: the same steps run twice, once per service, in parallel.
4. **The tag is the commit id** (`github.sha`). Every image says exactly which code it holds. Never deploy `latest`: "latest" changes under you, and you can't roll back to "the previous latest".
5. **`cache-from` and `cache-to`**: Docker's layer cache is kept between runs, so Production Config and Docker 2's careful ordering (dependencies before code) pays off in CI too.
6. **`GITHUB_TOKEN`** is created by GitHub for each run, valid only for that run. No long-lived password to store or leak.

## Seeing images tagged by commit
<!-- bite: 0926b689-929a-4bf3-9853-8bc2a4fb99d7 -->

Why every image is tagged with its commit id, and never deployed as `latest`.

![Three merges to main, commits a1f, b2c and c3d, each produce an image tagged with their commit id, and all three stay in the registry; going back from c3d means deploying b2c, which still exists; latest pointed at a1f, then b2c, then c3d, so "the previous latest" is gone](../../../images/ex-image-tags.svg)

## The TypeScript in this lesson
<!-- bite: b32c3f8b-a926-4248-8f5e-22ef209fb2bc -->

No new TypeScript this time, and that's worth saying out loud: the type-checking step is how TypeScript stays useful when Node runs it without checking.

1. **`tsc --noEmit -p api`**: runs the TypeScript compiler with `api/tsconfig.json`, checking every file and writing nothing. It's the only place types are actually checked, so it must be in CI and must pass.
2. **Why it catches what tests miss**: a test only checks the paths it runs. `tsc` checks every line, including the error branch nobody tested. Errors and Structured Responses 2's `Record<ErrorKind, number>`, Authorization 1's policy table and gRPC 2's gRPC status map all rely on `tsc` refusing to pass when a kind or action is missing.
3. **Your editor runs the same checks** as you type, using the same `tsconfig.json`. CI is the version nobody can skip.

## Your project so far
<!-- bite: c6427e21-6e81-41d0-8696-e2f2bab6c3a3 -->

```text
mama-put/
└── .github/
    └── workflows/
        └── ci.yml                       ← NEW: check (types, tests on real Postgres/Redis, OpenAPI, audit)
                                           → images (both services, tagged by commit)
```

Only the new files are shown.

## Common mistakes
<!-- bite: e814e2c3-2d7a-4d6a-9a41-d25ad15190ae -->

1. **No type-check in CI.** Node runs wrongly typed code happily, until it fails in production.
2. **Tests against fakes only in CI.** The races and SQL bugs only show on real Postgres. Run the integration tests too.
3. **Deploying `latest`.** You can't tell what's running, or go back to what was.

## Check your understanding
<!-- bite: 9600406b-cb56-4863-a905-bb894d0f9427 -->

Try each one before you open the answer.

1. <!-- q: open id="c81bd310" -->
   Why does CI need `tsc --noEmit` when the tests already pass?

   <details><summary>Answer</summary>

   Node removes types without checking them, and tests only check the paths they run. `tsc` checks every line, so type errors in untested branches, or a missing case in a `Record<ErrorKind, ...>` map, fail CI instead of failing in production.

   </details>

2. <!-- q: open id="49e2b8c2" -->
   What does `git diff --exit-code -- api/openapi` catch?

   <details><summary>Answer</summary>

   The API docs being out of date. The step regenerates `openapi/*.json` from the code; if the committed files differ, someone changed the API without updating its docs, and the pull request fails until they do.

   </details>

3. <!-- q: open id="693ef8cd" -->
   Why are images tagged with the commit id instead of `latest`?

   <details><summary>Answer</summary>

   So every image points to exactly one version of the code, you always know what's running, and "go back to the previous version" means "deploy the previous tag", which still exists. `latest` changes meaning every build.

   </details>

4. <!-- q: mcq id="0ca0185f" -->
   What does `needs: check` on the `images` job do?

   - [x] Images are only built from code that passed every check
   - [ ] It runs the checks again inside the image
   - [ ] It lets both jobs run at the same time
   - [ ] It gives the job permission to push images

   <details><summary>Answer</summary>

   The images job waits for the check job and runs only if it passed, so images are only ever built from code that passed every check.

   </details>

5. <!-- q: mcq id="8f6809a6" -->
   Why does the check job have only `permissions: contents: read`?

   - [x] So a compromised step can do very little
   - [ ] Because GitHub charges for write access
   - [ ] So the tests run faster
   - [ ] Because pull requests can't write

   <details><summary>Answer</summary>

   Least privilege: it only needs to read the code. If a step in it were ever compromised, it could do very little. Only the images job gets `packages: write`.

   </details>

6. <!-- q: gap id="94a8c0a9" answers="first|older|earlier|previous" -->
   With `concurrency` and `cancel-in-progress: true`, pushing to a branch twice quickly cancels the ___ run.

   <details><summary>Answer</summary>

   The first (older) one: there's no point testing code that's already been replaced.

   </details>

## Practice
<!-- bite: f7fbcc9a-0d2a-4d65-bdbf-d97f32b513fe -->

1. Push the repository to GitHub, add `ci.yml`, and open a pull request that breaks a type on purpose. Watch it fail. Then one that changes a schema without regenerating the docs. Watch that fail too.
2. Protect `main` so pull requests need CI to pass.
3. Add the `images` job and check both images appear in your GitHub packages, tagged with the commit.

**Done when** every pull request is type-checked and tested against real Postgres and Redis before it can be merged, and every merge to `main` produces two images tagged with its commit.

## Before moving on
<!-- bite: c81f983f-4b49-456d-b237-5a5c638989ca -->

Every change to Mama Put is now type-checked and tested against real Postgres and Redis before it can reach `main`, and every merge produces two images tagged with its commit.

But the images just sit in the registry. Before anything can put them on a server, the server needs a name customers can type, a certificate their phones trust, and email records so receipts don't land in spam.

**Next:** [[backend/frameworks/express/08-production/093-dns-and-tls|DNS and TLS: A Name and a Padlock]]. DNS records for the API and for email, moving servers safely, and a certificate that renews itself.

## Related
<!-- bite: 62494c5a-0304-4764-a5da-c0a6d90c3119 -->

- [[devops/05-ci-cd/index|CI/CD]]: pipelines in much more depth
- [[backend/frameworks/express/03-designing-the-api-properly/024-api-docs-2|API Docs 2]]: the generated docs this pipeline keeps honest
- [[backend/frameworks/express/08-production/091-read-replicas-and-partitioning-2|Previous: Read Replicas and Partitioning 2]]

## About this lesson
<!-- bite: 72a43c3d-b59b-43f9-b7a5-524559d611da -->

**Level:** Advanced. Lesson 92, part 1 of 3 on CI and deployment, in [[backend/frameworks/express/index|Express]]. Covers a GitHub Actions pipeline with least permissions and cancelled duplicate runs, real Postgres and Redis service containers for integration tests, type-checking with `tsc --noEmit` because Node strips types without checking them, testing both services on every change, checking generated OpenAPI docs and known vulnerabilities, protecting `main`, and building and pushing both images to GitHub Container Registry tagged by commit with layer caching. Split from the single "CI and Deployment" lesson on 2026-12-10.
