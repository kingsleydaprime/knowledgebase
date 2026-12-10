# FastAPI (Python Backend)

## What FastAPI is

**FastAPI is a Python framework for building JSON APIs, where your type hints become the rules.** You write a function with typed parameters, and FastAPI uses those types to read the request, check it, and write the API docs. Because one set of types does all three jobs, they can't drift apart.

**Concurrency model: ASGI, async.** One event loop runs `async def` handlers, and plain `def` handlers run in a thread pool.

## Lessons

This subject builds **one production backend** from the first lesson to the last, the FastAPI way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

**Getting set up**

- [[backend/frameworks/fastapi/01-installing-and-setting-up-fastapi|01 — Installing and Setting Up FastAPI]]: the language toolchain, an editor and curl, the `mama-put-api` project with FastAPI, and Docker with the PostgreSQL image, each with a check that it works. *Coming soon.*

**Part 1: the core backend**

- [[backend/frameworks/fastapi/02-fastapi|02 — FastAPI]]
- [[backend/frameworks/fastapi/03-routing|03 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and grouping routes. *Coming soon.*
- [[backend/frameworks/fastapi/04-middleware|04 — Middleware]]: the chain, passing a request on, why order is behaviour, and the 404 and error handlers. *Coming soon.*
- [[backend/frameworks/fastapi/05-structuring-a-fastapi-app|05 — Structuring a FastAPI App]]: feature folders, routes, services and repositories, and the app versus the server. *Coming soon.*
- [[backend/frameworks/fastapi/06-wiring-dependencies|06 — Wiring Dependencies]]: building parts from their dependencies, a composition root, and a first test with a fake. *Coming soon.*
- [[backend/frameworks/fastapi/07-validation-1|07 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type. *Coming soon.*
- [[backend/frameworks/fastapi/08-validation-2|08 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422). *Coming soon.*
- [[backend/frameworks/fastapi/09-errors-1|09 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses. *Coming soon.*
- [[backend/frameworks/fastapi/10-errors-2|10 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success. *Coming soon.*
- [[backend/frameworks/fastapi/11-data-with-postgres-1|11 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner. *Coming soon.*
- [[backend/frameworks/fastapi/12-data-with-postgres-2|12 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection. *Coming soon.*
- [[backend/frameworks/fastapi/13-data-with-postgres-3|13 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root. *Coming soon.*
- [[backend/frameworks/fastapi/14-transactions-and-isolation-1|14 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/fastapi/15-transactions-and-isolation-2|15 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

**Part 2: designing the API properly**

- [[backend/frameworks/fastapi/16-listing-1|16 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection. *Coming soon.*
- [[backend/frameworks/fastapi/17-listing-2|17 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes. *Coming soon.*
- [[backend/frameworks/fastapi/18-indexes-and-query-plans-1|18 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/fastapi/19-indexes-and-query-plans-2|19 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/fastapi/20-versioning-1|20 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways. *Coming soon.*
- [[backend/frameworks/fastapi/21-versioning-2|21 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date. *Coming soon.*
- [[backend/frameworks/fastapi/22-api-docs-1|22 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code. *Coming soon.*
- [[backend/frameworks/fastapi/23-api-docs-2|23 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types. *Coming soon.*

**Part 3: who can do what**

- [[backend/frameworks/fastapi/24-authentication-1|24 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables. *Coming soon.*
- [[backend/frameworks/fastapi/25-authentication-2|25 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service. *Coming soon.*
- [[backend/frameworks/fastapi/26-authentication-3|26 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login. *Coming soon.*
- [[backend/frameworks/fastapi/27-authorization-1|27 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes. *Coming soon.*
- [[backend/frameworks/fastapi/28-authorization-2|28 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes. *Coming soon.*
- [[backend/frameworks/fastapi/29-security-1|29 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy. *Coming soon.*
- [[backend/frameworks/fastapi/30-security-2|30 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits. *Coming soon.*
- [[backend/frameworks/fastapi/31-idempotency-1|31 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once. *Coming soon.*
- [[backend/frameworks/fastapi/32-idempotency-2|32 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction. *Coming soon.*
- [[backend/frameworks/fastapi/33-testing-1|33 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port. *Coming soon.*
- [[backend/frameworks/fastapi/34-testing-2|34 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions. *Coming soon.*

**Part 4: what real products need**

- [[backend/frameworks/fastapi/35-payments-and-webhooks-1|35 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout. *Coming soon.*
- [[backend/frameworks/fastapi/36-payments-and-webhooks-2|36 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call. *Coming soon.*
- [[backend/frameworks/fastapi/37-payments-and-webhooks-3|37 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests. *Coming soon.*
- [[backend/frameworks/fastapi/38-background-jobs-1|38 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program. *Coming soon.*
- [[backend/frameworks/fastapi/39-background-jobs-2|39 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests. *Coming soon.*
- [[backend/frameworks/fastapi/40-background-jobs-3|40 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days. *Coming soon.*
- [[backend/frameworks/fastapi/41-payments-and-webhooks-4|41 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/fastapi/42-payments-and-webhooks-5|42 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/fastapi/43-caching-1|43 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter. *Coming soon.*
- [[backend/frameworks/fastapi/44-caching-2|44 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis. *Coming soon.*
- [[backend/frameworks/fastapi/45-short-links-1|45 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/fastapi/46-short-links-2|46 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/fastapi/47-real-time-1|47 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes. *Coming soon.*
- [[backend/frameworks/fastapi/48-real-time-2|48 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream. *Coming soon.*
- [[backend/frameworks/fastapi/49-websockets-1|49 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/fastapi/50-websockets-2|50 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

**Part 5: other ways to talk**

- [[backend/frameworks/fastapi/51-graphql-1|51 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services. *Coming soon.*
- [[backend/frameworks/fastapi/52-graphql-2|52 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins. *Coming soon.*
- [[backend/frameworks/fastapi/53-grpc-1|53 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API. *Coming soon.*
- [[backend/frameworks/fastapi/54-grpc-2|54 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely. *Coming soon.*
- [[backend/frameworks/fastapi/55-mcp-server-1|55 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from. *Coming soon.*
- [[backend/frameworks/fastapi/56-mcp-server-2|56 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests. *Coming soon.*
- [[backend/frameworks/fastapi/57-mcp-in-production-1|57 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes. *Coming soon.*
- [[backend/frameworks/fastapi/58-mcp-in-production-2|58 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person. *Coming soon.*
- [[backend/frameworks/fastapi/59-mcp-in-production-3|59 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did. *Coming soon.*

**Part 6: more than one service**

- [[backend/frameworks/fastapi/60-splitting-out-a-microservice-1|60 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events. *Coming soon.*
- [[backend/frameworks/fastapi/61-splitting-out-a-microservice-2|61 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once. *Coming soon.*
- [[backend/frameworks/fastapi/62-splitting-out-a-microservice-3|62 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself. *Coming soon.*
- [[backend/frameworks/fastapi/63-splitting-out-a-microservice-4|63 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback. *Coming soon.*
- [[backend/frameworks/fastapi/64-message-brokers-1|64 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/fastapi/65-message-brokers-2|65 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/fastapi/66-calling-services-safely-1|66 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/fastapi/67-calling-services-safely-2|67 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/fastapi/68-calling-services-safely-3|68 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/fastapi/69-api-gateway|69 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/fastapi/70-sagas-1|70 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/fastapi/71-sagas-2|71 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/fastapi/72-cqrs-1|72 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/fastapi/73-cqrs-2|73 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

**Part 7: production**

- [[backend/frameworks/fastapi/74-observability-1|74 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/fastapi/75-observability-2|75 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/fastapi/76-observability-3|76 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/fastapi/77-profiling|77 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/fastapi/78-load-testing-1|78 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/fastapi/79-load-testing-2|79 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/fastapi/80-slos-and-chaos-1|80 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/fastapi/81-slos-and-chaos-2|81 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/fastapi/82-breaking-it-on-purpose-1|82 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/fastapi/83-breaking-it-on-purpose-2|83 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/fastapi/84-production-config-and-docker-1|84 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/fastapi/85-production-config-and-docker-2|85 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/fastapi/86-production-config-and-docker-3|86 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/fastapi/87-scaling-out-1|87 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/fastapi/88-scaling-out-2|88 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/fastapi/89-read-replicas-and-partitioning-1|89 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/fastapi/90-read-replicas-and-partitioning-2|90 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/fastapi/91-ci-and-deployment-1|91 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/fastapi/92-dns-and-tls|92 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/fastapi/93-ci-and-deployment-2|93 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/fastapi/94-ci-and-deployment-3|94 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/fastapi/95-kubernetes-and-terraform-1|95 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/fastapi/96-kubernetes-and-terraform-2|96 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## What to know
- **`async def` with a blocking call inside freezes every concurrent request.** Use plain `def` and let the thread pool handle it.
- **Pydantic parses rather than validates.** This is where type hints stop being advice and start being enforced.
- **It gives you no service layer.** The layering is yours → [[backend/04-structuring-a-backend/index|structuring a backend]].

**Read this first:** [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|Runtime & Concurrency Models]], then [[languages/06-python/12-concurrency-and-the-gil|the GIL note]]. The split between WSGI (blocking) and ASGI (async) decides how a Python framework scales, how you deploy it, and which libraries you can use.

## Related
- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/django/index|Django]] · [[backend/frameworks/flask/index|Flask]] — the other two Python options
- [[languages/06-python/index|Python]] — the language
- [[ai-engineering/index|AI engineer]] — why FastAPI dominates model serving

## About this subject

Built August 2026. `[reference]`: there is no Python backend in projects/ yet, so the judgements here are read rather than earned. Until November 2026 FastAPI, Django and Flask shared one subject, "Python Backends". Choosing between them is now in [[backend/frameworks/index|the frameworks index]].
