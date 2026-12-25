---
id: 1b09fba0-10bf-43ff-a574-0dc5b3c73b8a
---

# Introduction to Kore

**Kore is a full web framework for C, built around security, with routing, TLS, WebSockets and PostgreSQL support built in.**

## Before you start
<!-- bite: 4b865f92-c7a0-48ba-a944-56f3e1aa5f2d -->

Kore is a C subject: see [[languages/04-c/index|the C course]]. Nothing needs installing to read it.

By the end of this lesson you can:

1. Say in your own words what Kore is and what "built around security" means here.
2. Name the parts Kore has built in.
3. Describe the planned route, and tell which of it is still to write.
4. Name the next step, 001, which sets up the C toolchain, an editor and curl, the Mama Put project, and the PostgreSQL image, each with a check that it works.

## What Kore is
<!-- bite: 11f0507c-12ae-4538-b792-9c934a5505a6 -->

None of that is bolted on afterwards. For a C backend, where a bare library often leaves you to assemble the server yourself, that completeness is the point: one framework, with the sensitive parts already inside it.

The security claim is specific, and worth saying plainly. Kore's worker processes run with the least power possible. So the promise is not merely that the framework tries to keep attackers out; it is that a successful break-in is contained, because the captured worker reaches little. Damage staying small is a design goal, stated up front in the framework's own description.

When is Kore chosen? When the backend is in C and security is the headline concern — when you want a full framework rather than a bare server library, and you want that containment built in. Reader comfort with C comes first; the framework lessons build on it.

One caution travels with every C subject here: before shipping any C server, read the sockets subject's lesson on parsing HTTP safely.

## Think of it like this
<!-- bite: adbdf121-9440-4c64-a45d-0222d64a9727 -->

Think of a bank branch where each clerk can only open their own drawer. The doors, the counters and the safe are part of the building, not brings-your-own furniture, and no clerk carries a master key just in case it is handy. If someone forces one clerk's drawer, they still do not get the keys to the whole branch.

Kore's worker processes are drawn the same way: each runs with the least power possible, so if an attacker breaks one, the damage stays small. That is the whole security idea in one picture — limit what a captured worker can reach, rather than trusting that none will be captured.

Where the analogy stops: a worker reaches exactly what the framework lets it reach. The picture explains the intention; how it is set up is lesson territory still to write.

## The key ideas, before you start
<!-- bite: a4cf0213-0ebd-4990-b0ec-9eaa6091aa4d -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Security comes first.** Kore runs its workers separated from each other with as few rights as possible, so one broken request does less harm ([[backend/frameworks/kore/02-the-core-backend/002-kore|lesson 002]]).
2. **Routes live in a config file.** The config lists each address and the C function that handles it ([[backend/frameworks/kore/02-the-core-backend/003-routing|lesson 003]]).
3. **Input is checked by validators.** Rules in the config check each parameter before your handler sees it ([[backend/frameworks/kore/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/kore/02-the-core-backend/008-validation-2|lesson 008]]).
4. **PostgreSQL support is built in.** Kore talks to the database without blocking the worker while it waits ([[backend/frameworks/kore/02-the-core-backend/011-data-with-postgres-1|lesson 011]] to [[backend/frameworks/kore/02-the-core-backend/013-data-with-postgres-3|lesson 013]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/kore/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/kore/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: 9fb03344-3b68-46eb-afdb-2f867b0c31f3 -->

You build one long project — a food-ordering API, built step by step the Kore way, in the same order as every framework subject. Each planned lesson ends with the project so far and explains the C it used.

Read this route as a plan: 001 and most stops after it are still to write. Only the titles are fixed so far.

- **Getting set up** — 001 (still to write): toolchain, editor and curl, the Mama Put project, and the PostgreSQL image, each checked.
- **Part 1: the core backend** — Kore itself, routing, middleware, structuring a Kore app, validation, errors, data.
- **Part 2: designing the API properly** — listing and filtering, indexes, versioning, API documentation.
- **Part 3: who can do what** — authentication, authorisation, security, idempotency, testing.
- **Part 4: what real products need** — payments and webhooks, background jobs, caching, short links, real-time.
- **Part 5: other ways to talk** — GraphQL, a second service over gRPC and events, a server for AI assistants.
- **Part 6: more than one service** — splitting services, brokers, safe service-to-service calling, gateway, sagas, CQRS.
- **Part 7: production** — observability, profiling, load testing, production configuration, scaling, deployment.

## Check your understanding
<!-- bite: a488197f-4b47-4e02-83a1-f4ff199b37c5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c8bcd39a" -->
   Kore is built around security, for one concrete reason. Which is it?

   - [x] Its worker processes run with the least power possible, so a break-in stays small
   - [ ] It has no workers at all, so nothing can be captured
   - [ ] It hides its routes so attackers cannot find them
   - [ ] It stores no data, so there is nothing to damage

   <details><summary>Answer</summary>

   Least power per worker: a captured worker reaches little, so the damage stays small.

   </details>

2. <!-- q: gap id="2ed35621" answers="C" -->
   Kore is a full web framework for ___, with routing and PostgreSQL support built in.

   <details><summary>Answer</summary>

   C. Kore is the C subject here, built on the C course, with TLS and WebSockets also built in.

   </details>

3. <!-- q: open id="27538029" -->
   In your own words: what does "full web framework" buy a C programmer, compared with starting from a bare server library?

   <details><summary>Answer</summary>

   The pieces arrive together: routing, TLS, WebSockets and PostgreSQL support are built in, not assembled by you around a bare server.

   </details>

## Before moving on
<!-- bite: 0a734a80-936a-4758-a53e-0b1dac361cf9 -->

**Done when** you can say in your own words: what Kore is, what its least-power workers are for, and that the subject route is a plan whose lessons are still to write.

**Next:** [[backend/frameworks/kore/01-getting-set-up/001-installing-and-setting-up-kore|001 — Installing and Setting Up Kore]]. That lesson is still to write; when it arrives it will cover the toolchain, the project and the database image, each with a check that it works.

## Related
<!-- bite: ad62e2b3-78c5-4ddd-9158-1ad199e9d827 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/kore/01-getting-set-up/001-installing-and-setting-up-kore|001 — Installing and Setting Up Kore]]

## About this lesson
<!-- bite: 63f1885a-4759-4277-a0b2-a40e79254796 -->

- **Level:** introductory.
- **Covers:** what Kore is, its security headline, and the planned route of this subject.
- **Sources:** the Kore subject index and the title and description of its 001 lesson there. No versions, commands or lesson content beyond those titles are claimed here.
