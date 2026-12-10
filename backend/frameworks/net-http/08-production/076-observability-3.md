---
id: 89789bd6-cfbc-4637-b38d-410ffa1be14a
---

# Observability 3: Traces and Alerts

**This lesson carries on from [[backend/frameworks/net-http/08-production/075-observability-2|Observability 2: Metrics]].**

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
4. **`WithBatcher`** sends spans in batches in the background, so tracing never slows a request down by waiting on Jaeger. The shutdown function sends the last batch: without it, the spans from the final seconds before a restart are lost. It gets `context.WithoutCancel` because `ctx` is already cancelled by the time it runs (lesson 15's trick).
5. **No endpoint, no sending**, but spans and trace IDs still exist, so logs still carry `trace_id`. Tests and laptops don't need Jaeger running.

### HTTP in, HTTP out

Wrap the whole root handler in `run`:

```go
srv := &http.Server{
	Addr:    getenv("ADDR"),
	Handler: otelhttp.NewHandler(app.New(deps), "http.server"),
	// ... lesson 1's timeouts
}
```

`otelhttp.NewHandler` starts a span for every request, continuing the caller's trace if there's a `traceparent` header, and puts the span in `r.Context()`, so everything below (logs, gRPC calls, queries) joins it. It starts before the mux, so it can't know the route; `HTTPMetrics.Wrap`, sitting at the mux, renames the span once it does, with one more line after `mux.ServeHTTP`:

```go
trace.SpanFromContext(r.Context()).SetName(r.Method + " " + route)
```

Now spans are named `GET /v2/menu/{id}`, the same as the metrics' labels.

For calls out, give lesson 17's Paystack client a traced transport:

```go
client := &http.Client{Timeout: 10 * time.Second, Transport: otelhttp.NewTransport(http.DefaultTransport)}
```

Every call to Paystack becomes a span, with its duration and status, inside whatever request made it. When checkout is slow, the trace shows whether it was us or them. (The `traceparent` header goes to Paystack too; it's harmless, and some providers even use it.)

### gRPC

One option on each side, lesson 22's server and lesson 25's client:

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

Prometheus decides when an alert fires; a companion program, **Alertmanager**, decides who hears about it (email, chat, phone) and stops the same alert arriving fifty times. Lesson 29's server runs it beside Prometheus.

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
<!-- bite: 62c5d744-3a60-425c-ab3d-e869ef88531c -->

1. **Wrapping a `slog.Handler`**: Embed it and replace `Handle` (and `WithAttrs`, `WithGroup`) to add fields to every record.
2. **`LogValue() slog.Value`**: The `slog.LogValuer` interface. A type with it decides how it's logged, so secrets can't leak by accident.
3. **`*Context` logging, `log.InfoContext(ctx, ...)`**: Gives the handler the context, which is where the trace lives.
4. **`r.Pattern`** (Go 1.23): The route pattern a `ServeMux` matched, set on the request it handled. Copies made with `r.WithContext` don't see it.
5. **`promauto.With(reg)`**: Makes metrics already registered on your own registry. `CounterVec`, `HistogramVec` and `Gauge` are the shapes; `WithLabelValues` picks a series.
6. **`NewGaugeFunc`**: A gauge whose value comes from your function each time Prometheus asks.
7. **`promhttp.HandlerFor(reg, ...)`**: An `http.Handler` that serves a registry's metrics in Prometheus's text format.
8. **`otel.SetTracerProvider` and `otel.SetTextMapPropagator`**: Set once in `run`; every instrumented library uses them.
9. **`otelhttp.NewHandler`, `otelhttp.NewTransport`**: Spans for HTTP in and out, with the trace in the context and the `traceparent` header.
10. **`grpc.StatsHandler(otelgrpc.NewServerHandler())`**: Spans for every gRPC call, on each side.
11. **`propagation.MapCarrier` and `propagation.HeaderCarrier`**: Somewhere to write and read trace headers: a map for the outbox, `http.Header` (and so `nats.Header`) for messages.
12. **A type conversion between same-shaped maps, `http.Header(msg.Headers())`**: Both are `map[string][]string`, so Go converts one to the other directly.
13. **`testutil.GatherAndCompare`** and **`tracetest.NewInMemoryExporter`**: Check exactly which metrics and spans your code produced.

## Your project so far
<!-- bite: 6062e113-c3f0-4cf9-acf9-e6b93c598af7 -->

```text
mama-put/
├── go.mod                         ← client_golang, otel, otel/sdk, otlptracegrpc, otelhttp, otelgrpc
├── deploy/
│   ├── prometheus.yml             ← NEW: scrape api, worker and notifications every 15 s
│   └── alerts.yml                 ← NEW: errors, latency, events stuck, payment mismatch, no orders
├── migrations/
│   └── 017_outbox_trace.sql       ← NEW: outbox.trace_parent
├── cmd/
│   ├── api/main.go                ← obs.NewLogger, SetupTracing, otelhttp.NewHandler, admin server with /metrics
│   ├── worker/main.go             ← the same, on :9101
│   └── notifications/main.go      ← the same, on :9102; otelgrpc client handler
└── internal/
    ├── obs/                       ← NEW: shared by every service
    │   ├── logs.go                ← NewLogger: JSON, service and version, trace_id and span_id
    │   ├── tracing.go             ← SetupTracing: propagator, resource, sampler, batcher, shutdown
    │   ├── metrics.go             ← HTTPMetrics.Wrap at the mux, labelled by r.Pattern; renames the span
    │   └── obs_test.go            ← trace fields in logs, route labels, gRPC and NATS propagation
    ├── app/app.go                 ← HTTPMetrics.Wrap around each mux
    ├── outbox/outbox.go           ← Add saves traceparent; the relay publishes it as a header
    ├── orders/ · payments/        ← business counters; outbox age, pool and stream gauges
    ├── grpcapi/server.go          ← otelgrpc server handler
    └── notifications/
        ├── consumer.go            ← a consumer span from the message's traceparent; events_handled_total
        └── customers.go           ← Contact.LogValue hides the details
```

## Common mistakes
<!-- bite: 8dea43b3-6dd2-4322-b379-5fc31ff3ec7b -->

1. **Logging sentences.** Nobody can search them. Named fields, as JSON.
2. **`log.Info` instead of `log.InfoContext`.** The line loses its trace ID.
3. **Logging personal details or tokens.** Logs are read by many and kept long. IDs only; `LogValue` for anything sensitive.
4. **A label from the raw path, a user ID or an email.** Cardinality explodes. Labels come from small fixed sets: route patterns, status codes, outcomes.
5. **Metrics middleware outside the `r.WithContext` copies.** `r.Pattern` is empty. Wrap the mux itself.
6. **Averages instead of percentiles.** The average hides the customers who waited 8 seconds.
7. **`/metrics` on the public port.** It tells strangers a lot. A separate admin port.
8. **No tracer shutdown.** The last spans before every restart are lost.
9. **Losing the trace across the outbox.** Save `traceparent` with the event.
10. **Sampling each service separately.** Half-kept traces are useless. `ParentBased`.
11. **Alerts on causes, and too many of them.** People learn to ignore them. Alert on what customers feel, with `for:`.
12. **No test for the logs and metrics.** They break silently, and you find out during the incident.

## Check your understanding
<!-- bite: 5f214173-9114-4779-a2ff-017db272c711 -->

1. Ada never got her receipt. Walk through how you'd find out why, starting from the request ID on her payment screen.
2. Why is `route="GET /v2/menu/{id}"` a good label, and `path="/v2/menu/7"` a dangerous one?
3. A metrics middleware placed first in the chain reports every request as `unmatched`. Why, and where should it go?
4. Why does the outbox save `traceparent`, when `otelhttp` and `otelgrpc` carry it automatically?
5. Which single metric would tell you that receipts, partner webhooks and kitchen updates are all behind, and why does it catch so many different causes?
6. Why `ParentBased(TraceIDRatioBased(0.1))`, and not just `TraceIDRatioBased(0.1)` in each service?

<details>
<summary>Answers, after your attempt</summary>

1. Search the API's logs for the request ID; that line has the `trace_id`. Open the trace in Jaeger (or search all logs for the `trace_id`): it shows the webhook being settled, then whether notifications handled `order.paid`, whether `GetContact` and `GetDish` worked, and whether the send happened. Wherever the trace stops is where it went wrong, and the log lines with that `trace_id` from that service give the error. If there's no notifications part at all, check `mamaput_outbox_oldest_unpublished_seconds`: the event may still be waiting.
2. A route pattern comes from a small, fixed set (one per route in the code), so it makes a handful of series. A raw path has a new value for every dish ID, order ID and bot's guess, so each becomes a new series stored forever, until Prometheus runs out of memory.
3. The mux writes `r.Pattern` onto the request it was given, and the middleware below the first one made copies with `r.WithContext`, so the first middleware's request is never filled in. Put `Wrap` directly around the mux, inside the chain.
4. Because the event leaves the request behind: it waits in a table and is published later by another program, the relay, where the original request's context no longer exists. Saving `traceparent` with the event lets the relay put it on the message, so notifications can continue the same trace.
5. `mamaput_outbox_oldest_unpublished_seconds`. Every one of those depends on events leaving the outbox, so NATS being down, the relay being stuck or the worker not running all show up as one number climbing.
6. With `ParentBased`, a service follows its caller's decision: if the trace was kept upstream, it's kept here too, so every trace is either whole or not kept at all. Sampling 10% separately in each service would keep a different 10% in each, leaving traces with missing pieces.

</details>

## Practice
<!-- bite: 6e246705-06d6-4753-ab8e-e3dd2d644d29 -->

1. Write `internal/obs` and its tests: trace fields in logs (including through `logger.With`), the route-label test above, and gRPC propagation with `tracetest`.
2. Add `LogValue` to `notifications.Contact` and `auth.User`, and a test that a logged user shows only the ID and role.
3. Add the business counters and the gauges (outbox age, pool, kitchen streams, breakers), and look at each in Prometheus while you place and pay for orders.
4. Save `traceparent` in the outbox, publish it as a header, continue it in notifications, and find one payment's whole trace in Jaeger, across three services.
5. Load `deploy/alerts.yml` into Prometheus (`rule_files:` in `prometheus.yml`), stop the worker, and watch `EventsStuck` go from pending to firing on Prometheus's Alerts page.
6. Make a small Prometheus dashboard (or Grafana, if you like) with the four golden signals for the API.

**Done when** every log line is JSON with `service`, `version` and, inside a request or event, `trace_id`; no log line contains an email address, phone number or token; `/metrics` on the admin port shows `http_requests_total` labelled by route pattern; one payment shows as a single trace across the API and notifications in Jaeger; stopping the worker makes `EventsStuck` fire; and `make test` passes.

## Before moving on
<!-- bite: 86d18a73-159f-4ee9-a60a-f94833bed8d9 -->

Mama Put can see itself now. Every service writes the same JSON lines with the same trace ID; Prometheus counts and times what matters, with labels that stay small; a trace follows Ada's payment from Paystack's webhook through the outbox and NATS into notifications and back to the API; and five alerts say "act now" only when customers would notice.

All of it, so far, runs on your laptop as separate `go run` commands and `docker run`s, with settings scattered across environment variables you have to remember. Production needs it packaged and predictable: settings checked when a program starts, health checks a machine can ask, programs that stop politely, small images, and the whole system started with one command. That's the next lesson.

## Related
<!-- bite: a29019c8-29cf-4159-bff4-843a7a7eb677 -->

- [[backend/frameworks/net-http/08-production/084-production-config-and-docker-1|Next: Production Config and Docker]]
- [[backend/frameworks/express/08-production/074-observability-1|The same lesson in Express]] — pino, prom-client and the Node OpenTelemetry SDK
- [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] — the first logger and the status recorder
- [[backend/frameworks/net-http/02-the-core-backend/009-errors-1|Errors and Structured Responses]] — request IDs in the context
- [[backend/frameworks/net-http/07-more-than-one-service/060-splitting-out-a-microservice-1|Splitting Out a Microservice]] — the outbox the trace now passes through

## About this lesson
<!-- bite: c276e078-cbdf-43ba-8ce7-82232a0a9072 -->

**Level:** Advanced. Lesson 27 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later (`r.Pattern` needs 1.23), Prometheus's `client_golang`, and OpenTelemetry for Go with the `otelhttp` and `otelgrpc` instrumentation. Covers logs, metrics and traces and what each answers, a shared JSON `slog` logger with trace IDs through a wrapped handler, request IDs and trace IDs together, what never to log and `LogValue` for types that hide their own secrets, the four golden signals and business metrics, route labels from `r.Pattern` and why the middleware must wrap the mux, cardinality, gauges computed at scrape time, the Go and process collectors, an admin port for `/metrics`, PromQL basics, OpenTelemetry setup with a propagator, resource, parent-based sampling and a batching OTLP exporter, tracing HTTP in and out, gRPC with stats handlers, carrying the trace through the outbox and NATS headers, alerts on symptoms with Alertmanager, and testing logs, metrics and traces.

Split from the old lesson *Observability* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/08-production/074-observability-1|Observability 1: Logs You Can Search]], [[backend/frameworks/net-http/08-production/075-observability-2|Observability 2: Metrics]].
