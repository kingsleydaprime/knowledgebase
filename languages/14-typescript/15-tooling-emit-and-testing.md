---
id: 65443604-e2e4-4194-9876-6a9294bbc182
---

# Tooling, Emit and Testing

**The toolchain is one compiler doing three jobs: checking with `tsc --noEmit`, emitting erased JavaScript, and leaving run-time testing to Node's own test runner on the output.**

## Before you start
<!-- bite: 88226efa-27c5-4cf9-a11e-02ded9d94d79 -->

You need [[languages/14-typescript/14-modules-types-and-declaration-files|14 — Modules, Types and Declaration Files]], the caveats in [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]], and promises from [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]] for testing asynchronous code.

After this lesson you will be able to:

- run `tsc` in check-only and emit modes, and say what each writes
- turn on `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`, predicting the new refusals
- read emitted JavaScript and name what vanished, what was erased, and what a numeric enum became
- compile the project and run its `node:test` suite on the emitted output, with types guarding the tests

## What the tooling is
<!-- bite: e418f271-3613-43ee-8933-411365d81214 -->

TypeScript's toolchain is deliberately small: one compiler, one configuration file, and whatever JavaScript runtime you already trust. `tsc --noEmit` checks and writes nothing, which is the CI gate. Plain `tsc` checks and emits JavaScript into `outDir`, annotations erased. Tests are written in TypeScript, compiled like everything else, and run on the emitted JavaScript by Node's built-in runner, so the checker guards the tests too.

The strictness flags are the other half of tooling: options in `tsconfig.json` that move promises from convention to refusal. Two beyond `strict` earn their keep immediately, both run through the compiler for this lesson: `noUncheckedIndexedAccess`, which admits indexed reads may be absent, and `exactOptionalPropertyTypes`, which refuses explicit `undefined` for optional properties.

## Think of it like this
<!-- bite: f6508fd0-6abf-424a-b734-9b016238f071 -->

Think of the toolchain as one workshop machine with two feed settings. The check-only setting runs the blade over the blueprint and stops: every mismatch is marked, nothing is cut. The emit setting cuts the same blueprint into plain timber, annotations planed off. The offcuts, the emitted files, go to a different bench entirely, Node's test runner, which works timber only and never sees the blueprint.

**Where the picture stops working.** A workshop stops when the blade stops. The checker can be run by editors continuously, in CI on every push, and by hand, and the three may disagree purely by version. The metaphor stops at the machine being one: in practice the editor's planner, the local tsc, and CI's tsc are three machines that must be pinned to the same version to agree.

## Where we stopped
<!-- bite: 4565c740-785c-48d7-8dde-4f301ae04020 -->

`menu-card` compiles and emits. Today `tests/prices.test.ts` appears beside the sources, both flagged strictness options switch on in `tsconfig.json`, the compile surface changes in the predicted places, and the suite runs on emitted JavaScript.

## Terms used in this lesson
<!-- bite: d757e8ac-4570-4c20-b21b-59c4a29d7d45 -->

1. **Check-only mode**: Check-only mode is `tsc --noEmit`: full type checking, no files written. It is the CI gate and the editor's conscience.
2. **Emit**: Emit is tsc writing JavaScript to `outDir` with types erased. Enums and parameter properties leave runtime traces; interfaces, aliases and annotations leave none.
3. **`noUncheckedIndexedAccess`**: `noUncheckedIndexedAccess` adds `undefined` to every indexed read, so `arr[0]` is `number | undefined` and Record reads stop promising absent keys exist.
4. **`exactOptionalPropertyTypes`**: `exactOptionalPropertyTypes` makes optional mean omittable only: assigning explicit `undefined` to `note?: string` refuses unless the type writes `string | undefined`.
5. **`skipLibCheck`**: `skipLibCheck` skips re-checking declaration files inside dependencies. It buys compile speed by trusting published declarations, [[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]]'s labels included.
6. **`node:test`**: `node:test` is Node's built-in test runner. Compiled test files run under `node --test` on the emitted JavaScript, types in the tests checked like any source.

## Step 1: check-only is the gate, emit is the build
<!-- bite: 211a7183-8851-4de0-b186-0fa0b5af8876 -->

Two commands, two jobs, both from [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]]'s setup:

```bash
npx tsc --noEmit
npx tsc
```

The first checks the whole project against `tsconfig.json` and writes nothing; a clean exit is the sentence CI needs. The second checks and emits `dist/`. Run them in CI as separate steps, and the failing check stops the build before any JavaScript is copied anywhere. The probe family for this lesson used `--noEmit` for every verdict, which is this habit already in action.

## Step 2: read what emit actually did
<!-- bite: b1cc9d31-4351-4e97-a630-76b478495dab -->

[[languages/14-typescript/01-installing-and-setting-up-typescript|Lesson 01]]'s emit probe produced, from one file with an interface, a type alias, an annotated variable and a numeric enum, exactly this shape of output: the interface and alias gone entirely, the variable plain, and the enum as a real object with forward and reverse mappings. The picture beside this lesson draws those three outcomes.

Read your own `dist/menu.js` the same way. Every annotation you wrote is absent, which is correct. Every enum is present as an object, which is the one type-level construct with runtime weight. Parameter properties became plain fields. Nothing in the output knows a type ever existed.

## Step 3: turn on noUncheckedIndexedAccess
<!-- bite: 452bf28f-68e1-470b-98d9-291a11ce5019 -->

Add the flag inside `compilerOptions` and recompile. The predicted change, probed before this lesson was written: indexed reads gain `undefined`, so `prices[0]` is `number | undefined` and assigning it to a plain `number` refuses. Record reads change the same way, closing [[languages/14-typescript/11-utility-types-and-mapped-types|lesson 11]]'s Record caveat.

The fixes are narrowing ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]), not assertions: guard the length, test the value, or default deliberately with `??` where undefined is truly impossible. Most codebases find a handful of real latent bugs in the first flagged compile. That count is the flag's advertisement.

## Step 4: turn on exactOptionalPropertyTypes
<!-- bite: 1cd36dde-27f4-4f7b-abce-d86f7f5513c0 -->

The second flag separates omission from explicit undefined. The probes ran both ways: `{ a: undefined }` assigned to `{ a?: string }` compiled by default and refused with the flag on, the error naming the flag itself.

Optional then means exactly omittable. Code that spreads a maybe-value into an object literal, a common shape, starts refusing until the property type writes `string | undefined` or the spread is conditioned. Turn it on per project deliberately, fix the fallout in one sitting, and the distinction stays enforced forever after.

![Three compiler switches: strict turns on null and undefined checks, noUncheckedIndexedAccess adds undefined to every indexed read, and exactOptionalPropertyTypes refuses an explicit undefined for an optional property.](images/ts-strict-flags.svg)

## Step 5: tests in TypeScript, run on JavaScript
<!-- bite: 6fce9d9e-14f4-4422-b4a0-f5ac689675cd -->

Write the test beside the sources, importing Node's built-ins, which `@types/node` from [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]] types:

```ts
import { test } from "node:test";
import assert from "node:assert/strict";
import { withVat } from "../src/prices.js";

test("adds vat", () => {
  assert.equal(withVat(1000), 1075);
});
```

Compile the project, then run the emitted test file: `node --test dist/tests/prices.test.js`. This exact shape was run while writing this lesson with tsc 5.9.3: the project compiled, the runner reported one passing test. The `.js` extension in the import is the compiled output's name, written in the source so both the checker and Node resolve it. Async code under test follows [[languages/13-javascript/17-promises-and-async-await|the JavaScript course's promise discipline]]; the runner awaits returned promises.

## Step 6: versions, editors, and the one-command rule
<!-- bite: 51df2ae0-264c-40ae-a7eb-df6392e49de5 -->

Pin the compiler three ways and they agree: the lockfile pins `typescript` locally, `npx tsc --version` prints it, and CI installs from the lockfile before checking. The editor's bundled TypeScript is a fourth version that may drift; point the editor at the project's (`TypeScript: Select TypeScript Version` in VS Code) or accept it as a fast preview whose squiggles `npx tsc` overrules.

Alternative runners and transpilers (Vitest, `tsx`, ts-node) each trade the emit step for speed or watch modes. They are named here as check-and-record options, deliberately not run for this lesson: whichever replaces `tsc` emit must still run the flagged `tsc --noEmit` gate, or the promises this subject built stop being enforced.

## Worked example 1: one read, two flag settings
<!-- bite: a3057481-a622-4e4c-b70b-a809335f8c46 -->

**What we know.** `arr[0]` on a `number[]` is assigned to a plain `number` variable.

One setting at a time. Default strict: the read types as `number`, the assignment compiles. The probes confirmed this exact pair. With `noUncheckedIndexedAccess`: the read types as `number | undefined`, the assignment refuses naming that union. Both probed.

**Answer: compiles by default, refused flagged. The flag did not change the read; it changed what the read is allowed to promise.**

## Worked example 2: omission against explicit undefined
<!-- bite: d71f42d8-a482-4c61-8b95-91c7b4bf1a44 -->

**What we know.** `{ a: undefined }` and `{}` are both offered where `{ a?: string }` is expected.

One value at a time under the flag. `{}` omits the property entirely: accepted. `{ a: undefined }` writes the property with an undefined value: refused, the error naming `exactOptionalPropertyTypes` itself, as probed. Without the flag, both accepted, as probed.

**Answer: with the flag, omittable and undefined-valued are different promises, and only omission fits an optional property.**

## Worked example 3: the test run, end to end
<!-- bite: ad614b01-df51-4746-9860-48994ab2bab4 -->

**What we know.** The probe project: `prices.ts` exporting `withVat`, `prices.test.ts` with one `node:test` case asserting `withVat(1000)` equals `1075`, compiled by tsc 5.9.3 with types for Node.

One step at a time. `tsc` compiles sources and tests together, emitting `dist/src/prices.js` and `dist/tests/prices.test.js`. The test import `../src/prices.js` resolves in the emitted tree exactly as written. `node --test` runs the emitted test file.

**Answer: 1 test, 1 pass, reported by the runner on JavaScript the checker had already approved.**

## Seeing the picture
<!-- bite: 94276f02-3107-43dc-aa7b-2664b380f2eb -->

Look at the three outcomes in step 2's order. Vanished, erased, survived: that trichotomy is emit, and the enum is its only survivor.

![What tsc emits from one TypeScript file: an interface and a type alias vanish, a variable annotation is erased leaving plain JavaScript, and a numeric enum survives as a real runtime object.](images/ts-emit.svg)

## The TypeScript in this lesson
<!-- bite: d01ce464-cf12-46d0-9cc9-f02d1f518259 -->

1. `npx tsc --noEmit` — the check-only gate: full checking, nothing written, CI's first step.
2. `npx tsc` — check plus emit into `dist`, annotations planed off, enums surviving as objects.
3. `"noUncheckedIndexedAccess": true` — indexed reads gain `undefined`; Record reads stop overpromising.
4. `"exactOptionalPropertyTypes": true` — optional means omittable; explicit undefined refuses.
5. `import { test } from "node:test"` — tests written in TypeScript, type-checked like sources.
6. `node --test dist/tests/prices.test.js` — the runner works the emitted timber, never the blueprint.

## Common pitfalls and traps
<!-- bite: 656bae39-5e98-486b-8b98-32baa440664b -->

1. **Checking in the editor only.** Editor squiggles use the editor's compiler version. The gate is `npx tsc --noEmit` inside the project, in CI, from the lockfile.
2. **Emitting and testing stale output.** Edit a source, forget to compile, run old JavaScript, chase a ghost. Compile and test in one command chain.
3. **Turning flags on one file at a time by assertion.** Where the flagged read refuses, narrow; reaching for `!` spends the promise the flag bought.
4. **Expecting exactOptionalPropertyTypes errors to be rare.** Spread-copying maybe-values is common and each site must choose omission, `string | undefined`, or a guard. Budget the sitting.
5. **Replacing the emit step and losing the gate.** Faster transpilers that skip checking are fine only while `tsc --noEmit` still runs somewhere on every change.
6. **Committing dist.** Regenerated output belongs in `.gitignore`. The lockfile, sources and tsconfig are the project; dist is its shadow.

## Check your understanding
<!-- bite: b02d557d-38b6-4443-9b14-f3a117b84a4c -->

Try each one before you open the answer.

1. <!-- q: mcq id="be6d9cc1" -->
   What does `tsc --noEmit` do?

   - [x] Checks everything against tsconfig and writes nothing
   - [ ] Emits JavaScript without checking
   - [ ] Runs the tests on the emitted output
   - [ ] Downloads the compiler version the lockfile names

   <details><summary>Answer</summary>

   Check-only mode is the full checker with no writing. It is the CI gate every later command assumes has passed.

   </details>

2. <!-- q: exact id="a3953daa" answer="undefined" -->
   With `noUncheckedIndexedAccess` on, `arr[0]` on a number array has an added union member. Which?

   <details><summary>Answer</summary>

   The flag admits the slot may not exist, adding undefined to every indexed read. Plain-number assignment then refuses.

   </details>

3. <!-- q: gap id="ca5ec6d2" answers="refused" -->
   With `exactOptionalPropertyTypes` on, `{}` fits `{ a?: string }` but `{ a: undefined }` is ___.

   <details><summary>Answer</summary>

   Refused: optional means omittable only, and the error names the flag. Writing string | undefined restores the explicit-undefined case.

   </details>

4. <!-- q: open id="d3b6f7b0" -->
   Your editor shows a clean file but `npx tsc --noEmit` in the project refuses a line. Explain and state the fix.

   <details><summary>Answer</summary>

   Model answer: The editor's bundled TypeScript is a different version from the project's pinned compiler. Trust the project's tsc, and point the editor at the workspace version so the preview stops disagreeing.

   </details>

5. <!-- q: mcq id="b7d29650" -->
   Where do `node:test` tests run?

   - [x] On the emitted JavaScript, after tsc compiles the TypeScript tests
   - [ ] Directly on the .ts sources, types and all
   - [ ] Inside the checker's process during --noEmit
   - [ ] In the browser via the emitted types

   <details><summary>Answer</summary>

   Tests are compiled like sources and executed as JavaScript by Node's runner. The checker guards them at compile time; the runner never sees types.

   </details>

6. <!-- q: exact id="14105c80" answer="1" -->
   An interface, a type alias, an annotation and a numeric enum enter emit. How many leave a runtime trace?

   <details><summary>Answer</summary>

   Only the numeric enum survives as a runtime object. The other three vanish or erase.

   </details>

## Check your understanding: worked problems
<!-- bite: 36265fa9-22f6-4fa3-bada-74fa630c7367 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: mcq id="6e0cefe8" -->
   `prices[0]` assigned to `number`, flag off, probed verdict:

   - [x] Compiles: the read types as plain number
   - [ ] Refused: possibly undefined
   - [ ] Compiles only in check-only mode
   - [ ] Refused until the array is readonly

   <details><summary>Answer</summary>

   Plain strict mode types the bracket read as the element type. The flag is what adds undefined, lesson by lesson.

   </details>

2. <!-- q: gap id="66b3006e" answers="undefined" -->
   A flagged optional property accepts omission; explicit `undefined` requires the type to write the union with ___.

   <details><summary>Answer</summary>

   Undefined: `string | undefined` states the value may be written as undefined, distinct from merely omittable.

   </details>

3. <!-- q: exact id="a8d2b277" answer="0" -->
   The probe test project: tests run 1, passed 1. How many failed?

   <details><summary>Answer</summary>

   The runner reported 1 test and 1 pass, so 1 minus 1 leaves 0 failures.

   </details>

4. <!-- q: exact id="1201a68b" answer="node_modules" -->
   `skipLibCheck: true` skips re-checking files in which folder?

   <details><summary>Answer</summary>

   Dependency declaration files under node_modules are skipped, trusting their producers. Own sources are always checked.

   </details>

## Practice — independent task
<!-- bite: 7868928b-36e6-4984-afea-1c9678587a1d -->

Switch the project over, and record the surface change:

1. Add both flags to `menu-card`'s tsconfig, run `npx tsc --noEmit`, and triage every new refusal into narrow, widen-honestly, or omit-conditioning. Record the count per flag.
2. Read `dist/menu.js` and mark one vanished type, one erased annotation, and the enum object if present.
3. Write the `node:test` file from Step 5 against your `withVat`, compile, and run `node --test` on the emitted test. Record the runner's counts.

**Done when** both flags are on with their refusal counts recorded from your own compiler, the emitted file's three outcomes are marked, and your test suite passes on emitted JavaScript.

## Tradeoffs, limits and extensions
<!-- bite: 7cc0d05f-577f-4308-b0cb-3ad3fa4aa752 -->

The flagged strictness options trade instruction-message volume for promises: each newly refused read is a latent absent-value bug either fixed or consciously widened. Projects turn them on in one sitting per flag, never file by file, so the surface change is reviewed whole.

Check-only plus emit is the toolchain's own trade: two runs of one checker, or one run that both checks and writes with CI depending on ordering. Either way the rule survives: no emitted JavaScript is trusted until the exact compiler version in the lockfile has checked its sources with the project's flags.

## Your project so far
<!-- bite: ce907fa2-c592-45e5-b7b7-87ef16431ab3 -->

```text
menu-card/
├── package.json             ← typescript and @types/node pinned
├── tsconfig.json            ← strict plus both flagged options on
├── src/
│   ├── menu.ts
│   ├── orders.ts
│   ├── prices.ts
│   ├── legacy.js
│   └── legacy.d.ts
├── tests/
│   └── prices.test.ts       ← node:test suite, type-checked
└── dist/                    ← emitted JavaScript, runner's input
```

## Before moving on
<!-- bite: 7ba4a926-8c79-4221-a290-d16117068cba -->

**Done when** both flags are on and their refusals triaged, you can read emit's three outcomes in your own dist, and your test suite passes under `node --test` on compiled output.

**Next:** [[languages/14-typescript/16-practice-exercises|16 — Practice Exercises]]. It removes the scaffolding: prediction, repair and design exercises across the whole subject, with solutions in the lesson after.

## Related
<!-- bite: 3fd0bc9f-cd5c-49bc-aa30-298d4c71df64 -->

- - [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]] — async code your tests will await.
- - [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]] — the runtime driving the emitted test files.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — the flag-gated entries this lesson switches on.

## About this lesson
<!-- bite: e2f268c3-66da-459d-9881-c0e0dc935398 -->

- **Level:** Intermediate. **Covers:** check-only against emit runs, reading emitted JavaScript, noUncheckedIndexedAccess and exactOptionalPropertyTypes with their refusals, compiling and running node:test suites, and version discipline across editor, local and CI compilers.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases2/noUnchecked_flag.ts and cases2/exact_optional_flag.ts refused with the flags on while their default twins compiled, /tmp/opencode/tsprobe/emit/a.ts showed interface-erased and enum-surviving output, /tmp/opencode/tsprobe/testproj compiled with tsc 5.9.3 and node --test reported 1 pass). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on tsconfig, compiler options and emit, and the Node.js test runner documentation; Vitest and tsx are named as check-and-record alternatives, not run.*
