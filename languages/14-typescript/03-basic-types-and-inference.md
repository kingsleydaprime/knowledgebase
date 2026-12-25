---
id: 999e6806-f779-4639-afea-18ac7f24471b
---

# Basic Types and Inference

**A basic type names one kind of JavaScript value, and inference works most of those names out from the value itself, widening literals where a variable may change.**

## Before you start
<!-- bite: beea9bea-b0c5-4377-ae7a-7d4450f6d297 -->

You need [[languages/14-typescript/02-why-types-what-ts-adds|02 — Why Types: What TypeScript Adds]] and JavaScript values from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]].

After this lesson you will be able to:

- name the primitive types and the two special values `null` and `undefined`
- trace inference for `let`, `const`, object properties and the `as const` fix, one line at a time
- say when an annotation is needed and when writing one only repeats the inference
- predict the inferred type of a fresh declaration without running the checker

## What basic types and inference are
<!-- bite: 111c5090-dd28-4ad2-8fc4-84fff9864145 -->

The primitive types mirror JavaScript values one for one: `string`, `number` (every numeric value, integers and fractions alike), `boolean`, and the singleton kinds `null` and `undefined`. A variable annotation promises one of those kinds, and inference is the checker working the kind out when you write none.

Inference has one rule with many faces: a literal starts narrow, and widens exactly as far as mutability and context demand. `const name = "Suya"` stays the literal `"Suya"` because the binding can never change. `let available = true` widens to `boolean`, because tomorrow's assignment may be `false`. An object property on a plain `const` widens too, because the object itself may be mutated.

## Think of it like this
<!-- bite: aef28d63-df70-4b5f-9770-20bad393f9af -->

Think of inference as a shop assistant labelling jars by looking inside them. A jar sealed shut keeps the exact label of its contents name. A jar on an open shelf gets the broader category label, drinks rather than that exact juice, because the contents may be topped up later. The labels are honest about how settled the contents are.

**Where the picture stops working.** Jars do not change category by being carried. Types do: the same literal is a literal type in a `const`, a widened `string` in a `let`, and a literal again under `as const`. The label depends on the binding and the context, not only on the value inside.

## Where we stopped
<!-- bite: 13329e3f-1db9-4661-9f1c-d01474a2d0a2 -->

`src/menu.ts` has the annotated `withVat`. Today it gains the dish data itself: a name, a price, an availability flag and a small list, each typed first by inference and then, where the binding changes, by an honest annotation.

## Terms used in this lesson
<!-- bite: 58697171-f298-45dd-90a9-371381b15cee -->

1. **Primitive type**: A primitive type is the checker's name for one JavaScript primitive kind: `string`, `number`, `boolean`, plus `null` and `undefined`. This is also called a basic type.
2. **Literal type**: A literal type is a type naming one exact value, such as `"up"` or `42`. Only `const` bindings and literal contexts keep one; widening replaces it with the primitive kind.
3. **Widening**: Widening is inference moving a literal type up to the primitive kind that contains it, as `"up"` widens to `string` for a `let` variable.
4. **`as const`**: `as const` is an assertion that fixes every literal in an object or array to its literal type and makes the result read-only, cancelling widening deliberately.
5. **Contextual typing**: Contextual typing is inference borrowed from the place a value is used: an annotated variable narrows what expressions inside it may be. [[languages/14-typescript/05-objects-interfaces-and-type-aliases|Lesson 05]] meets it again with objects.

## Step 1: the primitives, and the two singletons
<!-- bite: aa0b2225-4f28-4c67-9a24-5903e9cfa75c -->

The kinds are few. `string` holds text, `number` holds every JavaScript number with no integer/float split, and `boolean` holds `true` or `false`. `null` and `undefined` are each their own type: `null` is a deliberately empty value, `undefined` usually means absent or not yet set, exactly as [[languages/13-javascript/02-values-types-and-typeof|typeof]] reports them.

With strict null checks on, `null` and `undefined` are assignable only where the type says so. That refusal is [[languages/14-typescript/06-unions-literals-and-null|lesson 06]]'s home ground; here, just note that `let x: string = null` is refused, and it was refused in the probe run.

## Step 2: widening, one declaration at a time
<!-- bite: 276c4f25-63be-4744-811c-ab2c09cf3f67 -->

Trace the four shapes the probes settled, one line each:

```ts
let a = "up";            // widens: string
const b = "up";          // stays:   "up"
const d = { dir: "up" }; // property widens: { dir: string }
const e = { dir: "up" } as const; // fixed: { readonly dir: "up" }
```

Why does line 3 widen when line 2 does not? The binding `d` never changes, but its `dir` property may be reassigned tomorrow, so the checker widens the property type to `string` to keep that future assignment legal. `as const` on line 4 promises to forbid that reassignment, and the literal survives.

**Done when** you can give the type of all four lines from memory, with the one-line reason for the widening on lines 1 and 3.

## Step 3: when to annotate anyway
<!-- bite: 266b02ee-1a99-4c4e-87d4-8bd23ac860d4 -->

Inference fails in three honest situations, and annotation repairs each. First, empty collections: `let notes = [];` infers an evolving array the checker complains about under strict mode, so annotate `let notes: string[] = [];`. Second, a variable declared before its value: `let total; total = 1500;` needs the annotation up front.

Third, the public boundary of a function, where inference inside the body cannot state the promise to callers. [[languages/14-typescript/04-functions-typing|Lesson 04]] takes that one. Everywhere else, an annotation that merely repeats inference adds a line to maintain and a second place for the truth to drift.

## Step 4: `number` is every number
<!-- bite: cae1c45c-0a1c-4689-aecd-1c019c12a50e -->

JavaScript has one numeric kind, and the checker inherits it. `1`, `1.5`, `-40` and `NaN` are all `number`. There is no integer type to promise, and no check that a price is whole or positive: those are domain rules, enforced at run time or not at all.

That sounds like a gap until you remember the alternative: the checker would need a separate type per numeric idea (price, count, temperature), which is exactly the branded-type machinery [[languages/14-typescript/12-conditional-types-and-infer|lesson 12]] builds on purpose where it matters.

## Worked example 1: four declarations, four types
<!-- bite: 0cb10800-236a-4b16-abdb-6c0855a607f5 -->

**What we know.** The four lines from Step 2, nothing else.

Trace one line at a time. Line 1, `let a = "up"`: the binding can be reassigned, so the literal widens to `string`. Line 2, `const b = "up"`: the binding is fixed, so the literal type `"up"` survives. Line 3, the plain object: the property may be reassigned inside a fixed binding, so it widens to `{ dir: string }`. Line 4, `as const`: every literal fixed and read-only.

**Answer: `string`, `"up"`, `{ dir: string }`, `{ readonly dir: "up" }`, in order.** All four were asserted with the probe file `literal_widen_type` and compiled clean.

## Worked example 2: annotating the empty list
<!-- bite: 1a95aaf5-924f-492d-ae19-8c79edb044c0 -->

**What we know.** `let notes = [];` followed later by `notes.push("extra quail");`.

One line at a time. The declaration gives the checker no element type, so under strict mode it reports an implicit `any[]` problem instead of guessing. The push then has nothing to check against. Annotate the declaration as `string[]` and both lines become honest: the empty start is legal, the push is checked.

**Answer: annotate the declaration, inference handles the push.** The pattern generalises: wherever a value starts empty and grows, its type must be stated at the start.

## Worked example 3: `as const` earning its keep
<!-- bite: 313fb8cb-4d7f-4e18-a103-c80e591b0083 -->

**What we know.** A menu of two dishes without annotations.

```ts
const menu = [
  { name: "Jollof rice", price: 1500 },
  { name: "Suya", price: 1800 },
];
```

Trace it. The array is a `const`, so the binding is fixed. Each object's properties may still be reassigned, so `name` widens to `string` and `price` to `number`. Add `as const` to the array and every name becomes its literal, every price its literal, and every object read-only — a fixed menu card, not an editable list.

**Answer: plain `const` gives a mutable list of wide shapes; `as const` gives a fixed card of literals.** Choose per meaning, not per habit.

## Seeing the picture
<!-- bite: 8f370957-1b30-4358-b928-6e0a87a81a7a -->

Look at the four lines in order. The binding kind and the `as const` mark decide widening, never the literal itself.

![Literal widening one line at a time: a let variable holding up widens to string, a const holding up keeps the literal up, an object property written plainly widens to string, and the same object marked as const keeps the literal up and becomes read-only.](images/ts-widening.svg)

## The TypeScript in this lesson
<!-- bite: 4edfbab0-b667-45cf-b0f2-694d6a425e38 -->

1. `let a = "up"` infers `string` — widened, because a `let` may be reassigned.
2. `const b = "up"` infers `"up"` — the literal type survives a fixed binding.
3. `const d = { dir: "up" }` infers `{ dir: string }` — properties widen inside a fixed binding.
4. `const e = { dir: "up" } as const` infers `{ readonly dir: "up" }` — literals fixed, mutation refused.
5. `let notes: string[] = []` — an annotation where inference has no element to learn from.
6. `number` covers `1`, `1.5` and `NaN` — one numeric kind, no integer promise.

## Common pitfalls and traps
<!-- bite: 84ab5aea-0373-4463-9a1e-90f26dfca595 -->

1. **Annotating every local.** Repeating inference by hand creates two places for the truth to drift. Annotate boundaries and empty starts; infer the rest.
2. **Expecting `const` objects to keep literal property types.** Only the binding is fixed. Properties widen unless `as const` fixes them.
3. **Writing `let x: string = null` under strict mode.** Strict null checks refuse it, correctly. Say `string | null` if null is honest ([[languages/14-typescript/06-unions-literals-and-null|lesson 06]]).
4. **Assuming `number` means integer.** It means the one JavaScript numeric kind. Whole-number and positivity rules live above the checker.
5. **Leaving empty arrays unannotated.** `let xs = []` is the classic implicit-any error. State the element type at declaration.
6. **Using `as const` where mutation is the point.** It makes values read-only for a reason. Editable data gets the widened types.

## Check your understanding
<!-- bite: 199d13b0-dc3e-47e5-84e5-230767410be8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ccb6f2a3" -->
   What does `let a = "up"` infer for `a`?

   - [x] `string`, widened from the literal
   - [ ] `"up"`, the literal type
   - [ ] `unknown`, until assigned again
   - [ ] An error: `let` needs an annotation

   <details><summary>Answer</summary>

   A let binding may be reassigned, so the literal widens to its primitive kind, string.

   </details>

2. <!-- q: exact id="193f7099" answer="up" -->
   What type does `const b = "up"` infer for `b`? Answer with the word up, as the literal type.

   <details><summary>Answer</summary>

   A const string binding never changes, so the literal type survives: the literal up.

   </details>

3. <!-- q: gap id="6ff1aea1" answers="reassigned|changed|mutated" -->
   Properties of a plain `const` object widen because the property may be ___ later.

   <details><summary>Answer</summary>

   Reassigned: the binding is fixed but the property is not, so the checker widens it to string.

   </details>

4. <!-- q: open id="f10b1e60" -->
   When is an annotation needed even though inference exists everywhere else?

   <details><summary>Answer</summary>

   Model answer: When inference has nothing to learn from: an empty collection declaration, a variable declared before its value, and function boundaries where the promise must be stated for callers.

   </details>

5. <!-- q: mcq id="b7bf80a3" -->
   Which value does NOT have type `number` in TypeScript?

   - [ ] `1.5`
   - [ ] `-40`
   - [ ] `NaN`
   - [x] `"1500"`

   <details><summary>Answer</summary>

   The first three are the one JavaScript numeric kind. The string is a different kind entirely and the promise refuses it.

   </details>

6. <!-- q: exact id="5ede93b5" answer="0" -->
   `const e = { dir: "up" } as const;` How many properties of `e` may be reassigned?

   <details><summary>Answer</summary>

   as const makes every property read-only, so reassignment is refused for all of them: 0.

   </details>

## Check your understanding: worked problems
<!-- bite: 739d7625-413e-42bb-b33a-33801a635fa0 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: mcq id="48f881e3" -->
   `let p = 1500; p = 1800;` What does the checker infer for `p`?

   - [x] `number`
   - [ ] `1500`
   - [ ] `unknown`
   - [ ] An evolving literal it cannot settle

   <details><summary>Answer</summary>

   The let widens the literal 1500 to number, which is why the second assignment compiles.

   </details>

2. <!-- q: exact id="50701e05" answer="literal" -->
   `const menu = [{ price: 1500 }] as const;` Is `menu[0].price` the literal `1500` or the widened `number`? Answer: literal or number.

   <details><summary>Answer</summary>

   as const fixes every literal in the structure, so the price type is the literal 1500.

   </details>

3. <!-- q: gap id="9d32025b" answers="any" -->
   `let notes = [];` under strict mode reports an implicit ___ problem until annotated.

   <details><summary>Answer</summary>

   Implicit any: with no element to learn from, the checker refuses to guess and reports the evolving any array.

   </details>

4. <!-- q: exact id="68985523" answer="2" -->
   Count the widened declarations among: `let a = "up"`, `const b = "up"`, `const d = { dir: "up" }`. How many?

   <details><summary>Answer</summary>

   Line 1 widens the let, line 3 widens the property, line 2 keeps its literal. Two widenings.

   </details>

## Practice — independent task
<!-- bite: e29fa575-8db3-4720-aaba-218265121025 -->

Predict first, compile second, in your own file:

1. Write the four Step 2 declarations in `src/menu.ts`, predict each type in a comment, then hover or trigger an error to reveal each inferred type and compare.
2. Add `let notes: string[] = [];` and a push of a dish name. Predict, then compile.
3. Rewrite the two-dish menu from worked example 3 both ways, plain and `as const`, and try reassigning one price in each. Record which refuses.

**Done when** your four predicted types match the checker's, the annotated empty list compiles, and the `as const` menu refuses the price reassignment while the plain one accepts it.

## Tradeoffs, limits and extensions
<!-- bite: 2121a00c-d627-48d5-8128-2f1054928ac7 -->

Inference trades a small amount of surprise (widening where you did not expect it) for freedom from annotation noise. The surprises are systematic: follow the mutability of the binding and the property, and the type follows.

`as const` is the deliberate exception, bought with read-only-ness. Use it for fixed cards, menus and lookup tables that truly never change; for data you append to, the widened types are the honest ones.

## Your project so far
<!-- bite: 0f46efeb-4ea6-4fad-afa4-c38a5216a05c -->

```text
menu-card/
├── package.json
├── tsconfig.json            ← strict on
├── src/
│   └── menu.ts              ← dish data: inferred and annotated shapes
└── dist/
    └── menu.js              ← emitted JavaScript
```

## Before moving on
<!-- bite: 41d1d672-6c86-4596-bbae-d5ff110d0f42 -->

**Done when** you can predict the inferred type of any fresh declaration in this lesson, widening included, and name the three situations that genuinely need an annotation.

**Next:** [[languages/14-typescript/04-functions-typing|04 — Typing Functions]]. It moves the promises to function boundaries: parameters, returns, optional and rest arguments, and overloads when one name needs two shapes.

## Related
<!-- bite: 822da802-a0b0-4b10-becf-55342c35ed3b -->

- - [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — the primitive values these types name.
- - [[languages/14-typescript/02-why-types-what-ts-adds|02 — Why Types: What TypeScript Adds]] — the checker these types feed.
- - [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]] — where `null` and literal types get their full treatment.

## About this lesson
<!-- bite: 5442ac85-812e-494f-a18c-bc1c5d069014 -->

- **Level:** Beginner. **Covers:** the primitive types, literal types, widening line by line, `as const`, contextual annotation, and when inference genuinely needs help.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/literal_widening.ts and cases2/literal_widen_type.ts asserted the four widening verdicts, cases2/satisfies_literal.ts confirmed as-const literals). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on basic types and literal widening.*
