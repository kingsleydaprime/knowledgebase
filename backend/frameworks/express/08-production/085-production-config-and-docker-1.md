---
id: ecd2fb67-0326-4396-a889-310de65c0b97
---

# Production Config and Docker 1: Config, Health and Shutdown

**Getting ready for production means making the system start the same way everywhere, refuse to start when it's set up wrong, tell the platform when it's healthy, and stop without dropping anyone's request.**

## Before you start
<!-- bite: ac62c8d1-76d9-4679-bdc9-026a240d31cb -->

You should have the observability from [[backend/frameworks/express/08-production/077-observability-3|Observability 3]].

After this lesson you will be able to:

1. Load and check every setting at start-up with zod, and refuse to start with a clear list of what's wrong.
2. Add liveness and readiness health checks, and say what each is for.
3. Shut down politely: stop taking new work, finish what's in flight, close connections, exit.

## What getting ready for production means
<!-- bite: 35ecaf8b-e69e-4e4c-9584-00cc847e6850 -->

Mama Put starts from four terminals and a pile of `docker run` commands, and a missing Paystack key goes unnoticed until the first customer pays. So how does an app check itself before it opens, tell the platform it's healthy, and close without dropping anyone? **Docker packs each service with exactly what it needs into an image, and Docker Compose starts the whole system, every service and database, with one command.** Up to now Mama Put has run in four terminals with hand-typed `docker run` commands. These three lessons make it something you could hand to a server.

This is part 1 of 3, on the app itself: settings checked once, health checks, and a polite shutdown. Part 2 limits the database user and writes the Dockerfile. Part 3 starts everything with Docker Compose.

## Where we stopped
<!-- bite: c22b3d31-36e3-4f84-b8cb-41f4ab43d6db -->

Count how Mama Put starts today:

1. `docker run` for Postgres, two Redis servers, Jaeger, Prometheus, each typed from a lesson.
2. `npm run migrate -w api`.
3. Three terminals: `npm run dev -w api`, `npm run worker -w api`, `npm run dev -w notifications`.
4. Settings in three `.env` files. If `PAYSTACK_SECRET_KEY` is missing, nobody knows until the first customer pays and the webhook check fails, quietly, for every payment.

And when you stop it, Ctrl+C kills each program in the middle of whatever it was doing.

That's a laptop setup. A server needs: one way to start everything, settings checked before the first request, the platform knowing which containers are healthy, and stops that lose nothing.

## Think of it like this
<!-- bite: 0c78e0b6-c9d8-49ca-bafd-cf592ab9add3 -->

Before Mama opens in the morning, she checks: gas? rice? oil? change for customers? If the gas is out, she doesn't open and *then* discover it when the first customer orders. She checks first, and if something's missing she says exactly what.

At closing time, she doesn't throw the last customers out mid-meal. She turns the sign to "closed" so nobody new comes in, lets the people eating finish, then locks up.

And everything for the stall packs into one cart, the same way every day, so her sister can set up an identical stall across town.

The morning check is config validation. The sign is readiness. Letting people finish is graceful shutdown. The cart is a Docker image.

**Where the picture stops working.** Mama's sister can improvise if one pot is missing. A container can't: it has exactly what the image put in it, nothing more. That's the point. "Works on my machine" stops being a thing, because every machine runs the same cart.

## Terms used in this lesson
<!-- bite: 8d7f9aa4-c23a-4064-940e-aceaaa1a3f22 -->

1. **Configuration**: This is everything that differs between places the app runs (addresses, keys, limits) and so lives outside the code.
2. **Fail fast**: This means stopping at start-up, loudly, when something is wrong, instead of starting and failing later in a confusing way.
3. **Liveness check**: This answers "is this process alive, or stuck?". If it fails, the platform restarts the container.
4. **Readiness check**: This answers "should this process get traffic right now?". If it fails, the platform stops sending it requests, but doesn't restart it.
5. **Graceful shutdown**: This is stopping in order: refuse new work, finish current work, close connections, exit.

## Step 1: config, checked once
<!-- bite: 602802f9-6c15-49bf-8091-a80472cdf7dd -->

Every service reads `process.env` in a dozen places today: `process.env.DATABASE_URL!` here, `process.env.STAFF_KEY ?? ""` there (Data with PostgreSQL 2 promised this lesson would fix that). Replace them all with **one** file that reads every setting, checks it, and gives the rest of the code a typed object.

`api/src/config.ts`:

```ts
import { z } from "zod";

const list = z
  .string()
  .transform((value) => value.split(",").map((item) => item.trim()).filter(Boolean));

const Config = z
  .object({
    NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
    PORT: z.coerce.number().int().min(1).max(65535).default(3000),
    GRPC_ADDRESS: z.string().default("0.0.0.0:50051"),
    METRICS_PORT: z.coerce.number().int().default(9464),
    LOG_LEVEL: z.enum(["debug", "info", "warn", "error"]).default("info"),

    DATABASE_URL: z.url(),
    QUEUE_REDIS_URL: z.url(),
    CACHE_REDIS_URL: z.url(),

    PUBLIC_URL: z.url(),
    ALLOWED_ORIGINS: list.pipe(z.array(z.url()).min(1)),
    TRUST_PROXY_HOPS: z.coerce.number().int().min(0).max(3).default(0),

    JWT_SECRET: z.string().min(32, "must be at least 32 characters"),
    PAYSTACK_SECRET_KEY: z.string().regex(/^sk_(test|live)_/, "must be a Paystack secret key"),
    DELIVERY_WEBHOOK_URL: z.url(),
    DELIVERY_WEBHOOK_SECRET: z.string().min(32),
    SERVICE_PUBLIC_KEYS: z.string().transform((text, ctx) => {
      try {
        return z.record(z.string(), z.string()).parse(JSON.parse(text));
      } catch {
        ctx.addIssue({ code: "custom", message: "must be JSON like {\"notifications\": \"-----BEGIN PUBLIC KEY-----...\"}" });
        return z.NEVER;
      }
    }),

    AUTH_ISSUER: z.url(),
    AUTH_JWKS_URL: z.url(),
    MCP_RESOURCE_URL: z.url(),

    PHOTOS_DIR: z.string().default("uploads/photos"),
    SHUTDOWN_GRACE_MS: z.coerce.number().int().default(20_000),
  })
  .superRefine((config, ctx) => {
    if (config.NODE_ENV === "production") {
      if (config.PAYSTACK_SECRET_KEY.startsWith("sk_test_")) {
        ctx.addIssue({ code: "custom", path: ["PAYSTACK_SECRET_KEY"], message: "is a TEST key in production" });
      }
      if (!config.PUBLIC_URL.startsWith("https://")) {
        ctx.addIssue({ code: "custom", path: ["PUBLIC_URL"], message: "must be https in production" });
      }
    }
  });

export type Config = z.infer<typeof Config>;

export function loadConfig(env: NodeJS.ProcessEnv = process.env): Config {
  const result = Config.safeParse(env);
  if (!result.success) {
    console.error("Mama Put API can't start. These settings are wrong or missing:");
    for (const issue of result.error.issues) {
      console.error(`  ${issue.path.join(".") || "(config)"}: ${issue.message}`);
    }
    process.exit(1);
  }
  return result.data;
}
```

Start the API with `JWT_SECRET` missing and a test Paystack key in production, and it refuses, in plain words:

```text
Mama Put API can't start. These settings are wrong or missing:
  JWT_SECRET: Invalid input: expected string, received undefined
  PAYSTACK_SECRET_KEY: is a TEST key in production
```

## Seeing the config refuse to start
<!-- bite: f09abf7a-86d2-472d-8f88-ea49bcdf7bf7 -->

One environment with two mistakes in it, and what `loadConfig` does with it.

![An environment with NODE_ENV production, no JWT_SECRET and a test Paystack key goes through the Config schema; the schema finds JWT_SECRET missing and superRefine finds a test key in production, so the API prints those two setting names and problems, never their values, and exits with code 1 before taking a single request](../../../images/ex-config-check.svg)

## Step 1: rules worth keeping
<!-- bite: 7cab3214-bc0e-42f8-a93d-cb2ec7f16138 -->

The config file is short, but it follows five rules, and they matter more than the code.

1. **One place reads the environment.** `server.ts` calls `loadConfig()` first thing and passes pieces of `config` down as dependencies. No other file touches `process.env`. Tests build a config object directly.
2. **Coerce what arrives as text.** Environment values are always strings. `z.coerce.number()` turns `"3000"` into `3000`, and fails on `"three thousand"`.
3. **Defaults only for things that are safe to default.** A port, a log level: yes. A secret, a database address: never. A missing secret must stop the app.
4. **Print what's wrong, never the values.** The error lists setting names and problems. Printing `JWT_SECRET=...` into logs would leak the secret this check is protecting.
5. **Check combinations**, with `superRefine`: a test key in production, plain `http` for the public URL. Those are the expensive mistakes.

`QUEUE_REDIS_URL` is Background Jobs and Queues 1's `REDIS_URL`, renamed now that there are two Redis servers and a name should say which. `TRUST_PROXY_HOPS` is Security 1's `app.set("trust proxy", ...)`, now set per environment: 0 on a laptop, 1 behind one proxy in production. `ALLOWED_ORIGINS` is Security 1's CORS list, which differs between staging and production.

Notifications gets its own `config.ts` with its own settings. Each service checks only what *it* needs.

**Where do the values come from?** On a laptop, `.env` files (never committed; `.env.example` is, with every setting and no real values). In production, from the platform's secret storage, given to the container as environment variables or files. [[devops/06-secret-management/index|Secret Management]] covers the options. The app doesn't care: it reads the environment, checks it, and starts or refuses.

## Step 2: health checks
<!-- bite: eaae2c60-9596-46d5-8ecf-74a5f79dc050 -->

Two questions, two routes. They sound alike and are used very differently.

```ts
// api/src/health.ts
export function createHealthRoutes(deps: { pool: pg.Pool; queueRedis: Redis; isShuttingDown: () => boolean }) {
  const router = express.Router();

  // Is the process alive? Cheap, no dependencies.
  router.get("/live", (_req, res) => res.json({ status: "ok" }));

  // Should we get traffic? Check what we can't work without.
  router.get("/ready", async (_req, res) => {
    if (deps.isShuttingDown()) return res.status(503).json({ status: "shutting-down" });
    const checks = await Promise.allSettled([
      withTimeout(deps.pool.query("SELECT 1"), 1000),
      withTimeout(deps.queueRedis.ping(), 1000),
    ]);
    const ok = checks.every((check) => check.status === "fulfilled");
    res.status(ok ? 200 : 503).json({ status: ok ? "ready" : "not-ready" });
  });

  return router;
}
```

mounted at `/health`, before the rate limits and auth.

1. **Liveness doesn't check the database.** If Postgres is down, restarting the API won't fix Postgres; it'll just restart every API container, over and over, at the worst time. Liveness asks only "is this process able to answer at all?". It fails when the process is truly stuck, and a restart is the right medicine.
2. **Readiness checks what we can't serve without**: Postgres and the queue Redis. Not the **cache** Redis: Caching with Redis 1 made the app work without it, so a dead cache must not take the API out of service.
3. **Every check has a short timeout.** A health check that hangs is worse than one that fails.
4. **The answers say little.** `ready` or `not-ready`, no error messages, no versions. These routes are reachable, and they shouldn't tell strangers what you run.
5. **Readiness turns false during shutdown**, which is the first step of a polite shutdown (step 3).

## Seeing liveness and readiness
<!-- bite: 927c0194-c6ff-4313-b121-828c632ab8ed -->

What each check answers when different things go wrong, and what the platform does about it.

![With everything up, live and ready are both 200; with Postgres down, live stays 200 and ready is 503, so the platform stops sending traffic but doesn't restart the container; with the queue Redis down, ready is 503; with only the cache Redis down, ready stays 200 because the app works without it; while shutting down, ready is 503](../../../images/ex-health.svg)

## Step 3: stopping politely
<!-- bite: f0b911d6-1689-42f7-a585-fc6ae6cb4e3d -->

When a new version is deployed, the platform sends each old container `SIGTERM`, waits a while (the grace period), and then kills it. Use that time well. Background Jobs and Queues 1 did this for the worker; now the API, which has more to close: HTTP connections, SSE streams, the gRPC server, two Redis clients, a database pool.

At the end of `api/src/server.ts`:

```ts
let shuttingDown = false;

async function shutdown(signal: string) {
  if (shuttingDown) return;
  shuttingDown = true;
  logger.info({ signal }, "shutting down");

  // If anything hangs, don't hang forever.
  setTimeout(() => {
    logger.error("shutdown took too long, exiting anyway");
    process.exit(1);
  }, config.SHUTDOWN_GRACE_MS).unref();

  // 1. Readiness is now 503. Give the proxy a moment to notice and stop sending us traffic.
  await sleep(5_000);

  // 2. Stop accepting connections; let in-flight requests finish.
  const httpClosed = new Promise<void>((resolve) => httpServer.close(() => resolve()));
  httpServer.closeIdleConnections();
  kitchenStreams.endAll();            // Real-time Updates 2: screens reconnect to a healthy server

  // 3. The gRPC server: finish current calls, refuse new ones.
  const grpcClosed = new Promise<void>((resolve) => grpcServer.tryShutdown(() => resolve()));

  await Promise.all([httpClosed, grpcClosed]);

  // 4. Only now close what requests were using.
  await Promise.allSettled([queueRedis.quit(), cacheRedis.quit(), kitchenEvents.close(), pool.end()]);

  logger.info("bye");
  process.exit(0);
}

process.on("SIGTERM", () => shutdown("SIGTERM"));
process.on("SIGINT", () => shutdown("SIGINT"));
```

The order is the whole point:

1. **Say "not ready" first, and wait.** The proxy checks readiness every few seconds. Until it notices, it may still send us requests; if we'd already stopped listening, those requests would fail. Five seconds of saying "don't send me more" while still answering is what makes deploys invisible to customers.
2. **Stop listening, finish what's in flight.** `server.close()` stops new connections and calls back when the current ones end. `closeIdleConnections()` closes kept-alive connections that aren't doing anything, which would otherwise keep `close()` waiting. SSE streams never end by themselves, so we end them.
3. **Close the database and Redis last.** Requests still finishing need them.
4. **A deadline for the whole thing.** `unref()` means the timer itself won't keep the process alive. If something hangs, we exit anyway, before the platform's kill.

The grace period must be longer than this: Docker's default is 10 seconds, which is too short for 5 seconds of waiting plus finishing requests. Compose sets it to 30.

## Seeing a polite shutdown
<!-- bite: 78dce79c-f17a-46b9-b5f6-947850363c05 -->

The API's shutdown on a timeline, inside the time the platform allows.

![SIGTERM at 0 s turns readiness to 503; the API keeps answering for 5 seconds while the proxy notices; then it stops listening, ends the SSE streams and lets HTTP and gRPC calls finish; then it closes Redis and Postgres and exits; its own deadline is 20 seconds, inside Compose's 30-second grace period, while Docker's default 10 seconds would be too short](../../../images/ex-shutdown.svg)

## The TypeScript in this lesson
<!-- bite: b15a3923-42c3-4717-83b4-e72c0028f218 -->

1. **`z.coerce.number()`**: Converts the input with `Number(...)` before checking it, so the text `"3000"` becomes `3000`.
2. **`.transform((value) => value.split(",")...)`** then **`.pipe(z.array(z.url()).min(1))`**: `transform` changes the value; `pipe` sends the changed value into another schema to check it. Together: "a comma-separated string that must become at least one valid URL".
3. **`ctx.addIssue(...)` and `return z.NEVER`**: Inside a `transform` or `superRefine`, `ctx.addIssue` reports a problem. `z.NEVER` is a value of type `never`, returned after reporting, so TypeScript knows nothing useful comes out.
4. **`.superRefine((config, ctx) => {...})`**: A check that runs after the whole object passes, so it can compare fields with each other.
5. **`z.record(z.string(), z.string())`**: An object with any string keys and string values, like `{ "notifications": "-----BEGIN..." }`.

## The TypeScript in this lesson, continued
<!-- bite: 3316d7f8-f5fd-4903-a0f0-fc2b9f8335b7 -->

The rest of the TypeScript this lesson used.

6. **`env: NodeJS.ProcessEnv = process.env`**: The parameter's type is Node's type for environment variables, and it defaults to the real environment. Tests pass their own object instead.
7. **`issue.path.join(".") || "(config)"`**: Each issue's path is a list like `["PAYSTACK_SECRET_KEY"]`. `||` gives a fallback label when the path is empty.
8. **`Promise.allSettled([...])`**: Like `Promise.all`, but waits for every promise to finish whether it succeeds or fails, and tells you which did which. Right for health checks and shutdown, where one failure shouldn't stop us looking at the others.
9. **`setTimeout(...).unref()`**: `unref()` tells Node this timer alone shouldn't keep the program running. If everything else closes, Node exits without waiting for it.
10. **`new Promise<void>((resolve) => httpServer.close(() => resolve()))`**: Turns a callback into something we can `await`, as in gRPC 1.

## Your project so far
<!-- bite: 23eb40ed-915f-4722-988a-66966afacefb -->

```text
mama-put/
├── api/
│   ├── .env.example                      ← every setting, no real values
│   └── src/
│       ├── config.ts                     ← NEW: every setting, checked; fails fast with a clear list
│       ├── health.ts                     ← NEW: /health/live, /health/ready (db + queue redis; not cache)
│       ├── server.ts                     ← loadConfig first; graceful shutdown in order
│       ├── worker.ts                     ← loadConfig; shutdown from Background Jobs and Queues 1
│       └── ...                           ← no file reads process.env any more
└── notifications/
    └── src/config.ts · src/health.ts     ← NEW: its own settings and checks
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b9cdda80-056b-460d-b29b-95b2db91ec66 -->

1. **Reading `process.env` all over the code.** Missing settings fail later, somewhere confusing. One config file, checked at start-up.
2. **Defaults for secrets.** `JWT_SECRET ?? "dev-secret"` ships to production one day. Secrets have no defaults.
3. **Printing config values in errors or logs.** That's how secrets leak. Print names and problems.
4. **Liveness that checks the database.** Postgres goes down, and the platform restarts every app container in a loop.
5. **A dead cache making the app "not ready".** It was built to work without it.
6. **Stopping without waiting.** Requests sent before the proxy noticed fail. Say "not ready", wait, then close.

## Check your understanding
<!-- bite: 6e0b743b-8e2e-4d43-a3c9-c82fe2db4257 -->

Try each one before you open the answer.

1. <!-- q: open id="3fded803" -->
   Why does `loadConfig` stop the program instead of logging a warning and carrying on?

   <details><summary>Answer</summary>

   Because a wrongly configured app that starts anyway fails later, in confusing ways, often with real customers: payments that never verify, logins that never work. Refusing to start, with a list of exactly what's wrong, turns a mysterious outage into a two-minute fix before anyone is affected.

   </details>

2. <!-- q: open id="111283cb" -->
   Postgres goes down for a minute. What should liveness and readiness say, and why?

   <details><summary>Answer</summary>

   Liveness: still OK, because the process is fine and restarting it won't fix Postgres. Readiness: not ready (503), because without Postgres we can't serve requests, so the proxy should send traffic elsewhere (or show an error page) until it's back.

   </details>

3. <!-- q: open id="d294eda1" -->
   In the shutdown, why do we wait 5 seconds *before* closing the HTTP server?

   <details><summary>Answer</summary>

   The proxy only checks readiness every few seconds. Until it notices we're "not ready", it may still send us requests. If we stopped listening immediately, those would fail. Waiting while answering lets the proxy move traffic away first.

   </details>

4. <!-- q: open id="40df6c42" -->
   Why is the cache Redis left out of the readiness check?

   <details><summary>Answer</summary>

   The app works without the cache (Caching with Redis 1): reads just go to Postgres. Making the cache required for readiness would let a non-essential piece take the whole API out of service.

   </details>

5. <!-- q: mcq id="c82a1eba" -->
   Which of these settings is safe to give a default in `config.ts`?

   - [x] `PORT`
   - [ ] `JWT_SECRET`
   - [ ] `DATABASE_URL`
   - [ ] `PAYSTACK_SECRET_KEY`

   <details><summary>Answer</summary>

   `PORT`: a wrong default port is harmless and obvious. A secret or a database address must never have a default; a missing one must stop the app.

   </details>

6. <!-- q: gap id="fd78b84b" answers="10|ten" -->
   Docker's default grace period between `SIGTERM` and the kill is ___ seconds, too short for 5 seconds of waiting plus finishing requests, so Compose sets it to 30.

   <details><summary>Answer</summary>

   10 seconds.

   </details>

## Practice
<!-- bite: 2b88c54c-21cc-4326-8849-953a8a77d4b1 -->

1. Write `config.ts` for both services, and remove every other use of `process.env`. Add a test that `loadConfig` rejects a test Paystack key in production, without exiting the test runner (make `loadConfig` throw, and let `server.ts` turn that into the exit).
2. Write `health.ts` for notifications: live, and ready when its database and Redis answer.
3. Finish the API's shutdown, including `kitchenStreams.endAll()`. Send requests in a loop and press Ctrl+C: the in-flight ones should finish.

**Done when** a missing secret stops the API with a clear message that names the setting and never prints a value; stopping the cache Redis leaves `/health/ready` at 200; stopping Postgres makes it 503 while `/health/live` stays 200; and stopping the API under a loop of requests fails none that had already started.

## Before moving on
<!-- bite: 5466ba1b-5f35-46ce-8d96-0854920bfd79 -->

The API now checks every setting before it starts, tells the platform whether it's alive and whether it's ready, and stops without dropping a request.

But it still connects to Postgres as `postgres`, which can drop every table, and it still only runs from a terminal on your laptop.

**Next:** [[backend/frameworks/express/08-production/086-production-config-and-docker-2|Production Config and Docker 2: Least Power and the Dockerfile]]. A database user with only the power it needs, migrations as their own step, and each service packed into a small, safe image.

## Related
<!-- bite: 0d23dc6f-b5c4-4f10-ac86-365802c44140 -->

- [[devops/06-secret-management/index|Secret Management]]: where `.env` values should really come from
- [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]]: the worker's polite shutdown, the first time
- [[backend/frameworks/express/08-production/084-breaking-it-on-purpose-2|Previous: Breaking It on Purpose 2]]

## About this lesson
<!-- bite: 35deaaf6-cf03-4c75-b139-a35424c26de1 -->

**Level:** Advanced. Lesson 85, part 1 of 3 on production config and Docker, in [[backend/frameworks/express/index|Express]]. Covers loading every setting once with zod, coercion, safe defaults, cross-field checks with `superRefine`, failing fast without printing values, liveness versus readiness and what each should check, and graceful shutdown in order (not ready, wait, stop listening, finish requests, end streams, stop gRPC, close Redis and Postgres, a hard deadline). Split from the single "Production Config and Docker" lesson on 2026-12-10.
