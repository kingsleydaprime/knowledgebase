---
id: 7e93c3a7-7db3-4c0c-a3ff-3c76f4fffe24
---

# Modules, Types and Declaration Files

**A declaration file states the types of a JavaScript module without implementing it, so the checker can guard every caller while the untyped code runs unchanged underneath.**

## Before you start
<!-- bite: 190a7833-c646-4873-8c36-67b427790171 -->

You need modules from [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]] and imports of typed values from [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]].

After this lesson you will be able to:

- explain what a `.d.ts` file may and may not contain, and how the checker finds it beside its JavaScript
- write a declaration file that types an untyped helper honestly
- state what `import type` and `export type` change at emit time
- say when a declaration file is a lie, and what ambient declarations would cost

## What a declaration file is
<!-- bite: d5688a9e-19fe-4da6-9667-72060e497b12 -->

A `.d.ts` file is a TypeScript file with the implementations removed. It may declare functions, variables, classes and interfaces with their types, and it must not contain executable code, because nothing in it runs. The checker reads it as the module's contract and the emitted program never includes it.

Placed beside an untyped JavaScript module, edited by nobody at run time, it becomes the label for the boundary: callers in TypeScript are checked against the declaration, while the JavaScript underneath keeps running exactly as [[languages/13-javascript/15-modules-esm-and-cjs|the JavaScript course]] left it. The honesty requirement is total: the declaration is a claim about code the checker cannot see.

## Think of it like this
<!-- bite: bbc32eac-f561-43f6-af57-327982dcdf0b -->

Think of the declaration file as the ingredient label glued onto a jar someone else filled. The label states contents and quantities in the standard format, so the kitchen's checker can refuse a recipe calling for a level teaspoon from a jar labelled in litres. If the jar's filler lied, the label is still what the kitchen checked against, and the mismatch surprises everyone at cooking time.

**Where the picture stops working.** A printed label is regulated. A declaration file is typed by whoever writes it, and its only regulator is discipline plus tests at run time. The metaphor stops at enforcement: the checker enforces the label, reality enforces the rest, and [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]'s testing lesson is where the two meet.

## Where we stopped
<!-- bite: e129ac79-2b8c-404a-b30f-cc6fc90e88e0 -->

`menu-card` gains its one untyped helper: `src/legacy.js` exporting a `greet` function, beside it a hand-written `src/legacy.d.ts`. Every TypeScript caller from today is checked against the declaration.

## Terms used in this lesson
<!-- bite: 65979527-718e-4384-afe3-fd3d460f0f9b -->

1. **Declaration file**: A declaration file is a `.d.ts` file containing type declarations and no implementations. It describes a module to the checker and emits nothing.
2. **Ambient declaration**: An ambient declaration is a declaration stated without a body, using `declare`, asserting that the implementation exists somewhere the checker trusts. Declaration files are ambient throughout.
3. **Side-by-side typing**: Side-by-side typing is placing a `.d.ts` beside its `.js` so imports of `./legacy.js` resolve types from `legacy.d.ts`. The JavaScript file needs no change. This is also called external module augmentation's simpler cousin, manual stubbing.
4. `import type`**: `import type` imports only types, and the import is erased entirely at emit. It also signals to bundlers and editors that no runtime module is needed for the import.
5. **Stub package**: A stub package is a published `.d.ts` (or `@types/` package) for a library that ships no types of its own. Community stubs carry the same honesty burden as hand-written ones.

## Step 1: the untyped helper, running as-is
<!-- bite: a1fbe454-8f7f-4487-84c0-272472afc796 -->

Write the legacy helper in plain JavaScript, exactly as the JavaScript course would:

```js
export function greet(name) {
  return "Hello, " + name;
}
export const version = 1;
```

Imported into TypeScript with no declaration anywhere, its exports read as `any`: every call compiles, nothing is checked, and the boundary is invisible. That is the default this lesson repairs.

## Step 2: the declaration file beside it
<!-- bite: e4c70b23-bb9f-4426-8711-fafde3b66fb9 -->

Create `src/legacy.d.ts` stating the contract, nothing else:

```ts
export declare function greet(name: string): string;
export declare const version: number;
```

Two declarations, no bodies, no values. `declare` marks them ambient: implementations exist elsewhere. The checker resolves `./legacy.js` imports to this file and checks callers against it, while tsc emits and runs the JavaScript untouched.

## Step 3: callers checked against the label
<!-- bite: 486601ec-e004-450f-b392-d7f0085cedda -->

Now the caller in `src/menu.ts` is guarded:

```ts
import { greet, version } from "./legacy.js";
const message: string = greet("Ada");
const release: number = version;
```

`greet("Ada")` fits the declared string parameter. The probe run proved the refusal side too: a separate file calling `greet(42)` refused with the argument kind named, even though the JavaScript underneath would happily concatenate a number. And a file marking that bad call with `@ts-expect-error` compiled, proving the refusal was real and the directive consumed it.

**Done when** the correct call compiles, the numeric call refuses, and you can state which file the checker believed.

## Step 4: what erases, import type included
<!-- bite: 75dc7c14-9607-40b0-91f6-75d7ff64ca5e -->

Type-only imports vanish at emit, as [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]]'s probe family showed with interfaces: an `import type { Dish }` leaves no JavaScript line behind, and `export type` re-exports erase the same way. Value imports stay, because the runtime needs them.

The discipline: anything used only as a type should travel as `import type`, so bundlers never chase phantom runtime modules and editors never draw false dependency edges. Mixing a type into a value import is legal and common; the erasure follows usage, and `import type` makes the intent explicit to every tool downstream.

## Step 5: when the label lies
<!-- bite: 68e04803-9407-4329-bf80-85fbc50d66db -->

A declaration file is a claim, and claims can be wrong in both directions. Declare `greet` returning `number` and honest callers get refused for the helper's correct string. Declare the parameter `any` and the boundary protection evaporates while looking typed. Declare a property the JavaScript never sets and every consumer reads a fiction the checker defends.

Ambient global declarations widen the blast radius: a `declare global` block injects its claims into every file. The defence is the same as [[languages/14-typescript/13-the-caveats-collected|lesson 13]]'s boundary rule, applied to labels: write declarations from the implementation's actual behaviour, test them with run-time checks at first adoption ([[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]), and keep `any` out of hand-written stubs.

## Worked example 1: wrong kind at the declared boundary
<!-- bite: 187d3bc1-a500-46aa-af67-eebfde7d6bd4 -->

**What we know.** `legacy.d.ts` declares `greet(name: string): string`. A caller writes `greet(42)`.

One step at a time. The import resolves to the declaration file for its types. The argument `42` is checked against the declared parameter `string`. The kinds disagree. Refuse, naming the argument.

**Answer: refused at the call, by the label, while the JavaScript would have run it.** The probe file `bad.ts` printed that refusal, and `use.ts` with the expected-error directive compiled only because the refusal was real.

## Worked example 2: the label that overpromises
<!-- bite: d223e5e0-e4c1-49a2-bcb1-3ce795eb5b17 -->

**What we know.** A declaration claims a helper returns `string`, but the JavaScript returns `undefined` for empty input.

One step at a time. Callers compile against `string` and use string operations freely. The returned `undefined` flows into `.length` at run time and breaks there, exactly where a typed program promised it could not.

**Answer: compiled clean, broke at run time. The declaration was the bug, and the checker faithfully defended it.** This is [[languages/14-typescript/13-the-caveats-collected|lesson 13]]'s erasure caveat wearing a declaration file, and the fix is a truthful label plus a boundary test.

## Worked example 3: type imports leaving no trace
<!-- bite: e324295d-ad22-4da4-a136-bab9eb5336ba -->

**What we know.** `src/menu.ts` imports `Dish` with `import type` and `greet` as a value, then compiles.

One step at a time. The value import of `greet` must survive into JavaScript, because the runtime calls the function. The type import of `Dish` is used only in annotations. Emit erases it whole, as the [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]] probe family showed interfaces vanishing.

**Answer: one import survives, the other leaves no line. Usage decides; `import type` states the case in advance.**

## Seeing the picture
<!-- bite: ff456299-8cdb-43c7-b57f-8824b83fe577 -->

Look at the middle box. Everything the checker believes about the helper lives there, and nowhere else.

![Typing an untyped JavaScript module: the JavaScript exports an untyped greet, a neighbouring declaration file states greet takes and returns a string, and the TypeScript caller is checked against that statement.](images/ts-declaration-files.svg)

## The TypeScript in this lesson
<!-- bite: 686946d0-cf37-4530-8089-26f7db28c228 -->

1. `export declare function greet(name: string): string;` — the contract, no body, ambient by declaration.
2. `import { greet } from "./legacy.js"` — the checker resolves types from the sibling `.d.ts`.
3. `greet(42)` against the declaration — refused at the argument, though the JavaScript would run it.
4. `import type { Dish }` — erased whole at emit; the runtime never sees it.
5. `declare global { ... }` — ambient claims injected everywhere: widest blast radius, rarest need.
6. `@types/node` from [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]] — the published-stub pattern this lesson writes by hand.

## Common pitfalls and traps
<!-- bite: e9c8d514-ae6e-432a-a2b4-062621c6a980 -->

1. **Writing bodies in declaration files.** A `.d.ts` that executes code is a category error the checker refuses or misreads. Contracts only; implementations live in the `.js`.
2. **Typing stubs from hope instead of behaviour.** A declaration is defended by the checker at every call site. Wrong labels manufacture wrong proofs.
3. **Leaving `any` in hand-written stubs.** It silently returns the boundary to untyped status while looking maintained. unknown plus narrowing, or the honest narrow type.
4. **Expecting declaration files to ship or run.** They emit nothing and travel only to checkers and editors. Run-time consumers never see them.
5. **Sprinkling `declare global` for convenience.** Ambient globals poison every file's scope with unverified claims. Module-local declarations are the default.
6. **Forgetting the sibling rule.** The `.d.ts` must sit where resolution finds it for the import path used. A declaration in the wrong folder types nothing and warns nobody.

## Check your understanding
<!-- bite: fe4c1996-b803-472d-b0ae-f296d9109c14 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f62d218" -->
   What may a `.d.ts` declaration file contain?

   - [x] Type declarations with no implementations: the module's contract
   - [ ] Executable function bodies that run at import time
   - [ ] Only comments, since declarations live in the .js
   - [ ] A copy of the compiled JavaScript output

   <details><summary>Answer</summary>

   Declaration files state contracts: signatures, fields, types. Bodies would have nowhere to run, and the checker refuses the category.

   </details>

2. <!-- q: exact id="7303c80e" answer="refused" -->
   `legacy.d.ts` declares greet taking a string. `greet(42)` in a caller: compiles or refused?

   <details><summary>Answer</summary>

   The argument kind disagrees with the declared parameter, so the call refuses, as the probe printed. The JavaScript alone would have run it.

   </details>

3. <!-- q: gap id="1a57b6a0" answers="type" -->
   A type-only import written `import ___` is erased entirely at emit.

   <details><summary>Answer</summary>

   Type: `import type` marks the import as type-only, and the emitted JavaScript contains no trace of it.

   </details>

4. <!-- q: open id="aceacd91" -->
   Your declaration says a helper returns string, but it returns undefined for empty input. What breaks, and where?

   <details><summary>Answer</summary>

   Model answer: Callers compile against string and use it freely; the undefined breaks at run time wherever they use it. The checker defended the label, so the bug is in the declaration, and the fix is a truthful label plus a boundary test.

   </details>

5. <!-- q: mcq id="cdde024d" -->
   Which statement about side-by-side declaration files is correct?

   - [x] The .d.ts sits beside the .js and types its importers; the JavaScript runs unchanged
   - [ ] The .d.ts replaces the .js at run time
   - [ ] The .js must import the .d.ts to activate it
   - [ ] tsc merges them into one emitted file

   <details><summary>Answer</summary>

   Resolution finds the declaration for checking; emit touches only the JavaScript. Nothing at run time changes.

   </details>

6. <!-- q: exact id="a83e56d3" answer="0" -->
   A declaration file contains one function signature and one const. How many implementations may it contain?

   <details><summary>Answer</summary>

   Zero: declaration files carry contracts only. `declare` marks what exists elsewhere.

   </details>

## Check your understanding: worked problems
<!-- bite: 3c231735-b964-43a8-81f5-b6bba1dcb89d -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="37c3ab9d" answer="0" -->
   Placing `legacy.d.ts` beside `legacy.js`: how many lines of the JavaScript change?

   <details><summary>Answer</summary>

   Side-by-side typing changes no JavaScript. The resolution path does all the work.

   </details>

2. <!-- q: mcq id="ab070436" -->
   `import type { Dish }` in a file that only annotates with Dish. At emit:

   - [x] Erased entirely; no JavaScript line remains
   - [ ] Kept as a comment
   - [ ] Becomes a runtime require of the types module
   - [ ] Kept, and fails in the browser

   <details><summary>Answer</summary>

   Type-only imports erase whole. The runtime never needed the module, and emit proves it.

   </details>

3. <!-- q: gap id="6dcb8e1d" answers="every" -->
   An ambient `declare global` block injects its claims into ___ file in scope.

   <details><summary>Answer</summary>

   Every: ambient globals widen the blast radius of a possibly wrong label to the whole program.

   </details>

4. <!-- q: exact id="c6bc4eb0" answer="1" -->
   `greet("Ada")` against `greet(name: string): string`: how many arguments does the checker verify?

   <details><summary>Answer</summary>

   One parameter, one argument, one kind check: string against string, accepted.

   </details>

## Practice — independent task
<!-- bite: 575350e5-ddb7-49fa-8179-c280f742bb5b -->

Type your own untyped helper, honestly:

1. Write `src/legacy.js` and `src/legacy.d.ts` from Steps 1 and 2, then call `greet` correctly from `src/menu.ts` and compile clean.
2. Call `greet(42)` in a scratch file, record the refusal, then mark it `@ts-expect-error` and watch the expectation itself compile — proof the refusal was real.
3. Make the declaration lie once (return type `number`), compile the honest caller, and record the false refusal. Restore the truth and write down what evidence the true label rests on.

**Done when** the correct caller compiles against your declaration, the wrong-kind call refuses and its `@ts-expect-error` is consumed, and your notes name the evidence for the label's return type.

## Tradeoffs, limits and extensions
<!-- bite: b06791f0-672f-47b4-a4fd-893ec5d6e189 -->

Declaration files trade a maintained claim for checked callers: the JavaScript stays untouched and legacy, and every TypeScript consumer gains arguments-checked safety. The cost is a second source of truth that rots exactly when the implementation drifts, defended by nothing but discipline and tests.

The alternative, rewriting the helper in TypeScript, is often right eventually. The declaration file is the priced bridge: adopt it to guard callers today, and let behaviour tests (next lesson) keep the label honest until the rewrite is worth its scope.

## Your project so far
<!-- bite: 723d8043-f5e4-45c5-8017-2e179e545b9c -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts              ← typed caller of greet and version
│   ├── legacy.js            ← untyped helper, unchanged
│   └── legacy.d.ts          ← its declared contract
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 77b34f73-c7f4-4c9a-80bb-88909cfae6a3 -->

**Done when** you can type an untyped module side-by-side, prove a wrong-kind call refuses and a right-kind call compiles, and state what evidence each declaration rests on.

**Next:** [[languages/14-typescript/15-tooling-emit-and-testing|15 — Tooling, Emit and Testing]]. It turns on the strictness flags priced in [[languages/14-typescript/13-the-caveats-collected|lesson 13]], reads emitted JavaScript, and tests the typed project with the checker's help nearby.

## Related
<!-- bite: 2b25acc9-71ff-4445-90a1-d8518a4c9962 -->

- - [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]] — the runtime imports this lesson labels.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — erasure and asserted labels, the risks a declaration file inherits.
- - [[languages/14-typescript/01-installing-and-setting-up-typescript|01 — Installing and Setting Up TypeScript]] — `@types/node`, a published declaration package.

## About this lesson
<!-- bite: 8d90d42c-638f-4ef6-b7ec-da1aa776f5e0 -->

- **Level:** Intermediate. **Covers:** declaration files beside untyped JavaScript, ambient claims and their honesty burden, import type erasure, and stub packages as the published form.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: /tmp/opencode/tsprobe/decl/use.ts compiled clean with the @ts-expect-error consuming the real refusal, decl/bad.ts refused greet(42) with TS2345, emit probe family showed type imports leaving no JavaScript). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on declaration files, ambient declarations and module resolution.*
