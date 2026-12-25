---
id: dba447e8-9169-454d-a042-6eafaabba401
---

# Modules: ESM and CJS

**ES modules evaluate their imports before the importing body and share live bindings, while CommonJS evaluates once on first require and hands back a cached exports object.**

## Before you start
<!-- bite: d2e44e97-d522-4de2-8ebf-154bd3183089 -->

You should be able to run `.mjs` files from [[languages/13-javascript/01-installing-and-setting-up-javascript|01 — Installing and Setting Up JavaScript]] and explain binding readiness from [[languages/13-javascript/03-variables-hoisting-and-the-tdz|03 — Variables, Hoisting and the TDZ]]. This lesson's demos use several small files so evaluation order can be seen.

After this lesson you will be able to:

1. Predict evaluation order for an import graph, including why imported files run before the importer's first line.
2. Choose between ESM (`.mjs`, or `.js` with `"type": "module"`) and CJS (`.cjs`), and interop between them correctly.
3. Explain live bindings and require caching, and reproduce the circular-import dead-zone failure.

## What a module is
<!-- bite: 3f57e145-faa3-4d33-9d61-8143224f5a13 -->

A module is a file with its own scope, sharing values only through what it exports. JavaScript has two built-in systems for this. ES modules — `import` and `export`, selected by `.mjs` or by `"type": "module"` in a neighbouring `package.json` — are analysed before running: the engine loads and evaluates the whole import graph first, then runs bodies in dependency order. CommonJS — `require` and `module.exports`, selected by `.cjs` — runs files on demand at the `require` call, caches each result, and hands the same exports object to every later caller. The course's files are ESM; this lesson teaches both because real projects still contain both, and Node interops between them daily.

## Think of it like this
<!-- bite: dbd14f4e-e529-4d70-bc54-fe32961a5436 -->

Think of two ways to assemble a meal. ESM is the caterer who reads the whole menu first, shops for every imported ingredient, and only then starts cooking your dish in the right order. CJS is the cook who walks to the pantry at the moment a recipe says "fetch the stock", and from then on leaves the opened tin where everyone reaching for stock will find the same half-used tin.

**Where the picture stops working.** A caterer finishing shopping does not make ingredients fresher at serving time; ESM imported bindings are live — the exporter can bump a counter and the importer sees the new value. And a circular menu, where two dishes each need the other as an ingredient, can leave the caterer holding an uninitialised ingredient — the dead-zone crash measured below.

## Where we stopped
<!-- bite: add5b4b8-5b2a-425a-9132-c77f7cc3fc34 -->

`js-lab` holds files through `14-errors.mjs`. This lesson adds a small multi-file demo in `js-lab/modules/`: `math-lib.mjs`, `main.mjs`, `lib.cjs`, `main.cjs`, `counter.mjs` with `counter-main.mjs`, and a circular pair. Run them from the vault root with paths such as `node js-lab/modules/main.mjs` in your own copy, or from inside the folder.

## Terms used in this lesson
<!-- bite: e8dcfe21-28cd-4d00-8994-d03fe02f04ef -->

1. **ES module (ESM)**: This is the `import`/`export` system. Node selects it by the `.mjs` extension, or for `.js` files by `"type": "module"` in the nearest `package.json`.
2. **CommonJS (CJS)**: This is the older `require`/`module.exports` system, selected by `.cjs`, or by `"type": "commonjs"` for `.js` files.
3. **Import graph**: This is the whole tree of files reachable by `import` from an entry file, evaluated depth-first before the entry body runs.
4. **Live binding**: This is an imported name that reflects the exporter's current value. If the exporter changes its exported `let`, importers read the new value.
5. **Require cache**: This is Node's store of already-evaluated CJS modules. A second `require` of the same file returns the cached exports without re-running it.
6. **Namespace object**: This is the object `import * as ns` binds: one frozen-ish view listing the module's exports, including `default` when present.

## Step 1: ESM imports evaluate first, bindings are live
<!-- bite: 622f3ef3-96df-41dc-a149-abe65bacefc8 -->

`math-lib.mjs`:

```js
console.log("math-lib.mjs evaluated");
export const piApprox = 3.14;
export function double(x) { return x * 2; }
export default function greet(name) { return `hello ${name}`; }
```

`main.mjs`:

```js
import greet, { double, piApprox } from "./math-lib.mjs";
import * as mathLib from "./math-lib.mjs";

console.log(greet("Ada"));
console.log(double(21), piApprox);
console.log(Object.keys(mathLib));
```

## Step 1: ESM imports evaluate first: what it prints
<!-- bite: 0eece147-0fac-46d3-b132-398710f8b54b -->

```text
math-lib.mjs evaluated
hello Ada
42 3.14
[ 'default', 'double', 'piApprox' ]
```

The library's console line prints before anything in `main` — imports are evaluated, depth-first, before the importer's body runs, wherever the `import` statements sit textually (measured in writing with the import written below a console line in the importer: the imported file still ran first). The namespace lists `default`, `double`, `piApprox` — named exports plus the default. `greet` came in as the default import; the named ones by name.

Live bindings, in `counter.mjs` (`export let count = 0` plus a `bump()` that increments it) imported by a main that prints `count`, calls `bump()`, and prints again: measured `0` then `1`. The importer never held a copy; it holds a view of the exporter's binding.

**Done when** you can predict the four output lines from the two files, including why the library line is first.

## Step 2: CJS requires on demand and caches
<!-- bite: f3b03477-5e93-4530-a853-35b1d3a24e5a -->

`lib.cjs`:

```js
console.log("lib.cjs evaluated");
function double(x) { return x * 2; }
module.exports = { double, answer: 42 };
```

`main.cjs`:

```js
const { double, answer } = require("./lib.cjs");
const again = require("./lib.cjs");
console.log(double(21), answer);
console.log(again.double === double);
```

## Step 2: CJS requires on demand and caches: what it prints
<!-- bite: 9920f5a2-9766-48f8-9b17-e70262af6c96 -->

```text
lib.cjs evaluated
42 42
true
```

The library evaluated once, at the first `require`. The second `require` returned the cached exports object: same `double` function identity, no second evaluation line. CJS evaluation is a runtime act at the call site, where ESM's graph evaluation is a loading act before the body — including full analysis, which is why ESM can reject some errors before any line runs.

`package.json` decides `.js` files: with `"type": "module"` beside them, the lesson's `.js` demo ran as ESM (`double(3)` printed `6`); with `"type": "commonjs"` the same `import` file failed with `SyntaxError: Cannot use import statement outside a module` (Node's warning text in the measured run also named both fixes). The `.mjs` and `.cjs` extensions override the package setting per file, which is why this course can keep both in one folder.

**Done when** you can say when each system evaluates a dependency, and what `"type"` changes for `.js`.

## Seeing evaluation order
<!-- bite: a0b4ba01-39e7-4292-ac84-45795411c548 -->

![Module evaluation order measured in lesson 15 where the imported file runs before the importing body, a CommonJS require returns the cached exports, and an exported count changes live for its importers](images/js-modules.svg)

## Step 3: interop in both directions
<!-- bite: 23beb471-b352-4f76-bf6d-a774d88b1754 -->

An ES module importing a CJS file receives `module.exports` as the default import. Measured in writing (`import lib from "./lib.cjs"` then printing it): the default was the `lib` object with `double` and `answer`, and `lib.cjs evaluated` printed during loading. Named imports from CJS are inferred by Node's static analysis in many cases; the default is the guaranteed route.

In the other direction, this Node (recorded while writing) also allowed `require("./math-lib.mjs")` from CJS and returned the module namespace with `__esModule: true` among its keys — require-of-ESM support that is recent in Node's history. Treat that direction as version-shaped: code that must run on older Node should not require ESM and expect it to work. The durable rules are the classic ones: ESM imports CJS through the default; CJS reaches ESM only on Node recent enough to support it, which your recorded `node --version` tells you.

**Done when** you can state the guaranteed interop direction and flag the version-shaped one.

## Worked example 1: the circular import dead-zone crash
<!-- bite: fe63abf9-a087-474c-92b8-a29f63e12727 -->

Two modules importing each other, each reading the other's exported `const` at top level during evaluation:

```text
ReferenceError: Cannot access 'a' before initialization
```

Measured in writing with exactly that shape (entry imports `a`, `a` imports `b`, `b` imports `a` and reads `a` at top level): Node exited 1 with a `ReferenceError` naming the uninitialised binding, thrown from the second module's top-level read. [[languages/13-javascript/03-variables-hoisting-and-the-tdz|Lesson 03]]'s dead zone, at graph scale: the entry's dependencies evaluate first, `b` runs while `a`'s body has not, and `a`'s binding is created but locked. Reading it inside a function called later would have worked; reading it at top level during the cycle does not.

**Answer:** cycles are survivable when the cross-reads happen inside functions called after loading finishes. Top-level cross-reads in a cycle are dead-zone reads.

## Worked example 2: __dirname belongs to CJS
<!-- bite: e0cc772c-68d0-4377-a482-a1807f865b9a -->

```js
import path from "node:path";
console.log(typeof __dirname);
console.log(import.meta.url.slice(0, 30));
```

```text
undefined
file:///…/modtest/d
```

Measured in an `.mjs` file: `__dirname` answers `undefined` to `typeof` (it is simply not defined in ESM), while CJS files define `__dirname` and `__filename` per module — the CJS probe printed true for "ends with modtest". The ESM route to the current file is `import.meta.url`, a `file://` URL string; turning it into a path is `node:url`'s `fileURLToPath`, the standard conversion.

**Answer:** module-system globals do not leak across the border. Each system has its own "where am I" answer.

## Worked example 3: one evaluation, whichever system
<!-- bite: 32d2929c-02e4-4123-9217-cd7561296a8d -->

Both systems evaluate each file once per process: ESM by graph loading (the namespace view in Step 1 is the same module), CJS by the require cache (Step 2's identical function). Side effects in a module body — registering, connecting, printing — therefore happen once, at first load, from whichever entry reaches it. Two different entry files in one process, or two import paths that resolve to different files with the same content, are different modules; identity follows the resolved file, not the content.

**Answer:** "it ran twice" in a module usually means two files, or two processes — check which file identity you actually loaded.

## The JavaScript in this lesson
<!-- bite: 3a7eddac-d95c-47e9-9077-95f6cf2b1f52 -->

1. **`import def, { named } from "./file.mjs"`**: This loads and evaluates the dependency graph first, then binds the default and named exports as live views.
2. **`import * as ns from "./file.mjs"`**: This binds the namespace object listing `default` and every named export.
3. **`export const` / `export function` / `export default`**: These publish bindings. Importers see live values for `let` exports; they cannot rebind an imported name.
4. **`require("./file.cjs")` and `module.exports = {...}`**: This is CJS: evaluate on first require at the call site, cache the exports object, return it thereafter.
5. **`"type": "module"` in `package.json`**: This selects ESM for `.js` files in that package; `.mjs` selects it per file regardless, and `.cjs` selects CJS per file.
6. **`import.meta.url`**: This is the ESM module's own URL, the starting point for path work CJS gets from `__dirname`.

## Common pitfalls and traps
<!-- bite: 328af808-5947-4bc4-a210-9f1b9a1cecfc -->

1. **Expecting the importer's first line to run first.** Imports evaluate before the body, wherever they are written. A `console.log` above an `import` still prints after the dependency's side effects.
2. **Copying a live binding's value and expecting updates.** Destructuring an imported `let` at load time freezes your own copy. Read the binding at use time to see the exporter's later changes.
3. **Top-level cross-reads in a cycle.** The measured dead-zone crash. Defer cross-module reads into functions, or break the cycle.
4. **Assuming `.js` means a system.** The nearest `package.json` `"type"` decides; without one, Node's default for this course's era is CJS, and `import` in a `.js` file fails as measured.
5. **Reaching for `__dirname` in ESM.** It does not exist there; use `import.meta.url` with `fileURLToPath`.
6. **Requiring ESM on old Node by habit.** Require-of-ESM is recent; check your recorded version before depending on it.

## Check your understanding
<!-- bite: 99416eb5-8504-43ea-a116-c6ce095dbafa -->

Try each one before you open the answer.

1. <!-- q: mcq id="e9d77649" -->
   An importer prints a line, then has an `import` below it. What prints first?

   - [ ] The importer's own line
   - [x] The imported file's evaluation (its top-level lines)
   - [ ] Whichever file is larger
   - [ ] Nothing until both finish, in alphabetical order

   <details><summary>Answer</summary>

   The imported file evaluates first. ESM loads and evaluates the dependency graph before the importer's body runs, wherever the `import` is written — measured in Step 1's shape.

   </details>

2. <!-- q: mcq id="f1c57ef2" -->
   A CJS file is `require`d twice in one process. Its top-level log prints:

   - [ ] Twice, once per require
   - [x] Once; later requires return the cached exports
   - [ ] Never; require does not evaluate
   - [ ] Twice, but only in strict mode

   <details><summary>Answer</summary>

   Once. The require cache returns the same exports object (`again.double === double`, Step 2).

   </details>

3. <!-- q: exact id="e1bbc97e" answer="1" -->
   An ESM exporter bumps its exported `count` from 0 to 1 after load. An importer reading the binding then sees what value?

   <details><summary>Answer</summary>

   `1`. Imported bindings are live views of the exporter's variables, measured in Step 1.

   </details>

4. <!-- q: gap id="20948ed7" answers="evaluated|loaded" -->
   In ESM, dependencies are ___ before the importing module's body runs.

   <details><summary>Answer</summary>

   Evaluated (loaded and run). That graph-first evaluation is why an import written below code still runs its file first.

   </details>

5. <!-- q: mcq id="78d60811" -->
   What does an ES module receive as the default import from a CJS file?

   - [ ] `undefined`; interop is impossible
   - [x] The `module.exports` object
   - [ ] The CJS file's source text
   - [ ] A namespace with `__esModule` only

   <details><summary>Answer</summary>

   The `module.exports` object, measured in Step 3: the default import printed `double` and `answer` from the CJS library.

   </details>

6. <!-- q: open id="4e217341" -->
   A circular pair crashes with "Cannot access before initialization" at top level, yet the same modules work when the cross-read moves into a function. Why?

   <details><summary>Answer</summary>

   During graph evaluation, the second module runs while the first's body has not, so its `const` binding exists but sits in the dead zone; the top-level read throws. A function called after loading finishes reads the initialised binding, so the cycle survives.

   </details>

## Check your understanding: worked problems
<!-- bite: 72b1b6df-681a-4f6f-bfd5-6bdfb61390ce -->

Work each one before you open the answer.

1. <!-- q: exact id="ab91e508" answer="math-lib.mjs evaluated" -->
   Predict the first printed line when `main.mjs` (Step 1) imports `math-lib.mjs`, which logs on evaluation.

   <details><summary>Answer</summary>

   `math-lib.mjs evaluated` — dependencies evaluate before the importer's body, so its line leads the output.

   </details>

2. <!-- q: mcq id="b4cda48f" -->
   Predict: a `.js` file with `import` runs under a `package.json` holding `"type": "commonjs"`.

   - [ ] Runs as ESM anyway
   - [x] Fails with SyntaxError: cannot use import outside a module
   - [ ] Prints a warning and runs
   - [ ] Runs as ESM because imports are hoisted

   <details><summary>Answer</summary>

   It fails, measured in Step 2 with Node's warning naming the two fixes (set `"type": "module"` or rename to `.mjs`).

   </details>

3. <!-- q: exact id="52f7b1fe" answer="undefined" -->
   Predict: `typeof __dirname` inside an `.mjs` file.

   <details><summary>Answer</summary>

   `"undefined"` (the value `undefined`) — ESM defines no `__dirname`; `import.meta.url` is its route to the file's location.

   </details>

4. <!-- q: open id="e85cdfd1" -->
   Two entries import the same library file, which connects to a database at top level. In one process, how many connections happen, and what would double them?

   <details><summary>Answer</summary>

   One. Each system evaluates a resolved file once per process (ESM graph loading, CJS cache). Two distinct files with the same content, or two processes, would each evaluate separately.

   </details>

## Practice — independent task
<!-- bite: faaab65d-a187-47f8-a6c4-69cd0b63fb88 -->

Build the Step 1 pair plus `counter.mjs`/`counter-main.mjs` in `js-lab/modules/`, run both mains, then write the circular pair from Worked example 1, run it, and read its error before fixing the cross-read into a function.

**Done when** the ESM main prints its four lines in the measured order, the counter shows 0 then 1, and the circular pair first crashes with the dead-zone `ReferenceError` and then runs after your fix.

## Tradeoffs, limits and extensions
<!-- bite: b6da32cb-37b8-4532-bcb5-a9dca5c9e775 -->

ESM's graph-first loading buys analysis, live bindings and predictable order, at the price of cycle fragility at top level. CJS's call-site evaluation buys runtime flexibility — conditional requires, computed paths — at the price of invisible-to-the-loader structure. This course writes ESM and reads both, because the servers and tools it leads to still mix them; the recorded Node version on your machine tells you which interop directions you may rely on today, notably require-of-ESM.

## Before moving on
<!-- bite: 569b0674-3d12-495c-9494-5e05639c7afd -->

**Done when** you can predict import evaluation order, state live-binding and cache semantics, choose `.mjs`/`.cjs`/`"type"` deliberately, and explain a circular dead-zone crash from [[languages/13-javascript/03-variables-hoisting-and-the-tdz|lesson 03]]'s rule.

**Next:** [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]]. Modules decide what runs before your first line; the event loop decides everything after it, and gets the deepest lesson in the course.

## Related
<!-- bite: d5715daf-16f7-487d-a1ed-56a4d628fdf3 -->

- [[languages/13-javascript/14-errors-and-exceptions|Previous: Errors and Exceptions]]
- [[languages/13-javascript/03-variables-hoisting-and-the-tdz|Variables, Hoisting and the TDZ]] — the dead zone behind the circular crash
- [[backend/frameworks/express/01-getting-set-up/001-installing-and-setting-up-express|Installing and Setting Up Express]] — these module rules running a real server project

## About this lesson
<!-- bite: 0904713b-e8fe-4936-939a-792a22c7484f -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: ESM graph evaluation and live bindings, CJS on-demand caching, interop both directions, circular dead zones, and per-system file identity.
- Every output here was run on the authoring machine's recorded Node before printing, including the require-of-ESM probe, which depends on that recorded version. Run `node --version` where you work, record it, and run the same files against that record.
