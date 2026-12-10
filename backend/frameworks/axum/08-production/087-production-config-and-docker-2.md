---
id: 7b2aabb4-1bd6-43cf-a128-aaae809631a8
---

# Production Config and Docker 2: Least Power and the Dockerfile

**A Docker image is a program packed with everything it needs to run, so it runs the same on any machine, and Docker Compose starts a whole system of them, with their networks, storage and secrets, from one file.**

## Before you start
<!-- bite: 728559cf-a51a-4089-9119-78c2519ca909 -->

You should have finished [[backend/frameworks/axum/08-production/086-production-config-and-docker-1|lesson 39]]: every program reads its settings safely, answers health checks and stops on SIGTERM. You need Docker with Compose (`docker compose version`).

After this lesson you will be able to:

1. Build small, safe images for a Rust workspace, with dependencies cached in their own layer.
2. Build without a database, using sqlx's query cache.
3. Run the whole system with Compose: three programs, Postgres, two Redis servers, NATS, Jaeger, Prometheus and Caddy.
4. Keep the inside of the system unreachable from outside, and secrets out of the environment.

## Where we stopped
<!-- bite: 4443b8f4-0019-478f-9902-cdf930675230 -->

To run Mama Put today you start Postgres, two Redis servers, NATS, Jaeger and Prometheus by hand, then three programs from two folders, each with its own `.env`. It works on one laptop, after an afternoon. A server needs the same thing, every time, in one command.

## Terms used in this lesson
<!-- bite: c3ddb3f9-cd23-49f4-8a9d-5383c0b40e25 -->

1. **Image**: This is a packed program and everything it needs, built once from a `Dockerfile`.
2. **Container**: This is a running image, with its own files, network and process list.
3. **Layer**: This is one step of a Dockerfile, saved. If a step's inputs haven't changed, Docker reuses the saved layer instead of running it again.
4. **Multi-stage build**: This is a Dockerfile with several `FROM`s: early stages build, the last one copies only the finished program into a small image.
5. **Compose file**: This is `compose.yaml`: every container in a system, how they connect, and what they keep.

## Step 1: building without a database
<!-- bite: 4c068212-e39e-41de-a2fa-ae6242e178b9 -->

sqlx checks every query against a real database while compiling (lesson 8). A Docker build has no database. The answer is sqlx's **query cache**: run once with the database, and sqlx saves what it learned about each query into `.sqlx/`; then `SQLX_OFFLINE=true` builds check against those files instead.

```bash
cargo sqlx prepare --workspace
```

writes the API's queries to `.sqlx/` (90 files). Notifications' queries weren't among them: its `sqlx.toml` points it at another database, and the installed `sqlx` command was built without config-file support. The macros themselves write the cache when `SQLX_OFFLINE_DIR` is set during a normal build against the live database:

```bash
SQLX_OFFLINE_DIR=$PWD/notifications/.sqlx cargo check -p notifications --all-targets
```

Then the whole workspace builds with no database at all (`SQLX_OFFLINE=true cargo check --workspace`, tried for real). Both `.sqlx` folders go into git. Change a query and forget to refresh them, and the offline build fails; lesson 41's pipeline checks it on every change.

## Step 2: the Dockerfile
<!-- bite: 3c08704d-2047-4df8-93a4-72f3edcb0e38 -->

```dockerfile
# syntax=docker/dockerfile:1
# One Dockerfile for all three programs: docker build --target api|worker|notifications .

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
```

Read it top to bottom:

1. **`chef`**: Rust, plus **cargo-chef**, which splits "build the dependencies" from "build our code".
2. **`planner`**: `cargo chef prepare` reads `Cargo.toml` and `Cargo.lock` and writes `recipe.json`, a list of the dependencies. It's the same file as long as the dependencies don't change.
3. **`builder`**: `cargo chef cook` builds only the dependencies, from the recipe. That layer is slow (hundreds of crates, in release mode) and Docker keeps it until `Cargo.lock` changes. Then `COPY . .` and `cargo build` build our own code, quickly.
4. **Three final images, one per program**, chosen with `--target`. Each is `gcr.io/distroless/cc-debian12:nonroot`: glibc, certificates, and nothing else. No shell, no package manager, nothing an attacker could use, which is why lesson 39 gave the API a `healthcheck` command of its own.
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

**Next:** [[backend/frameworks/axum/08-production/088-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]].

## About this lesson
<!-- bite: 42273bb3-f56a-4d68-9476-a1aa0322dfd7 -->

Part 1 of 2 of the old lesson *Docker*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/08-production/088-production-config-and-docker-3|Production Config and Docker 3: The Whole System in Compose]] until it is brought to the standard.
