# JavaScript

## What JavaScript is

**JavaScript is the programming language of the browser and of Node, a loose-typed language whose runtime behaviour — coercion, prototypes and one event loop — decides what your code actually does.**

You have met it running every page you open and a great many servers behind those pages. This course teaches the language itself, with its caveats first-class: how values convert between kinds, how objects inherit through a chain of prototypes, how functions capture their birth environment and lose their `this` when extracted, and how a single event loop orders promises against timers. Lesson 21 collects every trap into one checklist with a repro for each.

A browser-surface stub lives in the frontend course ([[frontend/01-foundations/03-javascript-basics|JavaScript Basics]]); this subject teaches the language with Node and links there where the page matters.

## By the end you'll be able to

1. Trace any equality, arithmetic surprise, closure capture or prototype lookup to the exact mechanism, with a runnable repro.
2. Predict event-loop ordering for promises, timers, `await` and Node's own queues — and say which parts are ordered by rule and which reversed between runs.
3. Write defended JavaScript: strict tests, integer money, `let` bindings, bound callbacks, explicit sorts, handled rejections, and checked JSON round trips.
4. Say, for code you did not write, which collected trap it is exercising — and fix it by the defended form.

## Lessons

**Getting started**

0. [[languages/13-javascript/00-introduction|00 — Introduction to JavaScript]] — what JavaScript is, where its surprises live, and the route through this subject
1. [[languages/13-javascript/01-installing-and-setting-up-javascript|01 — Installing and Setting Up JavaScript]] — Node installed, version recorded instead of pinned, first file ran

**Values, and how they convert**

2. [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — the eight kinds, `typeof` with its `null` wart, and the eight falsy values
3. [[languages/13-javascript/03-variables-hoisting-and-the-tdz|03 — Variables, Hoisting and the TDZ]] — `var` arrives empty, functions arrive callable, `let` and `const` arrive locked
4. [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]] — the five-step `==` ladder, the truthiness table, and the broken chain
5. [[languages/13-javascript/05-strings|05 — Strings]] — code units against code points, immutability, templates, and extraction traps
6. [[languages/13-javascript/06-numbers-and-bigint|06 — Numbers and BigInt]] — $0.1 + 0.2$ traced in stored binary, the $2^{53}-1$ ceiling, `NaN`, and exact BigInt
7. [[languages/13-javascript/07-objects-and-references|07 — Objects and References]] — one shared box per object, aliasing, shallow copies, freeze depth, and the `__proto__` key
8. [[languages/13-javascript/08-arrays-and-their-caveats|08 — Arrays and Their Caveats]] — holes against stored `undefined`, the string-default sort, and the mutating method zoo

**Functions and inheritance**

9. [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]] — captured environments, the `var`-loop trap and its `let` fix, scope chains
10. [[languages/13-javascript/10-this-and-arrow-functions|10 — this and Arrow Functions]] — the four `this` rules, extraction losing the object, and lexical `this`
11. [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] — lookup traced hop by hop to `null`, `Object.create`, and both `instanceof` failures
12. [[languages/13-javascript/12-classes|12 — Classes]] — the same chain with named syntax, private fields, accessors, and an honest sugar verdict
13. [[languages/13-javascript/13-symbols-iterators-and-generators|13 — Symbols, Iterators and Generators]] — unique and registry symbols, the iterator protocol driven by hand, suspended generators

**Errors, modules, and the async core**

14. [[languages/13-javascript/14-errors-and-exceptions|14 — Errors and Exceptions]] — unwinding to `catch`, `finally` replacing outcomes, `cause` chains, custom error classes
15. [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules: ESM and CJS]] — imports evaluating first, live bindings, require caching, and circular dead zones
16. [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]] — the centrepiece: stack, microtask and macrotask queues, four puzzles traced turn by turn
17. [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]] — states, chaining, error routing, the four combinators, sequential-await delays, fatal unhandled rejections

**Collections, data, and the runtime**

18. [[languages/13-javascript/18-maps-sets-and-weak-collections|18 — Maps, Sets and Weak Collections]] — any-value keys in true order, deduplication, and entries that die with their keys
19. [[languages/13-javascript/19-json-and-data-caveats|19 — JSON and Data Caveats]] — the drop/null/throw round-trip table, replacers and revivers, and honest cloning
20. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|20 — The Runtime: How Node Runs Your Code]] — loop phases, a blocking line freezing due timers, the thread pool, and exit codes

**The caveats, collected and practised**

21. [[languages/13-javascript/21-the-caveats-collected|21 — The Caveats Collected]] — twenty traps from the whole course, one runnable repro each
22. [[languages/13-javascript/22-practice-exercises|22 — Practice Exercises]] — twelve exercises that make you reproduce the gotchas, prediction first
23. [[languages/13-javascript/23-practice-exercises-solutions|23 — Practice Exercises: Solutions]] — every exercise solved with its measured output on the recorded Node

**Capstone: one programme, assembled**

24. [[languages/13-javascript/24-capstone-1-spec-parser-and-aggregator|24 — Capstone 1: Spec, Parser and Aggregator]] — logwatch-js begun: spec first, one anchored parser pattern, one-pass aggregation, interim command checked against a prediction
25. [[languages/13-javascript/25-capstone-2-bounded-concurrent-fetch-and-atomic-report|25 — Capstone 2: Bounded Concurrent Fetch and Atomic Report]] — hand-rolled bounded concurrency over `fetch` against a local stub only, atomic temp-sync-rename report, ten `node:test` tests, full command
26. [[languages/13-javascript/26-capstone-3-tests-timing-and-shipping|26 — Capstone 3: Tests, Timing and Shipping]] — workload and probe, the list-scan-to-`Set` swap with tests unchanged, measured sequential-versus-bounded timings, README and a clean-copy ship

**Interview bank:** [[languages/13-javascript/interview/index|JavaScript interview prep]] — two files, the language round and the async/runtime round, each question linked to the lesson that teaches it.

## Where the frameworks are

`languages/` teaches the language; `backend/frameworks/` teaches the frameworks: Express and Node sit in [[backend/frameworks/express/index|backend/frameworks/express/]] and [[backend/frameworks/node/index|backend/frameworks/node/]], and a first Express app in context is [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|What Express Is and a First App]]. The browser surface — the DOM, events on a page — belongs to the frontend course, whose [[frontend/01-foundations/03-javascript-basics|JavaScript Basics]] lesson is planned as a stub; this subject links to it where the browser matters and otherwise teaches with Node.

## About this subject

- **Level:** beginner to advanced.
- **Checked:** every runnable example was run with Node `v26.13.1` (npm `11.20.0`). You don't need that exact version: run `node --version` where you work and compare. Where behaviour depends on the version (the `process.nextTick` ordering at ES-module top level in lesson 16, require-of-ESM in lesson 15, `toSorted` in lesson 08) the lesson says so and asks you to check yours. Outputs with no fixed order (a top-level zero timer against `setImmediate`, lesson 20) are shown in both orders seen across repeated runs.
- **Not covered yet:** browser APIs (the DOM, canvas and Web APIs belong to the frontend course); dates beyond JSON round trips (parsing quirks and time zones); regular expressions; `worker_threads` and Node streams (the Node subject). TypeScript is its own [[languages/14-typescript/index|subject]], built on this one.

## Related

- [[languages/index|Languages]] — all language subjects
- [[languages/06-python/index|Python]] — another deep language subject, with the same exercise shape
- [[languages/13-javascript/interview/index|JavaScript interview prep]] — the question bank for this course
- [[backend/frameworks/express/index|Express]] — this language running a real backend, lesson by lesson
- [[frontend/01-foundations/03-javascript-basics|03 — JavaScript Basics]] — the browser surface, planned in Frontend
