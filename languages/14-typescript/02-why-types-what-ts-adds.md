---
id: e1fea62f-a703-463b-a4e8-ca717e9958fd
---

# Why Types: What TypeScript Adds

**TypeScript adds a pre-run checker over JavaScript values: it proves assignments, arguments and returns match their promised shapes, and it adds nothing at run time.**

## Before you start
<!-- bite: 6c0b45fc-df21-424d-bee0-5c66bbf7d7e6 -->

You need the setup from [[languages/14-typescript/01-installing-and-setting-up-typescript|01 — Installing and Setting Up TypeScript]] and JavaScript values from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] and equality from [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]].

After this lesson you will be able to:

- say what the checker proves before a program runs, in one sentence
- name the three bug classes it closes: wrong-kind values, missing properties, and impossible claims about a value
- name what it does not check: reality at the boundary, and values that arrive already mislabelled
- contrast the checker with Python hints, where the interpreter ignores annotations entirely

## What the checker adds
<!-- bite: 637b86f2-3b86-41fc-8287-889a0bb97698 -->

JavaScript's dynamic checking is honest but late: `price * 1.075` accepts a string, a missing property reads as `undefined`, and the program carries on until something downstream breaks in a confusing place. TypeScript moves those discoveries to compile time by asking every value to carry a promised shape and refusing the program when a use contradicts the promise.

The promise is the important word. The checker proves statements about labels: this `price` is declared `number`, every assignment to it was a number, every argument passed was a number. It does not prove the world agrees: a JSON body saying `"1500"` is a string whatever the label says, which is why [[languages/14-typescript/13-the-caveats-collected|lesson 13]] and [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] keep returning to boundaries.

## Think of it like this
<!-- bite: ec3ca431-33c1-4f10-8c27-1027708497db -->

Think of a bridge inspection before traffic flows. Inspectors walk the cables and joints the blueprints describe and refuse the opening when a girder is a different size than drawn. Trucks still need drivers who stay on the road; the inspection never claimed to steer them. The checker inspects the drawing, your annotations and inference together, and refuses to open.

**Where the picture stops working.** An inspection happens once, on the finished bridge. The checker runs on every compile, on the labels in the files, and the files keep changing under it. And where the blueprint says a span arrives from outside, the checker can only check that your label for it is used consistently, never that the arriving span matches the label.

## Where we stopped
<!-- bite: b01913ad-3668-4f17-be32-188aa939a521 -->

`menu-card` compiles one clean file. Today `src/menu.ts` gains the dishes and the first price function, written the dynamic way first, then annotated, so the checker visibly refuses the calls the dynamic version accepted by accident.

## Terms used in this lesson
<!-- bite: ad0678f7-0a68-4adb-b8f1-384c9eb54bb5 -->

1. **Promise**: A promise is what an annotation or an inferred type states about a value: the kinds it may be and the properties it carries. The checker enforces promises against each other at compile time.
2. **Soundness gap**: A soundness gap is any place where a value can reach a use without the checker having verified its promise, such as data parsed from JSON and cast, or a value typed `any`. [[languages/14-typescript/13-the-caveats-collected|Lesson 13]] collects the gaps.
3. **Boundary**: A boundary is any place data enters from outside the checked program: a network response, a file, a form, an environment variable. Labels at a boundary are claims, and claims need runtime checks.
4. **Gradual typing**: Gradual typing is adopting annotations module by module in a dynamic language, leaving the rest unchecked. Python hints are gradual typing with no compiler refusal; TypeScript's `strict` mode is the refusal turned up.
5. **Refactoring safety**: Refactoring safety is the checker's second gift: rename a property or change a type, recompile, and every call site that disagreed gets an error naming its file. The rename either compiles everywhere or visibly does not.

## Step 1: the dynamic version, and what slips through
<!-- bite: 8a95bf4c-eab2-4970-a5df-99a38d5e418e -->

Write `src/menu.ts` the JavaScript way first, as [[languages/13-javascript/09-functions-scope-and-closures|the JavaScript course]] would. It runs. Watch what it accepts:

```ts
function withVat(price) {
  return price * 1.075;
}
const total = withVat("1500");
```

`"1500" * 1.075` cooperates and yields a number, so the mistake is laundered into looking correct. `withVat(undefined)` yields `NaN` and carries on. `withVat({})` likewise. Nothing refuses; the dynamic checker waits until a later line does arithmetic on a surprise.

## Step 2: annotate the boundary, and watch refusals appear
<!-- bite: b85141e9-5688-4bf8-9008-5141df40291a -->

Add the two annotations the function always intended:

```ts
function withVat(price: number): number {
  return price * 1.075;
}
```

Now `withVat("1500")`, `withVat(undefined)` and `withVat({})` are each refused at the call, with the argument kind named in the error. The program did not change its behaviour for honest calls. It gained a desk that refuses dishonest ones, before any of them run.

## Step 3: the three classes of bug this closes
<!-- bite: 296e5f81-93eb-49a7-8a77-e5bbdf9e0fce -->

Work through what annotation actually bought, because the classes matter more than the syntax. First, wrong-kind values: a string where a number was promised, caught at the call. Second, missing properties: reading `dish.prce` is refused because the shape has no such property, instead of silently yielding `undefined` under [[languages/13-javascript/04-operators-coercion-and-equality|coercion rules]].

Third, impossible claims: code that assumes a value is a string while its declared type says it may be `null` is refused until a check narrows it. That third class is most of [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]], and it is where the checker earns more than any linter.

## Step 4: what it does not add
<!-- bite: 9176efd2-a131-48b2-879a-e0384d7e5d4d -->

Be exact about the limits, because overstating them is how teams get hurt. The checker adds no run-time validation: `JSON.parse` returns `any`, and assigning that to an annotated variable checks the label, not the body. It adds no facts about the world: a `number` can still be negative, fractional or absurd for a price.

And it adds no protection inside the escape hatches. A value typed `any` matches every promise and proves nothing, the same silencing Python gets from `Any` in [[languages/06-python/08-typing-and-type-hints|its typing lesson]], except TypeScript will also let `any` flow silently into annotated variables. [[languages/14-typescript/06-unions-literals-and-null|Lesson 06]] prices `any` against `unknown` with code that errors.

## Worked example 1: one call, three verdicts
<!-- bite: 5735fe47-e80a-4bae-98b4-816d1b2868b1 -->

**What we know.** `withVat(price: number): number` as annotated in Step 2.

Trace each call one line at a time. `withVat(1500)`: argument number, promise number, accept. `withVat("1500")`: argument string, promise number, refuse. `withVat(undefined)`: argument undefined, refuse under strict null checks.

**Answer: one accepts, two refuse, all before anything runs.** The dynamic version accepted all three and produced a number, a number, and `NaN`. The annotation changed nothing for honest callers and everything for dishonest ones.

## Worked example 2: the missing property that stops being silent
<!-- bite: 56b45f2d-adc8-4221-bedc-8b7530223152 -->

**What we know.** A dish is typed as `{ name: string; price: number }`.

One line at a time. Reading `dish.name` matches a declared property, accept. Reading `dish.price` likewise. Reading `dish.prce` names a property the shape does not declare, refuse, with a suggestion if a near match exists.

**Answer: the typo is caught at the read.** In plain JavaScript the same typo reads `undefined`, and the program discovers it wherever that `undefined` later breaks, usually in a different file from the typo.

## Worked example 3: a green check that proves less than it looks
<!-- bite: 8433d844-4e32-4604-91da-e32293ec7c81 -->

**What we know.** `const body = JSON.parse(text) as { price: number };` followed by `body.price * 1.075`.

One line at a time. `JSON.parse` returns `any`. The assertion relabels it as the dish shape without inspecting the body. The arithmetic checks against the label and compiles. If the body actually held `"price": "1500"`, the multiplication still cooperates into a number, and if it held `"price": null`, the result is silently `0` or `NaN` depending on the path.

**Answer: compiled clean, proved nothing about the body.** The assertion is a claim the programmer made, not a check the compiler performed. [[languages/14-typescript/06-unions-literals-and-null|Lesson 06]] replaces this pattern with `unknown` plus narrowing.

## Seeing the picture
<!-- bite: 4adaa1f9-4ae0-41a6-8d53-bd49b86d9013 -->

Look at the one JavaScript helper at the edge of the project. Everything else carries labels the checker verifies; that helper's boundary is where [[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]] earns its keep.

![The course project map showing eight files at the end of the subject: a package file and a configuration file, four source files, an untyped helper with its declaration file, and one test file.](images/ts-project-map.svg)

## The TypeScript in this lesson
<!-- bite: 14554f39-4b4f-41fd-8f9f-a7caf246887f -->

1. `function withVat(price: number): number` — two promises, in and out, and the checker enforces both at every call site.
2. `dish.prce` on a shape without that property — refused at the read, instead of yielding a silent `undefined`.
3. `JSON.parse(text) as { price: number }` — an assertion, which relabels without checking; [[languages/14-typescript/06-unions-literals-and-null|lesson 06]] replaces it for boundary data.
4. `price: number` — a promise about kind only. Negative, fractional and absurd numbers all satisfy it; range rules are yours to enforce.
5. `strict` null checks — refusals for uses of possibly `null` or `undefined` values, the third bug class in Step 3.

## Common pitfalls and traps
<!-- bite: 7ce9c8ca-0696-4e20-95c9-2a902672acd8 -->

1. **Believing a green check validates untrusted data.** Assertions and `any` relabel without inspecting. Boundary data needs runtime validation whatever the labels say.
2. **Annotating and stopping there.** An annotation is a promise the checker enforces between your own files. It never inspects strings that arrive from outside.
3. **Expecting the checker to know ranges and units.** `number` includes negative prices and naan counts of 1.5. Domain rules are runtime or design work above the checker.
4. **Turning strict off to silence a hard error.** The refused possibly-null read is the checker doing its job. Narrow it ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]) or widen the type honestly.
5. **Confusing TypeScript with Python hints.** Both annotate dynamic languages, but TypeScript refuses programs at compile time while Python's interpreter ignores the hints. The refusal is the product here.

## Check your understanding
<!-- bite: 9ac61c68-abdf-47cb-b34b-99896ca90a4c -->

Try each one before you open the answer.

1. <!-- q: mcq id="599c8d37" -->
   What does `withVat("1500")` do after the annotation `price: number` is added?

   - [x] It is refused at compile time, argument kind named in the error
   - [ ] It runs and the annotation converts the string to a number
   - [ ] It runs, and a run-time check converts it
   - [ ] It is refused only when the function is actually called

   <details><summary>Answer</summary>

   The checker compares the argument against the promise before anything runs. No conversion happens; the call is simply refused.

   </details>

2. <!-- q: gap id="cf2e4cb3" answers="check|inspection|validation" -->
   JSON.parse returns `any`, so casting its result to a shaped type is a relabelling without a ___.

   <details><summary>Answer</summary>

   A check: the assertion changes the label, never the value, and the checker performs no inspection of the body.

   </details>

3. <!-- q: open id="14d6ffdd" -->
   Name the three bug classes the checker closes, with one example of each.

   <details><summary>Answer</summary>

   Model answer: Wrong-kind values (a string argument where a number was promised), missing properties (reading a misspelled property instead of getting a silent undefined), and impossible claims (using a possibly-null value as if it were definitely present).

   </details>

4. <!-- q: mcq id="f4ef8552" -->
   A fully annotated project compiles clean. What can still be wrong?

   - [x] Boundary data whose labels were asserted rather than validated
   - [ ] Nothing, because the checker proved the values themselves
   - [ ] Only syntax errors remain possible
   - [ ] Only the editor can be trusted to find mistakes

   <details><summary>Answer</summary>

   The checker proves labels agree with each other. Data that arrived mislabelled, or asserted into a shape, carries its label unchecked past the gate.

   </details>

5. <!-- q: exact id="5d228269" answer="2" -->
   `dish` has shape `{ name: string; price: number }`. How many of these reads compile: `dish.name`, `dish.price`, `dish.prce`?

   <details><summary>Answer</summary>

   Two declared properties read fine; the misspelled third is refused. 2 of 3.

   </details>

6. <!-- q: open id="539070e6" -->
   How does TypeScript strict mode differ from Python type hints, in one sentence?

   <details><summary>Answer</summary>

   Model answer: TypeScript refuses mismatched programs at compile time and erases the annotations, while Python's interpreter ignores hints completely and any checking is optional tooling.

   </details>

## Check your understanding: worked problems
<!-- bite: 7964069a-2b36-474a-bbe1-c0e8d4d9c3dc -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="0b73a63f" answer="1" -->
   Calls: `withVat(1500)`, `withVat("1500")`, `withVat(undefined)`. How many does the annotated version accept?

   <details><summary>Answer</summary>

   Only the number argument matches the promise. One accepts, two are refused.

   </details>

2. <!-- q: mcq id="faed84c4" -->
   `body.price` where `body` is `{ price: number }` asserted from JSON, and the body actually holds `"1500"`. The compile verdict is:

   - [x] Compiles: the assertion relabelled the value and the checker trusts labels
   - [ ] Refused: the checker inspects the JSON body
   - [ ] Compiles, and the value is converted to a number
   - [ ] Refused at run time by the annotation

   <details><summary>Answer</summary>

   Assertions are programmer claims. The checker never sees inside the JSON text, so the arithmetic compiles against the label.

   </details>

3. <!-- q: exact id="94d81b08" answer="1" -->
   A shape declares 2 properties. Reads attempted: both declared ones plus one misspelling. How many errors does the checker print?

   <details><summary>Answer</summary>

   Only the misspelled read names an undeclared property. One error.

   </details>

4. <!-- q: gap id="79ca82c1" answers="number|kind" -->
   An annotation promises a ___ (kind of value) only: a negative price still satisfies `price: number`.

   <details><summary>Answer</summary>

   Kind: the checker enforces what kind of value arrives, never whether the number makes sense as a price.

   </details>

## Practice — independent task
<!-- bite: 2ca12b30-fd60-4900-80b3-b6971b6fdffb -->

Make the three bug classes concrete in your own file:

1. Write `withVat` unannotated, then annotated, and run the three calls from worked example 1 against each version. Record which calls each version accepted.
2. Introduce the `dish.prce` typo deliberately, compile, and copy the exact error line into your notes.
3. Write the JSON assertion from worked example 3 with price as a string in the body, compile it clean, and write one sentence on what the green check did not prove.

**Done when** you have both versions' verdicts recorded, the exact typo error line saved, and the one-sentence limit stated in your own words.

## Tradeoffs, limits and extensions
<!-- bite: a3791f03-79bd-42c4-8d6f-5541852ebf64 -->

The checker trades writing-time effort for compile-time certainty inside your own files, and it is deliberately silent about everything outside them. That boundary is not a flaw to apologise for; it is what makes boundary validation a visible, separate job instead of a hidden assumption.

The honest cost list is short: annotations can be wrong in ways the checker cannot detect, escape hatches spend certainty silently, and a team that treats green as proven will under-validate its edges. [[languages/14-typescript/06-unions-literals-and-null|Lesson 06]] and [[languages/14-typescript/13-the-caveats-collected|lesson 13]] price each escape hatch before the tooling lessons rely on the checker in CI.

## Your project so far
<!-- bite: ad06332f-276c-4f96-ba84-62bed1732be5 -->

```text
menu-card/
├── package.json             ← pinned devDependencies
├── tsconfig.json            ← strict on
├── src/
│   └── menu.ts              ← dishes plus withVat, annotated, typos refused
└── dist/
    └── menu.js              ← emitted JavaScript, annotations erased
```

## Before moving on
<!-- bite: f5233e0e-091e-440b-a3d8-e0cb71acddfc -->

**Done when** you can state the one-sentence promise the checker makes, give an example of each of the three bug classes it closes, and say plainly what a green check does not prove about boundary data.

**Next:** [[languages/14-typescript/03-basic-types-and-inference|03 — Basic Types and Inference]]. It teaches the primitive shapes, widening, and the literals inference keeps, all on the dishes in `menu.ts`.

## Related
<!-- bite: 4cf0366e-c8c2-4d6d-bb1d-f95e4320f3bc -->

- - [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — the dynamic values the checker now labels.
- - [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]] — the silent cooperation that made unannotated mistakes look correct.
- - [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]] — the same annotations without a refusing compiler.
- - [[languages/14-typescript/01-installing-and-setting-up-typescript|01 — Installing and Setting Up TypeScript]] — the desk this lesson put to work.

## About this lesson
<!-- bite: 0e6ceefb-1c9d-493e-a0e3-4f696815ff7b -->

- **Level:** Beginner. **Covers:** what the checker proves and refuses, the three bug classes it closes, the boundary it cannot see past, and the contrast with gradual Python hints.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/width_fresh.ts and cases/strict_null.ts refused as claimed, cases/any_ops.ts accepted every wrong-kind call, assert_vs_satisfies.ts compiled only the honest form). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook's why-TypeScript pages, and the designing-for-boundaries discussion in [[languages/14-typescript/06-unions-literals-and-null|lesson 06]].*
