---
id: 7d52215e-f4a6-46b7-bca3-5c62f2c4a8b6
---

# Introduction to ASP.NET Core

**ASP.NET Core is Microsoft's framework for building websites and APIs in C#.**

## Before you start
<!-- bite: 4f986585-9ad1-4c1a-89ee-0333652484dc -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/07-csharp/index|the C# course]] to follow C# code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what ASP.NET Core is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|lesson 001]], which sets up the C# toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What ASP.NET Core is
<!-- bite: e351b4ab-351a-4794-9b58-afc8cc2ce480 -->

ASP.NET Core is one of the fastest mainstream frameworks, used by many companies. Its one idea: batteries-included but unopinionated about structure. Dependency injection (handing code the helpers it needs), configuration, logging, health checks, rate limiting and documentation support are in the box; layering, boundaries and where business logic lives are entirely yours.

Inside the subject sit two styles, Minimal APIs and MVC — MVC means model-view-controller, splitting an app into data, display, and the code joining them. These are styles within ASP.NET Core, not competing frameworks, so they share one subject.

## Think of it like this
<!-- bite: 944c32f3-d41d-416e-8d17-43b73733681a -->

Think of a fitted kitchen in a new flat. Cooker, sink and worktops arrive plumbed in and working, so you can cook on day one. What arrives undecided is the layout: where things go, and how the work is organised. That arrangement is still yours.

The analogy stops at the layout. Choosing a style inside the framework changes how code is organised, with real consequences. It only shows this: everyday server jobs are provided, app structure is not.

## The key ideas, before you start
<!-- bite: a5c4281f-76e0-4ad5-a16d-c5f674faf650 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Every request passes through a pipeline.** Middleware runs in the order you add it, each step handing the request to the next ([[backend/frameworks/aspnet-core/02-the-core-backend/002-aspnet-core-and-the-pipeline|lesson 002]] and [[backend/frameworks/aspnet-core/02-the-core-backend/005-middleware|lesson 005]]).
2. **Two ways to write endpoints.** Minimal APIs map an address straight to a function; MVC controllers group endpoints into classes ([[backend/frameworks/aspnet-core/02-the-core-backend/004-minimal-apis-and-mvc|lesson 004]]).
3. **Dependency injection is built in.** Services are registered once at startup and handed to every endpoint that asks for them ([[backend/frameworks/aspnet-core/02-the-core-backend/007-wiring-dependencies|lesson 007]]).
4. **Check what comes in before you trust it.** Every request body is checked at the door, so the rest of the code only ever sees a well-formed order ([[backend/frameworks/aspnet-core/02-the-core-backend/008-validation-1|lesson 008]] and [[backend/frameworks/aspnet-core/02-the-core-backend/009-validation-2|lesson 009]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/aspnet-core/02-the-core-backend/017-transactions-and-isolation-1|lesson 017]] and [[backend/frameworks/aspnet-core/02-the-core-backend/018-transactions-and-isolation-2|lesson 018]]).

## What you'll learn in this subject
<!-- bite: c0b8bd1e-9d18-41fd-882b-feee07b870e4 -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: c4b566c2-ab5c-4417-8a19-d18e9781c154 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a6228f30" -->
   Which part is left entirely to you in ASP.NET Core?

   - [x] Layering, boundaries and where business logic lives
   - [ ] Whether C# exists
   - [ ] The name of the framework

   <details><summary>Answer</summary>

   Layering, boundaries and where business logic lives.

   </details>

2. <!-- q: gap id="6d310af6" answers="styles" -->
   Minimal APIs and MVC are two ___ within ASP.NET Core, not competing frameworks.

   <details><summary>Answer</summary>

   styles. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="e0c5d1fc" -->
   In your own words, what does batteries-included but unopinionated about structure mean here?

   <details><summary>Answer</summary>

   Several everyday server jobs come provided, so you do not build them from nothing. But the framework does not decide how your app is layered or where business rules live, so structuring the app remains your work, planned later in this subject.

   </details>

## Before moving on
<!-- bite: 63daca0b-d48f-4e9b-aeab-01d68c272ce7 -->

**Done when** you can describe ASP.NET Core in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|001 — Installing and Setting Up ASP.NET Core]]. It is still coming soon.

## Related
<!-- bite: bce9d661-22cb-4618-86b7-c1179fa43f55 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/aspnet-core/01-getting-set-up/001-installing-and-setting-up-aspnet-core|001 — Installing and Setting Up ASP.NET Core]]

## About this lesson
<!-- bite: 14a0f3cb-08fe-41a7-971f-f6f317e9ba69 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what ASP.NET Core is and the planned route. **Sources:** the [[backend/frameworks/aspnet-core/index|subject index]] and its 001 stub.
