---
id: 9e9c2c11-f8dc-4071-8398-17799691ce98
---

# Typing Functions

**A function type promises what may be passed in and what comes back, stated once at the boundary so every call site is checked against the promise.**

## Before you start
<!-- bite: 34a7c28b-c120-48d2-ac59-0a62421c6104 -->

You need inference from [[languages/14-typescript/03-basic-types-and-inference|03 — Basic Types and Inference]] and JavaScript functions from [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]] and [[languages/13-javascript/10-this-and-arrow-functions|10 — This and Arrow Functions]].

After this lesson you will be able to:

- annotate parameters and returns, and say why the return annotation matters even when inference finds it
- type optional, defaulted and rest parameters without lying about what callers may omit
- write an overload set and a function type for a value that holds a function
- predict which call sites a typed signature refuses, including under strict parameter checking

## What a function type is
<!-- bite: e9a08c54-2cc2-4956-b18c-6b716fce59cf -->

A JavaScript function reveals its contract only by being read, or by breaking at a call. A function type states the contract in the signature: these parameters, of these kinds, in this order, returning this kind. Every call site is then checked against the contract instead of against the body.

Inference does half of this work for free once parameters are annotated: the return type follows the body. Annotating the return anyway is not decoration. It is the promise to callers, checked in both directions: the body must produce it, and callers may rely on it even after the body is refactored.

## Think of it like this
<!-- bite: 4ce87ed9-3aed-45ae-a41d-870c6a969c05 -->

Think of a typed function signature as the menu board above a kitchen hatch. It lists what the kitchen accepts and what a dish leaving the hatch will contain. Cooks behind the hatch can work freely, but a customer ordering off-menu is refused at the counter, politely and immediately. The board is the contract; the kitchen is free implementation.

**Where the picture stops working.** A menu board describes only what leaves the hatch in one direction. A signature also promises the other way: the kitchen guarantees the return kind. And a board cannot promise the dish tastes right, only that it is the kind of dish named; correctness of amounts stays the cook's problem.

## Where we stopped
<!-- bite: f28f911b-a05a-4410-bd47-21fad15b86ee -->

`withVat` in `src/menu.ts` already carries both annotations. Today it gains neighbours: dish pricing with an optional sauce flag, a defaulted spice level, a rest-argument total, and one overloaded name for looking a dish up by name or by id.

## Terms used in this lesson
<!-- bite: 0f8977f0-bbbd-4a52-a342-660d018605b2 -->

1. **Parameter type**: A parameter type is the promised kind of one argument, written after the parameter name. Each call site is checked against every parameter type.
2. **Return type**: The return type is the promised kind of the value the function produces, written after the parameter list. Inference finds it when omitted; stating it makes it a promise.
3. **Optional parameter**: An optional parameter is one callers may omit, marked with a question mark. Its type quietly gains `undefined`, which [[languages/14-typescript/06-unions-literals-and-null|lesson 06]] meets head on.
4. **Rest parameter**: A rest parameter collects any number of trailing arguments into one array, written with three dots. Its element type states what each collected argument may be.
5. **Overload**: An overload is one function name with several signatures, for callers, over one implementation signature they never call directly. [[languages/14-typescript/13-the-caveats-collected|Lesson 13]] prices the implementation signature's `any`.
6. **Function type**: A function type is a type describing a function value itself, such as `(price: number) => number`, used when a function is passed, stored or returned.

## Step 1: parameters, then the return promise
<!-- bite: b5e55aa2-4ad4-420c-b8e4-b3e0048f86c5 -->

Annotate what enters first:

```ts
function priceWithVat(priceNaira: number, rate = 1.075): number {
  return priceNaira * rate;
}
```

`rate` needs no annotation: the default `1.075` infers `number` for it, and a defaulted parameter is optional for callers regardless. The return annotation `number` is checked against the body on every compile. Delete it and inference still finds `number`, but the promise to callers now reads whatever the body happened to do last refactoring.

## Step 2: optional is not nullable
<!-- bite: 77528f5e-978a-4b7b-a088-d0a7331a1aa4 -->

An optional parameter may be omitted, and inside the body it is `undefined` when omitted. A nullable parameter accepts `null` explicitly. The two are different promises, and strict mode keeps them apart:

```ts
function greet(name: string, title?: string): string {
  const shown = title === undefined ? name : title + " " + name;
  return "Hello, " + shown;
}
```

`title` may be absent; it may not be `null`, because `null` is not in `string | undefined`. Passing `greet("Ada", null)` is refused. [[languages/14-typescript/15-tooling-emit-and-testing|Lesson 15]] returns to the neighbouring flag that makes even explicit `undefined` for an optional property an error.

## Step 3: rest parameters state the element promise
<!-- bite: 33313fe4-08d9-4255-854e-4a3e26de2741 -->

A rest parameter promises a kind for every trailing argument:

```ts
function totalOf(...prices: number[]): number {
  return prices.reduce((sum, p) => sum + p, 0);
}
```

`totalOf(1500, 900)` accepts. `totalOf(1500, "900")` refuses the string at the call. Inside, `prices` is a genuine `number[]`, so the callback parameters are inferred and the reduce is checked end to end. Rest parameters are how varied arity stays honest instead of reaching for `arguments`.

## Step 4: overloads, one name, several contracts
<!-- bite: 1a83a216-c38a-4fd2-b163-e8be6e3cf0d0 -->

When one name genuinely serves two call shapes, overloads state each contract for callers over one implementation:

```ts
function lookup(name: string): string;
function lookup(id: number): string;
function lookup(key: string | number): string {
  return typeof key === "string" ? "by name" : "by id";
}
```

Callers see only the two signatures, each checked. The implementation signature is never callable directly, and its parameter is the union. The probe file for this shape compiled clean under strict mode.

## Step 5: function types as values
<!-- bite: beeb32fd-f017-4f40-b6cf-c98b0a4869b0 -->

Functions passed as arguments carry their contract in a type of their own:

```ts
type Discount = (price: number) => number;
function applyDiscount(price: number, discount: Discount): number {
  return discount(price);
}
```

`applyDiscount` now accepts any one-argument number-to-number function and checks each against the stated type. This is the shape [[languages/14-typescript/09-generics|lesson 09]] generalises and [[languages/14-typescript/11-utility-types-and-mapped-types|lesson 11]] manipulates.

## Worked example 1: the return promise catching a refactor
<!-- bite: ca9c73a4-3231-4214-b2ff-4bb282a6ad6d -->

**What we know.** `priceWithVat` declares a `: number` return, and a refactor changes the body to return the string `"free"` in one branch.

Trace it one line at a time. The declaration promises `number` out. The branch produces `string`. The checker compares branch against promise and refuses the file, naming the return line.

**Answer: the refactor is caught in the function, not at a caller's arithmetic.** Delete the return annotation and the inferred return becomes `number | string`, which then poisons every caller downstream instead.

## Worked example 2: optional means undefined, exactly
<!-- bite: 00e98d4f-20e8-4e00-b81e-c17694797806 -->

**What we know.** `greet(name: string, title?: string)` from Step 2.

Trace the three calls. `greet("Ada")` omits `title`, so inside it is `undefined` and the guard picks the bare name. `greet("Ada", "Dr")` passes a string and the guard picks the titled form. `greet("Ada", null)` passes `null`, which is not in `string | undefined`, and is refused.

**Answer: omitted and undefined travel together; null is a different promise and is refused.**

## Worked example 3: overloads checked per shape
<!-- bite: daf85898-809a-4d85-8f46-2e9f8764c37d -->

**What we know.** The `lookup` overloads from Step 4, plus a call `lookup(true)`.

Trace the call against each caller signature in turn. Against `(name: string)`, `true` is not a string. Against `(id: number)`, `true` is not a number. No signature accepts, so the call is refused.

**Answer: refused, with each signature tried in the error's explanation.** And `lookup("Suya")` matches the first signature exactly, `lookup(7)` the second.

## Seeing the picture
<!-- bite: 2b4d682c-343d-4b5a-9a22-1bc157a65480 -->

Look at the two rows. Same handler, different syntax, opposite verdicts. That asymmetry is named and priced in step 6 below and [[languages/14-typescript/13-the-caveats-collected|lesson 13]].

![The bivariance picture: an expected handler taking a wide event accepts a narrower handler written with method syntax but refuses the same handler written as a property holding an arrow function.](images/ts-bivariance.svg)

## The TypeScript in this lesson
<!-- bite: b3dcdf45-83dc-48f7-899b-f09c22e71793 -->

1. `function priceWithVat(priceNaira: number, rate = 1.075): number` — the default infers `rate` as `number`; the return annotation promises `number` out.
2. `title?: string` — optional, so `undefined` inside when omitted; `null` is refused, a different promise.
3. `...prices: number[]` — a rest parameter whose element type checks every trailing argument.
4. `function lookup(name: string): string;` over an implementation — overloads state caller contracts, one implementation serves them all.
5. `type Discount = (price: number) => number` — a function type for values that are themselves functions.

## Common pitfalls and traps
<!-- bite: 1c26c505-e904-4025-93b2-c2a3ac4be5e9 -->

1. **Leaving returns unannotated at public boundaries.** Inference follows the body through refactors and quietly widens the promise. State the return where callers rely on it.
2. **Treating optional as nullable.** `title?: string` admits omission and `undefined`, never `null`. Say `string | null` when null is honest.
3. **Annotating a defaulted parameter with a narrower literal.** Defaults infer their primitive kinds for a reason; annotate only when callers must be held to a promise.
4. **Writing one signature with a union parameter instead of overloads.** Callers then get no per-shape checking, and the body re-narrows what the signature could have stated.
5. **Forgetting the implementation signature is not callable.** Only overload signatures may be called. Code that calls the union shape directly has misunderstood the pattern.
6. **Assuming parameter checking is uniform.** Method syntax is bivariant and property syntax is strict, the picture beside this lesson. [[languages/14-typescript/13-the-caveats-collected|Lesson 13]] collects the consequences.

## Check your understanding
<!-- bite: d9a52190-694d-4d72-8309-028fc5784e32 -->

Try each one before you open the answer.

1. <!-- q: mcq id="964fdb0d" -->
   `function f(rate = 1.075)` with no annotation on `rate`. What is inferred?

   - [x] `number`, from the default value
   - [ ] `1.075`, the literal type
   - [ ] `unknown`, until a caller passes something
   - [ ] Nothing: an error is reported

   <details><summary>Answer</summary>

   The default value carries a number, so rate widens to number and is optional for callers.

   </details>

2. <!-- q: exact id="05d50bfe" answer="undefined" -->
   `title?: string` — inside the body, when omitted, `title` has which value?

   <details><summary>Answer</summary>

   An omitted optional parameter is undefined inside the body. That's the whole optional promise.

   </details>

3. <!-- q: gap id="3271f484" answers="promise" -->
   Annotating a declared return type makes the function ___ that kind, checked against the body on every compile.

   <details><summary>Answer</summary>

   Promise: the annotation is checked against the body, so a refactor returning the wrong kind is refused in the function.

   </details>

4. <!-- q: open id="38dbc001" -->
   Why write overloads instead of one signature with a union parameter?

   <details><summary>Answer</summary>

   Model answer: Overloads check each call shape against its own contract and give callers a precise result per shape. One union signature pushes the narrowing back into every caller's mind and the body's guard.

   </details>

5. <!-- q: mcq id="669ca097" -->
   `greet("Ada", null)` where the parameter is `title?: string`. The verdict:

   - [x] Refused: null is not in string | undefined
   - [ ] Accepted: optional admits null too
   - [ ] Accepted, and null becomes undefined inside
   - [ ] Refused only at run time

   <details><summary>Answer</summary>

   Optional means may be omitted, which is undefined inside. Null is a separate promise and is refused.

   </details>

6. <!-- q: exact id="6d5cb3ba" answer="1" -->
   `type Discount = (price: number) => number;` How many parameters does a conforming function take?

   <details><summary>Answer</summary>

   The function type states one number parameter and a number return. One parameter.

   </details>

## Check your understanding: worked problems
<!-- bite: f060b6a8-ec7b-4928-95af-47bdc4335d9a -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="8673f06e" answer="1" -->
   A rest parameter is `...prices: number[]`. The call `totalOf(1500, "900", 800)` — how many arguments are refused?

   <details><summary>Answer</summary>

   Two numbers fit the element promise and the string does not. One refusal.

   </details>

2. <!-- q: mcq id="be332f12" -->
   `lookup("Suya")` against the two overloads and implementation from Step 4. Which signature matches?

   - [x] The `(name: string)` overload
   - [ ] The `(id: number)` overload
   - [ ] Only the implementation signature
   - [ ] None; the call is refused

   <details><summary>Answer</summary>

   A string key matches the first caller signature exactly, so the call is checked against it.

   </details>

3. <!-- q: gap id="2d7132b8" answers="undefined" -->
   An omitted optional parameter is ___ inside the body.

   <details><summary>Answer</summary>

   Undefined: omission and undefined are the same state for an optional parameter.

   </details>

4. <!-- q: exact id="783db6fa" answer="1" -->
   A function type `(price: number) => number` is applied to a function returning a string. How many of its two promises does the return break?

   <details><summary>Answer</summary>

   The parameter promise can be satisfied, but the return promise (number out) is broken by the string. One broken promise.

   </details>

## Practice — independent task
<!-- bite: 6c7a9247-bb18-4935-b86f-10ebd77e8265 -->

Type the price neighbours in `src/menu.ts` yourself:

1. Add `priceWithVat` from Step 1 with both annotations, then call it with a string and record the refusal.
2. Add `greet` with an optional title, and test all three calls from worked example 2, including the refused null.
3. Add the two `lookup` overloads and call each shape plus `lookup(true)`, recording each verdict.

**Done when** all three typed functions compile clean, the three refused calls each produced the predicted error, and your notes state the optional-versus-nullable difference in one sentence.

## Tradeoffs, limits and extensions
<!-- bite: 3d653d4f-4ad7-44cd-9c49-663e24b01a68 -->

Signature annotations cost lines at boundaries and buy checked call sites everywhere else. The return annotation is the highest-value line: it converts refactor accidents into in-function errors instead of downstream mysteries.

Overloads are the expensive corner: each added shape is a contract to maintain, and the implementation signature's union reintroduces manual narrowing inside. Reach for them when callers genuinely have two shapes; otherwise one honest signature with a union parameter ([[languages/14-typescript/06-unions-literals-and-null|lesson 06]]) is cheaper.

## Your project so far
<!-- bite: 4b242398-e397-496b-890b-864fbd3b4191 -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   └── menu.ts              ← withVat, greet, lookup: typed boundaries
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 06287b76-db48-4bf8-a4eb-667039311a21 -->

**Done when** you can write a fully annotated signature including an optional, a rest parameter and an overload set, and predict the verdict for each call shape before compiling.

**Next:** [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]]. It gives the values you pass around named shapes, and settles interfaces against type aliases with the structural rules that decide real cases.

## Related
<!-- bite: b3f8196c-547c-435d-82ea-8ef8773b78b1 -->

- - [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]] — the functions being annotated.
- - [[languages/13-javascript/10-this-and-arrow-functions|10 — This and Arrow Functions]] — arrow values, whose types [[languages/14-typescript/13-the-caveats-collected|lesson 13]] treats under bivariance.
- - [[languages/14-typescript/03-basic-types-and-inference|03 — Basic Types and Inference]] — inference inside the bodies these signatures promise about.

## About this lesson
<!-- bite: 7ad19d93-7e6a-40c1-a19e-241c0e3856f3 -->

- **Level:** Beginner → Intermediate. **Covers:** parameter and return annotations, defaults, optional versus nullable, rest parameters, overloads, and function types as values.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/overload.ts compiled clean, cases/bivariance_method.ts and cases/strict_fn_property.ts gave the method-accepted, property-refused pair the picture shows, strict_null.ts refused the null uses). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on functions, overloads and parameter bivariance warnings.*
