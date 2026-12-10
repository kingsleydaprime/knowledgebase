# Spring Boot (Java Backend)

## What Spring Boot is

**Spring Boot is the framework most Java companies use to build web servers and APIs.** It gives you a lot ready-made: routing, database access, security and configuration.

**Doing backend work in Java? Start here.** This is the Spring Boot material, and it's the deepest framework section in the vault — ~3,000 words distilled from a real Spring Boot payment sandbox, not from documentation.

**Concurrency model: thread-per-request.** Spring MVC on a servlet container gives every request its own OS thread — simple to reason about, expensive at scale. From Java 21, **virtual threads** turn it into green threads *without a code change*, which is the biggest thing to happen to Java backends in a decade. Spring **WebFlux** is the event-loop/reactive alternative, and Loom has largely removed the reason to reach for it: you can now get the scalability without the reactive programming model. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime & concurrency models]]

## Lessons

This subject builds **one production backend** from the first lesson to the last, the Spring Boot way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

**Getting set up**

- [[backend/frameworks/spring-boot/01-installing-and-setting-up-spring-boot|01 — Installing and Setting Up Spring Boot]]: the language toolchain, an editor and curl, the `mama-put-api` project with Spring Boot, and Docker with the PostgreSQL image, each with a check that it works. *Coming soon.*

**Part 1: the core backend**

- [[backend/frameworks/spring-boot/02-spring-boot|02 — Spring Boot & Scheduling]]
- [[backend/frameworks/spring-boot/03-web-frameworks|03 — Web Frameworks]]
- [[backend/frameworks/spring-boot/04-routing|04 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and grouping routes. *Coming soon.*
- [[backend/frameworks/spring-boot/05-middleware|05 — Middleware]]: the chain, passing a request on, why order is behaviour, and the 404 and error handlers. *Coming soon.*
- [[backend/frameworks/spring-boot/06-structuring-a-spring-boot-app|06 — Structuring a Spring Boot App]]: feature folders, routes, services and repositories, and the app versus the server. *Coming soon.*
- [[backend/frameworks/spring-boot/07-wiring-dependencies|07 — Wiring Dependencies]]: building parts from their dependencies, a composition root, and a first test with a fake. *Coming soon.*
- [[backend/frameworks/spring-boot/08-validation-1|08 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type. *Coming soon.*
- [[backend/frameworks/spring-boot/09-validation-2|09 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422). *Coming soon.*
- [[backend/frameworks/spring-boot/10-errors-1|10 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses. *Coming soon.*
- [[backend/frameworks/spring-boot/11-errors-2|11 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success. *Coming soon.*
- [[backend/frameworks/spring-boot/12-data-with-postgres-1|12 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner. *Coming soon.*
- [[backend/frameworks/spring-boot/13-data-with-postgres-2|13 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection. *Coming soon.*
- [[backend/frameworks/spring-boot/14-data-with-postgres-3|14 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root. *Coming soon.*
- [[backend/frameworks/spring-boot/15-transactions-and-isolation-1|15 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/spring-boot/16-transactions-and-isolation-2|16 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

**Part 2: designing the API properly**

- [[backend/frameworks/spring-boot/17-listing-1|17 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection. *Coming soon.*
- [[backend/frameworks/spring-boot/18-listing-2|18 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes. *Coming soon.*
- [[backend/frameworks/spring-boot/19-indexes-and-query-plans-1|19 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/spring-boot/20-indexes-and-query-plans-2|20 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/spring-boot/21-versioning-1|21 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways. *Coming soon.*
- [[backend/frameworks/spring-boot/22-versioning-2|22 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date. *Coming soon.*
- [[backend/frameworks/spring-boot/23-api-docs-1|23 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code. *Coming soon.*
- [[backend/frameworks/spring-boot/24-api-docs-2|24 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types. *Coming soon.*
- [[backend/frameworks/spring-boot/25-api-design-and-documentation|25 — API Design & Documentation]]

**Part 3: who can do what**

- [[backend/frameworks/spring-boot/26-authentication-1|26 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables. *Coming soon.*
- [[backend/frameworks/spring-boot/27-authentication-2|27 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service. *Coming soon.*
- [[backend/frameworks/spring-boot/28-authentication-3|28 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login. *Coming soon.*
- [[backend/frameworks/spring-boot/29-authorization-1|29 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes. *Coming soon.*
- [[backend/frameworks/spring-boot/30-authorization-2|30 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes. *Coming soon.*
- [[backend/frameworks/spring-boot/31-security-1|31 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy. *Coming soon.*
- [[backend/frameworks/spring-boot/32-security-2|32 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits. *Coming soon.*
- [[backend/frameworks/spring-boot/33-idempotency-1|33 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once. *Coming soon.*
- [[backend/frameworks/spring-boot/34-idempotency-2|34 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction. *Coming soon.*
- [[backend/frameworks/spring-boot/35-testing-1|35 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port. *Coming soon.*
- [[backend/frameworks/spring-boot/36-testing-2|36 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions. *Coming soon.*

**Part 4: what real products need**

- [[backend/frameworks/spring-boot/37-payments-and-webhooks-1|37 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout. *Coming soon.*
- [[backend/frameworks/spring-boot/38-payments-and-webhooks-2|38 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call. *Coming soon.*
- [[backend/frameworks/spring-boot/39-payments-and-webhooks-3|39 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests. *Coming soon.*
- [[backend/frameworks/spring-boot/40-background-jobs-1|40 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program. *Coming soon.*
- [[backend/frameworks/spring-boot/41-background-jobs-2|41 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests. *Coming soon.*
- [[backend/frameworks/spring-boot/42-background-jobs-3|42 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days. *Coming soon.*
- [[backend/frameworks/spring-boot/43-payments-and-webhooks-4|43 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/spring-boot/44-payments-and-webhooks-5|44 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/spring-boot/45-caching-1|45 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter. *Coming soon.*
- [[backend/frameworks/spring-boot/46-caching-2|46 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis. *Coming soon.*
- [[backend/frameworks/spring-boot/47-short-links-1|47 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/spring-boot/48-short-links-2|48 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/spring-boot/49-real-time-1|49 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes. *Coming soon.*
- [[backend/frameworks/spring-boot/50-real-time-2|50 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream. *Coming soon.*
- [[backend/frameworks/spring-boot/51-websockets-1|51 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/spring-boot/52-websockets-2|52 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

**Part 5: other ways to talk**

- [[backend/frameworks/spring-boot/53-graphql-1|53 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services. *Coming soon.*
- [[backend/frameworks/spring-boot/54-graphql-2|54 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins. *Coming soon.*
- [[backend/frameworks/spring-boot/55-grpc-1|55 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API. *Coming soon.*
- [[backend/frameworks/spring-boot/56-grpc-2|56 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely. *Coming soon.*
- [[backend/frameworks/spring-boot/57-mcp-server-1|57 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from. *Coming soon.*
- [[backend/frameworks/spring-boot/58-mcp-server-2|58 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests. *Coming soon.*
- [[backend/frameworks/spring-boot/59-mcp-in-production-1|59 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes. *Coming soon.*
- [[backend/frameworks/spring-boot/60-mcp-in-production-2|60 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person. *Coming soon.*
- [[backend/frameworks/spring-boot/61-mcp-in-production-3|61 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did. *Coming soon.*

**Part 6: more than one service**

- [[backend/frameworks/spring-boot/62-splitting-out-a-microservice-1|62 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events. *Coming soon.*
- [[backend/frameworks/spring-boot/63-splitting-out-a-microservice-2|63 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once. *Coming soon.*
- [[backend/frameworks/spring-boot/64-splitting-out-a-microservice-3|64 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself. *Coming soon.*
- [[backend/frameworks/spring-boot/65-splitting-out-a-microservice-4|65 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback. *Coming soon.*
- [[backend/frameworks/spring-boot/66-message-brokers-1|66 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/spring-boot/67-message-brokers-2|67 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/spring-boot/68-calling-services-safely-1|68 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/spring-boot/69-calling-services-safely-2|69 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/spring-boot/70-calling-services-safely-3|70 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/spring-boot/71-api-gateway|71 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/spring-boot/72-sagas-1|72 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/spring-boot/73-sagas-2|73 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/spring-boot/74-cqrs-1|74 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/spring-boot/75-cqrs-2|75 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

**Part 7: production**

- [[backend/frameworks/spring-boot/76-observability-1|76 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/spring-boot/77-observability-2|77 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/spring-boot/78-observability-3|78 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/spring-boot/79-profiling|79 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/spring-boot/80-load-testing-1|80 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/spring-boot/81-load-testing-2|81 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/spring-boot/82-slos-and-chaos-1|82 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/spring-boot/83-slos-and-chaos-2|83 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/spring-boot/84-breaking-it-on-purpose-1|84 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/spring-boot/85-breaking-it-on-purpose-2|85 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/spring-boot/86-production-config-and-docker-1|86 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/spring-boot/87-production-config-and-docker-2|87 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/spring-boot/88-production-config-and-docker-3|88 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/spring-boot/89-scaling-out-1|89 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/spring-boot/90-scaling-out-2|90 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/spring-boot/91-read-replicas-and-partitioning-1|91 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/spring-boot/92-read-replicas-and-partitioning-2|92 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/spring-boot/93-ci-and-deployment-1|93 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/spring-boot/94-dns-and-tls|94 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/spring-boot/95-ci-and-deployment-2|95 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/spring-boot/96-ci-and-deployment-3|96 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/spring-boot/97-kubernetes-and-terraform-1|97 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/spring-boot/98-kubernetes-and-terraform-2|98 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## Where this moved from, and why

These three notes **used to live in `languages/01-java/05-web-and-api/`**. They were **moved here, not copied** — there is exactly one copy of this material and it is this one.

The reason is a rule that now applies across the vault:

> **`languages/` teaches the language. `backend/frameworks/` teaches the frameworks built on it.**

So `languages/01-java/` keeps the JVM, concurrency, generics, collections, tooling and persistence — the things true of Java whether or not you ever serve an HTTP request. Spring Boot is a *web framework*, and it belongs next to Express, Nest, Axum and Gin, where you can compare them.

That comparison is the point. Spring's `@RestController` / `@Service` / `@Repository` and Nest's `@Controller` / `@Injectable` are the same idea with different spelling — which is obvious when they sit in one folder and invisible when they're filed under different languages. See the translation table in [[backend/frameworks/index|frameworks/]].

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
