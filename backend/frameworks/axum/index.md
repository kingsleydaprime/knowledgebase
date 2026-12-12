# Axum (Rust Backend)

## What Axum is

**Axum is a framework for building web servers in Rust.** It is very fast, and it catches many mistakes before the code ever runs.

**Concurrency model: async/await on a runtime (usually tokio)** — green threads with explicit colouring. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]]

Assumes [[languages/03-rust/index|the Rust course]] and the [[backend/index|backend course]]; these cover only what those don't.

> **The thing Rust does that no other stack here structurally can:** a handler taking `AuthUser` as a parameter **cannot be called unauthenticated.** Not "shouldn't" — there is no path into the function body that skips the extractor. Authorisation bugs are a top-3 cause of real breaches and they're usually "this endpoint forgot the check". Here, forgetting it is a compile error. → [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|note 02]]

## Lessons

This subject builds **one production backend** from the first lesson to the last, the Axum way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson, or a few numbered parts when a topic is too big for one sitting. A link means a lesson already covers it, at least in part; the rest are still to write.

### Getting set up
- [[backend/frameworks/axum/01-getting-set-up/001-installing-and-setting-up-axum|001 — Installing and Setting Up Axum]]: Rust with rustup, an editor with rust-analyzer and curl, the `mama-put` project made with `cargo new`, and Docker with the PostgreSQL 18 image, each with a check that it works.

### Part 1: the core backend
- [[backend/frameworks/axum/02-the-core-backend/002-what-axum-is-and-a-first-server|002 — Your First Axum Server]]: adding Axum, Tokio and tower-http, the four layers under every Axum app, handlers as plain async functions, graceful shutdown, and why `axum::serve` has no timeout for slow clients.
- [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|003 — Routing and Extractors]]: the menu as REST routes, `Path`, `Query`, `Json` and `State`, a menu behind `Arc<Mutex<>>`, and the two compile errors everyone meets.
- [[backend/frameworks/axum/02-the-core-backend/004-middleware|004 — Middleware]]: `from_fn` middleware, logging with `tracing`, `CatchPanicLayer`, a staff key with `route_layer`, and why the last layer added is the outermost.
- [[backend/frameworks/axum/02-the-core-backend/005-structuring-an-axum-service|005 — Structuring an Axum Service]]: a library crate beside `main`, a module per feature with a model, store, service and handlers, `pub use` as each feature's front counter, error enums that become status codes in one place, orders, and why Rust allows cycles between modules.
- [[backend/frameworks/axum/02-the-core-backend/006-state-and-dependency-injection|006 — State and Dependency Injection]]: stores as traits behind `Arc<dyn>`, the "not dyn compatible" error, the clock as a dependency and a shop-hours rule, one `AppState` with `FromRef`, `main` as the composition root, first unit tests, and locking decisions.
- [[backend/frameworks/axum/02-the-core-backend/007-validation-1|007 — Input Validation 1: Describing Good Input]]: refusing fields nobody asked for, value rules with `validator` reporting every bad field at once, and a `ValidatedJson` extractor of our own.
- [[backend/frameworks/axum/02-the-core-backend/008-validation-2|008 — Input Validation 2: Checking Every Request]]: one validation helper, a 400 that lists every problem, and the line between validation (400) and business rules (422).
- [[backend/frameworks/axum/02-the-core-backend/009-errors-1|009 — Errors and Structured Responses 1: One Shape, in Business Words]]: one `ApiError` for the app, feature errors converted with `From`, extractors refusing in the same type, and RFC 9457 problem details written in one place.
- [[backend/frameworks/axum/02-the-core-backend/010-errors-2|010 — Errors and Structured Responses 2: One Error Handler]]: request IDs, one error handler with three doors, and `{ data }` on every success.
- [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|011 — Data with PostgreSQL 1: Tables and Migrations]]: Postgres in a container, `.env`, tables with constraints, and a migration runner.
- [[backend/frameworks/axum/02-the-core-backend/012-data-with-postgres-2|012 — Data with PostgreSQL 2: The Pool and a Real Repository]]: a connection pool, the menu repository on Postgres, row mapping, and why placeholders stop SQL injection.
- [[backend/frameworks/axum/02-the-core-backend/013-data-with-postgres-3|013 — Data with PostgreSQL 3: The Last Plate]]: a race condition, a conditional `UPDATE`, a transaction, and one line in the composition root.

**Optional detour: ORMs (013a–013e)** — after 013, in any order; the main track continues at 014 with sqlx.
- [[backend/frameworks/axum/02-the-core-backend/013a-do-you-need-an-orm|013a — Optional: Do You Need an ORM?]]: sqlx, Diesel or SeaORM — the spectrum, when teams switch, and the hybrid pattern production actually runs.
- [[backend/frameworks/axum/02-the-core-backend/013b-seaorm-1-the-menu-store|013b — Optional: SeaORM 1: The Menu Store]]: a hand-written entity for tables you already have, SeaORM on its own sqlx pool, and the same `MenuStore` trait made by SeaORM.
- [[backend/frameworks/axum/02-the-core-backend/013c-seaorm-2-orders-relations-and-raw-sql|013c — Optional: SeaORM 2: Orders, Relations and Raw SQL]]: the last plate in a transaction closure, the `raw_sql!` version that keeps lesson 013's price guarantee, `find_with_related` counted, and who owns migrations now.
- [[backend/frameworks/axum/02-the-core-backend/013d-diesel-1-the-menu-store|013d — Optional: Diesel 1: The Menu Store]]: `schema.rs` mirroring your migrations, typed queries over it with diesel-async, and the same store in SQL-shaped Rust.
- [[backend/frameworks/axum/02-the-core-backend/013e-diesel-2-orders-joins-and-raw-sql|013e — Optional: Diesel 2: Orders, Joins and Raw SQL]]: the guarded async `update`, `sql_query` binds that keep lesson 013's guarantee, a typed kitchen join in one query, counted.

- [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|014 — Transactions and Isolation 1: Lost Updates and Consistent Reads]]: restocks sent as changes, `SELECT ... FOR UPDATE` before deciding, and a summary from one snapshot.
- [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-2|015 — Transactions and Isolation 2: Write Skew, Serializable and Deadlocks]]: the 30-plate kitchen limit, Serializable with a retry, and locking in a fixed order.

### Part 2: designing the API properly
- [[backend/frameworks/axum/03-designing-the-api-properly/016-listing-1|016 — Pagination, Filtering, Searching, Sorting and Field Selection 1: Filters, Sorting and Pages]]: the query contract, allow-lists, safe SQL, offset pages and field selection.
- [[backend/frameworks/axum/03-designing-the-api-properly/017-listing-2|017 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes.
- [[backend/frameworks/axum/03-designing-the-api-properly/018-indexes-and-query-plans-1|018 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order.
- [[backend/frameworks/axum/03-designing-the-api-properly/019-indexes-and-query-plans-2|019 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through a `-- no-transaction` sqlx migration, what every index costs, and trigram search.
- [[backend/frameworks/axum/03-designing-the-api-properly/020-versioning-1|020 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways.
- [[backend/frameworks/axum/03-designing-the-api-properly/021-versioning-2|021 — Versioning 2: One Set of Handlers, Two Shapes]]: one set of handlers generic over a version trait, each version's wire types, and nested errors as `price.amount`.
- [[backend/frameworks/axum/03-designing-the-api-properly/022-versioning-3|022 — Versioning 3: Running Two Versions and Retiring One]]: both versions side by side (`/v1`, the old paths, `/v2`), the header way with `Vary`, and deprecating v1 with a sunset date.
- [[backend/frameworks/axum/03-designing-the-api-properly/023-api-docs-1|023 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas derived from the real v2 wire types with utoipa, and limits written twice — once to enforce, once to tell.
- [[backend/frameworks/axum/03-designing-the-api-properly/024-api-docs-2|024 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document — nine operations described, served as JSON and a Scalar page, and a contract test that fails when the docs lie.

### Part 3: who can do what
- [[backend/frameworks/axum/04-who-can-do-what/025-authentication-1|025 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables.
- [[backend/frameworks/axum/04-who-can-do-what/026-authentication-2|026 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service.
- [[backend/frameworks/axum/04-who-can-do-what/027-authentication-3|027 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login.
- [[backend/frameworks/axum/04-who-can-do-what/028-authorization-1|028 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes.
- [[backend/frameworks/axum/04-who-can-do-what/029-authorization-2|029 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes.
- [[backend/frameworks/axum/04-who-can-do-what/030-security-1|030 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy.
- [[backend/frameworks/axum/04-who-can-do-what/031-security-2|031 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits.
- [[backend/frameworks/axum/04-who-can-do-what/032-idempotency-1|032 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once.
- [[backend/frameworks/axum/04-who-can-do-what/033-idempotency-2|033 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction.
- [[backend/frameworks/axum/04-who-can-do-what/034-testing-1|034 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port.
- [[backend/frameworks/axum/04-who-can-do-what/035-testing-2|035 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions.

### Part 4: what real products need
- [[backend/frameworks/axum/05-what-real-products-need/036-payments-and-webhooks-1|036 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout.
- [[backend/frameworks/axum/05-what-real-products-need/037-payments-and-webhooks-2|037 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call.
- [[backend/frameworks/axum/05-what-real-products-need/038-payments-and-webhooks-3|038 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests.
- [[backend/frameworks/axum/05-what-real-products-need/039-background-jobs-1|039 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program.
- [[backend/frameworks/axum/05-what-real-products-need/040-background-jobs-2|040 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests.
- [[backend/frameworks/axum/05-what-real-products-need/041-background-jobs-3|041 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: Lagos time, one run per slot claimed in Postgres, and catching up on missed days.
- [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-4|042 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements, Paystack's fees, and refunds that never go out twice. *Coming soon.*
- [[backend/frameworks/axum/05-what-real-products-need/043-payments-and-webhooks-5|043 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours, fixing what's safe and reporting the rest. *Coming soon.*
- [[backend/frameworks/axum/05-what-real-products-need/044-caching-1|044 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache, a second Redis, a cache-aside helper, and caching below the presenter.
- [[backend/frameworks/axum/05-what-real-products-need/045-caching-2|045 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations, `Cache-Control` and `ETag`, and rate limits in Redis.
- [[backend/frameworks/axum/05-what-real-products-need/046-short-links-1|046 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations, and 302, 404 or 410. *Coming soon.*
- [[backend/frameworks/axum/05-what-real-products-need/047-short-links-2|047 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local cache in front of Redis, caching "not found", and clicks written once a second. *Coming soon.*
- [[backend/frameworks/axum/05-what-real-products-need/048-real-time-1|048 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets, an SSE stream with heartbeats, and snapshot then changes.
- [[backend/frameworks/axum/05-what-real-products-need/049-real-time-2|049 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets, Redis pub/sub across servers, and a customer stream.
- [[backend/frameworks/axum/05-what-real-products-need/050-websockets-1|050 — WebSockets 1: A Chat Between Ada and Her Rider]]: checks before the upgrade, a typed message protocol, messages numbered once, and heartbeats. *Coming soon.*
- [[backend/frameworks/axum/05-what-real-products-need/051-websockets-2|051 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis channel per chat, filling gaps, backpressure, limits and polite closing. *Coming soon.*

### Part 5: other ways to talk
- [[backend/frameworks/axum/06-other-ways-to-talk/052-graphql-1|052 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services.
- [[backend/frameworks/axum/06-other-ways-to-talk/053-graphql-2|053 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins.
- [[backend/frameworks/axum/06-other-ways-to-talk/054-grpc-1|054 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API.
- [[backend/frameworks/axum/06-other-ways-to-talk/055-grpc-2|055 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely.
- [[backend/frameworks/axum/06-other-ways-to-talk/056-mcp-server-1|056 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from.
- [[backend/frameworks/axum/06-other-ways-to-talk/057-mcp-server-2|057 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests.
- [[backend/frameworks/axum/06-other-ways-to-talk/058-mcp-in-production-1|058 — MCP in Production 1: Logging In]]: the MCP OAuth flow and the metadata clients read, fetching the authorization server's keys safely, checking access tokens to the last claim, and always acting as a customer.
- [[backend/frameworks/axum/06-other-ways-to-talk/059-mcp-in-production-2|059 — MCP in Production 2: The Door and the Person's Permissions]]: a token check in front of rmcp, the 401 clients expect, the person handed to tools by an extractor of our own, and scopes on top of the services' own policy.
- [[backend/frameworks/axum/06-other-ways-to-talk/060-mcp-in-production-3|060 — MCP in Production 3: Quotes and Asking the Person]]: three layers so a model can't spend money on a guess: no payment by the AI, one-use quotes, and a question the person answers, even on a server with no sessions.
- [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-in-production-4|061 — MCP in Production 4: Prompt Injection and Limits]]: keeping power out of text, a per-person call limit, a fail-closed daily cap, and a record of where every order came from.
- [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-in-production-5|062 — MCP in Production 5: Trying It and Testing]]: a pretend authorization server, a real order by hand over the 2026-07-28 protocol, and tests with signed tokens and hosts that confirm, decline or can't ask.

### Part 6: more than one service
- [[backend/frameworks/axum/07-more-than-one-service/063-splitting-out-a-microservice-1|063 — Splitting Out a Microservice 1: Should You, and Where the Line Goes]]: when a second service is worth it, a Cargo workspace with the API as its root package, a boundary the compiler enforces and a test that guards it, and a database of its own.
- [[backend/frameworks/axum/07-more-than-one-service/064-splitting-out-a-microservice-2|064 — Splitting Out a Microservice 2: Events and the Outbox]]: events as a versioned contract in a shared crate, the outbox written in the same transaction as the change, and a relay that never loses an event or doubles one in the stream.
- [[backend/frameworks/axum/07-more-than-one-service/065-splitting-out-a-microservice-3|065 — Splitting Out a Microservice 3: Streams and Readers]]: a JetStream stream, durable readers shared by copies of a service, done, try-again-later and never-again answers, and Okada's webhooks fed from the stream once per event.
- [[backend/frameworks/axum/07-more-than-one-service/066-splitting-out-a-microservice-4|066 — Splitting Out a Microservice 4: The Notifications Service]]: the second program with its own database and settings, idempotent handlers, a gRPC call to the API for contact details, and the whole system running with one service stopped and started.
- [[backend/frameworks/axum/07-more-than-one-service/067-message-brokers-1|067 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters. *Coming soon.*
- [[backend/frameworks/axum/07-more-than-one-service/068-message-brokers-2|068 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs. *Coming soon.*
- [[backend/frameworks/axum/07-more-than-one-service/069-calling-services-safely-1|069 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off.
- [[backend/frameworks/axum/07-more-than-one-service/070-calling-services-safely-2|070 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack.
- [[backend/frameworks/axum/07-more-than-one-service/071-calling-services-safely-3|071 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens signed with each service's own key, checked per method in a Tower layer with default deny and a test that every method has a rule, and TLS.
- [[backend/frameworks/axum/07-more-than-one-service/072-api-gateway|072 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys. *Coming soon.*
- [[backend/frameworks/axum/07-more-than-one-service/073-sagas-1|073 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes. *Coming soon.*
- [[backend/frameworks/axum/07-more-than-one-service/074-sagas-2|074 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return. *Coming soon.*
- [[backend/frameworks/axum/07-more-than-one-service/075-cqrs-1|075 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win. *Coming soon.*
- [[backend/frameworks/axum/07-more-than-one-service/076-cqrs-2|076 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check. *Coming soon.*

### Part 7: production
- [[backend/frameworks/axum/08-production/077-observability-1|077 — Observability 1: Logs]]: one shared crate setting up logging for every program, JSON lines with the spans they happened in, levels, what never to log, and a `Debug` that can't leak personal details.
- [[backend/frameworks/axum/08-production/078-observability-2|078 — Observability 2: Following One Action]]: the trace id carried by `traceparent` through HTTP, gRPC, the outbox and NATS, so one payment shows as one trace across three programs, in the logs and in Jaeger.
- [[backend/frameworks/axum/08-production/079-observability-3|079 — Observability 3: Metrics and Alerts]]: the golden signals and business numbers with the `metrics` crate, HTTP metrics by route never by path, Prometheus reading all three programs, and alerts on what customers feel, checked by promtool.
- [[backend/frameworks/axum/08-production/080-async-pitfalls-in-production|080 — Async Pitfalls in Production]]: blocking the runtime, locks and awaits, waits that should run together, cancellation, `Send`, background tasks that die silently, compile times, and when async is the wrong choice, all in Mama Put's own code.
- [[backend/frameworks/axum/08-production/081-load-testing-1|081 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first. *Coming soon.*
- [[backend/frameworks/axum/08-production/082-load-testing-2|082 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks. *Coming soon.*
- [[backend/frameworks/axum/08-production/083-slos-and-chaos-1|083 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts. *Coming soon.*
- [[backend/frameworks/axum/08-production/084-slos-and-chaos-2|084 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed. *Coming soon.*
- [[backend/frameworks/axum/08-production/085-breaking-it-on-purpose-1|085 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once. *Coming soon.*
- [[backend/frameworks/axum/08-production/086-breaking-it-on-purpose-2|086 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup. *Coming soon.*
- [[backend/frameworks/axum/08-production/087-production-config-and-docker-1|087 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting read once with all problems reported together, a `Secret` type and `_FILE`, liveness and readiness, draining, stopping on SIGTERM, a self-checking health command, and whether Rust was the right choice.
- [[backend/frameworks/axum/08-production/088-production-config-and-docker-2|088 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image.
- [[backend/frameworks/axum/08-production/089-production-config-and-docker-3|089 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open.
- [[backend/frameworks/axum/08-production/090-scaling-out-1|090 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time. *Coming soon.*
- [[backend/frameworks/axum/08-production/091-scaling-out-2|091 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy. *Coming soon.*
- [[backend/frameworks/axum/08-production/092-read-replicas-and-partitioning-1|092 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it. *Coming soon.*
- [[backend/frameworks/axum/08-production/093-read-replicas-and-partitioning-2|093 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition. *Coming soon.*
- [[backend/frameworks/axum/08-production/094-ci-and-deployment-1|094 — CI and Deployment 1: A Pipeline That Checks Every Change]]: a GitHub Actions pipeline that checks, tests against real Postgres and NATS, builds images by commit and deploys over a single-command SSH key, rolling deploys, rollback, and expand-and-contract migrations.
- [[backend/frameworks/axum/08-production/095-dns-and-tls|095 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself. *Coming soon.*
- [[backend/frameworks/axum/08-production/096-ci-and-deployment-2|096 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back. *Coming soon.*
- [[backend/frameworks/axum/08-production/097-ci-and-deployment-3|097 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline. *Coming soon.*
- [[backend/frameworks/axum/08-production/098-kubernetes-and-terraform-1|098 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster. *Coming soon.*
- [[backend/frameworks/axum/08-production/099-kubernetes-and-terraform-2|099 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl. *Coming soon.*

## What's genuinely different here

**Middleware is `tower::Layer`** — the same abstraction gRPC tooling and database pools use, so retries, timeouts and rate limits are reusable across protocols rather than framework-specific.

**Extractors mean "parse, don't validate" is enforced.** By the time your handler's first line runs, the path parameter is a `u64` and the body is a validated struct. Anything that failed never reached you.

**Transactions roll back via `Drop`.** An early `?` return rolls back automatically — no `defer`, no `finally`. RAII applied to database transactions.

**`Router` is a `Service`, so `oneshot` tests the whole stack** — middleware included — with no network and no port. The neatest testing story of the four stacks here.

## What it costs

- **Development speed.** A CRUD endpoint takes meaningfully longer than in Go or Spring Boot
- **Compile times.** Minutes for a clean build
- **Async complexity.** Function colouring, `Send` bounds, cancellation safety, `Pin` in error messages
- **Blocking is unforgiving.** Go's runtime detaches a thread on a blocking syscall; tokio cannot. One `std::fs::read` in a handler stalls a worker
- **Ecosystem gaps** in business-domain libraries — payments, enterprise auth, reporting

## Axum next to Actix Web

| | Axum | Actix Web |
|---|---|---|
| Middleware | `tower` — shared ecosystem | its own |
| Routing | function calls | attribute macros |
| Ecosystem reuse | high | lower |
| Model | shared state | thread-per-core |

**Axum is the current default**, mostly for `tower` compatibility. Actix is mature, marginally faster, and a fine choice → [[backend/frameworks/actix-web/index|Actix Web]].

## The honest verdict

Note 06 argues this properly. The short version: **for an ordinary CRUD service with a team of five and a deadline, Rust is usually the wrong tool** — [[languages/02-go/index|Go]] gets you most of the operational benefit at a fraction of the cost.

Rust is unambiguously right for **infrastructure many services depend on**: proxies, databases, data pipelines, CLI tooling, anything with a latency SLO a GC can't meet. That's where the performance amortises and the correctness guarantees pay for themselves.

## About this subject

On 2026-12-10 the lessons were put on the [[backend/frameworks/express/index|Express]] lesson list: long lessons split into the parts Express uses (without re-checking the content), the MCP in Production 2 and 5 lessons kept as extras, and every lesson Axum doesn't have yet added as a stub that shows as Coming soon.

## Related
- [[backend/frameworks/index|frameworks/]] — the same concepts across every stack
- [[languages/03-rust/index|The Rust course]] — the language
- [[backend/frameworks/net-http/index|net/http]] — the other no-GC option, and the usual alternative
- [[backend/frameworks/drogon/index|Drogon]] — the same niche, without the guarantees
