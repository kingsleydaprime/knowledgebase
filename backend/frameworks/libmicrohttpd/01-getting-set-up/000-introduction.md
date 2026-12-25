---
id: 6aed79fb-2326-4fda-b0f4-205e8360a6cf
---

# Introduction to libmicrohttpd

**libmicrohttpd is a small GNU library that adds an HTTP server to a C program, calling one callback you provide for every request.**

## Before you start
<!-- bite: 15cf0fa7-0de5-4bdd-af06-fac3b44c77ab -->

This subject lives in C: see [[languages/04-c/index|the C course]]. Nothing needs installing to read it.

By the end of this lesson you can:

1. Say in your own words what libmicrohttpd is and how a request reaches your code.
2. Explain when its smallness is the attraction.
3. Distinguish it from the fuller framework built on top of it.
4. Describe the route, and name the next step, 001, which sets up the C toolchain, an editor and curl, the Mama Put project, and the PostgreSQL image, each with a check that it works.

## What libmicrohttpd is
<!-- bite: ab225502-4f9d-4f01-8254-b0de29279d7b -->

There is no separate server program to run beside yours: the library sits inside your program and hands each request to your code.

Why does something so small exist? For the existing program: it is the usual choice when a program already running needs a web interface, because it fits inside the event loop you already have. No rebuild — add the hatch and answer the bell.

When is it chosen? When the program is already there, in C and running its own loop, and needs a web face without a rebuild. Ulfius shows the other direction: fuller, built on this library, adding routes, JSON and a middleware-style chain. Small and added-on, versus full and on top — that contrast places libmicrohttpd.

One caution travels with every C subject here: before shipping any C server, read the sockets subject's lesson on parsing HTTP safely.

## Think of it like this
<!-- bite: daeae211-7bab-4866-9774-3f67855382ae -->

Think of a workshop that already runs well — benches busy, tools in order — and now needs to take orders from the street. libmicrohttpd is a small serving hatch cut into the wall: one opening, one bell, and a single person whose job is to step to the hatch whenever the bell rings. You do not rebuild the workshop around the hatch; the workshop carries on, and the hatch simply calls you over when someone arrives.

That person is the callback: one callback from you, called for every request. Everything else is still yours to handle.

Where the analogy stops: a hatch does not sort orders or keep a ledger. The library adds the HTTP server; routing and JSON handling are what a fuller framework adds on top. Knowing where the hatch's job ends is the point.

## The key ideas, before you start
<!-- bite: 2f5033d0-f86a-4725-9ca4-b1f5244c5f11 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **One callback answers every request.** The library calls your one function for each request, whatever its address ([[backend/frameworks/libmicrohttpd/02-the-core-backend/002-libmicrohttpd|lesson 002]]).
2. **You do the routing.** Inside that callback, you read the address and method and choose what runs ([[backend/frameworks/libmicrohttpd/02-the-core-backend/003-routing|lesson 003]]).
3. **Middleware wraps every request.** Logging, timing and checking who is calling are written once and run around all the handlers ([[backend/frameworks/libmicrohttpd/02-the-core-backend/004-middleware|lesson 004]]).
4. **In C, every byte is yours to check.** Nothing stops a request from being longer than you expected, so every length is checked before it is copied ([[backend/frameworks/libmicrohttpd/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/libmicrohttpd/02-the-core-backend/008-validation-2|lesson 008]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/libmicrohttpd/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/libmicrohttpd/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: 99429ca4-def8-4a9b-8c36-0ed8f4843864 -->

You build one long project — a food-ordering API, built step by step the libmicrohttpd way, in the same order as every framework subject. Each planned lesson ends with the project so far and explains the C it used.

Read this route as a plan: 001 and most stops after it are still to write. Only the titles are fixed so far — yet they already promise the full backend build, reached from this small starting point.

- **Getting set up** — 001 (still to write): toolchain, editor and curl, the Mama Put project, and the PostgreSQL image, each checked.
- **Part 1: the core backend** — the library itself, routing, middleware, structure, validation, errors, data.
- **Part 2: designing the API properly** — listing and filtering, indexes, versioning, API documentation.
- **Part 3: who can do what** — authentication, authorisation, security, idempotency, testing.
- **Part 4: what real products need** — payments and webhooks, background jobs, caching, short links, real-time.
- **Part 5: other ways to talk** — GraphQL, a second service over gRPC and events, a server for AI assistants.
- **Part 6: more than one service** — splitting services, brokers, safe service-to-service calling, gateway, sagas, CQRS.
- **Part 7: production** — observability, profiling, load testing, production configuration, scaling, deployment.

## Check your understanding
<!-- bite: 149e37a3-cf2c-4831-911e-7c28dd058691 -->

Try each one before you open the answer.

1. <!-- q: mcq id="854c588d" -->
   A program already running in C, with its own event loop, suddenly needs a web interface. Why is libmicrohttpd the right fit?

   - [x] It is a small library that adds an HTTP server inside the program, and can run inside the event loop you already have
   - [ ] It replaces the program with a complete framework, routing and all
   - [ ] It runs as a separate server elsewhere and the program never sees requests
   - [ ] It rewrites the program in another language with a web face built in

   <details><summary>Answer</summary>

   Smallness and fit: it adds an HTTP server inside your program and can run inside the event loop you already have.

   </details>

2. <!-- q: gap id="3ad580c1" answers="callback" -->
   You give libmicrohttpd one ___, and it calls that for every request.

   <details><summary>Answer</summary>

   One callback, called for every request. Handling what arrives is your code's job.

   </details>

3. <!-- q: open id="9f499362" -->
   In your own words: how is libmicrohttpd different from the fuller C framework built on top of it?

   <details><summary>Answer</summary>

   libmicrohttpd adds the HTTP server and calls your one callback per request. Ulfius adds routes, JSON and a middleware-style chain over it.

   </details>

## Before moving on
<!-- bite: 59d81aa4-d891-4bb2-8c82-d5a181d45b8e -->

**Done when** you can summarise this in your own words: what the library adds, when smallness is the attraction, and that the route is still to write.

**Next:** [[backend/frameworks/libmicrohttpd/01-getting-set-up/001-installing-and-setting-up-libmicrohttpd|001 — Installing and Setting Up libmicrohttpd]]. That lesson is still to write; when it arrives it will cover the toolchain, the project and the database image, each with a check that it works.

## Related
<!-- bite: d59cc663-f9d2-4bea-af83-af48998bebdf -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/libmicrohttpd/01-getting-set-up/001-installing-and-setting-up-libmicrohttpd|001 — Installing and Setting Up libmicrohttpd]]

## About this lesson
<!-- bite: d3832c57-4807-45f2-9953-9df8bd09f600 -->

- **Level:** introductory.
- **Covers:** what libmicrohttpd is, when its smallness is the point, and the planned route of this subject.
- **Sources:** the libmicrohttpd subject index and the title and description of its 001 lesson there. No versions, commands or lesson content beyond those titles are claimed here.
