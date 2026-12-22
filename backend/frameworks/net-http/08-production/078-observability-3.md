---
id: 89789bd6-cfbc-4637-b38d-410ffa1be14a
---

# Observability 3: Traces and Alerts

**A trace is one request's whole journey, made of spans: pieces of work with a start, an end, a name and a parent.**

## Before you start
<!-- bite: dbacae20-a3cf-437b-a664-49c76bf493fb -->

You should have:

1. The shared logger, trace IDs and `internal/obs` from [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]], and the metrics and admin port from [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]].
2. The outbox the trace must cross, from [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]], and the gRPC client and server from [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]] and [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]].

After this lesson you will be able to:

1. Trace a request through HTTP, gRPC, the outbox and NATS with OpenTelemetry, and read it in Jaeger.
2. Keep whole traces or none, with parent-based sampling.
3. Write alerts on symptoms customers feel, with a `for:` that stops blips paging.
4. Test the logs, metrics and traces themselves.

## What a trace is
<!-- bite: ae39f7e8-0d4b-49f5-9d51-b8bd3442dd9c -->

Ada's receipt was late, not lost. Metrics show the API is slow; logs show payment settled at 12:40:03 and the receipt sent at 12:40:41. Where did those 38 seconds go, and which program was holding them? How do you watch one request's whole journey, and wake a person only when customers would feel it? **OpenTelemetry starts them for HTTP and gRPC automatically, carries the trace ID between programs, and sends them to Jaeger; the outbox hop is ours to carry by hand, saved with the event.**

This is part 3 of 3. [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]] wrote the logs, [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] counted the numbers. This part follows one request.

## Terms used in this lesson
<!-- bite: 87721444-feab-40e4-a3c8-811ef335aa55 -->

1. **Span**: This is one piece of work in a trace, with a start, an end, a name and a parent: "the API handled `POST /webhooks/paystack`", "notifications called `GetContact`".
2. **Sampling**: This is keeping only some traces (say 10%), because keeping every one costs too much. **Parent-based** sampling means a service follows its caller's decision, so a trace is kept whole or not at all.
3. **Symptom**: This is what customers feel (5xx rate, p95 latency, events stuck). A **cause** is what produced it (a down database, a full pool). Alert on symptoms; keep causes as tickets and dashboards.
4. **Alertmanager**: This is Prometheus's companion: Prometheus decides when an alert fires, Alertmanager decides who hears about it, and stops the same alert arriving fifty times.

## Step 5: traces with OpenTelemetry
<!-- bite: 348abab5-a39f-47ac-a0f8-f8754c56c899 -->

Logs say *what*, metrics say *how much*; a trace shows *where the time went*, across every service, for one request. `internal/obs/tracing.go`:

```go
// Package obs sets up logs, metrics and traces the same way in every service.
package obs

import (
	"context"
	"errors"

	"go.opentelemetry.io/otel"
	"go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracegrpc"
	"go.opentelemetry.io/otel/propagation"
	"go.opentelemetry.io/otel/sdk/resource"
	sdktrace "go.opentelemetry.io/otel/sdk/trace"
	semconv "go.opentelemetry.io/otel/semconv/v1.26.0"
)

// SetupTracing sends this service's traces to an OpenTelemetry collector (or Jaeger) at endpoint.
// With no endpoint, tracing still works inside the process (IDs in logs), and nothing is sent.
// The returned function flushes waiting spans; call it on shutdown.
func SetupTracing(ctx context.Context, service, version, endpoint string, sampleRatio float64) (func(context.Context) error, error) {
	otel.SetTextMapPropagator(propagation.NewCompositeTextMapPropagator(propagation.TraceContext{}, propagation.Baggage{}))

	res, err := resource.Merge(resource.Default(), resource.NewWithAttributes(semconv.SchemaURL,
		semconv.ServiceName(service), semconv.ServiceVersion(version)))
	if err != nil && !errors.Is(err, resource.ErrSchemaURLConflict) {
		return nil, err
	}
	opts := []sdktrace.TracerProviderOption{
		sdktrace.WithResource(res),
		sdktrace.WithSampler(sdktrace.ParentBased(sdktrace.TraceIDRatioBased(sampleRatio))),
	}
	if endpoint != "" {
		exp, err := otlptracegrpc.New(ctx, otlptracegrpc.WithEndpoint(endpoint), otlptracegrpc.WithInsecure())
		if err != nil {
			return nil, err
		}
		opts = append(opts, sdktrace.WithBatcher(exp))
	}
	tp := sdktrace.NewTracerProvider(opts...)
	otel.SetTracerProvider(tp)
	return tp.Shutdown, nil
}
```

In each `run`, near the top:

```go
shutdownTracing, err := obs.SetupTracing(ctx, "api", version, getenv("OTEL_ENDPOINT"), sampleRatio)
if err != nil {
	return err
}
defer shutdownTracing(context.WithoutCancel(ctx))
```

1. **The propagator** decides how trace IDs travel: `TraceContext` is the W3C `traceparent` header from step 2. Set it once, globally, and every instrumented library uses it.
2. **The resource** says who's sending: `service.name` is how Jaeger groups spans by service.
3. **The sampler.** `TraceIDRatioBased(0.1)` keeps 10% of traces; `1.0` keeps them all (development). `ParentBased` means "if the caller's trace was kept, keep mine too", so a trace is never kept in one service and dropped in the next. In production, 10% of Mama Put's traffic is plenty to see where time goes.
4. **`WithBatcher`** sends spans in batches in the background, so tracing never slows a request down by waiting on Jaeger. The shutdown function sends the last batch: without it, the spans from the final seconds before a restart are lost. It gets `context.WithoutCancel` because `ctx` is already cancelled by the time it runs ([[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]' trick).
5. **No endpoint, no sending**, but spans and trace IDs still exist, so logs still carry `trace_id`. Tests and laptops don't need Jaeger running.

### HTTP in, HTTP out

Wrap the whole root handler in `run`:

```go
srv := &http.Server{
	Addr:    getenv("ADDR"),
	Handler: otelhttp.NewHandler(app.New(deps), "http.server"),
	// ... [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]' timeouts
}
```

`otelhttp.NewHandler` starts a span for every request, continuing the caller's trace if there's a `traceparent` header, and puts the span in `r.Context()`, so everything below (logs, gRPC calls, queries) joins it. It starts before the mux, so it can't know the route; `HTTPMetrics.Wrap`, sitting at the mux, renames the span once it does, with one more line after `mux.ServeHTTP`:

```go
trace.SpanFromContext(r.Context()).SetName(r.Method + " " + route)
```

Now spans are named `GET /v2/menu/{id}`, the same as the metrics' labels.

For calls out, give [[backend/frameworks/net-http/05-what-real-products-need/037-payments-and-webhooks-1|Payments and Webhooks 1]]' Paystack client a traced transport:

```go
client := &http.Client{Timeout: 10 * time.Second, Transport: otelhttp.NewTransport(http.DefaultTransport)}
```

Every call to Paystack becomes a span, with its duration and status, inside whatever request made it. When checkout is slow, the trace shows whether it was us or them. (The `traceparent` header goes to Paystack too; it's harmless, and some providers even use it.)

### gRPC

One option on each side, [[backend/frameworks/net-http/06-other-ways-to-talk/055-grpc-1|gRPC 1]]' server and [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]' client:

```go
grpc.NewServer(grpc.StatsHandler(otelgrpc.NewServerHandler()), /* interceptors as before */)
grpc.NewClient(addr, grpc.WithStatsHandler(otelgrpc.NewClientHandler()), /* credentials as before */)
```

A **stats handler** sees every call's start and end, below the interceptors, so it measures the whole call. The test's spans, both sides of one call in one trace:

```text
mamaput.menu.v1.MenuService/GetDish kind=server
mamaput.menu.v1.MenuService/GetDish kind=client
handle order.paid kind=internal
```

### NATS, through the outbox

NATS messages have headers, like HTTP, so the trace can ride in them. But our events don't go straight from the request to NATS: they wait in the outbox, and the relay sends them later, from another program. By then the request's trace is long gone. So the trace context is saved **with the event**, when it's written. `migrations/017_outbox_trace.sql`:

```sql
ALTER TABLE outbox ADD COLUMN trace_parent text;
```

In `outbox.Add`, capture it from the context:

```go
carrier := propagation.MapCarrier{}
otel.GetTextMapPropagator().Inject(ctx, carrier)
_, err = tx.Exec(ctx, "INSERT INTO outbox (type, version, data, trace_parent) VALUES ($1, $2, $3, NULLIF($4, ''))",
	eventType, version, b, carrier.Get("traceparent"))
```

The relay puts it in the message's headers, publishing with `PublishMsg` instead of `Publish`:

```go
msg := nats.NewMsg(events.Subject(e.Type))
msg.Data = b
if traceParent != "" {
	msg.Header.Set("traceparent", traceParent)
}
_, err := r.JS.PublishMsg(ctx, msg, jetstream.WithMsgID(e.ID))
```

and notifications' consumer picks it up and starts its span as a child:

```go
ctx := otel.GetTextMapPropagator().Extract(ctx, propagation.HeaderCarrier(http.Header(msg.Headers())))
ctx, span := otel.Tracer("notifications").Start(ctx, "handle "+e.Type,
	trace.WithSpanKind(trace.SpanKindConsumer),
	trace.WithAttributes(attribute.String("event.id", e.ID)))
defer span.End()
```

`nats.Header` is a `map[string][]string`, the same shape as `http.Header`, so it converts directly and `HeaderCarrier` reads and writes it. (Because `HeaderCarrier` uses `http.Header`'s rules, it writes the key as `Traceparent`; reading it back the same way works either way.)

Now open Jaeger, pick the `api` service, and find Ada's payment. One trace, in order: the API receiving Paystack's webhook and settling, then (after a short gap while the event waited for the relay) notifications handling `order.paid`, calling `GetContact` (a span in notifications *and* its twin in the API), calling `GetDish`, and sending. The gap is the outbox's wait, measured. If the receipt never came, the trace stops where it went wrong, and the log lines with that `trace_id` say why.

## Seeing one payment's trace
<!-- bite: ef5cf781-0dc8-438e-99de-56292d5de169 -->

![One payment trace: the webhook 48 ms (Postgres and Redis 12 ms of it), the relay 3 ms, then handling order.paid in notifications 412 ms, of which GetContact is 6 ms, GetDish 3 ms and the email provider 398 ms, the slow step](../../../images/nh-trace.svg)

The email provider's 398 ms is the trace earning its keep: the logs say "receipt sent, eventually", the trace says which step ate the time, in which program.

**Databases.** For a span per query, add `github.com/exaring/otelpgx` as pgx's tracer (`config.ConnConfig.Tracer = otelpgx.NewTracer()`). Useful when you're hunting a slow query; leave it off until then, because a span per query is a lot of spans.

**Your own spans** for work worth seeing: `ctx, span := otel.Tracer("payments").Start(ctx, "settle")` and `defer span.End()`. On failure, `span.RecordError(err)` and `span.SetStatus(codes.Error, "...")`. Don't wrap every function; wrap the steps someone would ask about.

## Step 6: alerts that matter
<!-- bite: d50ee15c-b4e2-42fe-92c9-e939b3637684 -->

An alert wakes someone up, so each one must mean "a person needs to act, now". Alert on **symptoms customers feel**, not on every cause:

```yaml
# deploy/alerts.yml
groups:
  - name: mama-put
    rules:
      - alert: ManyServerErrors
        expr: sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 0.02
        for: 5m
        annotations: { summary: "More than 2% of API requests are failing" }

      - alert: SlowAPI
        expr: histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{route!~".*stream.*"}[5m]))) > 1
        for: 10m
        annotations: { summary: "p95 latency over 1 second for 10 minutes" }

      - alert: EventsStuck
        expr: mamaput_outbox_oldest_unpublished_seconds > 60
        for: 2m
        annotations: { summary: "Events have waited over a minute: receipts, partner webhooks and the kitchen are behind" }

      - alert: PaymentMismatch
        expr: increase(mamaput_payments_settled_total{outcome="mismatch"}[10m]) > 0
        annotations: { summary: "A payment amount didn't match its order. Look now." }

      - alert: NoOrders
        expr: sum(increase(mamaput_orders_placed_total[30m])) == 0 and on() hour() >= 7 and on() hour() < 20
        annotations: { summary: "No orders for 30 minutes during opening hours" }
```

1. **`for: 5m`** means the condition must hold for 5 minutes before anyone is woken. One bad scrape isn't an emergency.
2. **`EventsStuck`** covers a whole family of causes (NATS down, relay stuck, worker crashed) with one symptom.
3. **`PaymentMismatch`** has no `for`: one is too many.
4. **`NoOrders`** catches the failures every other alert misses: a broken deploy where everything answers 200 but nobody can actually order. (`hour()` is in UTC, which Prometheus always uses; Lagos is UTC+1, so this is 8am to 9pm there.)

The breaker opening, a retry, a dropped event: those are `WARN` logs and dashboard graphs, not alerts. If notifications' breaker is open for long, `EventsStuck` won't fire (the outbox is fine), but receipts are late; add a gentler alert, sent to a chat channel instead of a phone, for `mamaput_breaker_open == 1` for 10 minutes.

Prometheus decides when an alert fires; a companion program, **Alertmanager**, decides who hears about it (email, chat, phone) and stops the same alert arriving fifty times. [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]]' server runs it beside Prometheus.

## Step 7: testing what you log and measure
<!-- bite: b88b03d9-4152-47d3-8010-51ef237c0b25 -->

Logs, metrics and traces are output like any other, and they break like any other.

1. **Logs**: give the logger a `bytes.Buffer` as its writer, do the thing, and decode the JSON lines. Check a settled payment logs `reference` and `outcome`; check a log line made inside a span has `trace_id`; check a logged `Contact` shows `has_email` and **not** the address.
2. **Metrics**: a fresh `prometheus.NewRegistry()` per test, and `testutil` from `client_golang`. The test for `Wrap`:

```go
func TestHTTPMetricsUseTheRoute(t *testing.T) {
	reg := prometheus.NewRegistry()
	m := NewHTTPMetrics(reg)
	mux := http.NewServeMux()
	mux.HandleFunc("GET /v2/menu/{id}", func(w http.ResponseWriter, r *http.Request) {
		if r.PathValue("id") == "99" {
			w.WriteHeader(http.StatusNotFound)
		}
	})
	h := m.Wrap(mux)
	for _, p := range []string{"/v2/menu/1", "/v2/menu/2", "/v2/menu/99", "/wp-admin.php"} {
		h.ServeHTTP(httptest.NewRecorder(), httptest.NewRequest("GET", p, nil))
	}

	err := testutil.GatherAndCompare(reg, strings.NewReader(`
# HELP http_requests_total HTTP requests answered, by route and status code.
# TYPE http_requests_total counter
http_requests_total{code="200",route="GET /v2/menu/{id}"} 2
http_requests_total{code="404",route="GET /v2/menu/{id}"} 1
http_requests_total{code="404",route="unmatched"} 1
`), "http_requests_total")
	if err != nil {
		t.Fatal(err)
	}
}
```

Four requests, three series, and no `/v2/menu/1` or `/wp-admin.php` in sight. That's the cardinality rule, tested.

3. **Traces**: `tracetest.NewInMemoryExporter()` from the OpenTelemetry SDK, with `sdktrace.WithSyncer(exp)` so spans arrive at once. Make a gRPC call through `bufconn` with both stats handlers and check the client's and server's spans share a trace ID; publish through the relay with a span in the context and check the message's `traceparent` header has that trace ID. (These ran while writing this lesson.)

## The Go in this lesson
<!-- bite: c7117a36-6095-4142-8ad8-b88998333f0d -->

1. **`otel.SetTracerProvider` and `otel.SetTextMapPropagator`**: set once in `run`; every instrumented library uses them.
2. **`otelhttp.NewHandler`, `otelhttp.NewTransport`**: spans for HTTP in and out, with the trace in the context and the `traceparent` header.
3. **`grpc.StatsHandler(otelgrpc.NewServerHandler())`**: spans for every gRPC call, on each side.
4. **`propagation.MapCarrier` and `propagation.HeaderCarrier`**: somewhere to write and read trace headers: a map for the outbox, `http.Header` (and so `nats.Header`) for messages.
5. **A type conversion between same-shaped maps, `http.Header(msg.Headers())`**: both are `map[string][]string`, so Go converts one to the other directly.
6. **`tracetest.NewInMemoryExporter`**: collects spans in a test, so propagation can be checked without Jaeger.

## Your project so far
<!-- bite: da97d0b0-d8c6-4aa0-a232-614dd1f2c323 -->

```text
mama-put/
├── go.mod                         ← otel, otel/sdk, otlptracegrpc, otelhttp, otelgrpc
├── deploy/
│   ├── prometheus.yml             ← from Observability 2, + rule_files for alerts
│   └── alerts.yml                 ← NEW: errors, latency, events stuck, payment mismatch, no orders
├── migrations/
│   └── 017_outbox_trace.sql       ← NEW: outbox.trace_parent
└── internal/
    ├── obs/
    │   ├── logs.go · metrics.go   ← from Observability 1-2
    │   └── tracing.go             ← NEW: SetupTracing: propagator, resource, sampler, batcher, shutdown
    ├── outbox/outbox.go           ← Add saves traceparent; the relay publishes it as a header
    ├── grpcapi/server.go          ← otelgrpc server handler
    └── notifications/
        └── consumer.go            ← a consumer span from the message's traceparent
```

Only the new and changed files are shown. Each `cmd/*/main.go` also gains its `SetupTracing` call, the `otelhttp.NewHandler` wrap, and the admin server from part 2.

## Common mistakes
<!-- bite: bd5d2305-e529-43f7-af66-1b1f93cadd9c -->

1. **No tracer shutdown.** The last spans before every restart are lost.
2. **Losing the trace across the outbox.** Save `traceparent` with the event.
3. **Sampling each service separately.** Half-kept traces are useless. `ParentBased`.
4. **Alerts on causes, and too many of them.** People learn to ignore them. Alert on what customers feel, with `for:`.
5. **No test for the traces.** Propagation breaks silently, and you find out during the incident.
6. **Tracing on the public path with a global registry someone else overwrites.** Set the provider and propagator once, in `run`, in every service the same way.

## Check your understanding
<!-- bite: 1573e275-9b14-4170-a9da-d793c8fe3d2b -->

Try each one before you open the answer.

1. <!-- q: open id="9e24f26b" -->
   Ada never got her receipt. Walk through how you'd find out why, starting from the request ID on her payment screen, using everything parts 1 to 3 built.

   <details><summary>Answer</summary>

   Search the API's logs for the request ID; that line also has the `trace_id`. Open the trace in Jaeger (or search all logs for the `trace_id`): it shows the webhook being settled, then whether notifications handled `order.paid`, whether `GetContact` and `GetDish` worked, and whether the send happened. Wherever the trace stops is where it went wrong, and the log lines with that `trace_id` from that service give the error. If there is no notifications part at all, check `mamaput_outbox_oldest_unpublished_seconds`: the event may still be waiting in the outbox.

   </details>

2. <!-- q: open id="57ac3cba" -->
   Why does the outbox save `traceparent`, when `otelhttp` and `otelgrpc` carry it automatically?

   <details><summary>Answer</summary>

   Because the event leaves the request behind: it waits in a table and is published later by another program, the relay, where the original request's context no longer exists. Saving `traceparent` with the event lets the relay put it on the message, so notifications can continue the same trace, gap and all.

   </details>

3. <!-- q: mcq id="43415bc4" -->
   Why `ParentBased(TraceIDRatioBased(0.1))`, and not just `TraceIDRatioBased(0.1)` in each service?

   - [ ] 0.1 is too low for a single service
   - [x] With `ParentBased`, a service follows its caller's decision, so every trace is whole or not kept at all
   - [ ] Sampling must never happen twice
   - [ ] The ratio applies to spans, not traces

   <details><summary>Answer</summary>

   Sampling 10% separately in each service keeps a different 10% in each, leaving traces with missing pieces — the API's half of a payment and no notifications half. `ParentBased` makes the root's decision stick, so a kept trace is complete.

   </details>

4. <!-- q: open id="b76e0faa" -->
   Which alert catches "receipts, partner webhooks and the kitchen are all behind", and why does one alert cover so many causes? When would you *not* want it paging at 3 a.m.?

   <details><summary>Answer</summary>

   `EventsStuck`: `mamaput_outbox_oldest_unpublished_seconds > 60` for 2 minutes. Everything customers feel next travels through the outbox, so NATS down, a stuck relay and a dead worker all arrive as one climbing number — a symptom, not three cause alerts. It pages only with its `for:` met; a blip under two minutes stays a graph, not a phone call. (Add the gentler chat-channel alert for a breaker open 10 minutes, which delays receipts without stalling the outbox.)

   </details>

5. <!-- q: mcq id="22ead0ee" -->
   An alert stops firing one minute after the underlying problem ends, even though its long window still looks bad. Which part of the rule did that?

   - [ ] The `for:` duration
   - [x] The short-window half of the condition (`and ... rate5m > ...`), which must also hold
   - [ ] Alertmanager's repeat interval
   - [ ] The annotation

   <details><summary>Answer</summary>

   The short window. Each symptom alert checks a long window (real damage?) and a short one (still happening?); when the short one clears, the alert resolves at once instead of lingering for the long window's sake.

   </details>

## Practice
<!-- bite: ddd6b0b1-ab3c-4460-a8a2-b7834709912f -->

1. Wire tracing into every service: `SetupTracing` in each `run`, `otelhttp.NewHandler`/`NewTransport`, the otelgrpc stats handlers, and the span rename after routing.
2. Save `traceparent` in the outbox (`017_outbox_trace`), publish it as a header from the relay, and continue it in notifications. Find one payment's whole trace in Jaeger, across three services.
3. Load `deploy/alerts.yml` into Prometheus, stop the worker, and watch `EventsStuck` go from pending to firing on Prometheus's Alerts page.
4. Write the tests from step 7 for traces: a `bufconn` gRPC call sharing one trace ID, and a relay publish carrying the header.

**Done when** one payment shows as a single trace across the API and notifications in Jaeger, with the outbox wait visible as a gap; stopping the worker makes `EventsStuck` fire; and the trace tests pass in `make test`.

## Before moving on
<!-- bite: 8d698674-a290-4c56-b71f-f2b9befbcba0 -->

Mama Put can see itself now. Every service writes the same JSON lines with the same trace ID; Prometheus counts and times what matters, with labels that stay small; a trace follows Ada's payment from Paystack's webhook through the outbox and NATS into notifications and back to the API; and five alerts say "act now" only when customers would notice.

All of it, so far, was found after customers felt it. At 12:41 the p95 alert fires: the traces show the menu handler taking 2 ms and the request taking 2 seconds. Where did the other time go, and why is one route making every route slow?

**Next:** [[backend/frameworks/net-http/08-production/079-profiling|Profiling: Where Lunchtime's Time Goes]]. CPU and heap profiles with `runtime/pprof`, flame graphs, and the goroutine nobody missed.

## Related
<!-- bite: 34636879-d775-41b9-b9fa-1722cbda9c45 -->

- [[backend/frameworks/net-http/08-production/077-observability-2|Previous: Observability 2]]
- [[backend/frameworks/express/08-production/077-observability-3|The same lesson in Express]] — the Node OpenTelemetry SDK and `x-request-id` across Redis Streams
- [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] — the outbox the trace now passes through

## About this lesson
<!-- bite: c276e078-cbdf-43ba-8ce7-82232a0a9072 -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged; not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 78, part 3 of 3 on observability, in [[backend/frameworks/net-http/index|net/http]]. Covers OpenTelemetry setup with a propagator, resource, parent-based sampling and a batching OTLP exporter, tracing HTTP in and out, gRPC with stats handlers, carrying the trace through the outbox and NATS headers, alerts on symptoms with Alertmanager, and testing traces. Written for Go 1.24 or later, OpenTelemetry for Go with the `otelhttp` and `otelgrpc` instrumentation.
- **History:** part 3 of the old lesson *Observability*, split on 2026-12-10; brought to the standard on 2026-12-12, its Go list, mistakes and quiz trimmed to this part. Parts 1 and 2: [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1: Logs You Can Search]] and [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2: Metrics]].
