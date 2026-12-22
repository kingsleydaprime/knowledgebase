---
id: 20198cb2-4690-4f76-a8f9-7950bec1472a
---

# Observability 1: Logs You Can Search

**Observability is being able to tell what your running system is doing, and why, from the outside, without adding new code first.**

## Before you start
<!-- bite: 248b184e-cd64-4087-83d4-442a5fe53e8c -->

You should have:

1. The API, the worker and the notifications service running, from [[backend/frameworks/net-http/07-more-than-one-service/068-calling-services-safely-1|Calling Other Services Safely 1]] onwards.
2. Logging with `log/slog` from [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]], and a request ID in the context from [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]; this lesson builds on both.

After this lesson you will be able to:

1. Write structured JSON logs with `log/slog`, the same way in every service, with trace IDs on every line.
2. Follow one request across HTTP, gRPC and NATS with a single trace ID.
3. Decide what to log and what never to log, and make Go types hide their own secrets.

## What observability is
<!-- bite: 106b21b0-3240-43f3-b376-3dcf2ea327dc -->

Ada paid at 12:40 and never got a receipt. Support asks you where it stopped. The API's logs? Which copy? The worker's relay says "published 100" every half second. Notifications? Did it get the event, call the API for her contact, open its breaker, fail at the mailer? Five programs, three log streams, no common thread. How do you answer in two minutes instead of guessing for two hours? **Observability comes from three kinds of signal: logs (what happened, line by line), metrics (numbers over time: how many, how fast, how full) and traces (one request's whole journey through every program it touched).**

This is part 1 of 3. This part is the logs, and the ID that ties them together. [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]] counts and times everything with metrics. [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]] traces one request end to end and turns it into alerts.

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

[[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]] moves both into Docker Compose with everything else.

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
3. **Trace**: This is the whole journey of one request, made of **spans**. Its ID is one string that every program it touches can log.
4. **Span**: This is one piece of work in a trace, with a start, an end, a name and a parent: "the API handled `POST /webhooks/paystack`", "notifications called `GetContact`".
5. **Context propagation**: This is passing the trace ID from one program to the next, in an HTTP header, gRPC metadata or a message header, so the spans join up into one trace.

## Step 1: structured logs, the same in every service
<!-- bite: 3bff393c-e452-44f9-9692-67dc0ee4693d -->

Since [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] we've logged with `log/slog`, Go's standard structured logger. Now every service makes its logger the same way, in a small shared package. `internal/obs/logs.go`:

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

1. **A `slog.Handler` wrapper.** slog splits "making a log record" (the `Logger`) from "writing it" (the `Handler`). Our `traceHandler` embeds the JSON handler and changes one method, `Handle`, to add two fields before passing the record on. It's the same embedding trick as [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]]' `wrappedStream`.
2. **The trace ID comes from the context.** That's why [[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] told you to use `InfoContext(ctx, ...)` and `ErrorContext(ctx, ...)`, not `Info(...)`: without the context, the handler has nothing to read the trace from. Every line logged while handling Ada's payment, in any service, now carries the same `trace_id`.
3. **`WithAttrs` and `WithGroup`** must be wrapped too, or a logger made with `logger.With("order_id", 42)` would quietly lose the trace fields. An easy thing to forget; the test catches it.
4. **`service` and `version` on every line.** When five programs' logs land in one place, the first question is always "which one said this?", and the second, during a deploy, is "the old version or the new one?". `version` comes from [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]' build, through `-ldflags`.
5. **JSON in production, always.** [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]' text handler is pleasant on a laptop; set `LOG_FORMAT=text` there if you like. A log system can search `trace_id = "88f9..."` in JSON in milliseconds; it can't search sentences.

**Levels.** `INFO` for things that happened (order placed, payment settled, event handled), `WARN` for things that went wrong but were handled (retry, breaker opened, bad event dropped), `ERROR` for things a person should look at (a payment amount mismatch, a panic). `DEBUG` is off in production. `slog.LevelVar` lets you turn it on while running, with an admin route, when you're chasing something.

## Seeing a log line
<!-- bite: bb12ae76-ad50-4f65-bf81-519d903feb9d -->

![Logging a Contact writes only has_email and has_phone, never the address or number; the JSON line a request leaves carries time, level, msg, service, version, request_id and trace_id](../../../images/nh-log-redact.svg)

The secret never reaches the line in the first place: `LogValue` decides what the type shows, so even a careless `slog.Any("contact", contact)` is safe.

## Step 2: one ID across every service
<!-- bite: 713ace6e-05e2-4e02-b3cc-9e56c4594866 -->

[[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]]' request ID tied together the lines of **one request in one program**. Now a single action (Ada's payment) crosses four: the API receives the webhook, the worker relays the event, notifications handles it, and notifications calls the API back over gRPC. We need an ID that travels with the work.

That ID is the **trace ID**, and OpenTelemetry carries it for us in a standard header, `traceparent`:

```text
traceparent: 00-88f9a9f56d5913c89277f9d6b4ec0c06-daf0376ca5f8fd9a-01
             │  └── trace ID (the whole journey)  └── parent span    └── sampled
             └── version
```

`otelhttp` reads it on incoming HTTP requests and writes it on outgoing ones; `otelgrpc` does the same with gRPC metadata. NATS messages are ours to handle (step 5). I tested it end to end: one span started in a test, a gRPC call through `otelgrpc` to a server, and a NATS message's headers; the trace ID was `88f9a9f56d5913c89277f9d6b4ec0c06` in the client, in the server's handler, in the message, and in the log line.

**And the request ID?** Keep it. It's what customers and the phone team see ([[backend/frameworks/net-http/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] put it in every problem response), and it's short and simple. Log both on the API's request lines. Support gets "request ID `r-7Gq2...`" from Ada's screenshot, searches the logs for it, finds the `trace_id` on that line, and then searches for the trace ID to see everything, everywhere.

## Seeing one id travel
<!-- bite: 3d8f4af8-5a4c-4558-95ab-47002567c709 -->

![One trace id, 88f9a9f5..., crosses a payment: the traceparent header on the webhook, the api logs, the outbox trace_parent column, the NATS message header, notifications consumer span and the GetContact gRPC call; one search for the trace id finds every line](../../../images/nh-one-trace.svg)

The outbox hop is the one we carry by hand, in step 5 of [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]]: the request is long gone by the time the relay publishes, so its `traceparent` rides in the row.

## Step 3: what to log, and what never to log
<!-- bite: c701257c-7f26-40ca-a86c-ede9b17ddf6a -->

**Log** what you'd need to answer a question later:

1. **Every request**, once, at the end: method, route, status, duration, request ID ([[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] does this).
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

## The Go in this lesson
<!-- bite: b886f332-0292-43c5-aba3-7b6f0ae5af86 -->

1. **Wrapping a `slog.Handler`**: embed it and replace `Handle` (and `WithAttrs`, `WithGroup`) to add fields to every record.
2. **`LogValue() slog.Value`**: a type with this method decides how it's logged, so secrets can't leak by accident.
3. **`*Context` logging, `log.InfoContext(ctx, ...)`**: gives the handler the context, which is where the trace lives.
4. **`slog.NewJSONHandler` with `HandlerOptions{Level}`**: JSON lines, and the level that filters them.
5. **`slog.LevelVar`**: a level you can change while the program runs.

## Your project so far
<!-- bite: ebe334ff-f058-4356-ba14-04111309f158 -->

```text
mama-put/
├── internal/
│   ├── obs/                       ← NEW: shared by every service
│   │   └── logs.go                ← NewLogger: JSON, service and version, trace_id and span_id
│   └── notifications/
│       └── customers.go           ← Contact.LogValue hides the details
└── cmd/
    ├── api/main.go                ← obs.NewLogger(stdout, "api", ...)
    ├── worker/main.go             ← the same, as "worker"
    └── notifications/main.go      ← the same, as "notifications"
```

Only the new and changed files are shown. Jaeger and Prometheus from *What to install* are still just `docker run`s; they get their turn in parts 2 and 3, and their permanent home in [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]].

## Common mistakes
<!-- bite: cb71367d-9011-40a4-ac34-5e2fb7c9a009 -->

1. **Logging sentences.** Nobody can search them. Named fields, as JSON.
2. **`log.Info` instead of `log.InfoContext`.** The line loses its trace ID.
3. **Logging personal details or tokens.** Logs are read by many and kept long. IDs only; `LogValue` for anything sensitive.
4. **Forgetting `WithAttrs` and `WithGroup` on a handler wrapper.** The first `logger.With(...)` quietly loses the fields the wrapper adds.
5. **One logger shape per service.** Two minutes with Ada's message becomes an afternoon of translating formats.

## Check your understanding
<!-- bite: b98f36f0-f4fe-4a82-8c74-bc932f93e988 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1d8e9296" -->
   Support has Ada's request ID from her screenshot. Walk it through at 12:45: what do they search, in what order, to find where her receipt stopped?

   - [ ] Search Jaeger for the request ID
   - [x] Search the API's logs for the request ID, take the `trace_id` from that line, then search every service's logs for the trace ID
   - [ ] Search notifications' logs for Ada's email
   - [ ] Restart the API and watch the logs live

   <details><summary>Answer</summary>

   The request ID is the customer's handle; the trace ID is the system's. The API's request line carries both, so it bridges them: find the line by request ID, read its `trace_id`, then one search for that ID finds the relay, notifications and the `GetContact` call.

   </details>

2. <!-- q: open id="a490c537" -->
   A handler logs `logger.With("order_id", 42)` where the logger came from `obs.NewLogger`. What two fields could quietly vanish if `traceHandler` forgot `WithAttrs`, and why does the wrapper have to replace it?

   <details><summary>Answer</summary>

   `trace_id` and `span_id`. `NewLogger` returns `slog.New(traceHandler{h}).With("service", ...)`, and `With` builds a new logger through the handler's `WithAttrs`. The embedded handler's version returns the plain JSON handler, unwrapped, so every line from that derived logger loses the trace fields with no error anywhere.

   </details>

3. <!-- q: mcq id="334a05a1" -->
   A line of code logs a customer's `Contact` by mistake, in a hurry, at 2 a.m. What lands in the log file?

   - [ ] Ada's email and phone, because slog prints the struct
   - [x] `has_email` and `has_phone` booleans, because `Contact.LogValue` decides what the type shows
   - [ ] Nothing: slog refuses values with personal data
   - [ ] The line is dropped, with a warning

   <details><summary>Answer</summary>

   The booleans. Any type with a `LogValue() slog.Value` method is logged as whatever that method returns, here a group of two booleans. The safe thing happens without anyone remembering to redact that call site.

   </details>

4. <!-- q: mcq id="94038b27" -->
   Why keep the short request ID at all, when every line already carries a `trace_id`?

   - [ ] The trace ID is only inside one program
   - [x] Customers and the phone team see the request ID; support trades it for the trace ID on the API's request line
   - [ ] Trace IDs expire after a minute
   - [ ] The request ID is the one that crosses services

   <details><summary>Answer</summary>

   Roles, not reach: the `traceparent` is what crosses services. The request ID is what a customer can read off a screenshot and quote to support; the API's request line logs both, so support can walk from one to the other in a single search each.

   </details>

5. <!-- q: gap id="9df971fc" answers="traceparent" -->
   The header that carries one request's trace ID into the next program (over HTTP, in gRPC metadata, and in NATS message headers) is called ___.

   <details><summary>Answer</summary>

   `traceparent`, the W3C trace context header: version, trace ID, parent span, sampled flag. `otelhttp` and `otelgrpc` write and read it for us; step 5 of Observability 3 carries it by hand across the outbox, where the original request no longer exists.

   </details>

## Practice
<!-- bite: 3ee98a93-bbdd-474e-b7d2-90f542ea2be6 -->

1. Write `internal/obs/logs.go`: a JSON logger with `service` and `version` on every line, and a `traceHandler` that adds `trace_id` and `span_id` from the context, including through `logger.With(...)`.
2. Give `notifications.Contact` a `LogValue` that shows only `has_email` and `has_phone`, and `auth.User` one that shows only ID and role.
3. Log one payment end to end with `InfoContext`, then search for its trace ID across the API and notifications log lines.

**Done when** every service's lines are JSON with `service`, `version` and, inside a request or an event, `trace_id`; a test that logs a `Contact` shows no email address or phone number; and you can take one request ID from an error response and find every line that request left, in every service.

## Before moving on
<!-- bite: 98ced7fc-9648-4327-ac90-f376f18fbbe0 -->

Logs can now answer "what happened, and where did it stop?" for one request. They cannot answer "is the API slow today? Is the outbox backing up right now?" without reading ten thousand lines. For that you need numbers counted over time, in [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]].

**Next:** [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2: Metrics]]. Counters, histograms and gauges with Prometheus's Go client, and labels that don't explode.

## Related
<!-- bite: da01c43f-771f-4fd9-a235-1b18561a39e0 -->

- [[backend/frameworks/net-http/07-more-than-one-service/075-cqrs-2|Previous: CQRS 2]]
- [[backend/frameworks/express/08-production/075-observability-1|The same lesson in Express]] — pino, redaction paths and one request id across Redis Streams
- [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]] — the first `slog` logger and status recorder

## About this lesson
<!-- bite: 705224bb-f40f-4560-9d05-4feb0c788193 -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged; not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 76, part 1 of 3 on observability, in [[backend/frameworks/net-http/index|net/http]]. Covers structured JSON logs from a wrapped `slog.Handler`, `trace_id` and `span_id` from the context (including through `logger.With`), one trace ID across HTTP, gRPC and NATS with the request ID kept beside it, what to log and what never to log, and `LogValue` types that hide their own secrets. Written for Go 1.24 or later.
- **History:** part 1 of the old lesson *Observability*, split on 2026-12-10; brought to the standard on 2026-12-12, its Go list, mistakes and quiz trimmed to this part. Parts 2 and 3: [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2: Metrics]] and [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3: Traces and Alerts]].
