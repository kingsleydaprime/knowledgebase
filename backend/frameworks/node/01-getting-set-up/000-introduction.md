---
id: fb2254b6-8525-4497-bd9e-6d7bdfcbaedc
---

# Introduction to Node.js

**Node.js is the program that runs JavaScript outside the browser, and it can be a web server on its own, with no framework at all.**

## Before you start
<!-- bite: a8e3c143-f01c-4758-91bb-3ecb0413dad8 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say in your own words what Node.js is and why it can double as a web server.
2. Place the built-in http module and the frameworks on it in one picture.
3. Describe the planned route, and tell which of it is still to write.
4. Name the next step, 001, and what it will cover when written.

## What Node.js is
<!-- bite: be2cd630-bf15-43cf-857e-4093645935e4 -->

It comes with a built-in http module, so you can take a request and send a response with nothing else installed. A web server, at the lowest level this folder teaches, is already inside the program.

Why does it exist in that form? Because JavaScript outside the browser still needs a runtime to execute it, and for backend work that runtime is itself server-shaped: it can sit listening for requests from the moment it starts. No framework is required to begin, which is what makes this subject the foundation under the framework subjects beside it.

Its concurrency model follows: one thread runs your JavaScript; waiting goes to libuv and returns as callbacks — hence async APIs everywhere, and never block the event loop. Node.js is chosen when the backend is JavaScript, when you want a server with no framework in the way, and whenever a subject builds on it: Express and NestJS both do, so what you learn here is true in both.

## Think of it like this
<!-- bite: 672da343-46ca-401f-9880-d8d6c75848b6 -->

Think of Node.js as the electricity supply a whole street depends on. One supply runs into every house, and each house wires it into lamps, heaters and kitchens of its own design. Express and NestJS, the frameworks built on Node.js, are two houses on that supply: different fittings, same current underneath.

That is why this subject comes first, before any framework subject. Learn how the supply behaves — one thread running your JavaScript, waiting handed off to be woken when the answer arrives — and the houses make sense afterwards.

Where the analogy stops: a supply does not decide what you plug in. Below every framework is the built-in http module, and many plain Node.js servers never grow a framework. Same current; the wiring is your choice.

## The key ideas, before you start
<!-- bite: 7009579f-96c3-41db-83d1-5c74d8369385 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Node can be a web server on its own.** It hands you each request, and you read the address and method yourself to decide what runs ([[backend/frameworks/node/02-the-core-backend/002-what-node-is-and-a-first-app|lesson 002]] and [[backend/frameworks/node/02-the-core-backend/003-routing|lesson 003]]).
2. **You build middleware yourself.** A middleware is just a function that wraps a handler, doing its work before or after it ([[backend/frameworks/node/02-the-core-backend/004-middleware|lesson 004]]).
3. **Check what comes in before you trust it.** Every request body is checked at the door, so the rest of the code only ever sees a well-formed order ([[backend/frameworks/node/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/node/02-the-core-backend/008-validation-2|lesson 008]]).
4. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/node/02-the-core-backend/009-errors-1|lesson 009]] to [[backend/frameworks/node/02-the-core-backend/011-error-handling|lesson 011]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/node/02-the-core-backend/016-transactions-and-isolation-1|lesson 016]] and [[backend/frameworks/node/02-the-core-backend/017-transactions-and-isolation-2|lesson 017]]).

## What you'll learn in this subject
<!-- bite: c220f398-238b-49a1-b2ff-60ec58250e4d -->

You build one long project — a food-ordering API, built step by step the Node.js way, in the same order as every framework subject. Each planned lesson ends with the project so far and explains the language features it used.

Read this route as a plan: 001 and most stops after it are still to write. Only the titles are fixed so far.

- **Getting set up** — 001 (still to write): toolchain, editor and curl, the Mama Put project, and the PostgreSQL image, each checked.
- **Part 1: the core backend** — first app, one request start to finish, routing, middleware, structure, validation, errors, data.
- **Part 2: designing the API properly** — listing and filtering, indexes, versioning, API documentation.
- **Part 3: who can do what** — authentication, authorisation, security, idempotency, testing.
- **Part 4: what real products need** — payments and webhooks, background jobs, caching, short links, real-time.
- **Part 5: other ways to talk** — GraphQL, a second service over gRPC and events, a server for AI assistants.
- **Part 6: more than one service** — splitting services, brokers, safe service-to-service calling, gateway, sagas, CQRS.
- **Part 7: production** — observability, profiling, load testing, production configuration, scaling, deployment.

## Check your understanding
<!-- bite: a6f25078-8be5-49ee-86e0-0a51186247a3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cd9f3037" -->
   You want the smallest possible Node.js web server, with no framework. What do you already have without installing anything extra?

   - [x] A built-in http module, enough to take a request and send a response
   - [ ] A framework bundled silently with Node.js
   - [ ] Nothing; Node.js can only run code a framework hands it
   - [ ] A database connection, ready to answer requests from storage

   <details><summary>Answer</summary>

   The built-in http module — no framework needed.

   </details>

2. <!-- q: gap id="fcca2a0c" answers="event loop" -->
   In Node.js, one thread runs your JavaScript, and waiting is handed off and returns later — a running rhythm called the ___.

   <details><summary>Answer</summary>

   The event loop: waiting goes to libuv and returns as callbacks — never block it.

   </details>

3. <!-- q: open id="c96d8f7d" -->
   In your own words: why does this subject come before the Express and NestJS subjects?

   <details><summary>Answer</summary>

   Both are built on Node.js and its built-in http module, so what you learn here is true in both.

   </details>

## Before moving on
<!-- bite: d8f28358-c051-43db-a127-e2297e316da1 -->

**Done when** you can say in your own words: what Node.js is, how it can be a server with no framework, why the frameworks sit on top of it, and that the subject route is a plan whose lessons are still to write.

**Next:** [[backend/frameworks/node/01-getting-set-up/001-installing-and-setting-up-node|001 — Installing and Setting Up Node.js]]. That lesson is still to write; when it arrives it will cover the toolchain, the project and the database image, each with a check that it works.

## Related
<!-- bite: 0214f927-9042-48dc-8f7a-53cda293529a -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/node/01-getting-set-up/001-installing-and-setting-up-node|001 — Installing and Setting Up Node.js]]

## About this lesson
<!-- bite: b6cdeb1b-ed4a-433a-9886-b491fe9e8486 -->

- **Level:** introductory.
- **Covers:** what Node.js is, its built-in server, its place under the JavaScript frameworks, and the planned route of this subject.
- **Sources:** the Node.js subject index and the title and description of its 001 lesson there. No versions, commands or lesson content beyond those titles are claimed here.
