---
id: f14ce5c2-d51d-48c0-9c71-cfce7e4d49c4
---

# Introduction to Flask

**Flask is a small Python web framework that gives you routing and very little else.**

## Before you start
<!-- bite: 22dfa82d-d2a0-4e91-9221-26872c0dd72f -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You do not need to know Python well yet; each lesson explains the Python it uses, and [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say what Flask is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API in Python, from a first server to a production system.
4. Say what to have ready before the installing lesson: a terminal you can use, and an idea of what that lesson will set up for you. It works with Python 3.11 or newer.

## What Flask is
<!-- bite: aa7841c8-f69f-4d6b-8266-6a8e6d85791a -->

You add a database, validation, and structure yourself, usually through packages. That makes Flask easy to start with, and it grows in whatever direction you push it.

This subject builds one app, step by step: the Mama Put API in Python.

Flask exists to do one job well: matching a request to the function that answers it. You write a function for an address, and Flask works out which function answers each request. How input is checked, how the code is organised, and how the pieces are wired together are choices you make and build yourself.

Flask does not come with Python. It is a package you add to your project, which is why the installing lesson only sets up Python and makes the empty project. Your first Flask server lesson is where Flask itself is added and the first server is written.

Its concurrency model is WSGI and blocking: one request per worker thread or process. That is the honest starting point for scaling and deploying a Flask app in this subject, and later lessons in the route deal with running many copies of the app.

People choose Flask for server-rendered pages and small services, where its strongest remaining case sits. For a brand-new JSON API, FastAPI usually wins. The subject still builds the full Mama Put API in Flask, so you can see exactly what the minimalist trade costs and buys at every step.

## Think of it like this
<!-- bite: 63689a7f-d6e7-42d6-919c-91e70ea036bb -->

Picture a small roadside table with signposts. Each signpost says which address leads to which person: this way for the menu, that way for orders. Flask is those signposts. When a request arrives for an address, Flask works out which of your functions should answer it.

Everything else at the table is yours to bring. Your own notebooks for keeping records, your own way of checking an order form before you act on it, and your own helpers for anything the signposts do not cover. This subject adds those things one at a time, usually by adding a package.

The picture stops working where requests stop being simple. Signposts do not wait for a supplier, keep the books, or decide what to do when two customers want the last plate. Those are the database, validation, and business-rule jobs that this subject builds for you on top of Flask’s routing.

## The key ideas, before you start
<!-- bite: ad6d23c7-e2a1-477e-8f09-9e0537dbfa38 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Flask gives you routing and very little else.** Each address maps to a Python function, and you pick the other parts yourself ([[backend/frameworks/flask/02-the-core-backend/002-flask|lesson 002]] and [[backend/frameworks/flask/02-the-core-backend/003-routing|lesson 003]]).
2. **Blueprints split the app into parts.** Menu, orders and accounts each get their own group of routes, joined into one app ([[backend/frameworks/flask/02-the-core-backend/005-structuring-a-flask-app|lesson 005]]).
3. **Check what comes in before you trust it.** Every request body is checked at the door, so the rest of the code only ever sees a well-formed order ([[backend/frameworks/flask/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/flask/02-the-core-backend/008-validation-2|lesson 008]]).
4. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/flask/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/flask/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/flask/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/flask/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you will learn in this subject
<!-- bite: 879aacf9-7e3f-4214-a42d-f12b332f06a6 -->

The subject has eight sections. Every lesson adds to the same Mama Put API, ends with the project structure so far, and explains the Python it used.

- **01 Getting set up**: installing and setting up Flask’s toolchain, so the empty project exists before any route is written.
- **02 The core backend**: your first Flask server, routing, middleware, structuring, wiring dependencies, validation, errors, data with PostgreSQL, and transactions. An optional ORM detour follows Data with PostgreSQL 3.
- **03 Designing the API properly**: listing pages, indexes and query plans, versioning, and API documentation.
- **04 Who can do what**: authentication, authorization, security, idempotency, and testing.
- **05 What real products need**: payments and webhooks, background jobs, caching, short links, real-time kitchen updates, and WebSockets chat.
- **06 Other ways to talk**: the same data through GraphQL, gRPC, and an MCP server in production.
- **07 More than one service**: a second notifications service, message brokers, calling services safely, a gateway, sagas, and CQRS.
- **08 Production**: observability, profiling, load testing, reliability and chaos, breaking it on purpose, Docker, scaling, replicas and partitioning, deployment pipelines, DNS and TLS, Kubernetes and Terraform.

## Check your understanding
<!-- bite: 684d1f86-865f-4e0b-bb04-f03e7a479194 -->

Try each one before you open the answer.

1. <!-- q: mcq id="708124d5" -->
   What does Flask give you?

   - [x] Routing, and very little else
   - [ ] A database, validation, and structure built in
   - [ ] An async event loop with typed parameters

   <details><summary>Answer</summary>

   Routing, and very little else. A database, validation, and structure are added by you, usually through packages.

   </details>

2. <!-- q: open id="156210e8" -->
   In your own words: when is Flask at its strongest, and what usually wins for a new JSON API?

   <details><summary>Answer</summary>

   Flask’s strongest remaining case is server-rendered pages and small services. For a new JSON API, FastAPI usually wins.

   </details>

3. <!-- q: gap id="06185a3b" answers="blocking" -->
   Flask’s concurrency model is WSGI and ___, with one request per worker thread or process.

   <details><summary>Answer</summary>

   Blocking. One request occupies its worker thread or process until it is answered.

   </details>

## Before moving on
<!-- bite: b9e9f0c1-018d-48cd-a94a-2c6c01512a7f -->

You now know that Flask is routing and very little else, that this subject builds the Mama Put API in Python in eight sections anyway, so you can see what the minimalist trade costs at every step, and that the installing lesson comes next.

**Done when** you can summarise, in your own words, what Flask is for, name the sections 01 to 08, say what you will build, and say what to have ready before the installing lesson.

**Next:** [[backend/frameworks/flask/01-getting-set-up/001-installing-and-setting-up-flask|001 — Installing and Setting Up Flask]]

## Related
<!-- bite: 5f9f2c37-df2a-475c-b00e-4563350a4a32 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/flask/01-getting-set-up/001-installing-and-setting-up-flask|001 — Installing and Setting Up Flask]]

## About this lesson
<!-- bite: 8460590e-9e9d-4026-8c5b-a34a56c67ce8 -->

**Level:** beginner, before the installing lesson. **Covers:** what Flask is, what you will build, and the route through sections 01 to 08. **Sources:** the Flask subject index and the installing lesson that follows this one.
