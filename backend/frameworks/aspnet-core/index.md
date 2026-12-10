# ASP.NET Core (C# Backend)

## What ASP.NET Core is

**ASP.NET Core is Microsoft's framework for building websites and APIs in C#.** It is one of the fastest mainstream frameworks, and many companies use it.

Built August 2026 as reference notes.

Minimal APIs and MVC are two styles *within* ASP.NET Core, not competing frameworks, so they share this one subject.

> **The one idea:** ASP.NET Core is **batteries-included but unopinionated about structure.** DI, configuration, logging, health checks, rate limiting and OpenAPI are in the box; **layering, boundaries and where your business logic lives are entirely yours** → [[backend/04-structuring-a-backend/index|structuring a backend]].

## Lessons

This subject builds **one production backend** from the first lesson to the last, the ASP.NET Core way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson. A link means a lesson already covers it, at least in part; the rest are still to write.

**Getting set up**

- [[backend/frameworks/aspnet-core/01-installing-and-setting-up-aspnet-core|01 — Installing and Setting Up ASP.NET Core]]: the language toolchain, an editor and curl, the `mama-put-api` project with ASP.NET Core, and Docker with the PostgreSQL image, each with a check that it works. *Coming soon.*

**Part 1: the core backend**

- [[backend/frameworks/aspnet-core/02-aspnet-core-and-the-pipeline|02 — ASP.NET Core and the Pipeline]]
- [[backend/frameworks/aspnet-core/03-routing|03 — Routing]]: REST resources, methods, path parameters, query parameters, bodies, status codes and grouping routes. *Coming soon.*
- [[backend/frameworks/aspnet-core/04-minimal-apis-and-mvc|04 — Minimal APIs and MVC]]
- [[backend/frameworks/aspnet-core/05-middleware|05 — Middleware]]: the chain, passing a request on, why order is behaviour, and the 404 and error handlers. *Coming soon.*
- [[backend/frameworks/aspnet-core/06-structuring-an-aspnet-core-app|06 — Structuring an ASP.NET Core App]]: feature folders, routes, services and repositories, and the app versus the server. *Coming soon.*
- [[backend/frameworks/aspnet-core/07-wiring-dependencies|07 — Wiring Dependencies]]: building parts from their dependencies, a composition root, and a first test with a fake. *Coming soon.*
- [[backend/frameworks/aspnet-core/08-validation-1|08 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type. *Coming soon.*
- [[backend/frameworks/aspnet-core/09-validation-2|09 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422). *Coming soon.*
- [[backend/frameworks/aspnet-core/10-errors-1|10 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses. *Coming soon.*
- [[backend/frameworks/aspnet-core/11-errors-2|11 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success. *Coming soon.*
- [[backend/frameworks/aspnet-core/12-data-with-postgres-1|12 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner. *Coming soon.*
- [[backend/frameworks/aspnet-core/13-data-with-postgres-2|13 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection. *Coming soon.*
- [[backend/frameworks/aspnet-core/14-data-with-postgres-3|14 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root. *Coming soon.*
- [[backend/frameworks/aspnet-core/15-data-access|15 — Data Access]]
- [[backend/frameworks/aspnet-core/16-transactions-and-isolation-1|16 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/aspnet-core/17-transactions-and-isolation-2|17 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

**Part 2: designing the API properly**

- [[backend/frameworks/aspnet-core/18-listing-1|18 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection. *Coming soon.*
- [[backend/frameworks/aspnet-core/19-listing-2|19 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes. *Coming soon.*
- [[backend/frameworks/aspnet-core/20-indexes-and-query-plans-1|20 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/aspnet-core/21-indexes-and-query-plans-2|21 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/aspnet-core/22-versioning-1|22 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways. *Coming soon.*
- [[backend/frameworks/aspnet-core/23-versioning-2|23 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date. *Coming soon.*
- [[backend/frameworks/aspnet-core/24-api-docs-1|24 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code. *Coming soon.*
- [[backend/frameworks/aspnet-core/25-api-docs-2|25 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types. *Coming soon.*

**Part 3: who can do what**

- [[backend/frameworks/aspnet-core/26-authentication-1|26 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables. *Coming soon.*
- [[backend/frameworks/aspnet-core/27-authentication-2|27 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service. *Coming soon.*
- [[backend/frameworks/aspnet-core/28-authentication-3|28 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login. *Coming soon.*
- [[backend/frameworks/aspnet-core/29-authorization-1|29 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes. *Coming soon.*
- [[backend/frameworks/aspnet-core/30-authorization-2|30 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes. *Coming soon.*
- [[backend/frameworks/aspnet-core/31-security-1|31 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy. *Coming soon.*
- [[backend/frameworks/aspnet-core/32-security-2|32 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits. *Coming soon.*
- [[backend/frameworks/aspnet-core/33-idempotency-1|33 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once. *Coming soon.*
- [[backend/frameworks/aspnet-core/34-idempotency-2|34 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction. *Coming soon.*
- [[backend/frameworks/aspnet-core/35-testing-1|35 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port. *Coming soon.*
- [[backend/frameworks/aspnet-core/36-testing-2|36 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions. *Coming soon.*
- [[backend/frameworks/aspnet-core/37-testing-and-production|37 — Testing and Production]]

**Part 4: what real products need**

- [[backend/frameworks/aspnet-core/38-payments-and-webhooks-1|38 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout. *Coming soon.*
- [[backend/frameworks/aspnet-core/39-payments-and-webhooks-2|39 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call. *Coming soon.*
- [[backend/frameworks/aspnet-core/40-payments-and-webhooks-3|40 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests. *Coming soon.*
- [[backend/frameworks/aspnet-core/41-background-jobs-1|41 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program. *Coming soon.*
- [[backend/frameworks/aspnet-core/42-background-jobs-2|42 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests. *Coming soon.*
- [[backend/frameworks/aspnet-core/43-background-jobs-3|43 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days. *Coming soon.*
- [[backend/frameworks/aspnet-core/44-payments-and-webhooks-4|44 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/aspnet-core/45-payments-and-webhooks-5|45 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/aspnet-core/46-caching-1|46 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter. *Coming soon.*
- [[backend/frameworks/aspnet-core/47-caching-2|47 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis. *Coming soon.*
- [[backend/frameworks/aspnet-core/48-short-links-1|48 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/aspnet-core/49-short-links-2|49 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/aspnet-core/50-real-time-1|50 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes. *Coming soon.*
- [[backend/frameworks/aspnet-core/51-real-time-2|51 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream. *Coming soon.*
- [[backend/frameworks/aspnet-core/52-websockets-1|52 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/aspnet-core/53-websockets-2|53 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

**Part 5: other ways to talk**

- [[backend/frameworks/aspnet-core/54-graphql-1|54 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services. *Coming soon.*
- [[backend/frameworks/aspnet-core/55-graphql-2|55 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins. *Coming soon.*
- [[backend/frameworks/aspnet-core/56-grpc-1|56 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API. *Coming soon.*
- [[backend/frameworks/aspnet-core/57-grpc-2|57 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely. *Coming soon.*
- [[backend/frameworks/aspnet-core/58-mcp-server-1|58 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from. *Coming soon.*
- [[backend/frameworks/aspnet-core/59-mcp-server-2|59 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests. *Coming soon.*
- [[backend/frameworks/aspnet-core/60-mcp-in-production-1|60 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes. *Coming soon.*
- [[backend/frameworks/aspnet-core/61-mcp-in-production-2|61 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person. *Coming soon.*
- [[backend/frameworks/aspnet-core/62-mcp-in-production-3|62 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did. *Coming soon.*

**Part 6: more than one service**

- [[backend/frameworks/aspnet-core/63-splitting-out-a-microservice-1|63 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events. *Coming soon.*
- [[backend/frameworks/aspnet-core/64-splitting-out-a-microservice-2|64 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once. *Coming soon.*
- [[backend/frameworks/aspnet-core/65-splitting-out-a-microservice-3|65 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself. *Coming soon.*
- [[backend/frameworks/aspnet-core/66-splitting-out-a-microservice-4|66 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback. *Coming soon.*
- [[backend/frameworks/aspnet-core/67-message-brokers-1|67 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/aspnet-core/68-message-brokers-2|68 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/aspnet-core/69-calling-services-safely-1|69 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off. *Coming soon.*
- [[backend/frameworks/aspnet-core/70-calling-services-safely-2|70 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack. *Coming soon.*
- [[backend/frameworks/aspnet-core/71-calling-services-safely-3|71 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose. *Coming soon.*
- [[backend/frameworks/aspnet-core/72-api-gateway|72 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/aspnet-core/73-sagas-1|73 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/aspnet-core/74-sagas-2|74 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/aspnet-core/75-cqrs-1|75 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/aspnet-core/76-cqrs-2|76 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

**Part 7: production**

- [[backend/frameworks/aspnet-core/77-observability-1|77 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events. *Coming soon.*
- [[backend/frameworks/aspnet-core/78-observability-2|78 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages. *Coming soon.*
- [[backend/frameworks/aspnet-core/79-observability-3|79 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel. *Coming soon.*
- [[backend/frameworks/aspnet-core/80-profiling|80 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/aspnet-core/81-load-testing-1|81 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/aspnet-core/82-load-testing-2|82 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/aspnet-core/83-slos-and-chaos-1|83 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/aspnet-core/84-slos-and-chaos-2|84 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/aspnet-core/85-breaking-it-on-purpose-1|85 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/aspnet-core/86-breaking-it-on-purpose-2|86 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/aspnet-core/87-production-config-and-docker-1|87 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown. *Coming soon.*
- [[backend/frameworks/aspnet-core/88-production-config-and-docker-2|88 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image. *Coming soon.*
- [[backend/frameworks/aspnet-core/89-production-config-and-docker-3|89 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open. *Coming soon.*
- [[backend/frameworks/aspnet-core/90-scaling-out-1|90 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/aspnet-core/91-scaling-out-2|91 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/aspnet-core/92-read-replicas-and-partitioning-1|92 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/aspnet-core/93-read-replicas-and-partitioning-2|93 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/aspnet-core/94-ci-and-deployment-1|94 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit. *Coming soon.*
- [[backend/frameworks/aspnet-core/95-dns-and-tls|95 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/aspnet-core/96-ci-and-deployment-2|96 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/aspnet-core/97-ci-and-deployment-3|97 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/aspnet-core/98-kubernetes-and-terraform-1|98 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/aspnet-core/99-kubernetes-and-terraform-2|99 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## The things worth carrying

1. **Register before `Build()`, compose after.** Two phases, and mixing them is the first thing to go wrong → [[backend/frameworks/aspnet-core/02-aspnet-core-and-the-pipeline|01]]
2. **Middleware order *is* behaviour** — `UseAuthorization` before `UseAuthentication` makes every request anonymous, silently → [[backend/frameworks/aspnet-core/02-aspnet-core-and-the-pipeline|01]]
3. **A scoped service injected into middleware or a singleton is captured forever** → [[backend/frameworks/aspnet-core/02-aspnet-core-and-the-pipeline|01]]
4. **Use `IHttpClientFactory`.** A new `HttpClient` per request exhausts sockets; a static one misses DNS changes → [[backend/frameworks/aspnet-core/02-aspnet-core-and-the-pipeline|01]]
5. **Route constraints match; they don't validate.** `{id:int}` gives a 404, not a 400 → [[backend/frameworks/aspnet-core/04-minimal-apis-and-mvc|02]]
6. **Minimal APIs scale fine — but *you* impose the structure**, or you get a 900-line `Program.cs` → [[backend/frameworks/aspnet-core/04-minimal-apis-and-mvc|02]]
7. **`.ToList()` in the wrong place moves the filter out of SQL** and loads the table → [[backend/frameworks/aspnet-core/15-data-access|03]]
8. **`Include` or you have an N+1.** Watch the query count, not the wall clock → [[backend/frameworks/aspnet-core/15-data-access|03]]
9. **`AsNoTracking` on read-only queries is free performance** → [[backend/frameworks/aspnet-core/15-data-access|03]]
10. **Read generated migrations. A rename can be detected as drop-and-create** → [[backend/frameworks/aspnet-core/15-data-access|03]]
11. **`HasPrecision` on money.** Floating-point currency is a bug at the schema level → [[backend/frameworks/aspnet-core/15-data-access|03]]
12. **Test against a real database in Testcontainers**, not the In-Memory provider — which passes tests that fail against real SQL → [[backend/frameworks/aspnet-core/37-testing-and-production|04]]
13. **Liveness and readiness are different questions.** A database check in liveness restarts pods over a blip → [[backend/frameworks/aspnet-core/37-testing-and-production|04]]

## How it compares

| | ASP.NET Core | [[backend/frameworks/fastapi/02-fastapi\|FastAPI]] | [[backend/frameworks/spring-boot/index\|Spring Boot]] | [[backend/frameworks/express/index\|Express]] |
|---|---|---|---|---|
| **DI** | **Built in** | `Depends()` | Built in | Manual |
| **Validation** | DataAnnotations / FluentValidation | **Pydantic — same model as the schema** | Bean Validation | Manual (zod) |
| **OpenAPI** | Generated from types + attributes | **Derived from the validator — cannot drift** | Add-on | Add-on |
| **Concurrency** | **async, thread pool** | ASGI event loop | Virtual threads (21+) | Event loop |
| **Structure** | **Yours** | Yours | Prescribed-ish | Yours |

**The comparison worth internalising is the OpenAPI row.** FastAPI derives the schema from the *same* Pydantic model that validates, so documentation and behaviour cannot diverge. ASP.NET Core generates the schema from types and attributes while validation may live in a separate FluentValidation class — **so drift is possible**, and it's a genuine structural difference rather than a maturity gap.

## The honest note

**`[reference]`** — no ASP.NET Core in this vault's projects/; the backend work here is Node/Nest and Java/Spring.

**What would close the gap:**

1. **`dotnet new webapi`, one endpoint, EF Core against Postgres in Testcontainers.** An afternoon, and it makes all four notes concrete
2. **Cause the N+1 deliberately**, see it in the SQL log, fix it with `Include`, record the query counts
3. **Reverse `UseAuthentication` and `UseAuthorization`** and watch every request become anonymous with no error. **Note 01's central claim, verified in a minute**
4. **Write one `WebApplicationFactory` test** — it's the feature most worth stealing conceptually even if you work in another stack

**What's missing:** authentication and authorization in depth (JWT, cookies, policies, Identity), SignalR and WebSockets, background services and hosted workers, Blazor, gRPC, output caching, and YARP.

## Related
- [[languages/07-csharp/index|the C# course]] — the language, per [[languages/index|the rule]]
- [[backend/frameworks/index|frameworks/]] · [[backend/index|the backend course]]
