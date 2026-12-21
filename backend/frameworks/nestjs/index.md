# NestJS (TypeScript Backend)

## What NestJS is

**NestJS is a TypeScript framework for building backends on Node.js, and it decides a lot for you.** It comes with modules, decorators and a container that wires your classes together. The controller, service and repository layers that Express leaves to you are built in as convention.

## What you'll be able to do

By the end of this subject you will be able to:

- build Mama Put's food-ordering backend in NestJS, from a first server to deployment;
- design its REST API, and add GraphQL, an MCP server, payments, webhooks, background jobs and caching;
- run a second notification service reached over gRPC and events;
- test it, watch it with logs and metrics, put it in Docker and deploy it.

## Lessons

This subject builds **one production backend** from the first lesson to the last, the NestJS way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

### Getting set up
- [[backend/frameworks/nestjs/01-getting-set-up/000-introduction|000 — Introduction to NestJS]]
- [[backend/frameworks/nestjs/01-getting-set-up/001-project-setup|001 — Project Setup]]

### Part 1: the core backend
- [[backend/frameworks/nestjs/02-the-core-backend/002-typescript-tips|002 — TypeScript Tips]]
- [[backend/frameworks/nestjs/02-the-core-backend/003-common-issues|003 — Common Issues]]
- [[backend/frameworks/nestjs/02-the-core-backend/004-controllers|004 — Controllers]]
- [[backend/frameworks/nestjs/02-the-core-backend/005-interceptors|005 — Interceptors]]
- [[backend/frameworks/nestjs/02-the-core-backend/006-folder-structure-and-modules|006 — Folder Structure and Modules]]
- [[backend/frameworks/nestjs/02-the-core-backend/007-services|007 — Services]]
- [[backend/frameworks/nestjs/02-the-core-backend/008-dtos-and-pipes|008 — DTOs and Pipes]]
- [[backend/frameworks/nestjs/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422). *Coming soon.*
- [[backend/frameworks/nestjs/02-the-core-backend/010-error-handling|010 — Error Handling]]
- [[backend/frameworks/nestjs/02-the-core-backend/011-exception-filters|011 — Exception Filters]]
- [[backend/frameworks/nestjs/02-the-core-backend/012-data-with-postgres-1|012 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env` through `@nestjs/config`, tables with constraints, and a small migration runner.
- [[backend/frameworks/nestjs/02-the-core-backend/013-data-with-postgres-2|013 — Data with PostgreSQL 2: The Pool and a Real Repository]]: the `PG_POOL` provider in a global `DatabaseModule`, the menu repository on Postgres behind the `MENU_REPOSITORY` token, row mapping, and why placeholders stop SQL injection.
- [[backend/frameworks/nestjs/02-the-core-backend/014-data-with-postgres-3|014 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in `AppModule`'s imports to switch orders on.

**Optional detour: ORMs (014a–014e)** — after 014, in any order; the main track continues at 015 with `pg`.
- [[backend/frameworks/nestjs/02-the-core-backend/014a-do-you-need-an-orm|014a — Optional: Do You Need an ORM?]]: `pg`, Kysely, Drizzle or Prisma — the spectrum, when teams switch, and the hybrid pattern production actually runs.
- [[backend/frameworks/nestjs/02-the-core-backend/014b-prisma-1-the-menu-repository|014b — Optional: Prisma 1: The Menu Repository]]: `schema.prisma` describing migrations 001/002, a generated client held by `PrismaService` on your pool, and the same `MenuRepository` made by Prisma behind one provider line.
- [[backend/frameworks/nestjs/02-the-core-backend/014c-prisma-2-orders-relations-and-raw-sql|014c — Optional: Prisma 2: Orders, Relations and Raw SQL]]: the last plate in an interactive transaction, the `$queryRaw` version that keeps lesson 014's guarantee, `include` counted, and who owns migrations now.
- [[backend/frameworks/nestjs/02-the-core-backend/014d-drizzle-1-the-menu-repository|014d — Optional: Drizzle 1: The Menu Repository]]: a schema in TypeScript, `drizzle-kit generate` read before it runs, and the same repository in SQL-shaped builder calls behind `DrizzleService`.
- [[backend/frameworks/nestjs/02-the-core-backend/014e-drizzle-2-orders-joins-and-raw-sql|014e — Optional: Drizzle 2: Orders, Joins and Raw SQL]]: the guarded update with `returning()`, a typed kitchen join in one query, relational `with`, and the `sql` template.
- [[backend/frameworks/nestjs/02-the-core-backend/015-database-design-patterns|015 — Database Design Patterns]]
- [[backend/frameworks/nestjs/02-the-core-backend/016-transactions-and-isolation-1|016 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/nestjs/02-the-core-backend/017-transactions-and-isolation-2|017 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

### Part 2: designing the API properly
- [[backend/frameworks/nestjs/03-designing-the-api-properly/018-listing-1|018 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection. *Coming soon.*
- [[backend/frameworks/nestjs/03-designing-the-api-properly/019-listing-2|019 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes. *Coming soon.*
- [[backend/frameworks/nestjs/03-designing-the-api-properly/020-indexes-and-query-plans-1|020 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/nestjs/03-designing-the-api-properly/021-indexes-and-query-plans-2|021 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/nestjs/03-designing-the-api-properly/022-api-versioning|022 — API Versioning]]
- [[backend/frameworks/nestjs/03-designing-the-api-properly/023-versioning-2|023 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date. *Coming soon.*
- [[backend/frameworks/nestjs/03-designing-the-api-properly/024-swagger-docs|024 — Swagger Docs]]
- [[backend/frameworks/nestjs/03-designing-the-api-properly/025-api-docs-2|025 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types. *Coming soon.*

### Part 3: who can do what
- [[backend/frameworks/nestjs/04-who-can-do-what/026-authentication-1|026 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables. *Coming soon.*
- [[backend/frameworks/nestjs/04-who-can-do-what/027-authentication-2|027 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service. *Coming soon.*
- [[backend/frameworks/nestjs/04-who-can-do-what/028-decorators|028 — Decorators]]
- [[backend/frameworks/nestjs/04-who-can-do-what/029-guards|029 — Guards]]
- [[backend/frameworks/nestjs/04-who-can-do-what/030-authorization-2|030 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes. *Coming soon.*
- [[backend/frameworks/nestjs/04-who-can-do-what/031-security-and-cors|031 — Security and CORS]]
- [[backend/frameworks/nestjs/04-who-can-do-what/032-security-2|032 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits. *Coming soon.*
- [[backend/frameworks/nestjs/04-who-can-do-what/033-idempotency-1|033 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once. *Coming soon.*
- [[backend/frameworks/nestjs/04-who-can-do-what/034-idempotency-2|034 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction. *Coming soon.*
- [[backend/frameworks/nestjs/04-who-can-do-what/035-testing-overview-and-unit-tests|035 — Testing Overview and Unit Tests]]
- [[backend/frameworks/nestjs/04-who-can-do-what/036-integration-and-end-to-end-tests|036 — Integration and End-to-End Tests]]

### Part 4: what real products need
- [[backend/frameworks/nestjs/05-what-real-products-need/037-payments-and-webhooks-1|037 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/038-payments-and-webhooks-2|038 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/039-payments-and-webhooks-3|039 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/040-background-jobs-1|040 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/041-background-jobs-2|041 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/042-background-jobs-3|042 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/043-payments-and-webhooks-4|043 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/044-payments-and-webhooks-5|044 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/045-caching-1|045 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/046-caching-2|046 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/047-short-links-1|047 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/048-short-links-2|048 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/049-real-time-1|049 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/050-real-time-2|050 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/051-websockets-1|051 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/nestjs/05-what-real-products-need/052-websockets-2|052 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

### Part 5: other ways to talk
- [[backend/frameworks/nestjs/06-other-ways-to-talk/053-graphql-1|053 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/054-graphql-2|054 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/055-grpc-1|055 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/056-grpc-2|056 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/057-mcp-server-1|057 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/058-mcp-server-2|058 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/059-mcp-in-production-1|059 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/060-mcp-in-production-2|060 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person. *Coming soon.*
- [[backend/frameworks/nestjs/06-other-ways-to-talk/061-mcp-in-production-3|061 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did. *Coming soon.*

### Part 6: more than one service
- [[backend/frameworks/nestjs/07-more-than-one-service/062-monorepos|062 — Monorepos]]
- [[backend/frameworks/nestjs/07-more-than-one-service/063-splitting-out-a-microservice-2|063 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/064-splitting-out-a-microservice-3|064 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/065-splitting-out-a-microservice-4|065 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/066-message-brokers-1|066 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/067-message-brokers-2|067 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/068-calling-services-safely-1|068 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/069-calling-services-safely-2|069 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/070-calling-services-safely-3|070 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/071-api-gateway|071 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/072-sagas-1|072 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/073-sagas-2|073 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/074-cqrs-1|074 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/nestjs/07-more-than-one-service/075-cqrs-2|075 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

### Part 7: production
- [[backend/frameworks/nestjs/08-production/076-observability-1|076 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/077-observability-2|077 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/078-observability-3|078 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/079-performance|079 — Performance]]
- [[backend/frameworks/nestjs/08-production/080-load-testing-1|080 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/081-load-testing-2|081 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/082-slos-and-chaos-1|082 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/083-slos-and-chaos-2|083 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/084-breaking-it-on-purpose-1|084 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/085-breaking-it-on-purpose-2|085 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/086-production-config-and-docker-1|086 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/087-advanced-patterns|087 — Advanced Patterns]]
- [[backend/frameworks/nestjs/08-production/088-production-config-and-docker-2|088 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/089-production-config-and-docker-3|089 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/090-scaling-out-1|090 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/091-scaling-out-2|091 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/092-read-replicas-and-partitioning-1|092 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/093-scaling-and-sharding|093 — Scaling and Sharding]]
- [[backend/frameworks/nestjs/08-production/094-ci-and-deployment-1|094 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/095-dns-and-tls|095 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/096-ci-and-deployment-2|096 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/097-ci-and-deployment-3|097 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/098-kubernetes-and-terraform-1|098 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/nestjs/08-production/099-kubernetes-and-terraform-2|099 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## What to know
- **It's Angular's architecture for the backend** — modules, providers, decorator-based DI.
- **The request pipeline is explicit**: middleware → guards → interceptors → pipes → handler → interceptors → exception filters. That maps almost exactly onto [[backend/01-foundations/03-the-request-lifecycle-1/index|the request lifecycle]].
- **Validation decorators are inert without a `ValidationPipe`** — the classic "my validation isn't running" bug. Set `whitelist: true` so clients can't smuggle extra fields.
- **`forwardRef()` is a smell**, not a fix — a circular dependency is a design problem. → [[backend/04-structuring-a-backend/07-dependency-injection-1/index|DI]]
- It still runs on Express (or Fastify) underneath, so the [[backend/frameworks/node/index|Node runtime]] rules all still apply.

## Related
- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/node/index|Node.js]] · [[backend/frameworks/express/index|Express]] — what Nest sits on
- [[backend/frameworks/spring-boot/index|Spring Boot]] — the same container-and-opinions trade in Java
- arete: NestJS in a real project · nextvibe

## About this subject

The one lesson so far is a 6,600-word personal reference that covers every stop on the plan. Writing this subject means cutting it into the twelve lessons. Until November 2026 NestJS shared a subject with Node.js and Express.
