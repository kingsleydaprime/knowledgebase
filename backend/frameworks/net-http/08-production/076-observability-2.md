---
id: bb1a9192-4d4d-4bbe-aaa9-611eaac4d02a
---

# Observability 2: Metrics

**This lesson carries on from [[backend/frameworks/net-http/08-production/075-observability-1|Observability 1: Logs You Can Search]].**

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

(and the same around the webhook and MCP chains' muxes). The second line of the test shows a smaller catch: all of v1 is one route, `/v1/`, because lesson 10 mounted v1's mux behind `http.StripPrefix`, which makes yet another copy. For a frozen version on its way out, one series is fine.

`rec` is lesson 3's status recorder again, with `Unwrap` so lesson 20's streams can still flush through it. (Lesson 20's streams also count as "in flight" for hours; give `/v2/kitchen/orders/stream` its own gauge, from `hub.Connected()`, and leave it out of the duration histogram, or its p95 will read "6 hours".)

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

The orders service calls `ordersPlaced.WithLabelValues(string(in.Source.Via)).Inc()` after a successful place; `Settle` counts each outcome. Lesson 17's `Mismatch` outcome gets its own alert in step 6: it should never happen.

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

It uses lesson 25's partial index, so it's a millisecond's work every 15 seconds. **This one number tells you whether the whole event system is healthy**: if it's above a few seconds, the relay is stuck, NATS is down, or the worker isn't running, and no receipt, partner webhook or kitchen update is going anywhere.

More saturation numbers worth having:

1. **The database pool**: pgx's `pool.Stat()` has `AcquiredConns()`, `MaxConns()` and `EmptyAcquireCount()` (how often a query had to wait for a connection). Three `GaugeFunc`s.
2. **Kitchen streams**: `hub.Connected()` from lesson 20, as a `GaugeFunc`.
3. **Breakers**: lesson 26's `OnStateChange` sets a gauge, `mamaput_breaker_open{breaker="customers"}`, to 1 when open and 0 otherwise.
4. **Consumers**: notifications counts `mamaput_events_handled_total{type, result}` (`ok`, `retry`, `dropped`), and the NATS server itself reports each consumer's backlog (its monitoring port, 8222, scraped with the official NATS exporter).

The Go client also gives you, for free, the Go runtime's own numbers (goroutines, memory, garbage collection) with `collectors.NewGoCollector()`, and the process's (CPU, open files) with `collectors.NewProcessCollector(...)`. Register both. A goroutine count that only ever goes up is a leak, and this is how you'll spot it.

### Serving `/metrics`

```go
reg := prometheus.NewRegistry()
reg.MustRegister(collectors.NewGoCollector(), collectors.NewProcessCollector(collectors.ProcessCollectorOpts{}))

admin := http.NewServeMux()
admin.Handle("GET /metrics", promhttp.HandlerFor(reg, promhttp.HandlerOpts{}))
go serveAdmin(ctx, getenv("ADMIN_ADDR"), admin) // ":9100", with lesson 1's timeouts
```

1. **Our own registry**, not the global default one, so tests can make a fresh one each time and nothing registers metrics behind our back.
2. **A separate port, 9100**, on its own small server. The public proxy (lesson 28) never forwards to it. Metrics reveal a lot (route names, traffic, error rates) and nobody outside needs them. Lesson 28's health checks will live here too.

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

(`host.docker.internal` is how a container reaches your laptop. On Linux, add `--add-host=host.docker.internal:host-gateway` to the `docker run`. In lesson 28 these become service names.)

Open `http://localhost:9090`, and try a few queries in its **PromQL** language:

```text
sum by (route) (rate(http_requests_total[5m]))                                      # requests per second, by route
sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) # share of 5xx answers
histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))  # p95 by route
mamaput_outbox_oldest_unpublished_seconds
```

`rate(...[5m])` turns an ever-growing counter into "per second, over the last 5 minutes". `histogram_quantile` works out a percentile from the histogram's buckets, which is why the buckets matter: choose them around the times you care about (5 ms to 10 s for us).

**Next:** [[backend/frameworks/net-http/08-production/077-observability-3|Observability 3: Traces and Alerts]].

## About this lesson
<!-- bite: 964bfa9b-aedd-4bfd-8a51-7d2f8accf406 -->

Part 2 of 3 of the old lesson *Observability*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/08-production/077-observability-3|Observability 3: Traces and Alerts]] until it is brought to the standard.
