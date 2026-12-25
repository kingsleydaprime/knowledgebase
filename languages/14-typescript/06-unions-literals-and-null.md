---
id: 68d63596-86c5-4c5a-aa7e-44ea4deba483
---

# Unions, Literals and Null

**A union promises one of several shapes, literal types name single values, and strict null checks make `null` a value to handle, not a surprise.**

## Before you start
<!-- bite: c1794950-1ab4-4030-939f-9d867a74d5f5 -->

You need [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] and discriminated thinking from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]].

After this lesson you will be able to:

- write unions of literals and of object shapes, and read what each member permits
- live under strict null checks: `null`, `undefined`, optional and absent kept distinct
- distinguish `any`, `unknown` and `never` by the operations each permits, with errors
- replace a boundary assertion with `unknown` plus narrowing, and say why

## What unions, literals and null are
<!-- bite: 0a74423d-bcbc-449c-8cc7-522697756083 -->

A union writes alternatives with the bar: `string | number` may be either, never both at once and never something else. A literal type narrows an alternative to one value: `"up" | "down"` may be exactly those two strings. Object unions come in the useful form called discriminated unions, where each shape carries a literal tag property, and the tag is what later narrowing reads.

Strict null checking makes `null` and `undefined` ordinary members of unions instead of silent defaults. A type either includes them or refuses them. That single discipline is what turns ``maybe` values from runtime crashes into compile-time obligations, and it is why `strict` is the first switch this subject turned on.

## Think of it like this
<!-- bite: d45221be-5663-4d8b-b784-2db6173453fd -->

Think of a union as a form with radio buttons: exactly one box can be ticked, and the boxes printed on the form are the only choices. A literal union is a form whose boxes are the actual answers. Null is the box labelled "leave blank on purpose", and undefined is the line never printed at all. Strict mode refuses to pretend a blank form has an answer written on it.

**Where the picture stops working.** A radio form is filled once. A union value can be reassigned to another member tomorrow, and the tag property is just a string the runtime could disagree with if data arrived mislabelled. The form guarantees the paperwork, not the world the paperwork describes.

## Where we stopped
<!-- bite: d22d1fae-4a0a-4ec6-8a00-c2425b0a15ab -->

`src/menu.ts` knows dishes. Today `src/orders.ts` appears: an order that is either dine-in with a table or takeaway without one, a direction type made of literals, and a boundary value received as `unknown` and narrowed before use.

## Terms used in this lesson
<!-- bite: 268e2709-a600-4d67-a4ee-01212fda07eb -->

1. **Union type**: A union type is a type of alternatives, written with bars: a value of type `string | number` is one or the other at any moment. This is also called a sum type in theory.
2. **Literal union**: A literal union is a union whose members are single values, such as `"up" | "down"`. Only those exact values fit.
3. **Discriminated union**: A discriminated union is a union of object shapes sharing one literal tag property, `kind` by convention. The tag lets narrowing pick the shape ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).
4. **Strict null checks**: Strict null checks are the `strict` family's rule that `null` and `undefined` are assignable only where the type includes them. Reading a possibly-null value is refused until narrowed.
5. **`any`**: `any` opts a value out of checking entirely: it may be used as anything and flows into anything, carrying no promise. The probes counted exactly what it permits.
6. **`unknown`**: `unknown` is the honest top type: every value fits into it, and nothing may be done with it until narrowed. It is the correct type for boundary data.
7. **`never`**: `never` is the empty type: no value fits it, it fits every type, and a function returning it never returns normally. Exhaustiveness checks assign to it ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).

## Step 1: literal unions state the allowed answers
<!-- bite: edf91ac0-9752-43b8-a876-4111f9297512 -->

Write the closed set of answers as a type:

```ts
type Direction = "up" | "down" | "left" | "right";
let heading: Direction = "up";
```

`heading = "left"` compiles; `heading = "north"` refuses. Three members, counted in the probes by direct assignment, and the type is the whole domain rule: no runtime list to consult, no stringly freedom. This is the shape the enum comparison in [[languages/14-typescript/08-arrays-tuples-and-enums|lesson 08]] will be decided against.

## Step 2: strict null checks, with the refusals
<!-- bite: d3bd9938-3c9f-4ed7-ad98-41ae8ef97518 -->

Under `strict`, the two refusals that matter most appear:

```ts
declare const maybeDish: string | null;
const length: number = maybeDish.length; // refused: possibly null
```

The probe printed precisely that: possibly null, possibly undefined, one error each. The fix is never a cast; it is a narrowing check ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]) or an honest wider type. Note also that `string | null` and `string | undefined` and optional `note?: string` are three different promises that loose talk calls "maybe".

## Step 3: `any` permits everything, counts included
<!-- bite: b373afe2-dca5-4386-ba86-6249883c02d8 -->

Take one value of each special type and run the same six operations against all three. The picture beside this lesson is that run, counted. For `any`: assign to a `string` variable, yes; read a property, yes; call it, yes; add 1, yes; index it, yes; assign it to `never`, refused. Five of six, and the five include every misuse.

`any` also flows the other way: an `any` can be assigned to a `never` only by refusal. Its permission is asymmetric, which matters at [[languages/14-typescript/13-the-caveats-collected|lesson 13]]'s collection.

## Step 4: `unknown` permits nothing until narrowed
<!-- bite: 6220d14e-4283-4bd9-b757-cac732e5bf41 -->

The same six operations on `unknown`: all six refused without a narrowing check, as the probes showed line by line. Assigning anything into an `unknown` variable is always legal, which is the direction boundaries need:

```ts
declare const received: unknown;
const stored: unknown = received;
if (typeof received === "string") {
  const text: string = received;
}
```

The `if` guard narrows `received` to `string` inside its branch, and only there. This is the boundary pattern whole and entire, and it is what Python's `object` hint gestures at without a compiler to force it.

## Step 5: `never` permits assignment, refuses use
<!-- bite: da0c1781-43f8-49c8-9998-af27e526359c -->

`never` inverts the picture: four of six operations accepted. Assigning a `never` to `string` compiles, because `never` fits every type vacuously. Arithmetic and indexing compile for the same empty reason. Reading a property and calling it refuse. And assigning anything to `never` refuses except `never` itself, which is exactly the exhaustiveness probe [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]] relies on:

```ts
type Dir = "up" | "down";
function turn(d: Dir): number {
  switch (d) {
    case "up": return 1;
    case "down": return 2;
    default: {
      const done: never = d;
      return 0;
    }
  }
}
```

With both members handled, `d` is `never` in the default arm and the assignment compiles. Add a third member to `Dir` and that line refuses, naming the unhandled `"left"`. The probes ran both directions.

## Worked example 1: six operations, three types, counted
<!-- bite: 6de3c107-08aa-4677-9500-54818e4164c3 -->

**What we know.** One declared value of each type, six identical operations, strict mode on. The picture is the count; here is the working.

`any`: to string yes, property yes, call yes, add yes, index yes, to never no. Total 5 of 6.
`unknown`: to string no, property no, call no, add no, index no, to never no. Total 0 of 6.
`never`: to string yes, property no, call no, add yes, index yes, to never yes. Total 4 of 6.

**Answer: any permits use and refuses only the empty target; unknown permits receipt and refuses all use; never permits assignment away and refuses operations on properties and calls.** Every line was run individually through tsc.

## Worked example 2: maybe, three ways
<!-- bite: 2e5b93a2-d55f-49e3-a4e2-7a5d9083c7b4 -->

**What we know.** `let a: string | null`, `let b: string | undefined`, and a property `note?: string` on an object. Each is read with `.length`-style access under strict mode.

One at a time. `a` may be `null`: refused possibly null. `b` may be `undefined`: refused possibly undefined, a different message the probes printed. The optional property read gives `string | undefined`: refused the same way `b` is.

**Answer: three spellings of maybe, three distinct types, one refusal pattern. Handle each by narrowing ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]), never by pretending the maybe away.**

## Worked example 3: the boundary, repaired
<!-- bite: 454498da-3589-4fc0-97bb-5fc6ac049e77 -->

**What we know.** The JSON assertion from [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]], where `body.price` compiled on trust.

Replace it step by step. Receive as `unknown`: `const received: unknown = JSON.parse(text);` — always legal, proves nothing yet. Narrow with a guard: `if (typeof received === "object" && received !== null)`, inside which shape checks proceed property by property. Only after a property is itself narrowed does arithmetic on it compile.

**Answer: unknown at the door, guards inside, arithmetic only on narrowed values.** The assertion version compiled one line sooner and proved nothing; this version compiles by proving.

## Seeing the picture
<!-- bite: 46560e8c-3634-4e6f-999f-3cad743375fb -->

Look at the counts and read the six operations in order. Permission, not intention, is what distinguishes the three types.

![Six exact operations run through tsc under strict mode for a value of type any, unknown and never: any permits 5 of 6, unknown permits 0 of 6 until narrowed, and never permits 4 of 6.](images/ts-any-unknown-never.svg)

## The TypeScript in this lesson
<!-- bite: 107aa2bc-9fab-4955-b3a4-02826830641a -->

1. `type Direction = "up" | "down" | "left" | "right"` — a literal union stating the allowed answers.
2. `maybeDish.length` on `string | null` — refused under strict null checks, possibly null.
3. `declare const received: unknown` — the boundary type: receives everything, permits nothing un-narrowed.
4. `const done: never = d` — compiles only when every union member has been handled.
5. `let stored: unknown = received` — assignment into unknown always legal; assignment out needs a guard.
6. `any` used six ways in the probes — five accepted silently: permission without a promise.

## Common pitfalls and traps
<!-- bite: c56c2833-772f-4b53-8f13-8cbdb3bc8c9b -->

1. **Using `any` for boundary data.** It permits every misuse silently and flows into honest variables. Boundaries receive as `unknown` and narrow.
2. **Casting JSON to a shape and relaxing.** The assertion of [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] compiled and proved nothing. `unknown` plus guards is the same length of code with proof.
3. **Treating `null`, `undefined` and optional as one maybe.** Strict mode distinguishes all three in its error messages. Write the one you mean.
4. **Reading a possibly-null value behind a non-null assertion.** `x!` spends the checker's protection without adding knowledge. Narrow instead ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).
5. **Calling `never` unusable and ignoring it.** Its refusal to accept any assignment is the exhaustiveness alarm of [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]. Empty does not mean useless.
6. **Writing `string` where the value may be absent.** The first absent value crashes the assumption at run time. Absence belongs in the type from the start.

## Check your understanding
<!-- bite: 98c6acd3-5478-4c2f-8596-f7075cc9fd2b -->

Try each one before you open the answer.

1. <!-- q: mcq id="36cf50b1" -->
   Which operation does an `any` value refuse, among the six probed?

   - [x] Assigning it to a `never` variable
   - [ ] Reading a property from it
   - [ ] Calling it as a function
   - [ ] Assigning it to a `string` variable

   <details><summary>Answer</summary>

   any permits the first five probes and refuses only assignment to never. Its permission is nearly total, which is the problem, not the feature.

   </details>

2. <!-- q: exact id="1b834da2" answer="0" -->
   An `unknown` value, un-narrowed, permits how many of the six probed operations?

   <details><summary>Answer</summary>

   Zero of six: unknown receives everything and permits no use until a guard narrows it.

   </details>

3. <!-- q: gap id="1afdc333" answers="handled|covered" -->
   Assigning the leftovers of an exhaustive switch to `never` compiles only when every union member is ___.

   <details><summary>Answer</summary>

   Handled: the default arm's value is never exactly when no member remains unhandled.

   </details>

4. <!-- q: open id="a77a0b93" -->
   Why is `unknown` the correct type for data arriving from a network, and `any` the incorrect one?

   <details><summary>Answer</summary>

   Model answer: unknown accepts the value without trusting it, then forces narrowing before any use, so every assumption gets checked. any accepts the value and then permits every use unchecked, propagating the trust failure through honest code.

   </details>

5. <!-- q: mcq id="2e13ee2d" -->
   `string | null`, `string | undefined` and `note?: string` are:

   - [x] Three distinct types that strict errors tell apart
   - [ ] Three spellings of the same maybe type
   - [ ] Interchangeable under strict null checks
   - [ ] All refused by the checker

   <details><summary>Answer</summary>

   Strict mode reports possibly-null and possibly-undefined as different errors. The three spellings are three different promises.

   </details>

6. <!-- q: exact id="fa6bf77c" answer="compiles" -->
   A `never` value is assigned to a `string` variable. Compiles or refused?

   <details><summary>Answer</summary>

   never fits every type vacuously, so assignment to string compiles. Refused would be the other direction: anything assigned to never.

   </details>

## Check your understanding: worked problems
<!-- bite: fab5f8e4-8dfd-4b15-bd4d-b3a5b8a0be9b -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="4f66b12b" answer="9" -->
   Six operations, three special types. any allows 5, unknown allows 0, never allows 4. What is the sum?

   <details><summary>Answer</summary>

   5 + 0 + 4 = 9 permitted operations across the three types, one addition line.

   </details>

2. <!-- q: mcq id="f758b309" -->
   `let heading: "up" | "down" = "north";` The verdict:

   - [x] Refused: north is not a member of the literal union
   - [ ] Compiles: any string fits a string union
   - [ ] Compiles, widened to string
   - [ ] Refused only at run time

   <details><summary>Answer</summary>

   Literal unions admit exactly their members. north is not one, so the assignment is refused.

   </details>

3. <!-- q: gap id="67847702" answers="narrowed" -->
   A value of type `unknown` must be ___ before a property may be read from it.

   <details><summary>Answer</summary>

   Narrowed: a type guard such as typeof refines unknown to a usable type inside its branch.

   </details>

4. <!-- q: exact id="3b39e586" answer="refused" -->
   `Dir` gains a third member `"left"` while the switch handles only up and down. The `const done: never = d` line now: compiles or refused?

   <details><summary>Answer</summary>

   With left unhandled, d is the literal left in the default arm, which is not assignable to never. The alarm names it.

   </details>

## Practice — independent task
<!-- bite: 9e0b5b7e-d312-4c13-9fa1-c81bfc999327 -->

Run the six operations yourself; the picture is your prediction sheet:

1. In `src/orders.ts`, declare one `any`, one `unknown` and one `never` (via a function that returns never), and run the six operations from worked example 1 against the first two. Record each verdict beside the picture's count.
2. Write the `Direction` literal union and try an outsider value. Record the refusal.
3. Write the exhaustive `turn` switch, compile clean, then add `"left"` to `Dir` and record the error line before reverting.

**Done when** your recorded verdicts match the picture's counts (5, 0, and the never assignment rules), the outsider literal refused, and you have seen the exhaustiveness line refuse an unhandled member.

## Tradeoffs, limits and extensions
<!-- bite: 0a1908dc-c466-4977-b93a-33b6193dd0b0 -->

Unions and strict null checks trade a little up-front honesty for the removal of an entire crash family. Every maybe written into a type is an obligation the checker will collect at exactly the places the value is used.

`any` remains available for genuine interop corners ([[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]]'s declaration files exist partly to keep it out), and `never` stays a specialist's tool. The discipline is ordering: `unknown` at borders, concrete unions inside, `any` only where a declaration file says the runtime truly is unchecked.

## Your project so far
<!-- bite: 15a5ee41-1045-44c1-9ee5-5e1694851db3 -->

```text
menu-card/
├── package.json
├── tsconfig.json            ← strict on: null checks active
├── src/
│   ├── menu.ts              ← dishes
│   └── orders.ts            ← Direction union, boundary unknown, never exhaustiveness
└── dist/
    └── orders.js
```

## Before moving on
<!-- bite: 79c9e225-bd65-4cb4-bc62-e8c1bf061ce5 -->

**Done when** you can count what each of `any`, `unknown` and `never` permits, write a literal union that refuses outsiders, and repair a boundary assertion into unknown-plus-guards form.

**Next:** [[languages/14-typescript/07-narrowing-and-control-flow|07 — Narrowing and Control Flow]]. It teaches the guards that turn these promises into usable values inside branches, including the guards that lie.

## Related
<!-- bite: ad80c701-6467-4c77-b273-981b7ef9ab90 -->

- - [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — `typeof null` is `object` there, and [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]] makes that lie cost visible.
- - [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]] — Python's `object` hint and narrowing without a refusing checker.
- - [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] — the shapes these unions combine.

## About this lesson
<!-- bite: dad93ad2-66c8-4240-9c3b-932b4f526976 -->

- **Level:** Intermediate. **Covers:** literal unions and discriminated shapes, strict null checks with the three maybes distinguished, and any against unknown against never by permitted operations.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases2/any_ops equivalent probe was cases/any_ops.ts, cases/unknown_ops.ts refused both probes, cases2/never_return_assign.ts compiled, cases2/any_to_never.ts refused, cases2/exhaustive_default_err.ts refused naming the unhandled member, cases6 six-operation matrix for any/unknown/never). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on unions, strict null checks, any, unknown and never.*
