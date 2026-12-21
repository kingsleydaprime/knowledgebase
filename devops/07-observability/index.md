# Observability

**Observability is being able to tell whether a live system is healthy, and why it is not, from its metrics, logs and traces.**

You cannot operate what you cannot see. The [[languages/01-java/03-tooling/05-logging-and-observability|Java logging lesson]] covers SLF4J/Logback and a Micrometer→Prometheus path from a real pipeline; this section is the infrastructure-side view of the tools and concepts.

## What you'll be able to do

By the end of this section you will be able to:

- explain the three pillars (metrics, logs, traces) and how observability differs from monitoring;
- set SLIs and SLOs, spend an error budget, and decide when an alert should wake someone;
- watch the four golden signals;
- choose a stack: Prometheus and Grafana, ELK, Loki or Graylog, OpenTelemetry and Jaeger, or a hosted APM.

## Reading order

1. [[devops/07-observability/01-observability-fundamentals/index|01 — Observability Fundamentals]] — the three pillars (metrics, logs, traces), monitoring vs observability, SLIs/SLOs/SLAs and error budgets, alerting, and the four golden signals
2. [[devops/07-observability/02-the-observability-stack|02 — The Observability Stack]] — Prometheus + Grafana (metrics), the ELK stack / Loki / Graylog (logs), OpenTelemetry + Jaeger (tracing), and the APM landscape (Datadog, New Relic, Dynatrace)

## Related
- [[languages/01-java/03-tooling/05-logging-and-observability|Logging & Observability (Java)]] — the application-side view, grounded in a real pipeline
- [[devops/10-orchestration/index|Orchestration]] — Prometheus is the de-facto k8s monitoring stack
- [[devops/index|DevOps]] — the whole subject

## About this section

- **Level:** advanced.
- **Sources:** the Java logging lesson comes from a real pipeline; the stacks in lesson 02 are written from the [roadmap.sh DevOps roadmap](https://roadmap.sh/devops) and the tools' official documentation, not from running them in production.
