---
id: c149bf6a-6b3d-4a33-99bc-796752c0b7d0
---

# CI and Deployment 1: A Pipeline That Checks Every Change

**Continuous integration (CI) means every change is checked automatically — formatted, vetted, tested, scanned — the moment it's pushed, so a broken change is caught before it reaches anyone.**

## Before you start
<!-- bite: 23119188-652f-4cc3-918a-5cc6a1b3408f -->

You should have:

1. The whole system in Compose from [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]], running on your laptop, with the code in a GitHub repository.
2. The tests CI will run: [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]]' unit and integration tests, and the tools already pinned in `go.mod` — `govulncheck` from [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]], `buf` from [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]].

This part needs no server yet (CI and Deployment 2 prepares one), but knowing one is coming helps: any Linux machine reachable over SSH with a public IP, and a domain whose DNS you can change (DNS and TLS, the next lesson, teaches the records).

After this lesson you will be able to:

1. Write a GitHub Actions pipeline that checks formatting, generated code, vet, staticcheck, vulnerabilities, protobuf contracts, and unit and integration tests on every pull request.
2. Protect `main` so a red pipeline cannot be merged.
3. Build every program's image — api, worker, notifications, gateway, migrate — and publish it to GitHub's container registry, tagged with the commit.

## What CI is
<!-- bite: 4a015963-569c-4d0c-8622-6b44712863e1 -->

Getting a change live today means: run the tests (if you remember), build the images on your laptop, copy them to the server somehow, SSH in, run the migrations by hand (if you remember), restart everything, and hope. What would it take for the careful way to be the only way — written down once, checked by a machine every time, with a quick way back if it goes wrong? **Continuous deployment means that once a change passes, it's packaged and put live automatically, the same careful way every time, with a quick way back if it goes wrong.** Together they turn "deploying" from a nervous evening into something that happens several times a day without anyone holding their breath.

This is part 1 of 3. [[backend/frameworks/net-http/08-production/094-dns-and-tls|DNS and TLS]] comes between parts 1 and 2. [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]] prepares the server and deploys from CI; [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]] covers safe schema changes, rollbacks and upkeep.

## What to install
<!-- bite: c3c399f5-239c-4456-a7e6-2bde9d8f6975 -->

One more Go tool, for deeper checks than `go vet`:

```bash
go get -tool honnef.co/go/tools/cmd/staticcheck@latest
```

**staticcheck** finds bugs and dead code that `go vet` doesn't look for: values computed and never used, deprecated functions still called, conditions that are always true. It's the most widely used extra Go checker. It joins [[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]' `govulncheck` and [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' `buf` in `go.mod`'s `tool` list, so CI runs exactly the versions you do.

On the server ([[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]], step 3) you'll install Docker Engine from Docker's own instructions for your Linux distribution, which includes the Compose plugin. Nothing else.

## Where we stopped
<!-- bite: d0eadd4d-7e10-422d-9105-3796f7c62954 -->

Today, getting a change live looks like this: run the tests (if you remember), build the images on your laptop, copy them to the server somehow, SSH in, run the migrations by hand (if you remember), restart everything, and hope. If the new version is broken, try to remember what the last version was.

Every one of those steps is a chance to make a mistake, and the steps you forget are the ones that hurt. A laptop with an uncommitted change builds an image nobody can rebuild. A migration run after the new code starts breaks the new code. A restart of both API copies at once drops every order placed in those seconds.

The fix isn't being more careful. It's making the careful way the only way: written down once, run by a machine, every time.

## Think of it like this
<!-- bite: 47fe7883-3191-4307-8651-4ced4150849b -->

Mama Put's food now comes from a central kitchen and goes out to three stalls. Before any new recipe reaches a stall, the head cook tastes it, checks the salt, checks the price on the card matches the price in the book. Every time, the same checks, whoever made the recipe. That's CI.

When a recipe passes, the van takes it to each stall. The driver doesn't empty the old pot until the new one is hot and ready, so there's always something to serve. That's deploying without downtime.

And if customers say the new stew is too salty, the old recipe is still in the book, and tomorrow's van brings it back. That's rolling back.

**Where the picture stops working.** A recipe can be un-made; a database change often can't. If the new recipe needed a new kind of pot, and the stall threw the old pots away, the old recipe can't come back. Step 5 is about never throwing the old pots away too soon.

## Terms used in this lesson
<!-- bite: 01c7c100-2cf2-4910-aece-497760c9ef20 -->

1. **Pipeline**: This is the list of automatic steps that run on every push: checks, tests, builds, deploy.
2. **Workflow**: This is GitHub Actions' word for a pipeline, written as a YAML file in `.github/workflows/`.
3. **Job**: This is one part of a workflow that runs on its own fresh machine (a **runner**). Jobs can wait for other jobs with `needs`.
4. **Container registry**: This is a place to store and download images, like GitHub's `ghcr.io`.
5. **Artifact**: This is something a pipeline produces and keeps: here, the images.
6. **Environment**: This is GitHub's name for a deploy target, like `production`, which can have its own secrets and require a person's approval. CI and Deployment 2 uses it.

## Step 1: the CI pipeline
<!-- bite: 6dd85fea-de5b-40e4-aa7f-e5b5f299b655 -->

![The pipeline: every pull request is formatted, vetted, static-checked, scanned and tested, with real Postgres, Redis and NATS beside it; a push to main that passes both then publishes five images tagged by commit; the deploy job (a person approves, in production) tells the server which commit to run](../../../images/nh-ci-pipeline.svg)

`.github/workflows/ci.yml`, the checks part:

```yaml
name: ci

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
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0 # buf breaking compares with main
      - uses: actions/setup-go@v7
        with:
          go-version-file: go.mod

      - name: Formatted
        run: test -z "$(gofmt -l .)" || (gofmt -l . && exit 1)
      - name: Generated code is up to date
        run: make generate && git diff --exit-code
      - name: Vet
        run: go vet ./...
      - name: Staticcheck
        run: go tool staticcheck ./...
      - name: Known vulnerabilities
        run: go tool govulncheck ./...
      - name: Protobuf lint and breaking changes
        run: |
          go tool buf lint
          go tool buf breaking --against '.git#branch=origin/main'
      - name: Unit tests
        run: make test
```

From the top:

1. **`on: pull_request` and `push` to `main`**: run on every pull request, and on every change that lands on `main`.
2. **`permissions: contents: read`**: by default, a workflow's token can do a lot to your repository. This one can only read it. Jobs that need more ask for more, by name (step 2).
3. **`concurrency` with `cancel-in-progress`**: push twice in a minute, and the first run is cancelled. Nobody needs the result of a commit that's already been replaced.
4. **`actions/setup-go` with `go-version-file: go.mod`**: CI uses the Go version written in `go.mod`, the same as your laptop. It also caches downloaded modules and build results between runs, so a run takes a minute or two, not ten.

And the checks, each one a promise made in an earlier lesson:

1. **Formatted**: `gofmt -l` lists files that aren't formatted. Go has one format, and CI keeps it that way ([[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]).
2. **Generated code is up to date**: [[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs 1]]' OpenAPI types, [[backend/frameworks/net-http/06-other-ways-to-talk/053-graphql-1|GraphQL 1]]' resolvers, [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' protobuf (with `buf`). `make generate` writes them all again; if `git diff` then finds a change, someone edited a spec or schema and forgot to regenerate, or edited generated code by hand.
3. **`go vet`**: the checks the Go team ships, including [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' "you forgot `cancel()`".
4. **staticcheck**: deeper checks (above).
5. **govulncheck** ([[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]): known vulnerabilities, and only ones in code we actually call, so it rarely cries wolf.
6. **buf lint and buf breaking** ([[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]): the `.proto` files follow the rules, and nothing in them would break a service built from `main`'s version. `fetch-depth: 0` downloads the whole history, so `origin/main` exists to compare with.
7. **`make test`** ([[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]]): `go test -race -shuffle=on ./...`. This includes [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]' import boundary test, [[backend/frameworks/net-http/04-who-can-do-what/029-authorization-1|Authorization 1]]' every-action-has-a-rule test and [[backend/frameworks/net-http/07-more-than-one-service/070-calling-services-safely-3|Calling Other Services Safely 3]]' completeness test, so the architecture is checked on every push along with the behaviour.

### Integration tests, with real dependencies

```yaml
  integration:
    runs-on: ubuntu-24.04
    services:
      postgres:
        image: postgres:16-alpine
        env:
          POSTGRES_PASSWORD: test
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres" --health-interval 2s --health-retries 20
      redis:
        image: redis:7-alpine
        ports: ["6379:6379"]
    env:
      TEST_DATABASE_URL: postgres://postgres:test@localhost:5432/mamaput_test?sslmode=disable
      TEST_REDIS_URL: redis://localhost:6379/0
      NATS_URL: nats://localhost:4222
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-go@v7
        with:
          go-version-file: go.mod
      - name: Start NATS with JetStream
        run: docker run -d --name nats -p 4222:4222 nats:2-alpine -js
      - name: Create the test database
        run: PGPASSWORD=test psql -h localhost -U postgres -c 'CREATE DATABASE mamaput_test'
      - name: Integration tests
        run: make test-integration
```

1. **`services`** start containers beside the job, and the `options` health check makes the job wait until Postgres is ready. [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]]' `dbtest` finds them through `TEST_DATABASE_URL` (and its "name must end in `_test`" guard is satisfied).
2. **NATS is started by hand**, with `docker run`, because a GitHub `services` container can't be given command-line arguments, and NATS needs `-js` to switch JetStream on. A small wrinkle, and the kind of thing you only learn by trying.
3. **`check` and `integration` run at the same time**, on separate machines. The pipeline takes as long as the slower one, not both added together.

This workflow passes **actionlint**, a checker for GitHub Actions files (`go run github.com/rhysd/actionlint/cmd/actionlint@latest`). It catches typos in `${{ }}` expressions and mistakes in `run:` scripts before you push and wait.

Finally, in the repository's settings on GitHub, make `main` a **protected branch** that needs `check` and `integration` to pass before a pull request can be merged. Now a red pipeline can't reach `main` at all.

## Step 2: building and publishing images
<!-- bite: f707d131-7d27-4694-adfd-6e19d81db06f -->

Once a push to `main` passes, build each program's image and publish it:

```yaml
  publish:
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    needs: [check, integration]
    runs-on: ubuntu-24.04
    permissions:
      contents: read
      packages: write
    strategy:
      matrix:
        cmd: [api, worker, notifications, gateway, migrate]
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
          push: true
          build-args: |
            CMD=${{ matrix.cmd }}
            VERSION=${{ github.sha }}
          tags: ghcr.io/${{ github.repository_owner }}/mamaput-${{ matrix.cmd }}:${{ github.sha }}
          cache-from: type=gha,scope=${{ matrix.cmd }}
          cache-to: type=gha,mode=max,scope=${{ matrix.cmd }}
```

1. **`if` and `needs`**: only for pushes to `main`, and only after both test jobs passed. Pull requests are tested but never published.
2. **`permissions: packages: write`**: this job alone may publish packages. If a bad dependency ever ran code in the `check` job, it couldn't push a poisoned image.
3. **`matrix`**: the same steps five times, once for each program, in parallel. `${{ matrix.cmd }}` becomes `api`, `worker`, `notifications`, `gateway`, `migrate`: [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]' `Dockerfile` builds whichever it's told, with `CMD=gateway` for the gateway [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] added.
4. **`GITHUB_TOKEN`** is made by GitHub for each run and expires when it ends. No password of yours is stored anywhere.
5. **The tag is the commit**, `ghcr.io/you/mamaput-api:3f9c2a1...`. Never `latest`. A commit tag says exactly what code is in the image, it never changes, and every version you've ever published stays available, which is what makes rollback ([[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]]) possible.
6. **`VERSION=${{ github.sha }}`** goes into [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]' `-ldflags`, so the program itself knows its commit, and every log line and trace says it ([[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]]).
7. **`cache-from` and `cache-to: type=gha`** keep Docker's build cache in GitHub's cache between runs, one per program, so Production Config and Docker 2's "download modules once" layer is reused.

## The Go in this lesson
<!-- bite: 211adfb1-8260-408a-a3ae-8c9538851b5d -->

The pipeline is YAML and shell; the Go it runs is the toolchain, pinned in `go.mod`:

1. **`go-version-file: go.mod`**: CI uses the exact Go version the module says, the same as everyone's laptop.
2. **`gofmt -l .`**: lists files that aren't formatted; an empty list means all is well.
3. **`go vet ./...`**, **`go tool staticcheck ./...`**, **`go tool govulncheck ./...`**, **`go tool buf ...`**: the checkers, run at the versions `go.mod` pins, installing nothing.
4. **`make generate && git diff --exit-code`**: regenerated code must match what is committed, or the build fails.
5. **`-ldflags "-X main.version=$SHA"`** (in the Dockerfile, from Production Config and Docker 2): the commit baked into every published image.

## Your project so far
<!-- bite: 57d342d3-1fde-4ac0-bb9a-19b1817aa56a -->

```text
mama-put/
├── .github/workflows/
│   └── ci.yml                 ← NEW: check + integration on every pull request; publish five images on push to main
├── go.mod                     ← tool honnef.co/go/tools/cmd/staticcheck (go get -tool)
└── Makefile                   ← generate, test, test-integration (from Testing 1)
```

Plus, in the repository's settings on GitHub (not in git): `main` protected, requiring `check` and `integration` to pass before a merge.

## Common mistakes
<!-- bite: 187612ee-be1a-42a5-8e6f-67c28a5dfc6c -->

1. **Tests that only run on your laptop.** If CI doesn't run them, they'll stop being run. Everything in the pipeline, and a protected `main`.
2. **Forgetting the generated-code check.** The spec says one thing, the code another. `make generate && git diff --exit-code`.
3. **Images tagged `latest`.** Nobody knows what's running, and there's nothing to roll back to. Tag with the commit.
4. **Building images on a laptop.** Unrepeatable, and whatever was uncommitted goes live. Build in CI, from the commit.

## Check your understanding
<!-- bite: b80a6a8f-e76a-4155-88cc-8d29f3f6820f -->

Try each one before you open the answer.

1. <!-- q: open id="3a2649ac" -->
   Name four checks in the `check` job, and for each, the earlier lesson whose promise it keeps.

   <details><summary>Answer</summary>

   Any four of: `gofmt` ([[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]' one format); generated code up to date ([[backend/frameworks/net-http/03-designing-the-api-properly/024-api-docs-1|API Docs 1]], [[backend/frameworks/net-http/06-other-ways-to-talk/053-graphql-1|GraphQL 1]] and [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' generators); `go vet` (gRPC 1's `cancel` and others); `govulncheck` ([[backend/frameworks/net-http/04-who-can-do-what/032-security-2|Security 2]]); `buf lint` and `buf breaking` (gRPC 1's contract rules); `make test`, which includes [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]' boundary test and the `TestEveryActionHasARule`-style completeness tests, all with the race detector ([[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]]).

   </details>

2. <!-- q: open id="027cd1cf" -->
   Why is NATS started with `docker run` in the integration job, when Postgres and Redis are `services`?

   <details><summary>Answer</summary>

   GitHub's `services` containers can't be given command-line arguments, and NATS needs `-js` to turn on JetStream, which [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' code depends on. `docker run` in a step can pass the flag.

   </details>

3. <!-- q: mcq id="9aa13aa4" -->
   Why are images tagged with the commit and not `latest`?

   - [ ] `latest` is not allowed by the registry
   - [x] A commit tag says exactly which code is in the image, never changes, and leaves every published version available to deploy or roll back to
   - [ ] To make the build cache work
   - [ ] Because `latest` would be overwritten by the matrix

   <details><summary>Answer</summary>

   A commit tag is immutable and names the code. Deploys become repeatable, logs and traces (which carry `main.version`, the same commit) trace back to code, and rollback in [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]] is deploying an older tag that is still in the registry.

   </details>

4. <!-- q: open id="240962a3" -->
   Why does the `publish` job alone get `packages: write`, when the workflow's top-level permission is only `contents: read`?

   <details><summary>Answer</summary>

   Least permission per job. The `check` and `integration` jobs run code from the change being tested; if a bad dependency ever ran something there, it should not be able to push a poisoned image. Only `publish`, which runs after both pass and on pushes to `main` only, may write packages — with the run's own expiring `GITHUB_TOKEN`.

   </details>

5. <!-- q: mcq id="063daf36" -->
   A pull request's pipeline is green, but a required check is missing from the branch protection rule. What can still happen?

   - [ ] Nothing: green means protected
   - [x] The pull request can be merged with the check absent or failing, because GitHub only enforces the checks you name
   - [ ] GitHub merges it automatically
   - [ ] The authors must ask CI to re-run

   <details><summary>Answer</summary>

   Protection is a list you maintain: name `check` and `integration` as required status checks on `main`, or a red (or never-run) check does not block the merge button.

   </details>

## Practice
<!-- bite: 59ede471-43f5-45bc-a93a-8655eac96b9d -->

1. Add `ci.yml` to your repository, open a pull request with a badly formatted file, and watch `check` fail. Then protect `main` so it can't be merged without `check` and `integration`.
2. Run `actionlint` on the workflow before pushing it, and fix anything it finds.
3. Push to `main` and confirm five images appear in the registry, each tagged with the commit and carrying that version in its logs.

**Done when** a pull request can't be merged unless every check passes; a push to `main` publishes all five images tagged with its commit; and a deliberately unformatted file fails `check` in under a minute.

## Before moving on
<!-- bite: 2852390c-0cfa-4bcf-a571-e67ac2e3c028 -->

Every change now gets the same careful checks, on a fresh machine, before it can reach `main` — and what reaches `main` is packaged, tagged by commit, and kept. What remains is the door in: a name phones can type, records that send them to the right server, and a padlock they trust.

**Next:** [[backend/frameworks/net-http/08-production/094-dns-and-tls|DNS and TLS: A Name and a Padlock]]. Records for the API and for email, moving servers safely, and a certificate that renews itself.

## Related
<!-- bite: 3902451f-bfaf-4237-b697-a6c890276bd0 -->

- [[backend/frameworks/net-http/08-production/092-read-replicas-and-partitioning-2|Previous: Read Replicas and Partitioning 2]]
- [[backend/frameworks/net-http/08-production/094-dns-and-tls|Next: DNS and TLS]]
- [[backend/frameworks/express/08-production/092-ci-and-deployment-1|The same lesson in Express]] — the same pipeline for a Node monorepo
- [[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]] — the tests the pipeline runs

## About this lesson
<!-- bite: 3a23b198-3c6e-45e1-b58a-28d21dfaf411 -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged except the publish matrix gains `gateway` (its image did not exist when this part was split); not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 93, part 1 of 3 on CI and deployment, in [[backend/frameworks/net-http/index|net/http]]. Covers a GitHub Actions workflow with formatting, generated-code, vet, staticcheck, govulncheck and buf checks, unit and integration tests with service containers and a hand-started NATS, actionlint, protected branches, publishing five images per program with a matrix, commit tags and build caches, and least-privilege job permissions.
- **History:** part 1 of the old lesson *CI and Deployment*, split on 2026-12-10; brought to the standard on 2026-12-12. Parts 2 and 3: [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]] and [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]].
