---
id: 68681e20-e8e7-4f8c-b9d7-e8d556417d55
---

# Production Config and Docker 1: Config, Health and Shutdown

**Getting ready for production means the boring machinery starts, stops and reports honestly: configuration checked once, completely, before anything serves; health that distinguishes "alive" from "should receive traffic"; shutdown that finishes work instead of dropping it.**

## Before you start
<!-- bite: e918b4af-16df-4602-a021-117d058403e2 -->

You should have the whole system from [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]] and the gateway from [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]], with settings scattered as `os.environ[...]` lookups since batch 1, and the pool sizing from [[backend/frameworks/flask/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]].

After this lesson you will be able to:

1. Read every setting through one Pydantic settings model (`pydantic-settings`, the one settings dependency, justified), including secret files.
2. Serve `/livez` and `/readyz` with correct 200/503 semantics, undocumented, so the pin does not move.
3. Shut down politely without a lifespan: readiness flag off first, gunicorn's graceful drain, close last via `atexit`, inside the platform grace period, with the worker/thread/pool budgets derived for this deployment.

## What getting ready for production means
<!-- bite: 21b3cbda-5696-402c-9869-8b807cfa8d88 -->

Every service reads its environment in a dozen places today: `os.environ["DATABASE_URL"]` here, a defaulted secret there. And nobody has asked what the server does when it's told to stop. So how do we check every setting once at start-up, say whether we're alive and ready, and shut down without dropping work? None of it is a feature customers see, until the day it is the only thing standing between a deploy and an outage.

This is part 1 of 3. Here: config, health, shutdown. Part 2 does least-power database users and the Dockerfile. Part 3 assembles the whole system in Compose.

## Where we stopped
<!-- bite: 6982f627-d205-4526-81f0-60547b235c65 -->

Settings are read lazily, everywhere, with three failure styles: a `KeyError` traceback at first use (good), a silent default that hides a missing secret (bad), and no check at all on combinations (a test Paystack key in production boots happily until the first payment). Health is "the container is running". Shutdown is "gunicorn stopped answering", in-flight requests, SSE streams, the gRPC server, saga commands and the relay be damned.

## Think of it like this
<!-- bite: 98a5b8ac-a46b-4817-b549-b0970ddf6086 -->

Opening the shop each morning: check the gas, the water, the till float, once, completely, before the first customer. A missing gas bottle discovered at noon is a closed shop with a queue outside.

Health checks are tapping the till (alive?) and looking at the queue (ready for customers?). Shutdown is closing at night: turn the sign, serve the last table, wash up, lock up, in that order, and always before the streetlights' timer kills the power.

**Where the picture stops working.** A shop can't be in two states at once. A server can be alive but not ready (Postgres down), alive and ready but doomed (bad config accepted an hour ago), or shutting down gracefully for five seconds while still answering perfectly. The three signals must stay separate.

## Terms used in this lesson
<!-- bite: f23e5fee-b628-4435-9f5a-a5d1bdf57835 -->

1. **Settings model**: This is one typed object holding every configuration value, validated at start-up.
2. **Liveness**: This is "is the process able to answer at all?", cheap, dependency-free, and the trigger for restart.
3. **Readiness**: This is "should I receive traffic right now?", checks what serving requires, and turns false during shutdown.
4. **Grace period**: This is the time the platform (Compose/Docker) grants between `SIGTERM` and `SIGKILL`. Your shutdown must finish inside it.

## Step 1: config, checked once in the factory
<!-- bite: c77c664c-e3bb-4239-8f5e-27245f671215 -->

The choice, aloud: **`pydantic-settings`**, the one settings dependency this subject adds in production lessons. Why a library at all, when `os.environ` is right there? Because the checks we need, coercion (`"3"` → `3`, failing on `"three"`), required-vs-defaulted discipline, cross-field rules, are exactly a validation model's job, and this subject already validates everything else with Pydantic (batch 2's door models: `BaseModel` + `model_validate` over `request.get_json()`). `pydantic-settings` is that same tool pointed at configuration: a `BaseSettings` model reads the environment into typed fields. A hand-rolled reader would re-derive batch 2's door, worse, under time pressure, at 3 a.m.

`uv add pydantic-settings`, then `app/shared/config.py` (one per service; notifications and gateway get their own, shaped to what they need):

```python
from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="forbid")

    environment: str = "development"                       # development | test | production
    port: int = Field(default=8000, ge=1, le=65535)
    grpc_address: str = "0.0.0.0:50051"
    log_level: str = "INFO"

    database_url: str                                        # required: no default
    queue_redis_url: str
    cache_redis_url: str

    public_url: str
    allowed_origins: list[str] = Field(min_length=1)
    behind_proxy_hops: int = Field(default=0, ge=0, le=3)

    jwt_secret: SecretStr = Field(min_length=32)
    paystack_secret_key: SecretStr
    delivery_webhook_secret: SecretStr = Field(min_length=32)

    photos_dir: str = "uploads/photos"

    @field_validator("paystack_secret_key")
    @classmethod
    def looks_like_paystack_key(cls, v: SecretStr) -> SecretStr:
        if not v.get_secret_value().startswith(("sk_test_", "sk_live_")):
            raise ValueError("must be a Paystack secret key")
        return v

    @model_validator(mode="after")
    def production_sanity(self):
        if self.environment == "production":
            if self.paystack_secret_key.get_secret_value().startswith("sk_test_"):
                raise ValueError("PAYSTACK_SECRET_KEY is a TEST key in production")
            if not self.public_url.startswith("https://"):
                raise ValueError("PUBLIC_URL must be https in production")
        return self
```

Start-up becomes one line in each factory, before anything else, exactly where batch 2's guard precedent says validation lives:

```python
settings = Settings()          # raises ValidationError listing every problem, by field name
```

and the error report is printed (names and problems, **never values**; `SecretStr` fields aren't even printable by default) before exiting non-zero. Start the API with `JWT_SECRET` missing and a test Paystack key in production, and it refuses, in plain words. All three behaviours scratch-verified against the installed `pydantic-settings`: missing required fields refuse by name, the production cross-field rule refuses the test key by its message, and `extra="forbid"` refuses a typo'd `databse_url` kwarg as an extra input instead of ignoring it:

```text
mama_put_api can't start. These settings are wrong or missing:
  jwt_secret: Field required
  paystack_secret_key: PAYSTACK_SECRET_KEY is a TEST key in production
```

**Secret files**, shaped honestly for this library version: `pydantic-settings` reads a setting from a *file* when the config names a `secrets_dir`: a file named by the field (`/run/secrets/jwt_secret`) supplies `jwt_secret` if the environment doesn't. Verified in scratch: a `secrets_dir` containing a `jwt_secret` file loads it into the `SecretStr` field correctly. That is the shape Docker/Compose secrets use (Production Config and Docker 3 mounts them read-only), and it keeps secrets out of process listings and `docker inspect` output where environment variables leak. One honesty note against the sibling subjects: there is no automatic `{FIELD}_FILE` environment convention in this library; the file mechanism is `secrets_dir`, spelled that way, and inventing a suffix convention the library ignores would be a silent no-op. Where `secrets_dir` is awkward for a given field, the honest fallback is the environment variable itself, documented.

Rules worth keeping, mirroring the slot text:

1. **One place reads the environment.** Each app's factory calls `Settings()` first and passes pieces down as dependencies. No other file touches `os.environ`. (The `os.environ[...]` lookups scattered since batch 1 get replaced service by service; tests build `Settings` objects directly, or pass overrides to `create_app`.)
2. **Coerce what arrives as text.** Environment values are always strings; the model turns `"3000"` into `3000` and fails on `"three thousand"`.
3. **Defaults only for things that are safe to default.** A port, a log level: yes. A secret, a database address: never. A missing secret must stop the app.
4. **Print what's wrong, never the values.** `SecretStr` makes accidental printing of secret values a type-level impossibility in error paths and logs we control.
5. **Check combinations**, with a model validator: a test key in production, plain `http` for the public URL. Those are the expensive mistakes.

`QUEUE_REDIS_URL` is the queue/limits Redis from Caching with Redis 2, named now that there are two Redis servers and a name should say which. `BEHIND_PROXY_HOPS` is Security 1's client-IP hop count, now set per environment: 0 on a laptop, 1 behind the gateway, 2 behind Caddy and gateway (API Gateway's lesson set the progression). `ALLOWED_ORIGINS` is Security 1's CORS list, moved to the gateway in API Gateway.

**Where do the values come from?** On a laptop, `.env` files (never committed; `.env.example` is, with every setting and no real values). In production, from the platform's secret storage, given to the container as environment variables or files. The app doesn't care: it reads the environment, checks it in the factory, and starts or refuses.

## Seeing the config refuse to start
<!-- bite: baf35afc-6c82-4372-9bdf-ae1fa491396f -->

One environment with two mistakes in it, and what `Settings()` does with it.

![An environment with production set, no jwt secret and a test Paystack key goes through the settings model, validation finds the secret missing and the production rule finds the test key, so the API prints those two setting names and problems and never their values, then exits before taking a single request.](../../../images/fl11a-config-refusal.svg)

## Step 2: health checks, livez and readyz
<!-- bite: 2b6332f2-d0ee-462f-9b8a-27af6cf717ed -->

Two questions, two routes, on the API app, **undocumented** (no `@swag_from`, like the Paystack webhook): the pin stays at **63**, asserted here so nobody "fixes" the count by documenting probes. (The gateway keeps its own `/health` from API Gateway; the API's pair is named for the two distinct questions, which is the teaching point.)

```python
@app.get("/livez")
def livez():
    return {"status": "ok"}                       # cheap, no dependencies, ever


@app.get("/readyz")
def readyz():
    if not readiness_is_set():                    # the shutdown flag (Step 3)
        return app_response({"status": "shutting-down"}, 503)
    try:
        with pool.connection() as conn:           # sync probes, bounded by the pool timeout (082)
            conn.execute("SELECT 1")
        queue_redis.ping()
    except Exception:
        return app_response({"status": "not-ready"}, 503)
    return {"status": "ready"}
```

1. **Liveness doesn't check the database.** If Postgres is down, restarting the API won't fix Postgres; it'll just restart every API container, over and over, at the worst time. Liveness asks only "is this process able to answer at all?". It fails when the process is truly stuck, and a restart is the right medicine.
2. **Readiness checks what we can't serve without**: Postgres (through the pool, honouring the bounded acquire wait from SLOs and Chaos 2) and the queue Redis. Not the **cache** Redis: Caching with Redis 1 made the app work without it, so a dead cache must not take the API out of service. (Notifications' readiness checks its own database and the queue Redis, not the API's gRPC: a dead API delays receipts, it doesn't make notifications unready to receive events.)
3. **Every check is bounded.** A sync probe cannot use a structured timeout the way async code can; the bound here is the pool's configured acquire timeout (2 s from [[backend/frameworks/flask/08-production/082-slos-and-chaos-2|lesson 082]]) plus redis-py's socket timeout, and a probe that exceeds its budget *fails*, which is the point of having it.
4. **The answers say little.** `ready` or `not-ready`, no error messages, no versions. These routes are reachable from the internal network, and they shouldn't tell strangers what you run.
5. **Readiness turns false during shutdown**, which is the first step of a polite shutdown (Step 3).

## Seeing liveness and readiness
<!-- bite: c8746276-5a71-4023-a3f2-4d51c1d91a63 -->

What each check answers when different things go wrong, and what the platform does about it.

![Liveness and readiness in five states: with everything up both answer two hundred; with Postgres down liveness stays two hundred and readiness five hundred three so traffic stops without a restart; with the queue redis down readiness is five hundred three; with only the cache redis down readiness stays two hundred because the app works without it; and while shutting down readiness is five hundred three.](../../../images/fl11a-health.svg)

## Step 3: stopping politely, without a lifespan
<!-- bite: c6744d77-06b5-4b08-8a46-cd24e39d39fb -->

Here Flask differs from every sibling subject, and the difference must be stated plainly: **Flask has no lifespan.** Nothing calls your shutdown code for you in a framework hook the way uvicorn drives a lifespan on `SIGTERM`. The polite shutdown in this subject is assembled from parts the subject already owns, each taught earlier:

1. **A readiness flag on the app extensions**, checked by `/readyz`: `threading.Event`, set at start-up, cleared the moment shutdown begins (Step 2's first check).
2. **A signal handler installed only where signals can be installed**: `signal.signal` works only in the main thread of the main process, so the factory tries to install it and swallows the `ValueError` where it cannot (test clients, worker threads, imports). Gunicorn workers *are* main threads of their processes, so in production the handler installs; in a test-client run it politely doesn't, and nothing breaks.
3. **Gunicorn's graceful drain**: on `SIGTERM` gunicorn stops accepting, lets in-flight requests finish within `--graceful-timeout`, then ends workers. The gateway's readiness probes notice the flag within seconds and stop routing.
4. **`atexit` closes, in strict order** (the precedent from Payments and Webhooks 1's client close, the gRPC server's stop, and the caches' flush): gRPC `stop(grace=5)` first (drain in-flight calls), then stop claiming (relay, saga runner, projector and flush loops all check their stop events), then the sync Redis clients, then the pool last, because finishing requests still need it.
5. **The stream and socket servers end by closing connections**: SSE generators end when their clients are disconnected by the drain; chat sockets are closed by the gateway's best-effort `atexit` (WebSockets 2 was honest that this is best-effort at interpreter exit, with reconnect carrying recovery).

```python
def install_shutdown(app, readiness: threading.Event) -> None:
    def _on_term(signum, frame):
        readiness.clear()                      # 1. readiness flips to 503 first

    try:
        signal.signal(signal.SIGTERM, _on_term)   # main thread only; ValueError elsewhere
        signal.signal(signal.SIGINT, _on_term)
    except (ValueError, OSError):
        pass                                   # test threads: gunicorn owns signals there

    @atexit.register
    def _close_in_order():
        grpc_server.stop(grace=5)              # 2. drain calls, stop claiming (stop events)
        cache_client.close()
        queue_client.close()
        pool.close()                           # 3. only now close what requests were using
```

The order is the whole point, and it is the same order the lifespan subjects write, arrived at by Flask's own parts: **say "not ready" first, stop claiming and draining second, close the database last**, all inside the platform grace period. Compose sets `stop_grace_period: 30s` ([[backend/frameworks/flask/08-production/087-production-config-and-docker-3|lesson 087]]), because Docker's 10-second default would `SIGKILL` mid-drain: 5 seconds of probe notice plus finishing requests needs more.

**The deployment budgets this shutdown protects, derived once here.** Production runs gunicorn's threaded worker (`-w 4 --threads 4 -k gthread`, assembled in [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|lesson 086]]'s Dockerfile): 4 processes × 4 threads = **16 concurrent requests** fleet-wide. Pools are per-process (Data with PostgreSQL 2): 4 × `max_size=10` = **40 connections** maximum against Postgres's default limit of 100, leaving headroom for notifications' own pool and a human in `psql`. Argon2 capacity (Load Testing 2): 4 threads per process ÷ 0.06 s ≈ 66 hashes/s per process by thread cap, bounded by cores fleet-wide. If you ever need more, the honest levers are workers and `max_size` *together*, and past that, Scaling Out's copies, not bigger thread piles in one process (the GIL makes extra threads in a process buy occupancy, not CPU).

## The Python in this lesson
<!-- bite: e755d853-ccd2-4b61-92b6-018332d466b4 -->

1. **`BaseSettings` + `SettingsConfigDict(env_file=".env", extra="forbid")`**: one model reads the environment; unknown keys fail loudly instead of being silently ignored (a typo'd `DATABSE_URL` becomes a start-up refusal, not a mystery `KeyError` an hour later). Verified in scratch against the installed version.
2. **`SecretStr` for every credential**: values never appear in reprs, validation errors, or accidental log lines. `get_secret_value()` is the explicit, greppable way out.
3. **`secrets_dir` for file secrets**: a file named by the field under a mounted secrets directory supplies the value. There is no automatic `_FILE` env suffix in this library; the dir convention is the mechanism, verified in scratch.
4. **`signal.signal` guarded by `try`**: signal handlers exist only in a process's main thread. The factory installs where it can (gunicorn workers) and degrades gracefully where it cannot (test clients), instead of crashing app construction.
5. **`atexit` as the close sequence**: Flask fires no lifespan exit, so the close order lives in one registered function, mirroring the subject's existing client/pool closes. Gunicorn's `--graceful-timeout` is the deadline around it.

## Your project so far
<!-- bite: d1a86c1b-c5d1-480c-b992-9ba89af936b2 -->

```text
mama-put/
├── api/app/shared/config.py        ← NEW: Settings (pydantic-settings), secrets_dir, production sanity
├── notifications/app/shared/config.py ← its own Settings (only what it needs)
├── gateway/app/config.py           ← its own Settings (targets, origins, hops)
├── api/app/main.py                 ← /livez /readyz (undocumented, pin stays 63); shutdown install in factory
└── .env.example                    ← every setting, no real values
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b497d634-b39f-44fa-9c4e-9e006e526a03 -->

1. **Settings read lazily in a dozen files.** One `Settings()` at start-up in the factory, passed down; `os.environ` elsewhere is a bug waiting for a rename.
2. **Defaults on secrets.** A missing `JWT_SECRET` defaulting to `""` boots a forgeable server. Required means required: refuse to start.
3. **Printing config values on error.** Names and problems only. `SecretStr` makes the honest path the easy path.
4. **Liveness that checks dependencies.** Restarting every copy because Postgres is down makes the outage total. Live = process can answer; ready = can serve.
5. **Closing the pool first.** In-flight requests die mid-query. Readiness off, gunicorn drains, gRPC stops, *then* close: in that order, inside the grace period.
6. **Expecting a lifespan.** Flask has none. Signal handling is main-thread-only and `atexit` is the close sequence; pretending otherwise ships a shutdown that never runs.

## Check your understanding
<!-- bite: fe213e22-da35-43ee-9171-68394ea595ff -->

Try each one before you open the answer.

1. <!-- q: exact id="11056c88" answer="2" -->
   The startup refusal in the diagram shows problems with how many settings, and what does the pin do over the health routes in this lesson?

   <details><summary>Answer</summary>

   2 problems: `jwt_secret` (missing) and `paystack_secret_key` (test key in production). Names and problems are printed, values never. The `/livez` and `/readyz` routes are undocumented (no `@swag_from`), so the flasgger pin stays at 63.

   </details>

2. <!-- q: open id="98ec615c" -->
   Postgres goes down. What do `/livez` and `/readyz` answer, and what does the platform do with each?

   <details><summary>Answer</summary>

   `/livez` stays 200 (the process can answer; restarting it won't fix Postgres, so the platform leaves it). `/readyz` goes 503 (the gateway/Compose stops sending traffic). Cache Redis down, by contrast, leaves readiness at 200: the app works without it.

   </details>

3. <!-- q: mcq id="85604e37" -->
   Why is there no lifespan shutdown block in this subject's `create_app`?

   - [x] Flask has no lifespan: shutdown is a guarded `signal` handler flipping readiness, gunicorn's graceful drain, and an ordered `atexit` close
   - [ ] Python ignores SIGTERM by default
   - [ ] Signal handlers cannot run in gunicorn workers
   - [ ] The platform never sends SIGTERM

   <details><summary>Answer</summary>

   The structured equivalent is assembled from Flask's own parts: readiness Event first, handler installed only in a main thread (gunicorn workers qualify; test clients must not crash), graceful timeout drains requests, `atexit` closes gRPC, clients, then the pool last.

   </details>

4. <!-- q: exact id="b9fd85b8" answer="40" -->
   4 gunicorn workers, pool `max_size=10` each. At most how many Postgres connections can the deployment hold open, against a default limit of 100?

   <details><summary>Answer</summary>

   40 (4 × 10), comfortably under 100 with headroom for notifications' pool and a human `psql`. Pools are per-process in Flask's deployment model, so workers × `max_size` is the budget, and past it the levers are workers and `max_size` together.

   </details>

5. <!-- q: gap id="4294e09d" answers="secrets_dir" -->
   Credential files are supplied to the settings model by naming a directory in `SettingsConfigDict` as ___, whose files are named by field.

   <details><summary>Answer</summary>

   `secrets_dir`: a file like `/run/secrets/jwt_secret` supplies `jwt_secret` when the environment doesn't (verified in scratch). There is no automatic `_FILE` suffix convention in pydantic-settings; the directory is the mechanism.

   </details>

## Practice
<!-- bite: b795f280-5668-4277-b5b2-b6201698088d -->

1. Replace `os.environ` reads in all three apps with their `Settings` models (`extra="forbid"` on), including one `secrets_dir` secret each.
2. Add `/livez` + `/readyz` everywhere with the dependency rules above, and install the signal/`atexit` shutdown in each factory with the strict close order.

**Done when** removing `JWT_SECRET` and setting a test Paystack key in production both refuse start-up by name (and print no values); Compose healthchecks go green/red correctly with Postgres and cache Redis killed independently; a deploy under load loses zero requests (in-flight completions in the log); and shutdown with a deliberately hung worker still exits inside the grace period via gunicorn's graceful timeout.

## Before moving on
<!-- bite: ad491bc7-986e-456f-82a4-7a7405f12dd5 -->

Config now refuses to start wrong, health means two different things on purpose, and stopping is a sequence with a deadline instead of an accident, built from Flask's own parts because there is no lifespan to borrow.

Next: who may do what inside the machine, a database user that cannot drop tables, migrations as their own step, and an image built to be small and rarely changed.

**Next:** [[backend/frameworks/flask/08-production/086-production-config-and-docker-2|Production Config and Docker 2: Least Power and the Dockerfile]]. A database user that can't drop tables, migrations as their own step, and a small, safe image.

## Related
<!-- bite: fb6f1a77-1100-4cee-af5e-53d125ca91bd -->

- [[backend/frameworks/flask/08-production/084-breaking-it-on-purpose-2|Previous: Breaking It on Purpose 2]]
- [[backend/frameworks/flask/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — the `stop(grace=…)` drain this shutdown reuses
- [[backend/frameworks/flask/04-who-can-do-what/030-security-1|Security 1]] — the client-IP hop count the probes must not break

## About this lesson
<!-- bite: 7b22e066-a095-40ec-9125-120acbdaa9aa -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] in Flask idiom, and not run as a whole. Adaptations pinned: configuration is one `pydantic-settings` model per app, validated in the factory (batch 2's pydantic precedent; `SecretStr`, `extra="forbid"`, production cross-field sanity, and `secrets_dir` file secrets, all behaviours scratch-verified against pydantic-settings 2.16.4, including the honest absence of an automatic `_FILE` env convention); health is `/livez` (dependency-free) vs `/readyz` (Postgres + queue Redis only, cache excluded, synchronously bounded by the pool timeout) as undocumented routes, pin stays **63**; shutdown is Flask-honest: **no lifespan exists**, so readiness-off is a guarded main-thread `signal` handler flipping an Event, gunicorn's `--graceful-timeout` drains, and ordered `atexit` closes gRPC, clients, pool last, inside Compose's 30 s grace; deployment budgets derived in-lesson (4 workers × 4 threads = 16 concurrent, pools 4 × 10 = 40 < 100). Verified in scratch: settings refusals by name with no values, `SecretStr` repr masking, `secrets_dir` loading, typo-key refusal, and the health endpoints' 200/503 shapes through the test client. Live risks queued: gunicorn signal/graceful-timeout behaviour with the handler installed, `atexit` ordering against gunicorn's own worker shutdown, secrets-dir mounting in Compose, and readiness latency under thread saturation.
- **Level:** Advanced. Part 1 of 3 on production config and Docker, in [[backend/frameworks/flask/index|Flask]]. Covers one checked settings model per app (pydantic-settings, `secrets_dir` secrets, production sanity rules), liveness vs readiness semantics, a lifespan-free polite shutdown (signal flag, graceful drain, ordered `atexit`) inside the platform grace period, and the threaded deployment budgets (threads, pools, hashes) this subject runs on.
