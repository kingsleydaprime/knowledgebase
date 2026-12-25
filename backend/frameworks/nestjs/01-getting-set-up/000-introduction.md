---
id: e37d3396-621c-4f4e-812e-3eed54a13eb9
---

# Introduction to NestJS

**NestJS is a TypeScript framework for building backends on Node.js, and it decides a lot for you.**

## Before you start
<!-- bite: 87be08f3-2e9a-4171-901c-032d03c27af2 -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]] and the [[backend/frameworks/express/index|Express]] subject, because NestJS runs on Express underneath.

By the end of this lesson you can:

1. Say what NestJS is for, in your own words.
2. Name the planned route through sections 01 to 08, and say what each section covers.
3. Say what this subject plans to build: the Mama Put API in NestJS, a food-ordering backend from a first project to production.
4. Say what to have ready before the project setup lesson: a terminal you can work from, and a choice between npm and pnpm ready to make.

## What NestJS is
<!-- bite: 243a8971-ac33-4be2-9585-0fe372257521 -->

NestJS exists for teams who would rather have the structure decided than invent it. Express gives you a router and leaves structure, validation, and wiring to you. NestJS builds the controller, service, and repository layers in as convention, with modules, decorators, and a container that wires your classes together. It is Angular’s architecture for the backend: modules, providers, and decorator-based dependency injection.

It still runs on Node.js, and underneath it runs on Express, or Fastify, so the Node.js runtime rules all still apply. The framework adds the explicit request pipeline on top: middleware, then guards, then interceptors, then pipes, then the handler, with exception filters shaping errors.

People choose NestJS when many people touch the code and a shared structure pays for itself. The cost is working inside the container’s opinions, with problems like circular dependencies surfaced as design problems.

The project setup lesson is a short reference sequence, not yet a full lesson, and many later lessons are still coming soon.

## Think of it like this
<!-- bite: 01c46944-5934-4572-a9d1-e3559d1bf93c -->

Think of a franchised restaurant. The stations are fixed, the uniforms are fixed, and there is a manual saying which station does what. A new cook does not redesign the kitchen. They learn where their station is and cook within the layout everyone else already knows.

That is the picture of NestJS. Modules group a feature, controllers receive requests, services hold the rules, and a container wires the classes together. Everyone, including a new starter, finds the same layout in every feature.

The picture stops at the recipes. A franchise manual does not cook the meal, and NestJS does not write your business rules or data model. It decides how pieces are arranged and wired. What each piece does is still your code.

## The key ideas, before you start
<!-- bite: 706f6d77-16c8-491f-8847-318d6b8a79cf -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Nest decides the structure.** The app is split into modules, each grouping the controllers and services for one part, such as orders ([[backend/frameworks/nestjs/02-the-core-backend/006-folder-structure-and-modules|lesson 006]]).
2. **Controllers take requests; services do the work.** A controller only receives the request and replies, and Nest hands it the services it needs ([[backend/frameworks/nestjs/02-the-core-backend/004-controllers|lesson 004]] and [[backend/frameworks/nestjs/02-the-core-backend/007-services|lesson 007]]).
3. **Interceptors wrap a handler.** They run before and after it, for jobs like timing a request or reshaping every reply ([[backend/frameworks/nestjs/02-the-core-backend/005-interceptors|lesson 005]]).
4. **Data shapes are checked by pipes.** A DTO describes what a request body must look like, and a pipe refuses anything that doesn't match ([[backend/frameworks/nestjs/02-the-core-backend/008-dtos-and-pipes|lesson 008]] and [[backend/frameworks/nestjs/02-the-core-backend/009-validation-2|lesson 009]]).
5. **Exception filters turn errors into replies.** However a handler fails, one filter decides what the caller sees ([[backend/frameworks/nestjs/02-the-core-backend/010-error-handling|lesson 010]] and [[backend/frameworks/nestjs/02-the-core-backend/011-exception-filters|lesson 011]]).

## What you will learn in this subject
<!-- bite: fb6a38c8-4a7b-465d-9588-a84a793ea6f0 -->

The subject has eight sections, and its plan builds one food-ordering API throughout. Many later lessons are still coming soon.

- **01 Getting set up**: project setup, the sequence every new NestJS project follows here.
- **02 The core backend**: TypeScript tips, common issues, controllers, interceptors, folder structure and modules, services, DTOs and pipes, error handling, exception filters, data with PostgreSQL, and database design patterns, with an optional ORM detour. Validation 2 and transactions are still to write.
- **03 Designing the API properly**: API versioning and Swagger docs are listed; listing, indexes, and the second versioning and docs lessons are still to write.
- **04 Who can do what**: decorators, guards, security, and testing are listed; authentication, authorization 2, security 2, and idempotency are still to write.
- **05 What real products need**: payments and webhooks, background jobs, caching, short links, real-time updates, and WebSockets chat. All still to write.
- **06 Other ways to talk**: GraphQL, gRPC, and an MCP server in production. All still to write.
- **07 More than one service**: monorepos is listed; splitting out a service, brokers, calling safely, gateway, sagas, and CQRS are still to write.
- **08 Production**: performance, advanced patterns, and scaling and sharding are listed; observability, load testing, reliability, Docker, scaling, deployment, DNS and TLS, and Kubernetes and Terraform are still to write.

## Check your understanding
<!-- bite: 0977e3fa-1c3d-4f02-8f56-24157b57356b -->

Try each one before you open the answer.

1. <!-- q: mcq id="b81e8ca9" -->
   Which of these does NestJS build in as convention, where Express leaves it to you?

   - [x] Modules, a wiring container, and the controller, service, and repository layers
   - [ ] The business rules for your application
   - [ ] A finished database schema and data model

   <details><summary>Answer</summary>

   Modules, a wiring container, and the controller, service, and repository layers. NestJS decides how the pieces are arranged and wired together. What each piece does is still your code.

   </details>

2. <!-- q: open id="18882eac" -->
   In your own words: when does the decided structure of NestJS pay off, and what is the cost of working inside it?

   <details><summary>Answer</summary>

   It pays off when many people touch the codebase, because everyone finds the same layout in every feature instead of inventing their own. The cost is working inside the container’s opinions, including design problems such as circular dependencies between modules, which the framework surfaces rather than hides.

   </details>

3. <!-- q: gap id="c3ca5cbd" answers="TypeScript" -->
   NestJS is a ___ framework for building backends on Node.js.

   <details><summary>Answer</summary>

   TypeScript. NestJS is a TypeScript framework, still running on Node.js underneath.

   </details>

## Before moving on
<!-- bite: e38a760a-d8d8-43e0-9705-919ddd4289ba -->

You now know that NestJS decides a lot for you, where Express decides almost nothing, that this subject plans to build the Mama Put API in eight sections with many later stops still to write, and that the project setup lesson comes next.

**Done when** you can summarise, in your own words, what NestJS is for, name the planned sections 01 to 08, say what the subject plans to build, and say what to have ready before the project setup lesson.

**Next:** [[backend/frameworks/nestjs/01-getting-set-up/001-project-setup|001 — Project Setup]]

## Related
<!-- bite: c0b79092-8d12-435d-a27c-86437ee174d3 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/nestjs/01-getting-set-up/001-project-setup|001 — Project Setup]]

## About this lesson
<!-- bite: a0af1dd6-df33-41e7-9637-a56839ec4c64 -->

**Level:** beginner, before the project setup lesson. **Covers:** what NestJS is, what this subject plans to build, and the planned route through sections 01 to 08. **Sources:** the NestJS subject index and the project setup lesson that follows this one.
