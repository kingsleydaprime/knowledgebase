---
id: 2939dd00-913b-4987-8246-8218dbf6341a
---

# Introduction to FastAPI

**FastAPI is a Python framework for building JSON APIs, where your type hints become the rules.**

## Before you start
<!-- bite: f7d4c104-67b4-4c92-aa39-bf7db43adb1c -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You do not need to know Python well yet; each lesson explains the Python it uses, and [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say what FastAPI is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API in Python, from a first server to a production system.
4. Say what to have ready before the installing lesson: a terminal you can use, and an idea of what that lesson will set up for you. It works with Python 3.11 or newer.

## What FastAPI is
<!-- bite: 4fd22df5-a569-4228-8c67-af9a87f87d49 -->

You write a function with typed parameters, and FastAPI uses those types to read the request, check it, and write the API documentation. Because one set of types does all three jobs, they cannot drift apart.

This subject builds one app, step by step: the Mama Put API in Python.

FastAPI exists to take the request boundary off your hands. In many frameworks you read raw input, check it yourself, and write documentation describing checks you already did, so the three can quietly disagree. FastAPI reads your type hints and uses them for all three.

FastAPI does not come with Python. It is a package you add to your project, which is why the installing lesson only sets up Python and makes the empty project. Your first FastAPI server lesson is where FastAPI and its server program are added, and where the first server is written.

Its concurrency model is ASGI and async. One event loop runs async handlers, and plain handlers run in a thread pool. That split matters early, because a blocking call inside an async handler freezes every other request the loop is serving. The subject meets that trap in its second lesson, so you meet it before it ships.

People choose FastAPI when the main problem is a JSON API whose input must be read, checked, and documented from one description. It gives you no service layer, so the layering of your own app is still yours to build.

## Think of it like this
<!-- bite: 269a851b-dc07-40c3-987e-e911f50fca95 -->

Think of a printed form with labelled boxes. The labels say what belongs in each box, a checker at the counter refuses a form with the wrong kind of thing in a box, and a notice on the wall shows visitors a copy of the same form so they can see what to write.

In FastAPI, your type hints are those labels. They tell the framework how to read what arrived, they are turned into checks on the request, and they are also used to write the API documentation. One printed sheet doing all three jobs is the picture to keep.

The picture stops where the form starts acting. A paper form does not run your code or wait for a database. FastAPI’s types describe the doorway into the handler. Everything after that is still your code.

## The key ideas, before you start
<!-- bite: 4e69b35b-a511-45f1-9c3b-6218f00f7f27 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Your type hints are the rules.** Declare that an order has a dish and a quantity, and FastAPI checks every request against that shape ([[backend/frameworks/fastapi/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/fastapi/02-the-core-backend/008-validation-2|lesson 008]]).
2. **The API documents itself.** The same types produce live documentation you can try in the browser ([[backend/frameworks/fastapi/03-designing-the-api-properly/023-api-docs-1|lesson 023]]).
3. **Dependencies are declared, not fetched.** A handler lists what it needs, such as a database session, and FastAPI supplies it ([[backend/frameworks/fastapi/02-the-core-backend/006-wiring-dependencies|lesson 006]]).
4. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/fastapi/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/fastapi/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/fastapi/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you will learn in this subject
<!-- bite: d077d0e0-ce4a-4277-995c-027e696e5f0b -->

The subject has eight sections. Every lesson adds to the same Mama Put API, ends with the project structure so far, and explains the Python it used.

- **01 Getting set up**: installing and setting up FastAPI’s toolchain, so the empty project exists before any route is written.
- **02 The core backend**: your first FastAPI server, routing, middleware, structuring, wiring dependencies, validation, errors, data with PostgreSQL, and transactions. An optional ORM detour follows Data with PostgreSQL 3.
- **03 Designing the API properly**: listing pages, indexes and query plans, versioning, and API documentation.
- **04 Who can do what**: authentication, authorization, security, idempotency, and testing.
- **05 What real products need**: payments and webhooks, background jobs, caching, short links, real-time kitchen updates, and WebSockets chat.
- **06 Other ways to talk**: the same data through GraphQL, gRPC, and an MCP server in production.
- **07 More than one service**: a second notifications service, message brokers, calling services safely, a gateway, sagas, and CQRS.
- **08 Production**: observability, profiling, load testing, reliability and chaos, breaking it on purpose, Docker, scaling, replicas and partitioning, deployment pipelines, DNS and TLS, Kubernetes and Terraform.

## Check your understanding
<!-- bite: 47ba8dd1-26e7-4861-992c-83b497a1e9e1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fd52ef2e" -->
   In FastAPI, what does one set of type hints do?

   - [x] It reads the request, checks it, and writes the API documentation
   - [ ] It replaces the need for a database and tests
   - [ ] It chooses the project structure for you

   <details><summary>Answer</summary>

   It reads the request, checks it, and writes the API documentation. Because one set of types does all three jobs, they cannot drift apart.

   </details>

2. <!-- q: open id="7d97a7d8" -->
   In your own words: why does a blocking call inside an async FastAPI handler cause trouble for other requests?

   <details><summary>Answer</summary>

   One event loop runs the async handlers. While that loop is stuck in a blocking call, it cannot serve the other requests waiting on it, so they all freeze together. Plain handlers avoid this by running in a thread pool instead.

   </details>

3. <!-- q: gap id="74602f3e" answers="pool" -->
   In FastAPI, plain handlers run in a thread ___, while async handlers run on the event loop.

   <details><summary>Answer</summary>

   Pool. The thread pool is what lets a plain handler block without freezing the loop.

   </details>

## Before moving on
<!-- bite: fbac4c4b-fd48-41b6-ba89-75f2fe0d8f24 -->

You now know that FastAPI turns your type hints into the rules for reading, checking, and documenting a JSON API, that this subject builds the Mama Put API in eight sections, and that the installing lesson comes next.

**Done when** you can summarise, in your own words, what FastAPI is for, name the sections 01 to 08, say what you will build, and say what to have ready before the installing lesson.

**Next:** [[backend/frameworks/fastapi/01-getting-set-up/001-installing-and-setting-up-fastapi|001 — Installing and Setting Up FastAPI]]

## Related
<!-- bite: e84775c5-19cd-4f75-a26c-5171a65b7fed -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/fastapi/01-getting-set-up/001-installing-and-setting-up-fastapi|001 — Installing and Setting Up FastAPI]]

## About this lesson
<!-- bite: cc6f8a67-1313-40a4-ba5c-232020171007 -->

**Level:** beginner, before the installing lesson. **Covers:** what FastAPI is, what you will build, and the route through sections 01 to 08. **Sources:** the FastAPI subject index and the installing lesson that follows this one.
