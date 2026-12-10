# net/http (Go Backend)

## What net/http is

**`net/http` is the package that comes with Go for writing web servers, and in Go it is often all you need.** Go was made for network servers, so its standard library has a production-grade HTTP server and router built in. This subject builds a full production backend on it, and adds only small, focused packages where the standard library really has nothing (a Postgres driver, JWTs, Redis).

## What you'll build

The whole subject builds **one** app, a step at a time: **Mama Put API**, the backend for a roadside food seller whose customers now order on their phones. It's the same app the [[backend/frameworks/express/index|Express]] subject builds, written the Go way.

It starts as a server that answers "Mama Put is open!". By the last lesson it's a production system:

1. A main API with a menu, orders, customer accounts and kitchen-staff roles, stored in PostgreSQL.
2. A well-designed API: one response shape everywhere, pagination, filtering, searching, sorting and field selection, two versions running side by side, and OpenAPI docs.
3. Payments through Paystack, webhooks in and out, idempotency so nothing happens twice, background jobs, Redis caching, and a kitchen screen that shows new orders live.
4. The same data offered over **GraphQL**, and as an **MCP server** so AI assistants can browse the menu and order for a customer, and a **second service** for notifications that the main API talks to over events and **gRPC**.
5. Tests at every level, logs, metrics and tracing across both services, Docker for the whole system, and automatic deployment when you push.

Every lesson ends with **your project so far** (the folder tree and what each file holds) and explains **the Go it used**, so you don't need to know the language well before you start.

## Lessons

**Getting set up**

- [[backend/frameworks/net-http/01-installing-and-setting-up-net-http|01 — Installing and Setting Up net/http]]: the language toolchain, an editor and curl, the `mama-put-api` project with net/http, and Docker with the PostgreSQL image, each with a check that it works. *Coming soon.*

**Part 1: the core backend**

- [[backend/frameworks/net-http/02-what-net-http-is-and-a-first-server|02 — What net/http Is, and Your First Server]]: a Go module, the `Handler` interface, writing status, headers and body in order, and why `ListenAndServe` has no timeouts.
- [[backend/frameworks/net-http/03-routing|03 — Routing]]: Go 1.22 patterns, path values, query values, bodies, status codes, which pattern wins, and a mutex proved with the race detector.
- [[backend/frameworks/net-http/04-middleware|04 — Middleware]]: `func(Handler) Handler`, logging with a status recorder, catching panics, a staff key, and why order is behaviour.
- [[backend/frameworks/net-http/05-structuring-a-go-service|05 — Structuring a Go Service]]: `cmd/` and `internal/`, feature packages, handlers as methods, sentinel errors, and the one-way import rule.
- [[backend/frameworks/net-http/06-wiring-dependencies|06 — Wiring Dependencies]]: interfaces declared by the user, a clock as a dependency, `run` as the composition root, and the first table-driven tests.
- [[backend/frameworks/net-http/07-validation-1|07 — Input Validation 1: Describing Good Input]]: describing good input, stripping unknown fields, coercing URL text, and one schema giving one type.
- [[backend/frameworks/net-http/08-validation-2|08 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422).
- [[backend/frameworks/net-http/09-errors-1|09 — Errors and Structured Responses 1: One Shape, in Business Words]]: the `{ data, meta }` envelope, problem details, and services that raise app errors with kinds instead of statuses.
- [[backend/frameworks/net-http/10-errors-2|10 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success.
- [[backend/frameworks/net-http/11-data-with-postgres-1|11 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner.
- [[backend/frameworks/net-http/12-data-with-postgres-2|12 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection.
- [[backend/frameworks/net-http/13-data-with-postgres-3|13 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root.
- [[backend/frameworks/net-http/14-transactions-and-isolation-1|14 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot. *Coming soon.*
- [[backend/frameworks/net-http/15-transactions-and-isolation-2|15 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order. *Coming soon.*

**Part 2: designing the API properly**

- [[backend/frameworks/net-http/16-listing-1|16 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection.
- [[backend/frameworks/net-http/17-listing-2|17 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes.
- [[backend/frameworks/net-http/18-indexes-and-query-plans-1|18 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order. *Coming soon.*
- [[backend/frameworks/net-http/19-indexes-and-query-plans-2|19 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search. *Coming soon.*
- [[backend/frameworks/net-http/20-versioning-1|20 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways.
- [[backend/frameworks/net-http/21-versioning-2|21 — Versioning 2: Running Two Versions and Retiring One]]: a router per version, the header way with `Vary`, and deprecating v1 with a sunset date.
- [[backend/frameworks/net-http/22-api-docs-1|22 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas that describe themselves, response schemas that type the presenters, and JSON Schema from the code.
- [[backend/frameworks/net-http/23-api-docs-2|23 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document, Swagger UI for both versions, committed spec files, linting, and client types.

**Part 3: who can do what**

- [[backend/frameworks/net-http/24-authentication-1|24 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables.
- [[backend/frameworks/net-http/25-authentication-2|25 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service.
- [[backend/frameworks/net-http/26-authentication-3|26 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login.
- [[backend/frameworks/net-http/27-authorization-1|27 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes.
- [[backend/frameworks/net-http/28-authorization-2|28 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes.
- [[backend/frameworks/net-http/29-security-1|29 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy.
- [[backend/frameworks/net-http/30-security-2|30 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits.
- [[backend/frameworks/net-http/31-idempotency-1|31 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once.
- [[backend/frameworks/net-http/32-idempotency-2|32 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction.
- [[backend/frameworks/net-http/33-testing-1|33 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port.
- [[backend/frameworks/net-http/34-testing-2|34 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions.

**Part 4: what real products need**

- [[backend/frameworks/net-http/35-payments-and-webhooks-1|35 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout.
- [[backend/frameworks/net-http/36-payments-and-webhooks-2|36 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call.
- [[backend/frameworks/net-http/37-payments-and-webhooks-3|37 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests.
- [[backend/frameworks/net-http/38-background-jobs-1|38 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program.
- [[backend/frameworks/net-http/39-background-jobs-2|39 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests.
- [[backend/frameworks/net-http/40-background-jobs-3|40 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days.
- [[backend/frameworks/net-http/41-payments-and-webhooks-4|41 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/net-http/42-payments-and-webhooks-5|42 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/net-http/43-caching-1|43 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter.
- [[backend/frameworks/net-http/44-caching-2|44 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis.
- [[backend/frameworks/net-http/45-short-links-1|45 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/net-http/46-short-links-2|46 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/net-http/47-real-time-1|47 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes.
- [[backend/frameworks/net-http/48-real-time-2|48 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream.
- [[backend/frameworks/net-http/49-websockets-1|49 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/net-http/50-websockets-2|50 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

**Part 5: other ways to talk**

- [[backend/frameworks/net-http/51-graphql-1|51 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services.
- [[backend/frameworks/net-http/52-graphql-2|52 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins.
- [[backend/frameworks/net-http/53-grpc-1|53 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API.
- [[backend/frameworks/net-http/54-grpc-2|54 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely.
- [[backend/frameworks/net-http/55-mcp-server-1|55 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from.
- [[backend/frameworks/net-http/56-mcp-server-2|56 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests.
- [[backend/frameworks/net-http/57-mcp-in-production-1|57 — MCP in Production 1: Logging In as the Person]]: OAuth for MCP, token checks, a customer-only actor, and scopes.
- [[backend/frameworks/net-http/58-mcp-in-production-2|58 — MCP in Production 2: No Spending on a Guess]]: quotes, confirmation through elicitation, and payment kept with the person.
- [[backend/frameworks/net-http/59-mcp-in-production-3|59 — MCP in Production 3: Prompt Injection, Limits and an Audit Trail]]: blast radius, per-user limits, a daily cap, and a record of what the AI did.

**Part 6: more than one service**

- [[backend/frameworks/net-http/60-splitting-out-a-microservice-1|60 — Splitting Out a Microservice 1: Where to Cut]]: when to split at all, a good first service, a monorepo, private databases, and designing events.
- [[backend/frameworks/net-http/61-splitting-out-a-microservice-2|61 — Splitting Out a Microservice 2: The Outbox and the Relay]]: events written in the same transaction as the change, and a relay that publishes them at least once.
- [[backend/frameworks/net-http/62-splitting-out-a-microservice-3|62 — Splitting Out a Microservice 3: Consumers and the Notifications Service]]: Redis Streams consumer groups, acks and stuck messages, and the notifications service itself.
- [[backend/frameworks/net-http/63-splitting-out-a-microservice-4|63 — Splitting Out a Microservice 4: A Notification Platform]]: versioned templates, channels per customer, quiet hours, marketing limits, and delivery receipts with fallback.
- [[backend/frameworks/net-http/64-message-brokers-1|64 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/net-http/65-message-brokers-2|65 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/net-http/66-calling-services-safely-1|66 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off.
- [[backend/frameworks/net-http/67-calling-services-safely-2|67 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack.
- [[backend/frameworks/net-http/68-calling-services-safely-3|68 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens, scopes per call, TLS, and testing failure on purpose.
- [[backend/frameworks/net-http/69-api-gateway|69 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/net-http/70-sagas-1|70 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/net-http/71-sagas-2|71 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/net-http/72-cqrs-1|72 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/net-http/73-cqrs-2|73 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

**Part 7: production**

- [[backend/frameworks/net-http/74-observability-1|74 — Observability 1: Logs You Can Search]]: structured logs, redaction, and one id across HTTP, gRPC and events.
- [[backend/frameworks/net-http/75-observability-2|75 — Observability 2: Metrics]]: a metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages.
- [[backend/frameworks/net-http/76-observability-3|76 — Observability 3: Traces and Alerts]]: OpenTelemetry and Jaeger, traces through the stream, and alerts on what customers feel.
- [[backend/frameworks/net-http/77-profiling|77 — Profiling: Where Lunchtime's Time Goes]]: where the runtime spends its time, flame graphs, heap snapshots, and why one slow function slows every customer. *Coming soon.*
- [[backend/frameworks/net-http/78-load-testing-1|78 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/net-http/79-load-testing-2|79 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/net-http/80-slos-and-chaos-1|80 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/net-http/81-slos-and-chaos-2|81 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/net-http/82-breaking-it-on-purpose-1|82 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/net-http/83-breaking-it-on-purpose-2|83 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/net-http/84-production-config-and-docker-1|84 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting checked at start-up, liveness and readiness, and a polite shutdown.
- [[backend/frameworks/net-http/85-production-config-and-docker-2|85 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image.
- [[backend/frameworks/net-http/86-production-config-and-docker-3|86 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open.
- [[backend/frameworks/net-http/87-scaling-out-1|87 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/net-http/88-scaling-out-2|88 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/net-http/89-read-replicas-and-partitioning-1|89 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/net-http/90-read-replicas-and-partitioning-2|90 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/net-http/91-ci-and-deployment-1|91 — CI and Deployment 1: A Pipeline That Checks Every Change]]: GitHub Actions with type-checks and real-database tests, a protected `main`, and images tagged by commit.
- [[backend/frameworks/net-http/92-dns-and-tls|92 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/net-http/93-ci-and-deployment-2|93 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back.
- [[backend/frameworks/net-http/94-ci-and-deployment-3|94 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline.
- [[backend/frameworks/net-http/95-kubernetes-and-terraform-1|95 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/net-http/96-kubernetes-and-terraform-2|96 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## What to know

- **Everything is `http.Handler`.** One interface with one method. A Chi router, your own function and every middleware in the ecosystem all satisfy it, so they fit together with no adapters.
- **Never ship `http.ListenAndServe`.** It has no timeouts. Build an `http.Server` with them.
- **Every request has its own goroutine.** Shared data needs a lock, or a database. Run with `-race` while you develop.
- **Start with the standard library, add [[backend/frameworks/chi/index|Chi]] when route groups start hurting.** Chi uses the same types, so the move is mechanical.
- **What Go makes you write yourself:** validation (or take `go-playground/validator`), the error-to-status mapping, and a `ResponseWriter` wrapper to see the status. Each is written once, in lessons 3, 6 and 7.

## Related

- [[backend/frameworks/index|All frameworks]]
- [[languages/02-go/index|The Go course]] — the language
- [[backend/frameworks/chi/index|Chi]] — the same app with a router on top
- [[backend/frameworks/gin/index|Gin]] — the same app with a full framework
- [[backend/frameworks/express/index|Express]] — the same app in TypeScript
- [[backend/index|The backend course]] — the ideas these lessons put into practice

## About this subject

Written for Go 1.24 or later. The first 29 lessons were written in November 2026. On 2026-12-10 they were put on the [[backend/frameworks/express/index|Express]] lesson list: long lessons split into the parts Express uses (without re-checking the content), and every lesson net/http doesn't have yet added as a stub that shows as Coming soon.
