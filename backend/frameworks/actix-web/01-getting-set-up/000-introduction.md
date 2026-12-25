---
id: 89d25d09-3238-44c6-8882-55dfd9200b9a
---

# Introduction to Actix Web

**Actix Web is a fast, mature framework for building web servers in Rust.**

## Before you start
<!-- bite: f07ca187-5922-4062-9889-8336da2a4514 -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/03-rust/index|the Rust course]] to follow Rust code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what Actix Web is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/actix-web/01-getting-set-up/001-installing-and-setting-up-actix-web|lesson 001]], which sets up the Rust toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What Actix Web is
<!-- bite: 5ee524fa-913e-426e-9ed6-a2740328c472 -->

Actix Web is the main alternative to Axum, the other main Rust option in this vault. It has its own middleware system — middleware is the shared steps a request passes through before and after your code handles it — and it gives each CPU core its own worker with its own state. CPU means the main processor chip. Compared with Axum: own middleware rather than Axum's shared ecosystem, routing by attribute macros, and a thread-per-core model.

So this is a complete Rust web framework with its own organisation, not a thin layer over the standard library. Until November 2026 it was one section inside the Rust subject, now Axum, which is why the comparison stays close.

## Think of it like this
<!-- bite: e8480bd8-552e-40ad-9461-26d52ace9c1c -->

Think of a food stall with several serving counters, one per worker. Each counter has its own till, plates and notes, so one can keep serving while another is busy. Your job is to decide what each customer asks for and what answer goes back.

The analogy stops at the till. An Actix Web worker is part of one program following your code, not a person making free choices in a separate business. It only shows this: separate workers, each with their own state.

## The key ideas, before you start
<!-- bite: f8ac2426-399e-459a-a207-c0551d3cfcfe -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Extractors pull typed data out of the request.** A handler asks for, say, an order body or a dish id, and Actix Web parses it or refuses the request ([[backend/frameworks/actix-web/02-the-core-backend/003-routing|lesson 003]]).
2. **Middleware wraps every request.** Logging, timing and checking who is calling are written once and run around all the handlers ([[backend/frameworks/actix-web/02-the-core-backend/004-middleware|lesson 004]]).
3. **Shared state is handed to handlers.** The database pool and settings are set up once and shared with every worker ([[backend/frameworks/actix-web/02-the-core-backend/006-wiring-dependencies|lesson 006]]).
4. **Errors are values.** A handler returns either a reply or an error, and each error type knows which reply it becomes ([[backend/frameworks/actix-web/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/actix-web/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/actix-web/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/actix-web/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: ca555dcf-4ed2-49b2-b236-ff2928717c7f -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: b50e17b2-2017-479c-b5de-288b6cbb483c -->

Try each one before you open the answer.

1. <!-- q: mcq id="4f4237e6" -->
   What does Actix Web give each CPU core?

   - [x] Its own worker with its own state
   - [ ] A separate database
   - [ ] Its own manager

   <details><summary>Answer</summary>

   Its own worker with its own state.

   </details>

2. <!-- q: gap id="0e4c2c61" answers="alternative" -->
   Actix Web is described as the main ___ to Axum.

   <details><summary>Answer</summary>

   alternative. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="467461ff" -->
   In your own words, why keep Actix Web and Axum as separate subjects if one is the other's main alternative?

   <details><summary>Answer</summary>

   They are different Rust frameworks with different middleware and organisation, compared side by side. Learning Actix Web means learning its own middleware system and thread-per-core model, not just renaming Axum ideas.

   </details>

## Before moving on
<!-- bite: c2009d48-2a55-4b41-a7a2-c9c91a78a8d2 -->

**Done when** you can describe Actix Web in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/actix-web/01-getting-set-up/001-installing-and-setting-up-actix-web|001 — Installing and Setting Up Actix Web]]. It is still coming soon.

## Related
<!-- bite: cccf5209-8f0d-46c1-ba51-834e7c6ac801 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/actix-web/01-getting-set-up/001-installing-and-setting-up-actix-web|001 — Installing and Setting Up Actix Web]]

## About this lesson
<!-- bite: d9447f6b-f787-4769-b155-67fbf4753a86 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what Actix Web is and the planned route. **Sources:** the [[backend/frameworks/actix-web/index|subject index]] and its 001 stub.
