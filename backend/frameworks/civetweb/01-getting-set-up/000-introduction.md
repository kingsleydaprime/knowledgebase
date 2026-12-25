---
id: f3de1b76-fff8-4636-badb-7f29f8ace8d3
---

# Introduction to civetweb

**civetweb is a tiny web server for C that you add as one header and one source file.**

## Before you start
<!-- bite: 6ff6f68c-b3a8-433e-b784-570b7f05d72e -->

You need the host language and a basic backend picture, and no new software for this lesson:

- Enough [[languages/04-c/index|the C course]] to follow C code without the language becoming the puzzle.
- A sense of what a backend does from [[backend/index|the backend course]]: storing data, applying rules, answering requests. Part 1 revisits those jobs in this subject's terms.

By the end of this lesson you can:

1. Say what civetweb is for, in your own words.
2. Name the route through sections 01 to 08, and say what each section covers.
3. Say what you will build: the Mama Put API, a food-ordering backend, from a first server to a production system.
4. Say what to have ready before [[backend/frameworks/civetweb/01-getting-set-up/001-installing-and-setting-up-civetweb|lesson 001]], which sets up the C toolchain, an editor and curl, the Mama Put project, and Docker with the PostgreSQL image, each with a check that it works.

## What civetweb is
<!-- bite: ed881638-985f-4ae3-98c6-be5339536742 -->

That smallness is its purpose. civetweb is what you reach for when a device or desktop app needs a small web page or API and a larger server would be too much, and it is common in firmware — the built-in software inside a device. Adding it means including one header file (the file other code reads to know what is available) and one source file (the file holding the implementation), rather than adopting a large framework around your whole program.

Tiny is therefore a design statement, not a missing feature list. The subject still plans the same growing backend route as the other frameworks, which is a different scale from those embedded uses — keep both pictures in mind as you read it.

## Think of it like this
<!-- bite: 40341965-9042-4ec4-b800-8f2a2813f912 -->

Think of a small appliance you screw into an existing machine to give it one new ability, such as showing a status page. It arrives compact, comes with clear fitting instructions, and does its one job without taking over the whole machine.

The analogy stops at the fitting. civetweb is software inside your program, not hardware, and embedding it small does not settle how your own routes or rules are designed. It only shows this: one header, one source file, small on purpose.

## The key ideas, before you start
<!-- bite: 639580bb-4b13-4b07-9f63-0def68bae524 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **The whole server is two files.** You add one header and one source file to your program, and it serves HTTP ([[backend/frameworks/civetweb/02-the-core-backend/002-civetweb|lesson 002]]).
2. **Handlers are callbacks.** You register a C function for an address, and civetweb calls it when a request arrives ([[backend/frameworks/civetweb/02-the-core-backend/003-routing|lesson 003]]).
3. **Requests run on several threads.** Two requests can be in your code at once, so anything they share needs a lock ([[backend/frameworks/civetweb/02-the-core-backend/002-civetweb|lesson 002]]).
4. **In C, every byte is yours to check.** Nothing stops a request from being longer than you expected, so every length is checked before it is copied ([[backend/frameworks/civetweb/02-the-core-backend/007-validation-1|lesson 007]] and [[backend/frameworks/civetweb/02-the-core-backend/008-validation-2|lesson 008]]).
5. **A transaction keeps an order whole.** The order and its items are saved together or not at all, even when two customers order at the same moment ([[backend/frameworks/civetweb/02-the-core-backend/015-transactions-and-isolation-1|lesson 015]] and [[backend/frameworks/civetweb/02-the-core-backend/016-transactions-and-isolation-2|lesson 016]]).

## What you'll learn in this subject
<!-- bite: a85295d8-4c34-4378-95b4-f9ff694f5461 -->

Most of these lessons are still coming soon. The planned lessons, in order:

Getting set up first, then Part 1, the core backend: its opening topic, routing, middleware, structuring the app, wiring dependencies, checking input, shaping errors, storing data, and transactions. Part 2, designing the API properly: listing records, indexes, versioning, and documentation. Part 3, who can do what: proving who a caller is, deciding what they may do, guarding the app, safe repeated calls, and testing. Part 4, what real products need: payments, background jobs, caching, short links, and live updates. Part 5, other ways to talk. Part 6, more than one service. Part 7, production: observing the running system, load testing, configuration, and deployment.

Across those lessons you build one growing project: a food-ordering API, called Mama Put, with a well-designed REST interface, payments and webhooks, background jobs, a live kitchen screen, and a second service for notifications, then testing, observing and deploying it. REST is a style for designing web addresses and requests.

## Check your understanding
<!-- bite: 0dca4906-77a4-439d-8292-a34274c2dc9a -->

Try each one before you open the answer.

1. <!-- q: mcq id="0b52d724" -->
   How is civetweb added to a program?

   - [x] As one header file and one source file
   - [ ] As a whole new programming language
   - [ ] Only by replacing the device firmware

   <details><summary>Answer</summary>

   As one header file and one source file.

   </details>

2. <!-- q: gap id="05e0c6e1" answers="firmware" -->
   civetweb is common in ___, the built-in software inside a device.

   <details><summary>Answer</summary>

   firmware. The blank is filled from the description given in this lesson.

   </details>

3. <!-- q: open id="084a6049" -->
   In your own words, when is civetweb the right reach?

   <details><summary>Answer</summary>

   When a device or desktop app needs a small web page or API and a tiny embedded server fits better than a larger framework. Its one-header, one-source-file shape is the point.

   </details>

## Before moving on
<!-- bite: 87276b04-2bfe-4776-99aa-f55162a2a485 -->

**Done when** you can describe civetweb in your own words, name the planned route, and say what the subject plans to build.

**Next:** [[backend/frameworks/civetweb/01-getting-set-up/001-installing-and-setting-up-civetweb|001 — Installing and Setting Up civetweb]]. It is still coming soon.

## Related
<!-- bite: af4089bc-95bd-4d2d-a56b-2a45d3f36dc9 -->

- [[backend/frameworks/index|All frameworks]]
- [[backend/frameworks/civetweb/01-getting-set-up/001-installing-and-setting-up-civetweb|001 — Installing and Setting Up civetweb]]

## About this lesson
<!-- bite: 245dd16b-b16d-4bf5-a625-2e3c6ebe8e13 -->

**Level:** introductory, assuming the host language and a basic backend picture. **Covers:** what civetweb is and the planned route. **Sources:** the [[backend/frameworks/civetweb/index|subject index]] and its 001 stub.
