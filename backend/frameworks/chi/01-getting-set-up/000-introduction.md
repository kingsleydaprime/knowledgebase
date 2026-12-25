---
id: c394c972-b83b-42a1-aee5-30e5b80a1e12
---

# Introduction to Chi

**Chi is a small router for Go that adds route groups and shared middleware to the standard library, and changes nothing else.**

## Before you start
<!-- bite: d82eca3f-f698-47ad-bd92-d3a738196071 -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/02-go/index|the Go course]] to follow Go code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what Chi is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/chi/01-getting-set-up/001-installing-and-setting-up-chi|lesson 001]], which sets up the Go toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What Chi is
<!-- bite: 02657582-8f13-4134-9df2-6636d3c42de8 -->

A router is the part that looks at a request's address and sends it to the right code. Chi's change is small: its handlers and middleware are ordinary `net/http` types — Go's standard web types — so you can add Chi to a standard-library server, or take it out again, without rewriting a single handler. Shared middleware, for example a check every route in a group needs, can then be attached to a group once.

That restraint is the subject's point. You choose Chi for grouping and sharing, while the rest of your server keeps the shape Go already gave it. Gin, not Chi, is the batteries-included alternative in Go.

## Think of it like this
<!-- bite: 64c1ff59-6b64-44b8-8bae-09144fbfa710 -->

Think of adding labelled signposts and rope barriers inside a building you already own. Signs show visitors which corridor leads where, and a barrier at one doorway can check everyone passing through it. The building's rooms and doors stay exactly as they were.

The analogy stops at the walls. Chi does not rebuild your server, store your data or write your handlers; it only directs requests and shares steps between routes. That smallness is the claim, and also the limit.

## The key ideas, before you start
<!-- bite: 6ca797c2-8538-4637-8ec8-7f73b699f8ac -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Chi is only a router.** Handlers are plain Go standard-library handlers, so anything written for the standard library works with Chi ([[backend/frameworks/chi/02-the-core-backend/002-chi|lesson 002]]).
2. **Route groups share middleware.** All the routes under one prefix, such as the kitchen's, can share the same checks ([[backend/frameworks/chi/02-the-core-backend/003-routing|lesson 003]] and [[backend/frameworks/chi/02-the-core-backend/004-middleware|lesson 004]]).
3. **Check what comes in before you trust it.** Every request body is checked at the door, so the rest of the code only ever sees a well-formed order ([[backend/frameworks/chi/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/chi/02-the-core-backend/008-validation-2|lesson 008]]).
4. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/chi/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/chi/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/chi/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/chi/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: d05a2c15-9109-4eac-9ba1-75db843e93c6 -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: 35a69ec6-00ca-41a7-bb54-82008e851167 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0bc96eda" -->
   What can you do without rewriting a handler?

   - [x] Add Chi to a standard-library server, or take it out again
   - [ ] Replace Go with another language
   - [ ] Delete every route group

   <details><summary>Answer</summary>

   Add Chi to a standard-library server, or take it out again.

   </details>

2. <!-- q: gap id="78d33eba" answers="middleware" -->
   Chi adds route groups and shared ___ to the standard library, and changes nothing else.

   <details><summary>Answer</summary>

   middleware. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="88d66a0d" -->
   In your own words, what is Chi for, and what is it deliberately not doing?

   <details><summary>Answer</summary>

   Chi organises requests into route groups and lets middleware be shared across a group, using ordinary standard web types. It deliberately changes nothing else, so handlers keep working if Chi is removed.

   </details>

## Before moving on
<!-- bite: 89ffa03e-0794-4f97-8dca-2018b8813bba -->

**Done when** you can describe Chi in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/chi/01-getting-set-up/001-installing-and-setting-up-chi|001 — Installing and Setting Up Chi]]. It is still coming soon.

## Related
<!-- bite: 05f27bfb-f7a5-4165-a194-9054604edda7 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/chi/01-getting-set-up/001-installing-and-setting-up-chi|001 — Installing and Setting Up Chi]]

## About this lesson
<!-- bite: ed803156-025c-42c1-8525-11b00a37da70 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what Chi is and the planned route. **Sources:** the [[backend/frameworks/chi/index|subject index]] and its 001 stub.
