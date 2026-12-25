---
id: 0c3ed20d-d639-4c65-811d-abac0e4993bb
---

# Introduction to Drogon

**Drogon is the most complete web framework for C++: routing, an ORM, WebSockets and coroutines in one package.**

## Before you start
<!-- bite: 53eac615-06cb-4fb4-be0a-415529a04cff -->

You need enough of [[languages/05-cpp/index|the C++ course]] to follow C++ code without the language becoming the puzzle. Nothing needs installing for this lesson.

By the end of this lesson you can:

1. Say in your own words what Drogon is and why it exists.
2. Place it in C++ and name the work the framework does around the language.
3. Describe the planned route, and tell which of it is still to write.
4. Name the next step, 001, and what it will cover when written.

## What Drogon is
<!-- bite: c350cbf8-2d94-49a7-9522-923d7b199674 -->

That completeness is the reason it exists. People write C++ backends for services that must be very fast, such as trading systems and game servers, and for a real application of that kind Drogon is the usual choice.

C++ has no runtime of its own for web work, so the framework brings one: usually an async event loop underneath, nearly always with asio doing the waiting. Coroutines stand out as what most changes C++ web work today.

When is Drogon chosen? When the backend is in C++ and needs to be very fast, typically a serious service rather than a small side project. This subject also holds lessons that are true of any C++ backend, such as JSON and when to choose C++ at all — the framework lessons and the host-language lessons sit side by side.

## Think of it like this
<!-- bite: f3633f86-dc63-4945-ace9-11deecf255d7 -->

Think of Drogon as moving into a fully fitted kitchen rather than an empty room with a tap. The counters are already there: a place for requests to arrive, a way to look things up in storage, and a way to keep a live conversation open while other work goes on. Your job is cooking — deciding what each dish should be — instead of first building every counter from boards.

Where the analogy stops: a fitted kitchen leaves every recipe choice to the cook. Drogon does not decide your routes or data — those choices are the later lessons — and how coroutines change the code's rhythm still has to be learned.

## The key ideas, before you start
<!-- bite: fb37de8c-66f1-4284-bd87-1121b6590982 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Drogon comes complete.** Routing, a database layer, WebSockets and async code are all in one package ([[backend/frameworks/drogon/02-the-core-backend/002-drogon|lesson 002]]).
2. **Controllers are classes that register themselves.** You write a class for, say, orders, and Drogon wires its routes up at startup ([[backend/frameworks/drogon/02-the-core-backend/004-routing|lesson 004]]).
3. **Middleware wraps every request.** Logging, timing and checking who is calling are written once and run around all the handlers ([[backend/frameworks/drogon/02-the-core-backend/005-middleware|lesson 005]]).
4. **The database client never blocks.** Drogon's own database layer waits for PostgreSQL without holding up other requests ([[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|lesson 013]] to [[backend/frameworks/drogon/02-the-core-backend/017-database-and-production|lesson 017]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|lesson 018]] and [[backend/frameworks/drogon/02-the-core-backend/019-transactions-and-isolation-2|lesson 019]]).

## What you'll learn in this subject
<!-- bite: 7c5f0cec-0636-4fbd-b183-ff5b49bb389e -->

You build one long project — a food-ordering API, built step by step the Drogon way, in the same order as every framework subject. Each planned lesson ends with the project so far and explains the C++ it used.

Drogon is in the active framework queue, so read this route as planned, not finished: 001 and most stops after it are still to write. Only the titles are fixed so far.

- **Getting set up** — 001 (still to write): toolchain, editor and curl, the Mama Put project, and the PostgreSQL image, each checked.
- **Part 1: the core backend** — Drogon and the C++ landscape, when to choose C++, routing, middleware, structure, validation, errors, JSON, data.
- **Part 2: designing the API properly** — listing and filtering, indexes, versioning, API documentation.
- **Part 3: who can do what** — authentication, authorisation, security, idempotency, testing.
- **Part 4: what real products need** — payments and webhooks, background jobs, caching, short links, real-time.
- **Part 5: other ways to talk** — GraphQL, a second service over gRPC and events, a server for AI assistants.
- **Part 6: more than one service** — splitting services, brokers, safe service-to-service calling, gateway, sagas, CQRS.
- **Part 7: production** — observability, profiling, load testing, production configuration, scaling, deployment.

## Check your understanding
<!-- bite: 777bee2f-76e8-4d33-8cd3-72377d372050 -->

Try each one before you open the answer.

1. <!-- q: mcq id="81128362" -->
   Drogon is "the most complete web framework for C++". Which list matches that claim?

   - [x] Routing, an ORM, WebSockets and coroutines in one package
   - [ ] Routing only, with everything else left to separate libraries
   - [ ] A database on its own, with no way to answer web requests
   - [ ] A language that replaces C++ for server work

   <details><summary>Answer</summary>

   Routing, an ORM, WebSockets and coroutines in one package — that completeness is its main claim.

   </details>

2. <!-- q: gap id="34a5671b" answers="C++" -->
   Drogon backends are written in ___, which is also the host language this subject assumes you already have.

   <details><summary>Answer</summary>

   C++. The subject assumes the C++ course, and C++ has no web runtime of its own, so the framework brings one underneath.

   </details>

3. <!-- q: open id="1e02bc44" -->
   In your own words: why would someone reach for a C++ backend such as Drogon, rather than a calmer stack?

   <details><summary>Answer</summary>

   Speed: services that must be very fast, like trading systems and game servers, for which Drogon is the usual choice.

   </details>

## Before moving on
<!-- bite: 6edbae8f-2f67-4fd3-8051-cd794a568447 -->

**Done when** you can say in your own words: what Drogon is, the host language it builds on, why a fast C++ service would choose it, and that the subject route is a plan whose lessons are still to write.

**Next:** [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|001 — Installing and Setting Up Drogon]]. That lesson is still to write; when it arrives it will cover the toolchain, the project and the database image, each with a check that it works.

## Related
<!-- bite: 7d88c33c-4fcd-4b47-af36-b62a4e0d0e64 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/drogon/01-getting-set-up/001-installing-and-setting-up-drogon|001 — Installing and Setting Up Drogon]]

## About this lesson
<!-- bite: ae5f8b5e-1a61-42ba-86e2-7d8b49773d54 -->

- **Level:** introductory.
- **Covers:** what Drogon is, where it sits in C++, and the planned route of this subject.
- **Sources:** the Drogon subject index and the title and description of its 001 lesson there. No versions, commands or lesson content beyond those titles are claimed here.
