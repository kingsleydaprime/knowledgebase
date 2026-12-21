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

**Before you start:** you should be able to write basic code ([[programming-fundamentals/index|Programming Fundamentals]]). Knowing a little about [[networking/index|how the internet works]] and [[databases/03-your-first-sql-1|basic SQL]] helps.

### 01. Foundations

- [[backend/00-introduction|00 — Introduction to Backend]]: what the core backend subject is for and its route through sections 01 to 16, before lesson 01.
- [[backend/01-foundations/01-what-a-backend-is/index|01 — What a Backend Is]]: The backend's four jobs, and the one rule behind them: never trust the client.
- [[backend/01-foundations/02-http-servers/index|02 — HTTP Servers]]: A server, a router and middleware written by hand.
- [[backend/01-foundations/03-the-request-lifecycle-1/index|03 — The Request Lifecycle 1: Nine Stages and the Onion]]: Every stage a request passes, and middleware that runs on the way in and out.
- [[backend/01-foundations/04-the-request-lifecycle-2/index|04 — The Request Lifecycle 2: An Honest Boundary]]: Parsing input, ownership in the query, response shapes and one error table.
- [[backend/01-foundations/05-the-request-lifecycle-3/index|05 — The Request Lifecycle 3: Order Matters]]: What breaks when the stages are in the wrong order, and finding a bug's stage.
- [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|06 — Runtime and Concurrency Models 1: Three Ways to Serve Many]]: Threads, the event loop and green threads, and Little's law. Read it before choosing a framework.
- [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|07 — Runtime and Concurrency Models 2: The Event Loop, Measured]]: One slow request stalling all the others, and how to spot it.
- [[backend/01-foundations/08-runtime-and-concurrency-models-3/index|08 — Runtime and Concurrency Models 3: Node's Hidden Queues]]: libuv's thread pool and microtasks.
- [[backend/01-foundations/09-runtime-and-concurrency-models-4/index|09 — Runtime and Concurrency Models 4: The Limits Really in Charge]]: Fan-out limits, the connection pool, and how the model shapes frameworks.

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

The shape of a backend's code, from one request's layers to one program or many. See the [[backend/04-structuring-a-backend/index|section index]].

- [[backend/04-structuring-a-backend/01-layers-1/index|01 — Layers 1: Controllers, Services and Repositories]]: Three jobs, what each may know, and a service that speaks the business's words, not HTTP's.
- [[backend/04-structuring-a-backend/02-layers-2/index|02 — Layers 2: The Controller, a Second Way In, and Where Layers Go Wrong]]: One error, two answers, and the anaemic service, the swappable-database myth and the leaky ORM.
- [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|03 — Organising by Layer vs by Feature 1: One Change, Counted]]: Five folders against one, the composition root, and keeping `shared/` honest.
- [[backend/04-structuring-a-backend/04-organising-by-layer-vs-by-feature-2/index|04 — Organising by Layer vs by Feature 2: Express and React]]: Feature folders, the slot pattern, and ESLint as the guard.
- [[backend/04-structuring-a-backend/05-organising-by-layer-vs-by-feature-3/index|05 — Organising by Layer vs by Feature 3: NestJS and Django]]: Frameworks that come with feature folders, and the gap each leaves.
- [[backend/04-structuring-a-backend/06-organising-by-layer-vs-by-feature-4/index|06 — Organising by Layer vs by Feature 4: Flask, the Compiled Languages, and Eleven Stacks]]: Blueprints, the compiler as guard, and the common mistakes.
- [[backend/04-structuring-a-backend/07-dependency-injection-1/index|07 — Dependency Injection 1: Be Handed Your Tools]]: Constructor injection, one composition root, and tests with fakes.
- [[backend/04-structuring-a-backend/08-dependency-injection-2/index|08 — Dependency Injection 2: The Scope Bug and Other Ways It Goes Wrong]]: Per-request data on a shared object, two fixes, and cycles.
- [[backend/04-structuring-a-backend/09-hexagonal-and-clean-architecture-1/index|09 — Hexagonal and Clean Architecture 1: Turning the Arrow Round]]: Ports owned by the domain, and business rules as pure functions.
- [[backend/04-structuring-a-backend/10-hexagonal-and-clean-architecture-2/index|10 — Hexagonal and Clean Architecture 2: A Checkout With Ports, and What It Costs]]: Ports and adapters built, the dependency rule checked, and when it isn't worth it.
- [[backend/04-structuring-a-backend/11-modular-monolith-to-services-1/index|11 — Modular Monolith to Services 1: Find the Walls First]]: What microservices cost, the modular monolith's rules, and the strangler fig.
- [[backend/04-structuring-a-backend/12-modular-monolith-to-services-2/index|12 — Modular Monolith to Services 2: What the Network Changes]]: Slow calls multiplying, and a broker that delivers every event twice.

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

- [[backend/07-auth/01-authentication-1/index|01 — Authentication 1: Storing Passwords]]: Salted, slow hashes, and a login that gives nothing away.
- [[backend/07-auth/02-authentication-2/index|02 — Authentication 2: Sessions and Cookies]]: Random ids stored as hashes, timeouts, and the cookie's flags.
- [[backend/07-auth/03-authentication-3/index|03 — Authentication 3: Signed Tokens]]: Building a JWT, pinning its algorithm, and refresh tokens that rotate.
- [[backend/07-auth/04-authentication-4/index|04 — Authentication 4: API Keys for Machine Callers]]: Keys shown once, scopes, rotation and revocation.
- [[backend/07-auth/05-authorization-1/index|05 — Authorization 1: Roles and Ownership]]: Roles, the ownership check, and 401, 403 or 404.
- [[backend/07-auth/06-authorization-2/index|06 — Authorization 2: Policies in One Place]]: Rules on time and amount, one guard, deny by default, a permission table.
- [[backend/07-auth/07-oauth-1/index|07 — OAuth 1: Signing In With a Provider]]: The authorization code flow with state, PKCE and ID token checks.
- [[backend/07-auth/08-oauth-2/index|08 — OAuth 2: Real Providers]]: Where X, TikTok and Facebook differ, and what to ask before coding.
- [[backend/07-auth/09-oauth-3/index|09 — OAuth 3: Account Linking]]: One account for several sign-ins, without a takeover.

### 08. Things Every Feature Needs

- [[backend/08-cross-cutting/01-validation-and-dtos-1/index|01 — Validation and DTOs 1: Parse, Don't Validate]]: Turning a request body into a typed value, every error at once.
- [[backend/08-cross-cutting/02-validation-and-dtos-2/index|02 — Validation and DTOs 2: DTOs, Mass Assignment and Leaks]]: Separate shapes for what comes in, what's stored and what goes out.
- [[backend/08-cross-cutting/03-configuration-and-secrets/index|03 — Configuration and Secrets: Settings Read Once, Keys Never Shown]]: Settings checked at startup, secrets kept out of code and logs.
- [[backend/08-cross-cutting/04-error-handling/index|04 — Error Handling: One Way Out for Every Failure]]: One handler, stable codes, deadlines on dependencies, trace ids.
- [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|05 — Security Headers and CORS 1: Headers and a Content Security Policy]]: The headers that switch off browser attacks.
- [[backend/08-cross-cutting/06-security-headers-and-cors-2/index|06 — Security Headers and CORS 2: CORS and CSRF]]: What CORS protects, and stopping forged requests.
- [[backend/08-cross-cutting/07-file-uploads-1/index|07 — File Uploads 1: What the File Really Is]]: Checking a file by its bytes and its real size.
- [[backend/08-cross-cutting/08-file-uploads-2/index|08 — File Uploads 2: Signed URLs, Checking After, Serving Safely]]: Uploads straight to storage, and serving files safely.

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

### 11. System Design

- [[backend/11-system-design/01-horizontal-scaling-1/index|01 — Horizontal Scaling 1: One Process's Limit, Then Three]]: Running several copies of a server and what they buy.
- [[backend/11-system-design/02-horizontal-scaling-2/index|02 — Horizontal Scaling 2: State That Stops You Scaling]]: Keeping no state in the server, so any copy can answer.
- [[backend/11-system-design/03-load-balancing-1/index|03 — Load Balancing 1: Round Robin and Least Connections]]: A load balancer, and choosing a backend so one slow copy doesn't slow everyone.
- [[backend/11-system-design/04-load-balancing-2/index|04 — Load Balancing 2: Health Checks and Draining]]: Noticing dead backends, and stopping one without failing requests.
- [[backend/11-system-design/05-service-discovery/index|05 — Service Discovery: Servers That Come and Go]]: Instances listing themselves, and the balancer following the list.
- [[backend/11-system-design/06-cqrs-1/index|06 — CQRS 1: A Table Shaped for One Screen]]: A read table kept in step with the writes in the same transaction.
- [[backend/11-system-design/07-cqrs-2/index|07 — CQRS 2: Read Models Built Later From Events]]: Read models updated from events afterwards, and the lag that brings.
- [[backend/11-system-design/08-event-driven-architecture-1/index|08 — Event-Driven Architecture 1: Announcing Instead of Calling]]: Services reacting to events instead of being called.
- [[backend/11-system-design/09-event-driven-architecture-2/index|09 — Event-Driven Architecture 2: Duplicates, Order and Changing Events]]: Duplicate, late and old-shaped events, and the defence for each.

### 12. Microservices

- [[backend/12-microservices/01-service-boundaries-1/index|01 — Service Boundaries 1: Each Service Owns Its Data]]: Each service owning its data, and asking another service against keeping a copy.
- [[backend/12-microservices/02-service-boundaries-2/index|02 — Service Boundaries 2: What Every Call Costs]]: What each call between services costs, and when not to split.
- [[backend/12-microservices/03-the-outbox-1/index|03 — The Outbox 1: Saving and Publishing as One Step]]: Saving a change and its event as one step.
- [[backend/12-microservices/04-the-outbox-2/index|04 — The Outbox 2: A Relay You Can Run in Production]]: Running the relay as several copies, in order, quickly, without the outbox growing.
- [[backend/12-microservices/05-distributed-transactions/index|05 — Distributed Transactions: Two-Phase Commit and Why It's Avoided]]: Two-phase commit across two databases, and why it's avoided.
- [[backend/12-microservices/06-sagas-1/index|06 — Sagas 1: Steps and Compensations]]: A change across services as steps, each with a compensation.
- [[backend/12-microservices/07-sagas-2/index|07 — Sagas 2: Surviving a Crash Halfway]]: Saving a saga's progress, resuming it, and steps safe to run twice.
- [[backend/12-microservices/08-api-gateways/index|08 — API Gateways: One Front Door]]: One front door for login, rate limits, routing and whole-screen calls.
- [[backend/12-microservices/09-backends-for-frontends/index|09 — Backends for Frontends: One Backend per Client]]: A small server per client that builds its screens from the services and sends only what they show.

### 13. Cloud and Infrastructure

- [[backend/13-cloud-and-infrastructure/01-containers-1/index|01 — Containers 1: An Image for Mama Put]]: Packing the API into a small, clean image.
- [[backend/13-cloud-and-infrastructure/02-containers-2/index|02 — Containers 2: Running It Like Production]]: Settings from the environment, a non-root user, and a clean stop.
- [[backend/13-cloud-and-infrastructure/03-kubernetes-1/index|03 — Kubernetes 1: Pods, Deployments and Services]]: Pods, Deployments and Services.
- [[backend/13-cloud-and-infrastructure/04-kubernetes-2/index|04 — Kubernetes 2: Probes, Rolling Updates and Limits]]: Probes, rolling updates that drop nothing, and resource limits.
- [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|05 — Infrastructure as Code: Servers Described in Files]]: Infrastructure described in files, planned before it changes.
- [[backend/13-cloud-and-infrastructure/06-ci-cd-1/index|06 — CI/CD 1: A Pipeline That Checks Every Change]]: A pipeline that checks every change and builds the image.
- [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index|07 — CI/CD 2: Changing the Database Without Downtime]]: Changing the schema while two releases run at once.
- [[backend/13-cloud-and-infrastructure/08-a-cloud-provider/index|08 — A Cloud Provider: Mama Put on AWS]]: Mama Put on AWS's managed services, and what they cost.
- [[backend/13-cloud-and-infrastructure/09-service-mesh-1/index|09 — Service Mesh 1: What a Sidecar Takes Off Your Code]]: A sidecar built by hand that retries, times out and labels calls, with the app's code unchanged.
- [[backend/13-cloud-and-infrastructure/10-service-mesh-2/index|10 — Service Mesh 2: Linkerd on the Cluster]]: Linkerd on kind: mTLS, retries by annotation and a 90/10 canary split.

### 14. Production Engineering

- [[backend/14-production-engineering/01-observability-1/index|01 — Observability 1: Logs You Can Search]]: Structured logs with a request id on every line.
- [[backend/14-production-engineering/02-observability-2/index|02 — Observability 2: Metrics and Percentiles]]: Counters, histograms, and why percentiles beat the mean.
- [[backend/14-production-engineering/03-distributed-tracing/index|03 — Distributed Tracing: One Request Across Every Service]]: Following one request through every service.
- [[backend/14-production-engineering/04-slos-and-slis/index|04 — SLOs and SLIs: How Reliable Is Reliable Enough]]: Objectives, error budgets and burn-rate alerts.
- [[backend/14-production-engineering/05-chaos-testing/index|05 — Chaos Testing: Breaking Things on Purpose]]: Breaking a dependency on purpose to test timeouts, retries and breakers.
- [[backend/14-production-engineering/06-profiling/index|06 — Profiling: Where the Time and Memory Go]]: CPU profiles, event loop delay and memory leaks.

### 15. Testing and Hardening

- [[backend/15-testing-and-hardening/01-backend-best-practices/index|01 — Backend Best Practices — Errors, Validation, Logging, Rate Limits, Idempotency]]: Errors, validation, logging, rate limits and idempotency in one endpoint.
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|02 — Testing a Backend 1: The Real Database, Not a Fake]]: Testing against the real database, and keeping tests apart.
- [[backend/15-testing-and-hardening/03-load-and-performance-testing/index|03 — Load Testing 1: Smoke, Average Load and How to Measure]]: Smoke and average-load tests, percentiles, and open against closed load.
- [[backend/15-testing-and-hardening/04-testing-a-backend-2/index|04 — Testing a Backend 2: Time, Auth and Flaky Tests]]: Time, auth and flaky tests.
- [[backend/15-testing-and-hardening/05-load-testing-2/index|05 — Load Testing 2: Stress, Spikes and the Breakpoint]]: Stress, spike and breakpoint tests, and shedding load.
- [[backend/15-testing-and-hardening/06-load-testing-3/index|06 — Load Testing 3: Soaks, Token Pools and WebSockets]]: Soaks, token pools and WebSockets.
- [[backend/15-testing-and-hardening/07-breaking-it-accounts-1/index|07 — Breaking It: Accounts 1, Signups, Guesses and Reset Links]]: Duplicate signups, password guessing and reset links.
- [[backend/15-testing-and-hardening/08-breaking-it-accounts-2/index|08 — Breaking It: Accounts 2, Sessions That Should End]]: Sessions that must end: logout, password change, deletion.
- [[backend/15-testing-and-hardening/09-breaking-it-input/index|09 — Breaking It: Input, Forms, Files and Links]]: Forms, files, links and empty lists.
- [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|10 — Breaking It: Money and Flaky Networks]]: Double taps, refreshes, dropped and slow connections around payments.
- [[backend/15-testing-and-hardening/11-breaking-it-operations/index|11 — Breaking It: Operations, Emails, Errors, Private Data and Backups]]: Emails, error pages, private fields and backups.

### 16. Build Real Systems

- [[backend/16-build-real-systems/01-a-url-shortener/index|01 — A URL Shortener: Short Links for the Menu]]: Codes that can't collide, cached redirects, batched click counts.
- [[backend/16-build-real-systems/02-payment-processing/index|02 — Payment Processing: A Ledger That Always Balances]]: A payment state machine, webhooks applied once, a ledger that balances, reconciling.
- [[backend/16-build-real-systems/03-a-notification-platform/index|03 — A Notification Platform: The Right Message, Once, at the Right Time]]: Preferences, quiet hours, deduplication, caps and provider failover.
- [[backend/16-build-real-systems/04-a-distributed-job-scheduler/index|04 — A Distributed Job Scheduler: Once per Slot, However Many Copies]]: One run per slot across copies, catching up after an outage, leases against overlap.
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|05 — A Real-Time Messaging System: Live Order Chat Across Servers]]: Chat across two servers, one order for every phone, resends stored once, catching up.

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

1. **Never trust the client.** Anything from the user's device can be faked, so check everything that matters on the server. → [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]]
2. **Keep receiving requests, business rules and database code apart.** When they're mixed, every change touches everything. → [[backend/04-structuring-a-backend/01-layers-1/index|Layers]]
3. **Frameworks differ mainly in how they handle many users at once.** Understand the three models and every framework becomes easier. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime and Concurrency Models]]
4. **Assume every request might arrive twice,** and make sure that's harmless. → [[backend/03-api-engineering/08-idempotency-and-retries-1/index|Idempotency and Retries]]

## Related

- [[frontend/index|Frontend]]: the other half of the app.
- [[databases/index|Databases]]: where the backend's data lives.
- [[architecture/index|Architecture]]: the same questions at the scale of whole systems.
- [[devops/index|DevOps]]: getting a backend onto servers and keeping it running.
- [[concepts/index|Concepts]]: ideas that apply to all code, like clean code and design patterns.

---

## About this subject

- **Level:** beginner to advanced. Foundations, networking, API engineering and structuring start at beginner; networking and auth reach advanced; the rest is intermediate.
- **How it's organised:** the sections follow the backend roadmap (networking, API engineering, database internals, data modelling, caching, messaging, system design, microservices, cloud, production engineering, testing, real systems), and every one is true in any language. How one framework does something is in the framework subjects; ideas that apply beyond backends are in [[concepts/index|Concepts]].
- **Checked:** the labs in networking, API engineering, database internals, data modelling and caching have been run; most others are written first and run later, and each lesson says so until its lab has been run.
