# Drogon (C++ Backend)

## What Drogon is

**Drogon is the most complete web framework for C++: routing, an ORM, WebSockets and coroutines in one package.** People write C++ backends for services that must be very fast, like trading systems and game servers, and Drogon is the usual choice for a real application. This subject also holds the lessons that are true of any C++ backend, such as JSON and when to choose C++ at all.

**Concurrency model: usually an async event loop, sometimes a thread pool.** C++ has no runtime, so the framework brings one — nearly always [asio](https://think-async.com/Asio/) underneath, which is the de facto standard async I/O library and the basis of the long-proposed `std::net`. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]]

Assumes [[languages/05-cpp/index|the C++ course]].

> **The thing that most changes C++ web work: coroutines.** The callback-based API — two callbacks per async operation, nesting one level per chained call — is why C++ web development felt archaic. `co_await` turns it into linear code with one `try/catch`, and it removes an entire class of dangling-capture bugs because locals live in the coroutine frame. If you're writing C++ on the server today, use the coroutine API.

## What you'll be able to do

By the end of this subject you will be able to:

- build Mama Put's food-ordering backend in Drogon, from a first server to deployment;
- design its REST API, and add GraphQL, an MCP server, payments, webhooks, background jobs and caching;
- run a second notification service reached over gRPC and events;
- test it, watch it with logs and metrics, put it in Docker and deploy it.

## Lessons

This subject builds **one production backend** from the first lesson to the last, the Drogon way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

### Getting set up
- [[backend/frameworks/drogon/01-getting-set-up/000-introduction|000 — Introduction to Drogon]]: what Drogon is, why a fast C++ backend would choose it, and the planned route of this subject.
- [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|001 — Installing and Setting Up Drogon]]: the language toolchain, an editor and curl, the `mama-put-api` project with Drogon, and Docker with the PostgreSQL image, each with a check that it works.

### Part 1: the core backend
- [[backend/frameworks/drogon/02-the-core-backend/002-drogon|002 — Drogon and the C++ Landscape]]
- [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|003 — When to Choose C++]]
- [[backend/frameworks/drogon/02-the-core-backend/004-routing|004 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and grouping routes.
- [[backend/frameworks/drogon/02-the-core-backend/005-middleware|005 — Middleware]]: the chain, passing a request on, why order is behaviour, and the 404 and error handlers.
- [[backend/frameworks/drogon/02-the-core-backend/006-structuring-a-drogon-app|006 — Structuring a Drogon App]]: feature folders, routes, services and repositories, and the app versus the server.
- [[backend/frameworks/drogon/02-the-core-backend/007-wiring-dependencies|007 — Wiring Dependencies]]: building parts from their dependencies, a composition root, and a first test with a fake.
- [[backend/frameworks/drogon/02-the-core-backend/008-validation-1|008 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type.
- [[backend/frameworks/drogon/02-the-core-backend/009-validation-2|009 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422).
- [[backend/frameworks/drogon/02-the-core-backend/010-errors-1|010 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses.
- [[backend/frameworks/drogon/02-the-core-backend/011-errors-2|011 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success.
- [[backend/frameworks/drogon/02-the-core-backend/012-json-and-serialisation|012 — JSON and Serialisation]]
- [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|013 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner.
- [[backend/frameworks/drogon/02-the-core-backend/014-data-with-postgres-2|014 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection. *Coming soon.*
- [[backend/frameworks/drogon/02-the-core-backend/015-data-with-postgres-3|015 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root. *Coming soon.*
- [[backend/frameworks/drogon/02-the-core-backend/016-do-you-need-an-orm|016 — Do You Need an ORM?]]: hand-written SQL, a query builder or an ORM — the spectrum, when teams switch, and the hybrid pattern production actually runs. *Coming soon.*
- [[backend/frameworks/drogon/02-the-core-backend/017-database-and-production|017 — Database and Production]]
- [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|018 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/drogon/02-the-core-backend/019-transactions-and-isolation-2|019 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

### Part 2: designing the API properly
- [[backend/frameworks/drogon/03-designing-the-api-properly/020-listing-1|020 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/021-listing-2|021 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/022-indexes-and-query-plans-1|022 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/023-indexes-and-query-plans-2|023 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/024-versioning-1|024 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/025-versioning-2|025 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/026-api-docs-1|026 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code. *Coming soon.*
- [[backend/frameworks/drogon/03-designing-the-api-properly/027-api-docs-2|027 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types. *Coming soon.*

### Part 3: who can do what
- [[backend/frameworks/drogon/04-who-can-do-what/028-authentication-1|028 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/029-authentication-2|029 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/030-authentication-3|030 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/031-authorization-1|031 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/032-authorization-2|032 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/033-security-1|033 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/034-security-2|034 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/035-idempotency-1|035 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/036-idempotency-2|036 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/037-testing-1|037 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port. *Coming soon.*
- [[backend/frameworks/drogon/04-who-can-do-what/038-testing-2|038 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions. *Coming soon.*

### Part 4: what real products need
- [[backend/frameworks/drogon/05-what-real-products-need/039-payments-and-webhooks-1|039 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/040-payments-and-webhooks-2|040 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/041-payments-and-webhooks-3|041 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/042-background-jobs-1|042 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/043-background-jobs-2|043 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/044-background-jobs-3|044 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/045-payments-and-webhooks-4|045 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/046-payments-and-webhooks-5|046 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/047-caching-1|047 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/048-caching-2|048 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/049-short-links-1|049 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/050-short-links-2|050 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/051-real-time-1|051 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/052-real-time-2|052 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/053-websockets-1|053 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/drogon/05-what-real-products-need/054-websockets-2|054 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

### Part 5: other ways to talk
- [[backend/frameworks/drogon/06-other-ways-to-talk/055-graphql-1|055 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/056-graphql-2|056 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/057-grpc-1|057 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/058-grpc-2|058 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/059-mcp-server-1|059 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/060-mcp-server-2|060 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/061-mcp-in-production-1|061 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/062-mcp-in-production-2|062 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person. *Coming soon.*
- [[backend/frameworks/drogon/06-other-ways-to-talk/063-mcp-in-production-3|063 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did. *Coming soon.*

### Part 6: more than one service
- [[backend/frameworks/drogon/07-more-than-one-service/064-splitting-out-a-microservice-1|064 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/065-splitting-out-a-microservice-2|065 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/066-splitting-out-a-microservice-3|066 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/067-splitting-out-a-microservice-4|067 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/068-message-brokers-1|068 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/069-message-brokers-2|069 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/070-calling-services-safely-1|070 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/071-calling-services-safely-2|071 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/072-calling-services-safely-3|072 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/073-api-gateway|073 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/074-sagas-1|074 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/075-sagas-2|075 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/076-cqrs-1|076 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/drogon/07-more-than-one-service/077-cqrs-2|077 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

### Part 7: production
- [[backend/frameworks/drogon/08-production/078-observability-1|078 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/drogon/08-production/079-observability-2|079 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/drogon/08-production/080-observability-3|080 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/drogon/08-production/081-profiling|081 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/drogon/08-production/082-load-testing-1|082 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/drogon/08-production/083-load-testing-2|083 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/drogon/08-production/084-slos-and-chaos-1|084 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/drogon/08-production/085-slos-and-chaos-2|085 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/drogon/08-production/086-breaking-it-on-purpose-1|086 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/drogon/08-production/087-breaking-it-on-purpose-2|087 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/drogon/08-production/088-production-config-and-docker-1|088 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/drogon/08-production/089-production-config-and-docker-2|089 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/drogon/08-production/090-production-config-and-docker-3|090 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/drogon/08-production/091-scaling-out-1|091 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/drogon/08-production/092-scaling-out-2|092 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/drogon/08-production/093-read-replicas-and-partitioning-1|093 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/drogon/08-production/094-read-replicas-and-partitioning-2|094 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/drogon/08-production/095-ci-and-deployment-1|095 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/drogon/08-production/096-dns-and-tls|096 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/drogon/08-production/097-ci-and-deployment-2|097 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/drogon/08-production/098-ci-and-deployment-3|098 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/drogon/08-production/099-kubernetes-and-terraform-1|099 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/drogon/08-production/100-kubernetes-and-terraform-2|100 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## The options

| Option | Character |
|---|---|
| **Drogon** | the most complete: HTTP/1.1+2, WebSockets, ORM, templates, **coroutines**. The usual first choice |
| **[[backend/frameworks/crow/index\|Crow]]** | header-only, Flask-like routing. Small and pleasant for embedding |
| **oat++** | zero-dependency, API-documentation-first, aimed at microservices |
| **Pistache** | modern C++ REST framework, Linux-focused |
| **[[backend/frameworks/boost-beast/index\|Boost.Beast]]** | not a framework — HTTP/WebSocket *primitives* on asio. What you build on when you want control |
| **cpp-httplib** | single header, blocking, genuinely tiny. Great for a test server or a tool |

## What's genuinely different here

**RAII transactions.** An exception or early return destroys the transaction object, which rolls back. No `defer`, no `finally` — the same property Rust has, and one of the pleasant parts of C++ database work.

**`std::string_view` and `std::span` for zero-copy parsing** — a pointer and a length into the buffer that already exists.

**Strands instead of mutexes.** asio serialises related handlers without locking, which composes better with async operations than a mutex does.

## What it costs

- **No reflection.** Every struct-to-JSON mapping is hand-written or macro-listed. This is the single biggest ergonomic gap versus every other stack here, and it's felt on every endpoint. C++26 reflection fixes it; it isn't usable yet
- **Lifetime across async boundaries.** A lambda capturing by reference in a handler that returns immediately is a use-after-free with no warning. `shared_from_this` is the pattern; coroutines mostly remove the problem
- **No shared async vocabulary.** `drogon::Task`, `asio::awaitable` and `cppcoro::task` don't interoperate — C++ standardised the coroutine *mechanism* without a common awaitable type
- **~100MB container images**, because the binary is dynamically linked against libstdc++, libssl, libpq and friends
- **Timeouts are something you build.** They aren't defaults in asio

## The honest position

**C++ on the server is defensible far more often than [[backend/frameworks/c-sockets/index|C]]** — RAII and containers remove the easy memory bugs while keeping the performance. It is still not memory-safe.

**For a new standalone service with no existing C++ and no C++-only libraries, [[backend/frameworks/axum/index|Rust]] is the better choice** — same performance, guarantees instead of discipline, and a much better web ecosystem. Or [[backend/frameworks/net-http/index|Go]], which wins decisively on everything except raw performance and footprint.

**Where C++ is right:** the process is already C++ (a game server, a trading system, a simulation engine needing an admin API), or the domain libraries are C++ (vision, numerics, physics, codecs). Its niche on the server is **extending, not starting**. [[backend/frameworks/drogon/02-the-core-backend/003-when-to-choose-cpp|When to Choose C++]] argues this properly.

## Related
- [[backend/frameworks/index|frameworks/]] · [[languages/05-cpp/index|the C++ course]]
- [[backend/frameworks/c-sockets/index|Sockets and epoll]] — the layer below
- [[backend/frameworks/axum/index|Axum]] — the same niche, with guarantees
- [[networking/09-sockets-and-the-network-api|Sockets and the Network API]]

## About this subject

- **Not covered yet:** 86 lessons are still Coming soon.
