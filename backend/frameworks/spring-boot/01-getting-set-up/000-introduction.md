---
id: 24df1255-88aa-4894-9666-6c80cdf55a2b
---

# Introduction to Spring Boot

**Spring Boot is the framework most Java companies use to build web servers and APIs, and it gives you a lot ready-made.**

## Before you start
<!-- bite: 54873c76-88b3-482d-9443-d44736bfc8ba -->

You can open a terminal and type a command into it. You know basic programming: variables, functions, `if` statements and loops → [[programming-fundamentals/index|Programming Fundamentals]]. You do not need to know Java well yet; each lesson explains the Java it uses, and [[languages/01-java/01-language/02-fundamentals|Java Fundamentals]] goes deeper. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say what Spring Boot is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API in Java, from a first route to a production system.
4. Say what to have ready before the installing lesson: a terminal you can use, and an idea of what that lesson will set up for you. It works with Java 21.

## What Spring Boot is
<!-- bite: 5c97ffaa-2c54-4759-855d-8e52e64202ae -->

That ready-made part is the point: routing, database access, security, and configuration come from defaults, not file-by-file assembly.

This subject builds one app, step by step: the Mama Put API in Java.

Spring Boot exists because building the same server scaffolding in every Java project is wasted work. It sits on the older Spring Framework and adds the defaults: instead of writing server code, dependency wiring, and configuration file by file, you declare what you need and Boot assembles and starts it. In the installing lesson, that declaration is a single web starter.

Its concurrency model is thread-per-request. Spring’s web layer gives every request its own operating-system thread, which is simple to reason about and expensive at scale. From Java 21, virtual threads turn that into green threads without a code change. These lessons use Java 21, and Spring Boot 4.2, starting from 4.2.1 in the installing lesson.

People choose Spring Boot when they are doing backend work in Java. It is the framework most Java companies use for web servers and APIs, and the deepest framework section here. If you are learning Java backends, this is where to start.

## Think of it like this
<!-- bite: 98074de1-a5e3-4e1f-9f20-9d9e7bcad43c -->

Think of a restaurant kitchen handed over by a contractor with the basics already fitted. The hobs are plumbed in, the water runs, and the stations are laid out in a sensible order. You do not build the kitchen. You bring your recipes and your staff, and you say which stations you need working.

That is the picture of Spring Boot’s defaults. The web server is started for you, your classes are wired together, and Java objects are turned into JSON for the caller, without you writing each of those steps by hand. You declare what you need, and Boot assembles and starts it.

The picture stops where defaults stop being enough. A fitted kitchen does not decide your menu, and Boot does not decide your routes, rules, or data model. The Java underneath also remains, and the installing lesson is mostly about setting it up.

## The key ideas, before you start
<!-- bite: fd5b6981-bd1d-4389-9eb4-04f1b41a35cb -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Spring Boot sets things up for you.** Add a starter and it configures a working server, database connection and JSON handling by default ([[backend/frameworks/spring-boot/02-the-core-backend/002-spring-boot|lesson 002]]).
2. **Spring creates your objects and hands them out.** Controllers, services and repositories are beans, made once and passed to whatever needs them ([[backend/frameworks/spring-boot/02-the-core-backend/007-wiring-dependencies|lesson 007]]).
3. **Annotations say what a class is for.** Marking a class as a controller or a service tells Spring how to use it ([[backend/frameworks/spring-boot/02-the-core-backend/004-routing|lesson 004]]).
4. **Check what comes in before you trust it.** Every request body is checked at the door, so the rest of the code only ever sees a well-formed order ([[backend/frameworks/spring-boot/02-the-core-backend/008-validation-1|lesson 008]] and [[backend/frameworks/spring-boot/02-the-core-backend/009-validation-2|lesson 009]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|lesson 016]] and [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|lesson 017]]).

## What you will learn in this subject
<!-- bite: ee9bd1d2-c2f6-4f91-b1f2-c07cf80e13f6 -->

The subject has eight sections. Every lesson adds to the same Mama Put API, ends with the project structure so far, and explains the Java it used.

- **01 Getting set up**: installing and setting up Spring Boot, so the generated project exists before any route is written.
- **02 The core backend**: Spring Boot and scheduling, web frameworks, routing, middleware, structuring, wiring dependencies, validation, errors, data with PostgreSQL, and transactions. An optional ORM detour follows Data with PostgreSQL 3.
- **03 Designing the API properly**: listing pages, indexes and query plans, versioning, API documentation, and API design and documentation.
- **04 Who can do what**: authentication, authorization, security, idempotency, and testing.
- **05 What real products need**: payments and webhooks, background jobs, caching, short links, real-time kitchen updates, and WebSockets chat.
- **06 Other ways to talk**: the same data through GraphQL, gRPC, and an MCP server in production.
- **07 More than one service**: a second notifications service, message brokers, calling services safely, a gateway, sagas, and CQRS.
- **08 Production**: observability, profiling, load testing, reliability and chaos, breaking it on purpose, Docker, scaling, replicas and partitioning, deployment pipelines, DNS and TLS, Kubernetes and Terraform.

## Check your understanding
<!-- bite: d0df681c-14e7-4690-969d-60a4b7db6371 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c17cdabf" -->
   What does Spring Boot add on top of the older Spring Framework?

   - [x] The defaults: an embedded web server started for you, classes wired together, and objects turned into JSON
   - [ ] A new programming language to replace Java
   - [ ] A rule that every project must use the same routes

   <details><summary>Answer</summary>

   The defaults. Instead of writing server code, dependency wiring, and configuration file by file, you declare what you need and Boot assembles and starts it.

   </details>

2. <!-- q: open id="5af2146e" -->
   In your own words: why is thread-per-request simple to reason about, expensive at scale, and different from Java 21?

   <details><summary>Answer</summary>

   Each request gets its own operating-system thread, so one request does not interfere with another while it runs, which is simple to follow. Threads are expensive, so many requests at once cost a lot. From Java 21, virtual threads give the same shape of code with green threads instead, without a code change.

   </details>

3. <!-- q: gap id="a989a1c7" answers="21" -->
   The installing lesson for this subject works with Java ___ LTS.

   <details><summary>Answer</summary>

   21. Java 21 LTS is the release the installing lesson settles on, and it is also the release that brings virtual threads.

   </details>

## Before moving on
<!-- bite: e4f57e79-9155-4fcb-b53e-75f3e5bd681c -->

You now know that Spring Boot is the ready-made Java web framework most companies use, that this subject builds the Mama Put API in Java in eight sections, and that the installing lesson comes next.

**Done when** you can summarise, in your own words, what Spring Boot is for, name the sections 01 to 08, say what you will build, and say what to have ready before the installing lesson.

**Next:** [[backend/frameworks/spring-boot/01-getting-set-up/001-installing-and-setting-up-spring-boot|001 — Installing and Setting Up Spring Boot]]

## Related
<!-- bite: e6323a81-efa6-4428-b93c-c37c9c3928d8 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/spring-boot/01-getting-set-up/001-installing-and-setting-up-spring-boot|001 — Installing and Setting Up Spring Boot]]

## About this lesson
<!-- bite: eac93c06-ee98-4f19-80a8-96bf33361166 -->

**Level:** beginner, before the installing lesson. **Covers:** what Spring Boot is, what you will build, and the route through sections 01 to 08. **Sources:** the Spring Boot subject index and the installing lesson that follows this one.
