# 14. Production Engineering

**This section is about knowing what a backend is doing once real people use it: logs, metrics and traces that answer "what happened to this request?", targets that say how reliable is reliable enough, breaking things on purpose to see if the defences hold, and finding where the time and memory actually go.**

## Lessons

Each lesson grows `ops/`, beside `services/` from section 12. The labs run Mama Put's services as real Node processes and HTTP servers on your machine and measure them, so every lost log line, hidden slow request and blown error budget in a lesson is counted. They need nothing installed beyond Node. The lessons are written first and run later: each says so at the end until its lab has been run.

### Observability

1. [[backend/14-production-engineering/01-observability-1/index|01 — Observability 1: Logs You Can Search]]: 100 orders at once in plain text that can't be told apart, structured lines with a request id that give the slow order's story in one filter, levels, and redacted secrets.
2. [[backend/14-production-engineering/02-observability-2/index|02 — Observability 2: Metrics and Percentiles]]: counters, a histogram and `/metrics` in Prometheus's format, a mean of about 26 ms hiding a p99 of about 750 ms, and a label that makes 1,000 series.

### Tracing

3. [[backend/14-production-engineering/03-distributed-tracing/index|03 — Distributed Tracing: One Request Across Every Service]]: spans in three services joined by `traceparent`, the card provider named as the slow step, a dropped header splitting the trace, and sampling that keeps whole traces.

### Reliability targets

4. [[backend/14-production-engineering/04-slos-and-slis/index|04 — SLOs and SLIs: How Reliable Is Reliable Enough]]: 30 days of traffic with an outage, a slow day and a blip: a 43,200-request budget 96% spent, burn rates of 1,000 and 9, one page and one ticket, and a naive alert that gets both wrong.

### Testing the defences

5. [[backend/14-production-engineering/05-chaos-testing/index|05 — Chaos Testing: Breaking Things on Purpose]]: a chaos proxy making payments slow, flaky and dead: a timeout bounding calls at 300 ms, retries lifting 70% to 97%, and a breaker cutting 300 calls to 15.

### Profiling

6. [[backend/14-production-engineering/06-profiling/index|06 — Profiling: Where the Time and Memory Go]]: a CPU profile naming the planted loop, event loop delay that every request pays, an index that removes it, and a leak shown by live heap climbing per request.

## By the end you'll be able to

By the end of this section you will be able to:

- write structured logs with request ids, and expose metrics and percentiles;
- trace one request across every service;
- set SLOs and SLIs and spend an error budget;
- break things on purpose with a chaos proxy to test timeouts and retries;
- profile CPU, event-loop delay and memory to find where time goes.

## Go deeper elsewhere

- [[devops/07-observability/index|Observability]] in the DevOps subject: the observability stack (Prometheus, Grafana, Loki, OpenTelemetry) in depth.
- [[devops/12-sre-and-platform-engineering/02-site-reliability-engineering|Site Reliability Engineering]]: SLOs, error budgets and on-call.
- [[architecture/03-architectural-patterns/02-resilience-patterns/index|Resilience Patterns]]: timeouts, retries, circuit breakers and bulkheads as patterns.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
