# 11. System Design

**This section is about what changes when one server isn't enough: running several copies of the backend, sharing requests between them, letting them find each other, and splitting reading from writing and one service's work from the next with events.**

## Lessons

Each lesson grows `scale/`, beside `jobs/` and `cache/` from earlier sections. Its lab starts several copies of a small Mama Put server as real processes on your machine, with a throwaway PostgreSQL and Redis where a lesson needs them, so every lost cart, slow request and stale read in a lesson is measured. The lessons are written first and run later: each says so at the end until its lab has been run.

### Horizontal scaling

1. [[backend/11-system-design/01-horizontal-scaling-1/index|01 — Horizontal Scaling 1: One Process's Limit, Then Three]]: 60 requests at 20 ms of CPU taking about 1,250 ms on one process whatever the cores, three processes on one port in about 450 ms, and no gain past one per core.
2. [[backend/11-system-design/02-horizontal-scaling-2/index|02 — Horizontal Scaling 2: State That Stops You Scaling]]: a cart kept in memory showing 2 of 6 dishes across three copies, a rate limit of 10 letting close to 30 through, and both fixed in Redis.

### Load balancing

3. [[backend/11-system-design/03-load-balancing-1/index|03 — Load Balancing 1: Round Robin and Least Connections]]: a load balancer written by hand, round robin taking about 6,100 ms with one slow kitchen, and least connections about 900 ms.
4. [[backend/11-system-design/04-load-balancing-2/index|04 — Load Balancing 2: Health Checks and Draining]]: a dead backend failing every third request, health checks stopping that within two checks, a retry for GETs, and draining a backend so a deploy fails nothing.

### Service discovery

5. [[backend/11-system-design/05-service-discovery/index|05 — Service Discovery: Servers That Come and Go]]: a registry in a Redis sorted set with heartbeats and a TTL, a balancer that follows it, and the seconds after a crash before the entry runs out.

### CQRS

6. [[backend/11-system-design/06-cqrs-1/index|06 — CQRS 1: A Table Shaped for One Screen]]: a sales screen over 100,000 orders against a read model of 6 rows, kept exact in the same transaction, and what that costs each order.
7. [[backend/11-system-design/07-cqrs-2/index|07 — CQRS 2: Read Models Built Later From Events]]: a projector a moment behind the orders, reading your own write, an event lost by following ids and kept by following transactions, and a rebuild.

### Event-driven architecture

8. [[backend/11-system-design/08-event-driven-architecture-1/index|08 — Event-Driven Architecture 1: Announcing Instead of Calling]]: an order calling three services in about 125 ms and failing when one is down, against one event and subscribers that catch up.
9. [[backend/11-system-design/09-event-driven-architecture-2/index|09 — Event-Driven Architecture 2: Duplicates, Order and Changing Events]]: idempotent subscribers, sequence numbers against late events, and upcasting old event shapes.

## By the end you'll be able to

By the end of this section you will be able to:

- run several copies of a backend and remove the state that stops you scaling;
- balance load with round robin or least connections, health checks and draining;
- let servers find each other through a registry;
- build read models with CQRS, from the same transaction or later from events;
- announce events instead of calling services, and handle duplicates, order and changing events.

## Go deeper elsewhere

- [[architecture/02-building-blocks/01-load-balancing-and-proxies/index|Load Balancing and Proxies]] in the Architecture subject: layer 4 and layer 7 balancers, proxies and their algorithms in more depth.
- [[architecture/03-architectural-patterns/03-data-and-integration-patterns|Data and Integration Patterns]]: CQRS and event sourcing as patterns.
- [[architecture/04-distributed-systems/14-failure-detection-and-membership|Failure Detection and Membership]]: the theory under health checks and heartbeats.

## Related
- [[backend/index|Backend course]]

## About this section

- **Level:** intermediate.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
