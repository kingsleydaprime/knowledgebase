---
id: 2360eb24-3af6-4b62-a3a2-aaee892562f6
---

# Introduction to Crow

**Crow is a small C++ web framework that you add by including one header file.**

## Before you start
<!-- bite: c1600832-bad8-4fbf-9a67-743a203406c8 -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/05-cpp/index|the C++ course]] to follow C++ code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what Crow is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/crow/01-getting-set-up/001-installing-and-setting-up-crow|lesson 001]], which sets up the C++ toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What Crow is
<!-- bite: 9bcbf531-656b-436b-8a41-bda109509d9d -->

Crow has a specific niche: good for putting a small API inside an existing C++ program, not for building a large service. Including one header brings in the framework, its routes read like Flask's — familiar, compact route definitions — and handlers run on a thread pool, meaning a reusable set of workers that pick up requests as they arrive.

Small, again, is a statement of fit. Dropping Crow into a program you already have is different work from organising a large service around it, and Drogon, not Crow, is the full C++ option. This subject's planned route still walks the larger backend shape, so read Crow's niche and the route together.

## Think of it like this
<!-- bite: ed1105bc-c4d9-4e25-a83c-f3157d2db97d -->

Think of a small market stall set up inside a building you already run. The stall fits in an existing corner, uses the building's visitors, and needs no new premises. It serves its customers well, but it is not itself a shopping centre.

The analogy stops at the rent. Crow is code included in your program, not a separate premises, and a thread pool is workers inside that program. The picture only shows the niche: a small API inside an existing C++ program.

## The key ideas, before you start
<!-- bite: e3e0f97b-ac3e-4871-a27d-9f6b07fc6353 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The whole framework is one header.** You include it and your C++ program becomes a web server ([[backend/frameworks/crow/02-the-core-backend/002-crow|lesson 002]]).
2. **Routes are checked when you compile.** Parameters in an address, such as a dish id, have types, and a mismatch is caught before the program runs ([[backend/frameworks/crow/02-the-core-backend/003-routing|lesson 003]]).
3. **Middleware is a type with before and after steps.** Each one runs before the handler and again after it ([[backend/frameworks/crow/02-the-core-backend/004-middleware|lesson 004]]).
4. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/crow/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/crow/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/crow/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/crow/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: b44bbc47-b213-419c-8ac6-78519f952a3c -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: ca68d490-4227-49c0-a900-30442761a3f5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a320fd6e" -->
   What niche does Crow fill?

   - [x] Putting a small API inside an existing C++ program
   - [ ] Building the largest possible service
   - [ ] Replacing C++ itself

   <details><summary>Answer</summary>

   Putting a small API inside an existing C++ program.

   </details>

2. <!-- q: gap id="4d1b7d85" answers="header" -->
   Crow is added by including one ___ file.

   <details><summary>Answer</summary>

   header. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="88fe5ac0" -->
   In your own words, why say a small API inside an existing program rather than a large service?

   <details><summary>Answer</summary>

   Crow arrives as one header, with familiar routes and a thread pool, so it drops into a program already written in C++. It is not the right shape for organising a large service.

   </details>

## Before moving on
<!-- bite: 8124e5db-9798-485d-a6a2-9b09edca8efe -->

**Done when** you can describe Crow in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/crow/01-getting-set-up/001-installing-and-setting-up-crow|001 — Installing and Setting Up Crow]]. It is still coming soon.

## Related
<!-- bite: b883a04e-beb4-4e6e-b8ea-19eb8a6cfed9 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/crow/01-getting-set-up/001-installing-and-setting-up-crow|001 — Installing and Setting Up Crow]]

## About this lesson
<!-- bite: 2f8ec352-bce4-4311-9296-5ad3af1e4f80 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what Crow is and the planned route. **Sources:** the [[backend/frameworks/crow/index|subject index]] and its 001 stub.
