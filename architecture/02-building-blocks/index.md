# Building Blocks

**Building blocks are the reusable components every large system is assembled from: load balancers, caches, databases, queues and the protocols between them.**

Learn these and most system designs become "arrange the right blocks."

## What you'll be able to do

By the end of this section you will be able to:

- choose L4 or L7 load balancing, and place reverse proxies, API gateways and CDNs;
- pick a cache strategy, eviction rule and invalidation plan;
- scale a database with replication, sharding, indexing and denormalisation;
- use queues and pub/sub to level load and handle back-pressure;
- choose between REST, gRPC and GraphQL, and sync or async calls.

## Lessons

1. [[architecture/02-building-blocks/01-load-balancing-and-proxies/index|01 — Load Balancing & Proxies]] — L4/L7 load balancing, algorithms, reverse proxy, API gateway, CDN
2. [[architecture/02-building-blocks/02-caching/index|02 — Caching]] — the cache strategies (cache-aside/write-through/write-behind), where to cache, eviction, and invalidation
3. [[architecture/02-building-blocks/03-databases-at-scale|03 — Databases at Scale]] — SQL vs NoSQL, replication, sharding, indexing, denormalization
4. [[architecture/02-building-blocks/04-messaging-and-async/index|04 — Messaging & Async]] — message queues, pub/sub, event-driven design, back-pressure, queue-based load leveling
5. [[architecture/02-building-blocks/05-communication/index|05 — Communication]] — REST vs gRPC vs GraphQL, sync vs async, and the protocols underneath

## Related

- [[architecture/01-system-design-fundamentals/index|Fundamentals]] — the tradeoffs these blocks navigate
- [[architecture/03-architectural-patterns/index|Architectural Patterns]] — arranging these blocks into whole architectures
- [[languages/01-java/06-applied-systems/01-messaging-with-rabbitmq|Messaging with RabbitMQ (Java)]] — a building block built in real code

## About this section

- **Level:** intermediate; Databases at Scale reaches advanced.
- **Sources:** checked against the [roadmap.sh system design roadmap](https://roadmap.sh/system-design).
