---
id: da850951-f81a-48b4-9f3e-86cf24820763
---

# Observability 3: Traces and Alerts

**A trace is the story of one request as a tree of timed spans: the webhook handler, the transaction inside it, the publish, the handling in notifications, the calls it made.**

## Before you start
<!-- bite: fabeedab-d584-4b26-b250-6a84d5b24ea4 -->

You should have structured logs and metrics from [[backend/frameworks/fastapi/08-production/075-observability-1|Observability 1]] and [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]].

After this lesson you will be able to:

1. Turn on OpenTelemetry tracing for FastAPI, asyncpg, redis-py and gRPC, and read one payment's trace in Jaeger.
2. Carry a trace across services and across the event stream (the outbox envelope).
3. Alert on what customers feel — burn-rate alerts arrive in SLOs 1 — not on causes.

## What a trace is
<!-- bite: 1ad38004-91f1-40c3-b667-afe72a50cff8 -->

Logs find events, metrics count them. But when a payment is slow, neither says *where* the time went. So how do we follow one request's time through every service, and get woken up only when customers would notice? **Each span says what happened, where, and how long. Together they show where a slow request spent its time.** Logs tell you *that* something happened; traces tell you *where the time went*.

This is part 3 of 3. We switch tracing on, carry it across services and the stream, add our own spans, and choose alerts that matter.

## Where we stopped
<!-- bite: 4fc2eebd-a2c8-4984-9702-7e926b0b8b94 -->

Part 2's RED graphs can tell you the menu got slow at 12:40. They can't tell you whether the 412 ms went to Postgres, to gRPC, or to the email provider. "Slow" without a *where* is a guess with a graph attached.

One payment's trace looks like this:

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
<!-- bite: ed8d85a6-ec7a-4370-876f-52318d6dcc35 -->

The trace from above, drawn with the slow step standing out.

![One payment's trace: the webhook takes 48 ms in the API, of which 12 ms are Postgres and Redis; the relay takes 3 ms; handling order.paid in notifications takes 412 ms, of which GetContact is 6 ms, GetDish 3 ms and the email provider POST 398 ms, the slow step](../../../images/fa-trace.svg)

## Terms used in this lesson
<!-- bite: 8efceaf2-9211-4a09-a72f-d071b0242b96 -->

1. **Span**: This is one timed step inside a trace: name, start, end, attributes, and its parent.
2. **Trace id**: This is the id of the whole tree of spans. It replaces our correlation id as *the* id — same job, standardised.
3. **Propagation**: This is how the trace context (trace id + parent span id) travels: the `traceparent` header on HTTP/gRPC, and our envelope field across the stream.
4. **Sampler**: This is the rule deciding which traces get recorded. All of them, at Mama Put's size; a percentage (or all errors) at scale.

## Step 1: tracing on, mostly free
<!-- bite: 7e06c65c-f81f-405d-90a0-0a71e29e972c -->

Most of that trace comes for free. OpenTelemetry's Python instrumentations wrap FastAPI/Starlette, `asyncpg`, redis-py, `grpc.aio` and `httpx` without changing their code:

```bash
uv add opentelemetry-api opentelemetry-sdk \
  opentelemetry-instrumentation-fastapi opentelemetry-instrumentation-asyncpg \
  opentelemetry-instrumentation-redis opentelemetry-instrumentation-grpc \
  opentelemetry-instrumentation-httpx opentelemetry-exporter-otlp
```

Run Jaeger, which receives traces and shows them:

```bash
docker run -d --name jaeger -p 16686:16686 -p 4318:4318 jaegertracing/jaeger:2
```

(Pin a version tag in real use, as with every image.) Instrumentation must be loaded **before** the frameworks it wraps, which in Python means configuring the tracer provider first thing in the lifespan (or via the `opentelemetry-instrument` CLI wrapper around uvicorn — the equivalent of Node's `--import`):

```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def setup_tracing(service: str) -> None:
    provider = TracerProvider(resource=Resource.create({"service.name": service}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint="http://localhost:4318/v1/traces")))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app)   # plus asyncpg/redis/grpc/httpx instrumentors, similarly
```

Do the same for the worker and notifications, with their own service names. Place an order, open `http://localhost:16686`, choose the `api` service, and find the trace.

Honest difference from the Node story: Python's auto-instrumentation wraps libraries when their instrumentor is installed, ideally before import of the wrapped package. The `opentelemetry-instrument uvicorn ...` wrapper exists precisely for that ordering; either way, *instrumentation first, app second* is the rule, and a trace that shows only the outermost span means the inner libraries loaded too early.

## Step 2: across services, and across the stream
<!-- bite: a6bc79e6-7472-4935-9ec1-ab2dc049f96b -->

One trace should follow the payment through every service, even through the stream.

**Across services, automatically**: the HTTP and gRPC instrumentations add a standard header, `traceparent`, to outgoing calls, and read it on incoming ones. So notifications' `GetContact` span and the API's handler span join into one trace by themselves — including the batch-9 gRPC interceptor path, where `traceparent` rides in the same metadata as `x-request-id`.

**Across the stream, by hand**: Redis Streams aren't HTTP; nothing adds `traceparent` to our envelope. So we do, with OpenTelemetry's propagation API:

```python
from opentelemetry import propagate, trace

# api: when writing to the outbox, inside mark_succeeded's transaction
carrier: dict[str, str] = {}
propagate.inject(carrier)                       # fills carrier["traceparent"]
await add_to_outbox(conn, "order.paid", 1, data, trace_carrier=carrier)

# notifications: when handling
ctx = propagate.extract(event.trace or {})
with trace.use_span(tracer.start_span(f"handle {event.type}", context=ctx)) as span:
    await handle(event)
```

Now the handling of `order.paid` in notifications appears in the same trace as the webhook that caused it, minutes apart if need be. (`trace` is a new optional field in the envelope, next to `correlation_id`; once tracing is on, the trace id *is* the correlation id — every log line from part 1 can carry `trace_id` instead of, or alongside, `reqId`.)

## Step 3: your own spans, and logs with trace ids
<!-- bite: b234577d-11aa-4c5c-ad88-93124502f49c -->

Three last pieces: spans for your own steps, logs that point to traces, and how much to keep.

**Your own spans**, for steps that aren't a library call:

```python
tracer = trace.get_tracer("mama-put-api")

with tracer.start_as_current_span("settle payment") as span:
    span.set_attribute("payment.reference", reference)
    result = await settle_inner(reference, seen)
    span.set_attribute("payment.result", result)
```

Attributes follow the same rule as logs: ids and results, never personal data.

**Logs and traces together.** A logging filter (part 1's handler chain) can stamp the current span's `trace_id`/`span_id` onto every record written inside a span — `trace.get_current_span().get_span_context()`. From a slow trace in Jaeger, copy the trace id and search your logs for it. From an error log, jump to its trace.

**Sampling.** Tracing every request is fine for Mama Put. Big systems record only some (parent-based ratio sampling: keep every trace whose root was sampled, at a chosen rate, and smarter setups keep every trace that had an error).

## Step 4: alerts that matter
<!-- bite: cba185df-b330-4ec7-a3bc-7dbe1b415aa7 -->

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

Each alert should say what's wrong, how bad, and where to look first, ideally with a link to a short "what to do" note (a **runbook**). Prometheus's Alertmanager or Grafana sends alerts by email, Slack, or a phone call for the serious ones. (SLOs and Chaos 1 replaces the first two rows with burn-rate alerts, which are these rules grown up.)

**Health checks are not alerts.** `/livez` and `/readyz` (Production Config and Docker 1) tell the *platform* whether to restart a container or send it traffic. Alerts tell *people*.

## The Python in this lesson
<!-- bite: 0b964275-901e-4922-bf5a-fb6b846883fa -->

1. **`TracerProvider` + `BatchSpanProcessor(OTLPSpanExporter(...))`**: The SDK's recording + export pipeline. Batching matters: spans are exported in batches from a background thread, so tracing never adds visible latency to a request.
2. **`FastAPIInstrumentor.instrument_app(app)`**: Wraps the Starlette app's middleware stack so every route gets a server span with route template (not raw URL — part 2's cardinality rule, inherited).
3. **`propagate.inject(carrier)` / `propagate.extract(carrier)`**: The W3C `traceparent` header, in dict form — the same code path for HTTP headers, gRPC metadata, and our envelope field.
4. **`tracer.start_as_current_span(name)`**: Makes the span current for everything inside the block (library calls become its children) and ends it on exit, exceptions included.
5. **Instrumentation ordering**: instrumentors must wrap libraries before (or independent of) first use. `opentelemetry-instrument uvicorn ...` exists for exactly this ordering in Python.

## Your project so far
<!-- bite: 552819cd-7b7e-4576-9f89-b97dd57c8cdd -->

```text
mama-put/
├── ops/jaeger (container)             ← NEW: trace receiver + UI on 16686/4318
└── api + notifications + worker/
    └── app/shared/
        ├── tracing.py                  ← NEW: provider + instrumentors, per service name
        ├── logging_setup.py            ← gains trace_id/span_id stamping from the current span
        └── events/outbox.py            ← envelope gains the traceparent carrier
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: e5236f6c-85c1-46d6-8ce7-cc55ebc24488 -->

1. **Instrumenting after imports.** Libraries loaded before their instrumentor never get traced; the tell is a trace with only the outermost span.
2. **Forgetting the stream hop.** HTTP/gRPC propagate automatically; the outbox envelope does not. Inject at write time, extract at handle time.
3. **Personal data in span attributes.** Same rule as logs: ids and results only.
4. **Alerting on causes.** CPU and single failures page people for non-events. Alert on customer-visible symptoms; graph the causes.
5. **Confusing health checks with alerts.** Probes steer the platform; alerts wake people. Different audiences, different thresholds.

## Check your understanding
<!-- bite: 854a4ddc-e934-4517-bdc3-9c95dfd49952 -->

Try each one before you open the answer.

1. <!-- q: exact id="cf8085f3" answer="398" -->
   In the trace, handling `order.paid` takes 412 ms. How many of those milliseconds is the email-provider POST?

   <details><summary>Answer</summary>

   398 ms of the 412 ms — essentially the whole handling time. GetContact (6 ms) and GetDish (3 ms) are noise next to it. That's the trace's job: one look finds the slow step.

   </details>

2. <!-- q: open id="1a576c72" -->
   Notifications' `GetContact` span joined the API webhook's trace with no code written by us. Why, and what still needed hand-carrying?

   <details><summary>Answer</summary>

   The HTTP/gRPC instrumentations propagate `traceparent` automatically in both directions. The stream hop needed hand-carrying: `propagate.inject` at outbox write time into the envelope, `propagate.extract` at handle time — Redis Streams know nothing of trace context.

   </details>

3. <!-- q: mcq id="f8c0b09f" -->
   Which of these deserves a page at 03:00?

   - [x] Payments settled flat for 30 minutes at lunchtime (money taken, nothing settling)
   - [ ] CPU at 80% with all RED graphs green
   - [ ] One request failed with a 500
   - [ ] Outbox count printed in a debug log

   <details><summary>Answer</summary>

   The flat payments counter: customers paid and orders aren't being marked paid. CPU and single failures are dashboard material; alerts fire on customer-visible symptoms with runbooks attached.

   </details>

4. <!-- q: open id="3162990c" -->
   Your trace for a request shows only the server span — no Postgres, no Redis children. Most likely cause?

   <details><summary>Answer</summary>

   Instrumentation ordering: the asyncpg/redis instrumentors were installed after those libraries were already imported and in use, so nothing wrapped them. Instrumentation must be loaded before the libraries it wraps (the `opentelemetry-instrument` wrapper exists for exactly this).

   </details>

5. <!-- q: gap id="93b82d0e" answers="traceparent" -->
   The standard header the HTTP and gRPC instrumentations use to carry trace context between services is ___.

   <details><summary>Answer</summary>

   `traceparent` (W3C trace context) — read on the way in, written on the way out, and injected by hand into our outbox envelope across the stream.

   </details>

## Practice
<!-- bite: 794e0a3f-e437-4ed7-a2b4-ede67b03824e -->

1. Run Jaeger, instrument API + worker + notifications (auto-instrumentations first), and place a test order end to end.
2. Find its trace, confirm the 398 ms-style slow step stands out, then add the envelope carrier and watch handling join the same trace.
3. Write the alert rules table into `ops/rules/alerts.yml` with runbook stubs.

**Done when** one payment's whole journey is a single trace in Jaeger (webhook → transaction → relay → handling → provider POST); a slow provider call is identifiable in one look; log lines carry the matching `trace_id`; and each alert rule names its runbook.

## Before moving on
<!-- bite: 759fab7a-d8ea-4420-9e05-6ca70059bbd2 -->

One payment can now be followed through every service and every millisecond it spent, and the alerts that remain are the ones customers would feel.

Profiling is next: when the *whole* server slows down at lunch — not one trace, every request — the question changes from "which step" to "which function, and why is time stopping for everyone at once".

**Next:** [[backend/frameworks/fastapi/08-production/078-profiling|Profiling: Where Lunchtime's Time Goes]]. Where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer.

## Related
<!-- bite: 05cc4ed3-78f0-493f-a2c4-b2af4af5a8b5 -->

- [[backend/frameworks/fastapi/08-production/076-observability-2|Previous: Observability 2]]
- [[backend/frameworks/fastapi/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]] — burn-rate alerts replacing the rough thresholds here
- [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] — the outbox the trace context rides in

## About this lesson
<!-- bite: f00cd589-11de-4d8f-9ba7-a91f435e7505 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/077-observability-3|Observability 3]] in FastAPI/OpenTelemetry idiom, and not run. Adaptations pinned: tracing via the OpenTelemetry Python SDK with auto-instrumentations for FastAPI/Starlette, asyncpg, redis-py, grpc.aio and httpx (instrumentation-before-app ordering stated, with the `opentelemetry-instrument` wrapper as the enforcement mechanism); `traceparent` propagates automatically across HTTP/gRPC and is hand-carried in the outbox envelope across the stream via `propagate.inject`/`extract`, unifying with part 1's correlation id; log lines gain `trace_id`/`span_id` from the current span via the logging filter chain; alerts are customer-symptom rules (error rate, p95, payments-flat, outbox, dead letters, breaker) with SLO burn rates deferred to [[backend/frameworks/fastapi/08-production/081-slos-and-chaos-1|lesson 081]]. Live-check risks: instrumentor package names/versions in the installed ecosystem, asyncpg instrumentation overhead on pooled connections, gRPC metadata propagation through the batch-9 interceptor, and BatchSpanProcessor shutdown flushing in the lifespan.
- **Level:** Advanced. Part 3 of 3 on observability, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers OpenTelemetry traces for FastAPI services (auto-instrumentation, Jaeger), traceparent propagation across HTTP/gRPC and hand-carried across the event stream, custom spans and log/trace correlation, sampling, and alerts on customer-visible symptoms with runbooks.
