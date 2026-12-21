# Express (JavaScript Backend)

## What Express is

**Express is a small web framework for Node.js. It gives you a router and a chain of middleware, and nothing else.** Everything else (structure, validation, how the code is wired together) you choose and build yourself. That is freedom when you know what you're building, and a mess when you don't. This subject shows you how to build it well.

## What you'll build

The whole subject builds **one** app, a step at a time: **Mama Put API**, the backend for a roadside food seller whose customers now order on their phones.

Your First Express App installs everything. From Routing the app starts as a server that answers "Mama Put is open!", and by the last lesson it's a production system:

1. A main API with a menu, orders, customer accounts and kitchen-staff roles, stored in PostgreSQL.
2. A well-designed API: one response shape everywhere, pagination, filtering, searching, sorting and field selection, two versions running side by side, and OpenAPI docs.
3. Payments through Paystack with refunds, a ledger and daily reconciliation, webhooks in and out, idempotency so nothing happens twice, background jobs on a schedule you can trust, Redis caching, short links for flyers, a kitchen screen that shows new orders live, and a chat between customers and riders.
4. The same data offered over **GraphQL**, and as an **MCP server** so AI assistants can browse the menu and place orders for a customer, and a **second service**, a notification platform with templates, channels, quiet hours and delivery receipts, that the main API talks to over events and **gRPC**, behind one **gateway**, with deliveries booked by a **saga** and a kitchen board kept by **CQRS**, so you learn how microservices talk and how they fail.
5. Tests at every level, your own 25 scenarios as tests, logs, metrics, tracing, profiling, load tests, SLOs and chaos experiments, Docker for the whole system, and automatic deployment when you push.
6. Three API copies behind the gateway, a read replica, tables partitioned by month, DNS and TLS, and finally a Kubernetes cluster on servers created by Terraform.

Every lesson ends with **your project so far** (the folder tree and what each file holds) and explains **the TypeScript it used**, so you don't need to know the language well before you start.

## What you'll be able to do

By the end of this subject you will be able to:

- build Mama Put's food-ordering backend in Express, from a first server to deployment;
- design its REST API, and add GraphQL, an MCP server, payments, webhooks, background jobs and caching;
- run a second notification service reached over gRPC and events;
- test it, watch it with logs and metrics, put it in Docker and deploy it.

## Lessons

### Getting set up
- [[backend/frameworks/express/01-getting-set-up/000-introduction|000 — Introduction to Express]]: what Express is, what this subject builds, and what to have ready before installing anything.
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|001 — Installing and Setting Up Express]]: Node, an editor and curl, the `mama-put-api` project with Express and TypeScript, and Docker with the PostgreSQL image, each with a check that it works.

### Part 1: the core backend
1. [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|002 — Your First Express App]]: what Express is, why it exists, and following one request from start to finish.
2. [[backend/frameworks/express/02-the-core-backend/003-routing|003 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and `express.Router()`.
3. [[backend/frameworks/express/02-the-core-backend/004-middleware|004 — Middleware]]: the chain, `next()`, why order is behaviour, and the 404 and error handlers.
4. [[backend/frameworks/express/02-the-core-backend/005-structuring-an-express-app|005 — Structuring an Express App]]: feature folders, routes, services and repositories, and `app.ts` versus `server.ts`.
5. [[backend/frameworks/express/02-the-core-backend/006-wiring-dependencies|006 — Wiring Dependencies]]: factory functions, a composition root, and a first test with a fake.
6. [[backend/frameworks/express/02-the-core-backend/007-validation-1|007 — Input Validation 1: Schemas with zod]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type.
7. [[backend/frameworks/express/02-the-core-backend/008-validation-2|008 — Input Validation 2: Checking Every Request]]: a `validate` helper, a 400 that lists every problem, and the line between validation (400) and business rules (422).
8. [[backend/frameworks/express/02-the-core-backend/009-errors-1|009 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that throw `AppError`s with kinds instead of statuses.
9. [[backend/frameworks/express/02-the-core-backend/010-errors-2|010 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success.
10. [[backend/frameworks/express/02-the-core-backend/011-data-with-postgres-1|011 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner.
11. [[backend/frameworks/express/02-the-core-backend/012-data-with-postgres-2|012 — Data with PostgreSQL 2: The Pool and a Real Repository]]: `pg.Pool`, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection.
12. [[backend/frameworks/express/02-the-core-backend/013-data-with-postgres-3|013 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root.

**Optional detour: ORMs (013a–013e)** — after 013, in any order; the main track continues at 014 with `pg`.
- [[backend/frameworks/express/02-the-core-backend/013a-do-you-need-an-orm|013a — Optional: Do You Need an ORM?]]: `pg`, Kysely, Drizzle or Prisma — the spectrum, when teams switch, and the hybrid pattern production actually runs.
- [[backend/frameworks/express/02-the-core-backend/013b-prisma-1-the-menu-repository|013b — Optional: Prisma 1: The Menu Repository]]: `schema.prisma` describing migrations 001/002, a generated client on your `pg` pool, and the same `MenuRepository` made by Prisma.
- [[backend/frameworks/express/02-the-core-backend/013c-prisma-2-orders-relations-and-raw-sql|013c — Optional: Prisma 2: Orders, Relations and Raw SQL]]: the last plate in an interactive transaction, the `$queryRaw` version that keeps lesson 013's guarantee, `include` counted, and who owns migrations now.
- [[backend/frameworks/express/02-the-core-backend/013d-drizzle-1-the-menu-repository|013d — Optional: Drizzle 1: The Menu Repository]]: a schema in TypeScript, `drizzle-kit generate` read before it runs, and the same repository in SQL-shaped builder calls.
- [[backend/frameworks/express/02-the-core-backend/013e-drizzle-2-orders-joins-and-raw-sql|013e — Optional: Drizzle 2: Orders, Joins and Raw SQL]]: the guarded update with `returning()`, a typed kitchen join in one query, relational `with`, and the `sql` template.
12. [[backend/frameworks/express/02-the-core-backend/014-transactions-and-isolation-1|014 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot.
12. [[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-2|015 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order.

### Part 2: designing the API properly
13. [[backend/frameworks/express/03-designing-the-api-properly/016-listing-1|016 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection.
14. [[backend/frameworks/express/03-designing-the-api-properly/017-listing-2|017 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes.
14. [[backend/frameworks/express/03-designing-the-api-properly/018-indexes-and-query-plans-1|018 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order.
14. [[backend/frameworks/express/03-designing-the-api-properly/019-indexes-and-query-plans-2|019 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search.
15. [[backend/frameworks/express/03-designing-the-api-properly/020-versioning-1|020 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways.
16. [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-2|021 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date.
17. [[backend/frameworks/express/03-designing-the-api-properly/022-api-docs-1|022 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: `.meta()`, response schemas that type the presenters, and zod writing JSON Schema.
18. [[backend/frameworks/express/03-designing-the-api-properly/023-api-docs-2|023 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types.

### Part 3: who can do what
19. [[backend/frameworks/express/04-who-can-do-what/024-authentication-1|024 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables.
20. [[backend/frameworks/express/04-who-can-do-what/025-authentication-2|025 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service.
21. [[backend/frameworks/express/04-who-can-do-what/026-authentication-3|026 — Authentication 3: req.user and the Routes]]: `authenticate` and `requireUser`, a typed `req.user`, the routes, and attacking your own login.
22. [[backend/frameworks/express/04-who-can-do-what/027-authorization-1|027 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and `requirePermission` on routes.
23. [[backend/frameworks/express/04-who-can-do-what/028-authorization-2|028 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes.
24. [[backend/frameworks/express/04-who-can-do-what/029-security-1|029 — Security 1: Headers, CORS and Rate Limits]]: `helmet`, what CORS is and isn't, general and login rate limits, and `trust proxy`.
25. [[backend/frameworks/express/04-who-can-do-what/030-security-2|030 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits.
26. [[backend/frameworks/express/04-who-can-do-what/031-idempotency-1|031 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once.
27. [[backend/frameworks/express/04-who-can-do-what/032-idempotency-2|032 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction.
28. [[backend/frameworks/express/04-who-can-do-what/033-testing-1|033 — Testing 1: Unit and HTTP Tests]]: which tests to write, `node:test`, unit tests for the rules, and HTTP tests through the whole app with no port.
29. [[backend/frameworks/express/04-who-can-do-what/034-testing-2|034 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions.

### Part 4: what real products need
1. [[backend/frameworks/express/05-what-real-products-need/035-payments-and-webhooks-1|035 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout.
1. [[backend/frameworks/express/05-what-real-products-need/036-payments-and-webhooks-2|036 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call.
1. [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-3|037 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests.
1. [[backend/frameworks/express/05-what-real-products-need/038-background-jobs-1|038 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, BullMQ on Redis, and the worker as a second program.
1. [[backend/frameworks/express/05-what-real-products-need/039-background-jobs-2|039 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests.
1. [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-3|040 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days.
1. [[backend/frameworks/express/05-what-real-products-need/041-payments-and-webhooks-4|041 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice.
1. [[backend/frameworks/express/05-what-real-products-need/042-payments-and-webhooks-5|042 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest.
1. [[backend/frameworks/express/05-what-real-products-need/043-caching-1|043 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter.
1. [[backend/frameworks/express/05-what-real-products-need/044-caching-2|044 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis.
1. [[backend/frameworks/express/05-what-real-products-need/045-short-links-1|045 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410.
1. [[backend/frameworks/express/05-what-real-products-need/046-short-links-2|046 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second.
1. [[backend/frameworks/express/05-what-real-products-need/047-real-time-1|047 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes.
1. [[backend/frameworks/express/05-what-real-products-need/048-real-time-2|048 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream.
1. [[backend/frameworks/express/05-what-real-products-need/049-websockets-1|049 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a zod message protocol, messages numbered once, and heartbeats.
1. [[backend/frameworks/express/05-what-real-products-need/050-websockets-2|050 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing.

### Part 5: other ways to talk
1. [[backend/frameworks/express/06-other-ways-to-talk/051-graphql-1|051 — GraphQL 1: A Schema on the Same Services]]: the schema, GraphQL Yoga in Express, and resolvers over the same services.
1. [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-2|052 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins.
1. [[backend/frameworks/express/06-other-ways-to-talk/053-grpc-1|053 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to Express.
1. [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-2|054 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely.
1. [[backend/frameworks/express/06-other-ways-to-talk/055-mcp-server-1|055 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from.
1. [[backend/frameworks/express/06-other-ways-to-talk/056-mcp-server-2|056 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests.
1. [[backend/frameworks/express/06-other-ways-to-talk/057-mcp-in-production-1|057 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes.
1. [[backend/frameworks/express/06-other-ways-to-talk/058-mcp-in-production-2|058 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person.
1. [[backend/frameworks/express/06-other-ways-to-talk/059-mcp-in-production-3|059 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did.

### Part 6: more than one service
1. [[backend/frameworks/express/07-more-than-one-service/060-splitting-out-a-microservice-1|060 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events.
1. [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-2|061 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once.
1. [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-3|062 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself.
1. [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-4|063 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback.
1. [[backend/frameworks/express/07-more-than-one-service/064-message-brokers-1|064 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters.
1. [[backend/frameworks/express/07-more-than-one-service/065-message-brokers-2|065 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs.
1. [[backend/frameworks/express/07-more-than-one-service/066-calling-services-safely-1|066 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off.
1. [[backend/frameworks/express/07-more-than-one-service/067-calling-services-safely-2|067 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack.
1. [[backend/frameworks/express/07-more-than-one-service/068-calling-services-safely-3|068 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose.
1. [[backend/frameworks/express/07-more-than-one-service/069-api-gateway|069 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys.
1. [[backend/frameworks/express/07-more-than-one-service/070-sagas-1|070 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes.
1. [[backend/frameworks/express/07-more-than-one-service/071-sagas-2|071 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return.
1. [[backend/frameworks/express/07-more-than-one-service/072-cqrs-1|072 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win.
1. [[backend/frameworks/express/07-more-than-one-service/073-cqrs-2|073 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check.

### Part 7: production
1. [[backend/frameworks/express/08-production/074-observability-1|074 — Observability 1: Logs You Can Search]]: structured logs with pino, redaction, and one id across HTTP, gRPC and events.
1. [[backend/frameworks/express/08-production/075-observability-2|075 — Observability 2: Metrics]]: prom-client, labels and cardinality, Prometheus, RED, and percentiles instead of averages.
1. [[backend/frameworks/express/08-production/076-observability-3|076 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel.
1. [[backend/frameworks/express/08-production/077-profiling-and-the-event-loop|077 — Profiling and the Event Loop: Where Lunchtime's Time Goes]]: event-loop delay, flame graphs, heap snapshots, and why one slow function slows every customer.
1. [[backend/frameworks/express/08-production/078-load-testing-1|078 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first.
1. [[backend/frameworks/express/08-production/079-load-testing-2|079 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks.
1. [[backend/frameworks/express/08-production/080-slos-and-chaos-1|080 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts.
1. [[backend/frameworks/express/08-production/081-slos-and-chaos-2|081 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed.
1. [[backend/frameworks/express/08-production/082-breaking-it-on-purpose-1|082 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once.
1. [[backend/frameworks/express/08-production/083-breaking-it-on-purpose-2|083 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup.
1. [[backend/frameworks/express/08-production/084-production-config-and-docker-1|084 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown.
1. [[backend/frameworks/express/08-production/085-production-config-and-docker-2|085 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image.
1. [[backend/frameworks/express/08-production/086-production-config-and-docker-3|086 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open.
1. [[backend/frameworks/express/08-production/087-scaling-out-1|087 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time.
1. [[backend/frameworks/express/08-production/088-scaling-out-2|088 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy.
1. [[backend/frameworks/express/08-production/089-read-replicas-and-partitioning-1|089 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it.
1. [[backend/frameworks/express/08-production/090-read-replicas-and-partitioning-2|090 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition.
1. [[backend/frameworks/express/08-production/091-ci-and-deployment-1|091 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit.
1. [[backend/frameworks/express/08-production/092-dns-and-tls|092 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself.
1. [[backend/frameworks/express/08-production/093-ci-and-deployment-2|093 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back.
1. [[backend/frameworks/express/08-production/094-ci-and-deployment-3|094 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline.
1. [[backend/frameworks/express/08-production/095-kubernetes-and-terraform-1|095 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster.
1. [[backend/frameworks/express/08-production/096-kubernetes-and-terraform-2|096 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl.

## What to know

- **Middleware is the whole model.** `(req, res, next)`, order matters, and the error handler takes four arguments (`err, req, res, next`) or it silently isn't one.
- **Use Express 5.** It passes errors from async handlers to your error handler. Express 4 didn't, so an async handler that rejected just hung the request.
- **It gives you no structure.** Impose [[backend/04-structuring-a-backend/03-organising-by-layer-vs-by-feature-1/index|feature folders]] and [[backend/04-structuring-a-backend/07-dependency-injection-1/index|a composition root]] yourself, early.
- **It runs on Node**, so every [[backend/frameworks/node/index|runtime]] rule still applies.

## Related

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/node/index|Node.js]] — what Express runs on
- [[backend/frameworks/nestjs/index|NestJS]] — the same platform, with the structure decided for you
- [[backend/frameworks/flask/index|Flask]] — the same minimalist trade in Python
- [[backend/index|The backend course]] — the ideas these lessons put into practice

## About this subject

- **Level:** beginner to advanced; it starts with a set-up lesson.
- **Written for:** Express 5 and Node.js 23.6 or later (24 LTS recommended), which runs TypeScript directly with no build step.
- **What the project covers:** every concept in the Backend subject, including transactions, indexes, refunds and reconciliation, a trustworthy scheduler, short links, WebSockets, a notification platform, brokers, a gateway, sagas, CQRS, profiling, load testing, SLOs and chaos, scaling out, read replicas, partitioning, DNS and TLS, Kubernetes and Terraform.
