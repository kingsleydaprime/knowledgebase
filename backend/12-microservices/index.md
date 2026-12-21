# 12. Microservices

**This section is about splitting one backend into services that each own their data: where to draw the lines, how to change data in two services without a shared transaction, and how clients reach many services through one front door.**

## Lessons

Each lesson grows `services/`, beside `scale/` from section 11. Mama Put is split into a menu service, an orders service and a payments service, each with its own PostgreSQL database in one throwaway cluster, so every lost event, half-finished order and stuck lock in a lesson is measured. The lessons are written first and run later: each says so at the end until its lab has been run.

Before you start, read [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|Modular Monolith to Services]]: it draws the lines inside one codebase, and this section moves them onto the network.

### Service boundaries

1. [[backend/12-microservices/01-service-boundaries-1/index|01 — Service Boundaries 1: Each Service Owns Its Data]]: a database per service, an order item for a missing dish accepted across two databases, asking the menu service (about 45 ms, fails when it's down) against a local copy of prices (about 1 ms, briefly stale).
2. [[backend/12-microservices/02-service-boundaries-2/index|02 — Service Boundaries 2: What Every Call Costs]]: the "my order" page from four services: 7 calls deep in about 110 ms against 2 deep in about 32 ms, degrading when payments is down, and availability multiplying.

### The outbox

3. [[backend/12-microservices/03-the-outbox-1/index|03 — The Outbox 1: Saving and Publishing as One Step]]: a dual write losing 10 events in 100 crashes, an outbox written in the order's transaction, and a relay that loses nothing and publishes 10 twice.
4. [[backend/12-microservices/04-the-outbox-2/index|04 — The Outbox 2: A Relay You Can Run in Production]]: two relays with `SKIP LOCKED` each publishing a row once but out of order, one leader by advisory lock, `LISTEN`/`NOTIFY` in milliseconds, and cleanup.

### Distributed transactions and sagas

5. [[backend/12-microservices/05-distributed-transactions/index|05 — Distributed Transactions: Two-Phase Commit and Why It's Avoided]]: `PREPARE TRANSACTION` across an orders and a payments database, a coordinator crash leaving a wallet locked, resolving in-doubt transactions, and why services avoid it.
6. [[backend/12-microservices/06-sagas-1/index|06 — Sagas 1: Steps and Compensations]]: an orchestrated order, payment and kitchen saga through a declined payment and a sold-out dish, compensations newest first, and the pending state everyone can see.
7. [[backend/12-microservices/07-sagas-2/index|07 — Sagas 2: Surviving a Crash Halfway]]: a saga log that survives a crash after a step commits, idempotent steps that charge once where the old ones charged twice, recovery, and orchestration against choreography.

### API gateways and backends for frontends

8. [[backend/12-microservices/08-api-gateways/index|08 — API Gateways: One Front Door]]: routing by path, a forged token stopped at the door, a spoofed identity header replaced, 10 of 20 requests through a rate limit, and one aggregated call from a phone.
9. [[backend/12-microservices/09-backends-for-frontends/index|09 — Backends for Frontends: One Backend per Client]]: an app BFF and a web BFF behind the gateway, 3 calls and 229 bytes against 4 calls and 463 (569 for one size), the total left to the orders service (₦5,100, not the ₦5,600 the prices add up to), and when one gateway is enough.

## By the end you'll be able to

By the end of this section you will be able to:

- draw service boundaries where each service owns its data, and count what every call costs;
- save and publish as one step with an outbox and a production relay;
- explain two-phase commit and why it is avoided;
- run sagas with compensations that survive a crash halfway;
- put an API gateway and backends-for-frontends in front of the services.

## Go deeper elsewhere

- [[architecture/03-architectural-patterns/01-monolith-microservices-serverless/index|Monolith, Microservices, Serverless]] in the Architecture subject: when each is the right shape.
- [[architecture/03-architectural-patterns/05-transactional-outbox/index|Transactional Outbox]]: the outbox as a pattern, in several languages.
- [[architecture/03-architectural-patterns/04-microservices-patterns|Microservices Patterns]]: gateways, backends for frontends and sidecars.
- [[architecture/04-distributed-systems/10-distributed-transactions|Distributed Transactions]]: the theory under two-phase commit and sagas.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
