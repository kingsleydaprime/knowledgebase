---
id: 8ccb0ef6-32f9-4145-956e-7300d6282e60
---

# Observability 3: Traces and Alerts

**A trace is the story of one request as a tree of timed spans: the webhook handler, the transaction inside it, the publish, the handling in notifications, the calls it made.**

## Before you start
<!-- bite: 043d30ad-7f81-4727-9dd7-34ba3c6d072c -->

You should have structured logs and metrics from [[backend/frameworks/flask/08-production/075-observability-1|Observability 1]] and [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]], including the envelope correlation field and the `traceId` slot already in the log formatter's allow-list.

After this lesson you will be able to:

1. Carry a hand-written span context (`traceparent`) through HTTP, gRPC and the event stream, and read one payment's trace as a timeline.
2. Know the OpenTelemetry production path by name, and why this subject hand-rolls the context first.
3. Alert on what customers feel, not on causes.

## What a trace is
<!-- bite: 0928378e-651a-4e8f-b43f-429940d452e7 -->

Logs find events, metrics count them. But when a payment is slow, neither says *where* the time went. So how do we follow one request's time through every service, and get woken up only when customers would notice? **Each span says what happened, where, and how long. Together they show where a slow request spent its time.** Logs tell you *that* something happened; traces tell you *where the time went*.

This is part 3 of 3. We carry span context by hand, across services and the stream, add our own spans, and choose alerts that matter.

## Where we stopped
<!-- bite: e982cb7b-5ca4-4f96-89ec-9fcef0194ec2 -->

Part 2's RED graphs can tell you the menu got slow at 12:40. They can't tell you whether the 412 ms went to Postgres, to gRPC, or to the email provider. "Slow" without a *where* is a guess with a graph attached.

## Seeing one payment's trace
<!-- bite: f4a88294-a291-4432-b59f-dc9179d9cb7f -->

One payment's trace, as a timeline. Numbers here are the worked example this lesson reasons about, read as a timeline rather than claimed as a measurement.

```text
POST /webhooks/paystack                                   [api]          48 ms
├── pg: settle transaction (BEGIN/UPDATE/INSERT/COMMIT)   [api]           9 ms
└── redis: PUBLISH kitchen                                [api]           1 ms
outbox relay: publish order.paid                          [api-worker]    3 ms
handle order.paid                                         [notifications] 412 ms
├── grpc: CustomersService/GetContact                     [notifications]  6 ms
├── grpc: MenuService/GetDish                             [notifications]  3 ms
└── POST https://email-provider.example/send              [notifications] 398 ms   ← there it is
```

The receipt was slow because the email provider took 398 ms of the 412 ms handling time. Found in one look.

![One payment trace: the webhook takes forty eight milliseconds in the API of which the database and redis steps are small, the relay takes three, and handling the paid event in notifications takes four hundred twelve milliseconds of which the email provider call is three hundred ninety eight, the slow step.](../../../images/fl11a-trace.svg)

## Terms used in this lesson
<!-- bite: 5205c74c-01ec-46c4-90b7-fd2f48d9eb90 -->

1. **Span**: This is one timed step inside a trace: name, start, end, attributes, and its parent.
2. **Trace id**: This is the id of the whole tree of spans. It replaces our correlation id as *the* id, standardised to 32 hex characters.
3. **Propagation**: This is how the trace context (trace id plus parent span id) travels: the `traceparent` header on HTTP and gRPC, and our envelope field across the stream.
4. **Sampler**: This is the rule deciding which traces get recorded. All of them, at Mama Put's size; a percentage (or all errors) at scale.

## Step 1: span context by hand, and the OpenTelemetry path named
<!-- bite: 51a31a3d-1e1f-415e-a8e0-8f58a7513b72 -->

The mechanism underneath every tracing system is small enough to write by hand, and writing it once is how you stop treating traces as magic. The core subject's distributed tracing lesson ([[backend/14-production-engineering/03-distributed-tracing/index|distributed tracing]]) does exactly this in TypeScript: a `traceparent` header carrying version, trace id, parent span id and a sampled flag, propagated at every hop. Here is the same context in Python, in `app/shared/tracing.py`:

```python
import uuid


def new_trace_id() -> str:
    return uuid.uuid4().hex


def new_span_id() -> str:
    return uuid.uuid4().hex[:16]


def make_traceparent(trace_id: str, span_id: str, sampled: bool = True) -> str:
    return f"00-{trace_id}-{span_id}-{'01' if sampled else '00'}"


def parse_traceparent(header: str | None) -> dict | None:
    if not header:
        return None
    parts = header.split("-")
    if len(parts) != 4 or parts[0] != "00":
        return None
    trace_id, span_id, flags = parts[1], parts[2], parts[3]
    if len(trace_id) != 32 or len(span_id) != 16:
        return None
    try:
        int(trace_id, 16)
        int(span_id, 16)
    except ValueError:
        return None
    return {"traceId": trace_id, "spanId": span_id, "sampled": flags == "01"}
```

The factory wires it beside Observability 1's hooks: a before-request hook parses the incoming `traceparent` (or mints a new trace id), stores both ids on `g`, and starts the request span; an after-request hook stamps a fresh span id for the *next* hop in the response `traceparent` header and finishes the span into the log. Registration order again: id hooks first, then the logger adapter (which now stamps `traceId` alongside `reqId`, both already in the formatter allow-list), then the timer and measure hooks from Observability 2.

Finished spans today go where every other structured event goes: a `span` log line with name, service, trace id, parent id and duration, plus a bounded in-memory ring on `app.extensions["spans"]` for tests. Bounded, because an unbounded per-request list is Profiling's leak wearing a tracing costume.

**The production path, named honestly.** In a real deployment you would not keep the hand-rolled sink: OpenTelemetry's Python SDK (`opentelemetry-api`, `opentelemetry-sdk`, the OTLP exporter, and instrumentations for WSGI, psycopg, redis-py, gRPC and httpx) records spans in a background batch processor and exports them to a collector such as Jaeger, which draws the timeline this lesson shows by hand. The ordering rule carries over unchanged: instrumentations must wrap libraries before (or independent of) first use, typically via the `opentelemetry-instrument` wrapper around the server command, and a trace showing only the outermost span means the inner libraries loaded too early. This subject hand-rolls first so the mechanism is understood, and swaps the sink for the SDK when the collector arrives; the context format above is already the standard one, so nothing downstream changes shape. The SDK packages were not installed or run while this lesson was written, and that check is queued (see About this lesson).

## Step 2: across services, and across the stream
<!-- bite: f41d1565-8ae1-4dcf-bb6d-43eccf5b1cca -->

One trace should follow the payment through every service, even through the stream.

**Across services, by header and metadata.** Outgoing HTTP calls carry `traceparent` in headers; the sync gRPC client wrappers (Calling Other Services Safely 1) carry it in call metadata beside `x-request-id` from part 1, and the sync servicers read it from `context.invocation_metadata()`. So notifications' `GetContact` span and the API's handler span join into one trace, including the batch-9 security interceptor path, where `traceparent` rides in the same metadata.

**Across the stream, by hand.** Redis Streams aren't HTTP; nothing adds `traceparent` to our envelope. So we do, with the envelope field added beside `correlation_id`:

```python
# api: when writing to the outbox, inside mark_succeeded's transaction
add_to_outbox(conn, "order.paid", 1, data,
              traceparent=make_traceparent(g.trace_id, g.span_id))

# notifications: when handling, on the consumer thread
parent = parse_traceparent(event.trace)
with start_span(f"handle {event.type}", parent=parent):
    handle(event)
```

Now the handling of `order.paid` in notifications appears in the same trace as the webhook that caused it, minutes apart if need be. Once tracing is on, the trace id *is* the correlation id: every log line from part 1 can carry `traceId` instead of, or alongside, `reqId`, and the two searches meet.

## Step 3: your own spans, logs with trace ids, and how much to keep
<!-- bite: db1aa37e-44c2-4711-872c-bc9e6065c5a5 -->

Three last pieces: spans for your own steps, logs that point to traces, and how much to keep.

**Your own spans**, for steps that aren't a library call:

```python
with start_span("settle payment", attributes={"payment.reference": reference}) as span:
    result = settle_inner(reference, seen)
    span.set_attribute("payment.result", result)
```

`start_span` is this subject's small context manager: it reads the current ids from `g` (or takes an explicit parent on worker threads, where `g` does not exist), records start and end with `time.perf_counter`, and appends the finished span on exit, exceptions included. Attributes follow the same rule as logs: ids and results, never personal data.

**Logs and traces together.** The per-request adapter from part 1 gains the trace id: every line written inside a span carries `traceId` and `spanId`. From a slow trace, copy the trace id and search your logs for it. From an error log, find its trace.

**Sampling.** Tracing every request is fine for Mama Put. Big systems record only some (parent-based sampling: keep every trace whose root was sampled, at a chosen rate, and smarter setups keep every trace that had an error). The flag already travels in our header's last field, so turning sampling on later is a root-span decision, not a format change.

## Step 4: alerts that matter
<!-- bite: a891e1eb-449b-4cd5-adfd-4b365a00bc36 -->

Graphs are only useful when someone looks. Alerts are graphs that look for you. The hard part is choosing, because an alert that fires for nothing teaches people to ignore alerts.

**Alert on what customers feel**, not on every cause:

| Alert | Why it matters | Rough rule |
|---|---|---|
| Error rate high | Customers see failures | More than 2% of requests 5xx for 5 minutes |
| Slow | Customers wait | p95 over 1 s for 10 minutes |
| Payments not settling | Money taken, orders not paid | `payments_settled_total{result="paid"}` flat for 30 minutes at lunch, or any `mismatch` |
| Outbox stuck | Nothing downstream hears anything | `outbox_unpublished` above 100 for 5 minutes |
| Jobs failing for good | Work silently lost | Any webhook delivery or job "failed for good" |
| Dead letters | Events nobody could handle | Any message in `events:dead` |
| Breaker open | A service can't reach another | Open for more than 2 minutes |

**Don't** alert on "CPU at 80%" or "one request failed". High CPU with happy customers is a busy day, not an emergency. Put those on a dashboard instead.

Each alert should say what's wrong, how bad, and where to look first, ideally with a link to a short "what to do" note (a **runbook**). Prometheus's Alertmanager or Grafana sends alerts by email, chat, or a phone call for the serious ones. (SLOs and Chaos 1 replaces the first two rows with burn-rate alerts, which are these rules grown up.)

**Health checks are not alerts.** `/livez` and `/readyz` (Production Config and Docker 1) tell the *platform* whether to restart a container or send it traffic. Alerts tell *people*.

## The Python in this lesson
<!-- bite: 4a089df9-92be-4e49-a910-70a097b85f05 -->

1. **`uuid.uuid4().hex` for ids**: 32 hex characters for a trace id, 16 for a span id, matching the W3C `traceparent` shape the core subject teaches. Parsing validates lengths and hex-ness and refuses anything else, because a malformed header from the internet must mint a fresh trace, never crash a request.
2. **Hooks on `g` again**: the trace context lives where `g.request_id` and `g.current_user` live, request-scoped per worker thread. Worker threads (consumer, relay, saga runner) have no `g`, so they take the parent context explicitly from the envelope or job row. That asymmetry is Flask's honest shape, stated rather than hidden.
3. **A context manager for spans**: `start_as_current`-style blocks record duration on exit including exceptions, and children started inside naturally share the trace id. No library call is needed for the mechanism.
4. **Bounded span storage**: a capped ring (`collections.deque(maxlen=...)`) so tracing can never become the leak Profiling hunts next lesson.
5. **Metrics rules inherited**: route labels in server spans come from the matched rule template (part 2's cardinality rule), never the raw URL.

## Your project so far
<!-- bite: c1abc695-f0b8-474f-89e0-a243374faff3 -->

```text
mama-put/
├── ops/jaeger (container, named)      ← production path: trace receiver + UI, queued in About
└── api + notifications + worker/
    └── app/shared/
        ├── tracing.py                 ← NEW: make/parse traceparent, start_span, span ring
        ├── hooks.py                   ← trace hooks beside request-id + logger hooks
        └── events/outbox.py           ← envelope gains the traceparent carrier
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b2f3b024-cfe4-4fe1-846a-dcb0a26847b0 -->

1. **Trusting a malformed header.** Validate lengths and hex, or mint fresh. A bad `traceparent` must never 500 a request.
2. **Forgetting the stream hop.** HTTP and gRPC propagate by our wrappers; the outbox envelope does not propagate itself. Inject at write time, extract at handle time.
3. **Personal data in span attributes.** Same rule as logs: ids and results only.
4. **Unbounded span storage.** A per-request list that never evicts is a slow-motion outage. Cap it.
5. **Alerting on causes.** CPU and single failures page people for non-events. Alert on customer-visible symptoms; graph the causes.
6. **Confusing health checks with alerts.** Probes steer the platform; alerts wake people. Different audiences, different thresholds.

## Check your understanding
<!-- bite: 3b087551-e226-450f-bf4f-25de55f5a121 -->

Try each one before you open the answer.

1. <!-- q: exact id="da3a416a" answer="398" -->
   In the trace, handling `order.paid` takes 412 ms. How many of those milliseconds is the email-provider POST?

   <details><summary>Answer</summary>

   398 ms of the 412 ms, essentially the whole handling time. GetContact (6 ms) and GetDish (3 ms) are noise next to it. That's the trace's job: one look finds the slow step.

   </details>

2. <!-- q: open id="fef66eb8" -->
   Notifications' `GetContact` span joined the API webhook's trace. What carried the context on each hop, and what still needed hand-carrying?

   <details><summary>Answer</summary>

   HTTP carried `traceparent` in headers and gRPC carried it in call metadata beside `x-request-id` (our wrappers write both). The stream hop needed hand-carrying: the envelope `trace` field, injected at outbox write time and extracted at handle time, because Redis Streams know nothing of trace context.

   </details>

3. <!-- q: mcq id="daf6b2b0" -->
   Which of these deserves a page at 03:00?

   - [x] Payments settled flat for 30 minutes at lunch (money taken, nothing settling)
   - [ ] CPU at 80% with all RED graphs green
   - [ ] One request failed with a 500
   - [ ] Outbox count printed in a debug log

   <details><summary>Answer</summary>

   The flat payments counter: customers paid and orders aren't being marked paid. CPU and single failures are dashboard material; alerts fire on customer-visible symptoms with runbooks attached.

   </details>

4. <!-- q: open id="0e556694" -->
   A request arrives with header `traceparent: garbage`. What should happen, and why is refusing it silently the right answer?

   <details><summary>Answer</summary>

   Parse fails validation (wrong shape, lengths or non-hex), so the hook mints a fresh trace id and serves the request normally. The header is untrusted input from the internet; a tracing detail must never become a 500, and a fresh trace is complete and honest.

   </details>

5. <!-- q: gap id="fb34324d" answers="traceparent" -->
   The standard header the HTTP and gRPC hops use to carry trace context between services is ___.

   <details><summary>Answer</summary>

   `traceparent` (W3C trace context): version, 32-hex trace id, 16-hex parent span id, sampled flag. Read on the way in, written on the way out, and injected by hand into our outbox envelope across the stream.

   </details>

## Practice
<!-- bite: fc9e6cd7-38bd-4c41-b0cf-b65f9d89f989 -->

1. Wire the hand context through API, worker and notifications (headers, gRPC metadata, envelope), and place a test order end to end.
2. Find its trace as span log lines, confirm the slow step stands out, then add the envelope carrier and watch handling join the same trace id.
3. Write the alert rules table into `ops/rules/alerts.yml` with runbook stubs.

**Done when** one payment's whole journey shares a single trace id in the logs (webhook, transaction, relay, handling, provider POST); a slow provider call is identifiable from its span duration alone; log lines carry the matching `traceId`; and each alert rule names its runbook.

## Before moving on
<!-- bite: ac380e34-845e-4a41-8700-e151431a7459 -->

One payment can now be followed through every service and every millisecond it spent, and the alerts that remain are the ones customers would feel.

Profiling is next: when the *whole* server slows down at lunch, not one trace, every request, the question changes from "which step" to "which function, and why is one worker thread busy while its mates wait".

**Next:** [[backend/frameworks/flask/08-production/078-profiling|Profiling: Where Lunchtime's Time Goes]]. Where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer.

## Related
<!-- bite: 77d8996e-35f2-4826-a68b-24c37d5632ba -->

- [[backend/frameworks/flask/08-production/076-observability-2|Previous: Observability 2]]
- [[backend/frameworks/flask/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]] — burn-rate alerts replacing the rough thresholds here
- [[backend/14-production-engineering/03-distributed-tracing/index|Distributed Tracing]] — the core subject's hand-written traceparent lab this lesson mirrors

## About this lesson
<!-- bite: 19665f10-51ff-4233-bfbc-f99db042f87f -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/077-observability-3|Observability 3]] in Flask idiom (hand-written `traceparent` span context on `g` through factory hooks, carried in HTTP headers, sync gRPC metadata and the outbox envelope; OpenTelemetry SDK and Jaeger named as the production path, not installed or run here), and not run as a whole. Verified in scratch while writing: traceparent make/parse round-trip, malformed-header refusal, header continuation through a Flask test client with the response stamped. No new routes: the pin stays **60**. Live risks queued: OpenTelemetry Python SDK package names and instrumentation ordering for WSGI/psycopg/redis/gRPC in the installed versions, BatchSpanProcessor flush at worker shutdown, and Jaeger receiving the hand context unchanged.
- **Level:** Advanced. Lesson 77, part 3 of 3 on observability, in [[backend/frameworks/flask/index|Flask]]. Covers hand-written trace context for Flask services (traceparent propagation across HTTP, gRPC and the event stream), the OpenTelemetry production path by name, custom spans and log/trace correlation, sampling, and alerts on customer-visible symptoms with runbooks.
