---
id: 9ba325bf-b119-4ffe-aed0-fa703f322d13
---

# Introduction to net/http

**net/http is the package that comes with Go for writing web servers — you say when someone asks for an address, run this, and Go does the rest.**

## Before you start
<!-- bite: 647cdab0-c72c-4678-a54a-dea9122f4d98 -->

You can open a terminal and type a command. You know basic programming — variables, functions, conditionals and loops — from [[programming-fundamentals/index|Programming Fundamentals]]. You do not need Go yet; each lesson explains the Go it uses. It helps to have read [[backend/01-foundations/01-what-a-backend-is/index|What a Backend Is]].

By the end of this lesson you can:

1. Say in your own words what net/http is, and why no download is involved.
2. Explain why Go can often stop here.
3. Describe the route and the one app it builds throughout.
4. Name the next step, 001, and what it sets up.

## What net/http is
<!-- bite: 8d993a76-1153-4ecc-aa64-64bc232961fb -->

It is not a framework you download; it is part of Go's standard library, so installing Go installs it. That single fact shapes the whole subject.

Why does Go get away with this when most languages need a framework on day one? Because Go was made for network servers, so its standard library carries a production-grade HTTP server and router built in, good enough that many companies run it in production with nothing on top. In Go, the standard library is often all you need.

When is net/http chosen, then? To start with, almost always. This subject builds a full production backend on it, adding only small, focused packages where the standard library really has nothing. The advice keeps the same order: start with the standard library, and reach for a router on top later only when route groups start hurting.

## Think of it like this
<!-- bite: d35a5850-3814-462a-8022-bbae3a3672fa -->

Think of a house that comes with its plumbing fitted. You do not order pipes on the day you move in; the taps in the kitchen already run, and your job is cooking, not plumbing. Later you may fit a better tap or add a filter, but the water was never something you had to go shopping for.

net/http is fitted plumbing of exactly that kind. It arrives with Go itself, because Go was made for writing network servers, and the subject can start cooking — answering requests — without a shopping trip for a framework first.

Where the analogy stops: fitted plumbing still needs decisions at each tap. net/http gives the server and router; what each route does, and which outside packages to add, are choices the lessons take one by one.

## The key ideas, before you start
<!-- bite: b9373378-3b46-478e-9204-a99a8077fe9c -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The standard library is enough.** A handler is any function that takes the request and a way to write the reply, and Go runs the server ([[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|lesson 002]]).
2. **Every request runs at the same time as the others.** Go gives each request its own goroutine, so data shared between handlers needs care ([[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|lesson 002]]).
3. **A route sends each request to one handler.** The address and method, such as asking for the menu, decide which function runs, and that function sends back the reply ([[backend/frameworks/net-http/02-the-core-backend/003-routing|lesson 003]]).
4. **Middleware is a function that wraps a handler.** It takes a handler and returns a new one that does extra work before or after ([[backend/frameworks/net-http/02-the-core-backend/004-middleware|lesson 004]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/net-http/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/net-http/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: ad861201-9ee8-4715-b5d1-d59c585190ed -->

The whole subject builds one app, step by step: Mama Put API, for a roadside food seller whose customers now order on their phones — the same app the Express subject builds, in Go. Each lesson ends with your project so far and explains the Go it used.

Unlike most framework subjects here, this route is written: no lesson is still to come, and 001 below is a finished lesson.

- **Getting set up** — 001: Go toolchain, editor and curl, the Mama Put project, and the PostgreSQL image, each checked.
- **Part 1: the core backend** — first server, routing, middleware, structuring a Go service, validation, errors, data.
- **Part 2: designing the API properly** — listing and filtering, indexes, versioning, API documentation.
- **Part 3: who can do what** — authentication, authorisation, security, idempotency, testing.
- **Part 4: what real products need** — payments and webhooks, background jobs, caching, short links, real-time.
- **Part 5: other ways to talk** — GraphQL, a server for AI assistants, a notifications service over gRPC and events.
- **Part 6: more than one service** — splitting services, brokers, safe service-to-service calling, gateway, sagas, CQRS.
- **Part 7: production** — observability, profiling, load testing, production configuration, scaling, deployment.

## Check your understanding
<!-- bite: a6a5e0ff-ae09-4981-abf4-5307c5d99934 -->

Try each one before you open the answer.

1. <!-- q: mcq id="99fae3db" -->
   You want to write your first Go web server with net/http. What must you download first, specifically for net/http?

   - [x] Nothing; it is part of Go's standard library, so installing Go installs it
   - [ ] The net/http package itself, separately from Go
   - [ ] A framework to sit on top, because net/http cannot answer requests alone
   - [ ] A separate web server program for Go to talk to

   <details><summary>Answer</summary>

   Nothing beyond Go: net/http comes with the language, so there is no download step for it.

   </details>

2. <!-- q: gap id="c085e806" answers="standard library" -->
   net/http is part of Go's ___, the set of packages that come with the language.

   <details><summary>Answer</summary>

   The standard library. Packages like net/http arrive with Go; you never download them separately.

   </details>

3. <!-- q: open id="f96502c5" -->
   In your own words: why can a Go subject start with no framework at all, when most languages cannot?

   <details><summary>Answer</summary>

   Go was made for network servers, so its standard library carries a production-grade HTTP server and router. This subject adds only small packages where that really has nothing.

   </details>

## Before moving on
<!-- bite: 1197eab3-45d5-415b-aa6f-e030a70c3214 -->

**Done when** you can say in your own words: what net/http is, why nothing needs downloading for it, what the one Mama Put app will grow into, and what [[backend/frameworks/net-http/01-getting-set-up/001-installing-and-setting-up-net-http|lesson 001]] sets up.

**Next:** [[backend/frameworks/net-http/01-getting-set-up/001-installing-and-setting-up-net-http|001 — Installing and Setting Up net/http]]. That lesson is already written; it installs the toolchain and proves each piece works before any route is written.

## Related
<!-- bite: f337b46b-6e82-439d-b6b9-4d0c8b520b0e -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/net-http/01-getting-set-up/001-installing-and-setting-up-net-http|001 — Installing and Setting Up net/http]]

## About this lesson
<!-- bite: eb9a673b-d784-40a4-9d69-001f1c6b3dd7 -->

- **Level:** beginner-friendly and introductory.
- **Covers:** what net/http is, where it sits in Go, and the route of this subject built around one Mama Put app.
- **Sources:** the net/http subject index and its written 001 lesson. The subject is written for Go 1.24 or later, as its index states.
