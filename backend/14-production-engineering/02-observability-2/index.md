---
id: 57434887-7d9c-4f11-b1f0-cd1ea98882bc
---

# Observability 2: Metrics and Percentiles

**Metrics are numbers a service adds up as it runs, such as requests by status and how long they took, cheap enough to keep for every request and quick to graph and alert on; timings belong in histograms, because an average hides exactly the slow requests customers complain about.**

## What metrics are
<!-- bite: 5e88e579-e8bb-47b8-bb7e-4fb8feadf70b -->

[[backend/14-production-engineering/01-observability-1/index|Observability 1]]'s logs tell the story of one request. To ask "how many orders failed in the last five minutes?" from logs, you'd count millions of lines. **Metrics** keep the count as you go instead: a **counter** that goes up by one for every answered request, labelled by route and status, and a **histogram** that sorts every request's duration into buckets ("10 ms or less", "25 ms or less" …).

A service shows its current numbers at `GET /metrics` in a simple text format. **Prometheus**, a monitoring server, fetches it every 15 seconds or so from every copy of every service and stores the numbers over time; Grafana draws them. This lesson writes the counter, the histogram and the endpoint, and shows why the mean of Mama Put's order times says "all fine" while 2 customers in 100 wait almost a second.

## Before you start
<!-- bite: 6d991531-8f56-41e3-82af-46faa2f672b1 -->

You should have finished [[backend/14-production-engineering/01-observability-1/index|Observability 1]], and know percentiles from [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]].

After this lesson you will be able to:

1. Choose between a counter and a histogram for a measurement.
2. Serve metrics in Prometheus's format.
3. Work out a percentile from histogram buckets, and explain why the mean misleads.
4. Pick labels that don't explode into millions of series.

## Where we stopped
<!-- bite: 3679659b-e687-4b55-8157-3dda7fb28cc4 -->

`ops/log.ts` writes one structured line per request. Today `metrics.ts` adds a `Counter`, a `Histogram` and `withMetrics`, which counts and times every request and serves `/metrics`. The lab sends 1,000 orders: most about 10 ms, 2 in 100 at 800 ms, 3 in 100 failing.

## Think of it like this
<!-- bite: 907e689b-83b0-408e-ba21-c013f361d0b8 -->

The boy with the notebook writes a line for every plate. To know how many plates went out today, Mama Put has to count every line.

So she puts up a tally board. A stroke for every plate out, another column for every plate sent back. And for how long each order took, a row of boxes: "under 5 minutes", "under 10", "under 30", "over 30", with a stroke in one box per order.

At closing, "the average wait was 6 minutes" sounds fine. The boxes show 2 strokes in "over 30": two customers waited half an hour, and they're the ones who won't come back.

**Where the picture stops working.** The tally board doesn't say which two customers. For that, she still needs the notebook. Metrics say something is wrong; logs and traces say what.

## Terms used in this lesson
<!-- bite: a9729e36-83cf-4215-9fb2-4ad855ac91aa -->

1. **Metric**: This is a number a service keeps over time, such as requests served, with labels saying what it's about.
2. **Counter**: This is a metric that only goes up. Graphs show its rate: how fast it grows per second.
3. **Histogram**: This is a metric that counts observations into buckets by size, so percentiles can be worked out from it.
4. **Percentile**: The p99 is the value 99% of observations are at or below. The p50 is the median.
5. **Series**: This is one metric with one set of label values, such as `http_requests_total{route="/orders/:id",status="500"}`. Each series costs memory and storage.
6. **Cardinality**: This is how many series a metric has: the number of different label value combinations.

## Step 1: counters, histograms and the endpoint
<!-- bite: b9669f50-486d-4322-8aad-bfc3c8a0f466 -->

Create `metrics.ts`:

```ts
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";

type Labels = Record<string, string>;
const key = (l: Labels) => Object.entries(l).sort().map(([k, v]) => `${k}="${v}"`).join(",");

// A counter only goes up: requests served, orders placed, errors. Each set of label values is its own series.
export class Counter {
  series = new Map<string, number>();
  name: string;
  help: string;
  constructor(name: string, help: string) { this.name = name; this.help = help; }
  inc(labels: Labels, by = 1) { const k = key(labels); this.series.set(k, (this.series.get(k) ?? 0) + by); }
  render() {
    return [`# HELP ${this.name} ${this.help}`, `# TYPE ${this.name} counter`,
            ...[...this.series].map(([k, v]) => `${this.name}{${k}} ${v}`)];
  }
}

// A histogram counts observations into buckets ("how many took 50 ms or less"), so percentiles can be worked
// out later from the counts, across every copy of the server, without keeping every single timing.
export class Histogram {
  counts = new Map<string, number[]>();
  sums = new Map<string, number>();
  name: string;
  help: string;
  buckets: number[];
  constructor(name: string, help: string, buckets = [5, 10, 25, 50, 100, 250, 500, 1000, 2500]) {
    this.name = name; this.help = help; this.buckets = buckets;
  }
  observe(labels: Labels, value: number) {
    const k = key(labels);
    const c = this.counts.get(k) ?? new Array(this.buckets.length + 1).fill(0);
    const i = this.buckets.findIndex((b) => value <= b);
    c[i === -1 ? this.buckets.length : i]++;                  // the last slot is "more than the largest bucket"
    this.counts.set(k, c);
    this.sums.set(k, (this.sums.get(k) ?? 0) + value);
  }
  // The q-th quantile (0.99 for p99), estimated as Prometheus's histogram_quantile does: find the bucket the
  // q-th observation falls in, and interpolate linearly inside it.
  quantile(q: number, labels: Labels) {
    const c = this.counts.get(key(labels))!;
    const total = c.reduce((a, b) => a + b, 0);
    let rank = q * total, below = 0;
    for (let i = 0; i < c.length; i++) {
      if (below + c[i] >= rank) {
        const lo = i === 0 ? 0 : this.buckets[i - 1], hi = this.buckets[i] ?? this.buckets.at(-1)!;
        return lo + (hi - lo) * ((rank - below) / c[i]);
      }
      below += c[i];
    }
    return this.buckets.at(-1)!;
  }
  mean(labels: Labels) {
    const c = this.counts.get(key(labels))!;
    return this.sums.get(key(labels))! / c.reduce((a, b) => a + b, 0);
  }
  render() {
    const out = [`# HELP ${this.name} ${this.help}`, `# TYPE ${this.name} histogram`];
    for (const [k, c] of this.counts) {
      let running = 0;
      this.buckets.forEach((b, i) => { running += c[i]; out.push(`${this.name}_bucket{${k},le="${b}"} ${running}`); });
      running += c[this.buckets.length];
      out.push(`${this.name}_bucket{${k},le="+Inf"} ${running}`, `${this.name}_sum{${k}} ${this.sums.get(k)}`,
               `${this.name}_count{${k}} ${running}`);
    }
    return out;
  }
}

export const requests = new Counter("http_requests_total", "Requests answered, by route and status.");
export const duration = new Histogram("http_request_duration_ms", "Time to answer, in milliseconds, by route.");

// Wrap a handler to count every request and time it, labelled by route (the pattern, never the raw path,
// which would make a new series for every order id), and serve all metrics at GET /metrics.
export function withMetrics(route: (url: string) => string,
                            handle: (req: IncomingMessage, res: ServerResponse) => Promise<void>) {
  return createServer(async (req, res) => {
    if (req.url === "/metrics") {
      res.setHeader("content-type", "text/plain; version=0.0.4");
      return res.end([...requests.render(), ...duration.render()].join("\n") + "\n");
    }
    const start = performance.now();
    await handle(req, res).catch(() => { res.statusCode = 500; res.end(); });
    const r = route(req.url!);
    requests.inc({ route: r, status: String(res.statusCode) });
    duration.observe({ route: r }, performance.now() - start);
  });
}
```

1. **`Counter`** keeps one number per label set.
2. **`Histogram`** keeps a count per bucket and a running sum. It never keeps individual timings, so its size doesn't grow with traffic.
3. **`quantile`** finds the bucket the p99 falls in and interpolates inside it, as Prometheus's `histogram_quantile` does. The answer is only as precise as the buckets: put bucket edges near the times you care about, such as your target.
4. **`withMetrics`** labels by `route`, the pattern `/orders/:id`, not the path `/orders/512`.

**Done when** `metrics.ts` exists.

## Step 2: the mean against the p99
<!-- bite: c65c4165-a477-4e4a-881f-559565b461b1 -->

Send the 1,000 orders and read the mean, the p50 and the p99 from the histogram.

<details><summary>What you should see</summary>

The mean is about 26 ms, the p50 about 10 ms, and the p99 about 750 ms. The mean is pulled up a little by the slow 2%, not enough to notice; the p99 shows them. If each customer opens 5 pages a visit, a 2% chance of a slow page per page is about a 10% chance per visit. Always graph p50, p95 and p99, never only the mean.

</details>

![1,000 order times sorted: almost all about 10 ms and 20 at 800 ms; the mean, about 26 ms, sits in the fast part; the p99, about 750 ms, is in the slow tail](../../images/bo-percentiles.svg)

**Done when** the p99 was over 500 ms while the mean was under 50.

## Step 3: what Prometheus reads
<!-- bite: a3a920ee-a464-46a7-ae8c-ef0920c4fa89 -->

Fetch `/metrics` and find the counters.

<details><summary>What you should see</summary>

Lines like `http_requests_total{route="/orders/:id",status="200"} 970` and `…status="500"} 30`, the histogram's `_bucket` lines with their `le` ("less than or equal") edges, `_sum` and `_count`. The error rate is 30 ÷ 1,000 = 3%. In Prometheus, the same question over time is `rate(http_requests_total{status="500"}[5m]) / rate(http_requests_total[5m])`. Track rate, errors and duration for every service: the **RED** method.

</details>

**Done when** the counts added up to 1,000.

## Step 4: labels that explode
<!-- bite: ae83b4d6-58eb-460f-88d4-bf53ce2eeb16 -->

Count the series made by labelling 1,000 requests by raw path, and by route.

<details><summary>What you should see</summary>

1,000 series by path, one per order, against 2 by route and status. Prometheus keeps every series in memory; a label with an order id, a customer id or a full URL makes millions, and the monitoring falls over before the service does. Ids belong in logs and traces; metrics get labels with a handful of values (route, method, status, service).

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py observability-2/typescript` runs the checks and checks this page still shows the same code. It needs nothing but Node.

**Done when** you've seen 1,000 series from one label.

## Step 5: your turn
<!-- bite: c64b5cee-9209-4a14-ae31-a3175e00b1cb -->

On your own, without the lab: write the three metrics you'd add for section 10's job workers, with their type, labels and the alert you'd put on each.

<details><summary>What you should see</summary>

`jobs_total{queue, outcome}` (counter; outcome is `done`, `retried` or `failed`): alert when `failed` grows faster than a few a minute. `job_duration_ms{queue}` (histogram): alert when its p95 passes the time a customer would notice (a text arriving minutes late). `jobs_waiting{queue}` (a **gauge**, a number that can go up and down, set from `SELECT count(*) … WHERE status = 'queued'`) and the age of the oldest waiting job: alert when either keeps rising, which means workers can't keep up or are stuck. No labels by job id or customer.

</details>

**Done when** each metric has a type, labels and an alert.

## Check your understanding
<!-- bite: 916da145-448b-4e5b-80a7-dbdc58d3a63d -->

Try each one before you open the answer.

1. <!-- q: mcq id="c6d562a3" -->
   Which should be a counter rather than a histogram?

   - [ ] how long each order took
   - [x] how many orders failed
   - [ ] the size of each uploaded photo
   - [ ] how long each database query took

   <details><summary>Answer</summary>

   A count of events only goes up: a counter. Sizes and durations have a spread worth seeing: a histogram.

   </details>

2. <!-- q: exact id="36457be7" answer="99" -->
   A service answered 10,000 requests, 9,900 of them in under 100 ms. What percentile does 100 ms correspond to?

   <details><summary>Answer</summary>

   9,900 of 10,000 is 99%, so 100 ms is the p99.

   </details>

3. <!-- q: mcq id="01149773" -->
   Why does the mean hide slow requests?

   - [ ] it's calculated wrongly
   - [x] a few slow requests among many fast ones move the mean only a little, so it looks normal while some customers wait a long time
   - [ ] it ignores errors
   - [ ] it only counts fast requests

   <details><summary>Answer</summary>

   20 requests at 800 ms among 980 at 10 ms move the mean from 10 to about 26 ms. The p99 lands among the 20.

   </details>

4. <!-- q: mcq id="ec47c3e4" -->
   A teammate adds a `customer_id` label to `http_requests_total`, and Mama Put has 200,000 customers. What happens?

   - [ ] nothing: labels are free
   - [x] up to 200,000 series per route and status, and the monitoring server's memory and storage blow up
   - [ ] Prometheus merges them
   - [ ] the counter becomes a histogram

   <details><summary>Answer</summary>

   Each distinct label value is a separate series. Put per-customer detail in logs and traces, where it's searched, not kept as series.

   </details>

5. <!-- q: open id="c230d730" -->
   The payments dashboard shows the mean response time flat at 120 ms all week, but support says customers keep complaining that paying is slow. Explain what's likely going on and what you'd add to the dashboard.

   <details><summary>Answer</summary>

   The mean is hiding a tail: most payments are fast, and a small share are very slow, perhaps a provider that times out at 30 seconds for a few percent of cards, which barely moves the mean. Add the p50, p95 and p99 from a duration histogram (with buckets up to at least the timeout), so the slow share shows; split by provider or payment method as a label with a few values, since one provider may be the cause; and graph the error rate beside it, since timeouts may end as errors. Then use logs or traces filtered to slow requests to see where the time goes.

   </details>

## Before moving on
<!-- bite: b6e84eb5-f236-446b-b4b6-df9c67a9a602 -->

Metrics say the p99 of orders is 750 ms. They don't say whether the time went in the gateway, in orders, in the database or in the payment provider. [[backend/14-production-engineering/03-distributed-tracing/index|Distributed Tracing]] follows one request through every service and shows where its time went.

## Related
<!-- bite: 2c6d7c3b-48b1-4471-a36a-d8154d914ff3 -->

- [[backend/14-production-engineering/01-observability-1/index|Observability 1]]: logs.
- [[devops/07-observability/02-the-observability-stack|The Observability Stack]]: Prometheus and Grafana.
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|Load and Performance Testing]]: percentiles under load.

## About this lesson
<!-- bite: 67d36cb9-8830-4bd1-b2cd-5ab99b6c5ad4 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on observability, backend section 14.
- **Checked (once run):** the lab sends 1,000 orders to a server in the test process (980 taking 8 to 12 ms, 20 taking 800 ms, 30 answering 500) and asserts: the histogram's mean is under 50 ms, its p50 under 25 ms and its p99 at least 500 ms; `/metrics` has counter and histogram `TYPE` lines, 970 + 30 = 1,000 requests by status and a histogram count of 1,000; labelling 1,000 requests by raw path makes 1,000 series, by route and status 2. "About 26, 10 and 750 ms" are worked out, not measured. Step 5 is the learner's own and isn't in the lab.
