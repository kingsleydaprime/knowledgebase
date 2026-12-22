---
id: 79ae84f7-4a06-4108-9b7c-2d2b23e04f51
---

# Observability 1: Logs You Can Search

**Observability is how well you can tell what your running system is doing, and why, from the outside, without changing its code or stopping it.**

## Before you start
<!-- bite: 6ac7397c-648e-41bc-9070-da542ec37dc2 -->

You should have both services and the safe calls between them from [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|Calling Other Services Safely 3]], and the gateway, the delivery saga and the kitchen board up to [[backend/frameworks/express/07-more-than-one-service/074-cqrs-2|CQRS 2]].

After this lesson you will be able to:

1. Replace `console.log` with structured JSON logs from pino, with request ids, levels, and secrets hidden.
2. Carry one id through HTTP, gRPC and events, so one order can be followed across services.
3. Decide what's worth logging, and what must never be logged.

## What observability is
<!-- bite: 2d75c0cb-3fcb-4917-95b7-63faad947c84 -->

Mama Put is now three processes, two Redis servers and a stream. When Bayo phones to say he paid and got no receipt, where do you even look? First, logs a machine can search. **You get it from three kinds of signal: logs (what happened, one event at a time), metrics (numbers over time), and traces (the path of one request through every service it touched).** Tests tell you the code was right before it shipped. Observability tells you what it's doing *now*, with real customers, at 12:40 on a Friday.

This is part 1 of 3, on logs: structured lines from pino, one id that follows a request across services, and what to log. Part 2 adds metrics, and part 3 adds traces and alerts.

## Where we stopped
<!-- bite: c53f0358-de90-424b-b47f-3b5506d92cf4 -->

Friday, 12:45. Bayo phones Mama: "I paid ten minutes ago, I got no receipt, and the app still says 'waiting for payment'."

Where do you start? The webhook could have failed its signature check. `settle` could have found an amount mismatch. The outbox relay could be stuck. The stream could be fine but notifications' breaker open. The email provider could be down. Each of those is in a different program, and today their only record is `console.log` lines scrolling past in three terminals, mixed with everyone else's lunch orders.

You'd want to type "show me everything that happened to Bayo's payment" and see it, in order, across every service. That's what this lesson builds.

## Think of it like this
<!-- bite: f1febbe2-bcb7-4b8b-820c-92d557cb294c -->

Mama keeps three things.

A **notebook** where she writes what happens: "12:40 Bayo paid. 12:41 jollof finished. 12:43 Ada complained the stew was cold." That's logs.

A **board** with tallies: plates sold this hour, complaints today, how long people waited. She glances at it and knows if today is a good day. That's metrics.

And for one order, she can follow the slip: taken at the counter, pinned in the kitchen, cooked, called out, collected. Each stop has a time. That's a trace.

**Where the picture stops working.** Mama's notebook is short. Ours would get a thousand lines a minute. So our "notebook" must be searchable by machine, which means every line has a fixed shape, not free sentences.

## Terms used in observability
<!-- bite: 1ed59271-99d9-40d0-aefa-eba9409109a4 -->

1. **Structured log**: This is a log line written as data (JSON) with named fields, like `{"level":"info","msg":"payment settled","orderId":"42"}`, so a machine can search and filter it.
2. **Log level**: This is how serious a log line is: `debug`, `info`, `warn`, `error`, `fatal`.
3. **Correlation id**: This is one id carried through every step of one piece of work, so its log lines can be found together. Our request id from Errors and Structured Responses 2 becomes one.

## Step 1: structured logs with pino
<!-- bite: 8a0b7ac0-4048-4559-8860-03fbeaba6cca -->

```bash
npm install pino pino-http -w api
npm install pino -w notifications
npm install --save-dev pino-pretty -w api
```

`api/src/shared/logger.ts`:

```ts
import pino from "pino";

export function createLogger(service: string, level = process.env.LOG_LEVEL ?? "info") {
  return pino({
    level,
    base: { service },
    timestamp: pino.stdTimeFunctions.isoTime,
    redact: {
      paths: [
        "req.headers.authorization",
        "req.headers.cookie",
        "req.headers[\"x-paystack-signature\"]",
        "*.password",
        "*.refreshToken",
        "*.accessToken",
        "*.email",
        "*.phone",
      ],
      censor: "[hidden]",
    },
  });
}

export type Logger = ReturnType<typeof createLogger>;
```

## Step 1: reading a log line
<!-- bite: 1238c367-2d1d-4d6e-ac6c-dd93d8d373d5 -->

What that logger writes, and why each part is there.

A pino log line is one line of JSON:

```json
{"level":30,"time":"2026-11-21T12:40:03.512Z","service":"api","reqId":"9f1c...","msg":"payment settled","orderId":"42","result":"paid"}
```

1. **One line, one event, named fields.** Search for `orderId = 42` across a day, count `result = "mismatch"`, find every `error`. You can't do that with `console.log("Payment for order " + id + " done!!")`.
2. **`base: { service }`**: every line says which service wrote it, so logs from all services can live in one place.
3. **`redact`**: these fields are replaced with `[hidden]` wherever they appear. Security 2 promised: no tokens, no passwords in logs. And here we also hide emails and phone numbers, because logs are read by many people and kept a long time. Log ids (`customerId: "7"`), not personal details.
4. **Levels**: `info` for normal events worth keeping ("payment settled"), `warn` for something odd but handled ("webhook for unknown reference"), `error` for something broken that a person should look at. `debug` for detail you only want while investigating, off in production.

Readable in development, with `pino-pretty`:

```json
"dev": "node --env-file=.env --watch src/server.ts | pino-pretty"
```

In production, the JSON goes to standard output, and the platform (Docker, Production Config and Docker 3) collects it. A log collector (Loki, Elasticsearch, a hosted service) makes it searchable. Programs should only write to standard output; where logs end up is the platform's job.

## Seeing a log line redacted
<!-- bite: 9de16b98-4096-4052-9539-b05a7810bdb1 -->

What goes into the logger, and what comes out on standard output.

![A log call with orderId 42, result paid, an authorization header, a password and an email goes through createLogger; the line that comes out is one line of JSON with level, time, service api and reqId added, orderId and result kept, and the authorization header, password and email replaced with [hidden]](../../../images/ex-redact.svg)

## Step 2: request logs
<!-- bite: 47fda12f-074f-4cc5-8209-8ad14689fdd3 -->

Middleware's hand-written `logRequests` middleware is replaced by `pino-http`:

```ts
import { pinoHttp } from "pino-http";

app.use(
  pinoHttp({
    logger,
    genReqId: (req, res) => res.getHeader("x-request-id") as string,   // the id from Errors and Structured Responses 2's middleware
    customLogLevel: (_req, res, err) => (err || res.statusCode >= 500 ? "error" : res.statusCode >= 400 ? "warn" : "info"),
    customProps: (req) => ({ userId: req.user?.id, apiVersion: req.baseUrl.split("/")[1] }),
    autoLogging: { ignore: (req) => req.url === "/health/live" },
  }),
);
```

It goes right after the request-id middleware, before everything else. Each request gets one log line when it finishes, with method, path, status, time taken, request id, and our extra fields. And `req.log` is a **child logger** that already has `reqId` set:

```ts
req.log.info({ orderId: order.id, result }, "payment settled");
```

Every line written through `req.log` carries the request id, without you passing it around. In services that don't see `req`, pass the logger in as a dependency, like everything else (that's what all those `log` parameters since Payments and Webhooks 1 were waiting for).

**The error handler** (Errors and Structured Responses 2) logs unexpected errors with `req.log.error({ err }, "unhandled error")`. pino prints the error's message and stack. That's where the full detail goes, while the client gets the calm problem response.

**Versioning 2's v1 metric** starts as a log field: `apiVersion` above. In part 2 it becomes a real counter.

## Step 3: one id across every service
<!-- bite: d9a3c6d4-a082-4113-aea4-b079cc20facf -->

A request id works inside one service. Bayo's payment crosses four: the webhook arrives at the API, the outbox row is written, the relay publishes to the stream, notifications reads it and calls the API back over gRPC. To follow it, the id must travel with it.

1. **HTTP**: Errors and Structured Responses 2 already reads `X-Request-Id` from incoming requests if it's there, and sends it back.
2. **gRPC**: send it in metadata. In notifications' `unary` helper, `metadata.set("x-request-id", id)`; in the API's handlers, read `call.metadata.get("x-request-id")` and make a child logger with it.
3. **Events**: put it in the envelope. Add an optional `correlationId` to `contracts/events.ts`; `addToOutbox` takes it from the request that caused the change; notifications reads it and logs with it.

Then "everything that happened to Bayo's payment" is one search: `reqId = 9f1c...` across all services.

In practice, part 3's tracing does most of this for you, with a standard id called a **trace id** that tools understand. But the idea is exactly this, and the events part (the stream) still needs your help.

## Seeing one id travel
<!-- bite: 229ca629-2d95-4981-8b7e-6a19701b3ca8 -->

How one request id crosses every hop of Bayo's payment.

![The id 9f1c arrives on the webhook as the X-Request-Id header, is stored as correlationId in the outbox row, travels in the event envelope through events:orders, is logged by notifications, and goes back to the API in gRPC metadata as x-request-id, so one search for reqId 9f1c finds every line](../../../images/ex-one-id.svg)

## Step 4: what to log, and what not to
<!-- bite: 3e53ac6b-2ebd-45bb-ab58-e609b90d5d57 -->

Good log lines answer "what happened, to what, with what result":

1. **Business events**: order placed, payment settled (with the result: `paid`, `already-settled`, `mismatch`), order ready, webhook signature failed, refund needed, MCP tool called.
2. **Decisions and refusals**: rate limit hit, permission denied, circuit opened.
3. **Failures with context**: which call, to whom, how long it took, the error code.

Don't log:

1. **Secrets**: tokens, passwords, API keys, signatures. Redaction is the safety net, not the plan.
2. **Personal data**: emails, phone numbers, names, addresses. Ids are enough.
3. **Whole request and response bodies.** They contain both of the above, sooner or later.
4. **Every loop iteration.** One line per thing that happened, not per line of code.

Remember MCP in Production 3: MCP tool calls are logged with who, which client, which tool, how long and the result code, and not their arguments.

## Step 5: testing redaction
<!-- bite: 41813626-dbc4-4fbe-aef2-7fb9330c026a -->

Redaction is the safety net for secrets, so test that it holds.

1. **Redaction**: make a logger that writes to an in-memory stream (pino accepts a destination stream), log `{ password: "x", user: { email: "ada@test.example" } }`, and check neither value appears in the output.

## The TypeScript in this lesson
<!-- bite: 628e2a2c-e1d8-4250-bbb4-fd8f9fd57b66 -->

1. **`import pino from "pino"` and `import { pinoHttp } from "pino-http"`**: a default import and a named import. Packages decide which they offer; their README says.
2. **`ReturnType<typeof createLogger>`**: the logger's type, from the factory, as always.
3. **`res.getHeader("x-request-id") as string`**: `getHeader` can return a number or a list too; our middleware always sets a string, so we say so.

## Your project so far
<!-- bite: 134c6b71-3464-4bcd-98b4-399544514295 -->

```text
mama-put/
├── contracts/events.ts                   ← envelope gains an optional correlationId
├── api/
│   ├── .env.example                      ← NEW: LOG_LEVEL
│   ├── package.json                      ← NEW: pino, pino-http; dev pipes to pino-pretty
│   └── src/
│       ├── shared/
│       │   └── logger.ts                 ← NEW: createLogger with redaction
│       ├── log-requests.ts               ← DELETED: replaced by pino-http
│       ├── events/outbox.ts              ← stores correlationId with each event
│       └── payments/ · orders/ · kitchen/ · grpc/ · mcp/ · ... ← req.log or an injected logger
└── notifications/
    └── src/
        ├── logger.ts                     ← NEW: the same, service "notifications"
        ├── consumer.ts                   ← logs with the event's correlationId
        └── clients/call.ts               ← sends x-request-id in gRPC metadata
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 828c16e9-a7ee-43a2-81a8-07d5b5a6d752 -->

1. **`console.log` sentences.** Unsearchable, unfilterable, no levels. Structured JSON, named fields.
2. **Secrets and personal data in logs.** Logs are read by many and kept for ages. Redact, and log ids.

## Check your understanding
<!-- bite: a00bc598-c2cb-4a5e-bbb5-f6d4c41750d2 -->

Try each one before you open the answer.

1. <!-- q: open id="4556cf69" -->
   Why is `{"msg":"payment settled","orderId":"42","result":"paid"}` more useful than `console.log("Payment 42 settled: paid")`?

   <details><summary>Answer</summary>

   A machine can search and count it: every line with `orderId = 42`, every `result = mismatch` today. The sentence version has to be read by a person, and its wording can change at any time.

   </details>

2. <!-- q: mcq id="9c9505e6" -->
   Which of these belongs in a log line about a payment?

   - [x] `customerId: "7"`
   - [ ] The customer's email address
   - [ ] The `Authorization` header
   - [ ] The customer's password

   <details><summary>Answer</summary>

   The customer's id. Emails are personal data, and authorization headers and passwords are secrets; logs are read by many people and kept a long time. Ids are enough to find everything else.

   </details>

3. <!-- q: mcq id="b5c0ad84" -->
   The webhook handler gets "webhook for unknown reference" and answers it safely. Which level should that line be?

   - [x] `warn`
   - [ ] `info`
   - [ ] `error`
   - [ ] `debug`

   <details><summary>Answer</summary>

   `warn`: something odd, but handled. `info` is for normal events worth keeping, `error` for something broken a person should look at, `debug` for detail only while investigating.

   </details>

4. <!-- q: gap id="4a412d84" answers="redact" -->
   pino's `___` option replaces fields like `req.headers.authorization` and `*.email` with `[hidden]` wherever they appear.

   <details><summary>Answer</summary>

   `redact`.

   </details>

5. <!-- q: mcq id="6e194ca4" -->
   Notifications calls the API over gRPC while handling an event. Where does the request id go so the API can log with it?

   - [x] In the gRPC metadata, as `x-request-id`
   - [ ] In the `GetContact` request message
   - [ ] In a cookie
   - [ ] Nowhere: gRPC makes its own

   <details><summary>Answer</summary>

   In the call's metadata, as `x-request-id`. The API's handler reads it from `call.metadata` and makes a child logger with it.

   </details>

6. <!-- q: open id="a2657525" -->
   Notifications handles an `order.paid` event minutes after the webhook. How does it know which request caused it?

   <details><summary>Answer</summary>

   `addToOutbox` stored the request's id as `correlationId` in the event envelope, in the same transaction as the change. Notifications reads it from the envelope and logs with it, so one search for that id finds the webhook, the relay and the receipt.

   </details>

## Practice
<!-- bite: af9d368a-e2f4-4ad2-8aea-f9fc34542c4a -->

1. Replace every `console.*` and every `log` parameter in both services with the injected pino logger, and delete `log-requests.ts`.
2. Carry `x-request-id` through gRPC metadata and `correlationId` through events, then search the logs of all three processes for one request's id.
3. Write the redaction test from step 5.

**Done when** no `console.log` is left; every log line is JSON with `service` and `reqId`; a test proves tokens and emails are hidden; and one search for a paid order's request id finds its lines from the API, the worker and notifications.

## Before moving on
<!-- bite: 19a33fc1-a5e7-4d73-9fba-311b816de94f -->

Every service now writes searchable JSON lines, with secrets and personal data hidden, and one id that follows a payment from the webhook to the receipt.

But logs answer questions about one event. "How many payments failed in the last five minutes?" or "are we slower than yesterday?" would mean reading thousands of lines.

**Next:** [[backend/frameworks/express/08-production/076-observability-2|Observability 2: Metrics]]. Counters, gauges and histograms, served to Prometheus, and the three graphs every service needs.

## Related
<!-- bite: cb89c7a8-61ff-43fa-b73e-c9cf7517ee90 -->

- [[backend/frameworks/express/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]: where the request id started
- [[backend/08-cross-cutting/index|Cross-cutting Concerns]]: logging, metrics and tracing in any framework
- [[backend/frameworks/express/07-more-than-one-service/074-cqrs-2|Previous: CQRS 2]]

## About this lesson
<!-- bite: 332b2ba9-8abc-478a-bd82-3d9909d16611 -->

**Level:** Advanced. Lesson 75, part 1 of 3 on observability, in [[backend/frameworks/express/index|Express]]. Covers logs, metrics and traces, structured JSON logging with pino, levels, redaction of secrets and personal data, request logging with pino-http and child loggers, carrying one id through HTTP, gRPC metadata and event envelopes, what to log and what not to, and testing redaction. Split from the single "Observability" lesson on 2026-12-10.
