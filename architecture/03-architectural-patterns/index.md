# Architectural Patterns

**Architectural patterns are the proven ways of arranging the [[architecture/02-building-blocks/index|building blocks]] into a whole system that survives failure and can change over time.**

## What you'll be able to do

By the end of this section you will be able to:

- choose between a monolith, microservices and serverless with the real trade-offs;
- add circuit breakers, bulkheads, retries, timeouts and throttling so partial failure stays partial;
- use CQRS, event sourcing, sagas and the strangler fig;
- apply the microservices patterns: discovery, gateways, sidecars, backends-for-frontends;
- save a change and announce it reliably with a transactional outbox.

## Lessons

1. [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/index|01 — Monolith / Microservices / Serverless]] — the fundamental structural choice, and the real trade-offs (microservices are not a default)
2. [[architecture/03-architectural-patterns/02-resilience-patterns/index|02 — Resilience Patterns]] — circuit breaker, bulkhead, retry, timeout, throttling — designing so partial failure stays partial
3. [[architecture/03-architectural-patterns/03-data-and-integration-patterns|03 — Data & Integration Patterns]] — CQRS, event sourcing, saga, materialized views, strangler fig
4. [[architecture/03-architectural-patterns/04-microservices-patterns|04 — Microservices Patterns]] — service discovery, API gateway/aggregation, sidecar/ambassador, backends-for-frontends, leader election
5. [[architecture/03-architectural-patterns/05-transactional-outbox/index|05 — Transactional Outbox]] — saving a change *and* announcing it without a dual write: lost vs phantom events, the outbox table and relay, at-least-once delivery, idempotent consumers. **With a lab that crashes at the worst moments**

## Related
- [[devops/11-delivery-and-advanced/04-cloud-design-patterns|Cloud Design Patterns (DevOps)]] — the same resilience patterns from the ops angle
- [[devops/10-orchestration/index|Orchestration (DevOps)]] — what microservices run on
- [[architecture/04-distributed-systems/index|Distributed Systems]] — the theory these patterns manage

## About this section

- **Level:** intermediate to advanced.
- **Sources:** checked against the [roadmap.sh system design roadmap](https://roadmap.sh/system-design).
- **Checked:** the Transactional Outbox lab was run; its production details (CDC tooling, relay locking) come from documentation.
