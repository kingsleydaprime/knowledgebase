# Backend

## What a backend is

**The backend is the part of an app that runs on a server, out of sight: it stores the data, applies the rules, and answers requests from the app you see.**

When you log in to a banking app, the screen you tap is the **frontend**. When you press "Send money", the app sends a message (a **request**) over the internet to the bank's **backend**. The backend checks that it's really you, checks you have enough money, updates both accounts in the database, and sends back an answer (a **response**): "Transfer successful". The frontend then shows you that message.

The backend exists because some things can't be trusted to the user's device. Anyone can tamper with an app on their own phone, so the rules that matter, such as "you can't spend money you don't have", must be checked on a server you control.

This course teaches the ideas that are true whichever language or framework you use. The [[backend/frameworks/index|frameworks]] section then shows how to do them in JavaScript, Java, Python, C#, Go and Rust.

## What you'll be able to do

By the end you will be able to:
- explain how a request travels: TCP, HTTP, TLS and DNS, and how real-time connections like WebSockets work;
- explain what happens from the moment a request reaches a server until the response goes back;
- design an **API**, the set of requests your backend accepts and what it answers;
- organise backend code so it stays easy to change as it grows;
- use a database safely from your code;
- handle logging in and permissions: who you are, and what you're allowed to do;
- deal with the things every feature needs, such as checking input, handling errors and limiting abuse;
- test a backend and check how it copes with heavy use.

## Where to start

Read the sections in order. Section 04 is the heart of the course.

**Before you start:** you should be able to write basic code ([[programming-fundamentals/index|Programming Fundamentals]]). Knowing a little about [[networking/index|how the internet works]] and [[databases/00-your-first-sql|basic SQL]] helps.

### 01. Foundations

- [[backend/01-foundations/01-what-a-backend-is|What a Backend Actually Is]]: the backend's four jobs, and the one rule behind all of them: never trust the user's device.
- [[backend/01-foundations/02-http-servers|HTTP Servers]]: how a request physically reaches your server, and how the server answers.
- [[backend/01-foundations/03-the-request-lifecycle/index|The Request Lifecycle]]: every step a request goes through inside your server, and how to work out which step a bug is in.
- [[backend/01-foundations/04-runtime-and-concurrency-models/index|Runtime and Concurrency Models]]: the three ways servers handle many users at once. It explains why frameworks behave differently, so read it before choosing one.

### 02. Networking and Protocols

How a request physically travels, built by hand in a small `wire/` folder. See the [[backend/02-networking-and-protocols/index|section index]].

- [[backend/02-networking-and-protocols/01-tcp-ip-1/index|01 — TCP/IP 1: Addresses, Ports and the Handshake]]: what IP, TCP and ports do, the three-way handshake, and a server that answers orders over raw TCP.
- [[backend/02-networking-and-protocols/02-tcp-ip-2/index|02 — TCP/IP 2: Byte Streams, Timeouts and Connection Limits]]: why one chunk isn't one message, framing with a line buffer, idle timeouts, TIME_WAIT and keep-alive.
- [[backend/02-networking-and-protocols/03-http-internals-1/index|03 — HTTP Internals 1: The Message on the Wire]]: the request line, headers, blank line and body, and an HTTP server written on raw TCP.
- [[backend/02-networking-and-protocols/04-http-internals-2/index|04 — HTTP Internals 2: Keep-Alive, Chunked Bodies, HTTP/2 and HTTP/3]]: reusing connections, chunked bodies in hexadecimal, and what HTTP/2 and HTTP/3 change.
- [[backend/02-networking-and-protocols/05-tls-1/index|05 — TLS 1: What HTTPS Promises, and the Handshake]]: what TLS does and doesn't protect, the one-round-trip handshake, and the chain of trust.
- [[backend/02-networking-and-protocols/06-tls-2/index|06 — TLS 2: Certificates in Your Own Backend]]: serving HTTPS, why clients refuse self-signed certificates, termination at the load balancer, HSTS and mutual TLS.
- [[backend/02-networking-and-protocols/07-dns/index|07 — DNS for Backend Engineers]]: following a lookup, record types, and moving servers safely with TTLs.
- [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|08 — REST, GraphQL and gRPC 1: One Menu, Three Shapes]]: the same request three ways, and protobuf encoded by hand.
- [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|09 — REST, GraphQL and gRPC 2: What Each One Costs, and Choosing]]: the N+1 problem and a batch loader, caching, changing an API, and choosing.
- [[backend/02-networking-and-protocols/10-real-time-1/index|10 — Real-time 1: Polling, Long Polling, Server-Sent Events and WebSockets]]: what polling costs, the four ways side by side, and server-sent events by hand.
- [[backend/02-networking-and-protocols/11-real-time-2/index|11 — Real-time 2: The WebSocket Handshake by Hand]]: the upgrade request, computing the accept value, and checking `Origin`.
- [[backend/02-networking-and-protocols/12-real-time-3/index|12 — Real-time 3: Reading and Writing WebSocket Frames]]: opcodes, lengths and masking byte by byte, and an echo server a real client talks to.
- [[backend/02-networking-and-protocols/13-real-time-4/index|13 — Real-time 4: Keeping Connections Alive]]: auth on connect, heartbeats, backoff with jitter, and catching up on missed events.
- [[backend/02-networking-and-protocols/14-real-time-5/index|14 — Real-time 5: Scaling WebSockets Across Servers]]: pub/sub between servers, how many connections a server holds, slow clients, and load testing.

### 03. API Engineering

- [[backend/03-api-engineering/01-rest-resources-1/index|01 — REST Resources 1: Nouns, Methods and Status Codes]]: designing the requests your backend accepts and the answers it gives. Once other apps depend on it, it's hard to change.
- [[backend/03-api-engineering/02-rest-resources-2/index|02 — REST Resources 2: Errors a Client Can Act On]]: one error shape for the whole API, and the right status for each failure.
- [[backend/03-api-engineering/03-versioning/index|03 — Versioning: Changing an API Without Breaking Its Clients]]: serving old and new apps from the same data, then retiring the old version.
- [[backend/03-api-engineering/04-pagination-1/index|04 — Pagination 1: Page Numbers, and How They Go Wrong]]: sending a long list a page at a time, and why page numbers repeat and skip items.
- [[backend/03-api-engineering/05-pagination-2/index|05 — Pagination 2: Cursors That Hold Their Place]]: pages that stay correct while the list changes and stay fast at any depth.
- [[backend/03-api-engineering/06-rate-limiting-1/index|06 — Rate Limiting 1: Counting Requests, and Who They're From]]: stopping one user from overwhelming your server.
- [[backend/03-api-engineering/07-rate-limiting-2/index|07 — Rate Limiting 2: Building a Token Bucket That Holds Across Servers]]: building the limiter, and the two mistakes that only show up with several servers.
- [[backend/03-api-engineering/08-idempotency-and-retries-1/index|08 — Idempotency and Retries 1: When You Can't Tell If It Happened]]: making sure a request sent twice (say, after a bad connection) doesn't charge someone twice.
- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|09 — Idempotency and Retries 2: Keys on the Server, Jitter on the Client]]: building idempotency keys and a client that retries safely.

### 04. Structuring a Backend (the heart of the course)

- [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|Layers: Controllers, Services, Repositories]]: splitting code into three jobs: receiving requests, applying business rules, and talking to the database.
- [[backend/04-structuring-a-backend/02-organising-by-layer-vs-by-feature/index|By Layer vs by Feature]]: two ways of arranging folders, and which keeps changes easier.
- [[backend/04-structuring-a-backend/03-dependency-injection-and-wiring/index|Dependency Injection and Wiring]]: handing each piece of code the tools it needs instead of letting it create them, which makes testing much easier.
- [[backend/04-structuring-a-backend/04-hexagonal-and-clean-architecture/index|Hexagonal and Clean Architecture]]: keeping your business rules separate from databases and frameworks, and what that costs.
- [[backend/04-structuring-a-backend/05-modular-monolith-to-services/index|Modular Monolith to Services]]: when, and whether, to split one app into several.

### 05. Database Internals

- [[backend/05-database-internals/01-indexes-1/index|01 — Indexes 1: Finding One Order Without Reading Them All]]: How an index lets the database read 7 pages instead of all 1,149, and the B-tree inside it.
- [[backend/05-database-internals/02-indexes-2/index|02 — Indexes 2: Choosing Indexes for the Queries You Actually Run]]: Indexes that match a query's filter and sort, when an index can't be used, and what each index costs writes.
- [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|03 — B-Trees and LSM Trees 1: How a B-Tree Takes Writes]]: Changing pages in place, page splits, and why random ids make writes and indexes worse.
- [[backend/05-database-internals/04-btrees-and-lsm-trees-2/index|04 — B-Trees and LSM Trees 2: Writing Everything Down, Tidying Up Later]]: A small LSM tree built by hand, and choosing between the two designs.
- [[backend/05-database-internals/05-query-plans-1/index|05 — Query Plans 1: Reading EXPLAIN, Step by Step]]: The database's recipe for a query, read from the bottom up, and where its costs come from.
- [[backend/05-database-internals/06-query-plans-2/index|06 — Query Plans 2: EXPLAIN ANALYZE and a Plan That Went Wrong]]: Guesses against what really happened, and a plan ruined by out-of-date statistics.
- [[backend/05-database-internals/07-transactions-1/index|07 — Transactions 1: All or Nothing]]: Keeping an order's writes together, and the connection-pool mistake that quietly breaks transactions.
- [[backend/05-database-internals/08-transactions-2/index|08 — Transactions 2: Two Requests, One Row]]: Two customers buying the last plate, and three ways to stop both getting it.
- [[backend/05-database-internals/09-isolation-levels-1/index|09 — Isolation Levels 1: What Each Transaction Is Allowed to See]]: Read Committed against Repeatable Read on an end-of-day report.
- [[backend/05-database-internals/10-isolation-levels-2/index|10 — Isolation Levels 2: Write Skew, Serializable and Retrying]]: Two cooks going home at once, Serializable refusing one, and the retry loop it needs.
- [[backend/05-database-internals/11-orms-and-n-plus-1/index|11 — ORMs and N+1: Counting the Queries You Really Send]]: One page sending 501 queries, and cutting it to 2 or 1.
- [[backend/05-database-internals/12-the-connection-pool/index|12 — The Connection Pool: Sizing It, Waiting for It, Leaking It]]: Requests waiting for a connection, a leak that empties the pool, and choosing its size.
- [[backend/05-database-internals/13-migrations-on-a-live-table/index|13 — Migrations on a Live Table: Changing the Schema While Orders Keep Coming]]: The lock queue, lock timeouts, building indexes concurrently, and expand, migrate, contract.

### 06. Data Modelling

- [[backend/06-data-modelling/01-normalisation-1/index|01 — Normalisation 1: One Fact, One Place]]: Three ways a wide table goes wrong, and splitting it so each fact is stored once.
- [[backend/06-data-modelling/02-normalisation-2/index|02 — Normalisation 2: Splitting Tables by What Depends on What]]: Testing what decides what, the first three normal forms, and the price paid against the menu price.
- [[backend/06-data-modelling/03-denormalisation-1/index|03 — Denormalisation 1: Copying a Fact on Purpose]]: Storing a count to save a busy page, finding drift, and keeping the copy right with a trigger.
- [[backend/06-data-modelling/04-denormalisation-2/index|04 — Denormalisation 2: A Report Worked Out Once, Read Many Times]]: Materialized views, how stale they get, and refreshing without locking readers out.
- [[backend/06-data-modelling/05-partitioning-1/index|05 — Partitioning 1: One Table a Month]]: Splitting orders by month so a query about March reads only March.
- [[backend/06-data-modelling/06-partitioning-2/index|06 — Partitioning 2: Dropping a Month, and the Rules That Come With It]]: Removing old data by dropping a partition, and the rules about keys and missing months.
- [[backend/06-data-modelling/07-read-replicas-1/index|07 — Read Replicas 1: A Second Database That Copies the First]]: A streaming replica, replication lag, and not seeing the order you just placed.
- [[backend/06-data-modelling/08-read-replicas-2/index|08 — Read Replicas 2: Routing Reads, and When the Primary Dies]]: Sending each read to the right server, and what failover loses.
- [[backend/06-data-modelling/09-sharding-1/index|09 — Sharding 1: Customers Split Across Four Databases]]: Spreading customers over several databases by a hash, and the queries that must ask them all.
- [[backend/06-data-modelling/10-sharding-2/index|10 — Sharding 2: Adding a Shard Without Moving Everyone]]: Buckets so a new shard moves only the customers it has to, and ids that never clash.

### 07. Auth

- [[backend/07-auth/01-authentication-flows|Authentication Flows]]: checking who someone is: passwords, sessions and tokens.
- [[backend/07-auth/02-authorization|Authorization]]: checking what someone is allowed to do.
- [[backend/07-auth/03-oauth-provider-integrations|OAuth Provider Integrations]]: "Sign in with Google" and similar.

### 08. Things Every Feature Needs

- [[backend/08-cross-cutting/01-validation-and-dtos|Validation and DTOs]]: checking incoming data before using it.
- [[backend/08-cross-cutting/02-configuration-and-secrets|Configuration and Secrets]]: settings and passwords that shouldn't be written into the code.
- [[backend/08-cross-cutting/03-error-handling|Error Handling]]: failing clearly and safely, without leaking internal details.
- [[backend/08-cross-cutting/04-security-headers-and-cors|Security Headers and CORS]]: browser rules that protect users, and how to allow other websites to call your API.
- [[backend/08-cross-cutting/05-file-uploads|File Uploads]]: accepting files from users safely.

Monitoring is taught in [[architecture/02-building-blocks/index|Architecture: building blocks]] and [[devops/07-observability/index|DevOps: observability]]; caching and background jobs have their own sections, 09 and 10, below.

### 09. Caching

- [[backend/09-caching/01-redis-1/index|01 — Redis 1: A Store Kept in Memory]]: Keys, counters and hashes in Redis, expiry, and what happens when memory is full.
- [[backend/09-caching/02-cache-aside-1/index|02 — Cache-Aside 1: Look in the Cache, Then the Database]]: Putting Redis in front of a slow query, and what the copy costs in staleness.
- [[backend/09-caching/03-cache-aside-2/index|03 — Cache-Aside 2: Stampedes, Missing Keys and Expiring Together]]: Three ways plain cache-aside fails, and a fix for each.
- [[backend/09-caching/04-write-through-and-write-behind/index|04 — Write-Through and Write-Behind: What a Write Does to the Cache]]: Deleting or updating the copy on write, and batching writes in Redis.
- [[backend/09-caching/05-invalidation-1/index|05 — Invalidation 1: The Race That Leaves a Stale Copy]]: How deleting on write can still leave the old value, and three fixes.
- [[backend/09-caching/06-invalidation-2/index|06 — Invalidation 2: One Change, Many Cached Pages]]: Clearing every key a change affects, with tags, versions or a search.
- [[backend/09-caching/07-distributed-caching-1/index|07 — Distributed Caching 1: Three Servers, Three Memories]]: Local caches on several servers, a shared Redis, and keeping both in step.
- [[backend/09-caching/08-distributed-caching-2/index|08 — Distributed Caching 2: Keys Spread Over Several Cache Nodes]]: Choosing a node for each key so a lost or added node misses as little as possible.

### 10. Messaging and Async

- [[backend/10-messaging-and-async/01-queues-and-workers-1/index|01 — Queues and Workers 1: A Job Table and Workers That Share It]]: Moving slow work out of the request into jobs, and several workers sharing them without doing any twice.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|02 — Queues and Workers 2: Crashes, Retries and Shutting Down]]: Leases for crashed workers, retries that wait longer each time, and stopping cleanly.
- [[backend/10-messaging-and-async/03-rabbitmq-1/index|03 — RabbitMQ 1: Exchanges, Queues and Acknowledgements]]: How a broker routes messages to queues, and why the ack comes after the work.
- [[backend/10-messaging-and-async/04-rabbitmq-2/index|04 — RabbitMQ 2: Surviving a Restart, Confirms and Topics]]: Keeping messages through a restart, knowing a publish arrived, and routing by topic.
- [[backend/10-messaging-and-async/05-kafka-1/index|05 — Kafka 1: A Log Split Into Partitions]]: A topic as a log in partitions, and keys that keep one customer's events in order.
- [[backend/10-messaging-and-async/06-kafka-2/index|06 — Kafka 2: Consumer Groups, Commits and Replay]]: Sharing partitions in a group, what committing before or after costs, and replaying old events.
- [[backend/10-messaging-and-async/07-azure-service-bus/index|07 — Azure Service Bus: A Managed Broker With Sessions and Schedules]]: Azure's managed broker: locks, sessions, filtered subscriptions and duplicate detection.
- [[backend/10-messaging-and-async/08-dead-letter-queues-1/index|08 — Dead-Letter Queues 1: Poison Messages in RabbitMQ]]: Stopping one bad message from blocking a queue, and keeping it with its reason.
- [[backend/10-messaging-and-async/09-dead-letter-queues-2/index|09 — Dead-Letter Queues 2: Dead-Letter Topics, Inspecting and Redriving]]: Dead letters in Kafka, finding the cause, and sending them back after the fix.

### 15. Testing and Hardening

- [[backend/15-testing-and-hardening/01-backend-best-practices/index|Backend Best Practices]]: habits that keep a backend healthy.
- [[backend/15-testing-and-hardening/02-testing-a-backend|Testing a Backend]]: checking your backend works, automatically.
- [[backend/15-testing-and-hardening/03-load-and-performance-testing|Load and Performance Testing]]: finding out how your backend copes with many users before real users find out.

### Coming next

The rest of the roadmap, in order. Each will get its own section here as it's written:

- **11. System Design**: horizontal scaling, load balancing, service discovery, CQRS, event-driven architecture.
- **12. Microservices**: service boundaries, sagas, the outbox, distributed transactions, API gateways.
- **13. Cloud and Infrastructure**: Docker, Kubernetes, Terraform, CI/CD and a cloud provider, from the backend's side.
- **14. Production Engineering**: observability, distributed tracing, chaos testing, SLOs and SLIs, profiling.
- **16. Build Real Systems**: a URL shortener, payment processing, a notification platform, a distributed job scheduler and a real-time messaging system.

## Frameworks: the whole course, in one framework

Every framework is its own subject, and each one teaches this whole course its own way, from a first server to production. They aren't in a reading order; pick the one you use. **Read note 4 (Runtime and Concurrency Models) first:** frameworks look like twenty different things to learn, but they're really three ways of handling many users, with different names. The [[backend/frameworks/index|frameworks index]] helps you choose.

- JavaScript and TypeScript: [[backend/frameworks/node/index|Node.js]], [[backend/frameworks/express/index|Express]], [[backend/frameworks/nestjs/index|NestJS]].
- Python: [[backend/frameworks/fastapi/index|FastAPI]], [[backend/frameworks/django/index|Django]], [[backend/frameworks/flask/index|Flask]].
- Java: [[backend/frameworks/spring-boot/index|Spring Boot]].
- C#: [[backend/frameworks/aspnet-core/index|ASP.NET Core]].
- Go: [[backend/frameworks/net-http/index|net/http]], [[backend/frameworks/chi/index|Chi]], [[backend/frameworks/gin/index|Gin]].
- Rust: [[backend/frameworks/axum/index|Axum]], [[backend/frameworks/actix-web/index|Actix Web]].
- C++: [[backend/frameworks/drogon/index|Drogon]], [[backend/frameworks/crow/index|Crow]], [[backend/frameworks/boost-beast/index|Boost.Beast]].
- C: [[backend/frameworks/c-sockets/index|Sockets and epoll]] (no framework), [[backend/frameworks/libmicrohttpd/index|libmicrohttpd]], [[backend/frameworks/kore/index|Kore]], [[backend/frameworks/civetweb/index|civetweb]], [[backend/frameworks/ulfius/index|Ulfius]].
- [[backend/frameworks/cross-language-recipes|Cross-Language Recipes]]: rate limiting, login tokens, CORS, shutting down cleanly and logging, in six languages side by side.

## Practice

- [[backend/projects|Projects]]: hands-on tasks, from easy (🟢) to hard (🔴), each with a clear "done when".
- [[backend/interview/index|Backend interview prep]]: built from a real interview. [[backend/interview/01-production-debugging|Production Debugging]] covers finding why a live system is slow or failing, and [[backend/interview/02-node-runtime-and-api|Node Runtime and API]] covers Node-specific questions.

## Key ideas to remember

1. **Never trust the client.** Anything from the user's device can be faked, so check everything that matters on the server. → [[backend/01-foundations/01-what-a-backend-is|What a Backend Is]]
2. **Keep receiving requests, business rules and database code apart.** When they're mixed, every change touches everything. → [[backend/04-structuring-a-backend/01-layers-controllers-services-repositories/index|Layers]]
3. **Frameworks differ mainly in how they handle many users at once.** Understand the three models and every framework becomes easier. → [[backend/01-foundations/04-runtime-and-concurrency-models/index|Runtime and Concurrency Models]]
4. **Assume every request might arrive twice,** and make sure that's harmless. → [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]

## Related

- [[frontend/index|Frontend]]: the other half of the app.
- [[databases/index|Databases]]: where the backend's data lives.
- [[architecture/index|Architecture]]: the same questions at the scale of whole systems.
- [[devops/index|DevOps]]: getting a backend onto servers and keeping it running.
- [[concepts/index|Concepts]]: ideas that apply to all code, like clean code and design patterns.

---

## About this course

- **How it's organised:** the sections follow the backend roadmap (networking, API engineering, database internals, data modelling, caching, messaging, system design, microservices, cloud, production engineering, testing, real systems), and every one is true in any language. How one framework does something goes in `frameworks/<language>/`. Ideas that apply beyond backends go in [[concepts/index|Concepts]], and notes from real projects go in Projects.
- **History:** restructured in August 2026. Before that, the ideas lived in a separate `concepts/01-backend/` folder and this one held only framework notes.
