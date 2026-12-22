---
id: bb1a9192-4d4d-4bbe-aaa9-611eaac4d02a
---

# Observability 2: Metrics

**A metric is a number measured over time: how many requests, how many failed, how long they took, how full the pool is.**

## Before you start
<!-- bite: 99556066-988c-489c-a763-923b21e567a0 -->

You should have:

1. The shared JSON logger and trace IDs from [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]].
2. Go 1.23 or later: the route label below comes from `r.Pattern`, which arrived in Go 1.23.
3. `internal/obs` from part 1, where this lesson's `metrics.go` will live beside `logs.go`.

After this lesson you will be able to:

1. Name the four golden signals, and the business numbers beside them.
2. Label HTTP metrics by route pattern, so the series count stays small.
3. Read a histogram as percentiles, and know why the average lies.
4. Serve `/metrics` on the admin port, and query it with PromQL.

## What a metric is
<!-- bite: 877ce4cd-428f-4946-bc43-9d19751a4fbd -->

Logs answered "where did Ada's receipt stop?" for one request. They can't answer "is the API slow today, and which route?" without reading ten thousand lines. What if every service counted and timed its own work, and one page showed how fast requests arrive, how many fail, and how long the slow ones take? **A counter only goes up, a gauge goes up and down, and a histogram sorts durations into ranges so percentiles ("p95 = 120 ms": 95% took 120 ms or less) can be worked out afterwards. A label splits a metric into series.**

This is part 2 of 3. [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]] built the logs. This part counts. [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]] traces one request and writes the alerts.

## Where we stopped
<!-- bite: 660083fb-d926-401f-a9f0-a7253fe8dc48 -->

Part 1 gave every log line a service, a version and a trace ID. Support can follow Ada's payment anywhere. But nobody can say, right now, whether the API is slow, whether errors are climbing, or whether the outbox is backing up — except by asking a customer. Prometheus, from [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]]' *What to install*, is where the numbers will live.

## Terms used in this lesson
<!-- bite: 8c7ac135-b2ff-491c-8ed4-c265ed0f3a9b -->

1. **Metric**: This is a number measured over time. A **counter** only goes up (requests answered); a **gauge** goes up and down (requests in flight); a **histogram** sorts measurements into ranges (request times), so percentiles can be worked out.
2. **Label**: This is a name-value pair that splits a metric into series, like `route="GET /v2/menu/{id}"`. Each combination of labels is a separate series stored over time.
3. **Cardinality**: This is how many different series a metric has. A label with a million possible values makes a million series, and takes Prometheus down.
4. **Percentile**: This is "p95 = 120 ms" meaning 95% of requests took 120 ms or less. Averages hide the slow ones; percentiles show them.
5. **Golden signals**: These are the four numbers every service should have: traffic, errors, latency and saturation.

## Step 4: metrics with Prometheus
<!-- bite: 7ec9fa19-f50f-412c-9903-1d67bb845cc7 -->

Logs tell you about one event. Metrics tell you about all of them at once: how many orders a minute, how slow, how many errors, how full. Prometheus asks each service for its numbers every 15 seconds and keeps them, so you can graph them and alert on them.

### What to measure

For every service, the **four golden signals**:

1. **Traffic**: how many requests (or events) per second.
2. **Errors**: how many of them failed.
3. **Latency**: how long they took, as percentiles.
4. **Saturation**: how full the things that can fill up are: requests in flight, the database pool, the outbox, the consumer's backlog.

And the **business** numbers, because "the API is up" and "Mama is selling food" aren't the same thing: orders placed, payments settled by outcome, receipts sent.

### HTTP metrics

`internal/obs/metrics.go`:

```go
package obs

import (
	"net/http"
	"strconv"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promauto"
)

type HTTPMetrics struct {
	requests *prometheus.CounterVec
	duration *prometheus.HistogramVec
	inFlight prometheus.Gauge
}

func NewHTTPMetrics(reg prometheus.Registerer) *HTTPMetrics {
	f := promauto.With(reg)
	return &HTTPMetrics{
		requests: f.NewCounterVec(prometheus.CounterOpts{
			Name: "http_requests_total", Help: "HTTP requests answered, by route and status code.",
		}, []string{"route", "code"}),
		duration: f.NewHistogramVec(prometheus.HistogramOpts{
			Name: "http_request_duration_seconds", Help: "How long HTTP requests took, by route.",
			Buckets: []float64{.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5, 10},
		}, []string{"route"}),
		inFlight: f.NewGauge(prometheus.GaugeOpts{
			Name: "http_requests_in_flight", Help: "HTTP requests being handled right now.",
		}),
	}
}

type rec struct {
	http.ResponseWriter
	status int
}

func (r *rec) WriteHeader(c int)          { r.status = c; r.ResponseWriter.WriteHeader(c) }
func (r *rec) Unwrap() http.ResponseWriter { return r.ResponseWriter }

// Wrap goes directly around a mux, so r.Pattern is the route that matched.
func (m *HTTPMetrics) Wrap(mux http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		m.inFlight.Inc()
		defer m.inFlight.Dec()
		sr := &rec{ResponseWriter: w, status: http.StatusOK}
		mux.ServeHTTP(sr, r)
		route := r.Pattern
		if route == "" {
			route = "unmatched" // never the raw path: every typo would become a new series
		}
		m.requests.WithLabelValues(route, strconv.Itoa(sr.status)).Inc()
		m.duration.WithLabelValues(route).Observe(time.Since(start).Seconds())
	})
}
```

The important part is the **`route` label**, and Go 1.22's router makes it easy. Since Go 1.23, after a `ServeMux` picks a route, it records the **pattern** that matched in `r.Pattern`: `"GET /v2/menu/{id}"`, not `"/v2/menu/7"`. That's exactly the label we want: one series per route, however many dishes there are. A label of `r.URL.Path` would make a new series for every dish ID, every order ID and every bot trying `/wp-admin.php`, and Prometheus would eventually fall over. **Labels must come from a small, fixed set.**

![Two menu requests labelled with the route pattern make one series; labelled with the real URL they make two, and a day of 10,000 dish requests makes 10,000 series that never go away](../../../images/nh-cardinality.svg)

One series per route in the code, however many dishes there are. The pattern is a choice made by us; the path is a choice made by whoever types it, including bots.

There's a Go catch, and I only found it by testing. The mux writes `r.Pattern` onto the **`*http.Request` it was given**. Our middleware chain (request ID, `Authenticate` and others) makes copies of the request with `r.WithContext`, so a metrics middleware at the top of the chain holds the original, which the mux never touches, and sees an empty pattern. The test showed it plainly:

```text
/v2/menu/7: outermost="" at-mux="GET /v2/menu/{id}"
/v1/menu/7: outermost="" at-mux="/v1/"
```

So `Wrap` goes **directly around the mux**, inside the chain, where it holds the very request the mux fills in. In `app.New`:

```go
root.Handle("/", httpx.Chain(d.HTTPMetrics.Wrap(httpx.MuxProblems(api)),
	httpx.RequestID, httpx.LogRequests(d.Logger), httpx.RecoverPanic,
	httpx.SecurityHeaders, httpx.CORS(d.CORS),
	httpx.RateLimit(d.GeneralLimit, d.ClientIP), auth.Authenticate(d.Tokens)))
```

(and the same around the webhook and MCP chains' muxes). The second line of the test shows a smaller catch: all of v1 is one route, `/v1/`, because [[backend/frameworks/net-http/03-designing-the-api-properly/023-versioning-2|Versioning 2]] mounted v1's mux behind `http.StripPrefix`, which makes yet another copy. For a frozen version on its way out, one series is fine.

`rec` is [[backend/frameworks/net-http/02-the-core-backend/004-middleware|Middleware]]' status recorder again, with `Unwrap` so [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' streams can still flush through it. (Those streams also count as "in flight" for hours; give `/v2/kitchen/orders/stream` its own gauge, from `hub.Connected()`, and leave it out of the duration histogram, or its p95 will read "6 hours".)

### Business metrics, and saturation

Counters where things happen, registered on the same registry:

```go
ordersPlaced := promauto.With(reg).NewCounterVec(prometheus.CounterOpts{
	Name: "mamaput_orders_placed_total", Help: "Orders placed, by where they came from.",
}, []string{"via"}) // app, graphql, mcp: three values, fixed

paymentsSettled := promauto.With(reg).NewCounterVec(prometheus.CounterOpts{
	Name: "mamaput_payments_settled_total", Help: "Payments settled, by outcome.",
}, []string{"outcome"}) // paid, failed, mismatch, already-settled, ...
```

The orders service calls `ordersPlaced.WithLabelValues(string(in.Source.Via)).Inc()` after a successful place; `Settle` counts each outcome. [[backend/frameworks/net-http/05-what-real-products-need/038-payments-and-webhooks-2|Payments and Webhooks 2]]' `Mismatch` outcome gets its own alert in step 6: it should never happen.

Some numbers are cheapest to measure when Prometheus asks. A **`GaugeFunc`** calls your function at scrape time:

```go
promauto.With(reg).NewGaugeFunc(prometheus.GaugeOpts{
	Name: "mamaput_outbox_oldest_unpublished_seconds",
	Help: "How long the oldest unpublished outbox event has waited.",
}, func() float64 {
	ctx, cancel := context.WithTimeout(context.Background(), 500*time.Millisecond)
	defer cancel()
	var age float64
	pool.QueryRow(ctx, `SELECT COALESCE(EXTRACT(EPOCH FROM now() - min(occurred_at)), 0)
	                      FROM outbox WHERE published_at IS NULL`).Scan(&age)
	return age
})
```

It uses [[backend/frameworks/net-http/07-more-than-one-service/063-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]' partial index on unpublished rows, so it's a millisecond's work every 15 seconds. **This one number tells you whether the whole event system is healthy**: if it's above a few seconds, the relay is stuck, NATS is down, or the worker isn't running, and no receipt, partner webhook or kitchen update is going anywhere.

More saturation numbers worth having:

1. **The database pool**: pgx's `pool.Stat()` has `AcquiredConns()`, `MaxConns()` and `EmptyAcquireCount()` (how often a query had to wait for a connection). Three `GaugeFunc`s.
2. **Kitchen streams**: `hub.Connected()` from [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]], as a `GaugeFunc`.
3. **Breakers**: [[backend/frameworks/net-http/07-more-than-one-service/069-calling-services-safely-2|Calling Other Services Safely 2]]' `OnStateChange` sets a gauge, `mamaput_breaker_open{breaker="customers"}`, to 1 when open and 0 otherwise.
4. **Consumers**: notifications counts `mamaput_events_handled_total{type, result}` (`ok`, `retry`, `dropped`), and the NATS server itself reports each consumer's backlog (its monitoring port, 8222, scraped with the official NATS exporter).

The Go client also gives you, for free, the Go runtime's own numbers (goroutines, memory, garbage collection) with `collectors.NewGoCollector()`, and the process's (CPU, open files) with `collectors.NewProcessCollector(...)`. Register both. A goroutine count that only ever goes up is a leak, and this is how you'll spot it.

### Serving `/metrics`

```go
reg := prometheus.NewRegistry()
reg.MustRegister(collectors.NewGoCollector(), collectors.NewProcessCollector(collectors.ProcessCollectorOpts{}))

admin := http.NewServeMux()
admin.Handle("GET /metrics", promhttp.HandlerFor(reg, promhttp.HandlerOpts{}))
go serveAdmin(ctx, getenv("ADMIN_ADDR"), admin) // ":9100", with [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]' timeouts
```

1. **Our own registry**, not the global default one, so tests can make a fresh one each time and nothing registers metrics behind our back.
2. **A separate port, 9100**, on its own small server. The public proxy ([[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]]) never forwards to it. Metrics reveal a lot (route names, traffic, error rates) and nobody outside needs them. [[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]' health checks will live here too.

`deploy/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: api
    static_configs: [{ targets: ["host.docker.internal:9100"] }]
  - job_name: worker
    static_configs: [{ targets: ["host.docker.internal:9101"] }]
  - job_name: notifications
    static_configs: [{ targets: ["host.docker.internal:9102"] }]
```

(`host.docker.internal` is how a container reaches your laptop. On Linux, add `--add-host=host.docker.internal:host-gateway` to the `docker run`. In [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]] these become service names.)

Open `http://localhost:9090`, and try a few queries in its **PromQL** language:

```text
sum by (route) (rate(http_requests_total[5m]))                                      # requests per second, by route
sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) # share of 5xx answers
histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))  # p95 by route
mamaput_outbox_oldest_unpublished_seconds
```

`rate(...[5m])` turns an ever-growing counter into "per second, over the last 5 minutes". `histogram_quantile` works out a percentile from the histogram's buckets, which is why the buckets matter: choose them around the times you care about (5 ms to 10 s for us).

![Of 1,000 requests, 940 take 40 ms and 60 take 2 s: the average, about 158 ms, looks fine; the p95 is 2 s, because 6 customers in every 100 waited 2 seconds](../../../images/nh-p95.svg)

The average is nobody's experience: 940 customers had a fine lunch, 60 waited two seconds for a menu. Alert on the p95 (part 3 does), never on the mean.

## The Go in this lesson
<!-- bite: 6d62f021-70e3-4231-8943-fc4115f046ab -->

1. **`r.Pattern`** (Go 1.23): the route pattern a `ServeMux` matched, set on the request it handled. Copies made with `r.WithContext` don't see it.
2. **`promauto.With(reg)`**: makes metrics already registered on your own registry. `CounterVec`, `HistogramVec` and `Gauge` are the shapes; `WithLabelValues` picks a series.
3. **`NewGaugeFunc`**: a gauge whose value comes from your function each time Prometheus asks.
4. **`promhttp.HandlerFor(reg, ...)`**: an `http.Handler` that serves a registry's metrics in Prometheus's text format.
5. **`collectors.NewGoCollector()` / `NewProcessCollector`**: the runtime's and the process's own numbers, free with the client.
6. **`testutil.GatherAndCompare`**: checks exactly which metrics your code produced (part 3's step 7 uses it).

## Your project so far
<!-- bite: 56a2b2c7-e4a9-4b15-8a2f-be9d25e0d0e6 -->

```text
mama-put/
├── deploy/
│   └── prometheus.yml             ← NEW: scrape api, worker and notifications every 15 s
├── internal/
│   ├── obs/
│   │   ├── logs.go                ← from Observability 1
│   │   └── metrics.go             ← NEW: HTTPMetrics.Wrap at the mux, labelled by r.Pattern
│   ├── app/app.go                 ← HTTPMetrics.Wrap around each mux
│   └── orders/ · payments/        ← ordersPlaced, paymentsSettled counters
└── cmd/ (api, worker, notifications)  ← admin server on :9100 / :9101 / :9102 with /metrics
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: d4e357f6-b624-4f10-93ef-1997b5bef8ab -->

1. **A label from the raw path, a user ID or an email.** Cardinality explodes. Labels come from small fixed sets: route patterns, status codes, outcomes.
2. **Metrics middleware outside the `r.WithContext` copies.** `r.Pattern` is empty. Wrap the mux itself.
3. **Averages instead of percentiles.** The average hides the customers who waited 2 seconds.
4. **`/metrics` on the public port.** It tells strangers a lot. A separate admin port.
5. **Counting business events but never the saturation ones.** The outbox age and the pool waiters say trouble is coming before error rates do.

## Check your understanding
<!-- bite: 0a18a220-147e-4471-acbf-d506c5b572d4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="69f1fab6" -->
   A metrics middleware placed first in the chain reports every request as `unmatched`. Why, and where should it go?

   - [ ] `r.Pattern` is only set on HTTPS requests
   - [x] The mux writes `r.Pattern` onto the request it was given, and middleware below the first one made copies with `r.WithContext`, so the first middleware's request is never filled in: wrap the mux itself
   - [ ] The pattern needs the route registered twice
   - [ ] The metrics registry was registered too late

   <details><summary>Answer</summary>

   The mux sets `r.Pattern` on the `*http.Request` it handled. `RequestID` and friends copy that request with `r.WithContext`, so copies share the pattern but the original held by the outermost middleware never gets it. `HTTPMetrics.Wrap` goes directly around the mux, inside the chain.

   </details>

2. <!-- q: open id="a3f1fb8a" -->
   Why is `route="GET /v2/menu/{id}"` a good label, and `path="/v2/menu/7"` a dangerous one, even though both describe the same request?

   <details><summary>Answer</summary>

   The pattern comes from a small, fixed set (one per route in the code), so it makes a handful of series however many dishes there are. The raw path has a new value for every dish ID, every order ID and every bot's guess, so each becomes a series stored forever, until Prometheus runs out of memory. Labels must come from sets we control.

   </details>

3. <!-- q: mcq id="72a73109" -->
   Of 1,000 requests, 940 take 40 ms and 60 take 2 s. What does the average hide, and what should an alert watch?

   - [ ] Nothing: the average, about 158 ms, describes everyone
   - [x] The 60 customers who waited 2 s; the p95 is 2 s, so alert on the percentile
   - [ ] The median, which is 2 s
   - [ ] The 940 fast requests

   <details><summary>Answer</summary>

   The average is (940 × 40 + 60 × 2,000) / 1,000 ≈ 158 ms, which looks fine and describes nobody. Six in every hundred customers waited 2 seconds, so the p95 is 2 s. Percentiles show the slow tail the mean averaged away.

   </details>

4. <!-- q: open id="adea3812" -->
   Which single metric tells you that receipts, partner webhooks and the kitchen are all behind at once, and why does it catch so many different causes?

   <details><summary>Answer</summary>

   `mamaput_outbox_oldest_unpublished_seconds`, the age of the oldest unpublished outbox event. Receipts, partner webhooks and kitchen updates all leave through the outbox, so NATS being down, the relay being stuck or the worker not running all show up as this one number climbing. It is a symptom, measured where customers will feel it next.

   </details>

5. <!-- q: mcq id="5dae985b" -->
   `histogram_quantile(0.95, ...)` needs the histogram's buckets in a particular place. The order SLI (part 3's follow-up) counts requests answered within 800 ms, but the buckets are 0.5 and 1. What must change?

   - [x] Nothing can count 800 ms exactly from those buckets; add a 0.8 bucket
   - [ ] Prometheus interpolates between buckets exactly
   - [ ] Use the average duration instead
   - [ ] Change the SLI to 1 second

   <details><summary>Answer</summary>

   A histogram only counts "at or under" its bucket boundaries. Between 0.5 and 1 s, Prometheus could only guess where 800 ms falls. Add the 0.8 bucket so the threshold the customer cares about is one the histogram can count.

   </details>

## Practice
<!-- bite: 4a203844-55d3-45f4-a81f-de25a2ab6df2 -->

1. Write `internal/obs/metrics.go`: `NewHTTPMetrics` with the `route` and `code` labels from `r.Pattern`, `inFlight` gauge, and the `rec` recorder with `Unwrap`. Wrap each mux in `app.New`.
2. Add the `ordersPlaced` and `paymentsSettled` counters, and the `GaugeFunc`s: outbox age, pool stats, kitchen streams from `hub.Connected()`, breaker states.
3. Serve `/metrics` on the admin port of each service, and run the four example PromQL queries against Prometheus while you place and pay for orders.

**Done when** `/metrics` on `:9100` shows `http_requests_total` labelled by route pattern (one series per route, `unmatched` for the rest); the outbox-age gauge moves when you stop the worker; the p95 query answers per route; and no metric is served on the public port.

## Before moving on
<!-- bite: 3c32bcd0-e189-4df8-8d5a-b964338ceef2 -->

Mama Put can now see how much and how fast, across every service, on one page. What it still cannot do is show *where the time went* inside one slow request that crossed four programs, or wake a person only when customers would feel it. Logs say what, metrics say how much; the trace says where.

**Next:** [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3: Traces and Alerts]]. OpenTelemetry spans from HTTP to gRPC to NATS, five alerts that mean "act now", and tests for the signals themselves.

## Related
<!-- bite: eb6aeb8b-e9b3-46dc-ab31-71f4305bc882 -->

- [[backend/frameworks/net-http/08-production/076-observability-1|Previous: Observability 1]]
- [[backend/frameworks/express/08-production/076-observability-2|The same lesson in Express]] — prom-client, route patterns and the cardinality trap
- [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]] — the stream whose gauge must not pollute the duration histogram

## About this lesson
<!-- bite: 964bfa9b-aedd-4bfd-8a51-7d2f8accf406 -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged; not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 77, part 2 of 3 on observability, in [[backend/frameworks/net-http/index|net/http]]. Covers the four golden signals and the business numbers, HTTP metrics labelled by `r.Pattern` with the middleware placed at the mux, cardinality, counters and gauges computed at scrape time (`GaugeFunc`), the Go and process collectors, an admin port for `/metrics`, PromQL basics (`rate`, `histogram_quantile`), and percentiles instead of averages. Written for Go 1.24 or later and Prometheus's `client_golang`.
- **History:** part 2 of the old lesson *Observability*, split on 2026-12-10; brought to the standard on 2026-12-12, its Go list, mistakes and quiz trimmed to this part. Parts 1 and 3: [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1: Logs You Can Search]] and [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3: Traces and Alerts]].
