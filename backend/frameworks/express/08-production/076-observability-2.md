---
id: 058d7331-eed6-4f42-b67b-9b5fbf5ad9d9
---

# Observability 2: Metrics

**A metric is a number measured over time, like "requests per second" or "how long checkout takes".**

## Before you start
<!-- bite: 731caa8f-eace-47b8-b87c-5db53144c30b -->

You should have pino logging in both services from [[backend/frameworks/express/08-production/075-observability-1|Observability 1]]. You'll run one more container, **Prometheus**, which is free.

After this lesson you will be able to:

1. Add metrics with prom-client: request rates, errors and durations, plus the numbers that matter to Mama Put.
2. Keep labels to a small fixed set, and say why.
3. Serve metrics on an internal port, collect them with Prometheus, and read percentiles instead of averages.

## What a metric is
<!-- bite: 4f898fd0-d9fb-4de2-ae77-ac3b816e4415 -->

Part 1's logs tell you what happened to Bayo's payment. But "how many payments failed in the last 5 minutes?" means counting thousands of lines. So how do we keep numbers about every request, cheaply, and graph them? **Where a log line is one event, a metric sums up all of them at once.** "How many payments failed in the last 5 minutes?" is a metric question.

This is part 2 of 3. We define the metrics, fill them, serve them to Prometheus and ask it questions. Part 3 adds traces, to find *where* something is slow, and alerts.

## Where we stopped
<!-- bite: 730d2f51-47e5-4967-8517-f0509762bb41 -->

Part 1 gave every service structured JSON logs and one id that follows a request across services. That answers "what happened to this payment?" It doesn't answer "is today worse than yesterday?"

## Terms used in this lesson
<!-- bite: cf8ebefe-7374-450f-af90-7f4062090e14 -->

1. **Metric**: This is a number measured over time, like "requests per second" or "how long checkout takes".
2. **Counter**, **gauge**, **histogram**: A counter only goes up (requests served). A gauge goes up and down (open streams). A histogram records how many measurements fell into each size range (so you can ask "how slow were the slowest 5%?").
3. **Cardinality**: This is how many different values a metric's labels can take. High cardinality (a label per user) makes metrics systems slow and expensive.
4. **p95** (95th percentile): This is the time that 95% of requests were faster than. Averages hide the slow requests; percentiles show them.

## Step 1: metrics with prom-client
<!-- bite: d2368c88-43d9-4dd4-b2a9-8dd4b4af4382 -->

Logs tell you about one event. Metrics tell you about all of them at once: "how many payments failed in the last 5 minutes?" is a metric question.

```bash
npm install prom-client -w api -w notifications
```

`api/src/shared/metrics.ts`:

```ts
import client from "prom-client";

export const registry = new client.Registry();
client.collectDefaultMetrics({ register: registry });     // memory, CPU, event-loop lag

export const httpDuration = new client.Histogram({
  name: "http_request_duration_seconds",
  help: "How long HTTP requests take",
  labelNames: ["method", "route", "status"] as const,
  buckets: [0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5],
  registers: [registry],
});

export const apiVersionRequests = new client.Counter({
  name: "api_version_requests_total",
  help: "Requests per API version",
  labelNames: ["version"] as const,
  registers: [registry],
});

export const paymentsSettled = new client.Counter({
  name: "payments_settled_total",
  help: "Results of settling payments",
  labelNames: ["result"] as const,            // paid, already-settled, mismatch, failed, unknown
  registers: [registry],
});

export const openStreams = new client.Gauge({
  name: "sse_open_streams",
  help: "Server-sent event streams open right now",
  registers: [registry],
});

export const outboxBacklog = new client.Gauge({
  name: "outbox_unpublished",
  help: "Outbox rows not yet published",
  registers: [registry],
});
```

## Step 1: filling the histogram
<!-- bite: 0bf8f1ad-8a60-4fb8-a9a9-a7b0f5e130bd -->

The counters and gauges need one line each. The histogram needs a small middleware.

The HTTP histogram is filled by a small middleware:

```ts
export function measureRequests(req: Request, res: Response, next: NextFunction) {
  const stop = httpDuration.startTimer();
  res.on("finish", () => {
    const route = req.route?.path ? `${req.baseUrl}${req.route.path}` : "unmatched";
    stop({ method: req.method, route, status: String(res.statusCode) });
  });
  next();
}
```

**The route label is the pattern, not the URL.** `/v2/orders/:id`, not `/v2/orders/42`. With the real URL, every order id would make a new set of numbers (that's high cardinality), and the metrics system would slowly drown. Labels must have a **small, fixed set of values**: methods, route patterns, status codes, results. Never user ids, order ids, emails or free text.

The others are one line each where the thing happens: `paymentsSettled.inc({ result })` in `settle`, `openStreams.inc()` and `.dec()` in Real-time Updates 1's stream, `apiVersionRequests.inc({ version })` in Versioning 2's routers, a job in the worker that sets `outboxBacklog` from `SELECT count(*) ... WHERE published_at IS NULL` every 15 seconds. In notifications: messages handled by type and result, provider send failures, breaker state changes (Calling Other Services Safely 2's practice).

## Seeing cardinality
<!-- bite: 3da0d84b-0f64-40ac-b3b8-1a02977496a9 -->

Why the route label is the pattern, not the real URL.

![Requests to /v2/orders/42 and /v2/orders/43 labelled with the route pattern make one series, route /v2/orders/:id; labelled with the real URL they make two, and a day of 10,000 orders makes 10,000 series that never go away](../../../images/ex-cardinality.svg)

## Step 2: serving the metrics
<!-- bite: 6cce3be5-ae23-40dc-a79c-8e0419b0c584 -->

The metrics are served for Prometheus to read, on a **separate, internal port**, never on the public API:

```ts
import http from "node:http";

http
  .createServer(async (req, res) => {
    if (req.url !== "/metrics") return res.writeHead(404).end();
    res.writeHead(200, { "Content-Type": registry.contentType });
    res.end(await registry.metrics());
  })
  .listen(9464, "0.0.0.0");
```

Metrics reveal a lot about your business (orders per minute, failure rates), so they're for your team only. In Production Config and Docker 3, Docker keeps port 9464 inside the private network.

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
<!-- bite: ccee1be1-2e2e-4adf-9fff-9bc7c3eeec4d -->

With Prometheus collecting, you can ask questions across every request at once.

Open `http://localhost:9090` and try queries:

1. Requests per second, by route: `sum by (route) (rate(http_request_duration_seconds_count[5m]))`
2. The share that are errors: `sum(rate(http_request_duration_seconds_count{status=~"5.."}[5m])) / sum(rate(http_request_duration_seconds_count[5m]))`
3. How slow the slowest 5% are (the p95): `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m])))`
4. v1 traffic per day, for Versioning 2's sunset decision: `sum(increase(api_version_requests_total{version="v1"}[1d]))`

Those first three are **RED**: **R**ate, **E**rrors, **D**uration. For every service, they're the first three graphs to draw. (Grafana is the usual tool for dashboards on top of Prometheus.)

## Seeing an average hide the slow ones
<!-- bite: 93cc74e1-3038-4342-b298-35eb42ee2ab9 -->

One thousand requests, and two ways to sum up how long they took.

![Of 1,000 requests, 940 take 40 ms and 60 take 2 seconds; the average is about 158 ms, which looks fine, but the p95 is 2 seconds, because 6 customers in every 100 waited 2 seconds](../../../images/ex-p95.svg)

## Step 4: testing what you measure
<!-- bite: 44d00173-e2ad-4f09-92e6-55f52be717d3 -->

Three checks that the numbers mean what you think.

1. **The route label**: request `/v2/orders/42` and `/v2/orders/43` in a test, then read `registry.metrics()` and check there's one `route="/v2/orders/:id"` series, not two.
2. **Business counters**: settling a payment twice gives `paid` once and `already-settled` once.
3. **No metrics on the public port**: `GET /metrics` on the Express app is 404.

## The TypeScript in this lesson
<!-- bite: 1928bd7e-b1da-445f-8db7-e991c27aa256 -->

1. **`labelNames: ["method", "route", "status"] as const`**: `as const` keeps the exact names, so `stop({ method, route, status })` is checked: a typo like `stauts` is a type error.
2. **`const stop = httpDuration.startTimer(); ... stop({...})`**: `startTimer` returns a function; calling it later records how long it's been, with the labels you give.
3. **`req.route?.path`**: `req.route` is only set once a route has matched. For a 404, it's `undefined`, so `?.` avoids a crash and we label it `"unmatched"`.
4. **`res.on("finish", ...)`**: runs when the response has been sent, which is when we know the status and the time.

## Your project so far
<!-- bite: ebfe020d-fef2-4a02-bcd4-3d22fbdf3a29 -->

```text
mama-put/
├── ops/
│   └── prometheus.yml                    ← NEW: scrape api (9464) and notifications (9465)
├── api/
│   ├── package.json                      ← NEW: prom-client
│   └── src/
│       ├── shared/
│       │   ├── metrics.ts                ← NEW: registry, http histogram, business counters and gauges
│       │   ├── measure-requests.ts       ← NEW: route-pattern labels
│       │   └── metrics-server.ts         ← NEW: /metrics on internal port 9464
│       └── payments/ · kitchen/ · worker.ts     ← counters and gauges where things happen
└── notifications/
    └── src/
        └── metrics.ts                    ← NEW: messages handled, send failures, breaker changes; port 9465
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: f22ae08c-b531-43f5-a13c-0ecdf621819c -->

1. **Real URLs or user ids as metric labels.** Cardinality explodes. Route patterns and small fixed sets only.
2. **Averages.** A 158 ms average can hide 6 customers in every 100 waiting 2 seconds. Use percentiles.
3. **Metrics on the public port.** They tell competitors and attackers your business.

## Check your understanding
<!-- bite: 730a9d97-ca70-45fb-86e0-8cfe8fe004d1 -->

Try each one before you open the answer.

1. <!-- q: open id="99299652" -->
   Why is `route` labelled `/v2/orders/:id` and not `/v2/orders/42`?

   <details><summary>Answer</summary>

   Each different label value makes a separate series. Real ids would make one per order, forever growing, until the metrics system slows down or falls over. The route pattern has a small fixed set of values.

   </details>

2. <!-- q: open id="a2ebd0f2" -->
   Which three numbers would you graph first for a new service, and what do they tell you?

   <details><summary>Answer</summary>

   Rate (requests per second), errors (the share that fail), and duration (how long they take, as percentiles). Together they say whether the service is busy, broken, or slow.

   </details>

3. <!-- q: mcq id="019b1c00" -->
   Which kind of metric fits "server-sent event streams open right now"?

   - [x] A gauge
   - [ ] A counter
   - [ ] A histogram
   - [ ] A log line

   <details><summary>Answer</summary>

   A gauge: it goes up when a stream opens and down when it closes. A counter only goes up; a histogram records sizes of measurements.

   </details>

4. <!-- q: gap id="f1dbc571" answers="158|157.6|about 158" -->
   Of 1,000 requests, 940 take 40 ms and 60 take 2 seconds (2,000 ms). The average is about ___ ms.

   <details><summary>Answer</summary>

   About 158 ms: (940 × 40 + 60 × 2,000) ÷ 1,000 = (37,600 + 120,000) ÷ 1,000 = 157.6 ms. It looks fine, but the p95 is 2 seconds.

   </details>

5. <!-- q: mcq id="c13c6cd9" -->
   Why are metrics served on port 9464 and not on the Express app?

   - [x] Metrics reveal the business, so they stay on an internal port
   - [ ] Prometheus can only read port 9464
   - [ ] Express is too slow to serve them
   - [ ] So they can use HTTP/2

   <details><summary>Answer</summary>

   Metrics reveal your business (orders per minute, failure rates), so they're for your team only. A separate internal port is easy to keep off the internet; `GET /metrics` on the public app is a 404.

   </details>

6. <!-- q: mcq id="e92d5508" -->
   What does `histogram_quantile(0.95, ...)` give you?

   - [x] The time 95% of requests were faster than
   - [ ] The average of the fastest 95%
   - [ ] The number of requests over 0.95 s
   - [ ] The error rate as a fraction

   <details><summary>Answer</summary>

   The p95: the time that 95% of requests were faster than. It shows the slow requests an average hides.

   </details>

## Practice
<!-- bite: e73bd668-b243-4829-b5e7-b925cadc87b7 -->

1. Add the counters and gauges listed in step 1, in both services, including the outbox backlog job.
2. Run Prometheus, and try the four queries from step 3.
3. Write the three tests from step 4.

**Done when** Prometheus shows RED graphs for the API, `payments_settled_total` goes up when you pay, the tests pass, and `GET /metrics` on the Express app is 404.

## Before moving on
<!-- bite: 762d0858-a5fc-418c-93c1-c14d13ab1ad2 -->

Both services now keep numbers about every request and every payment, Prometheus collects them every 15 seconds, and percentiles show the slow requests an average would hide.

But a graph tells you *that* receipts got slow, not *where*. Was it the outbox, the stream, the gRPC call, or the email provider? And nobody is watching the graphs at 12:40 on a Friday.

**Next:** [[backend/frameworks/express/08-production/077-observability-3|Observability 3: Traces and Alerts]]. Following one request through every service with OpenTelemetry, and alerts that wake someone only when customers feel it.

## Related
<!-- bite: c368d093-cc11-45cc-ae60-253f17aadfbb -->

- [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2]]: the v1 traffic number that decides its sunset
- [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1]]: the streams the `sse_open_streams` gauge counts
- [[backend/frameworks/express/08-production/075-observability-1|Previous: Observability 1]]

## About this lesson
<!-- bite: 8e354848-e8c8-40b0-8e14-a75f81db7a67 -->

**Level:** Advanced. Lesson 76, part 2 of 3 on observability, in [[backend/frameworks/express/index|Express]]. Covers metrics with prom-client (counters, gauges, histograms, default metrics), route-pattern labels and cardinality, an internal metrics port, Prometheus queries for rate, errors and duration, percentiles versus averages, and testing labels and counters. Split from the single "Observability" lesson on 2026-12-10.
