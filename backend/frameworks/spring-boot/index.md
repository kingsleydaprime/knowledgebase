# Spring Boot (Java Backend)

## What Spring Boot is

**Spring Boot is the framework most Java companies use to build web servers and APIs.** It gives you a lot ready-made: routing, database access, security and configuration.

**Doing backend work in Java? Start here.** This material is distilled from a real Spring Boot payment sandbox, not from documentation.

**Concurrency model: thread-per-request.** Spring MVC on a servlet container gives every request its own OS thread — simple to reason about, expensive at scale. From Java 21, **virtual threads** turn it into green threads *without a code change*, which is the biggest thing to happen to Java backends in a decade. Spring **WebFlux** is the event-loop/reactive alternative, and Loom has largely removed the reason to reach for it: you can now get the scalability without the reactive programming model. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime & concurrency models]]

## What you'll be able to do

By the end of this subject you will be able to:

- build Mama Put's food-ordering backend in Spring Boot, from a first server to deployment;
- design its REST API, and add GraphQL, an MCP server, payments, webhooks, background jobs and caching;
- run a second notification service reached over gRPC and events;
- test it, watch it with logs and metrics, put it in Docker and deploy it.

## Lessons

This subject builds **one production backend** from the first lesson to the last, the Spring Boot way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

### Getting set up
- [[backend/frameworks/spring-boot/01-getting-set-up/000-introduction|000 — Introduction to Spring Boot]]: what Spring Boot is, what this subject builds, and what to have ready before installing anything.
- [[backend/frameworks/spring-boot/01-getting-set-up/001-installing-and-setting-up-spring-boot|001 — Installing and Setting Up Spring Boot]]: the language toolchain, an editor and curl, the `mama-put` project with Spring Boot, and Docker with the PostgreSQL image, each with a check that it works.

### Part 1: the core backend
- [[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|002 — Spring Boot & Scheduling]]
- [[backend/frameworks/spring-boot/02-the-core-backend/003-web-frameworks|003 — Web Frameworks]]
- [[backend/frameworks/spring-boot/02-the-core-backend/004-routing|004 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and grouping routes.
- [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|005 — Middleware]]: the chain, passing a request on, why order is behaviour, and the 404 and error handlers.
- [[backend/frameworks/spring-boot/02-the-core-backend/006-structuring-a-spring-boot-app|006 — Structuring a Spring Boot App]]: feature folders, routes, services and repositories, and the app versus the server.
- [[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]]: building parts from their dependencies, a composition root, and a first test with a fake.
- [[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type.
- [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422).
- [[backend/frameworks/spring-boot/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses.
- [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success.
- [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|012 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner.
- [[backend/frameworks/spring-boot/02-the-core-backend/013-data-with-postgres-2|013 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection.
- [[backend/frameworks/spring-boot/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one profile name in the environment.
- [[backend/frameworks/spring-boot/02-the-core-backend/015-do-you-need-an-orm|015 — Do You Need an ORM?]]: Spring JDBC, Spring Data JPA, jOOQ or MyBatis — the spectrum, the Spring lazy-loading twists, and the hybrid pattern production actually runs.

**Optional detour: ORMs (015a–015d)** — after 015, in any order; the main track continues at 016 with Spring JDBC.
- [[backend/frameworks/spring-boot/02-the-core-backend/015a-spring-data-jpa-1-the-menu-repository|015a — Optional: Spring Data JPA 1: The Menu Repository]]: hand-written entities checked against V001 by `validate`, a repository bean Spring Data builds, and the same MenuRepository made by JPA.
- [[backend/frameworks/spring-boot/02-the-core-backend/015b-spring-data-jpa-2-orders-relations-and-raw-sql|015b — Optional: Spring Data JPA 2: Orders, Relations and Raw SQL]]: the last plate via one native guarded statement, relation loads counted 51/2/1 (modelled), and Flyway staying schema owner.
- [[backend/frameworks/spring-boot/02-the-core-backend/015c-jooq-1-the-menu-repository|015c — Optional: jOOQ 1: The Menu Repository]]: classes generated from the Flyway-migrated schema, and the same MenuRepository in compiler-checked DSL.
- [[backend/frameworks/spring-boot/02-the-core-backend/015d-jooq-2-orders-joins-and-raw-sql|015d — Optional: jOOQ 2: Orders, Joins and Raw SQL]]: the guarded update with RETURNING inside the Spring transaction, a typed join in one statement, and the parameterised plain-SQL door.
- [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|016 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot.
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|017 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order.

### Part 2: designing the API properly
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/018-listing-1|018 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/019-listing-2|019 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/020-indexes-and-query-plans-1|020 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/021-indexes-and-query-plans-2|021 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|022 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/023-versioning-2|023 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|024 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/025-api-docs-2|025 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types.
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/026-api-design-and-documentation|026 — API Design & Documentation]]

### Part 3: who can do what
- [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|027 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables.
- [[backend/frameworks/spring-boot/04-who-can-do-what/028-authentication-2|028 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service.
- [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|029 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login.
- [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|030 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes.
- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|031 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes.
- [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|032 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy.
- [[backend/frameworks/spring-boot/04-who-can-do-what/033-security-2|033 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits.
- [[backend/frameworks/spring-boot/04-who-can-do-what/034-idempotency-1|034 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once.
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|035 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction.
- [[backend/frameworks/spring-boot/04-who-can-do-what/036-testing-1|036 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port.
- [[backend/frameworks/spring-boot/04-who-can-do-what/037-testing-2|037 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions.

### Part 4: what real products need
- [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|038 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout.
- [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|039 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call.
- [[backend/frameworks/spring-boot/05-what-real-products-need/040-payments-and-webhooks-3|040 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests.
- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|041 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program.
- [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|042 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests.
- [[backend/frameworks/spring-boot/05-what-real-products-need/043-background-jobs-3|043 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days.
- [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|044 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice.
- [[backend/frameworks/spring-boot/05-what-real-products-need/045-payments-and-webhooks-5|045 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest.
- [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|046 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter.
- [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|047 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis.
- [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|048 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410.
- [[backend/frameworks/spring-boot/05-what-real-products-need/049-short-links-2|049 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second.
- [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|050 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes.
- [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|051 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream.
- [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|052 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats.
- [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|053 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing.

### Part 5: other ways to talk
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|054 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/055-graphql-2|055 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/056-grpc-1|056 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/057-grpc-2|057 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/058-mcp-server-1|058 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/059-mcp-server-2|059 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/060-mcp-in-production-1|060 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/061-mcp-in-production-2|061 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person.
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/062-mcp-in-production-3|062 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did.

### Part 6: more than one service
- [[backend/frameworks/spring-boot/07-more-than-one-service/063-splitting-out-a-microservice-1|063 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events.
- [[backend/frameworks/spring-boot/07-more-than-one-service/064-splitting-out-a-microservice-2|064 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once.
- [[backend/frameworks/spring-boot/07-more-than-one-service/065-splitting-out-a-microservice-3|065 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, one email for each event, and the notifications service itself.
- [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|066 — Splitting Out a Microservice 4: A Notification Platform]]: texts with versions, channels for each customer, quiet hours, limits for adverts, and delivery receipts with another channel if one fails.
- [[backend/frameworks/spring-boot/07-more-than-one-service/067-message-brokers-1|067 — Message Brokers 1: RabbitMQ and Safe Sending]]: one interface for the bus, exchanges and queues, publisher confirms, and queues that lose nothing.
- [[backend/frameworks/spring-boot/07-more-than-one-service/067a-message-brokers-2|067a — Message Brokers 2: Retries and Dead Letters]]: retries that wait longer each time, copies that are safe, dead letters to look at and send again, and the move from Redis and back.
- [[backend/frameworks/spring-boot/07-more-than-one-service/068-message-brokers-3|068 — Message Brokers 3: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/069-calling-services-safely-1|069 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/070-calling-services-safely-2|070 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/071-calling-services-safely-3|071 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/072-api-gateway|072 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/073-sagas-1|073 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/074-sagas-2|074 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/075-cqrs-1|075 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/spring-boot/07-more-than-one-service/076-cqrs-2|076 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

### Part 7: production
- [[backend/frameworks/spring-boot/08-production/077-observability-1|077 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/078-observability-2|078 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/079-observability-3|079 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/080-profiling|080 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/081-load-testing-1|081 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/082-load-testing-2|082 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/083-slos-and-chaos-1|083 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/084-slos-and-chaos-2|084 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/085-breaking-it-on-purpose-1|085 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/086-breaking-it-on-purpose-2|086 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/087-production-config-and-docker-1|087 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/088-production-config-and-docker-2|088 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/089-production-config-and-docker-3|089 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/090-scaling-out-1|090 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/091-scaling-out-2|091 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/092-read-replicas-and-partitioning-1|092 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/093-read-replicas-and-partitioning-2|093 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/094-ci-and-deployment-1|094 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/095-dns-and-tls|095 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/096-ci-and-deployment-2|096 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/097-ci-and-deployment-3|097 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/098-kubernetes-and-terraform-1|098 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/spring-boot/08-production/099-kubernetes-and-terraform-2|099 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## Java the language, Spring the framework

[[languages/01-java/index|Java]] keeps the JVM, concurrency, generics, collections, tooling and persistence: the things true of Java whether or not you ever serve an HTTP request. Spring Boot is a *web framework*, so it sits next to Express, Nest, Axum and Gin, where you can compare them. Spring's `@RestController` / `@Service` / `@Repository` and Nest's `@Controller` / `@Injectable` are the same idea with different spelling; see the translation table in [[backend/frameworks/index|Backend Frameworks]].

## What you still need from `languages/01-java/`

Spring Boot sits on top of Java, so the language material is a genuine prerequisite rather than a cross-reference:

- [[languages/01-java/03-tooling/02-dependency-injection|Dependency Injection]] — the container concept, pulled out from under the framework
- [[languages/01-java/02-jvm-and-concurrency/index|JVM & Concurrency]] — what thread-per-request and virtual threads actually mean
- [[languages/01-java/04-persistence/index|Persistence]] — JDBC and JPA, the layer under `@Repository`
- [[languages/01-java/03-tooling/01-build-tools|Build Tools]] — Maven/Gradle, and how Spring Boot's plugin packages a fat jar
- [[languages/01-java/03-tooling/04-testing|Testing]] — `@SpringBootTest`, `@WebMvcTest`, `@DataJpaTest` slices

## Related
- [[backend/frameworks/index|frameworks/]] — the same concepts across every stack
- [[backend/04-structuring-a-backend/index|Structuring a Backend]] — the layering Spring's annotations name
- [[languages/01-java/index|Java course]] — the language underneath
- [[languages/01-java/interview/03-spring-persistence-and-systems|Spring interview prep]]
- direct-debit-sandbox — the project this material came from

## About this subject

- **Sources:** a real Spring Boot payment sandbox.
