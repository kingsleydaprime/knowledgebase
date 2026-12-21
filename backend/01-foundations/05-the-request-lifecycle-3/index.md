---
id: b8bd1341-83a3-4750-a9c5-84cf3bc36253
---

# The Request Lifecycle 3: Order Matters

**The order of a backend's middleware decides what each stage can see and what it protects, so the same nine stages in a different order can let password guessers through, break every browser, or turn "slow down" into "we broke".**

## What middleware order decides
<!-- bite: 35dd9d1d-f9a4-41df-adf8-1b5b4881bcca -->

Does it matter which stage runs first? Yes. Each stage only sees what the stages before it let through, so the rate limiter, the CORS check and the login check each protect only what comes after them.

## Why the order matters
<!-- bite: 15e8b279-87ba-4749-8d9f-45a504751da9 -->

In [[backend/01-foundations/03-the-request-lifecycle-1/index|The Request Lifecycle 1]] we saw that each layer of the onion only sees what the layers outside it have done. In [[backend/01-foundations/04-the-request-lifecycle-2/index|The Request Lifecycle 2]] we made each stage honest on its own. Now we put all nine on a real server, Mama Put's, and then put them in the wrong order on purpose, three times, to watch what breaks. We'll also fix the last of Mama Put's bad week: the metrics server that fell over.

## Before you start
<!-- bite: 0e98c0e7-222d-46dc-890b-2153f8fdc00c -->

You should have finished [[backend/01-foundations/04-the-request-lifecycle-2/index|The Request Lifecycle 2]]: you have `server/onion.ts` and `server/boundary.ts`.

After this lesson you will be able to:

1. Put request ids, metrics, error handling, CORS, rate limiting and authentication in the right order, with a reason for each.
2. Name the symptom each wrong order produces.
3. Key metrics by route template, and say what goes wrong when they're keyed by the raw path.
4. Go from a symptom ("works in Postman, fails in the browser") to the stage that causes it.

## Think of it like this
<!-- bite: 93931147-6321-48b8-a948-5164862a7424 -->

At a nightclub door there's a bouncer who checks IDs, which takes a while, and a clicker that counts people. If the clicker is *after* the bouncer, a crowd of people with fake IDs keeps the bouncer busy all night, and the clicker never counts them, because they never got past him. Put the clicker first, and after the hundredth person in a minute, the door just closes, before anyone's ID is checked.

**Where the analogy stops working.** At a club you can see the crowd. On a server, a wrong order often looks fine from where you test it: `curl` from your laptop sails through, while every browser in the world is refused.

## Terms used in this lesson
<!-- bite: 08f2375a-086e-4658-8fb1-dad0a2135274 -->

1. **Request id**: This is a unique label given to a request when it arrives, sent back in a response header and written on every log line, so one request can be followed through the logs. It's also called a correlation id.
2. **Rate limit**: This is a cap on how many requests one caller may make in a time window, such as 5 a second. Over the cap, the answer is 429 Too Many Requests.
3. **CORS (cross-origin resource sharing)**: The letters stand for those words. It's the browser rule that a page from one site may call an API on another only if the API says so in its response headers.
4. **Preflight**: This is the `OPTIONS` request a browser sends before a cross-site request that carries a token, asking whether the real request is allowed. It never carries the token itself.
5. **Route template**: This is the pattern a route matched, such as `/orders/:id`, rather than the actual path, such as `/orders/o12345`.
6. **Cardinality**: In metrics, this is the number of different series, one for each combination of labels. Each series costs memory in the metrics server, forever.

## The right order
<!-- bite: ddec9600-25ac-4264-9c34-4429d10afd08 -->

Here is Mama Put's stack, outermost first:

![The right order for Mama Put's middleware: requestId, metrics, errors, cors, rateLimit, authenticate, then the router; the request id comes before anything can fail, metrics see the final status, the cheap limit comes before costly auth, and CORS answers preflights before auth asks for a token](../../images/bf-right-order.svg)

## Why each position
<!-- bite: 3f7d2579-1230-4535-bcce-08fb51b46791 -->

Each position has a reason:

1. **Request id first.** It must exist before anything can fail, or the failure can't be logged with it.
2. **Metrics outside errors.** Metrics see the *final* status, after an error has become a 404 or a 500.
3. **Errors outside everything that can throw.** Request id and metrics are written so they can't throw; that's what lets them sit outside.
4. **CORS before authentication.** A browser's preflight carries no token, so it must be answered before anything asks for one.
5. **Rate limit before authentication.** A rate limit is a counter. Checking a token is a session lookup or a signature check, the expensive part.

Now let's break three of them and watch.

## Step 1: the whole server
<!-- bite: 2d98cfee-1864-4dd4-a395-716136b2fbf0 -->

Create `server/app.ts`. It uses `compose` from `onion.ts` and everything in `boundary.ts`, and takes the middleware order as a setting, so the tests can pass wrong orders:

```ts
// app.ts — all nine stages served on node:http, with the middleware order as a setting so the tests can put it wrong
// on purpose: a request id on everything, metrics by route template, one error handler, CORS, a rate limit in front
// of authentication, and a router that knows 404 from 405. It uses compose from onion.ts and the boundary pieces
// from boundary.ts, the files you wrote in the last two lessons.
import http, { type IncomingHttpHeaders, type IncomingMessage } from "node:http";
import { randomUUID } from "node:crypto";
import { compose, type Middleware } from "./onion.ts";
import {
  BadRequestError, MethodNotAllowedError, NotFoundError, OutOfStockError, PayloadTooLargeError, TooManyRequestsError,
  UnauthorizedError, parseCreateOrder, seedStore, toHttp, toOrderResponse, toUserResponse, type Order, type User,
} from "./boundary.ts";

// The context every stage reads and writes.
export type Ctx = {
  method: string;
  path: string;
  headers: IncomingHttpHeaders;
  ip: string;
  req?: IncomingMessage; // the body is still unread on here
  requestId: string;
  route?: string; // the template that matched, such as "/orders/:id"
  params: Record<string, string>;
  user?: User;
  status: number;
  body: unknown;
  responseHeaders: Record<string, string>;
};
type Mw = Middleware<Ctx>;

export type State = {
  store: ReturnType<typeof seedStore>;
  series: Map<string, number>; // "GET /orders/:id 200" → how many
  rawPaths: Set<string>; // what the series would be keyed by if we used the raw path
  logs: { requestId: string; message: string }[];
  authChecks: number;
};

// Stage 2, first of all: every request gets an id, echoed on the response and written on every log line.
export const requestId: Mw = async (ctx, next) => {
  const incoming = ctx.headers["x-request-id"];
  ctx.requestId = typeof incoming === "string" && /^[\w-]{1,64}$/.test(incoming) ? incoming : randomUUID(); // never trust it blindly
  ctx.responseHeaders["x-request-id"] = ctx.requestId;
  await next();
};

// Stage 9: count each outcome by route template. In a `finally`, so failures are counted too.
export const metrics = (state: State): Mw => async (ctx, next) => {
  try {
    await next();
  } finally {
    const key = `${ctx.method} ${ctx.route ?? "unmatched"} ${ctx.status}`;
    state.series.set(key, (state.series.get(key) ?? 0) + 1);
    state.rawPaths.add(`${ctx.method} ${ctx.path}`);
  }
};

// Wraps everything that can throw, and turns it into a response. The detail goes to the log, not the client.
export const errors = (state: State): Mw => async (ctx, next) => {
  try {
    await next();
  } catch (err) {
    const mapped = toHttp(err, ctx.requestId);
    if (mapped.status === 500) state.logs.push({ requestId: ctx.requestId, message: (err as Error).stack ?? String(err) });
    ctx.status = mapped.status;
    ctx.body = mapped.body;
    Object.assign(ctx.responseHeaders, mapped.headers);
  }
};

// Answers browsers' preflights. They carry no credentials, so this must come before anything that demands them.
export const cors = (allowedOrigin: string): Mw => async (ctx, next) => {
  if (ctx.headers.origin === allowedOrigin) ctx.responseHeaders["access-control-allow-origin"] = allowedOrigin;
  if (ctx.method === "OPTIONS" && ctx.headers["access-control-request-method"]) {
    Object.assign(ctx.responseHeaders, { "access-control-allow-methods": "GET, POST", "access-control-allow-headers": "authorization, content-type" });
    ctx.status = 204;
    return; // a preflight never reaches auth or the router
  }
  await next();
};

// A fixed window per address: a counter, cheap, so it goes in front of the expensive stages.
export const rateLimit = (limit: number, windowMs: number, now: () => number = Date.now): Mw => {
  const windows = new Map<string, { start: number; count: number }>();
  return async (ctx, next) => {
    const t = now();
    let w = windows.get(ctx.ip);
    if (!w || t - w.start >= windowMs) windows.set(ctx.ip, (w = { start: t, count: 0 }));
    if (++w.count > limit) throw new TooManyRequestsError();
    await next();
  };
};

// Stage 4a: every path needs a valid bearer token except the public ones.
export const authenticate = (state: State, publicPaths: string[]): Mw => async (ctx, next) => {
  if (!publicPaths.includes(ctx.path)) {
    state.authChecks++; // in real life a session lookup or a signature check: the expensive part
    const token = /^Bearer (\S+)$/.exec(ctx.headers.authorization ?? "")?.[1];
    ctx.user = token ? state.store.users.get(token) : undefined;
    if (!ctx.user) throw new UnauthorizedError();
  }
  await next();
};

// Stage 3: find the route. A path that exists under another method is a 405, not a 404.
type Route = { method: string; template: string; handle: (ctx: Ctx) => Promise<void> };

function match(template: string, path: string): Record<string, string> | undefined {
  const want = template.split("/");
  const got = path.split("/");
  if (want.length !== got.length) return undefined;
  const params: Record<string, string> = {};
  for (let i = 0; i < want.length; i++) {
    if (want[i].startsWith(":")) params[want[i].slice(1)] = decodeURIComponent(got[i]);
    else if (want[i] !== got[i]) return undefined;
  }
  return params;
}

export const router = (routes: Route[]): Mw => async (ctx) => {
  const candidates = routes.flatMap((r) => {
    const params = match(r.template, ctx.path);
    return params ? [{ route: r, params }] : [];
  });
  if (candidates.length === 0) throw new NotFoundError();
  const hit = candidates.find((c) => c.route.method === ctx.method);
  if (!hit) throw new MethodNotAllowedError(candidates.map((c) => c.route.method));
  ctx.route = hit.route.template;
  ctx.params = hit.params;
  await hit.route.handle(ctx);
};

// Reads the body, refusing more than `limit` bytes: by the declared length if there is one, by counting if not.
export async function readJson(ctx: Ctx, limit: number): Promise<unknown> {
  if (Number(ctx.headers["content-length"] ?? 0) > limit) throw new PayloadTooLargeError();
  let size = 0;
  const chunks: Buffer[] = [];
  for await (const chunk of ctx.req ?? []) {
    size += chunk.length;
    if (size > limit) throw new PayloadTooLargeError();
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString("utf8"));
  } catch {
    throw new BadRequestError("body is not valid JSON");
  }
}

// Stage 6: Mama Put's handlers.
function routes(state: State, bodyLimit: number): Route[] {
  const { store } = state;
  const reply = (ctx: Ctx, status: number, body: unknown) => void Object.assign(ctx, { status, body });
  return [
    { method: "GET", template: "/health", handle: async (ctx) => reply(ctx, 200, { status: "ok" }) },
    { method: "GET", template: "/me", handle: async (ctx) => reply(ctx, 200, toUserResponse(ctx.user!)) },
    {
      method: "GET", template: "/orders/:id",
      handle: async (ctx) => {
        const order = store.findOwned(ctx.params.id, ctx.user!.id);
        if (!order) throw new NotFoundError();
        reply(ctx, 200, toOrderResponse(order));
      },
    },
    {
      method: "POST", template: "/orders",
      handle: async (ctx) => {
        const input = parseCreateOrder(await readJson(ctx, bodyLimit)); // past this line, input is trusted and typed
        const left = store.stock.get(input.dish);
        if (left === undefined) throw new NotFoundError();
        if (left < input.plates) throw new OutOfStockError();
        store.stock.set(input.dish, left - input.plates);
        const order: Order = { id: `o${store.orders.size + 1}`, customerId: ctx.user!.id, ...input, status: "placed", internalNotes: "" };
        store.orders.set(order.id, order);
        reply(ctx, 201, toOrderResponse(order));
      },
    },
    {
      method: "GET", template: "/boom",
      handle: async () => {
        throw new Error("connect ECONNREFUSED db.internal:5432 as mamaput_admin"); // the kind of detail that must not leak
      },
    },
  ];
}

export const ALLOWED_ORIGIN = "https://mamaput.example";
type Parts = Record<"requestId" | "metrics" | "errors" | "cors" | "rateLimit" | "authenticate", Mw>;
export type Options = {
  rateLimit?: number; // requests per second per address
  bodyLimit?: number; // bytes
  stack?: (p: Parts) => Mw[]; // the middleware order: the default is the right one
};

export async function startApp(options: Options = {}) {
  const state: State = { store: seedStore(), series: new Map(), rawPaths: new Set(), logs: [], authChecks: 0 };
  const parts: Parts = {
    requestId,
    metrics: metrics(state),
    errors: errors(state),
    cors: cors(ALLOWED_ORIGIN),
    rateLimit: rateLimit(options.rateLimit ?? 1000, 1000),
    authenticate: authenticate(state, ["/health"]),
  };
  const order = options.stack ?? ((p: Parts) => [p.requestId, p.metrics, p.errors, p.cors, p.rateLimit, p.authenticate]);
  const app = compose<Ctx>([...order(parts), router(routes(state, options.bodyLimit ?? 1024))]);

  // Stage 1: node:http has parsed the request line and headers; build the context and run the stack.
  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url ?? "/", "http://localhost");
    const ctx: Ctx = {
      method: req.method ?? "GET", path: url.pathname, headers: req.headers, ip: req.socket.remoteAddress ?? "", req,
      requestId: "", params: {}, status: 404, body: null, responseHeaders: {},
    };
    try {
      await app(ctx);
    } catch {
      Object.assign(ctx, { status: 500, body: { error: "internal error" } }); // the last resort, if errors sits too far in
    }
    const body = ctx.body === null ? "" : JSON.stringify(ctx.body);
    res.writeHead(ctx.status, { ...ctx.responseHeaders, ...(body ? { "content-type": "application/json" } : {}) });
    res.end(body);
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address() as { port: number };
  return {
    url: `http://127.0.0.1:${port}`,
    state,
    close: () => new Promise<void>((resolve) => {
      server.closeAllConnections();
      server.close(() => resolve());
    }),
  };
}
```

Two things to notice. The router records `ctx.route`, the template that matched, for metrics. And the server's own `catch` around `app(ctx)` is a last resort: if a stack puts `errors` too far in, something can escape it.

**Done when** `server/app.ts` exists and the first two tests pass: a placed order and every error status, end to end.

## Step 2: auth before the rate limit
<!-- bite: 81e86948-20e7-4401-beea-2f9cd8fb7f4f -->

The limit is 5 a second. A script sends 8 requests with guessed tokens. Predict the statuses, and how many token checks run, in each order.

<details><summary>What you should see</summary>

Limit first: `401 401 401 401 401 429 429 429`, and **5** token checks. Three guesses never reached the expensive check. Auth first: eight `401`s and **8** checks, because a failed guess throws in `authenticate` before it ever reaches the limit, so the limit never counts it. A password-guessing script is never slowed down at all.

</details>

![Eight wrong tokens with a limit of 5 a second: with the rate limit first, five 401s then three 429s and 5 token checks; with auth first, eight 401s and 8 token checks](../../images/bf-rate-before-auth.svg)

**Done when** the rate-limit test passes.

## Step 3: auth before CORS
<!-- bite: 43828605-b27d-4316-a5f3-b3cf8595efdd -->

Mama Put's web app at `mamaput.example` sends `POST /orders` with an `Authorization` header. Because it's cross-site and carries a token, the browser first sends a preflight: `OPTIONS /orders`, with no token. Predict what happens when `authenticate` sits in front of `cors`.

<details><summary>What you should see</summary>

The preflight gets `401`, with no CORS headers, so the browser never sends the real `POST`, and the web app fails. From Postman or `curl`, which don't send preflights, the same `POST` succeeds. This is the first thing to check in every "works in Postman, fails in the browser" report.

</details>

![The browser sends OPTIONS /orders with no token, because preflights never carry one, and gets 401 from auth with no CORS headers; the browser never sends the POST, while curl, which sends no preflight, sees everything working](../../images/bf-cors-preflight.svg)

**Done when** the CORS test passes.

## Step 4: errors inside the rate limiter
<!-- bite: 0065a157-9c02-4927-9907-8ad85a4b7776 -->

Now the error handler moves inside the limiter: `[requestId, metrics, cors, rateLimit, errors, authenticate]`. The limit is 1 a second, and Ada sends two requests. Predict the second answer.

<details><summary>What you should see</summary>

`500`, not `429`. The limiter throws `TooManyRequestsError` *outside* the error handler, so nothing maps it, and it escapes the whole stack to the server's last-resort `catch`. Ada's app, which should have been told to wait, is told the server broke, and it will probably retry at once.

</details>

**Done when** the test sees 200 then 500.

## Metrics by template, logs by request id
<!-- bite: 56db2ae8-3a3b-431e-ab72-74f3e353c3de -->

Record **status, route template and duration** for every request. Use the template (`GET /orders/:id`), never the raw path (`GET /orders/o12345`). In the lab, twenty different order ids make **2** series, one for 200 (Ada's `o1`) and one for 404. Keyed by raw path they'd make **20**, and in production a new series for every order, every customer, every search. Each series is memory in Prometheus or Datadog, kept forever, so keying by raw path is how a dashboard takes the metrics server down, and how the bill grows.

![Twenty order ids: keyed by raw path they make 20 series, one per id, growing forever; keyed by route template they make 2 series, GET /orders/:id 200 with 1 request and GET /orders/:id 404 with 19](../../images/bf-cardinality.svg)

## Unmatched paths and request ids
<!-- bite: b29969ea-1482-4224-8109-6fff78170fa2 -->

The router sets `ctx.route` to the template that matched, and a request that matched nothing is recorded as `unmatched`. Without that, a scanner trying ten thousand random paths makes ten thousand series.

The request id goes the other way: on every log line, never on a metric. It's how you find one request in the logs; it would be a new series per request in metrics. Notice too that `requestId` keeps an id sent by a proxy in front only if it looks sane (letters, digits and dashes, at most 64), because it ends up in your logs; anything else is replaced with a fresh one.

**Lab:** these files are in `labs/typescript/` beside this lesson, with copies of `onion.ts` and `boundary.ts`. From the vault root, `python3 labs/run.py the-request-lifecycle-3/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** all seven tests pass.

## Where requests actually go wrong
<!-- bite: 88c0e99c-95b5-4fda-bd8c-d60e84c42a4f -->

When something's wrong, start from the symptom and find its stage:

| Symptom | Stage | Cause |
|---|---|---|
| Works in Postman, fails in the browser | 2 | CORS: the preflight blocked, often by auth in front of it |
| Large uploads fail | 1 | a body size limit, here or in a proxy in front |
| Extra fields reach the database | 5 | no allowlist: mass assignment |
| Customers can read each other's records | 4 | ownership not checked in the query: IDOR |
| Password hash in a response | 7 | returning the record instead of a response shape |
| Every error is a 500 | 8 | errors not mapped, or the error handler not outermost |
| Stack traces in responses | 8 | the framework's development error page left on |
| Logs can't be followed across a request | 2 | no request id, or given after something already logged |
| Metrics server overloaded | 9 | metrics keyed by raw path |
| One slow route makes every route slow | 6 | blocking the event loop, or the connection pool → [[backend/01-foundations/07-runtime-and-concurrency-models-2/index\|Runtime and Concurrency Models 2]] |

## Check your understanding
<!-- bite: 343f8ef3-6485-4c2e-afdf-b1c108989882 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3ca79ff9" -->
   A login route has a limit of 10 a minute per address, placed after the middleware that checks the password. An attacker sends 1,000 wrong passwords in a minute. How many does the limit stop?

   - [ ] 990
   - [ ] 10
   - [x] none, because each wrong password is refused before it reaches the limit
   - [ ] all 1,000

   <details><summary>Answer</summary>

   A failed check throws before the request reaches the limiter, so the limiter never counts it. Put the limit first.

   </details>

2. <!-- q: exact id="ab17dcbe" answer="3" -->
   A metrics middleware keys by route template and status. A server gets `GET /dishes/:id` for 50 different ids (all found), and `GET /dishes/:id` for 7 ids that don't exist, and one `GET /nowhere`. How many series does it create?

   <details><summary>Answer</summary>

   3: `GET /dishes/:id 200`, `GET /dishes/:id 404`, and `GET unmatched 404`.

   </details>

3. <!-- q: mcq id="c9ce1a25" -->
   A web app gets errors on every cross-site `POST`, but the same request from `curl` works. What's the most likely cause?

   - [ ] the database is down
   - [x] the browser's preflight is refused, often by auth running before CORS
   - [ ] `curl` uses a different port
   - [ ] the body is too large

   <details><summary>Answer</summary>

   Browsers send a preflight with no token; `curl` doesn't send preflights at all. If auth answers the preflight with 401, only browsers are affected.

   </details>

4. <!-- q: gap id="acf83ac3" answers="request id|requestId;errors|error handler" -->
   The ___ middleware goes first, so every failure can be logged with it, and metrics go outside the ___ middleware, so they see the final status.

   <details><summary>Answer</summary>

   Request id; errors (the error handler).

   </details>

5. <!-- q: open id="6a010a3c" -->
   A client goes over the rate limit and gets a 500 instead of a 429. Explain the likely cause from the order of the middleware, and why it matters to the client.

   <details><summary>Answer</summary>

   The error handler sits inside the rate limiter, so the limiter's "too many requests" error is thrown outside it, isn't mapped, and escapes to a last-resort 500. It matters because 429 (with `Retry-After`) tells a client to wait, while 500 says the server broke, and many clients retry a 500 at once, adding even more load.

   </details>

## Your turn
<!-- bite: 989404fd-0d4a-403c-b7aa-28d934325643 -->

On your own, without the lab: add a `timing` middleware that records each request's duration by template in a `Map<string, number[]>`, and a `GET /metrics` route that returns, for each template, the count and the slowest duration. Then decide where `timing` goes in the stack, and where `/metrics` should be allowed without a token.

<details><summary>What you should see</summary>

`timing` goes next to `metrics`, outside `errors`, and records in a `finally`, so failures are timed with their final status. `/metrics` joins `/health` in the public list only if it's served on an internal port or network; on the public internet it gives away traffic and error counts, so it needs its own credential. And `/metrics` itself should be left out of what it measures, or keep its own series, so scraping it every 15 seconds doesn't drown the real routes.

</details>

**Done when** `GET /metrics` shows `GET /orders/:id` with its slowest time, and a failed request appears in it too.

## Before moving on
<!-- bite: 92fec5fa-6715-4621-8172-7fd71910c3f4 -->

You can put the stages in order with a reason for each, name what each wrong order breaks, key metrics by template, and go from a symptom to its stage.

**Recap of all three parts.** A request passes nine stages: accept and parse, global middleware, routing, authentication and authorisation, validation, the handler, serialisation, error mapping, and response middleware. Middleware is an onion, so the error handler goes outermost and anything that must run on failure uses `finally`. Parse input into types, check ownership in the query, list the fields that may leave, and map errors in one table that keeps detail in the log. Order matters: request id first, metrics outside errors, CORS and the rate limit before authentication. Metrics by template, logs by request id.

The last row of the symptom table, "one slow route makes every route slow", isn't about order. It's about *how* the handler runs, and that depends on your runtime. [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models 1]] starts there.

## Related
<!-- bite: 630883f3-1732-467a-9b97-50be16ca4500 -->

- [[backend/03-api-engineering/index|03. API Engineering]]: rate limiting in depth.
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS 1]]: CORS in depth.
- [[backend/14-production-engineering/index|14. Production Engineering]]: metrics, logs and tracing.
- [[cybersecurity/04-web-security/index|Web security]]: the attacks each stage defends against.

## About this lesson
<!-- bite: eea67aea-1c1a-41d7-8d28-65ea77eeeb18 -->

- **Not run yet:** the lab hasn't been run, so the outputs here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet". Its tests are the earlier, run lab's, on Mama Put's data.
- **Level:** intermediate. Backend section 01, part 3 of 3 on the request lifecycle.
- **Checked (once run):** the lab asserts a placed order's response has no customer or notes and stock drops to 1; Bola's order and a missing one look the same; 401, 404, 405 with `Allow: POST`, 400, 422, 413 and 409 end to end; a 500 with only the request id, its detail in the log; a sane request id kept and a 500-character one replaced; 5 token checks with the limit first and 8 with auth first; a preflight answered 204 in the right order and 401 in the wrong one; 200 then 500 with errors inside the limiter; and 2 series for 20 ids.
- **History:** split on 2026-12-01 from sections 7 to 10 of the August 2026 lesson "The Request Lifecycle".
