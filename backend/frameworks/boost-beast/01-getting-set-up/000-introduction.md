---
id: 23a26a90-3bd3-4532-9bf3-3415f2bb6acb
---

# Introduction to Boost.Beast

**Boost.Beast is a C++ library that reads and writes HTTP and WebSocket messages on top of asio. It is a toolkit, not a framework.**

## Before you start
<!-- bite: ec1fa83b-0fbb-4893-8481-3020b84ab3ad -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/05-cpp/index|the C++ course]] to follow C++ code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what Boost.Beast is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/boost-beast/01-getting-set-up/001-installing-and-setting-up-boost-beast|lesson 001]], which sets up the C++ toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What Boost.Beast is
<!-- bite: a7b993b9-5ab4-43c9-92f8-8ef532bfe363 -->

Be clear on this: Boost.Beast has no routing, middleware or JSON, so you build those yourself. What you get is a correct, well-tested parser — code that reads incoming messages and checks their shape — and asio's async model. Asio is the networking library it sits on; async means starting work and returning when it finishes, rather than waiting in place.

That lower layer is why other frameworks and proxies are built on it. Choosing Boost.Beast means accepting the framework-shaped work as yours, in exchange for working directly with reading and writing messages.

## Think of it like this
<!-- bite: 52ede5a1-f9d5-4c8d-adaf-e17950246523 -->

Think of buying excellent measuring tools and a sturdy workbench instead of finished furniture. The tools read accurately and the bench holds work steady, but no shelves have been assembled for you. Want shelves? You design and build them on that bench.

The analogy stops at the workshop door. Boost.Beast is software for messages, not physical tools, and the shelves are program parts such as routing. It only shows this: a toolkit for the lower layer, framework parts left to you.

## The key ideas, before you start
<!-- bite: 6357baa8-b162-469c-a616-c7992c1eec81 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Beast is a toolkit, not a framework.** It reads and writes HTTP messages, and you build the server around them yourself ([[backend/frameworks/boost-beast/02-the-core-backend/002-boost-beast|lesson 002]]).
2. **Asio runs the waiting.** You start an operation, such as reading a request, and say what should happen when it finishes ([[backend/frameworks/boost-beast/02-the-core-backend/003-async-models-and-asio|lesson 003]]).
3. **You write the routing.** Matching an address to a handler is your own code ([[backend/frameworks/boost-beast/02-the-core-backend/004-routing|lesson 004]]).
4. **You write the middleware too.** Shared steps like logging are functions you wrap around your handlers ([[backend/frameworks/boost-beast/02-the-core-backend/005-middleware|lesson 005]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/boost-beast/02-the-core-backend/016-transactions-and-isolation-1|lesson 016]] and [[backend/frameworks/boost-beast/02-the-core-backend/017-transactions-and-isolation-2|lesson 017]]).

## What you'll learn in this subject
<!-- bite: fa60f238-7254-4b11-9e00-a9c329025885 -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: a1af87bd-b293-49fe-9e62-2b98e32ddfa4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c4c07ded" -->
   Which statement is true?

   - [x] It has no routing, middleware or JSON, so you build those yourself
   - [ ] It is a complete framework with routing included
   - [ ] It replaces the C++ language

   <details><summary>Answer</summary>

   It has no routing, middleware or JSON, so you build those yourself.

   </details>

2. <!-- q: gap id="93489e6b" answers="asio" -->
   Boost.Beast reads and writes HTTP messages on top of ___.

   <details><summary>Answer</summary>

   asio. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="87bc4f65" -->
   In your own words, why is toolkit rather than framework the key thing to grasp first?

   <details><summary>Answer</summary>

   A framework would supply routing, middleware and data-format handling, but Boost.Beast supplies only correct reading and writing of messages on asio. Everything framework-shaped must be built on top, so how much code is yours changes completely.

   </details>

## Before moving on
<!-- bite: cc8d3846-72b8-4751-bc53-f5483253c3cf -->

**Done when** you can describe Boost.Beast in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/boost-beast/01-getting-set-up/001-installing-and-setting-up-boost-beast|001 — Installing and Setting Up Boost.Beast]]. It is still coming soon.

## Related
<!-- bite: ba8a37b4-0f98-4d65-8a8e-c7c807ea750f -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/boost-beast/01-getting-set-up/001-installing-and-setting-up-boost-beast|001 — Installing and Setting Up Boost.Beast]]

## About this lesson
<!-- bite: 9eab18c5-ae48-4847-a207-16d7833c06c0 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what Boost.Beast is and the planned route. **Sources:** the [[backend/frameworks/boost-beast/index|subject index]] and its 001 stub.
