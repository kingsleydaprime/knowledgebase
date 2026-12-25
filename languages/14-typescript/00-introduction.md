---
id: 7afade87-7014-47e5-99fc-282b770cb25d
---

# Introduction to TypeScript

**TypeScript is JavaScript with a checker that reads type annotations and refuses programs whose values do not match them, before the program ever runs.**

## Before you start
<!-- bite: 79425610-c0a9-4bce-812f-2debae5766ce -->

You need working JavaScript first: values and `typeof` from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]], functions from [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]], and modules from [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]]. [[languages/13-javascript/index|JavaScript]] teaches those. This subject assumes them and adds the checker on top.

By the end of this lesson you can:

- say in your own words what TypeScript adds to JavaScript and what it removes at run time
- name where the checker earns its keep: functions, objects, unions and the boundaries where data enters
- name the hard parts still ahead: narrowing, generics, and the caveats collected in [[languages/14-typescript/13-the-caveats-collected|lesson 13]]
- say what to have ready before [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]] installs anything

## What TypeScript is
<!-- bite: 90dd4440-511d-4a09-b877-97fda3a1c7ba -->

JavaScript decides what a value is while the program runs, and discovers a mismatch only when the wrong operation is reached. TypeScript keeps that same runtime and adds a separate pass before anything runs: the checker reads annotations such as `price: number` and checks every assignment, argument and return against them.

So TypeScript is not a different language underneath. The JavaScript values, functions and modules stay exactly as [[languages/13-javascript/index|JavaScript]] taught them. The annotations are erased when the program is compiled to JavaScript; what remains is the same program, with the mistakes the checker caught already removed.

What if nobody wrote the annotations? Most of them do not need writing, because the checker infers many types from the value itself. Writing them by hand is for the places where inference cannot know what you meant: a function boundary, an object shape, or a value that may be one of several shapes.

## Think of it like this
<!-- bite: 66548ec9-fc99-4eb9-8005-88954c7c8785 -->

Think of the checker as a librarian checking books in and out before the reading room opens. Each book carries a label saying what kind it is. A book labelled as a novel cannot be shelved in the atlas row, and the librarian refuses the shelving at the desk, not after a reader has carried it halfway across the building. You write the labels once, and every later mistake is caught at the desk in seconds.

**Where the picture stops working.** A librarian checks real books. The TypeScript checker checks the labels you wrote, not reality itself: data arriving from a network, a file or a form carries whatever label it was given, and the checker cannot tell whether that label was earned. That gap, between the label and the real value, is where [[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects its caveats.

## The key ideas, before you start
<!-- bite: 318c590a-558d-40fa-8779-eb2a964ab5b8 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Types are checked, then erased.** The checker refuses mismatched values before the program runs, and the output is plain JavaScript ([[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] and [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]).
2. **Most types are worked out for you.** Inference fills in types from the values, so you write far fewer than you'd expect ([[languages/14-typescript/03-basic-types-and-inference|lesson 03]]).
3. **Shape matters, not names.** Any object with the right fields fits a type, whatever it is called ([[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]]).
4. **A value can be one of several types.** A union says what it might be, and a check narrows it down to one ([[languages/14-typescript/06-unions-literals-and-null|lesson 06]] and [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).
5. **Generics keep types flowing through.** A function written once can keep track of whatever type goes in and comes out ([[languages/14-typescript/09-generics|lesson 09]]).

## Where we stopped
<!-- bite: bfe45c95-0f7a-4cef-8368-3c4efd25ccaf -->

There is no project yet and nothing is installed. The project this subject grows is a small typed menu card program called `menu-card`: a list of dishes, prices worked out by typed functions, and orders that can be one of a few shapes. [[languages/14-typescript/01-installing-and-setting-up-typescript|Lesson 01]] creates its folder and its first configuration file.

## Terms used in this lesson
<!-- bite: 92c59b0e-0708-447e-8754-9db9ba4b9b63 -->

1. **Type annotation**: A type annotation is a note, written after a name with a colon, saying what kind of value that name may hold, such as `price: number`. The checker verifies the note; the runtime throws it away.
2. **Type checker**: The type checker is the part of the TypeScript compiler that reads annotations and inferred types and refuses a program whose values do not fit them. It runs before your code runs, and the errors it prints are compile errors, not runtime errors.
3. **Inference**: Inference is the checker working a type out from the value itself instead of from a note you wrote. `const price = 1500` infers `number` for `price` with no annotation at all.
4. **Static and dynamic**: A statically checked language checks types before the program runs; a dynamically checked language checks them while it runs. JavaScript is dynamic; TypeScript is static checking layered over the same dynamic runtime.
5. **Erasure**: Erasure is the compiler dropping every annotation when it writes JavaScript out, because JavaScript has nowhere to put them. Types never reach the browser, the server, or your users.

## Step 1: the route, in four groups
<!-- bite: c8ad4143-36a8-4e56-83cd-fdfecd730ac6 -->

The subject builds types in the order you will use them every day, not in handbook order:

- **The everyday core:** why types, basic types and inference, typing functions, objects, unions and null.
- **Control flow with types:** narrowing, arrays and tuples, generics, and classes.
- **The type-level machinery:** utility and mapped types, conditional types with `infer`, then [[languages/14-typescript/13-the-caveats-collected|lesson 13]], which collects every caveat in one place with a repro for each.
- **The boundary with the real world:** modules and declaration files for untyped JavaScript, then tooling: emit, strictness flags and testing.

Then two practice lessons close the subject: exercises, and their solutions worked one step per line.

## Step 2: what you will have made
<!-- bite: 50bc42fd-bc31-4f9f-bc39-53aa92fe09b7 -->

By the end you will have `menu-card`: a small program whose dishes, prices and orders are typed, whose order shapes are narrowed safely, whose price functions are generic where the shape genuinely varies, and whose one untyped JavaScript helper gained a declaration file so the checker can see through it.

You will also have a set of reflexes, which matter more than the program: widening a type when a value varies, narrowing when it does not, reaching for `unknown` at a boundary instead of `any`, and knowing exactly which promises the checker does and does not make.

## Step 3: what to have ready before lesson 01
<!-- bite: b0c69ed7-3888-4bd8-8919-5efa00fe8586 -->

Have Node.js and npm available, or be ready to install them there; [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]] does that step by step for each operating system and checks the versions. Have an editor that understands TypeScript, and be able to run a terminal command and read the folder it runs in. Nothing else is needed: no framework, no account, and no network beyond installing two packages.

## Worked example 1: the same mistake, in JavaScript and in TypeScript
<!-- bite: a2f6ab80-edca-4a60-ace6-10e6f4dada46 -->

**What we know.** A price function takes a number.

```ts
function withVat(price: number): number {
  return price * 1.075;
}
withVat(1500);
```

Predict the call `withVat("1500")` before reading on. In JavaScript the string is multiplied happily into a number or a nonsense string, and the mistake surfaces later, far from the call. TypeScript refuses the call at the desk: the argument is a string where a number was promised, and the error names the line.

## Worked example 2: inference doing the quiet work
<!-- bite: 578dd564-e877-4168-ad41-9c888a91ef54 -->

**What we know.** No annotations are written here at all.

```ts
const dishName = "Jollof rice";
const price = 1500;
let available = true;
```

Work it out line by line. Line 1 binds a string, so `dishName` is inferred as the literal type `"Jollof rice"`, because a `const` never changes. Line 2 infers `number`. Line 3 is a `let`, so it widens to `boolean`. Three types, none written by hand. [[languages/14-typescript/03-basic-types-and-inference|Lesson 03]] teaches widening properly, including the cases where it surprises you.

## Worked example 3: promising less than you know
<!-- bite: ec0b48d9-3188-47a3-bd30-fb9afd6ba73e -->

**What we know.** A variable may hold either of two shapes.

```ts
type Order = { kind: "dine-in"; table: number } | { kind: "takeaway" };
function labelOf(order: Order): string {
  return order.kind;
}
```

The return reads `order.kind`, which is safe in both shapes because both carry a `kind` string. Reading `order.table` instead would be refused, because the takeaway shape has no table. That refusal is the whole subject in miniature: say what may arrive, and the checker stops proofs about the rest.

## Seeing the picture
<!-- bite: e6aa44b2-d225-4359-82bd-545f90ee98bb -->

Look at where the project ends up: most of it is checked TypeScript, and exactly one JavaScript helper sits behind a declaration file.

![The course project map showing eight files at the end of the subject: a package file and a configuration file, four source files, an untyped helper with its declaration file, and one test file.](images/ts-project-map.svg)

## The TypeScript in this lesson
<!-- bite: 66446987-17fc-4684-9ff7-0ca03dd0dab1 -->

1. `function withVat(price: number): number` — the annotation after `price` promises a number in, and the annotation after the parameters promises a number out.
2. `const dishName = "Jollof rice"` — no annotation, yet the checker infers the literal type, because a `const` string never widens.
3. `type Order = { kind: "dine-in"; table: number } | { kind: "takeaway" }` — a union saying an order is one shape or the other, never both, never neither.
4. `order.kind` — reading a property both shapes carry is allowed before any narrowing; reading `table` is not, and [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]] fixes that with a check.
5. `tsc` — the compiler command [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]] installs. It checks types and, on request, writes JavaScript with the annotations erased.

## Common pitfalls and traps
<!-- bite: 1efef76d-d9b2-44fa-9f81-77f4b6010444 -->

1. **Expecting types at run time.** Annotations are erased. Code that branches on a type name, or assumes a value was checked because it was annotated, will guard nothing.
2. **Repeating JavaScript instead of adding types.** This subject assumes the JavaScript course. A lesson here never re-teaches closures or promises; it teaches what the checker knows about them.
3. **Annotating everything by hand.** Inference covers most local variables. Hand-written annotations belong at boundaries, where they are a promise to the next reader.
4. **Treating a green check as proof about the outside world.** The checker proves values match their labels. Data from a network arrives unlabelled until something labels it, and labels can be wrong.
5. **Reading the subject as a list of features.** The order is the teaching: inference before annotation, unions before narrowing, one caveat at a time until [[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects them.

## Check your understanding
<!-- bite: d5d1044c-0caf-44f8-a55b-f68ee289cb5c -->

Try each one before you open the answer.

1. <!-- q: mcq id="034348dc" -->
   What does TypeScript add to a JavaScript program?

   - [x] A checker that reads type annotations and refuses mismatched programs before anything runs
   - [ ] A new runtime that checks every value while the program runs
   - [ ] A database for storing values with their types
   - [ ] A faster engine that executes the same operations quicker

   <details><summary>Answer</summary>

   The annotations are checked before the program runs and then erased. The runtime underneath is still JavaScript, checking values dynamically as it always did.

   </details>

2. <!-- q: mcq id="af2da653" -->
   Why does TypeScript erase its annotations when it compiles?

   - [x] JavaScript has nowhere to store them, and the values underneath are unchanged
   - [ ] Annotations are only comments for other programmers
   - [ ] Erasure makes the output faster in every case
   - [ ] The compiler forgets them by mistake

   <details><summary>Answer</summary>

   JavaScript cannot read `price: number`, so the compiler removes annotations and emits plain JavaScript. The checking already happened; the program keeps the benefit.

   </details>

3. <!-- q: gap id="668c07c2" answers="before" -->
   TypeScript is JavaScript plus a separate pass that runs ___ the program runs.

   <details><summary>Answer</summary>

   Before: the checker runs first and refuses mismatches as compile errors, so they never reach the runtime.

   </details>

4. <!-- q: open id="d71dbbd6" -->
   In your own words, what can the checker not promise about data arriving from a network?

   <details><summary>Answer</summary>

   Model answer: It cannot promise the data matches its label. The value is only checked against the type it was annotated or asserted with; reality is whatever actually arrived, so boundary data needs runtime validation too.

   </details>

5. <!-- q: mcq id="c19ea4d0" -->
   Which of these needs no hand-written annotation to be typed?

   - [x] `const price = 1500`
   - [ ] A function parameter whose value the caller supplies
   - [ ] A property of an object returned by an untyped library
   - [ ] A value read from a JSON response body

   <details><summary>Answer</summary>

   Inference works out `number` from the literal. The other three arrive from outside the expression, so nothing in the file determines their type.

   </details>

6. <!-- q: open id="5f36f355" -->
   Name one reflex this subject is meant to give you, and where you will use it.

   <details><summary>Answer</summary>

   Model answer: Any correct reflex counts, such as reaching for `unknown` at a boundary instead of `any`, narrowing before reading a shape-specific property, or widening a `let` type when a second value arrives. The point is a habit applied at the moment of writing, not a fact recalled later.

   </details>

## Check your understanding: worked problems
<!-- bite: 37aa2d8b-1232-4f85-a705-db3efa376116 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="987d93d8" answer="boolean" -->
   A variable is declared `let available = true;` and later assigned `available = false;`. After the declaration line, what does the checker infer for `available`?

   <details><summary>Answer</summary>

   A `let` boolean widens from the literal `true` to `boolean`, so both assignments fit. Answer: boolean.

   </details>

2. <!-- q: exact id="66efbb06" answer="0" -->
   Count the hand-written annotations in `const price = 1500; const name = "Suya";`. How many?

   <details><summary>Answer</summary>

   Line 1 infers `number`, line 2 infers the literal `"Suya"`. No colon annotation was written, so the count is 0.

   </details>

3. <!-- q: mcq id="6dc255aa" -->
   `type Order = { kind: "dine-in" } | { kind: "takeaway" };` Which property read is allowed on a plain `Order` value with no narrowing?

   - [x] `order.kind`
   - [ ] `order.table`
   - [ ] `order.price`
   - [ ] None of them

   <details><summary>Answer</summary>

   Both shapes carry `kind`, so reading it is safe. Neither shape declares `table` or `price`, so those reads are refused.

   </details>

4. <!-- q: exact id="7486d2fe" answer="1" -->
   In `withVat("1500")` where the parameter is annotated `number`, how many compile errors does the call produce?

   <details><summary>Answer</summary>

   One argument, one mismatch: a string where a number was promised. The checker reports that one error at that call.

   </details>

## Practice — independent task
<!-- bite: 8ba9b3a2-6a0a-4f3e-819a-567cb1ef265e -->

Close the prediction habit before any tooling arrives:

1. Without running anything, write down which of these lines TypeScript would refuse, and the one-line reason for each refusal: `const n: number = "1500";`, `let ok = true; ok = 1;`, `const s = "Jollof"; const t: string = s;`.
2. Say, in one sentence each, what the checker knows about `price` in `const price = 1500`, about `dishName` in `const dishName = "Jollof rice"`, and about a value saved from an HTTP response before any code labels it.
3. Name the four groups of the route from memory, and the lesson where caveats are collected.

**Done when** you can state what TypeScript adds and erases, predict the three verdicts in item 1 (refuse, refuse, accept), and name the route groups with [[languages/14-typescript/13-the-caveats-collected|lesson 13]] as the caveats lesson.

## Tradeoffs, limits and extensions
<!-- bite: f689ccae-f1b9-4731-a298-150520de8208 -->

The trade underneath the whole subject is effort now for certainty early. Annotations and narrower types cost keystrokes and design thought at writing time, and they buy errors at the desk instead of in production, plus editor help that knows what every value may be.

The cost is real and worth naming plainly: the checker only knows what labels say, so a codebase can be fully green and still trust bad data at its boundaries, and the escape hatches (`any`, assertions) spend the certainty the annotations bought. [[languages/14-typescript/13-the-caveats-collected|Lesson 13]] prices those hatches honestly.

## Your project so far
<!-- bite: a5122654-31a7-4f2a-9751-18f0b0db2b00 -->

```text
menu-card/                 ← created in lesson 01, nothing typed yet
└── (empty)                ← lesson 01 adds package.json, tsconfig.json, src/
```

## Before moving on
<!-- bite: 9aa58dfe-8b34-4274-91a0-cab1a0e8c261 -->

**Done when** you can say what TypeScript is, what it erases, and where the checker earns its keep, and you have the three verdicts from the practice prediction written down.

**Next:** [[languages/14-typescript/01-installing-and-setting-up-typescript|01 — Installing and Setting Up TypeScript]]. It installs nothing exotic: Node, npm, the compiler as a project dependency, and an editor check, then compiles a first file.

## Related
<!-- bite: 4094d152-408e-4068-8941-188f1ac08911 -->

- - [[languages/13-javascript/index|JavaScript]] — the runtime underneath every lesson here.
- - [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — what JavaScript values are before the checker labels them.
- - [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]] — gradual typing from the Python side, where hints are ignored at runtime.

## About this lesson
<!-- bite: 0ff4fc7a-a29c-4a4f-ba9d-9b182cad4939 -->

- **Level:** Beginner, assuming JavaScript. **Covers:** what TypeScript is, what the checker adds and what emit removes, the route through the subject, and what to have ready before installing anything.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: 00-introduction predictions were checked against the [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] and [[languages/14-typescript/03-basic-types-and-inference|lesson 03]] probes (inference, widening, literal reads)). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook's first pages and the subject's own lesson list.*
