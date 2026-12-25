---
id: 1bb320d0-dd1c-4e92-8db1-78b937f1d7ef
---

# The Caveats, Collected

**Every caveat in this subject is a place where the checker proves less than the label seems to promise, and collected here each one runs with its repro beside its verdict.**

## Before you start
<!-- bite: 9230e54a-fb88-442b-89b9-516e60eb5570 -->

You need the whole subject so far, especially [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]], [[languages/14-typescript/07-narrowing-and-control-flow|07 — Narrowing and Control Flow]] and [[languages/14-typescript/08-arrays-tuples-and-enums|08 — Arrays, Tuples and Enums]].

After this lesson you will be able to:

- reproduce each caveat from memory: erasure, any, assertions, bivariance, lying guards, tuple push, enum leaks, flag-gated reads
- state the defence for each caveat in one line
- say which caveats are checker limits and which are deliberate trades with named prices
- use this lesson as the checklist before trusting a green compile near a boundary

## What the collected caveats are
<!-- bite: 1c18f3cc-120c-4718-8892-6c56503fcc3d -->

Scattered through twelve lessons, the surprises were met one at a time, each with its probe. Collected here, they form the honest price list of the checker: where labels can be asserted instead of proved, where JavaScript's history reaches through the types, and where a flag you did not turn on is the difference between a promise and a hope.

Read this lesson as an inspection checklist. Each caveat gets its repro, its verdict from the probe run, and its defence in one line. Nothing here is new syntax; everything here is behaviour you have already seen pay out, gathered where a reviewer can find it before signing off a boundary.

## Think of it like this
<!-- bite: e2a4935d-b9a7-41b5-8516-051242d72b62 -->

Think of this lesson as the building surveyor's defect list taped inside the front door. Each entry names a crack already photographed during construction, where it is, how wide, and what holds it honest. The house is sound because the list exists and is read, not because the list is short. Skipping the survey does not remove the cracks.

**Where the picture stops working.** A survey describes one building on one day. This list describes mechanisms: the same cracks reopen in every project that skips the corresponding defence. The list travels; the building does not. That is its whole value, and its limit.

## Where we stopped
<!-- bite: 316d1320-85e9-4e91-837c-a9f73671c74e -->

`menu-card` is fully typed and compiles clean. Today nothing new is built. Each file gains the deliberate breakage from this lesson's repros, run, recorded, and reverted, so the survey entries are your own observations.

## Terms used in this lesson
<!-- bite: 9ba10876-027c-4c9d-b37b-d835049be52c -->

1. **Soundness hole**: A soundness hole is any route by which a value reaches a use without its label having been proved: a cast, an `any`, parsed JSON trusted early. Each is a deliberate trade when taken knowingly.
2. **Bivariance**: Bivariance is parameter checking that runs in both directions at once for method syntax, accepting handlers a stricter property check refuses. It is the checker's known unsound corner for callbacks.
3. **Excess property bypass**: An excess property bypass is routing a fresh literal through a variable, or an assertion, to skip the fresh-literal audit. The typo protection is spent exactly there.
4. **Flag-gated promise**: A flag-gated promise is a safety property that exists only with its compiler flag on: indexed-read undefined under `noUncheckedIndexedAccess`, exact optionality under `exactOptionalPropertyTypes`.
5. **Shallow seal**: A shallow seal is a `Readonly` or `readonly` modifier stopping at one level. Nested mutation through a sealed top level compiles, by construction.

## Step 1: erasure, and the boundary that trusts labels
<!-- bite: c1b9a24a-6e04-4fe1-a141-7ab2e93aa218 -->

Repro: `JSON.parse(text) as { price: number }`, then arithmetic on `price`. Verdict from [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] and re-run: compiles, proves nothing about the body, because the assertion relabelled without inspecting. The same family includes the double cast `as unknown as Shape`, which the probes compiled clean: two assertions, zero evidence.

Defence: receive boundaries as `unknown`, narrow with guards ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]), and treat every assertion site as a reviewed claim with a comment naming its evidence. Assertions are erased along with all types, so nothing at run time remembers the claim was made.

## Step 2: `any` permits, `unknown` waits, `never` empties
<!-- bite: bc1a17f5-0477-4776-88cc-b4e145e24e3d -->

Repro: the six-operation matrix from [[languages/14-typescript/06-unions-literals-and-null|lesson 06]], re-run: `any` accepted five of six (assign to string, property, call, add, index) and refused only assignment to `never`; `unknown` refused all six until narrowed; `never` accepted assignment away, arithmetic, indexing and assignment to itself, refusing property reads and calls.

Defence: `unknown` at every boundary, concrete types inside, `any` confined to declaration files for genuinely untyped code ([[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]]). The non-null assertion `value!` belongs to this entry too: the probes compiled `s!.length` on a possibly-null string, spending the strict check for one character of convenience.

## Step 3: structural surprises, width against excess
<!-- bite: a2e8595c-9673-433f-a2d1-32d64ef13412 -->

Repro: the wide variable assigned to `Dish` compiled, the identical fresh literal refused for the extra property, both with error codes in the probe output. The asymmetry is deliberate and protective, and the bypass is the caveat: store the literal in a variable first and the audit never runs, so a typo'd property sails through as width.

Defence: write fresh literals fresh, let the excess check audit them, and treat routing-around-it as what it is, a decision to spend the typo protection. `satisfies` keeps the audit while preserving the literal's own type; a bare annotation replaces the type; a direct `as` across non-overlapping shapes was itself refused by the probes for insufficient overlap.

## Step 4: bivariance, methods checked loosely
<!-- bite: 2987d73b-aea0-49a9-a280-9a0d81f48501 -->

Repro: an interface method `m(x: Wide)` accepts an implementation taking the narrower shape, while the same handler as a property arrow `(e) => void` refuses under strict function types. Both verdicts ran in the probes and are pictured in [[languages/14-typescript/04-functions-typing|lesson 04]].

Defence: declare callback properties with property syntax when the parameter promise must be strict, and method syntax only where the looseness is understood. The unsoundness is real for event-style handlers: a narrower handler can receive wider events at run time than it declared for.

## Step 5: the lying guards
<!-- bite: 787c99b2-9c7b-4067-8742-1039c7b61c69 -->

Repro one: `typeof value === "object"` keeps `null`, because typeof null is `"object"`; the probes asserted the surviving type held null alongside the object shape until a null test was added. Repro two: `"val" in x` over an optional-`val` union narrows the read to `number | undefined`, not `number`; both assertions ran.

Defence: pair typeof object with an explicit null test, and narrow the property value itself when the value, not the key, is what must be present. Type predicates ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]) are believed absolutely, so a predicate your body does not prove is a manufactured lie.

## Step 6: tuples, labels and enums leaking
<!-- bite: 87f43765-0a0f-4f40-af77-6cdbc23b25de -->

Repro one: `tag.push("spicy")` and `tag.push(2)` compiled on a length-2 tuple, growing the runtime array, while `tag[2]` refused and `tag.push(true)` refused; `readonly` tuples refused push entirely. Repro two: `home.lat` on a labelled tuple refused; labels document, indexes access. Repro three: a `number` variable assigned into a numeric enum compiled, an outsider literal `5` refused, and a plain string refused against a string enum.

Defence: readonly tuples where length matters, index reads on labelled tuples, literal unions for closed data sets ([[languages/14-typescript/08-arrays-tuples-and-enums|lesson 08]]'s decision). Record reads belong here too: `Record<string, number>` read at a missing key compiled as `number` under default flags.

## Step 7: flag-gated promises and shallow seals
<!-- bite: 1e8e1789-d991-4c77-89fe-1f8cb5511d0b -->

Repro one: `arr[0]` assigned to `number` compiled under plain strict and refused under `noUncheckedIndexedAccess` with `number | undefined`, both probed. Repro two: `{ a: undefined }` assigned to `{ a?: string }` compiled by default and refused under `exactOptionalPropertyTypes`, both probed. Repro three: `Readonly` refused the outer assignment and accepted the inner mutation, both probed.

Defence: turn the flags on deliberately ([[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]) and price the guards they demand, apply `Readonly` level by level where depth is a rule, and never describe a default-flag compile as if the flagged promises held.

## Step 8: inference silences and class islands
<!-- bite: edd07f0d-e6ec-4668-a372-3f9b70e860e7 -->

Repro one: `first([])` returned plain `undefined` with T settled to `never`, and `wrap([])` carried `never[]`; silence is a settlement, not an error. Repro two: a plain object assigned to a private-field class refused naming the private property, the nominal island, while the same object against a private-free interface shape compiled by width.

Defence: state type arguments explicitly for empty starts, and choose interfaces against private-field classes by whether the nominal refusal is the invariant you want. Parameter-property `private` fields are erased ([[languages/14-typescript/10-classes-typing|lesson 10]]), so runtime privacy needs the native hash-field syntax.

## Worked example 1: the assertion boundary, priced
<!-- bite: 0f5b2e28-4696-4fe5-b990-f98ce53333e3 -->

**What we know.** Two boundary lines: the direct assertion from JSON, and the double cast `as unknown as Shape`, each followed by a use.

One line at a time. The direct assertion relabels `any` from JSON.parse; the arithmetic compiles against the label. The double cast passes through `unknown` without a single guard; the probes compiled it and the assignment out of it. Neither line inspects a value.

**Answer: both compile, both prove nothing, and the second proves it at greater length.** The defence line is the same for both: `unknown` in, guards inside, arithmetic only on narrowed values.

## Worked example 2: three flag settings, three verdicts
<!-- bite: 161ef5a6-5c66-4af4-870e-4a06a1f464fb -->

**What we know.** The read `arr[0]` assigned to `number`; the value `{ a: undefined }` against `{ a?: string }`; and a Record missing-key read assigned to `number`.

One at a time, default flags first. The bracket read compiles as `number`. The explicit undefined fits the optional property. The Record read types as `number`. Now the flags: `noUncheckedIndexedAccess` makes all three reads or values gain `undefined` and refuse the plain assignments. `exactOptionalPropertyTypes` refuses the explicit undefined alone.

**Answer: defaults promise less than the flagged settings, and the probes ran every cell of that table.**

## Worked example 3: the tuple, the enum, the guard, collected
<!-- bite: 96117e31-44c5-40b0-a57c-e50899954c64 -->

**What we know.** One tuple pushing past its length, one number variable entering a numeric enum, one typeof-object branch holding null.

One at a time. The tuple grew to length 3 in the runtime while its type kept saying 2, and index 2 refused. The number variable entered the enum while literal 5 refused. The typeof branch kept null until a null test removed it.

**Answer: three different mechanisms (method signatures, enum assignability, typeof history), one pattern: the label was believed where the mechanism never checked.**

## Seeing the picture
<!-- bite: 6ef0c1fc-df75-48c7-8bae-42b9a9fe82f7 -->

Look at the counts again as the summary they are. Caveat two of this lesson is this picture, and the other caveats are its company.

![Six exact operations run through tsc under strict mode for a value of type any, unknown and never: any permits 5 of 6, unknown permits 0 of 6 until narrowed, and never permits 4 of 6.](images/ts-any-unknown-never.svg)

## The TypeScript in this lesson
<!-- bite: dcee8af8-48cc-434c-a02f-1fd4a0d4bbd1 -->

1. `JSON.parse(text) as Shape` — compiles, relabels, inspects nothing; erasure removes the evidence too.
2. `value as unknown as Shape` — the double cast compiles: two assertions, zero guards, zero proof.
3. `const checked = value!;` — the non-null assertion compiles and spends the strict promise.
4. `tag.push("spicy")` on a length-2 tuple — compiles and grows the array past its type.
5. `let e: NumDir = someNumber;` — compiles: the numeric enum leak, variables only.
6. `arr[0]` to `number` — compiles by default, refused with `noUncheckedIndexedAccess` on.

## Common pitfalls and traps
<!-- bite: d87f5901-67cd-4502-a9f5-3a4e54c298e0 -->

1. **Treating this lesson as pessimism.** Every entry pairs a repro with a defence that costs a line or a flag. The caveats are priced, not fatal.
2. **Fixing one caveat and inheriting the others.** Turning on strict flags does not close assertions; guarding boundaries does not stop tuple push. Run the checklist whole.
3. **Believing erased means enforced somewhere.** Types, modifiers and assertions all vanish at emit. Run-time enforcement is a separate, deliberate layer.
4. **Routing literals through variables to dodge audits.** The excess check bypass is a decision to spend typo protection. Make it knowingly or not at all.
5. **Assuming lessons' probes were one-off.** Each entry names its probe file in About this lesson; the mechanisms are language behaviour, reproducible in any strict project.
6. **Skipping the survey on a familiar codebase.** Familiarity is exactly where labels get trusted at boundaries. The checklist is fastest before the incident.

## Check your understanding
<!-- bite: 20bfaead-c139-46f2-9d83-cd65c113479b -->

Try each one before you open the answer.

1. <!-- q: mcq id="9deae604" -->
   Caveat: `JSON.parse(text) as { price: number }` compiles and then arithmetic on price compiles. What was proved?

   - [x] Nothing about the body: the assertion relabelled without inspecting
   - [ ] That price is a number in the JSON text
   - [ ] That the JSON was valid
   - [ ] That price is present in the object

   <details><summary>Answer</summary>

   Assertions change labels only. The checker never sees inside the text, so the compile proves label consistency, not body facts.

   </details>

2. <!-- q: exact id="cb4f1b6a" answer="9" -->
   The six-operation matrix: any permits 5, unknown permits 0, never permits 4. Sum?

   <details><summary>Answer</summary>

   5 + 0 + 4 = 9. Each count came from running the six operations individually.

   </details>

3. <!-- q: gap id="8a1459a1" answers="bivariantly" -->
   Method syntax in interfaces is checked ___: narrower handler parameters are accepted where property syntax refuses them.

   <details><summary>Answer</summary>

   Bivariantly: method parameters are checked in both directions, the known unsound corner for callbacks.

   </details>

4. <!-- q: open id="e9f8d8a0" -->
   State the defence for the typeof-object guard and for the optional-property in guard, one line each.

   <details><summary>Answer</summary>

   Model answer: Pair typeof object with an explicit null test, because typeof null is object. For an optional property, narrow the property value itself, because in proves the key, not a usable value.

   </details>

5. <!-- q: mcq id="463ec66a" -->
   A length-2 tuple after `push("spicy")` and `push(2)`: compile verdicts and runtime length:

   - [x] Both compile; runtime length 4 while the type says 2
   - [ ] Both refuse; length stays 2
   - [ ] First compiles, second refuses; length 3
   - [ ] Both compile; the type grows to length 4

   <details><summary>Answer</summary>

   push accepts any element type, so both appends compile and the runtime array outgrows the declared tuple length.

   </details>

6. <!-- q: exact id="9296a47c" answer="undefined" -->
   Under `noUncheckedIndexedAccess`, `arr[0]` on a number array gains which union member?

   <details><summary>Answer</summary>

   The flag adds undefined to indexed reads, because the slot may not exist. The assignment to plain number then refuses.

   </details>

## Check your understanding: worked problems
<!-- bite: f0788571-3c7e-4603-9ce2-57c3e50c100e -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="84afa57e" answer="0" -->
   A fresh literal bypasses the excess check by passing through a variable. How many properties does the audit then examine?

   <details><summary>Answer</summary>

   Variables are checked by width subtyping, not audited property by property. Zero excess-audit examinations.

   </details>

2. <!-- q: mcq id="449bc6aa" -->
   `let e: NumDir = 5;` with members 0 and 1. Verdict from the enum probes:

   - [x] Refused: outsider literals do not fit a numeric enum
   - [ ] Compiles: any number fits
   - [ ] Compiles and widens to number
   - [ ] Refused only at run time

   <details><summary>Answer</summary>

   Literal 5 is not a member and refuses. The leak is specific to number variables, which the probes compiled freely.

   </details>

3. <!-- q: gap id="5df0b627" answers="permits|allows" -->
   A `Readonly` seal over a nested config refuses the outer assignment and ___ the inner mutation.

   <details><summary>Answer</summary>

   Permits: the seal is one level deep, and the probes accepted the inner assignment.

   </details>

4. <!-- q: exact id="8ca14daa" answer="1" -->
   `first([])` returns a value whose type is plain undefined, T having settled to never. How many union members remain in the return type?

   <details><summary>Answer</summary>

   never adds no value to a union, so T | undefined collapses. One member remains: undefined.

   </details>

## Practice — independent task
<!-- bite: 1b2788cf-a722-434f-8e40-4c2e50381b90 -->

Reproduce three entries yourself, then revert each:

1. Write the JSON assertion boundary and the double cast, compile both clean, and write one sentence each on what was not proved.
2. Grow a length-2 tuple with two pushes, print its runtime length, then seal it readonly and record the push refusals.
3. Run the flagged pair: `arr[0]` to a plain number and `{ a: undefined }` to an optional property, first with defaults, then with `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` on the command line.

**Done when** your notes hold three reproduced caveats with verdicts, the tuple length disagreement printed from your own run, and the flagged-versus-default table filled from your own compiler output.

## Tradeoffs, limits and extensions
<!-- bite: 7dce5bc9-c005-4fee-9319-1141c0837a98 -->

Collected, the caveats draw the checker's true boundary: it proves label consistency everywhere, and reality nowhere, with deliberate gaps (assertions, any, bivariance) where JavaScript's history or interop demanded them.

The practical consequence is a review habit, not despair: boundaries get guards, flags get chosen deliberately, and every assertion is a reviewed claim. A codebase that runs this checklist has not eliminated the holes; it has priced and fenced them, which is what sound engineering with a gradual checker looks like.

## Your project so far
<!-- bite: 1823e38b-d311-4079-b6cb-60b3a97baf34 -->

```text
menu-card/
├── package.json
├── tsconfig.json            ← flags discussed, defaults recorded
├── src/
│   ├── menu.ts              ← caveat repros added, compiled, reverted
│   ├── orders.ts
│   └── prices.ts
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 1972c507-16f8-4dfb-a271-570a849d05cd -->

**Done when** you can reproduce and defend against each caveat in this lesson from memory, and you have run at least three of the repros with your own compiler.

**Next:** [[languages/14-typescript/14-modules-types-and-declaration-files|14 — Modules, Types and Declaration Files]]. It types the boundary with untyped JavaScript the honest way: a declaration file beside the code it describes.

## Related
<!-- bite: 02324614-b3e5-4768-a8d7-3afc24453eb0 -->

- - [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules, ESM and CJS]] — the module runtime declaration files describe.
- - [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]] — the any, unknown and never matrix collected here.
- - [[languages/14-typescript/15-tooling-emit-and-testing|15 — Tooling, Emit and Testing]] — the flags that close the flag-gated entries.

## About this lesson
<!-- bite: 94b259a8-3d16-4738-bc6c-43ae8c8c3d21 -->

- **Level:** Intermediate → Advanced. **Covers:** every caveat of the subject collected with repro and defence: erasure and assertions, any against unknown against never, width against excess, bivariance, lying guards, tuple push, enum leaks, flag-gated reads, shallow seals, inference silence and the nominal island.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases6 six-operation matrix, cases/width_fresh.ts, cases/bivariance_method.ts plus strict_fn_property.ts, cases2/in_optional_type.ts, cases/tuple_push.ts, cases3 enum probes, cases2/exact_optional_flag.ts and noUnchecked_flag.ts, cases7 readonly_shallow pair, double_cast_unknown.ts, nonnull_assert.ts and record_missing_flagged.ts). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the probe runs of [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] to [[languages/14-typescript/12-conditional-types-and-infer|lesson 12]], collected; no new behaviour is claimed here.*
