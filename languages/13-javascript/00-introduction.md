---
id: afc7415e-827d-4d1b-93e4-477bdba86fbf
---

# Introduction to JavaScript

**JavaScript is the loose-typed language of the browser and of Node, whose coercion, prototypes and event loop must be learned directly.**

## Before you start
<!-- bite: 99959875-250f-4874-a186-e60010f78401 -->

You should be able to open a terminal, create a folder, and write and run one small program in any language. If no language is familiar yet, a first language course such as [[languages/06-python/00-introduction|Introduction to Python]] will make the opening lessons easier, but nothing in [[languages/13-javascript/01-installing-and-setting-up-javascript|lesson 01]] assumes it.

By the end of this lesson you can:

1. Say what JavaScript is for, in the browser and in Node, without naming a framework.
2. Name the three runtime behaviours this course teaches first-class: how values convert, how objects inherit, and how the event loop orders work.
3. Say exactly what you will have built by lesson 23, and what to have ready before [[languages/13-javascript/01-installing-and-setting-up-javascript|lesson 01]].

## What JavaScript is
<!-- bite: e080fa6d-5ff9-4a8e-bc8d-76653c9c0b5c -->

You have probably already run JavaScript today without opening an editor: every page in a browser, and a great many servers behind those pages, run it. But what is running when a page loads, and what decides the order of the lines when some of them wait for a network answer?

JavaScript is a language with one thread of execution and a queue of waiting work. It is loosely typed: a value carries its type at run time, and operators convert values to other types when you ask them to combine. Objects inherit from other objects through a chain of prototypes, not from copied blueprints. Those three sentences explain most of the surprises in this course, and the lessons take them one at a time, each with runnable code whose output was measured before it was printed here.

## Think of it like this
<!-- bite: 1242ff21-e937-42d0-8b37-ee1d2f6bd2fb -->

Think of one cook in a small kitchen. She cooks one dish at a time with her own hands. While a pot simmers, she does not stand watching it; she dishes up the next plate. When a pot is ready, its ticket goes to the front of the pass, and she picks tickets up in the order they reach the front.

**Where the picture stops working.** A real cook can carry two plates at once and can taste the soup while it simmers. JavaScript code on its one thread runs one callback to completion before the next begins, and a long-running line of code blocks every ticket behind it. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Lesson 20]] measures exactly that block.

## The key ideas, before you start
<!-- bite: 706d133c-9ff6-47cf-a190-2b76f1d3d1bd -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Values change type silently.** JavaScript converts types behind your back, so a string and a number can compare equal; strict equality stops that ([[languages/13-javascript/02-values-types-and-typeof|lesson 02]] and [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]).
2. **Objects are shared by reference.** Passing an object hands over the same object, not a copy, so a change shows up everywhere ([[languages/13-javascript/07-objects-and-references|lesson 07]]).
3. **Functions remember where they were made.** A closure keeps the variables around it alive, even after the outer function has finished ([[languages/13-javascript/09-functions-scope-and-closures|lesson 09]]).
4. **Classes are built on prototypes.** An object looks up missing properties on its prototype, and classes are a neater way to write that ([[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]] and [[languages/13-javascript/12-classes|lesson 12]]).
5. **One thread, and an event loop.** Slow work such as a download is handed off and finished later, through promises and async/await ([[languages/13-javascript/16-the-event-loop|lesson 16]] and [[languages/13-javascript/17-promises-and-async-await|lesson 17]]).

## Where we stopped
<!-- bite: fe9d54ce-9f1f-49f7-8a50-8f4992d27c89 -->

Nothing exists yet except this course. By the end of [[languages/13-javascript/01-installing-and-setting-up-javascript|lesson 01]] you will have a `js-lab` folder with one ran file in it, and every lesson after that adds its own file to the same folder, so the lab is a record of the course in order.

## Terms used in this lesson
<!-- bite: 60c615ac-10ad-4512-a072-2714f0ee7b7b -->

1. **Runtime**: This is the program that executes your code while it runs. In a browser the runtime is the browser tab; on this course it is Node, started with the `node` command.
2. **Value**: This is any piece of data a program is working with: a number, a word, a list, a function. A value has a type, which says what kind of thing it is.
3. **Callback**: This is a function you hand to other code to be called later, when something happens. A timer callback is called when its time arrives; a promise callback is called when a result is ready.
4. **Event loop**: This is the repeating mechanism that takes the next waiting callback and runs it. [[languages/13-javascript/16-the-event-loop|Lesson 16]] is devoted to it, because its order decides what your program prints.
5. **Prototype**: This is an object that another object inherits from. Looking up a property walks from the object to its prototype and onwards. [[languages/13-javascript/11-prototypes-and-inheritance|Lesson 11]] walks that chain step by step.

## The route through the subject
<!-- bite: 86971198-960b-473a-a6fe-802d7c574c40 -->

[[languages/13-javascript/02-values-types-and-typeof|Lesson 02]] to [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]] teach the values themselves: types, variables, coercion, strings, numbers, objects and arrays, with the traps in each one taught where they first bite. [[languages/13-javascript/09-functions-scope-and-closures|Lesson 09]] to [[languages/13-javascript/13-symbols-iterators-and-generators|lesson 13]] teach functions and inheritance: scope and closures, the `this` keyword, prototypes, classes, and the symbol and iterator protocols. [[languages/13-javascript/14-errors-and-exceptions|Lesson 14]] and [[languages/13-javascript/15-modules-esm-and-cjs|lesson 15]] cover errors and the two module systems. [[languages/13-javascript/16-the-event-loop|Lesson 16]] and [[languages/13-javascript/17-promises-and-async-await|lesson 17]] are the centrepieces, the event loop and promises, traced queue by queue with runs you can repeat. [[languages/13-javascript/18-maps-sets-and-weak-collections|Lesson 18]] to [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]] cover collections, JSON, and how Node itself runs your code. [[languages/13-javascript/21-the-caveats-collected|Lesson 21]] collects every caveat from the course into one checklist, each with a runnable repro, and lessons 22 and 23 set and solve exercises that reproduce the gotchas on purpose.

## Step 1: predict, then run the preview
<!-- bite: c726ceed-3934-4961-a43d-06eaa5c42ce9 -->

Write the three predictions for the file in the worked example below before you create or run it: `typeof null`, `"" == 0`, and `0.1 + 0.2`. This prediction-first rhythm is the course's method in every lesson.

**Done when** your three predictions are written down, ready to reconcile against the measured output.

## Worked example 1: one line, three languages of surprise
<!-- bite: edf3ac7a-a36a-44ec-878b-1a47273d0029 -->

Predict each line before you run it. This file, saved as `preview.mjs` and run with `node preview.mjs`, is a runnable example:

```js
console.log(typeof null);
console.log("" == 0);
console.log(0.1 + 0.2);
```

```text
object
true
0.30000000000000004
```

Three one-liners, three previews of the course: `typeof null` is a wart from 1995 that never changed, loose equality converts the empty string to `0`, and decimal fractions are stored as binary fractions so their sum prints long. Every one of those outputs is traced properly in [[languages/13-javascript/02-values-types-and-typeof|lesson 02]], [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]] and [[languages/13-javascript/06-numbers-and-bigint|lesson 06]].

## Seeing the preview outputs
<!-- bite: eeba2902-96f7-4cb3-bd24-ac27b3832b71 -->

![Three preview outputs from lesson 00: typeof null answers object, the empty string equals 0 under loose equality, and 0.1 plus 0.2 prints 0.30000000000000004](images/js-course-map.svg)

The picture shows the whole route; the preview lines show why the route goes the way it does. [[languages/13-javascript/02-values-types-and-typeof|Lesson 02]] starts with the first line, [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]] with the second, and [[languages/13-javascript/06-numbers-and-bigint|lesson 06]] with the third.

## The JavaScript in this lesson
<!-- bite: 8f3069d9-fc3f-4ffa-a579-e57d380f9b8b -->

1. **`typeof null`**: This asks for the type of `null` and gets `object`, the mislabel [[languages/13-javascript/02-values-types-and-typeof|lesson 02]] explains and works around.
2. **`"" == 0`**: This is loose equality. It converts before comparing, so it says `true`. [[languages/13-javascript/04-operators-coercion-and-equality|Lesson 04]] maps every conversion it can do.
3. **`0.1 + 0.2`**: This adds two binary fractions and prints `0.30000000000000004`. [[languages/13-javascript/06-numbers-and-bigint|Lesson 06]] traces it in binary-value terms.

## Common pitfalls and traps
<!-- bite: 221d1d26-646d-48b9-aab8-c5c17e1ca941 -->

1. **Reading a framework's shape as the language's.** Express, React and friends are libraries on top of this language and its runtime. When one behaves oddly, the cause is usually a rule in [[languages/13-javascript/02-values-types-and-typeof|lesson 02]] to [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]], not the library.
2. **Assuming the browser surface is this course.** The DOM teaching belongs to the frontend course; its starter stub is [[frontend/01-foundations/03-javascript-basics|JavaScript Basics]]. This course links to that surface where it matters and otherwise teaches the language with Node.
3. **Skimming the caveats as trivia.** Each trap in [[languages/13-javascript/21-the-caveats-collected|lesson 21]] has cost a real program its data or its afternoon. They are the curriculum, not footnotes.

## Check your understanding
<!-- bite: dca71eea-f021-4e82-b48d-7dc6a492939c -->

Try each one before you open the answer.

1. <!-- q: mcq id="6803fde6" -->
   What does `typeof null` print?

   - [ ] null
   - [x] object
   - [ ] undefined
   - [ ] It throws an error

   <details><summary>Answer</summary>

   `object`. It is the historic wart [[languages/13-javascript/02-values-types-and-typeof|lesson 02]] starts from: `null` was tagged like an object in the first engine and the answer never changed.

   </details>

2. <!-- q: mcq id="b0c722bf" -->
   In one sentence, what runs between two callbacks in the event loop?

   - [ ] A new thread is started for each callback
   - [x] The waiting queue is checked and microtasks drain before the next callback runs
   - [ ] The program restarts from the first line
   - [ ] Nothing; callbacks interrupt each other

   <details><summary>Answer</summary>

   The loop takes the next waiting callback, runs it to completion, drains the microtask queue, then takes the next. [[languages/13-javascript/16-the-event-loop|Lesson 16]] traces this queue by queue.

   </details>

3. <!-- q: exact id="1fc2ad15" answer="0.30000000000000004" -->
   What does `0.1 + 0.2` print in Node?

   <details><summary>Answer</summary>

   `0.30000000000000004`. Neither decimal is stored exactly in binary, and [[languages/13-javascript/06-numbers-and-bigint|lesson 06]] traces the stored values.

   </details>

4. <!-- q: gap id="32d77cda" answers="prototype" -->
   When JavaScript looks up a property an object does not own, it walks to the object's ___ and looks there.

   <details><summary>Answer</summary>

   Prototype. The walk continues up the chain until it finds the property or reaches `null`. [[languages/13-javascript/11-prototypes-and-inheritance|Lesson 11]] is this walk.

   </details>

5. <!-- q: mcq id="386390a0" -->
   Which sentence describes JavaScript's typing?

   - [x] Loosely typed: values carry types at run time and operators convert between them
   - [ ] Statically typed: the compiler rejects every type mismatch before running
   - [ ] Untyped: values have no types at all
   - [ ] Gradually typed only inside TypeScript files

   <details><summary>Answer</summary>

   Loosely typed at run time. That is why `"" == 0` converts instead of refusing, mapped in [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]. TypeScript adds checking on top; it does not change these run-time rules.

   </details>

6. <!-- q: open id="50880521" -->
   Name the three runtime behaviours this course puts first-class, and say which lesson is the centrepiece for the third.

   <details><summary>Answer</summary>

   Coercion and equality ([[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]), prototype inheritance ([[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]), and the event loop (`16`). [[languages/13-javascript/21-the-caveats-collected|Lesson 21]] then collects every trap from all three and the lessons between.

   </details>

## Check your understanding: worked problems
<!-- bite: bf541b00-d2e2-4b44-97cb-9cc507066b51 -->

Work each one before you open the answer.

1. <!-- q: exact id="90415405" answer="thinking" -->
   A file prints `console.log(typeof "thinking")`. What single word does it print?

   <details><summary>Answer</summary>

   `string`. Text in quotes is a string value, and `typeof` names its type. [[languages/13-javascript/02-values-types-and-typeof|Lesson 02]] measures the full row.

   </details>

2. <!-- q: mcq id="f19c154f" -->
   Predict: `console.log("" == false)`.

   - [x] true
   - [ ] false
   - [ ] undefined

   <details><summary>Answer</summary>

   `true`. Loose equality converts the empty string to `0` and `false` to `0`. [[languages/13-javascript/04-operators-coercion-and-equality|Lesson 04]] traces the conversion order.

   </details>

3. <!-- q: exact id="4d32ffa2" answer="object" -->
   Predict the output of `console.log(typeof [])`.

   <details><summary>Answer</summary>

   `object`. Arrays are objects, so `typeof` gives them the same answer as a plain object. [[languages/13-javascript/02-values-types-and-typeof|Lesson 02]] and [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]] use this.

   </details>

4. <!-- q: open id="3039dfec" -->
   A timer callback and a promise callback are both waiting. Which runs first, and where is that traced?

   <details><summary>Answer</summary>

   The promise callback, because microtasks drain before the next timer callback. [[languages/13-javascript/16-the-event-loop|Lesson 16]] traces it in tables, verified by running Node.

   </details>

## Practice — independent task
<!-- bite: 666436ec-acf2-4225-9796-212b80198bae -->

Create the folder you will use for the whole course and write the preview file from Worked example 1 in it, predicting all three outputs on paper first.

**Done when** `node preview.mjs` prints the three measured lines, and you can say which lesson owns each surprise.

## Tradeoffs, limits and extensions
<!-- bite: 24c459a8-c820-42fb-b948-edf972df0aaa -->

This course teaches the language through Node, because Node is where its server-side behaviour can be run and measured in a terminal. The browser differs in the APIs it adds — the DOM, fetch, timers with the same queue rules — and where a browser rule and a Node rule differ, [[languages/13-javascript/16-the-event-loop|lesson 16]] and [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]] say so with a run. The browser page itself belongs to the frontend course.

## Before moving on
<!-- bite: c5b71585-93d1-439c-a214-7d2733d6180b -->

**Done when** you can say what JavaScript is for in a browser and in Node, name the three first-class runtime behaviours, and have the `js-lab` folder ready with the preview file ran.

**Next:** [[languages/13-javascript/01-installing-and-setting-up-javascript|01 — Installing and Setting Up JavaScript]]. Nothing in the later lessons can be run until Node is installed and its version recorded.

## Related
<!-- bite: 6aa3b8c2-af90-4615-8b94-a553381c2a1d -->

- [[frontend/01-foundations/03-javascript-basics|JavaScript Basics]] — the browser surface, planned in the frontend course
- [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|What Express Is and a First App]] — this language running a real server, for context
- [[languages/06-python/06-iterators-generators-and-comprehensions|Python Iterators and Generators]] — the same course shape in another language

## About this lesson
<!-- bite: 53fa39f5-904d-49cc-957d-a0e4d94d319a -->

- **Level:** Beginner. Part of [[languages/13-javascript/index|JavaScript]], the orientation lesson: what the language is, where its surprises live, and the route through the subject. It installs nothing; [[languages/13-javascript/01-installing-and-setting-up-javascript|lesson 01]] does the setup.
- Every runnable line in this course was run on the authoring machine before it was printed, with outputs named by lesson. Run `node --version` where you work, record what it prints, and expect the same behaviour with small differences only where a lesson flags a version-specific observation.
