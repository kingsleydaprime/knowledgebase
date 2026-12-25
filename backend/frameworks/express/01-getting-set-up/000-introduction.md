---
id: 46c1e0e8-dcde-4690-8a32-52b3072c7f27
---

# Introduction to Express

**Express is a small web framework for Node.js that gives you a router and a chain of middleware, and leaves the rest of the backend design to you.**

## Before you start
<!-- bite: 00b9c8e3-9c68-4585-b58a-0fbc795723bf -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You do not need to know TypeScript yet; each lesson explains the TypeScript it uses. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say what Express is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, from a first server to a production system.
4. Say what to have ready before the installing lesson: a terminal you can use, and an idea of what that lesson will set up for you.

## What Express is
<!-- bite: dc56d53b-bfd8-4499-9c0c-b2a9fb2a04ff -->

This subject builds one app, step by step: **Mama Put API**, the backend for a roadside food seller whose customers now order on their phones.

Express exists so you do not have to write the parts every web server needs by hand. You say, in effect, “when someone asks for this address, run this function”, and Express does that routing for you. It also gives you the chain of middleware: functions a request passes through, in order, before it is answered.

Everything else is yours to choose and build: how the code is organised, how input is checked, how errors are shaped, and how the pieces are wired together. That is freedom when you know what you are building, and a mess when you do not. This subject shows you how to build it well, starting by imposing structure early, with feature folders and a composition root still coming up in the core lessons.

Express runs on **Node.js**, the program that runs JavaScript outside a browser. The installing lesson therefore starts with Node.js, at version 24 LTS or newer, although any version from 23.6 works. Many companies run Express, and many newer frameworks copy its shape, so what you learn here carries over.

People choose Express when they want a router and freedom, rather than a framework that decides their structure for them. NestJS is the same platform with the structure decided for you, which is the choice to make when many people will touch the code and a shared layout matters more than freedom.

## Think of it like this
<!-- bite: 489e8a4c-07ea-4ad6-9d35-c69140d9a265 -->

Think of a food stall with one clear ordering counter. Express gives you that counter, and a queue forming in a fixed order in front of it. When a customer arrives with a request, the counter works out who should deal with it, and the people along the queue can check the order, pass it on, or stop it before it reaches the cook.

That is the shape of an Express app. You decide who serves what, what the menu rules are, and where the food is stored. Express itself only routes each request to the right function and runs your functions in the chain you arranged.

The picture stops where software begins. In code, each step can pass a request on, change it, answer it, or hand a problem to the error handler, so the order you arrange becomes part of the behaviour. Waiting for a database has no physical equivalent either. The counter pictures routing and order, not the whole system.

## The key ideas, before you start
<!-- bite: aafd9da1-c29c-494b-aa0a-be7a91d8b057 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Express is a router plus a chain of middleware.** It matches each request to a handler and runs shared steps around it, and leaves every other design choice to you ([[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|lesson 002]] to [[backend/frameworks/express/02-the-core-backend/004-middleware|lesson 004]]).
2. **Check what comes in before you trust it.** Every request body is checked at the door, so the rest of the code only ever sees a well-formed order ([[backend/frameworks/express/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/express/02-the-core-backend/008-validation-2|lesson 008]]).
3. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/express/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/express/02-the-core-backend/010-errors-2|lesson 010]]).
4. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/express/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/express/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).
5. **One thread serves everyone.** Node runs your code on a single thread with an event loop, so one slow calculation makes every other customer wait ([[backend/frameworks/express/08-production/078-profiling-and-the-event-loop|lesson 078]]).

## What you will learn in this subject
<!-- bite: aa1028ad-c185-41fc-9394-75946304dcb2 -->

The subject has eight sections. Every lesson adds to the same Mama Put API, ends with your project so far, and explains the TypeScript it used.

- **01 Getting set up**: installing and setting up Express, so the project exists before any route is written.
- **02 The core backend**: your first Express app, routing, middleware, structuring, wiring dependencies, validation, errors, data with PostgreSQL, and transactions. An optional ORM detour follows Data with PostgreSQL 3.
- **03 Designing the API properly**: listing pages, indexes and query plans, versioning, and API documentation.
- **04 Who can do what**: authentication, authorization, security, idempotency, and testing.
- **05 What real products need**: payments and webhooks, background jobs, caching, short links, real-time kitchen updates, and WebSockets chat.
- **06 Other ways to talk**: the same data through GraphQL, gRPC, and an MCP server in production.
- **07 More than one service**: a second notifications service, message brokers, calling services safely, a gateway, sagas, and CQRS.
- **08 Production**: observability, profiling, load testing, reliability and chaos, breaking it on purpose, Docker, scaling, replicas and partitioning, deployment pipelines, DNS and TLS, Kubernetes and Terraform.

## Check your understanding
<!-- bite: cf2fd4fd-6973-40c0-9dee-1800cbe3ddac -->

Try each one before you open the answer.

1. <!-- q: mcq id="22df03de" -->
   What does Express give you?

   - [x] A router and a chain of middleware, and nothing else
   - [ ] A database, validation and project structure built in
   - [ ] A finished application you only have to configure

   <details><summary>Answer</summary>

   A router and a chain of middleware, and nothing else. Structure, validation and how the code is wired together are yours to choose and build.

   </details>

2. <!-- q: open id="f42d7293" -->
   In your own words: why can Express’s freedom become a mess, and what does this subject teach you to impose early instead?

   <details><summary>Answer</summary>

   Because Express decides so little, a team can organise the code in incompatible ways until nobody can find where anything lives. The subject teaches you to impose feature folders and a composition root yourself, early, rather than waiting for the mess to form.

   </details>

3. <!-- q: gap id="11edc099" answers="Node.js" -->
   Express runs on ___, the program that runs JavaScript outside a browser.

   <details><summary>Answer</summary>

   Node.js. That is why the installing lesson starts by setting Node.js up.

   </details>

## Before moving on
<!-- bite: 2fc0e16d-1175-4d71-9ac5-6ba8cdbb68d1 -->

You now know that Express is a small router and middleware chain on Node.js, that this subject builds the Mama Put API in eight sections, and that the installing lesson comes next.

**Done when** you can summarise, in your own words, what Express is for, name the sections 01 to 08, say what you will build, and say what to have ready before the installing lesson.

**Next:** [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|001 — Installing and Setting Up Express]]

## Related
<!-- bite: 82ae4bbb-0501-4af6-bcb1-f01ec76666f7 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|001 — Installing and Setting Up Express]]

## About this lesson
<!-- bite: d2df5ef5-3711-47d1-9669-c30da52f44e0 -->

**Level:** beginner, before the installing lesson. **Covers:** what Express is, what you will build, and the route through sections 01 to 08. **Sources:** the Express subject index and the installing lesson that follows this one.
