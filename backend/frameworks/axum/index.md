# Axum (Rust Backend)

## What Axum is

**Axum is a framework for building web servers in Rust.** It is very fast, and it catches many mistakes before the code ever runs.

**Concurrency model: async/await on a runtime (usually tokio)** — green threads with explicit colouring. → [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|runtime models]]

Assumes [[languages/03-rust/index|the Rust course]] and the [[backend/index|backend course]]; these cover only what those don't.

> **The thing Rust does that no other stack here structurally can:** a handler taking `AuthUser` as a parameter **cannot be called unauthenticated.** Not "shouldn't" — there is no path into the function body that skips the extractor. Authorisation bugs are a top-3 cause of real breaches and they're usually "this endpoint forgot the check". Here, forgetting it is a compile error. → [[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|note 02]]

## What you'll be able to do

By the end of this subject you will be able to:

- build Mama Put's food-ordering backend in Axum, from a first server to deployment;
- design its REST API, and add GraphQL, an MCP server, payments, webhooks, background jobs and caching;
- run a second notification service reached over gRPC and events;
- test it, watch it with logs and metrics, put it in Docker and deploy it.

## Lessons

This subject builds **one production backend** from the first lesson to the last, the Axum way: a food-ordering API with a well-designed REST interface, GraphQL, an MCP server for AI assistants, payments and webhooks, background jobs, a live kitchen screen and a second, separate service for notifications reached over gRPC and events, then tested, observed and deployed. Every lesson ends with the project's folder structure so far, and explains the language features it used. Each stop below is one lesson, or a few numbered parts when a topic is too big for one sitting. A link means a lesson already covers it, at least in part; the rest are still to write.

### Getting set up
- [[backend/frameworks/axum/01-getting-set-up/000-introduction|000 — Introduction to Axum]]: what Axum is, what this subject builds, and what to have ready before installing anything.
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

- [[backend/frameworks/axum/02-the-core-backend/014-transactions-and-isolation-1|014 — Transactions and Isolation 1: Lost Updates and Row Locks]]: restocks sent as changes, and `SELECT ... FOR UPDATE` before deciding.
- [[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-2|015 — Transactions and Isolation 2: A Summary Whose Numbers Agree]]: one snapshot for three numbers, Repeatable Read read-only.
- [[backend/frameworks/axum/02-the-core-backend/016-transactions-and-isolation-3|016 — Transactions and Isolation 3: Write Skew and Trying Again]]: the 30-plate kitchen limit, Serializable with a whole-transaction retry.
- [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-4|017 — Transactions and Isolation 4: Deadlocks and Testing a Race]]: locking in a fixed order, and a race test on two connections.

### Part 2: designing the API properly
- [[backend/frameworks/axum/03-designing-the-api-properly/018-listing-1|018 — Pagination, Filtering, Searching, Sorting and Field Selection 1: The Query Contract]]: parameters in the API's words, unknown ones refused, every mistake in one answer.
- [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-2|019 — Pagination, Filtering, Searching, Sorting and Field Selection 2: Dynamic SQL, Safely]]: `QueryBuilder` fragments with every value bound, and a search that means what was typed.
- [[backend/frameworks/axum/03-designing-the-api-properly/020-listing-3|020 — Pagination, Filtering, Searching, Sorting and Field Selection 3: Offset Pages and Picked Fields]]: the count and the page from one filter, offset paging, and trimmed fields.
- [[backend/frameworks/axum/03-designing-the-api-properly/021-listing-4|021 — Pagination, Filtering, Searching, Sorting and Field Selection 4: Cursors for the Kitchen]]: where page numbers skip orders, cursor pagination, and indexes.
- [[backend/frameworks/axum/03-designing-the-api-properly/022-indexes-and-query-plans-1|022 — Indexes and Query Plans 1: Reading Mama Put's Plans]]: 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order.
- [[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-2|023 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]: `CREATE INDEX CONCURRENTLY` through a `-- no-transaction` sqlx migration, what every index costs, and trigram search.
- [[backend/frameworks/axum/03-designing-the-api-properly/024-versioning-1|024 — Versioning 1: Breaking Changes and Presenters]]: what breaks clients, the four ways to ask for a version, and one dish shown two ways.
- [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-2|025 — Versioning 2: One Set of Handlers, Two Shapes]]: one set of handlers generic over a version trait, each version's wire types, and nested errors as `price.amount`.
- [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-3|026 — Versioning 3: Running Two Versions and Retiring One]]: both versions side by side (`/v1`, the old paths, `/v2`), the header way with `Vary`, and deprecating v1 with a sunset date.
- [[backend/frameworks/axum/03-designing-the-api-properly/027-api-docs-1|027 — API Docs with OpenAPI 1: Schemas That Describe Themselves]]: schemas derived from the real v2 wire types with utoipa, and limits written twice — once to enforce, once to tell.
- [[backend/frameworks/axum/03-designing-the-api-properly/028-api-docs-2|028 — API Docs with OpenAPI 2: Building, Serving and Checking the Document]]: the document — nine operations described, served as JSON and a Scalar page, and a contract test that fails when the docs lie.

### Part 3: who can do what
- [[backend/frameworks/axum/04-who-can-do-what/029-authentication-1|029 — Authentication 1: Passwords, Sessions and Tokens]]: argon2id password hashing, sessions versus tokens, and the tables.
- [[backend/frameworks/axum/04-who-can-do-what/030-authentication-2|030 — Authentication 2: Access and Refresh Tokens]]: signed JWTs, refresh tokens with rotation and reuse detection, and the auth service.
- [[backend/frameworks/axum/04-who-can-do-what/031-authentication-3|031 — Authentication 3: The Current User and the Routes]]: finding the current user on every request, the routes that need one, and attacking your own login.
- [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|032 — Authorization 1: One Policy, Checked at the Door]]: roles and permissions, a typed policy with no gaps, and permission checks on routes.
- [[backend/frameworks/axum/04-who-can-do-what/033-authorization-2|033 — Authorization 2: Whose Order Is It?]]: ownership checks in services that demand the actor, scoped lists, 401 versus 403 versus 404, and safe role changes.
- [[backend/frameworks/axum/04-who-can-do-what/034-security-1|034 — Security 1: Headers, CORS and Rate Limits]]: security headers, what CORS is and isn't, general and login rate limits, and trusting the proxy.
- [[backend/frameworks/axum/04-who-can-do-what/035-security-2|035 — Security 2: Limits, Uploads and the Boring Things]]: size limits and timeouts, safe dish photo uploads, and the everyday habits.
- [[backend/frameworks/axum/04-who-can-do-what/036-idempotency-1|036 — Idempotency 1: Keys and the Store]]: which methods are already safe, the `Idempotency-Key` header, and a store that claims each key once.
- [[backend/frameworks/axum/04-who-can-do-what/037-idempotency-2|037 — Idempotency 2: Replays, Races and a Database Backstop]]: the four cases, replays, releasing on 5xx, and a unique constraint in the order's transaction.
- [[backend/frameworks/axum/04-who-can-do-what/038-testing-1|038 — Testing 1: Unit and HTTP Tests]]: which tests to write, the test runner, unit tests for the rules, and HTTP tests through the whole app with no port.
- [[backend/frameworks/axum/04-who-can-do-what/039-testing-2|039 — Testing 2: Permissions, Contracts and a Real Database]]: a permissions table, contract tests, and integration tests that race real transactions.

### Part 4: what real products need
- [[backend/frameworks/axum/05-what-real-products-need/040-payments-and-webhooks-1|040 — Payments and Webhooks 1: Starting a Checkout]]: why paying spans requests, the payments table, a Paystack client, and starting a checkout.
- [[backend/frameworks/axum/05-what-real-products-need/041-payments-and-webhooks-2|041 — Payments and Webhooks 2: Receiving Paystack's Webhook]]: raw body, signature, settling exactly once, testing through a tunnel, and the verify call.
- [[backend/frameworks/axum/05-what-real-products-need/042-payments-and-webhooks-3|042 — Payments and Webhooks 3: Sending Our Own Webhooks]]: signed webhooks to Okada Riders with retries, backoff and jitter, and tests.
- [[backend/frameworks/axum/05-what-real-products-need/043-background-jobs-1|043 — Background Jobs and Queues 1: Queues and a Worker]]: what belongs in a job, a queue, and the worker as a second program.
- [[backend/frameworks/axum/05-what-real-products-need/044-background-jobs-2|044 — Background Jobs and Queues 2: Using Jobs Safely]]: job ids, delayed and scheduled jobs, a sweeper, polite shutdown, and tests.
- [[backend/frameworks/axum/05-what-real-products-need/045-background-jobs-3|045 — Background Jobs and Queues 3: A Scheduler You Can Trust]]: delayed jobs, a Lagos timetable deduplicated by job keys, polite stopping and heartbeats, watching the queues, and testing with real workers.
- [[backend/frameworks/axum/05-what-real-products-need/046-payments-and-webhooks-4|046 — Payments and Webhooks 4: Refunds and a Ledger That Balances]]: double-entry movements that add up to zero, Paystack's reported fee in the capture, staff refunds locked against over-refunding, refunds marked sending before they are sent, and posting only when Paystack processes them.
- [[backend/frameworks/axum/05-what-real-products-need/047-payments-and-webhooks-5|047 — Payments and Webhooks 5: Reconciling with Paystack Every Morning]]: one Lagos day of Paystack's payments against ours fetched page by page, sorted into kinds in a plain `compare`, missed webhooks settled, the rest reported every morning at 06:30.
- [[backend/frameworks/axum/05-what-real-products-need/048-caching-1|048 — Caching with Redis 1: Cache-Aside, at the Right Layer]]: what to cache and how stale is acceptable, two Redis servers, a cache-aside helper with stampede lines, and caching the data in the service.
- [[backend/frameworks/axum/05-what-real-products-need/049-caching-2|049 — Caching with Redis 2: Staying Honest, HTTP Caching and Shared Limits]]: generations that invalidate a whole family with one `INCR`, `ETag` and 304s, `no-store` for anything personal, and rate limits shared in Redis with an in-memory fallback.
- [[backend/frameworks/axum/05-what-real-products-need/050-short-links-1|050 — Short Links 1: Codes, Redirects and Safe Destinations]]: base-62 codes from a sequence, allow-listed destinations checked with the `url` crate, and a hand-built 302 (or 404/410) outside the versions.
- [[backend/frameworks/axum/05-what-real-products-need/051-short-links-2|051 — Short Links 2: Hot Links, Click Counts and Many Servers]]: a local LRU cache in front of Redis, caching "not found" for a minute, facts not decisions, and clicks written behind once a second with `unnest`.
- [[backend/frameworks/axum/05-what-real-products-need/052-real-time-1|052 — Real-time Updates 1: A Stream for the Kitchen]]: polling, SSE and WebSockets compared, an SSE stream that subscribes before its snapshot, heartbeats, and a broadcast hub that cuts off lagging screens.
- [[backend/frameworks/axum/05-what-real-products-need/053-real-time-2|053 — Real-time Updates 2: Logins, Many Servers and Customers]]: stream tickets used exactly once, news across servers with `NOTIFY` inside the transaction, and a customer's WebSocket.
- [[backend/frameworks/axum/05-what-real-products-need/054-websockets-1|054 — WebSockets 1: A Chat Between Ada and Her Rider]]: riders and chat tables, a ticket with the join rule checked at issue time, Origin before redeeming, a serde-tagged protocol, messages numbered once under a row lock, and ping/pong heartbeats in one `select!` loop.
- [[backend/frameworks/axum/05-what-real-products-need/055-websockets-2|055 — WebSockets 2: Many Servers, Slow Phones and Missed Messages]]: a Redis bus with a channel per chat (`PubSub::split`), gap filling by message number, backpressure counted in queued bytes, token buckets, and polite closing with jitter.

### Part 5: other ways to talk
- [[backend/frameworks/axum/06-other-ways-to-talk/056-graphql-1|056 — GraphQL 1: A Schema on the Same Services]]: the schema, a GraphQL server in the app, and resolvers over the same services.
- [[backend/frameworks/axum/06-other-ways-to-talk/057-graphql-2|057 — GraphQL 2: N+1, Errors and Limits]]: DataLoader, errors with REST's codes, depth and cost limits, and when GraphQL wins.
- [[backend/frameworks/axum/06-other-ways-to-talk/058-grpc-1|058 — gRPC 1: A .proto and a Server]]: what gRPC is for, the `.proto` file, and a gRPC server next to the HTTP API.
- [[backend/frameworks/axum/06-other-ways-to-talk/059-grpc-2|059 — gRPC 2: Errors, Deadlines, Streams and Safe Changes]]: status codes, a client with deadlines, streaming, and changing a `.proto` safely.
- [[backend/frameworks/axum/06-other-ways-to-talk/060-mcp-server-1|060 — Building an MCP Server 1: Tools an AI Can Use]]: what MCP is, tools designed for a model, and errors it can recover from.
- [[backend/frameworks/axum/06-other-ways-to-talk/061-mcp-server-2|061 — Building an MCP Server 2: Resources, Prompts and Streamable HTTP]]: a resource and a prompt, a stateless `/mcp` endpoint, trying it, and tests.
- [[backend/frameworks/axum/06-other-ways-to-talk/062-mcp-in-production-1|062 — MCP in Production 1: Logging In]]: the MCP OAuth flow and the metadata clients read, fetching the authorization server's keys safely, checking access tokens to the last claim, and always acting as a customer.
- [[backend/frameworks/axum/06-other-ways-to-talk/063-mcp-in-production-2|063 — MCP in Production 2: The Door and the Person's Permissions]]: a token check in front of rmcp, the 401 clients expect, the person handed to tools by an extractor of our own, and scopes on top of the services' own policy.
- [[backend/frameworks/axum/06-other-ways-to-talk/064-mcp-in-production-3|064 — MCP in Production 3: Quotes and Asking the Person]]: three layers so a model can't spend money on a guess: no payment by the AI, one-use quotes, and a question the person answers, even on a server with no sessions.
- [[backend/frameworks/axum/06-other-ways-to-talk/065-mcp-in-production-4|065 — MCP in Production 4: Prompt Injection and Limits]]: keeping power out of text, a per-person call limit, a fail-closed daily cap, and a record of where every order came from.
- [[backend/frameworks/axum/06-other-ways-to-talk/066-mcp-in-production-5|066 — MCP in Production 5: Trying It and Testing]]: a pretend authorization server, a real order by hand over the 2026-07-28 protocol, and tests with signed tokens and hosts that confirm, decline or can't ask.

### Part 6: more than one service
- [[backend/frameworks/axum/07-more-than-one-service/067-splitting-out-a-microservice-1|067 — Splitting Out a Microservice 1: Should You, and Where the Line Goes]]: when a second service is worth it, a Cargo workspace with the API as its root package, a boundary the compiler enforces and a test that guards it, and a database of its own.
- [[backend/frameworks/axum/07-more-than-one-service/068-splitting-out-a-microservice-2|068 — Splitting Out a Microservice 2: Events and the Outbox]]: events as a versioned contract in a shared crate, the outbox written in the same transaction as the change, and a relay that never loses an event or doubles one in the stream.
- [[backend/frameworks/axum/07-more-than-one-service/069-splitting-out-a-microservice-3|069 — Splitting Out a Microservice 3: Streams and Readers]]: a JetStream stream, durable readers shared by copies of a service, done, try-again-later and never-again answers, and Okada's webhooks fed from the stream once per event.
- [[backend/frameworks/axum/07-more-than-one-service/070-splitting-out-a-microservice-4|070 — Splitting Out a Microservice 4: The Notifications Service]]: the second program with its own database and settings, idempotent handlers, a gRPC call to the API for contact details, and the whole system running with one service stopped and started.
- [[backend/frameworks/axum/07-more-than-one-service/071-message-brokers-1|071 — Message Brokers 1: RabbitMQ, Retries and Dead Letters]]: one interface for the bus, publisher confirms, retries that wait, and dead letters.
- [[backend/frameworks/axum/07-more-than-one-service/072-message-brokers-2|072 — Message Brokers 2: Kafka, Order and Choosing]]: partitions keyed by order id, what keeping order costs, Azure Service Bus compared, and what Mama Put runs.
- [[backend/frameworks/axum/07-more-than-one-service/073-calling-services-safely-1|073 — Calling Other Services Safely 1: Deadlines and Retries]]: why slow is worse than down, a deadline on every call, and retries that back off.
- [[backend/frameworks/axum/07-more-than-one-service/074-calling-services-safely-2|074 — Calling Other Services Safely 2: Circuit Breakers and Fallbacks]]: a breaker with three states, fallbacks, bulkheads, and the same habits for Paystack.
- [[backend/frameworks/axum/07-more-than-one-service/075-calling-services-safely-3|075 — Calling Other Services Safely 3: Who's Calling?]]: short-lived service tokens signed with each service's own key, checked per method in a Tower layer with default deny and a test that every method has a rule, and TLS.
- [[backend/frameworks/axum/07-more-than-one-service/076-api-gateway|076 — API Gateway: One Front Door]]: one gateway for both services, the edge jobs done once, and a login check with the API's public keys.
- [[backend/frameworks/axum/07-more-than-one-service/077-sagas-1|077 — Sagas 1: Booking a Rider, Step by Step]]: delivery orders, orchestration, a pure state machine, and commands that survive crashes.
- [[backend/frameworks/axum/07-more-than-one-service/078-sagas-2|078 — Sagas 2: When No Rider Comes]]: a second attempt, deadlines, compensations that always finish, late answers, and the point of no return.
- [[backend/frameworks/axum/07-more-than-one-service/079-cqrs-1|079 — CQRS 1: A Board Shaped for the Kitchen]]: a read model for the kitchen screen, filled from events, where newer versions win.
- [[backend/frameworks/axum/07-more-than-one-service/080-cqrs-2|080 — CQRS 2: Rebuilding the Board from History]]: replays from the outbox, a new read model with no gap, a blue-green swap, and a drift check.

### Part 7: production
- [[backend/frameworks/axum/08-production/081-observability-1|081 — Observability 1: Logs]]: one shared crate setting up logging for every program, JSON lines with the spans they happened in, levels, what never to log, and a `Debug` that can't leak personal details.
- [[backend/frameworks/axum/08-production/082-observability-2|082 — Observability 2: Following One Action]]: the trace id carried by `traceparent` through HTTP, gRPC, the outbox and NATS, so one payment shows as one trace across three programs, in the logs and in Jaeger.
- [[backend/frameworks/axum/08-production/083-observability-3|083 — Observability 3: Metrics and Alerts]]: the golden signals and business numbers with the `metrics` crate, HTTP metrics by route never by path, Prometheus reading all three programs, and alerts on what customers feel, checked by promtool.
- [[backend/frameworks/axum/08-production/084-async-pitfalls-in-production|084 — Async Pitfalls in Production]]: blocking the runtime, locks and awaits, waits that should run together, cancellation, `Send`, background tasks that die silently, compile times, and when async is the wrong choice, all in Mama Put's own code.
- [[backend/frameworks/axum/08-production/085-load-testing-1|085 — Load Testing 1: k6 and the Lunch Rush]]: a smoke test and a realistic lunch rush, with pass and fail written down first.
- [[backend/frameworks/axum/08-production/086-load-testing-2|086 — Load Testing 2: Stress, Spikes, Soaks and WebSockets]]: finding the limit, surviving the spike, and running long enough to see leaks.
- [[backend/frameworks/axum/08-production/087-slos-and-chaos-1|087 — SLOs and Chaos 1: How Reliable Is Reliable Enough]]: targets in customers' terms, an error budget, and burn-rate alerts.
- [[backend/frameworks/axum/08-production/088-slos-and-chaos-2|088 — SLOs and Chaos 2: Breaking Things on Purpose]]: Toxiproxy between the API and its dependencies, and experiments that find what the defences missed.
- [[backend/frameworks/axum/08-production/089-breaking-it-on-purpose-1|089 — Breaking It on Purpose 1: Accounts and Sessions]]: your scenarios as tests, password reset, and sessions that end at once.
- [[backend/frameworks/axum/08-production/090-breaking-it-on-purpose-2|090 — Breaking It on Purpose 2: Input, Money, Networks and Operations]]: every route checked from the OpenAPI document, double taps, slow connections, and a restored backup.
- [[backend/frameworks/axum/08-production/091-production-config-and-docker-1|091 — Production Config and Docker 1: Config, Health and Shutdown]]: every setting read once with all problems reported together, a `Secret` type and `_FILE`, liveness and readiness, draining, stopping on SIGTERM, a self-checking health command, and whether Rust was the right choice.
- [[backend/frameworks/axum/08-production/092-production-config-and-docker-2|092 — Production Config and Docker 2: Least Power and the Dockerfile]]: a database user that can't drop tables, migrations as their own step, and a small, safe image.
- [[backend/frameworks/axum/08-production/093-production-config-and-docker-3|093 — Production Config and Docker 3: The Whole System in Compose]]: one file and one command for everything, in order, with one door open.
- [[backend/frameworks/axum/08-production/094-scaling-out-1|094 — Scaling Out 1: Three Copies Behind the Gateway]]: three API copies under one name, a gateway that finds, checks and picks the least busy, and deploys one copy at a time.
- [[backend/frameworks/axum/08-production/095-scaling-out-2|095 — Scaling Out 2: Everything That Assumed One Copy]]: metrics from every copy, a connection budget, photos in object storage, and what's fine to keep per copy.
- [[backend/frameworks/axum/08-production/096-read-replicas-and-partitioning-1|096 — Read Replicas and Partitioning 1: A Second Database for Reads]]: a streaming replica, which reads may use it, read-your-own-writes, lag, and promoting it.
- [[backend/frameworks/axum/08-production/097-read-replicas-and-partitioning-2|097 — Read Replicas and Partitioning 2: One Table a Month]]: a partitioned outbox, months moved by detaching them, and when not to partition.
- [[backend/frameworks/axum/08-production/098-ci-and-deployment-1|098 — CI and Deployment 1: A Pipeline That Checks Every Change]]: a GitHub Actions pipeline that checks, tests against real Postgres and NATS, builds images by commit and deploys over a single-command SSH key, rolling deploys, rollback, and expand-and-contract migrations.
- [[backend/frameworks/axum/08-production/099-dns-and-tls|099 — DNS and TLS: A Name and a Padlock]]: records for the API and for email, moving servers safely, and a certificate that renews itself.
- [[backend/frameworks/axum/08-production/100-ci-and-deployment-2|100 — CI and Deployment 2: A Server and a Deploy]]: Caddy for HTTPS, a production Compose file, and a deploy that checks itself and rolls back.
- [[backend/frameworks/axum/08-production/101-ci-and-deployment-3|101 — CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]: expand and contract, rolling back by hand, Dependabot, and a safe pipeline.
- [[backend/frameworks/axum/08-production/102-kubernetes-and-terraform-1|102 — Kubernetes and Terraform 1: Servers from Files]]: Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster.
- [[backend/frameworks/axum/08-production/103-kubernetes-and-terraform-2|103 — Kubernetes and Terraform 2: Mama Put on Kubernetes]]: Deployments spread across nodes, a headless Service, cert-manager, rolling updates and CI deploys with kubectl.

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
