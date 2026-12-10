---
id: c149bf6a-6b3d-4a33-99bc-796752c0b7d0
---

# CI and Deployment 1: A Pipeline That Checks Every Change

**Continuous integration (CI) means every change is checked automatically (formatted, vetted, tested, scanned) the moment it's pushed, so a broken change is caught before it reaches anyone. Continuous deployment means that once a change passes, it's packaged and put live automatically, the same careful way every time, with a quick way back if it goes wrong.** Together they turn "deploying" from a nervous evening into something that happens several times a day without anyone holding their breath.

## Before you start
<!-- bite: f30359d4-2564-4c51-9b2f-bb5e44d5d846 -->

You should have finished [[backend/frameworks/net-http/08-production/084-production-config-and-docker-1|lesson 28]], with the whole system running under Docker Compose on your laptop, and the code in a GitHub repository. This lesson needs a **server** to deploy to: any Linux machine you can reach over SSH with a public IP address, like a small virtual private server from any hosting company (1–2 GB of memory is enough for Mama Put), and a domain name whose DNS you can change.

After this lesson you will be able to:

1. Write a GitHub Actions pipeline that checks formatting, generated code, vet, staticcheck, vulnerabilities, protobuf contracts, and unit and integration tests.
2. Build every program's image and publish it to GitHub's container registry, tagged with the commit.
3. Prepare a server safely: a deploy user, SSH keys only, a firewall, Docker, secrets and backups.
4. Deploy from CI over SSH with a key that can do one thing, replacing the API without a moment where none is running.
5. Change the database schema without breaking the running version, and roll back to the last good version in one command.
6. Keep dependencies fresh, and keep the pipeline itself from becoming the weak point.

## What to install
<!-- bite: c3c399f5-239c-4456-a7e6-2bde9d8f6975 -->

One more Go tool, for deeper checks than `go vet`:

```bash
go get -tool honnef.co/go/tools/cmd/staticcheck@latest
```

**staticcheck** finds bugs and dead code that `go vet` doesn't look for: values computed and never used, deprecated functions still called, conditions that are always true. It's the most widely used extra Go checker. It joins lesson 14's `govulncheck` and lesson 22's `buf` in `go.mod`'s `tool` list, so CI runs exactly the versions you do.

On the server (step 3) you'll install Docker Engine from Docker's own instructions for your Linux distribution, which includes the Compose plugin. Nothing else.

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
<!-- bite: ae268207-30e0-45df-9814-81969e4956f4 -->

1. **Pipeline**: This is the list of automatic steps that run on every push: checks, tests, builds, deploy.
2. **Workflow**: This is GitHub Actions' word for a pipeline, written as a YAML file in `.github/workflows/`.
3. **Job**: This is one part of a workflow that runs on its own fresh machine (a **runner**). Jobs can wait for other jobs with `needs`.
4. **Container registry**: This is a place to store and download images, like GitHub's `ghcr.io`.
5. **Artifact**: This is something a pipeline produces and keeps: here, the images.
6. **Zero-downtime deploy**: This means replacing a running version with a new one without any moment where nobody is answering.
7. **Rolling update**: This is replacing copies of a service a few at a time, so some are always running.
8. **Rollback**: This is putting the previous version back when the new one is bad.
9. **Expand and contract**: This is changing a database schema in two separate steps (add the new thing; later, remove the old thing), so both the old and the new version of the code work in between.
10. **Environment**: This is GitHub's name for a deploy target, like `production`, which can have its own secrets and require a person's approval.

## Step 1: the CI pipeline
<!-- bite: 6dd85fea-de5b-40e4-aa7f-e5b5f299b655 -->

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
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0 # buf breaking compares with main
      - uses: actions/setup-go@v5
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

1. **Formatted**: `gofmt -l` lists files that aren't formatted. Go has one format, and CI keeps it that way (lesson 1).
2. **Generated code is up to date**: lesson 11's OpenAPI types, lesson 21's GraphQL, lesson 22's protobuf. `make generate` writes them all again; if `git diff` then finds a change, someone edited a spec or schema and forgot to regenerate, or edited generated code by hand.
3. **`go vet`**: the checks the Go team ships, including lesson 22's "you forgot `cancel()`".
4. **staticcheck**: deeper checks (above).
5. **govulncheck** (lesson 14): known vulnerabilities, and only ones in code we actually call, so it rarely cries wolf.
6. **buf lint and buf breaking** (lesson 22): the `.proto` files follow the rules, and nothing in them would break a service built from `main`'s version. `fetch-depth: 0` downloads the whole history, so `origin/main` exists to compare with.
7. **`make test`** (lesson 16): `go test -race -shuffle=on ./...`. This includes lesson 25's import boundary test, lesson 13's every-action-has-a-rule test and lesson 26's every-method-has-a-rule test, so the architecture is checked on every push along with the behaviour.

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
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with:
          go-version-file: go.mod
      - name: Start NATS with JetStream
        run: docker run -d --name nats -p 4222:4222 nats:2-alpine -js
      - name: Create the test database
        run: PGPASSWORD=test psql -h localhost -U postgres -c 'CREATE DATABASE mamaput_test'
      - name: Integration tests
        run: make test-integration
```

1. **`services`** start containers beside the job, and the `options` health check makes the job wait until Postgres is ready. Lesson 16's `dbtest` finds them through `TEST_DATABASE_URL` (and its "name must end in `_test`" guard is satisfied).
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
        cmd: [api, worker, notifications, migrate]
    steps:
      - uses: actions/checkout@v4
      - uses: docker/setup-buildx-action@v3
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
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
3. **`matrix`**: the same steps four times, once for each program, in parallel. `${{ matrix.cmd }}` becomes `api`, `worker`, `notifications`, `migrate`: lesson 28's `Dockerfile` builds whichever it's told.
4. **`GITHUB_TOKEN`** is made by GitHub for each run and expires when it ends. No password of yours is stored anywhere.
5. **The tag is the commit**, `ghcr.io/you/mamaput-api:3f9c2a1...`. Never `latest`. A commit tag says exactly what code is in the image, it never changes, and every version you've ever published stays available, which is what makes rollback (step 6) possible.
6. **`VERSION=${{ github.sha }}`** goes into lesson 28's `-ldflags`, so the program itself knows its commit, and every log line and trace says it (lesson 27).
7. **`cache-from` and `cache-to: type=gha`** keep Docker's build cache in GitHub's cache between runs, one per program, so lesson 28's "download modules once" layer is reused.

**Next:** [[backend/frameworks/net-http/08-production/093-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]].

## About this lesson
<!-- bite: 0e9a9092-9eec-4d34-b3c7-db2fcae10892 -->

Part 1 of 3 of the old lesson *CI and Deployment*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/08-production/094-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]] until it is brought to the standard.
