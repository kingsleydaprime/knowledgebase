# Sockets and epoll (C Backend)

## What a C backend is

**A C backend is a web server written in C. This subject is the version with no framework at all, where you build almost everything yourself: accepting connections, reading requests and sending responses.** It is rarely the right choice for a normal app, but building one shows you what every other framework is doing for you.

**Concurrency model: whatever you build.** C has no runtime, so the model is a design decision rather than a language feature — a process per connection (the old CGI/Apache model), a thread per connection, a thread pool, or a single-threaded event loop over `epoll`/`kqueue`. Nearly every modern C server is the last. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]]

Assumes [[languages/04-c/index|the C course]].

> **The interesting thing about C here: it's the layer the *other* models are implemented in.** Node's event loop, Go's netpoller and tokio's reactor are all `epoll` loops. Writing one makes every runtime you use afterwards unmysterious — and explains exactly why blocking inside an async handler is catastrophic.

## What you'll be able to do

By the end of this subject you will be able to:

- build Mama Put's food-ordering backend in C, from a first server to deployment;
- design its REST API, and add GraphQL, an MCP server, payments, webhooks, background jobs and caching;
- run a second notification service reached over gRPC and events;
- test it, watch it with logs and metrics, put it in Docker and deploy it.

## Lessons

This subject builds **one production backend** from the first lesson to the last, the plain-C way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

### Getting set up
- [[backend/frameworks/c-sockets/01-getting-set-up/000-introduction|000 — Introduction to Building a Server in C]]: what building a server in C yourself is, what you will be learning in this subject, and what to have ready before installing it.
- [[backend/frameworks/c-sockets/01-getting-set-up/001-installing-and-setting-up-c-sockets|001 — Installing and Setting Up C]]: the language toolchain, an editor and curl, the `mama-put-api` project with C, and Docker with the PostgreSQL image, each with a check that it works. *Coming soon.*

### Part 1: the core backend
- [[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|002 — The Accept Loop and Event Loops]]
- [[backend/frameworks/c-sockets/02-the-core-backend/003-choosing-a-c-framework|003 — Choosing a C Framework]]
- [[backend/frameworks/c-sockets/02-the-core-backend/004-when-not-to-use-c|004 — When Not to Use C]]
- [[backend/frameworks/c-sockets/02-the-core-backend/005-routing|005 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and grouping routes. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/006-parsing-http-safely|006 — Parsing HTTP Safely]]
- [[backend/frameworks/c-sockets/02-the-core-backend/007-middleware|007 — Middleware]]: the chain, passing a request on, why order is behaviour, and the 404 and error handlers. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/008-structuring-a-c-sockets-app|008 — Structuring a C App]]: feature folders, routes, services and repositories, and the app versus the server. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/009-wiring-dependencies|009 — Wiring Dependencies]]: building parts from their dependencies, a composition root, and a first test with a fake. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/010-validation-1|010 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/011-validation-2|011 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422). *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/012-errors-1|012 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/013-errors-2|013 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/014-data-with-postgres-1|014 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/015-data-with-postgres-2|015 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/016-data-with-postgres-3|016 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/017-do-you-need-an-orm|017 — Do You Need an ORM?]]: hand-written SQL, a query builder or an ORM — the spectrum, when teams switch, and the hybrid pattern production actually runs. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/c-sockets/02-the-core-backend/019-transactions-and-isolation-2|019 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

### Part 2: designing the API properly
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/021-listing-2|021 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/022-indexes-and-query-plans-1|022 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/023-indexes-and-query-plans-2|023 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/024-versioning-1|024 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/025-versioning-2|025 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/026-api-docs-1|026 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code. *Coming soon.*
- [[backend/frameworks/c-sockets/03-designing-the-api-properly/027-api-docs-2|027 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types. *Coming soon.*

### Part 3: who can do what
- [[backend/frameworks/c-sockets/04-who-can-do-what/028-authentication-1|028 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/029-authentication-2|029 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/030-authentication-3|030 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/031-authorization-1|031 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/032-authorization-2|032 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/033-security-1|033 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/034-security-2|034 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/035-idempotency-1|035 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/036-idempotency-2|036 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/037-testing-1|037 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port. *Coming soon.*
- [[backend/frameworks/c-sockets/04-who-can-do-what/038-testing-2|038 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions. *Coming soon.*

### Part 4: what real products need
- [[backend/frameworks/c-sockets/05-what-real-products-need/039-payments-and-webhooks-1|039 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/040-payments-and-webhooks-2|040 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/041-payments-and-webhooks-3|041 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/042-background-jobs-1|042 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/043-background-jobs-2|043 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/044-background-jobs-3|044 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/045-payments-and-webhooks-4|045 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/046-payments-and-webhooks-5|046 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/047-caching-1|047 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/048-caching-2|048 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/049-short-links-1|049 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/050-short-links-2|050 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/051-real-time-1|051 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/052-real-time-2|052 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/053-websockets-1|053 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/c-sockets/05-what-real-products-need/054-websockets-2|054 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

### Part 5: other ways to talk
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/055-graphql-1|055 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/056-graphql-2|056 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/057-grpc-1|057 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/058-grpc-2|058 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/059-mcp-server-1|059 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/060-mcp-server-2|060 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/061-mcp-in-production-1|061 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/062-mcp-in-production-2|062 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person. *Coming soon.*
- [[backend/frameworks/c-sockets/06-other-ways-to-talk/063-mcp-in-production-3|063 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did. *Coming soon.*

### Part 6: more than one service
- [[backend/frameworks/c-sockets/07-more-than-one-service/064-splitting-out-a-microservice-1|064 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/065-splitting-out-a-microservice-2|065 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/066-splitting-out-a-microservice-3|066 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/067-splitting-out-a-microservice-4|067 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/068-message-brokers-1|068 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/069-message-brokers-2|069 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/070-calling-services-safely-1|070 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/071-calling-services-safely-2|071 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/072-calling-services-safely-3|072 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/073-api-gateway|073 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/074-sagas-1|074 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/075-sagas-2|075 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/076-cqrs-1|076 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/c-sockets/07-more-than-one-service/077-cqrs-2|077 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

### Part 7: production
- [[backend/frameworks/c-sockets/08-production/078-observability-1|078 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/079-observability-2|079 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/080-observability-3|080 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/081-profiling|081 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/082-load-testing-1|082 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/083-load-testing-2|083 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/084-slos-and-chaos-1|084 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/085-slos-and-chaos-2|085 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/086-breaking-it-on-purpose-1|086 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/087-breaking-it-on-purpose-2|087 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/088-production-config-and-docker-1|088 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/089-production-config-and-docker-2|089 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/090-production-config-and-docker-3|090 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/091-scaling-out-1|091 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/092-scaling-out-2|092 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/093-read-replicas-and-partitioning-1|093 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/094-read-replicas-and-partitioning-2|094 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/095-ci-and-deployment-1|095 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/096-dns-and-tls|096 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/097-ci-and-deployment-2|097 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/098-ci-and-deployment-3|098 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/099-kubernetes-and-terraform-1|099 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/c-sockets/08-production/100-kubernetes-and-terraform-2|100 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## The honest question: should you?

**Usually no.** For a new network service C is the wrong choice, for a specific measurable reason: an HTTP parser is the most attacker-exposed code you will ever write, and C offers no mechanism to make it safe — only discipline, which doesn't survive deadlines.

Microsoft and Google both report **~70% of their CVEs are memory-safety bugs**, and Android's fell from 76% to 24% as new code moved to memory-safe languages. That's not careless programmers; it's the measured output of excellent ones over decades.

The cases where it's a real answer:
- **Embedding HTTP in an existing C codebase** — firmware, a device's config UI, a game engine's debug server. The strongest case, and it's about avoiding a second runtime rather than about HTTP
- **Extremely constrained targets** where no other toolchain exists
- **Learning** — writing one from `socket()` up teaches you more than any framework will → [[build-your-own-shit/index|Build Your Own]]

If the reason is an existing native codebase, look at [[backend/frameworks/drogon/index|C++]] first — RAII, `std::string` and a real JSON layer remove most of note 02's difficulty.

## The options

| Option | Character |
|---|---|
| **[[backend/frameworks/libmicrohttpd/index\|libmicrohttpd]]** | GNU, small, embeddable; the usual choice for adding HTTP to an existing C program |
| **[[backend/frameworks/kore/index\|Kore]]** | a full framework — TLS, routing, WebSockets, **privilege separation**. Opinionated and security-focused |
| **[[backend/frameworks/ulfius/index\|Ulfius]]** | REST-oriented, with JSON and WebSocket support |
| **[[backend/frameworks/civetweb/index\|civetweb]] / mongoose** | tiny, embeddable, popular in firmware and desktop apps |
| **raw `socket()` + `epoll`** | writing one yourself — note 01 |

## The things to know

- **You are writing the accept loop.** `socket` → `bind` → `listen` → `accept`, then `epoll` (Linux) or `kqueue` (BSD) for readiness → note 01
- **Parsing is where the bugs are.** Use `llhttp` or `picohttpparser` rather than writing one for production, and [[languages/04-c/14-debugging-and-tooling|fuzz it]] if you do → note 02
- **No string type** means every buffer needs an explicit length and bound → [[languages/04-c/07-arrays-strings-and-decay|Arrays, Strings and Decay]]
- **Lifetimes across an event loop are the hard part** — a connection's buffers must outlive the callback that queued them, and there's no ownership system to help
- **`SIGPIPE` will kill your process** when a client disconnects mid-write, unless you ignore it

## If you ship it

1. **Use llhttp or picohttpparser** — don't ship your own parser
2. **Bound every buffer**, cap every limit
3. **Compile hardened**: `-D_FORTIFY_SOURCE=2 -fstack-protector-strong -fPIE -pie -Wl,-z,relro,-z,now`
4. **Fuzz the parser**; run tests under ASan and UBSan in CI
5. **Drop privileges after `bind()`**; `chroot` and `seccomp` if you can
6. **Put a reverse proxy in front** — the highest-value single mitigation available

## Related
- [[backend/frameworks/index|frameworks/]] · [[languages/04-c/index|the C course]]
- [[networking/09-sockets-and-the-network-api|Sockets and the Network API]]
- [[backend/frameworks/axum/index|Axum]] — the direct replacement
- [[cybersecurity/04-web-security/index|Web Security]]

## About this subject

- **Not covered yet:** 96 lessons are still Coming soon.
