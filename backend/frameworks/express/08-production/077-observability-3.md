---
id: d0016870-0192-4106-aa1e-d3a8dd8a0382
---

# Observability 3: Traces and Alerts

**A trace is the whole journey of one request, through every service it touched.**

## Before you start
<!-- bite: 6361e43b-2336-44ba-a5d3-ee3315d54253 -->

You should have logs from [[backend/frameworks/express/08-production/075-observability-1|Observability 1]] and metrics in Prometheus from [[backend/frameworks/express/08-production/076-observability-2|Observability 2]]. You'll run one more container, **Jaeger**, to see traces. It's free.

After this lesson you will be able to:

1. Add tracing with OpenTelemetry, mostly without writing code, and see one payment's whole journey in Jaeger.
2. Carry a trace through a Redis Stream by hand, where no library does it for you.
3. Add your own spans, and connect logs and traces with the trace id.
4. Choose alerts that wake someone up only when customers are affected.

## What a trace is
<!-- bite: 44fea057-3583-493b-9217-ff6fe4c69b19 -->

Part 2's graphs show that receipts got slow at lunchtime. But slow *where*: the outbox, the stream, the gRPC call, the email provider? And who's watching the graphs at 12:40? That's traces, and alerts. **Each step in it is a span ("SQL query", "gRPC call to GetContact"), with a start, an end, and a parent.** Logs and metrics tell you *something* is slow. A trace tells you *where*.

This is part 3 of 3. We turn on tracing with OpenTelemetry, follow a payment across services and through the stream, add our own spans, and then choose the few alerts worth waking someone for.

## Where we stopped
<!-- bite: 2c4f3570-dcaf-4572-a210-b3c04c607b99 -->

Parts 1 and 2 gave Mama Put searchable logs, one id across services, and RED graphs in Prometheus. You can now see *that* something is wrong. The next question is always *where*, and then: who noticed?

## Terms used in this lesson
<!-- bite: 6652f24b-650a-432a-8ed7-9c3a4738c67f -->

1. **Trace** and **span**: A trace is the whole journey of one request. A span is one step of it ("SQL query", "gRPC call to GetContact"), with a start, an end, and a parent.
2. **OpenTelemetry**: This is an open standard and set of libraries for producing traces, metrics and logs in one common format, which many tools can read.
3. **Runbook**: This is a short note that says what to do first when a particular alert fires.

## Step 1: traces with OpenTelemetry
<!-- bite: 02eb65a3-2f72-47c5-b98d-510bc136cc81 -->

Logs and metrics tell you *something* is slow. A trace tells you *where*. One payment's trace looks like this:

```text
POST /webhooks/paystack                                   [api]          48 ms
├── pg: SELECT payments WHERE reference = ...             [api]           2 ms
├── pg: BEGIN / UPDATE payments / UPDATE orders /
│       INSERT outbox / COMMIT                            [api]           9 ms
└── redis: PUBLISH kitchen                                [api]           1 ms
outbox relay: publish order.paid                          [api-worker]    3 ms
handle order.paid                                         [notifications] 412 ms
├── grpc: CustomersService/GetContact                     [notifications]  6 ms
│   └── grpc server: GetContact                           [api]            4 ms
│       └── pg: SELECT users ...                          [api]            1 ms
├── grpc: MenuService/GetDish                             [notifications]  3 ms
└── POST https://email-provider.example/send              [notifications] 398 ms   ← there it is
```

The receipt was slow because the email provider took 398 ms. Found in one look.

## Seeing one payment's trace
<!-- bite: 42f91de4-049d-42b5-978c-f6326c41946b -->

The trace from step 1, drawn to scale, so the slow step stands out.

![One payment's spans: the webhook takes 48 ms in the API, of which 12 ms are Postgres and Redis; the relay takes 3 ms; handling order.paid in notifications takes 412 ms, of which GetContact is 6 ms, GetDish 3 ms and the POST to the email provider 398 ms, the slow step](../../../images/ex-trace.svg)

## Step 1: turning tracing on
<!-- bite: 818a5386-3f29-4d94-9b49-d2f7570c6bf6 -->

Most of that trace comes for free. Here is how to switch it on.

The good news: most of this is **automatic**. OpenTelemetry has instrumentations for Express, `http`, `pg`, `ioredis`, gRPC and `fetch` that create spans without you changing their code.

```bash
npm install @opentelemetry/api @opentelemetry/auto-instrumentations-node -w api -w notifications
```

Run Jaeger, which receives traces and shows them:

```bash
docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/jaeger
```

(Pin a version tag in real use, as with every image.) Then start the API with the instrumentation loaded **before** your code, and a few settings in the environment:

```text
# api/.env
OTEL_SERVICE_NAME=api
OTEL_TRACES_EXPORTER=otlp
OTEL_METRICS_EXPORTER=none
OTEL_LOGS_EXPORTER=none
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
```

```json
"dev": "node --env-file=.env --import @opentelemetry/auto-instrumentations-node/register --watch src/server.ts | pino-pretty"
```

`--import` loads the instrumentation first, so it can wrap Express, `pg` and the rest as they're loaded. (It has to be first: anything imported before it isn't traced. If your OpenTelemetry version wants a different flag for `import`-style modules, its Node.js docs show the current one.) Do the same for the worker and notifications, with their own `OTEL_SERVICE_NAME`. We turned off OpenTelemetry's metrics and logs exporters because prom-client and pino already do those jobs.

Place an order, open `http://localhost:16686`, choose the `api` service, and find the trace.

## Step 2: across services, and across the stream
<!-- bite: 0c115472-2c00-44a7-9cc0-dc4d4ea00916 -->

One trace should follow the payment through every service, even through the stream.

**Across services, automatically**: the HTTP and gRPC instrumentations add a standard header, `traceparent`, to outgoing calls, and read it on incoming ones. So notifications' `GetContact` span and the API's handler span join into one trace by themselves.

**Across the stream, by hand**: Redis Streams aren't HTTP; nothing adds `traceparent` to our envelope. So we do, with OpenTelemetry's propagation API:

```ts
// api: when writing to the outbox
import { context, propagation } from "@opentelemetry/api";

const carrier: Record<string, string> = {};
propagation.inject(context.active(), carrier);           // fills carrier.traceparent
await addToOutbox(tx, "order.paid", 1, data, carrier);   // stored with the event

// notifications: when handling
const parent = propagation.extract(context.active(), event.trace ?? {});
await context.with(parent, () =>
  tracer.startActiveSpan(`handle ${event.type}`, async (span) => {
    try {
      await handle(event);
    } finally {
      span.end();
    }
  }),
);
```

Now the handling of `order.paid` in notifications appears in the same trace as the webhook that caused it, minutes apart if need be. (`trace` is a new optional field in the envelope, next to `correlationId`; once tracing is on, the trace id *is* the correlation id.)

## Step 3: your own spans, and logs with trace ids
<!-- bite: a8b83a5b-664c-49cb-9fea-7719214fdc80 -->

Three last pieces: spans for your own steps, logs that point to traces, and how much to keep.

**Your own spans**, for steps that aren't a library call:

```ts
import { trace } from "@opentelemetry/api";
const tracer = trace.getTracer("mama-put-api");

await tracer.startActiveSpan("settle payment", async (span) => {
  span.setAttribute("payment.reference", reference);
  try {
    const result = await settleInner(reference, seen);
    span.setAttribute("payment.result", result);
    return result;
  } finally {
    span.end();
  }
});
```

Attributes follow the same rule as logs: ids and results, never personal data.

**Logs and traces together.** The auto-instrumentations include one for pino, which adds `trace_id` and `span_id` to every log line written inside a span. From a slow trace in Jaeger, copy the trace id and search your logs for it. From an error log, jump to its trace.

**Sampling.** Tracing every request is fine for Mama Put. Big systems record only some (`OTEL_TRACES_SAMPLER=parentbased_traceidratio` with `OTEL_TRACES_SAMPLER_ARG=0.1` keeps 10%), and smarter setups keep every trace that had an error.

## Step 4: alerts that matter
<!-- bite: d593a443-55b8-4b3e-9d96-744a1039f066 -->

Graphs are only useful when someone looks. Alerts are graphs that look for you. The hard part is choosing, because an alert that fires for nothing teaches people to ignore alerts.

**Alert on what customers feel**, not on every cause:

| Alert | Why it matters | Rough rule |
|---|---|---|
| Error rate high | Customers see failures | More than 2% of requests 5xx for 5 minutes |
| Slow | Customers wait | p95 over 1 s for 10 minutes |
| Payments not settling | Money taken, orders not paid | `payments_settled_total{result="paid"}` flat for 30 minutes at lunchtime, or any `mismatch` |
| Outbox stuck | Nothing downstream hears anything | `outbox_unpublished` above 100 for 5 minutes |
| Jobs failing for good | Work silently lost | Any webhook delivery or job "failed for good" |
| Dead letters | Events nobody could handle | Any message in `events:dead` |
| Breaker open | A service can't reach another | Open for more than 2 minutes |

**Don't** alert on "CPU at 80%" or "one request failed". High CPU with happy customers is a busy day, not an emergency. Put those on a dashboard instead.

Each alert should say what's wrong, how bad, and where to look first, ideally with a link to a short "what to do" note (a **runbook**). Prometheus's Alertmanager or Grafana sends alerts by email, Slack, or a phone call for the serious ones.

**Health checks are not alerts.** `/health/live` and `/health/ready` (Production Config and Docker 1) tell the *platform* whether to restart a container or send it traffic. Alerts tell *people*.

## The TypeScript in this lesson
<!-- bite: 2902219c-e16f-47f1-a946-4f7905a0b004 -->

1. **`const carrier: Record<string, string> = {}`**: an empty object of text keys and values, which `propagation.inject` fills.
2. **`context.with(parent, () => ...)`**: runs a function with `parent` as the "current" trace context, so spans started inside belong to that trace.
3. **`tracer.startActiveSpan(name, async (span) => {...})`**: starts a span, makes it current for everything inside the function (including library calls, which become its children), and gives it to you to add attributes and end.

## Your project so far
<!-- bite: fee05db7-a81f-4f19-bd93-e017798c9072 -->

```text
mama-put/
├── ops/
│   └── alerts.yml                        ← NEW: alert rules from step 4
├── contracts/events.ts                   ← envelope gains an optional trace (traceparent)
├── api/
│   ├── .env.example                      ← NEW: OTEL_* settings
│   ├── package.json                      ← NEW: OpenTelemetry; dev loads it with --import
│   └── src/
│       ├── events/outbox.ts              ← stores traceparent with each event
│       └── payments/                     ← a "settle payment" span
└── notifications/
    └── src/
        └── consumer.ts                   ← continues the trace from the event
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 6d55be40-2393-4272-a58f-62373a65cfe2 -->

1. **Loading the tracing after your code.** Anything imported first isn't instrumented. `--import` it first.
2. **Traces that stop at the queue.** Streams and queues need the context carried in the message by hand.
3. **Alerting on causes.** CPU, memory, single errors: noise. Alert on what customers feel.
4. **Alerts nobody can act on.** Every alert needs a "what to do first".

## Check your understanding
<!-- bite: efd667aa-cc46-4094-8ade-fa7201349949 -->

Try each one before you open the answer.

1. <!-- q: open id="f466e491" -->
   How does the notifications span for `GetContact` end up in the same trace as the API's handler, with no code from us?

   <details><summary>Answer</summary>

   The gRPC instrumentation in notifications adds a `traceparent` header to the call's metadata; the gRPC instrumentation in the API reads it and starts its span as a child of that trace.

   </details>

2. <!-- q: open id="e53a94cc" -->
   Why did we have to carry `traceparent` in the event envelope ourselves?

   <details><summary>Answer</summary>

   Messages on a Redis Stream aren't HTTP or gRPC calls, so no instrumentation adds or reads trace headers for them. We inject the context into the envelope when writing to the outbox and extract it when handling.

   </details>

3. <!-- q: open id="c5696342" -->
   CPU is at 85% at lunchtime, and error rate and p95 are normal. Should someone be woken up?

   <details><summary>Answer</summary>

   No. Customers are fine: errors and speed are normal. High CPU on a busy day is a dashboard item, maybe a reason to plan more capacity, not an alert.

   </details>

4. <!-- q: mcq id="1f052368" -->
   A receipt's trace shows: `handle order.paid` 412 ms, `GetContact` 6 ms, `GetDish` 3 ms, `POST email-provider` 398 ms. Where should you look first?

   - [x] The email provider
   - [ ] The API, through `GetContact`
   - [ ] The menu, through `GetDish`
   - [ ] The outbox relay

   <details><summary>Answer</summary>

   The email provider: 398 of the 412 ms. The gRPC calls back to the API took 9 ms together.

   </details>

5. <!-- q: gap id="2dd53d6a" answers="before" -->
   The OpenTelemetry instrumentation must be loaded ___ your own code, with `--import`, or nothing imported earlier is traced.

   <details><summary>Answer</summary>

   Before.

   </details>

6. <!-- q: mcq id="22f3405c" -->
   Which of these deserves an alert that wakes someone up?

   - [x] More than 2% of requests are 5xx for 5 minutes
   - [ ] CPU is at 80%
   - [ ] One request failed
   - [ ] Memory use went up 10%

   <details><summary>Answer</summary>

   More than 2% of requests failing for 5 minutes: customers are seeing failures. The others are causes or single events, which belong on a dashboard.

   </details>

## Practice
<!-- bite: c7a3d3dd-1b59-411c-b365-b06051f82c2d -->

1. Turn on tracing in the API, the worker and notifications. Pay for an order and find the whole trace in Jaeger, from webhook to email.
2. Carry `traceparent` through the event envelope, and add a "settle payment" span of your own.
3. Write the alert rules from step 4 as Prometheus rules (an `ops/alerts.yml`), each with a one-line runbook, even if nothing sends them yet.

**Done when** Jaeger shows one trace from Paystack's webhook through the outbox, the stream and notifications to the gRPC call back into the API; log lines written inside spans carry `trace_id`; and `ops/alerts.yml` has a rule for every row of step 4's table.

## Before moving on
<!-- bite: 6e224739-42f3-4abd-85ee-4c036175bb66 -->

When Bayo phones now, you search one trace id and see his payment's whole journey, across three processes, with the slow step highlighted. And alerts would probably have told you before he phoned.

Now look at how all of this runs: four terminals, Postgres, two Redis servers, Jaeger and Prometheus in separate `docker run` commands, settings scattered across `.env` files, and nothing that checks a setting is missing until something fails at lunchtime. That's fine on a laptop. It can't go to a real server.

**Next:** [[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|Profiling and the Event Loop: Where Lunchtime's Time Goes]]. When the traces say "slow inside the API", find out exactly which function, and why one slow function slows everyone.

## Related
<!-- bite: bd6f3448-c269-43e2-b4c1-ce1b3ff77054 -->

- [[backend/frameworks/express/06-other-ways-to-talk/060-mcp-in-production-3|MCP in Production 3]]: what MCP tool calls log, and what they don't
- [[backend/08-cross-cutting/index|Cross-cutting Concerns]]: logging, metrics and tracing in any framework
- [[backend/frameworks/express/08-production/076-observability-2|Previous: Observability 2]]

## About this lesson
<!-- bite: 9651fdcb-2cca-41f6-a75d-550c339c6ebb -->

**Level:** Advanced. Lesson 77, part 3 of 3 on observability, in [[backend/frameworks/express/index|Express]]. Covers tracing with OpenTelemetry's auto-instrumentations loaded with `--import`, Jaeger, `traceparent` across HTTP and gRPC, carrying trace context through Redis Streams by hand, custom spans, logs with trace ids, sampling, and alerts on customer-facing symptoms with runbooks. Split from the single "Observability" lesson on 2026-12-10.
