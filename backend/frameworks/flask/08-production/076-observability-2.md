---
id: d1d3157d-2e78-469d-949f-2df0303cdefd
---

# Observability 2: Metrics

**A metric is a number that changes over time, with a name and a small set of labels: payments settled, requests by route, how long calls took.**

## Before you start
<!-- bite: 6d9b59a6-1bbd-4e39-b376-afa4d43b1be8 -->

You should have structured logs from [[backend/frameworks/flask/08-production/075-observability-1|Observability 1]], including the request-logging hooks they hang on.

After this lesson you will be able to:

1. Add counters, gauges and histograms with a small hand-rolled registry in the factory, served at `/metrics`, and say why no metrics library is added.
2. Label by route *pattern* (from Werkzeug's matched rule), never by real URL: cardinality being the difference between one series and ten thousand.
3. Read RED (rate, errors, duration) and percentiles instead of averages in Prometheus.

## What a metric is
<!-- bite: 81ac2c13-17b1-4736-b1ee-c88ff28fbd96 -->

Logs tell you about one event. Metrics tell you about all of them at once: "how many payments failed in the last 5 minutes?" is a metric question. So how do we count things, without drowning in our own numbers? **Metrics are stored as time series by a system like Prometheus, which can then draw graphs and fire alerts.** Unlike logs, metrics don't keep the event, they keep the count, so they stay cheap however much traffic you have.

This is part 2 of 3. Here: the registry, labels and cardinality, serving them, and RED. Part 3 adds traces and alerts.

## Where we stopped
<!-- bite: 88fd7ed2-bfe2-4d7b-add3-b6b098083268 -->

Part 1 made every event findable in logs. But "findable" isn't "visible": searching a day of logs for every failed settle is a question nobody asks at 12:40 on a Friday. The numbers that would page someone, error rate climbing, p95 tripling, are sitting inside those log lines, uncounted.

## Terms used in this lesson
<!-- bite: eddc9400-6c52-44ce-b81d-72007237af02 -->

1. **Counter**: This is a number that only goes up: payments settled, requests served.
2. **Gauge**: This is a number that goes up and down: streams open right now, outbox rows waiting.
3. **Histogram**: This is a set of buckets counting how observations distribute: request durations, so percentiles can be worked out.
4. **Label**: This is a named dimension on a metric, like a route pattern label. Labels are what make a metric queryable, and expensive if chosen badly.
5. **Cardinality**: This is how many different label combinations exist. High cardinality is the classic way to kill a metrics system.
6. **RED**: This is Rate, Errors, Duration, the three graphs every service should have (from Google's SRE tradition).

## Step 1: a hand-rolled registry, and why no library
<!-- bite: 1e120eb9-de7d-40ee-92c6-469feecf05c4 -->

The choice, stated aloud, and it goes the other way from the sibling subjects on purpose. FastAPI added `prometheus-client`, for histogram bookkeeping correctness and free process collectors. **Flask adds nothing.** The reasons, in the open:

1. **The Prometheus text format is lines.** A counter is a name, labels, a number. A histogram is bucket lines plus a sum and a count. That is the whole format, and this lesson writes the renderer in about sixty lines (below), every line of which scratch checking has walked.
2. **The registry is a dict guarded by a lock, which is this subject's oldest pattern.** Security 1's token buckets live in a dict behind `threading.Lock`, because Flask views run on worker threads that share a process. Our metrics store is the same shape: counts in dicts, one lock, held for arithmetic only, never across I/O.
3. **The factory owns it.** The registry is built in `create_app` and hung on `app.extensions["metrics"]`, so tests build a fresh registry per app and never share counters through a module-level default registry. That is a cleaner test story than the library's import-time global, and it fits the composition root everything else here uses.

What we give up, honestly: the library's process collectors (memory and CPU series for free) and its format edge-case armour. We keep the format boring on purpose (names and label values are ours, fixed strings), and process memory arrives in Profiling by other means. If the registry ever needs multiprocess merging or a hundred custom collectors, `prometheus-client` is the documented upgrade, named here so the swap is a decision, not a discovery.

`app/shared/metrics.py`:

```python
import threading


class _Bound:
    def __init__(self, parent, key):
        self._parent, self._key = parent, key

    def inc(self, by=1):
        with self._parent._reg._lock:
            self._parent._vals[self._key] = self._parent._vals.get(self._key, 0) + by


class Counter:
    def __init__(self, reg, name, help_, labelnames):
        self._reg, self.name, self.help = reg, name, help_
        self._labelnames, self._vals = list(labelnames), {}

    def labels(self, **kw):
        key = tuple(kw.get(n, "") for n in self._labelnames)
        with self._reg._lock:
            self._vals.setdefault(key, 0)
        return _Bound(self, key)

    def render(self):
        out = [f"# HELP {self.name} {self.help}", f"# TYPE {self.name} counter"]
        for key, v in sorted(self._vals.items()):
            lab = ",".join(f'{n}="{val}"' for n, val in zip(self._labelnames, key))
            out.append(f"{self.name}{{{lab}}} {v}" if lab else f"{self.name} {v}")
        return out
```

Note the naming trap in that class, caught in this lesson's scratch run: the label names are stored as `_labelnames`, never `labels`, because an attribute called `labels` shadows the `labels()` method and every call site then fails with a list-object error in production. Python punishes the obvious name; the lesson keeps the slightly uglier one.

`Histogram` and `Gauge` follow the same shape: a histogram keeps a list of observed durations per label key and renders one `_bucket` line per edge (plus `_sum` and `_count`), a gauge renders its current value. The factory builds all of them:

```python
# in create_app, beside the pool and clients:
metrics = Registry()
metrics.h = metrics.histogram("http_request_duration_seconds", "How long HTTP requests take",
                              ["method", "route", "status"])
metrics.payments = metrics.counter("payments_settled_total", "Results of settling payments", ["result"])
metrics.versions = metrics.counter("api_version_requests_total", "Requests per API version", ["version"])
metrics.streams = metrics.gauge("sse_open_streams", "Server-sent event streams open right now")
app.extensions["metrics"] = metrics
```

`Registry` renders every metric's lines in registration order. Counters need one line each where the thing happens (`payments.labels(result=...).inc()` in `settle`, `streams` incremented by the stream hub on connect and decremented on close, the outbox backlog *set* by a worker gauge-setter every 15 seconds). The histogram needs the measure hook, next.

## Step 1 continued: filling the histogram with route patterns from the url map
<!-- bite: 863d7584-e897-425a-8df1-5f4d8dd70db7 -->

**The route label is the pattern, not the URL.** Werkzeug knows the matched rule without us parsing anything: in an after-request hook, `request.url_rule.rule` is the template, like `/orders/<int:order_id>`. We keep the timer on `g` from Observability 1's hooks:

```python
@app.before_request
def start_timer():
    g._metrics_t0 = time.perf_counter()


@app.after_request
def measure(resp):
    pattern = request.url_rule.rule if request.url_rule is not None else "unmatched"
    m = current_app.extensions["metrics"]
    m.h.labels(method=request.method, route=pattern,
               status=str(resp.status_code)).observe(time.perf_counter() - g._metrics_t0)
    m.versions.labels(version=version_of(pattern)).inc()
    return resp
```

Two details worth naming. First, `request.url_rule` is `None` when no route matched (a 404 from routing itself), and those requests still deserve a series, labelled `unmatched`, never the raw path. Second, `version_of` here is ten lines of string work on the pattern: `/v1/...` says `v1`, `/v2/...` says `v2`, anything else says `legacy`. It reads the *template*, so the count is per mount, which is exactly the sunset question.

With the real URL, every order id would make a new set of numbers (that is high cardinality), and the metrics system would slowly drown. Labels must have a **small, fixed set of values**: methods, route patterns, status codes, results. Never user ids, order ids, emails or free text. The diagram asserts the arithmetic: two order URLs are one pattern series; a day of 10,000 orders is 10,000 series if labelled wrongly.

## Seeing cardinality
<!-- bite: 593446b0-1271-41b0-81b3-42426803e38c -->

Why the route label is the pattern, not the real URL, and why percentiles, not averages.

![Requests to two order urls labelled with the Werkzeug route pattern make one series, while labelled with the real urls they would make ten thousand series in a day, and of one thousand requests in the sample nine hundred forty at forty milliseconds and sixty at two seconds average one hundred fifty seven point six milliseconds while the p95 is two seconds.](../../../images/fl11a-cardinality.svg)

## Step 2: serving the metrics
<!-- bite: 3cc258ae-8c3a-406a-9ac2-865ec04390c9 -->

The metrics are served for Prometheus to read, at `GET /metrics` on the API app itself, mounted once, with no `@swag_from` dict: **undocumented, so the flasgger pin stays at 60**. That needs its safety story stated plainly, because metrics reveal a lot about your business (orders per minute, failure rates):

1. The API port is never published to the outside (Production Config and Docker 3 keeps it on the internal network; only the gateway's port is the door).
2. The gateway refuses `/metrics` outright with a 404 route row, so the one public door never proxies it. Add that row beside the catch-all routes from API Gateway, and a test asserts the gateway answers 404 for `/metrics` while the API answers 200 internally.

```python
@app.get("/metrics")
def metrics_view():
    return Response(current_app.extensions["metrics"].render(),
                    mimetype="text/plain; version=0.0.4")
```

Prometheus is the program that reads them every 15 seconds and keeps the history. Run it with a small config, `ops/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: api
    scrape_interval: 15s
    static_configs:
      - targets: ["host.docker.internal:8000"]
  - job_name: notifications
    static_configs:
      - targets: ["host.docker.internal:8100"]
```

```bash
docker run -d --name prometheus -p 9090:9090 \
  --add-host host.docker.internal:host-gateway \
  -v "$PWD/ops/prometheus.yml:/etc/prometheus/prometheus.yml" prom/prometheus
```

(Pin a version tag in real use, as with every image. In Compose, [[backend/frameworks/flask/08-production/087-production-config-and-docker-3|lesson 087]] rewrites the targets to service names, `api:8000` and `notifications:8100`, and nothing is published except loopback dashboards.)

Eight completed requests in, the registry renders lines like these, which is the entire format:

```text
payments_settled_total{result="paid"} 2
http_request_duration_seconds_bucket{method="GET",route="/orders/<int:order_id>",status="200",le="0.8"} 2
http_request_duration_seconds_count{method="GET",route="/orders/<int:order_id>",status="200"} 2
```

## Step 3: asking Prometheus, and RED
<!-- bite: d988a15d-aced-4c5f-86a3-345c7fe60340 -->

With Prometheus collecting, you can ask questions across every request at once. Open `http://localhost:9090` and try queries:

1. Requests per second, by route: `sum by (route) (rate(http_request_duration_seconds_count[5m]))`
2. The share that are errors: `sum(rate(http_request_duration_seconds_count{status=~"5.."}[5m])) / sum(rate(http_request_duration_seconds_count[5m]))`
3. How slow the slowest 5% are (the p95): `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`
4. v1 traffic per day, for Versioning 2's sunset decision: `sum(increase(api_version_requests_total{version="v1"}[1d]))`

Those first three are **RED**: **R**ate, **E**rrors, **D**uration. For every service, they're the first three graphs to draw. (Grafana is the usual tool for dashboards on top of Prometheus.)

And the averaging trap, computed in the diagram: 940 requests at 40 ms and 60 at 2,000 ms average (940 × 40 + 60 × 2,000) / 1,000 = 157.6 ms, looks fine, while the p95 is 2,000 ms, because 6 customers in every 100 waited 2 seconds. Averages hide exactly the customers who are suffering. Percentiles from the histogram buckets are the honest summary.

## Step 4: testing what you measure
<!-- bite: 638345fd-a145-4dce-a3d5-c6ea11c845b2 -->

Three checks that the numbers mean what you think, all through `app.test_client()` against a factory-built app with fake services:

1. **The route label**: request `/orders/42` and `/orders/43`, then read `/metrics` and check there's one `route="/orders/<int:order_id>"` series, not two, plus one `route="unmatched"` line after a request to `/nothing-here`.
2. **Business counters**: settling a payment twice gives `paid` once and `already-settled` once.
3. **No metrics through the gateway**: `GET /metrics` on the API app is 200 internally; on the gateway factory it is 404.

## The Python in this lesson
<!-- bite: 89aa2503-7145-4dcc-9798-285116325c1a -->

1. **`threading.Lock` around dict mutation**: Flask views run on worker threads sharing one process, so every `inc` and `observe` takes the registry lock for arithmetic only. Security 1's buckets taught the shape; metrics inherit it. Ten threads incrementing one counter a hundred times each land on exactly 1,000 plus the starting value, verified in scratch.
2. **`request.url_rule.rule` in an after-request hook**: Werkzeug's matched template, read after routing. The Flask equivalent of every framework's matched-pattern label, with no parsing of our own. When it is `None` (routing 404s), label `unmatched` instead of inventing a path.
3. **`_labelnames`, never `labels`, as the attribute**: an instance attribute named `labels` shadows the `labels()` method, and the failure surfaces at the first call site in production. Name the storage something else.
4. **A registry per factory, not per import**: built in `create_app`, hung on `app.extensions`, so tests never share counters and the multi-copy story of Scaling Out 2 starts from one-process truth.
5. **Gauges set from workers**: `outbox_unpublished` is *set* (not incremented) by the worker's periodic SQL count. Gauges model current state; counters model events. Choosing wrong makes graphs lie.

## Your project so far
<!-- bite: 6eb794be-d7e2-4d3a-923e-556da8cb22e1 -->

```text
mama-put/
├── ops/prometheus.yml            ← NEW: scrape config (api :8000, notifications :8100)
└── api + notifications/
    └── app/shared/
        ├── metrics.py            ← NEW: Registry (Counter/Gauge/Histogram), lock-guarded dicts
        ├── hooks.py              ← measure hook: timer on g, pattern + version counters
        └── routes_metrics.py     ← NEW: GET /metrics, undocumented (pin stays 60)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 75fe9cb3-53d5-496b-bda7-9dcdc504b035 -->

1. **URLs as labels.** Cardinality death by a thousand order ids. Patterns from the matched rule, always.
2. **Averages as the headline.** They hide the suffering tail. p95/p99 from buckets.
3. **Metrics through the public door.** `/metrics` on the gateway answers the world your business numbers. Undocumented on the API, refused by the gateway, unpublished in Compose.
4. **Counters where gauges belong (and vice versa).** "Rows waiting" is a gauge set from reality; "payments settled" is a counter incremented per event.
5. **A module-level registry shared by every test app.** Build it in the factory; assert on your own app's `/metrics`.
6. **An attribute named `labels`.** It shadows the method. `_labelnames`, every time.

## Check your understanding
<!-- bite: d7f4b784-30e4-4a69-9262-93f482b0e6cd -->

Try each one before you open the answer.

1. <!-- q: exact id="dac25546" answer="10000" accept="10,000" -->
   A day brings 10,000 orders, each requested as `/orders/<id>`. Labelled by real URL, how many series does that one route produce in a day?

   <details><summary>Answer</summary>

   10,000 series (one per distinct URL), versus 1 with the pattern label. That's cardinality death: the metrics store fills with series that never repeat tomorrow.

   </details>

2. <!-- q: open id="775f7e2d" -->
   940 requests take 40 ms, 60 take 2 s. What does the average say, what does the p95 say, and which do you graph?

   <details><summary>Answer</summary>

   Average = (940 × 40 + 60 × 2,000) / 1,000 = 157.6 ms, looks fine. p95 = 2,000 ms: 6 in every 100 customers waited 2 seconds. Graph and query percentiles (`histogram_quantile` over buckets); the average hides exactly the suffering tail.

   </details>

3. <!-- q: mcq id="a7457858" -->
   Why a hand-rolled registry instead of adding `prometheus-client` in this subject?

   - [x] The text format is lines, the store is the lock-guarded dict this subject already trusts for buckets, and the factory owning it gives tests a clean per-app registry; the library is the named upgrade
   - [ ] The library cannot render histograms
   - [ ] Prometheus refuses library output
   - [ ] Hand-rolled formats render faster

   <details><summary>Answer</summary>

   Fit, stated aloud: the renderer is about sixty lines, the storage pattern is Security 1's, and a per-factory registry beats an import-time global for test isolation. The library's process collectors and edge-case armour are the honest cost, named as the upgrade path.

   </details>

4. <!-- q: open id="01ff1c98" -->
   Where does the `route` label value come from in this stack, and why not from `request.path`? What covers a request to `/nothing-here`?

   <details><summary>Answer</summary>

   From `request.url_rule.rule`, Werkzeug's matched template (for example `/orders/<int:order_id>`), read in the after-request hook. `request.path` is the concrete URL (`/orders/42`), which is the cardinality bug. A routing 404 has `url_rule` as `None` and is labelled `unmatched`.

   </details>

5. <!-- q: gap id="090f70fe" answers="gauge" -->
   "Outbox rows not yet published" is modelled as a ___ set from a periodic SQL count, not incremented per event.

   <details><summary>Answer</summary>

   A **gauge**: it represents current state, set from reality every 15 seconds. Counters are for cumulative events (payments settled); gauges for levels (streams open, backlog now).

   </details>

## Practice
<!-- bite: 7bac6b1c-82c3-481e-9925-308b4abd915d -->

1. Add the registry, the measure hook, the `/metrics` view and the gateway refusal row; run Prometheus locally against the internal scrapes.
2. Break it on purpose: request two order ids and confirm one series; settle a payment twice and read both counters; try `GET /metrics` through the gateway.

**Done when** Prometheus shows RED per route; the p95 query answers 2 s on the rigged distribution while the average stays boring; `route="/orders/<int:order_id>"` is the only orders series; and the gateway answers 404 for `/metrics`.

## Before moving on
<!-- bite: 8a2d7270-f280-4655-82da-4184c2cd06ee -->

Metrics now count everything at once: rates, errors, durations per route pattern, and the averages trap is named and avoided.

But aggregates still don't say *where* a slow payment spent its 412 milliseconds. Logs find events, metrics count them, and traces dissect one. That's next.

**Next:** [[backend/frameworks/flask/08-production/077-observability-3|Observability 3: Traces and Alerts]]. Traces through the stream, and alerts on what customers feel.

## Related
<!-- bite: c388ceaf-c850-4ec2-8e7e-9de7a9b58d8f -->

- [[backend/frameworks/flask/08-production/075-observability-1|Previous: Observability 1]]
- [[backend/frameworks/flask/08-production/081-slos-and-chaos-1|SLOs and Chaos 1]] — the SLO thresholds these buckets must be able to express
- [[backend/frameworks/flask/07-more-than-one-service/070-api-gateway|API Gateway]] — whose refusal row keeps metrics off the public door

## About this lesson
<!-- bite: 6a9073e9-8305-414b-ac2e-ca6c11dedff0 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/076-observability-2|Observability 2]] in Flask idiom, and not run as a whole. Adaptations pinned: a **hand-rolled registry** in the factory (lock-guarded dicts, Security 1's store shape) chosen aloud over `prometheus-client`, whose process collectors are the stated cost and named upgrade; route labels from `request.url_rule.rule` read in an after-request hook (`None` becomes `unmatched`); `/metrics` mounted once on the API app, undocumented, refused by the gateway, so the pin stays **60**. Verified in scratch while writing: one pattern series for two order ids, the `unmatched` line, counter and histogram exposition shapes (including the `le="0.8"` edge), the 157.6 ms average against the 2 s p95, and 1,000 concurrent increments landing exactly. Live risks: Prometheus version behaviour against the hand-rendered text, gateway refusal-row precedence against the catch-all, and gauge-setter wiring in the worker.
- **Level:** Advanced. Part 2 of 3 on observability, in [[backend/frameworks/flask/index|Flask]]. Covers counters, gauges and histograms via a hand-rolled factory registry (choice justified), route-pattern labels from the url map and cardinality, an internal `/metrics` view registered once, Prometheus scraping, RED queries, and percentiles over averages.
