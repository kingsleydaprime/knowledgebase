---
id: 86581ad1-6a62-4a81-8121-1b8cb21b9be6
---

# Introduction to Gin

**Gin is a popular web framework for Go that gives you routing, request binding and validation, and its own context type for handlers.**

## Before you start
<!-- bite: 7e636c1d-7a8d-4e64-a6a1-076108dd5dc4 -->

Gin sits on Go, so this subject is easiest once Go is familiar ground. See [[languages/02-go/index|the Go course]] and [[backend/frameworks/net-http/index|net/http]], what Gin sits on. Nothing needs installing for this lesson.

By the end of this lesson you can:

1. Say in your own words what Gin adds to a Go backend.
2. Name Gin's trade-off: helpers, in exchange for code that belongs to Gin.
3. Describe the planned route, and tell which of it is still to write.
4. Name the next step, 001, which sets up the Go toolchain, an editor and curl, the Mama Put project, and the PostgreSQL image, each with a check that it works.

## What Gin is
<!-- bite: bd444d3b-6a13-4d59-bc09-20f159decf06 -->

Where a plain Go handler is written against the standard request and response types, a Gin handler is written against Gin's context instead — that single swap is the visible sign that the code now belongs to the framework.

Why does it exist? Because those three jobs — matching a request to a handler, turning the request into values you can work with, and checking those values — arrive in every backend, and Gin does them with helpers you call directly instead of wiring up yourself. The cost is just as clear: the helpers are convenient precisely because your code is written Gin's way.

When is Gin chosen, then? When a Go team wants those helpers and the popular, well-trodden path they come with, and is happy to write handlers in Gin's idiom to get them. Teams that would rather stay on the standard types have a plainer road available, and this subject's neighbour net/http is exactly that road.

## Think of it like this
<!-- bite: d87740a4-c2a3-4859-9e22-57e2c28e8e09 -->

Think of Go's standard web package as a plain kitchen that already works, and Gin as a set of fitted helpers bolted onto its counters. The helpers sort incoming orders into neat piles, check the ticket before it reaches the cook, and hand everything over on a Gin-shaped tray. Cooking gets faster because the sorting and checking are done for you, in one place, every time.

Where the analogy stops: the tray really is Gin-shaped. Your handlers use Gin's context type, not the standard types, so helpers and tray come as a pair — you get a lot of helpers, but your code belongs to Gin.

## The key ideas, before you start
<!-- bite: 1d95a118-d4b9-408b-a806-d7a6a161562a -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Gin's context carries each request.** Every handler gets one context holding the request, the reply and anything earlier steps attached ([[backend/frameworks/gin/02-the-core-backend/002-gin|lesson 002]]).
2. **Binding reads and checks the body.** Gin fills a Go struct from the request and checks it against the rules written on its fields ([[backend/frameworks/gin/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/gin/02-the-core-backend/008-validation-2|lesson 008]]).
3. **Middleware wraps every request.** Logging, timing and checking who is calling are written once and run around all the handlers ([[backend/frameworks/gin/02-the-core-backend/004-middleware|lesson 004]]).
4. **Errors get one shape.** However something fails, the caller gets the same kind of error reply with the right status code ([[backend/frameworks/gin/02-the-core-backend/009-errors-1|lesson 009]] and [[backend/frameworks/gin/02-the-core-backend/010-errors-2|lesson 010]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/gin/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/gin/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: 9baf2263-a854-4e25-bc9d-815077a7f6f7 -->

You build one long project — a food-ordering API, built step by step the Gin way, in the same order as every framework subject. Each planned lesson ends with the project so far and explains the Go it used.

Gin is in the active framework queue, so read this route as planned, not finished: 001 and most stops after it are still to write. Only the titles are fixed so far.

- **Getting set up** — 001 (still to write): toolchain, editor and curl, the Mama Put project, and the PostgreSQL image, each checked.
- **Part 1: the core backend** — Gin itself, routing, middleware, structuring a Gin app, validation, errors, data.
- **Part 2: designing the API properly** — listing and filtering, indexes, versioning, API documentation.
- **Part 3: who can do what** — authentication, authorisation, security, idempotency, testing.
- **Part 4: what real products need** — payments and webhooks, background jobs, caching, short links, real-time.
- **Part 5: other ways to talk** — GraphQL, a second service over gRPC and events, a server for AI assistants.
- **Part 6: more than one service** — splitting services, brokers, safe service-to-service calling, gateway, sagas, CQRS.
- **Part 7: production** — observability, profiling, load testing, production configuration, scaling, deployment.

## Check your understanding
<!-- bite: d2f9d23a-7bb0-4348-9efe-8355da86dd5c -->

Try each one before you open the answer.

1. <!-- q: mcq id="6d199702" -->
   A Gin handler differs from a plain Go handler in what it is written against. Which pairing is right?

   - [x] Gin's own context type, instead of the standard request and response types
   - [ ] The standard types only, with Gin hidden underneath and never named
   - [ ] A database object, with requests arriving as database rows
   - [ ] No handler at all, because the framework writes the replies itself

   <details><summary>Answer</summary>

   Gin's own context type, instead of the standard request and response types — the visible sign your code belongs to Gin.

   </details>

2. <!-- q: gap id="1b821d4f" answers="Go" -->
   Gin is a web framework for ___, and the Go course teaches that host language.

   <details><summary>Answer</summary>

   Go. Gin gives Go routing, request binding and validation, and sits on net/http, Go's standard-library web package.

   </details>

3. <!-- q: open id="6711a295" -->
   In your own words: what do Gin's helpers cost you,? Answer with the trade-off, not just the benefit.

   <details><summary>Answer</summary>

   Your code belongs to Gin: handlers are written around Gin's context type, not the standard types. Convenience and commitment arrive together.

   </details>

## Before moving on
<!-- bite: 80309160-0f11-42a3-91fe-e7227b28610e -->

**Done when** you can say in your own words: what Gin adds to Go, the helpers-versus-belonging trade-off, and that the subject route is a plan whose lessons are still to write.

**Next:** [[backend/frameworks/gin/01-getting-set-up/001-installing-and-setting-up-gin|001 — Installing and Setting Up Gin]]. That lesson is still to write; when it arrives it will cover the toolchain, the project and the database image, each with a check that it works.

## Related
<!-- bite: 22716748-e0bc-4e96-9660-49c26f7e2473 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/gin/01-getting-set-up/001-installing-and-setting-up-gin|001 — Installing and Setting Up Gin]]

## About this lesson
<!-- bite: 8e035206-25b5-4ca6-8474-5f643446ed53 -->

- **Level:** introductory.
- **Covers:** what Gin is, where it sits in Go, its stated trade-off, and the planned route of this subject.
- **Sources:** the Gin subject index and the title and description of its 001 lesson there. No versions, commands or lesson content beyond those titles are claimed here.
