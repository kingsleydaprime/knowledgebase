---
id: 20198cb2-4690-4f76-a8f9-7950bec1472a
---

# Observability 1: Logs You Can Search

**Observability is being able to tell what your running system is doing, and why, from the outside, without adding new code first. It comes from three kinds of signal: logs (what happened, line by line), metrics (numbers over time: how many, how fast, how full) and traces (one request's whole journey through every program it touched).** When Ada says "I paid at 12:40 and never got a receipt", observability is the difference between answering in two minutes and guessing for two hours.

## Before you start
<!-- bite: 248b184e-cd64-4087-83d4-442a5fe53e8c -->

You should have finished [[backend/frameworks/net-http/07-more-than-one-service/066-calling-services-safely-1|lesson 26]], with the API, the worker and the notifications service running. You've been logging since lesson 3 and putting a request ID in the context since lesson 7; this lesson builds on both.

After this lesson you will be able to:

1. Write structured JSON logs with `log/slog`, the same way in every service, with trace IDs on every line.
2. Follow one request across HTTP, gRPC and NATS with a single trace ID.
3. Decide what to log and what never to log, and make Go types hide their own secrets.
4. Measure the four golden signals and the business numbers with Prometheus's Go client, with labels that don't explode.
5. Trace requests with OpenTelemetry, and see them in Jaeger.
6. Write a few alerts that matter, and test that your logs and metrics say what you think.

## What to install
<!-- bite: ba801b88-1127-4d74-b26f-d3b1806b2819 -->

Two programs to look at the signals, in Docker:

```bash
docker run -d --name mamaput-jaeger -p 16686:16686 -p 4317:4317 jaegertracing/all-in-one:latest
docker run -d --name mamaput-prometheus -p 9090:9090 \
  -v "$PWD/deploy/prometheus.yml:/etc/prometheus/prometheus.yml" prom/prometheus:latest
```

1. **Jaeger** receives traces and shows them: the web page is `http://localhost:16686`, and `4317` is where services send traces, using **OTLP**, OpenTelemetry's standard protocol.
2. **Prometheus** collects metrics by asking each service for them every few seconds, and stores them. Its page is `http://localhost:9090`. It reads `deploy/prometheus.yml`, which step 4 writes.

Lesson 28 moves both into Docker Compose with everything else.

And the Go modules:

```bash
go get github.com/prometheus/client_golang@latest
go get go.opentelemetry.io/otel@latest go.opentelemetry.io/otel/sdk@latest
go get go.opentelemetry.io/otel/exporters/otlp/otlptrace/otlptracegrpc@latest
go get go.opentelemetry.io/contrib/instrumentation/net/http/otelhttp@latest
go get go.opentelemetry.io/contrib/instrumentation/google.golang.org/grpc/otelgrpc@latest
```

1. **`client_golang`** is Prometheus's own Go library for counting and timing things.
2. **`otel`** and **`otel/sdk`** are OpenTelemetry for Go: the API you call, and the machinery that collects and sends.
3. **`otlptracegrpc`** sends traces over OTLP to Jaeger (or any collector).
4. **`otelhttp`** and **`otelgrpc`** trace HTTP and gRPC for you, in and out.

## Where we stopped
<!-- bite: 164f8c27-3824-4181-b7e7-ffb8e10838c7 -->

It's 2pm. Ada writes to support: "I paid at 12:40 and never got a receipt." Support asks you. Where do you look?

1. The API's logs? Which of the API servers? Each prints lines like `payment settled` with no way to connect them to Ada.
2. The worker's relay? Did it publish? The log says "published 100" every half second, all afternoon.
3. Notifications? Did it get the event? Did it call the API for her contact? Did the breaker open? Did the mailer fail?

Five programs, three log streams, no common thread. You'd be reading timestamps and guessing. And separately: is the API slow today? Is it slower than last week? Is the outbox backing up right now? Nobody knows until a customer complains.

## Think of it like this
<!-- bite: 6958db62-f9e5-4047-990c-ea7b59eb3d56 -->

Mama Put's business has grown, and Mama can't watch everything herself. So she does three things.

She keeps a **notebook** by the till, and everyone writes a line when something happens: "12:40, order 42, Ada, paid". That's logs.

She puts a **tally board** on the wall: plates sold today, plates left, how long the queue is. She glances at it and knows how the day is going without reading the notebook. That's metrics.

And for the strange cases, she gives each order a **coloured ribbon**. Whoever touches the order (the till, the kitchen, the boy who sends texts) notes the ribbon's colour and the time. When something goes wrong with Ada's order, Mama finds every note with Ada's ribbon colour, in order, from every corner of the shop. That's a trace.

**Where the picture stops working.** In a real shop, people forget to write in the notebook. In our programs, most of the notes are written automatically, by the libraries, as long as we wire them up once. That's most of this lesson.

## Terms used in this lesson
<!-- bite: 8f5f3e98-c102-450c-b0c6-20f3b3025c63 -->

1. **Structured log**: This is a log line made of named fields (`"order_id": 42`), usually as JSON, instead of a sentence. Machines can search and filter it.
2. **Log level**: This is how important a line is: `DEBUG`, `INFO`, `WARN` or `ERROR`. Production usually keeps `INFO` and up.
3. **Metric**: This is a number measured over time. A **counter** only goes up (requests answered); a **gauge** goes up and down (requests in flight); a **histogram** sorts measurements into ranges (request times), so you can work out percentiles.
4. **Label**: This is a name-value pair that splits a metric into series, like `route="GET /v2/menu/{id}"`. Each combination of labels is a separate series stored over time.
5. **Cardinality**: This is how many different series a metric has. A label with a million possible values makes a million series, and takes Prometheus down.
6. **Percentile**: This is "p95 = 120 ms" meaning 95% of requests took 120 ms or less. Averages hide the slow ones; percentiles show them.
7. **Trace**: This is the whole journey of one request, made of **spans**.
8. **Span**: This is one piece of work in a trace, with a start, an end, a name and a parent: "the API handled `POST /webhooks/paystack`", "notifications called `GetContact`".
9. **Context propagation**: This is passing the trace ID from one program to the next, in an HTTP header, gRPC metadata or a message header, so the spans join up into one trace.
10. **Sampling**: This is keeping only some traces (say 10%), because keeping every one costs too much.

## Step 1: structured logs, the same in every service
<!-- bite: 3bff393c-e452-44f9-9692-67dc0ee4693d -->

Since lesson 3 we've logged with `log/slog`, Go's standard structured logger. Now every service makes its logger the same way, in a small shared package. `internal/obs/logs.go`:

```go
package obs

import (
	"context"
	"io"
	"log/slog"

	"go.opentelemetry.io/otel/trace"
)

// traceHandler adds the trace and span IDs from the context to every log line.
type traceHandler struct{ slog.Handler }

func (h traceHandler) Handle(ctx context.Context, r slog.Record) error {
	if sc := trace.SpanContextFromContext(ctx); sc.IsValid() {
		r.AddAttrs(slog.String("trace_id", sc.TraceID().String()), slog.String("span_id", sc.SpanID().String()))
	}
	return h.Handler.Handle(ctx, r)
}

func (h traceHandler) WithAttrs(as []slog.Attr) slog.Handler { return traceHandler{h.Handler.WithAttrs(as)} }
func (h traceHandler) WithGroup(n string) slog.Handler       { return traceHandler{h.Handler.WithGroup(n)} }

// NewLogger writes JSON lines, each naming the service, with trace IDs when there's a trace.
func NewLogger(w io.Writer, service, version string, level slog.Level) *slog.Logger {
	h := slog.NewJSONHandler(w, &slog.HandlerOptions{Level: level})
	return slog.New(traceHandler{h}).With("service", service, "version", version)
}
```

Each service's `run` starts with `logger := obs.NewLogger(stdout, "api", version, level)` (or `"notifications"`, `"worker"`). A line from inside a gRPC handler, from the test:

```json
{"time":"2026-11-22T07:12:17.545+01:00","level":"INFO","msg":"in handler","service":"api","version":"test","trace_id":"88f9a9f56d5913c89277f9d6b4ec0c06","span_id":"daf0376ca5f8fd9a"}
```

1. **A `slog.Handler` wrapper.** slog splits "making a log record" (the `Logger`) from "writing it" (the `Handler`). Our `traceHandler` embeds the JSON handler and changes one method, `Handle`, to add two fields before passing the record on. It's the same embedding trick as lesson 26's `wrappedStream`.
2. **The trace ID comes from the context.** That's why lesson 7 told you to use `InfoContext(ctx, ...)` and `ErrorContext(ctx, ...)`, not `Info(...)`: without the context, the handler has nothing to read the trace from. Every line logged while handling Ada's payment, in any service, now carries the same `trace_id`.
3. **`WithAttrs` and `WithGroup`** must be wrapped too, or a logger made with `logger.With("order_id", 42)` would quietly lose the trace fields. An easy thing to forget; the test catches it.
4. **`service` and `version` on every line.** When five programs' logs land in one place, the first question is always "which one said this?", and the second, during a deploy, is "the old version or the new one?". `version` comes from lesson 29's build, through `-ldflags`.
5. **JSON in production, always.** Lesson 3's text handler is pleasant on a laptop; set `LOG_FORMAT=text` there if you like. A log system can search `trace_id = "88f9..."` in JSON in milliseconds; it can't search sentences.

**Levels.** `INFO` for things that happened (order placed, payment settled, event handled), `WARN` for things that went wrong but were handled (retry, breaker opened, bad event dropped), `ERROR` for things a person should look at (a payment amount mismatch, a panic). `DEBUG` is off in production. `slog.LevelVar` lets you turn it on while running, with an admin route, when you're chasing something.

## Step 2: one ID across every service
<!-- bite: 713ace6e-05e2-4e02-b3cc-9e56c4594866 -->

Lesson 7's request ID tied together the lines of **one request in one program**. Now a single action (Ada's payment) crosses four: the API receives the webhook, the worker relays the event, notifications handles it, and notifications calls the API back over gRPC. We need an ID that travels with the work.

That ID is the **trace ID**, and OpenTelemetry carries it for us in a standard header, `traceparent`:

```text
traceparent: 00-88f9a9f56d5913c89277f9d6b4ec0c06-daf0376ca5f8fd9a-01
             │  └── trace ID (the whole journey)  └── parent span    └── sampled
             └── version
```

`otelhttp` reads it on incoming HTTP requests and writes it on outgoing ones; `otelgrpc` does the same with gRPC metadata. NATS messages are ours to handle (step 5). I tested it end to end: one span started in a test, a gRPC call through `otelgrpc` to a server, and a NATS message's headers; the trace ID was `88f9a9f56d5913c89277f9d6b4ec0c06` in the client, in the server's handler, in the message, and in the log line.

**And the request ID?** Keep it. It's what customers and the phone team see (lesson 7 put it in every problem response), and it's short and simple. Log both on the API's request lines. Support gets "request ID `r-7Gq2...`" from Ada's screenshot, searches the logs for it, finds the `trace_id` on that line, and then searches for the trace ID to see everything, everywhere.

## Step 3: what to log, and what never to log
<!-- bite: c701257c-7f26-40ca-a86c-ede9b17ddf6a -->

**Log** what you'd need to answer a question later:

1. **Every request**, once, at the end: method, route, status, duration, request ID (lesson 3 does this).
2. **Every change that matters**: order placed (ID, customer ID, dish ID, quantity), payment settled (reference, outcome), status changed, event handled (event ID, type), message sent (event ID, kind, customer ID).
3. **Every decision the system made by itself**: retry, breaker state change, event dropped, quote expired, rate limit hit.
4. **Every unexpected error**, in full, at `ERROR`, with the context.

**Never log**:

1. **Secrets**: passwords, tokens (access, refresh, service, MCP), API keys, webhook secrets, the `Authorization` header.
2. **Personal details**: email addresses, phone numbers, names, addresses. Log the customer's **ID**. Support can look the person up when they need to; the logs are read by far more people, kept far longer, and copied to more places than the database.
3. **Card details**, ever. We never see them anyway: Paystack's page takes them.
4. **Whole request or response bodies.** They contain all of the above, sooner or later.

Go can make a type refuse to leak. Any type with a `LogValue() slog.Value` method is logged as whatever that method returns. In `internal/notifications`:

```go
// LogValue keeps contact details out of logs, even if someone logs a Contact by mistake.
func (c Contact) LogValue() slog.Value {
	return slog.GroupValue(
		slog.Bool("has_email", c.Email != ""),
		slog.Bool("has_phone", c.Phone != ""),
	)
}
```

Now `log.Info("got contact", "contact", contact)` writes `"contact":{"has_email":true,"has_phone":false}`, not Ada's email. Give the same method to `auth.User` (just the ID and role) and to anything holding a token. The safe thing becomes the thing that happens without anyone remembering.

**Next:** [[backend/frameworks/net-http/08-production/075-observability-2|Observability 2: Metrics]].

## About this lesson
<!-- bite: 705224bb-f40f-4560-9d05-4feb0c788193 -->

Part 1 of 3 of the old lesson *Observability*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/08-production/076-observability-3|Observability 3: Traces and Alerts]] until it is brought to the standard.
