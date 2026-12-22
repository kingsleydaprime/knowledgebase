---
id: 7b2aabb4-1bd6-43cf-a128-aaae809631a8
---

# Production Config and Docker 2: Least Power and the Dockerfile

**A Docker image is a program packed with everything it needs to run, so it runs the same on any machine, and Docker Compose starts a whole system of them, with their networks, storage and secrets, from one file.**

## Before you start
<!-- bite: 728559cf-a51a-4089-9119-78c2519ca909 -->

You should have finished [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]: every program reads its settings safely, answers health checks and stops on SIGTERM. You need Docker with Compose (`docker compose version`).

After this lesson you will be able to:

1. Build small, safe images for a Rust workspace, with dependencies cached in their own layer.
2. Build without a database, using sqlx's query cache.
3. Run the whole system with Compose: three programs, Postgres, two Redis servers, NATS, Jaeger, Prometheus and Caddy.
4. Keep the inside of the system unreachable from outside, and secrets out of the environment.

## What a Docker image is
<!-- bite: 52a59d53-4369-4316-8db5-c67d48c5e757 -->

To run Mama Put today you start Postgres, two Redis servers, NATS, Jaeger and Prometheus by hand, then three programs from two folders. How does each program get packed into a small image that runs the same on any machine?

This is part 2 of 3 on production config and Docker. [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Part 1]] made each program read its settings safely and stop politely. This part builds each program into a small, safe image — with the dependencies cached in their own layer, and no database needed to build. [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Part 3]] starts the whole system with Compose.

## Where we stopped
<!-- bite: 4443b8f4-0019-478f-9902-cdf930675230 -->

To run Mama Put today you start Postgres, two Redis servers, NATS, Jaeger and Prometheus by hand, then three programs from two folders, each with its own `.env`. It works on one laptop, after an afternoon. A server needs the same thing, every time, in one command.

## Think of it like this
<!-- bite: b2081c74-75d0-4f45-b206-1e802e117e25 -->

Think of shipping cooked food in sealed containers. The container is built once, labelled, and the same on every lorry: nobody re-cooks the stew at the destination because the pot at that end is different. Inside, only what the customer eats goes in — no pot, no gas bottle, no market woman's whole stall.

A Docker image is that container for a program: the binary, the certificates it needs, nothing else. And the recipe for making it (the Dockerfile) is written down, so the next lorry is packed the same way.

**Where the picture stops working.** Food containers are cheap to remake. A Rust build is minutes of compiling hundreds of crates — which is why step 2 cooks **only the dependencies** first and keeps that layer, so changing our stew rebuilds the stew, not the container factory.

## Terms used in this lesson
<!-- bite: c3ddb3f9-cd23-49f4-8a9d-5383c0b40e25 -->

1. **Image**: This is a packed program and everything it needs, built once from a `Dockerfile`.
2. **Container**: This is a running image, with its own files, network and process list.
3. **Layer**: This is one step of a Dockerfile, saved. If a step's inputs haven't changed, Docker reuses the saved layer instead of running it again.
4. **Multi-stage build**: This is a Dockerfile with several `FROM`s: early stages build, the last one copies only the finished program into a small image.
5. **Compose file**: This is `compose.yaml`: every container in a system, how they connect, and what they keep.

## Step 1: building without a database
<!-- bite: 4c068212-e39e-41de-a2fa-ae6242e178b9 -->

sqlx checks every query against a real database while compiling ([[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]). A Docker build has no database. The answer is sqlx's **query cache**: run once with the database, and sqlx saves what it learned about each query into `.sqlx/`; then `SQLX_OFFLINE=true` builds check against those files instead.

```bash
cargo sqlx prepare --workspace
```

writes the API's queries to `.sqlx/` (90 files). Notifications' queries weren't among them: its `sqlx.toml` points it at another database, and the installed `sqlx` command was built without config-file support. The macros themselves write the cache when `SQLX_OFFLINE_DIR` is set during a normal build against the live database:

```bash
SQLX_OFFLINE_DIR=$PWD/notifications/.sqlx cargo check -p notifications --all-targets
```

Then the whole workspace builds with no database at all (`SQLX_OFFLINE=true cargo check --workspace`, tried for real). Both `.sqlx` folders go into git. Change a query and forget to refresh them, and the offline build fails; CI and Deployment 1's pipeline checks it on every change.

## Step 2: the Dockerfile
<!-- bite: 3c08704d-2047-4df8-93a4-72f3edcb0e38 -->

```dockerfile
# syntax=docker/dockerfile:1
# One Dockerfile for all four programs: docker build --target api|worker|notifications|gateway .

# --- tools: Rust, and cargo-chef, which lets Docker keep the dependencies' build as its own layer
FROM rust:1.96-slim-bookworm AS chef
RUN cargo install cargo-chef --locked --version 0.1.73
WORKDIR /app
# Two compile jobs, as on the laptop: building in Docker shouldn't take the whole machine.
ENV CARGO_BUILD_JOBS=2

# --- a list of the dependencies, from Cargo.toml and Cargo.lock only
FROM chef AS planner
COPY . .
RUN cargo chef prepare --recipe-path recipe.json

# --- build the dependencies (slow, and cached until Cargo.lock changes), then our code (quick)
FROM chef AS builder
COPY --from=planner /app/recipe.json recipe.json
RUN cargo chef cook --release --workspace --recipe-path recipe.json
COPY . .
# No database while building: sqlx checks queries against the cache in .sqlx instead.
ENV SQLX_OFFLINE=true
RUN cargo build --release --workspace --bins

# --- the images that run: distroless has glibc and certificates, and no shell, no package manager,
# nothing an attacker could use. `nonroot` runs as user 65532, never as root.
FROM gcr.io/distroless/cc-debian12:nonroot AS api
COPY --from=builder /app/target/release/mama-put /usr/local/bin/mama-put
EXPOSE 8080 50051 9100
ENTRYPOINT ["/usr/local/bin/mama-put"]

FROM gcr.io/distroless/cc-debian12:nonroot AS worker
COPY --from=builder /app/target/release/worker /usr/local/bin/worker
ENTRYPOINT ["/usr/local/bin/worker"]

FROM gcr.io/distroless/cc-debian12:nonroot AS notifications
COPY --from=builder /app/target/release/notifications /usr/local/bin/notifications
ENTRYPOINT ["/usr/local/bin/notifications"]

FROM gcr.io/distroless/cc-debian12:nonroot AS gateway
COPY --from=builder /app/target/release/gateway /usr/local/bin/gateway
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/gateway"]
```

Read it top to bottom:

1. **`chef`**: Rust, plus **cargo-chef**, which splits "build the dependencies" from "build our code".
2. **`planner`**: `cargo chef prepare` reads `Cargo.toml` and `Cargo.lock` and writes `recipe.json`, a list of the dependencies. It's the same file as long as the dependencies don't change.
3. **`builder`**: `cargo chef cook` builds only the dependencies, from the recipe. That layer is slow (hundreds of crates, in release mode) and Docker keeps it until `Cargo.lock` changes. Then `COPY . .` and `cargo build` build our own code, quickly.
4. **Four final images, one per program**, chosen with `--target` (the gateway joined them in [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]]). Each is `gcr.io/distroless/cc-debian12:nonroot`: glibc, certificates, and nothing else. No shell, no package manager, nothing an attacker could use, which is why [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]] gave the API a `healthcheck` command of its own.
5. **`nonroot`** runs as user 65532. A program that's broken into isn't root in its container either.
6. **`CARGO_BUILD_JOBS=2`**: as on the laptop, so a build doesn't take the whole machine.

`.dockerignore` keeps what must never reach Docker out of the build:

```text
# Never sent to Docker: build output, secrets, local settings, uploaded files.
target/
keys/
.env
notifications/.env
uploads/
.git/
```

Without it, `COPY . .` would copy `target/` (gigabytes), and `keys/` and `.env` into an image anyone with the image could read.

Build one:

```bash
docker build --target api -t mama-put/api:dev .
```

If Docker answers `No output specified with docker-container driver`, your builder keeps results in its own cache: add `--load` so the image appears in `docker images`. (That's what happened on the laptop: the build itself succeeded, every stage, and the image needed `--load` to be usable.)

The first build is long: the dependencies compile from nothing, in release mode, with two jobs. After that, a change to our code rebuilds only the last steps.

![The Dockerfile in layers: the planner writes recipe.json from Cargo.toml and Cargo.lock alone, the builder cooks only the dependencies from that recipe and that layer is reused until Cargo.lock changes, then our code is copied in and built quickly, and each final distroless nonroot image copies in one binary, for the api, worker, notifications or gateway target](../../../images/ax-docker-cache.svg)

## The Rust in this lesson
<!-- bite: 90d81ef1-fff9-416d-91ec-42cc281650b5 -->

1. **`SQLX_OFFLINE=true`** and the `.sqlx` folders: query checks without a database.
2. **`SQLX_OFFLINE_DIR`**: where the query macros write what they learn, during a live build.
3. **Release builds**, `cargo build --release`: optimised, much slower to build, much faster to run.
4. **A workspace's binaries**, `--workspace --bins`: every program from every crate, in one build.
5. **`cargo-chef`'s recipe**: `recipe.json` is the dependency list alone, so Docker can key its cache layer on the lockfile instead of on our source.

## Your project so far
<!-- bite: c848cd8f-016c-4bb4-8c7b-281c2dd1ac66 -->

```text
mama-put/
├── Dockerfile                    ← NEW: cargo-chef, distroless nonroot; targets api, worker, notifications, gateway
├── .dockerignore                 ← NEW: target/, keys/, .env, uploads/, .git/ never sent to Docker
└── .sqlx/ · notifications/.sqlx/ ← NEW: the query caches, in git, refreshed with every query change
```

The Compose file that runs these images is [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|part 3]].

## Common mistakes
<!-- bite: 0cb8ad81-84fa-4323-9193-f80765e8bcaa -->

1. **No `.dockerignore`.** `target/` makes every build slow, and `keys/` and `.env` end up in the image.
2. **One `COPY . .` before building dependencies.** Every code change rebuilds every crate. Cook the dependencies first.
3. **A full OS image to run one program.** Distroless, as a non-root user.
4. **Forgetting the query cache.** The offline build fails; refresh `.sqlx` with every query change.

## Check your understanding
<!-- bite: 8c631d16-92cd-47db-81e1-b1705c76d9c7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="244449dd" -->
   After a one-line change to Mama Put's own code, what does cargo-chef save you from rebuilding?

   - [x] The dependencies: they are built in their own layer from a recipe that only changes when `Cargo.lock` changes, so Docker reuses that layer and only our code rebuilds
   - [ ] Everything: the whole image is rebuilt from scratch either way
   - [ ] Only the final distroless copy step
   - [ ] Nothing: Docker has no layer cache for Rust

   <details><summary>Answer</summary>

   The dependencies are built in their own layer, from a recipe that only changes when `Cargo.lock` does, so Docker reuses that layer and only our own code is rebuilt. Change a dependency instead, and the cook layer rebuilds — correctly, once.

   </details>

2. <!-- q: mcq id="dab93db7" -->
   Why does the Docker build set `SQLX_OFFLINE=true`?

   - [x] There is no database in a build container; sqlx checks queries against the committed `.sqlx` cache instead of a live Postgres
   - [ ] sqlx is too slow to run in Docker
   - [ ] The cache makes queries faster at runtime
   - [ ] Docker cannot reach the network, so Cargo would fail

   <details><summary>Answer</summary>

   sqlx's macros check every query against a real schema while compiling, and a build has no database. `cargo sqlx prepare` (and `SQLX_OFFLINE_DIR` for the notifications crate) saves what they learn into `.sqlx/`; the offline build checks against those files, and fails if a query changed without refreshing them.

   </details>

3. <!-- q: mcq id="2dc5f2a2" -->
   Why distroless `nonroot` images?

   - [x] They contain only the binary, glibc and certificates — no shell, no package manager, nothing for an attacker to use — and run as user 65532, never root
   - [ ] They are smaller, full stop
   - [ ] They include curl for health checks
   - [ ] They avoid needing an ENTRYPOINT

   <details><summary>Answer</summary>

   Least power: a broken-into program finds no shell to climb with and is not root in its container either. The price is no `curl` for health checks, which is why the API checks itself (`mama-put healthcheck`).

   </details>

4. <!-- q: open id="e27df07c" -->
   What must `.dockerignore` keep out of the build context, and what goes wrong if `target/` and `keys/` go in?

   <details><summary>Answer</summary>

   Build output, secrets, local settings and uploads: `target/` (gigabytes, slowing every build and invalidating caches), `keys/` and `.env` (which would end up readable inside an image anyone can pull).

   </details>

5. <!-- q: mcq id="3094e780" -->
   `docker build --target api` succeeds but the image is not in `docker images`. What is the likely cause, from this lesson's own run?

   - [x] The builder driver keeps results in its own cache; add `--load` so the image appears locally
   - [ ] The Dockerfile has a syntax error
   - [ ] The target name is wrong
   - [ ] Distroless images are hidden by default

   <details><summary>Answer</summary>

   The build itself succeeded — every stage ran. With the docker-container driver the result stays in the builder's cache until `--load` exports it to Docker.

   </details>

## Practice
<!-- bite: 32973731-7c49-4990-8811-f2e9158afdef -->

1. Run `cargo sqlx prepare --workspace`, then `SQLX_OFFLINE_DIR=$PWD/notifications/.sqlx cargo check -p notifications --all-targets`, and commit both `.sqlx` folders.
2. Build all four images (`--target api|worker|notifications|gateway`) and compare their sizes with `docker images`.
3. Touch one line of our code, rebuild, and time it against a `Cargo.toml` dependency change.

**Done when** `SQLX_OFFLINE=true cargo check --workspace` passes with no database running; all four images build; a one-line code change rebuilds only our code's layer (the cook layer is reused); and no `.env`, key or `target/` content is inside any image.

## Before moving on
<!-- bite: 9d4ab1d2-35cb-4863-9dc1-0c27525175e6 -->

Each program now travels as a small, sealed image, built the same way anywhere, with its dependencies cached and its queries checked without a database. What's left is starting them all together: Postgres, both Redises, NATS, Jaeger, Prometheus, the gateway and Caddy, with their networks, volumes and secrets, from one file.

**Next:** [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]]. The whole system in one `compose.yaml`, health-gated and sealed inside.

## Related
<!-- bite: e7e15c86-a1b4-4d87-a2b7-c3ee7dea45ca -->

- [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Previous: Production Config and Docker 1]]
- [[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Next: Production Config and Docker 3]]
- [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|The same lesson in net/http]] — a static Go binary on distroless, and the same cache idea

## About this lesson
<!-- bite: 42273bb3-f56a-4d68-9476-a1aa0322dfd7 -->

- **Not run yet:** brought to the standard on 2026-12-13 (question line, "What a Docker image is" and everyday-picture bites, picture, its own Rust list, project tree, mistakes, tagged quiz, practice and hand-offs split from part 3, stale "lesson N" mentions now named links, About corrected) without running the code again. One alignment fix: the Dockerfile gains the `gateway` target [[backend/frameworks/axum/07-more-than-one-service/077-api-gateway|API Gateway]]'s crate needs — four final images, not three.
- **Level:** Advanced. Lesson 93, part 2 of 3 on production config and Docker, in the [[backend/frameworks/axum/index|Axum]] subject. Written for Rust 1.88 or later, Docker with Compose v2, cargo-chef and distroless images. Covers sqlx's offline query cache for a workspace with two databases, a multi-stage Dockerfile with cached dependencies and four distroless non-root targets, and `.dockerignore`. The offline build was checked on a laptop; the image build is listed to run later.
