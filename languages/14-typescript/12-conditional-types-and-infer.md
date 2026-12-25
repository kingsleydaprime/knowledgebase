---
id: 895711d9-0162-4638-bcb4-0a4a9bbdb4a2
---

# Conditional Types and infer

**A conditional type chooses one of two types by testing whether its input extends a pattern, and `infer` names the piece of the input that matched the pattern's hole.**

## Before you start
<!-- bite: f4cf4df3-d461-44ce-875f-242a2fec15bf -->

You need [[languages/14-typescript/11-utility-types-and-mapped-types|11 — Utility Types and Mapped Types]] and generics from [[languages/14-typescript/09-generics|09 — Generics]].

After this lesson you will be able to:

- write a conditional type and evaluate it one line at a time for a given input
- use `infer` to extract an element, return or awaited type by pattern
- state the distribution rule for naked type parameters over unions
- build NonNullable-style filtering and spot the empty-input collapse

## What a conditional type is
<!-- bite: 8f895abd-c788-4b90-9083-6824e1435a9d -->

A conditional type is a type-level if: `T extends Pattern ? YesShape : NoShape`. Testing an input against a pattern settles which branch becomes the result. The pattern may contain holes marked `infer U`, and `infer` binds the hole to whatever part of the input filled it, so the branch can work with the extracted piece.

Applied to a naked type parameter, the conditional distributes: for `T` a union, the whole conditional runs per member, and the results union together. That single rule explains both the power (per-member filtering) and the surprises (an empty input collapsing to `never`) that this lesson traces.

## Think of it like this
<!-- bite: 52f19c03-2226-4fea-8d84-86527cc0de8d -->

Think of a conditional type as a customs desk with a template drawn on the counter. Held one item at a time against the template: if it fits the drawn outline, it goes to the green lane for inspection by part; if not, it goes to the red lane unopened. `infer` names the part of the item that matched the outline's window. Items arriving in a mixed crate are checked one by one, never as a crate.

**Where the picture stops working.** Customs lanes are chosen per item by an officer. Distribution is mechanical per union member, including members a reader might expect to be judged as a group. The crate metaphor stops exactly there: there is no crate-level judgement, only member-by-member lanes.

## Where we stopped
<!-- bite: f42b52a9-3acb-4836-b5cc-769c442d39be -->

`src/prices.ts` gains `ElemOf` to read element kinds without a call, a hand-rolled return-type extractor, and a `Present<T>` filter that drops null and undefined, each built line by line before the built-ins are named.

## Terms used in this lesson
<!-- bite: 63a6b62a-eec7-470c-b4fb-8e0f2ad65408 -->

1. **Conditional type**: A conditional type is a type-level branch, `T extends P ? A : B`, choosing `A` when the input fits the pattern and `B` otherwise. It is also called a conditional type alias when named.
2. `infer`**: `infer U` inside a pattern declares U as a hole bound to the matching piece of the input. The name is local to the branch that uses it.
3. **Distribution**: Distribution is a naked type parameter in a conditional being tested member by member over a union, recombining the per-member results as a union.
4. **Naked type parameter**: A naked type parameter is one standing alone in the extends test, not wrapped in a tuple or array. Only naked parameters distribute.
5. **NonNullable**: `NonNullable<T>` is the built-in removing `null` and `undefined` from T by distribution: each member is tested and the nullish ones fall to `never`.
6. **ReturnType**: `ReturnType<F>` extracts a function type's return kind through `infer`. This lesson builds it by hand.

## Step 1: evaluate ElemOf one line at a time
<!-- bite: f58d06fb-953f-4d2b-8024-0f0a356e38ee -->

The element extractor states its pattern with a hole:

```ts
type ElemOf<T> = T extends readonly (infer U)[] ? U : never;
type A = ElemOf<string[]>;
type B = ElemOf<number>;
```

Evaluate `A` one line at a time. Take `T` as `string[]`. Test it against `readonly (infer U)[]`. It matches, with the hole `U` bound to `string`. Take the true branch: `U`, which is `string`. Evaluate `B`: `number` does not match an array pattern, so take the false branch, `never`. The probes asserted both outcomes exactly.

**Done when** you can narrate both evaluations, naming the hole binding on the matching line.

## Step 2: distribution over unions, member by member
<!-- bite: 6b8f07a5-883f-4cb0-a907-05aa16903afe -->

Wrap the input in nothing and the conditional distributes:

```ts
type Wrap<T> = T extends string ? { s: T } : { n: T };
type W = Wrap<string | number>;
```

One line at a time. `T` is naked in the test, so the union splits. Member `string` matches: `{ s: string }`. Member `number` fails: `{ n: number }`. Recombine: `{ s: string } | { n: number }`. The probes asserted that exact union. Wrap the parameter as `[T]` in the test and distribution switches off, judging the union as one input instead.

## Step 3: infer in a function pattern, the return extractor
<!-- bite: ade3893c-738a-4d1e-b31e-1bfcf07ba8a3 -->

Functions match a callable pattern, and the hole binds the return kind:

```ts
type RetOf<T> = T extends (...args: never[]) => infer R ? R : never;
function sample(): number { return 1; }
type R = RetOf<typeof sample>;
```

Trace it. `typeof sample` is `() => number`. It matches the callable pattern. The hole `R` binds to `number`. The result is `number`, which the probes assigned and compiled. This is `ReturnType` built by hand; the pattern's argument side, `never[]`, accepts functions of any parameters, which is the trick worth stealing.

## Step 4: filtering nullish members with distribution
<!-- bite: 2648a14e-27fd-4e95-821d-77042df8c882 -->

NonNullable-by-hand drops the empty members:

```ts
type Present<T> = T extends null | undefined ? never : T;
type P = Present<string | null | undefined>;
```

Member by member: `string` fails the nullish test and survives as `string`. `null` matches and becomes `never`. `undefined` likewise. Recombine, and `never` members vanish from a union, leaving `string`. The probes compiled the built-in `NonNullable` twin assigning a string into it. Distribution is doing the filtering; a non-distributing version would judge the whole union at once and keep it whole.

## Step 5: where conditional meets mapped, briefly
<!-- bite: 9add1dc5-61d4-460a-bdad-f4049c4a3b4d -->

The two machines compose: `Partial` from [[languages/14-typescript/11-utility-types-and-mapped-types|lesson 11]] decides optionality per key, and a conditional inside the mapped clause can decide per key type, making only the string keys optional, for instance. The recipe is one conditional per copied property, evaluated exactly as Step 1 taught. [[languages/14-typescript/13-the-caveats-collected|Lesson 13]] collects the failure mode when the naked parameter is accidentally wrapped or unwrapped.

## Worked example 1: ElemOf on three inputs
<!-- bite: e4a6879c-0fd7-4583-a854-39d4d401c085 -->

**What we know.** `ElemOf<T> = T extends readonly (infer U)[] ? U : never`, tested on `string[]`, on `number`, and on `[]`.

One line at a time. `string[]` matches the pattern with U as string, result `string`. `number` fails the pattern, result `never`. For `[]`, the element kind is `never` from [[languages/14-typescript/09-generics|lesson 09]], the pattern matches with U as `never`, result `never`.

**Answer: `string`, `never`, `never`, in that order, and the picture beside this lesson draws the three lanes.**

## Worked example 2: distribution recombined
<!-- bite: f5c4946e-0deb-4395-8b66-6ae5a60982d2 -->

**What we know.** `Wrap<T>` from Step 2 applied to `string | number`.

One operation at a time. Split the union into its two members. Test member one, `string`: matches, branch yields `{ s: string }`. Test member two, `number`: fails, branch yields `{ n: number }`. Union the two results.

**Answer: `{ s: string } | { n: number }`. The union surprised nobody who distributed first; judged as a whole, the input would have failed the string test and produced one branch only.**

## Worked example 3: Present filtering a maybe
<!-- bite: ddece6e7-de5d-47ce-89ba-2c0a4f3bf7f4 -->

**What we know.** `Present<string | null | undefined>` from Step 4.

One member at a time. `string` goes to the else branch and survives. `null` goes to the then branch, `never`. `undefined` likewise, `never`. Recombine: `string | never | never`, which simplifies to `string`, since never members add nothing.

**Answer: plain `string`. That is NonNullable, built from one conditional and the distribution rule, and the probes compiled the built-in equivalent.**

## Seeing the picture
<!-- bite: fda85756-0ac4-4ff8-807e-350c4cb16000 -->

Look at the three lanes. Matching binds the hole; failing falls to the else branch; the empty input matches with an empty binding.

![The conditional type Elem tested against three inputs one line at a time: a string array matches with U as string, a plain number fails so the result is never, and an empty array gives never.](images/ts-conditional-infer.svg)

## The TypeScript in this lesson
<!-- bite: a33c0bd7-53d6-47c1-bc41-431b0dcd2eb2 -->

1. `type ElemOf<T> = T extends readonly (infer U)[] ? U : never` — extract the element kind by pattern.
2. `T extends string ? { s: T } : { n: T }` over `string | number` — distribution yields a union of both shapes.
3. `T extends (...args: never[]) => infer R ? R : never` — ReturnType by hand, any parameters accepted.
4. `T extends null | undefined ? never : T` — NonNullable by hand, per-member filtering.
5. `[T] extends [Pattern]` — wrapping suppresses distribution, judging the union as one input.
6. `infer` binds only inside its branch — the hole's name has no life outside the conditional.

## Common pitfalls and traps
<!-- bite: 1edff632-c6ca-474e-98ce-d857bba0485d -->

1. **Wrapping the parameter by accident and losing distribution.** `[T] extends [string]` judges the union whole. Wrap only when whole-union judgement is the intent.
2. **Forgetting never members vanish in recombined unions.** A filtered member becomes `never`, which adds nothing. Design branches knowing the recombination.
3. **Expecting `infer` to bind across branches.** The hole is named inside the true branch only. Reaching for it in the else branch is a scope error with a confusing message.
4. **Writing array patterns that reject readonly inputs.** `T extends U[]` refuses readonly arrays. The `readonly (infer U)[]` spelling accepts both, as Step 1 used.
5. **Describing conditional types as run-time branches.** They choose types at compile time and emit nothing. No value is ever inspected by them at run time.
6. **Hand-rolling ReturnType where the built-in exists.** Build it once to learn the pattern, then use the name. Patterns are for new shapes, not for re-deriving the library.

## Check your understanding
<!-- bite: 0727f518-e40f-479a-946c-5030a7f2c460 -->

Try each one before you open the answer.

1. <!-- q: mcq id="84bee694" -->
   `ElemOf<string[]>` where ElemOf uses `T extends readonly (infer U)[] ? U : never`. The result:

   - [x] `string`
   - [ ] `string[]`
   - [ ] `never`
   - [ ] `unknown`

   <details><summary>Answer</summary>

   The array matches the pattern, the hole U binds to string, and the true branch returns U.

   </details>

2. <!-- q: exact id="81dff1a0" answer="never" -->
   `ElemOf<number>`: the pattern fails, so the result is which type?

   <details><summary>Answer</summary>

   A non-array input takes the else branch, which is written as never.

   </details>

3. <!-- q: gap id="2569b069" answers="distributes" -->
   A naked type parameter in a conditional ___ over union members, recombining per-member results.

   <details><summary>Answer</summary>

   Distributes: each member is tested alone, and the results union back together.

   </details>

4. <!-- q: open id="5bf35552" -->
   Why does `[T] extends [Pattern]` not distribute?

   <details><summary>Answer</summary>

   Model answer: Wrapping the parameter in a tuple makes the test compare the whole union as one input. Distribution is defined only for a naked parameter standing alone in the extends position.

   </details>

5. <!-- q: mcq id="dc7046d0" -->
   `Present<string | null | undefined>` with Present filtering nullish members to never. The result:

   - [x] `string`
   - [ ] `string | null | undefined` unchanged
   - [ ] `never`
   - [ ] `string | undefined`

   <details><summary>Answer</summary>

   Per member: string survives, null and undefined become never and vanish on recombination, leaving plain string.

   </details>

6. <!-- q: exact id="04e129d4" answer="1" -->
   In `(infer U)[]`, how many holes does the pattern declare for the element kind?

   <details><summary>Answer</summary>

   Exactly one hole, U, bound to the element kind when the pattern matches. One hole.

   </details>

## Check your understanding: worked problems
<!-- bite: 8a0e29d4-d1ec-44c1-91b5-55187b2374e8 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: mcq id="07eb0511" -->
   `Wrap<string | number>` with Wrap distributing. The result is:

   - [x] `{ s: string } | { n: number }`
   - [ ] `{ n: string | number }` alone
   - [ ] `{ s: string | number }` alone
   - [ ] `never`

   <details><summary>Answer</summary>

   Each member takes its own branch: string to the s shape, number to the n shape, recombined as a union.

   </details>

2. <!-- q: exact id="101ed512" answer="number" -->
   `RetOf` applied to a function returning number. The extracted type is:

   <details><summary>Answer</summary>

   The callable pattern matches with the hole bound to the return kind, number.

   </details>

3. <!-- q: gap id="12d66bc7" answers="never" -->
   The empty-array input to ElemOf yields `never` because its element kind is ___.

   <details><summary>Answer</summary>

   Never: the empty array carries no element information, settled to never back in [[languages/14-typescript/09-generics|lesson 09]].

   </details>

4. <!-- q: exact id="32893ea8" answer="3" -->
   A union of 3 members passes through a distributing conditional. How many per-member tests run?

   <details><summary>Answer</summary>

   Distribution tests each member alone: three members, three tests, one line each.

   </details>

## Practice — independent task
<!-- bite: 2305b98f-d68f-4874-ad2d-c90dfec72294 -->

Evaluate three conditionals on paper before compiling:

1. Write `ElemOf` and evaluate it on `string[]`, on `number`, and on `[]` in comments, predicting each result. Compile assignments that prove or refuse each prediction.
2. Write `Wrap`, distribute it over `string | number`, and assign a value of the predicted union shape to it.
3. Build `Present` by hand and remove `null` and `undefined` from a maybe-string. Compare with the built-in NonNullable on the same input.

**Done when** all three predictions match the checker, including the empty-array never, the distributed Wrap union, and the Present filter leaving plain `string`.

## Tradeoffs, limits and extensions
<!-- bite: ab575114-e9b4-4013-b67f-9ed08bf8a096 -->

Conditional types trade readability for pattern power: a six-line conditional can replace a page of overloads, at the cost of every reader evaluating it mentally, member by member. Reserve them for extraction and filtering shapes that recur, and name them well.

Distribution is the sharpest edge: the same alias filters a union or judges it whole depending on one pair of brackets. When a result surprises you, the first question is whether the parameter was naked, and the second is which branch the empty members fell into.

## Your project so far
<!-- bite: 236a19ab-7d1f-48a2-b468-1604f5b53268 -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts
│   ├── orders.ts
│   └── prices.ts            ← ElemOf, RetOf, Present, built by hand
└── dist/
    └── prices.js            ← conditional types emit nothing
```

## Before moving on
<!-- bite: 3f6e6ccf-850e-448d-8258-4aebd2ea75dd -->

**Done when** you can evaluate a conditional with `infer` for any input in this lesson, predict its distribution over a union, and say why wrapping the parameter changes the answer.

**Next:** [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]]. It re-runs every surprise from the subject so far in one place, each with its repro and verdict.

## Related
<!-- bite: 026891b1-7123-4f67-8284-229598ed394c -->

- - [[languages/14-typescript/09-generics|09 — Generics]] — type variables settled by argument candidates, the sibling mechanism.
- - [[languages/14-typescript/11-utility-types-and-mapped-types|11 — Utility Types and Mapped Types]] — the copied shapes conditionals can refine per key.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — distribution and wrapping collected as repros.

## About this lesson
<!-- bite: ed5f2ab4-f902-4d46-aafa-3b1a3cf5435c -->

- **Level:** Advanced. **Covers:** conditional types evaluated line by line, infer extraction for elements and returns, distribution over unions, naked against wrapped parameters, and NonNullable by hand.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/conditional.ts and cases4/conditional_infer.ts compiled with the asserted branches, cases4/conditional_distrib.ts asserted the distributed union, cases7/infer_return.ts and nonnullable.ts compiled, cases2/guard_function.ts confirmed predicates from [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on conditional types, infer and distributive conditional types.*
