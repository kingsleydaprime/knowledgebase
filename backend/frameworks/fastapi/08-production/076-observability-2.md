---
id: ba7ac433-ccb2-4867-ad16-20131d567e7a
---

# Observability 2: Metrics

**A metric is a number that changes over time, with a name and a small set of labels: payments settled, requests by route, how long calls took.**

## Before you start
<!-- bite: eb2f151e-b3c7-4a34-adfb-0deb02ce78e0 -->

You should have structured logs from [[backend/frameworks/fastapi/08-production/075-observability-1|Observability 1]].

After this lesson you will be able to:

1. Add counters, gauges and histograms with `prometheus-client`, served on an internal port — and say why that library over a hand-rolled exporter.
2. Label by route *pattern* (from Starlette's matched route), never by real URL — cardinality being the difference between one series and ten thousand.
3. Read RED (rate, errors, duration) and percentiles instead of averages in Prometheus.

## What a metric is
<!-- bite: ed004c5a-5438-4b77-a48d-9d7b723a8840 -->

Logs tell you about one event. Metrics tell you about all of them at once: "how many payments failed in the last 5 minutes?" is a metric question. So how do we count things, without drowning in our own numbers? **Metrics are stored as time series by a system like Prometheus, which can then draw graphs and fire alerts.** Unlike logs, metrics don't keep the event — they keep the count, so they stay cheap however much traffic you have.

This is part 2 of 3. Here: the metrics library, labels and cardinality, serving them, and RED. Part 3 adds traces and alerts.

## Where we stopped
<!-- bite: fd8b2f95-df4b-442f-bd0e-682e3052ec3e -->

Part 1 made every event findable in logs. But "findable" isn't "visible": searching a day of logs for every failed settle is a question nobody asks at 12:40 on a Friday. The numbers that would page someone — error rate climbing, p95 tripling — are sitting inside those log lines, uncounted.

## Terms used in this lesson
<!-- bite: 3b6829b1-4312-4117-b09b-4172cbcc9da9 -->

1. **Counter**: This is a number that only goes up: payments settled, requests served.
2. **Gauge**: This is a number that goes up and down: streams open right now, outbox rows waiting.
3. **Histogram**: This is a set of buckets counting how observations distribute: request durations, so percentiles can be worked out.
4. **Label**: This is a named dimension on a metric, like `route="/v2/orders/{order_id}"`. Labels are what make a metric queryable — and expensive if chosen badly.
5. **Cardinality**: This is how many different label combinations exist. High cardinality is the classic way to kill a metrics system.
6. **RED**: This is Rate, Errors, Duration — the three graphs every service should have (from Google's SRE tradition).

## Step 1: metrics — why prometheus-client, stated aloud
<!-- bite: 36029d99-dedd-49cc-a5d2-21f5928e1eb5 -->

Two honest options: hand-roll the Prometheus text format (it's just lines of text — counters are not hard), or add `prometheus-client`. This subject adds the library, for three reasons worth stating:

1. **Histograms are the easy part to get subtly wrong.** Bucket boundaries, `_sum`/`_count` companion series, quantile-compatible `le` labels — the library gets the format exactly right, forever, including edge cases (labels with odd characters, duplicate registration) that a hand-roll discovers in production.
2. **Process collectors come free**: memory, CPU, and (via middleware) event-loop lag are one call, not ten experiments.
3. **It's the ecosystem's standard**: Prometheus scrapes the same text shape from every `prometheus-client` app, so queries, dashboards and alerts are portable.

What we do *not* take from it: its multiprocess file mode. Each uvicorn worker process exports its own series; that's correct-by-design (scaling out [[backend/frameworks/fastapi/08-production/089-scaling-out-2|lesson 089]] aggregates per copy). One process, one registry — the hand-rolled exporter would have had exactly the same story with none of the correctness guarantees.

```bash
uv add prometheus-client
```

`app/shared/metrics.py`:

```python
from prometheus_client import Counter, Gauge, Histogram, REGISTRY, PROCESS_COLLECTOR, PLATFORM_COLLECTOR

REGISTRY  # the default registry; PROCESS_COLLECTOR/PLATFORM_COLLECTOR already registered with it

http_duration = Histogram(
    "http_request_duration_seconds",
    "How long HTTP requests take",
    labelnames=["method", "route", "status"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5],
)
api_version_requests = Counter("api_version_requests_total", "Requests per API version", ["version"])
payments_settled = Counter("payments_settled_total", "Results of settling payments", ["result"])
open_streams = Gauge("sse_open_streams", "Server-sent event streams open right now")
outbox_unpublished = Gauge("outbox_unpublished", "Outbox rows not yet published")
```

## Step 1 (continued): filling the histogram — route patterns from the scope
<!-- bite: 2a8aa7a2-3e6b-4219-b167-9990b25f27db -->

The counters and gauges need one line each where the thing happens (`payments_settled.labels(result=...).inc()` in `settle`, `open_streams.inc()`/`.dec()` in part 1's streams, `api_version_requests` in the version middleware, a worker gauge-setter for the outbox count every 15 seconds). The histogram needs middleware — and the route label is the one place this subject's shape differs from a hand-waved version:

**The route label is the pattern, not the URL.** `/v2/orders/{order_id}`, not `/v2/orders/42`. Starlette knows the matched route pattern without us parsing anything: after routing, `request.scope["route"]` is the matched `Route` object, whose `.path` is the template. In middleware we read it in the response phase (routing has happened by then):

```python
async def measure_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    pattern = route.path if route is not None else "unmatched"
    http_duration.labels(
        method=request.method, route=pattern, status=str(response.status_code)
    ).observe(time.perf_counter() - start)
    return response
```

(For routes inside mounted routers the scope's route path is the full template including mount prefix in current Starlette — the live run verifies `/v1` vs `/v2` mounts each produce their own pattern, which is what we want: version is visible in the label, making `api_version_requests` partly redundant — kept anyway, because the sunset question in Versioning 2 is asked by *mount*, and patterns already split by mount.)

With the real URL, every order id would make a new set of numbers (that's high cardinality), and the metrics system would slowly drown. Labels must have a **small, fixed set of values**: methods, route patterns, status codes, results. Never user ids, order ids, emails or free text. The diagram asserts the arithmetic: two order URLs are one pattern series; a day of 10,000 orders is 10,000 series if labelled wrongly.

## Seeing cardinality
<!-- bite: 57436343-47f5-4e88-b6ba-4a2b77aa19c5 -->

Why the route label is the pattern, not the real URL — and why percentiles, not averages.

![Requests to /v2/orders/42 and /v2/orders/43 labelled with the route pattern make one series, route /v2/orders/{order_id}; labelled with the real URL they make two, and a day of 10,000 orders makes 10,000 series that never go away; and of 1,000 requests, 940 at 40 ms and 60 at 2 s average 157.6 ms while the p95 is 2,000 ms, because 6 customers in every 100 waited 2 seconds](../../../images/fa-cardinality.svg)

## Step 2: serving the metrics
<!-- bite: 87ff2ba9-ba55-4d44-b960-d9654fdebfdd -->

The metrics are served for Prometheus to read, on a **separate, internal port**, never on the public API port. The honest Python shape: a second tiny Starlette app in the same process, run by the lifespan as its own `uvicorn.Server` task on port 9464 (9465 for notifications), or — simpler and equally internal — a thread-served `wsgiref`? No: one event loop, one server task:

```python
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

async def run_metrics_server(port: int = 9464) -> None:
    app = Starlette(routes=[Route("/metrics", lambda request: Response(generate_latest(), media_type=CONTENT_TYPE_LATEST))])
    server = uvicorn.Server(uvicorn.Config(app, host="0.0.0.0", port=port, log_level="warning"))
    await server.serve()
```

Started as a task in the lifespan, cancelled at shutdown. `GET /metrics` on the *public* API must answer 404 (test it below) — metrics reveal a lot about your business (orders per minute, failure rates), so they're for your team only. In Production Config and Docker 3, Compose keeps port 9464 inside the private network.

Prometheus is the program that reads them every 15 seconds and keeps the history. Run it with a small config, `ops/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: api
    scrape_interval: 15s
    static_configs:
      - targets: ["host.docker.internal:9464"]
  - job_name: notifications
    static_configs:
      - targets: ["host.docker.internal:9465"]
```

```bash
docker run -d --name prometheus -p 9090:9090 \
  --add-host host.docker.internal:host-gateway \
  -v "$PWD/ops/prometheus.yml:/etc/prometheus/prometheus.yml" prom/prometheus
```

## Step 3: asking Prometheus, and RED
<!-- bite: 3a9e54a0-3cf3-4f73-b763-18b4d75099d7 -->

With Prometheus collecting, you can ask questions across every request at once. Open `http://localhost:9090` and try queries:

1. Requests per second, by route: `sum by (route) (rate(http_request_duration_seconds_count[5m]))`
2. The share that are errors: `sum(rate(http_request_duration_seconds_count{status=~"5.."}[5m])) / sum(rate(http_request_duration_seconds_count[5m]))`
3. How slow the slowest 5% are (the p95): `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`
4. v1 traffic per day, for Versioning 2's sunset decision: `sum(increase(api_version_requests_total{version="v1"}[1d]))`

Those first three are **RED**: **R**ate, **E**rrors, **D**uration. For every service, they're the first three graphs to draw. (Grafana is the usual tool for dashboards on top of Prometheus.)

And the averaging trap, computed in the diagram: 940 requests at 40 ms and 60 at 2,000 ms average (940 × 40 + 60 × 2,000) / 1,000 = 157.6 ms — looks fine — while the p95 is 2,000 ms, because 6 customers in every 100 waited 2 seconds. Averages hide exactly the customers who are suffering. Percentiles from the histogram buckets are the honest summary.

## Step 4: testing what you measure
<!-- bite: efd5611b-0113-4af0-83dc-d842691c858e -->

Three checks that the numbers mean what you think.

1. **The route label**: request `/v2/orders/42` and `/v2/orders/43` in a test, then read the registry (`generate_latest()` text) and check there's one `route="/v2/orders/{order_id}"` series, not two.
2. **Business counters**: settling a payment twice gives `paid` once and `already-settled` once.
3. **No metrics on the public port**: `GET /metrics` on the API app is 404 (and on the gateway, 404).

## The Python in this lesson
<!-- bite: fb0e99f1-c245-4580-bb30-b25422a649e5 -->

1. **`Histogram(..., buckets=[...])`**: Bucket boundaries are a design decision with SLO consequences (SLOs 1 adjusts them to include threshold edges). prometheus-client maintains `_bucket{le=...}`, `_sum`, `_count` companions automatically.
2. **`request.scope["route"].path`**: Starlette's matched-route template, read in the response phase. This is the FastAPI equivalent of every framework's matched-path label — patterns, not URLs, with no parsing of our own.
3. **`generate_latest()` + `CONTENT_TYPE_LATEST`**: The registry renders the exact text format Prometheus scrapes. Serving it is three lines; hand-rolling the format is where the bugs would live.
4. **Registry-per-process**: metric objects register on import into the default registry. Tests that build multiple apps in one process must tolerate shared counters (or use a fresh `CollectorRegistry` per test app) — the multi-copy story of Scaling Out 2 starts here.
5. **Gauges set from workers**: `outbox_unpublished` is *set* (not incremented) by the worker's periodic SQL count — gauges model current state; counters model events. Choosing wrong makes graphs lie.

## Your project so far
<!-- bite: 4a8032d7-d1d6-4373-ad50-309eba1988ec -->

```text
mama-put/
├── ops/prometheus.yml            ← NEW: scrape config (api :9464, notifications :9465)
└── api + notifications/
    └── app/shared/
        ├── metrics.py            ← NEW: http_duration, version/payments counters, gauges
        ├── middleware.py         ← measure_requests middleware (route pattern from scope)
        └── lifespan.py           ← internal metrics server task on 9464/9465
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 99b34065-65a0-4e68-beb9-56f671b88693 -->

1. **URLs as labels.** Cardinality death by a thousand order ids. Patterns from the matched route, always.
2. **Averages as the headline.** They hide the suffering tail. p95/p99 from buckets.
3. **Metrics on the public port.** `/metrics` on the API answers the world your business numbers. Internal port, private network.
4. **Counters where gauges belong (and vice versa).** "Rows waiting" is a gauge set from reality; "payments settled" is a counter incremented per event.
5. **Testing heroes, not the histogram.** If the route label is wrong, every graph built on it is wrong too. One registry-text test guards all of it.

## Check your understanding
<!-- bite: 1721dfc2-4b4e-484d-97e6-44104160170c -->

Try each one before you open the answer.

1. <!-- q: exact id="24129efa" answer="10000" accept="10,000" -->
   A day brings 10,000 orders, each requested as `/v2/orders/<id>`. Labelled by real URL, how many series does that one route produce in a day?

   <details><summary>Answer</summary>

   10,000 series (one per distinct URL), versus 1 with the pattern label. That's cardinality death: the metrics store fills with series that never repeat tomorrow.

   </details>

2. <!-- q: open id="0501b2e4" -->
   940 requests take 40 ms, 60 take 2 s. What does the average say, what does the p95 say, and which do you graph?

   <details><summary>Answer</summary>

   Average = (940 × 40 + 60 × 2,000) / 1,000 = 157.6 ms — looks fine. p95 = 2,000 ms: 6 in every 100 customers waited 2 seconds. Graph/query percentiles (`histogram_quantile` over buckets); the average hides exactly the suffering tail.

   </details>

3. <!-- q: mcq id="4babd654" -->
   Why take `prometheus-client` instead of writing the text format by hand?

   - [x] Histogram bucket bookkeeping and format edge cases are easy to get subtly wrong; the library is exact and brings process collectors free
   - [ ] Hand-rolled text can't be scraped by Prometheus
   - [ ] The library is faster per observation
   - [ ] Multi-process mode is required here

   <details><summary>Answer</summary>

   Correctness, not speed: `_bucket`/`_sum`/`_count` companions, `le` labels, duplicate-registration errors, and escaping are all places a hand-roll rots silently. The library is the ecosystem standard, so queries and dashboards port everywhere.

   </details>

4. <!-- q: open id="ba71ecdc" -->
   Where does the `route` label value come from in this stack, and why not from `request.url.path`?

   <details><summary>Answer</summary>

   From `request.scope["route"].path` — Starlette's matched Route template (e.g. `/v2/orders/{order_id}`), read after routing in the middleware's response phase. `request.url.path` is the concrete URL (`/v2/orders/42`), which is the cardinality bug.

   </details>

5. <!-- q: gap id="f512a4c9" answers="gauge" -->
   "Outbox rows not yet published" is modelled as a ___ set from a periodic SQL count, not incremented per event.

   <details><summary>Answer</summary>

   A **gauge**: it represents current state, set from reality every 15 seconds. Counters are for cumulative events (payments settled); gauges for levels (streams open, backlog now).

   </details>

## Practice
<!-- bite: e15a1e84-a39f-46c2-ba6a-0c59706e9510 -->

1. Add the metrics module, the measuring middleware, the internal metrics server, and `ops/prometheus.yml`; run Prometheus locally.
2. Break it on purpose: request two order ids and confirm one series; settle a payment twice and read both counters; try `GET /metrics` on the public port.

**Done when** Prometheus shows RED per route; the p95 query answers 2 s on the rigged distribution while the average stays boring; `route="/v2/orders/{order_id}"` is the only orders series; and the public port answers 404 for `/metrics`.

## Before moving on
<!-- bite: 0ec6a843-392a-4651-8b15-48475be81a1c -->

Metrics now count everything at once: rates, errors, durations per route pattern — and the averages trap is named and avoided.

But aggregates still don't say *where* a slow payment spent its 412 milliseconds. Logs find events, metrics count them, and traces dissect one. That's next.

**Next:** [[backend/frameworks/fastapi/08-production/077-observability-3|Observability 3: Traces and Alerts]]. OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel.

## Related
<!-- bite: 78b18ee5-2075-431e-a5d5-5770cd10e9ae -->

- [[backend/frameworks/fastapi/08-production/075-observability-1|Previous: Observability 1]]
- [[backend/frameworks/fastapi/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]] — the SLO thresholds these buckets must be able to express
- [[backend/frameworks/fastapi/07-more-than-one-service/070-api-gateway|API Gateway]] — whose edge rate limit the gateway gauge already feeds

## About this lesson
<!-- bite: e6a525d8-fc00-46c7-b13c-33c5722e9d28 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/076-observability-2|Observability 2]] in FastAPI/prometheus-client idiom, and not run. Adaptations pinned: `prometheus-client` chosen over a hand-rolled exporter, justified in-lesson (histogram bookkeeping correctness, free process collectors, portable format); route labels come from Starlette's matched route (`request.scope["route"].path` read in the middleware response phase) — the cardinality rule with the 1-vs-10,000 series arithmetic asserted from the shared Express model; metrics are served by a tiny internal Starlette/uvicorn task on 9464/9465 inside the same lifespan (never the public port), with RED queries and the 157.6 ms-average vs 2 s-p95 trap computed in-diagram. Live-check risks: `prometheus-client` API details (labelnames, registry text) in the installed version, matched-route path availability for mounted sub-routers and websocket routes, duplicate-registration across test apps in one process, and metrics-server task shutdown ordering in the lifespan.
- **Level:** Advanced. Part 2 of 3 on observability, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers counters/gauges/histograms via prometheus-client (choice justified), route-pattern labels from the request scope and cardinality, an internal metrics endpoint, Prometheus scraping, RED queries, and percentiles over averages.
