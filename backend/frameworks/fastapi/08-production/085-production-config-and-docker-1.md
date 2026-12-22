---
id: a770abe0-870b-44b8-9477-19850797f368
---

# Production Config and Docker 1: Config, Health and Shutdown

**Getting ready for production means the boring machinery starts, stops and reports honestly: configuration checked once, completely, before anything serves; health that distinguishes "alive" from "should receive traffic"; shutdown that finishes work instead of dropping it.**

## Before you start
<!-- bite: ab79d55b-48d9-4800-bdc5-8913e5d0be78 -->

You should have the whole system from [[backend/frameworks/fastapi/07-more-than-one-service/074-cqrs-2|CQRS 2]] and the gateway from [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]], with settings scattered as `os.environ[...]` lookups since batch 1.

After this lesson you will be able to:

1. Read every setting through one Pydantic settings model (`pydantic-settings` — the one settings dependency, justified), including `_FILE` secret files.
2. Serve `/livez` and `/readyz` on the public gateway port with correct 200/503 semantics.
3. Shut down politely from the lifespan: readiness off first, drain, close last, deadline enforced.

## What getting ready for production means
<!-- bite: cb517de3-5e63-4404-8f99-332c08700c04 -->

Every service reads its environment in a dozen places today: `os.environ["DATABASE_URL"]` here, a defaulted secret there. And nobody has asked what the server does when it's told to stop. So how do we check every setting once at start-up, say whether we're alive and ready, and shut down without dropping work? None of it is a feature customers see — until the day it is the only thing standing between a deploy and an outage.

This is part 1 of 3. Here: config, health, shutdown. Part 2 does least-power database users and the Dockerfile. Part 3 assembles the whole system in Compose.

## Where we stopped
<!-- bite: 93e00e9d-0ac5-45f6-aaa0-3b15d7d219f2 -->

Settings are read lazily, everywhere, with three failure styles: a `KeyError` traceback at first use (good), a silent default that hides a missing secret (bad), and no check at all on combinations (a test Paystack key in production boots happily until the first payment). Health is "the container is running". Shutdown is "uvicorn stopped answering" — in-flight requests, SSE streams, the gRPC server, saga commands and the relay be damned.

## Think of it like this
<!-- bite: ea27056c-a16e-479d-9f28-54119235edb5 -->

Opening the shop each morning: check the gas, the water, the till float — once, completely, before the first customer. A missing gas bottle discovered at noon is a closed shop with a queue outside.

Health checks are tapping the till (alive?) and looking at the queue (ready for customers?). Shutdown is closing at night: turn the sign, serve the last table, wash up, lock up — in that order, and always before the streetlights' timer kills the power.

**Where the picture stops working.** A shop can't be in two states at once. A server can be alive but not ready (Postgres down), alive and ready but doomed (bad config accepted an hour ago), or shutting down gracefully for five seconds while still answering perfectly. The three signals must stay separate.

## Terms used in this lesson
<!-- bite: af256660-34d4-4210-bb0c-144468e58941 -->

1. **Settings model**: This is one typed object holding every configuration value, validated at start-up.
2. **Liveness**: This is "is the process able to answer at all?" — cheap, dependency-free, and the trigger for restart.
3. **Readiness**: This is "should I receive traffic right now?" — checks what serving requires, and turns false during shutdown.
4. **Grace period**: This is the time the platform (Compose/Docker) grants between `SIGTERM` and `SIGKILL`. Your shutdown must finish inside it.

## Step 1: config, checked once — pydantic-settings, justified
<!-- bite: 5c674acf-fc97-4743-aee7-a081d06559d6 -->

The choice, aloud: **`pydantic-settings`**, the one settings dependency this subject adds in production lessons. Why a library at all, when `os.environ` is right there? Because the checks we need — coercion (`"3000"` → `3000`, failing on `"three thousand"`), required-vs-defaulted discipline, cross-field rules, and `_FILE` secret-file support — are exactly a validation model's job, and this subject already validates everything else with Pydantic (model validators, mode-after checks). A hand-rolled reader would re-derive batch 2's door, worse, under time pressure, at 3 a.m. The dependency is justified by being the *same* tool we already trust for inputs, pointed at configuration.

`uv add pydantic-settings`, then `app/shared/config.py` (one per service; notifications and gateway get their own, shaped to what they need):

```python
from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="forbid")

    environment: str = "development"                       # development | test | production
    port: int = Field(default=8000, ge=1, le=65535)
    grpc_address: str = "0.0.0.0:50051"
    metrics_port: int = 9464
    log_level: str = "INFO"

    database_url: str                                        # required: no default
    queue_redis_url: str
    cache_redis_url: str
    rediss_url: str = ""                                     # optional override, empty = off

    public_url: str
    allowed_origins: list[str] = Field(min_length=1)
    trust_proxy_hops: int = Field(default=0, ge=0, le=3)

    jwt_secret: SecretStr = Field(min_length=32)
    paystack_secret_key: SecretStr
    delivery_webhook_secret: SecretStr = Field(min_length=32)
    service_public_keys: dict[str, str] = Field(default_factory=dict)

    auth_issuer: str
    auth_jwks_url: str
    mcp_resource_url: str

    photos_dir: str = "uploads/photos"
    shutdown_grace_seconds: int = 20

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

Start-up becomes one line in each factory, before anything else:

```python
settings = Settings()          # raises ValidationError listing every problem, by field name
```

and Pydantic's error report is printed (names and problems, **never values** — `SecretStr` fields aren't even printable by default) before exiting non-zero. Start the API with `JWT_SECRET` missing and a test Paystack key in production, and it refuses, in plain words:

```text
mama_put_api can't start. These settings are wrong or missing:
  jwt_secret: Field required
  paystack_secret_key: PAYSTACK_SECRET_KEY is a TEST key in production
```

**Secret files (`_FILE`)**, shaped honestly: pydantic-settings supports reading a setting from a file via the `{FIELD}_FILE` convention when secrets are passed as files (`JWT_SECRET_FILE=/run/secrets/jwt_secret`) — the model field is still `jwt_secret: SecretStr`, and the loader resolves `_FILE` before validation. This is the shape Docker/Compose secrets use (Production Config 3 mounts them read-only), and it keeps secrets out of process listings and `docker inspect` output where environment variables leak. Where `_FILE` support is absent or awkward for a given field, the honest fallback is the environment variable itself, documented — never a silently ignored suffix. (Verify against your pydantic-settings version's secrets handling; it's the one config feature whose spelling has moved between releases.)

Rules worth keeping, mirroring the slot text:

1. **One place reads the environment.** Each app's factory calls `Settings()` first and passes pieces down as dependencies. No other file touches `os.environ`. (The `os.environ[...]` lookups scattered since batch 1 get replaced service by service; the tests build `Settings` objects directly.)
2. **Coerce what arrives as text.** Environment values are always strings; the model turns `"3000"` into `3000` and fails on `"three thousand"`.
3. **Defaults only for things that are safe to default.** A port, a log level: yes. A secret, a database address: never. A missing secret must stop the app.
4. **Print what's wrong, never the values.** `SecretStr` makes accidental printing of secret values a type-level impossibility in error paths and logs we control.
5. **Check combinations**, with a model validator: a test key in production, plain `http` for the public URL. Those are the expensive mistakes.

`QUEUE_REDIS_URL` is REDIS_URL from Caching 2, named now that there are two Redis servers and a name should say which. `TRUST_PROXY_HOPS` is the client-IP hop count from Security 2, now set per environment: 0 on a laptop, 1 behind the gateway, 2 behind Caddy+gateway. `ALLOWED_ORIGINS` is Security 2's CORS list, moved to the gateway in batch 10.

**Where do the values come from?** On a laptop, `.env` files (never committed; `.env.example` is, with every setting and no real values). In production, from the platform's secret storage, given to the container as environment variables or files. The app doesn't care: it reads the environment, checks it, and starts or refuses.

## Seeing the config refuse to start
<!-- bite: ad1586c9-b2a3-4cf3-bd39-6132be73dbad -->

One environment with two mistakes in it, and what `Settings()` does with it.

![An environment with production, no JWT_SECRET and a test Paystack key goes through the Settings model; validation finds JWT_SECRET missing and the model validator finds a test key in production, so the API prints those two setting names and problems, never their values, and exits before taking a single request](../../../images/fa-health.svg)

## Step 2: health checks — /livez and /readyz
<!-- bite: cd330188-6804-4362-a305-68f5b356e858 -->

Two questions, two routes, on the public port (the gateway probes them internally; they are also reachable for the platform in Compose, which talks to the service directly):

```python
@app.get("/livez", include_in_schema=False)
async def livez():
    return {"status": "ok"}                       # cheap, no dependencies, ever

@app.get("/readyz", include_in_schema=False)
async def readyz():
    if shutdown_in_progress:
        return JSONResponse({"status": "shutting-down"}, status_code=503)
    try:
        async with asyncio.timeout(1.0):
            await asyncio.gather(pool.fetchval("SELECT 1"), queue_redis.ping())
    except Exception:
        return JSONResponse({"status": "not-ready"}, status_code=503)
    return {"status": "ready"}
```

1. **Liveness doesn't check the database.** If Postgres is down, restarting the API won't fix Postgres; it'll just restart every API container, over and over, at the worst time. Liveness asks only "is this process able to answer at all?". It fails when the process is truly stuck, and a restart is the right medicine.
2. **Readiness checks what we can't serve without**: Postgres and the queue Redis. Not the **cache** Redis: Caching 1 made the app work without it, so a dead cache must not take the API out of service. (Notifications' readiness checks its own database and the queue Redis, not the API's gRPC — a dead API delays receipts, it doesn't make notifications unready to receive events.)
3. **Every check has a short timeout** (`asyncio.timeout(1.0)`): a health check that hangs is worse than one that fails.
4. **The answers say little.** `ready` or `not-ready`, no error messages, no versions. These routes are reachable from the internal network, and they shouldn't tell strangers what you run.
5. **Readiness turns false during shutdown**, which is the first step of a polite shutdown (Step 3).

## Seeing liveness and readiness
<!-- bite: f28edf75-4af6-4fb4-bf15-4b65325f5349 -->

What each check answers when different things go wrong, and what the platform does about it.

![With everything up, livez and readyz are both 200; with Postgres down, livez stays 200 and readyz is 503, so the platform stops sending traffic but doesn't restart the container; with the queue Redis down, readyz is 503; with only the cache Redis down, readyz stays 200 because the app works without it; while shutting down, readyz is 503](../../../images/fa-health.svg)

## Step 3: stopping politely — the lifespan drain
<!-- bite: cae1f9ea-eff8-46d5-9e1f-883fd8390e38 -->

When a new version is deployed, the platform sends each old container `SIGTERM`, waits (the grace period), then kills it. Use that time well. Background Jobs 1 did this for the worker; batch 9 did it for gRPC; now the whole API, which has more to close: HTTP connections, SSE streams, the gRPC server, two Redis clients, the chat and saga runners, a database pool.

In this subject the shutdown *is* the lifespan's exit path (uvicorn runs lifespan on SIGTERM by default), written in one strict order:

```python
@asynccontextmanager
async def lifespan(app):
    settings = Settings()                       # refuses to start on bad config first
    # build pool, redis clients, grpc server, workers, relay
    yield
    # --- shutdown, in order ---
    app.state.shutting_down = True              # 1. readiness flips to 503 (route above)
    await asyncio.sleep(5)                      #    give the gateway/proxy a moment to notice
    await grpc_server.stop(grace=5)             # 2. gRPC drains in-flight calls (batch 9)
    end_all_streams()                           #    SSE + chat sockets close 1001 (batches 8/10)
    stop_workers()                              #    relay, saga runner, flush loops: finish current, stop claiming
    await gather_in_flight_tasks()              #    await the cancelled-by-stop-event tasks
    await cache_client.aclose()                 # 3. only now close what requests were using
    await queue_client.aclose()
    await pool.close()
```

With a hard deadline around the whole thing (`asyncio.timeout(settings.shutdown_grace_seconds)` wrapping the shutdown block, mirroring the Express version's unref'd timer): if anything hangs, exit anyway, before the platform's kill.

The order is the whole point:

1. **Say "not ready" first, and wait.** The gateway/proxy checks readiness every few seconds. Until it notices, it may still send us requests; if we'd already stopped listening, those requests would fail. Five seconds of saying "don't send me more" while still answering is what makes deploys invisible to customers.
2. **Stop listening, finish what's in flight.** Uvicorn's own shutdown stops accepting and drains requests; we additionally drain gRPC calls (batch 9's `stop(grace=5)`), end SSE streams and chat sockets deliberately (screens reconnect to a healthy copy), and let worker loops finish their current claim.
3. **Close the database and Redis last.** Requests still finishing need them.

The grace period must be longer than this: Docker's default is 10 seconds, which is too short for 5 seconds of waiting plus finishing requests. Compose sets it to 30 (next lessons).

## The Python in this lesson
<!-- bite: e09b592d-663d-4ae7-a9fc-9b9dc575f1e7 -->

1. **`BaseSettings` + `SettingsConfigDict(env_file=".env", extra="forbid")`**: one model reads the environment; unknown keys fail loudly instead of being silently ignored (a typo'd `DATABSE_URL` becomes a start-up refusal, not a mystery `KeyError` an hour later).
2. **`SecretStr` for every credential**: values never appear in reprs, validation errors, or accidental log lines. `get_secret_value()` is the explicit, greppable way out.
3. **`model_validator(mode="after")` for combinations**: cross-field rules (test key in production, http public URL) live next to the fields they constrain.
4. **`asyncio.timeout(1.0)` around readiness probes**: structured-concurrency deadlines for health checks — a hanging dependency makes readiness *fail fast*, which is the point of having it.
5. **Lifespan as the shutdown sequence**: uvicorn drives lifespan on SIGTERM; the code after `yield` *is* the drain, in written order, greppable in one place.

## Your project so far
<!-- bite: 54117c4e-0e93-4373-909d-087adb64f99d -->

```text
mama-put/
├── api/app/shared/config.py        ← NEW: Settings (pydantic-settings), _FILE secrets, production sanity
├── notifications/app/shared/config.py ← its own Settings (only what it needs)
├── gateway/app/config.py         ← its own Settings (targets, origins, hops)
├── api/app/main.py               ← /livez /readyz; lifespan shutdown drain in strict order
└── .env.example                  ← every setting, no real values
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: d896d684-0d06-4d55-a494-194417595d81 -->

1. **Settings read lazily in a dozen files.** One `Settings()` at start-up, passed down; `os.environ` elsewhere is a bug waiting for a rename.
2. **Defaults on secrets.** A missing `JWT_SECRET` defaulting to `""` boots a forgeable server. Required means required: refuse to start.
3. **Printing config values on error.** Names and problems only. `SecretStr` makes the honest path the easy path.
4. **Liveness that checks dependencies.** Restarting every copy because Postgres is down makes the outage total. Live = process can answer; ready = can serve.
5. **Closing the pool first.** In-flight requests die mid-query. Readiness off, drain, *then* close — in that order, with a deadline.

## Check your understanding
<!-- bite: da665b79-94dd-4278-95e0-f1c01f65d70a -->

Try each one before you open the answer.

1. <!-- q: exact id="313d50ef" answer="2" -->
   The startup refusal in the diagram shows problems with how many settings?

   <details><summary>Answer</summary>

   2 — `jwt_secret` (missing) and `paystack_secret_key` (test key in production). Names and problems are printed; values never are, and `SecretStr` keeps them out of reprs besides.

   </details>

2. <!-- q: open id="5aa61cc4" -->
   Postgres goes down. What do `/livez` and `/readyz` answer, and what does the platform do with each?

   <details><summary>Answer</summary>

   `/livez` stays 200 (the process can answer; restarting it won't fix Postgres, so the platform leaves it). `/readyz` goes 503 (the gateway/Compose stops sending traffic). Cache Redis down, by contrast, leaves readiness at 200 — the app works without it.

   </details>

3. <!-- q: mcq id="f00c02a9" -->
   Why is there no shutdown signal handler calling `sys.exit` in the API's main?

   - [x] Uvicorn drives the lifespan on SIGTERM; the post-`yield` block is the drain, in written order, with graceful completion before exit
   - [ ] Python ignores SIGTERM by default
   - [ ] Signal handlers can't be async
   - [ ] The platform never sends SIGTERM

   <details><summary>Answer</summary>

   Lifespan is the structured shutdown: readiness off, wait, drain gRPC/streams/workers, close clients last, all inside a deadline. A raw signal handler racing uvicorn's own would risk exit-before-drain.

   </details>

4. <!-- q: exact id="3cde722a" answer="5" -->
   During shutdown, readiness flips to 503 and the server still answers for how many seconds before draining starts?

   <details><summary>Answer</summary>

   5 seconds — long enough for the gateway/proxy's readiness checks to notice and stop sending traffic, short enough to fit inside Compose's 30-second grace (Docker's 10-second default would be too short for wait + drain).

   </details>

5. <!-- q: gap id="202f4ebd" answers="SecretStr" -->
   Credential fields in the settings model use ___ so their values never appear in reprs or validation errors.

   <details><summary>Answer</summary>

   `SecretStr` — `get_secret_value()` is the only way out, and it's greppable. The same type that keeps password hashes out of logged reprs (Observability 1) protects config the same way.

   </details>

## Practice
<!-- bite: 0fc95a1d-e5ad-4d93-bf31-f7ed2988e26f -->

1. Replace `os.environ` reads in all three apps with their `Settings` models (`extra="forbid"` on), including one `_FILE` secret each.
2. Add `/livez` + `/readyz` everywhere with the dependency rules above, and restructure each lifespan into the strict shutdown order with a grace deadline.

**Done when** removing `JWT_SECRET` and setting a test Paystack key in production both refuse start-up by name (and print no values); Compose healthchecks go green/red correctly with Postgres and cache Redis killed independently; a deploy under load loses zero requests (in-flight completions in the log); and shutdown with a deliberately hung worker still exits inside the grace period via the deadline.

## Before moving on
<!-- bite: ca209bdd-0b34-4b0f-8faa-ad6f92f4e84d -->

Config now refuses to start wrong, health means two different things on purpose, and stopping is a sequence with a deadline instead of an accident.

Next: who may do what inside the machine — a database user that cannot drop tables, migrations as their own step, and an image built to be small and rarely changed.

**Next:** [[backend/frameworks/fastapi/08-production/086-production-config-and-docker-2|Production Config and Docker 2: Least Power and the Dockerfile]]. A database user that can't drop tables, migrations as their own step, and a small, safe image.

## Related
<!-- bite: 432a42ec-9019-487c-8777-004c020600ce -->

- [[backend/frameworks/fastapi/08-production/084-breaking-it-on-purpose-2|Previous: Breaking It on Purpose 2]]
- [[backend/frameworks/fastapi/06-other-ways-to-talk/055-grpc-2|gRPC 2]] — the `stop(grace=…)` drain this shutdown reuses
- [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]] — the client-IP and header habits the probes must not break

## About this lesson
<!-- bite: e929d1b4-698c-46a9-b0ee-cb05abb57ae1 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]] in FastAPI/pydantic-settings idiom, and not run. Adaptations pinned: configuration is one `pydantic-settings` model per app — chosen aloud over a hand-rolled `os.environ` reader because coercion, required-vs-default discipline, cross-field production sanity (test Paystack key, https public URL) and `_FILE` secret-file support are validation work Pydantic already does everywhere else in this subject — with `SecretStr` for credentials and `extra="forbid"` so typos refuse start-up by name (never values); health is `/livez` (dependency-free) vs `/readyz` (Postgres + queue Redis only — cache Redis excluded by design, per-lesson shutdown flag first) probed by Compose/gateway on the service ports; shutdown is the lifespan's post-`yield` drain in strict order (readiness off + 5 s notice → gRPC `stop(grace=5)` → streams/sockets ended → workers finish current claim → clients/pool last) wrapped in the configured grace deadline, mirroring batch 9's two-server ordering. Live-check risks: pydantic-settings version specifics (`_FILE` resolution spelling, `env_file` handling, list parsing for `allowed_origins`), `SecretStr` behaviour in validation errors, uvicorn lifespan-on-SIGTERM timing, and readiness-probe latency under a saturated loop.
- **Level:** Advanced. Lesson 85, part 1 of 3 on production config and Docker, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers one checked settings model per app (pydantic-settings, `_FILE` secrets, production sanity rules), liveness vs readiness semantics, and a lifespan-ordered polite shutdown inside the platform grace period.
