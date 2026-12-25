---
id: 1cda7c39-ffb0-4323-895e-1e90b5ba51c3
---

# Introduction to Building a Server in C

**A C backend is a web server written in C, and this subject is the version with no framework at all.**

## Before you start
<!-- bite: 421360db-3b20-4d75-bfcd-9c7a79d2cf7b -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/04-c/index|the C course]] to follow C code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what building a server in C yourself is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/c-sockets/01-getting-set-up/001-installing-and-setting-up-c-sockets|lesson 001]], which sets up the C toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What building it yourself is
<!-- bite: 29d0d7ff-0e63-4d79-8fd5-337b88fd8e64 -->

You build almost everything yourself — accepting connections, reading requests, sending responses.

This is rarely the right choice for a normal app, and valuable precisely for that reason: building one shows what every other framework does for you. C has no runtime here, so how the server juggles many connections — its concurrency model — is whatever you build: a process or thread per connection, a thread pool, or a single-threaded event loop that checks what needs attention, deals with it, and goes round again.

Other runtimes rest on loops like these, so writing one should make systems you use afterwards less mysterious, and show why blocking — sitting waiting instead of moving on — inside a handler is catastrophic.

## Think of it like this
<!-- bite: a5792dc5-597c-4fd4-8087-0a26d3d5f6e5 -->

Think of wiring a house's plumbing and lights yourself instead of moving into a finished home. You run pipes, fit switches, and learn where every wire goes because your hands put it there. Afterwards, a tap in any other house makes more sense.

The analogy stops at the toolbox. A C server is a program, not a house, and its pipes carry requests and responses. It only shows this: building nearly everything yourself is rarely sensible, but reveals hidden framework work.

## The key ideas, before you start
<!-- bite: d4c403af-bfa8-43f3-b5fb-eb088b536bc0 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A server is a loop that accepts connections.** It waits for a caller, reads the request, writes a reply and goes back to waiting ([[backend/frameworks/c-sockets/02-the-core-backend/002-the-accept-loop-and-event-loops|lesson 002]]).
2. **Know when not to use C.** C gives speed and control, but most backends are safer and faster to build in another language ([[backend/frameworks/c-sockets/02-the-core-backend/004-when-not-to-use-c|lesson 004]]).
3. **A route sends each request to one handler.** The address and method, such as asking for the menu, decide which function runs, and that function sends back the reply ([[backend/frameworks/c-sockets/02-the-core-backend/005-routing|lesson 005]]).
4. **In C, every byte is yours to check.** Nothing stops a request from being longer than you expected, so every length is checked before it is copied, and parsing HTTP is where most C server bugs live ([[backend/frameworks/c-sockets/02-the-core-backend/006-parsing-http-safely|lesson 006]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/c-sockets/02-the-core-backend/018-transactions-and-isolation-1|lesson 018]] and [[backend/frameworks/c-sockets/02-the-core-backend/019-transactions-and-isolation-2|lesson 019]]).

## What you'll learn in this subject
<!-- bite: d336e8fb-2ad9-428f-af93-a5411c28fae1 -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: 387d2c33-6be9-4b0e-a3f3-dc5d7dd799a7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f5a0b414" -->
   Why build a server in C with no framework?

   - [x] It shows what every other framework is doing for you
   - [ ] It is usually fastest for a normal app
   - [ ] C removes the need for a database

   <details><summary>Answer</summary>

   It shows what every other framework is doing for you.

   </details>

2. <!-- q: gap id="65c236ed" answers="everything" -->
   Here there is no framework at all, so you build almost ___ yourself.

   <details><summary>Answer</summary>

   everything. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="e5051138" -->
   In your own words, why is the concurrency model described as whatever you build?

   <details><summary>Answer</summary>

   C provides no built-in runtime to decide how connections are handled, so the programmer chooses and builds the approach — threads, a thread pool, or an event loop — instead of inheriting one.

   </details>

## Before moving on
<!-- bite: a28b1577-22a2-43d7-8df7-f260c0587c5f -->

**Done when** you can describe building a server in C yourself in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/c-sockets/01-getting-set-up/001-installing-and-setting-up-c-sockets|001 — Installing and Setting Up C]]. It is still coming soon.

## Related
<!-- bite: 169bee4b-2b88-4048-84c7-62501656fe0b -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/c-sockets/01-getting-set-up/001-installing-and-setting-up-c-sockets|001 — Installing and Setting Up C]]

## About this lesson
<!-- bite: f243e86d-a60c-4b76-8bf4-76838e277384 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what building a server in C yourself is and the planned route. **Sources:** the [[backend/frameworks/c-sockets/index|subject index]] and its 001 stub.
