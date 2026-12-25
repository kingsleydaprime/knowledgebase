---
id: f242bb81-717b-4649-ae9d-5a416c43f957
---

# Introduction to Axum

**Axum is a framework for building web servers in Rust that is very fast, and catches many mistakes before the code ever runs.**

## Before you start
<!-- bite: f8a4d24d-86e3-4edc-8db2-73e111c7b098 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You do not need to know Rust yet; each lesson explains the Rust it uses, and [[languages/03-rust/01-installing-and-setting-up-rust|Installing and Setting Up Rust]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say what Axum is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API in Rust, from a first server to a production system.
4. Say what to have ready before the installing lesson: a terminal you can use, and an idea of what that lesson will set up for you. It works with Rust 1.85 or newer.

## What Axum is
<!-- bite: 7b94cf21-e8cf-4835-917f-479c3d8d4486 -->

You say which function answers an address. Axum turns each request into a call to it, and its return value into a response.

This subject builds one app, step by step: the Mama Put API in Rust.

Axum exists to add the missing piece to a fast Rust web stack. It is small on purpose, and it sits on top of three other Rust libraries that each do one job: Tokio, hyper, and Tower. Axum adds routing requests to your functions, in a way the compiler can check.

One claim stands out. A handler that takes a signed-in user as a parameter cannot be called unauthenticated. There is no path into the function body that skips that check. Forgetting the check, a classic cause of authorization bugs, is a compile error here, not a review comment.

Axum does not come with Rust. It is a crate you add to your project, which is why the installing lesson only sets up Rust and makes the empty project. Your first Axum server lesson is where Axum, Tokio, and tower-http are added and the first server is written.

Its concurrency model is async work on a runtime, usually Tokio. The costs are real: slower development for an ordinary service, compile times in minutes, and async complexity everywhere. The honest verdict is that Rust is usually the wrong tool for an ordinary service with a small team and a deadline. It earns its keep for infrastructure many services depend on.

## Think of it like this
<!-- bite: a60d9942-efb1-42fb-9e96-42f924258508 -->

Think of a professional kitchen where every ticket is checked before cooking starts. A dish that needs a signed-off customer can only reach the pass once the ticket proves who ordered it. If the ticket is missing that proof, the dish does not get quietly stopped halfway through. It cannot be made at all.

That is the picture behind Axum’s extractors. By the time your handler’s first line runs, the path parameter is already the right kind of value and the body has already been checked. Anything that failed never reached you.

The picture stops working on timing, and that difference is the whole point. A kitchen checks the ticket in the moment, when the order arrives. Axum’s compiler checks your code before anything runs at all, so a whole class of mistakes is refused at build time instead of being caught, or missed, during service.

## The key ideas, before you start
<!-- bite: c3a28c01-4a4f-458f-86af-05d05d5b96bf -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Axum runs on Tokio.** Handlers are async functions, so one server can wait on many slow databases and clients at once ([[backend/frameworks/axum/02-the-core-backend/002-what-axum-is-and-a-first-server|lesson 002]]).
2. **Extractors pull typed data out of the request.** A handler asks for an order body or a dish id, and Axum parses it or refuses the request before your code runs ([[backend/frameworks/axum/02-the-core-backend/003-routing-and-extractors|lesson 003]]).
3. **Middleware comes as layers.** Logging, timeouts and checks are layers wrapped around the routes, borrowed from the Tower library ([[backend/frameworks/axum/02-the-core-backend/004-middleware|lesson 004]]).
4. **Errors are values.** A handler returns either a reply or an error, and each error type knows which reply it becomes ([[backend/frameworks/axum/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/axum/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/axum/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] to [[backend/frameworks/axum/02-the-core-backend/018-transactions-and-isolation-4|lesson 018]]).

## What you will learn in this subject
<!-- bite: a5910964-675b-497f-bb6f-415f52c989b7 -->

The subject has eight sections. Every lesson adds to the same Mama Put API, ends with the project structure so far, and explains the Rust it used.

- **01 Getting set up**: installing and setting up Axum’s toolchain, so the empty project exists before any route is written.
- **02 The core backend**: your first Axum server, routing and extractors, middleware, structuring, state and dependency injection, validation, errors, data with PostgreSQL, and transactions in four parts. An optional ORM detour follows Data with PostgreSQL 3.
- **03 Designing the API properly**: listing pages in four parts, indexes and query plans, versioning in three parts, and API documentation.
- **04 Who can do what**: authentication, authorization, security, idempotency, and testing.
- **05 What real products need**: payments and webhooks, background jobs, caching, short links, real-time kitchen updates, and WebSockets chat.
- **06 Other ways to talk**: the same data through GraphQL, gRPC, and an MCP server in production.
- **07 More than one service**: a second notifications service, message brokers, calling services safely, a gateway, sagas, and CQRS.
- **08 Production**: observability, async pitfalls, load testing, reliability and chaos, breaking it on purpose, Docker, scaling, replicas and partitioning, deployment pipelines, DNS and TLS, Kubernetes and Terraform.

## Check your understanding
<!-- bite: 2556d1cf-e9ff-4bf8-8086-3573f98eaa65 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1aa6006b" -->
   Which libraries sit underneath an Axum app, each doing one job?

   - [x] Tokio, hyper, and Tower, with Axum adding routing those three do not provide
   - [ ] A built-in database, validation library, and admin pages
   - [ ] Only Axum itself, with nothing underneath it

   <details><summary>Answer</summary>

   Tokio, hyper, and Tower underneath, each doing one job. Axum adds the routing, checked by the compiler, that the stack was missing.

   </details>

2. <!-- q: open id="bd40e876" -->
   In your own words: why can a handler that takes a signed-in user as a parameter not be called unauthenticated?

   <details><summary>Answer</summary>

   There is no path into the function body that skips the extractor which produces that signed-in user. If the check has not happened, the handler cannot be called at all, so forgetting the check is a compile error rather than a runtime hole.

   </details>

3. <!-- q: gap id="73d8e687" answers="Tokio" -->
   Axum’s async work usually runs on a runtime called ___.

   <details><summary>Answer</summary>

   Tokio. It is the usual runtime under Axum’s async model.

   </details>

## Before moving on
<!-- bite: e59093e8-6ab3-4586-a673-7f036a86dd51 -->

You now know that Axum adds compiler-checked routing on top of Tokio, hyper, and Tower, that this subject builds the Mama Put API in Rust in eight sections, and that the installing lesson comes next.

**Done when** you can summarise, in your own words, what Axum is for, name the sections 01 to 08, say what you will build, and say what to have ready before the installing lesson.

**Next:** [[backend/frameworks/axum/01-getting-set-up/001-installing-and-setting-up-axum|001 — Installing and Setting Up Axum]]

## Related
<!-- bite: 3da0a2d8-9ca1-455a-9e4d-b187da0543ad -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/axum/01-getting-set-up/001-installing-and-setting-up-axum|001 — Installing and Setting Up Axum]]

## About this lesson
<!-- bite: 1cf6fc00-f47f-4e90-ac0b-022d7f7ec6ec -->

**Level:** beginner, before the installing lesson. **Covers:** what Axum is, what you will build, and the route through sections 01 to 08. **Sources:** the Axum subject index and the installing lesson that follows this one.
