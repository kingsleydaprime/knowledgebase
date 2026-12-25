---
id: 645571a8-5c83-4be4-9f21-20d96a39451f
---

# Practice Exercises

**These exercises make you predict, then repair, then design: every verdict is checkable with your own `tsc` before the solutions lesson is opened.**

## Before you start
<!-- bite: 215d69d7-ff92-4218-8470-cb611ab75541 -->

You need the whole subject, [[languages/14-typescript/00-introduction|lesson 00]] to [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]], with `menu-card` compiling. Keep [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] open beside you; several exercises live there.

After this lesson you will be able to:

- predict checker verdicts for fresh code before compiling, and score the predictions
- repair refused code by narrowing, widening or flagging, never by blanket assertion
- design a small typed order module from a prose spec, caveats priced in advance
- type an untyped helper's contract and defend each declaration line

## What these exercises are
<!-- bite: 8061db8a-9eae-4802-ae23-02d569b7449a -->

Each exercise follows the subject's rhythm: prediction first, with the surviving type or verdict written down; then the compiler; then the repair, chosen from narrowing, honest widening, a flag, or a stated trade. The solutions lesson works every one of them in full, so attempting first is what makes the solutions teach rather than merely confirm.

The exercises escalate deliberately. The first set is verdict prediction on code in the shapes you have met. The middle set is repair: real refusals with several plausible fixes, only some honest. The last set is design: a module specified in prose, yours to shape.

## Think of it like this
<!-- bite: 33e37915-bcb1-4cdf-bd82-5e7a7c1c89d0 -->

Think of these exercises as a driving test route through streets you have walked with an instructor. The route is known, the manoeuvres are practised, and the examiner's silence is the new part. Every junction asks the same question the other lessons asked, except now without the narration that carried you through it.

**Where the picture stops working.** Real junctions do not come with a solutions lesson afterwards. Here the answers are deliberately published, one lesson later, because the point is calibration: discovering which predictions were wrong, and why, is the learning. The metaphor stops at publication, which is the design.

## Where we stopped
<!-- bite: 2149980e-0e01-40da-84f2-ac1db9584fbd -->

`menu-card` compiles with both strictness flags on and its test suite passing. A scratch folder `exercises/` beside the sources collects today's attempts, each in its own numbered file so refusals stay attributable.

## Terms used in this lesson
<!-- bite: 89c3f5a6-e478-425b-ac96-2ef7269e0800 -->

1. **Prediction**: A prediction is a verdict or surviving type written before compiling. Unwritten predictions are not scored, and unscored practice teaches little.
2. **Repair**: A repair is the minimal honest change that makes refused code compile: a guard, a widened type, a stated flag. An assertion is a repair only where its evidence is stated.
3. **Design spec**: A design spec is prose stating what must be accepted, refused and priced. Your types are the design; the checker is its first reviewer.
4. **Calibration**: Calibration is the match rate between predictions and verdicts over a set. The exercises are scored on calibration first, correctness second.

## Step 1: set up the scratch folder
<!-- bite: 0006d28d-a69e-45dc-b58d-5dfd4ddbb86e -->

Create `exercises/` beside `src/`, excluded from the emitted build or included only for checking, with one file per exercise numbered `ex01.ts` upward. The point of separate files: each refusal names its file, and your prediction sheet references it.

## Step 2: the prediction sheet rule
<!-- bite: 4fb306f8-286a-42e7-9c89-ffa41ffc746e -->

For every exercise, write three lines before compiling: the verdict you expect, the type or error text you expect if refused, and the repair you will apply if wrong. Compile, score each line, and only then read on. The solutions lesson assumes the sheet exists.

## Step 3: work in sets, in order
<!-- bite: b0b450b4-8ec4-4378-bd98-63eb9b86f989 -->

Set A predicts on fresh variants of met shapes. Set B repairs refusals, choosing among narrowing, widening, flagging and asserting-with-evidence. Set C designs the order module and the helper contract from prose. Do not open the solutions lesson until every exercise has a scored sheet; Set C at least must be attempted in full, however imperfect.

## Step 4: the Done when discipline
<!-- bite: f6537d84-ab37-4673-b146-575bd50af3d5 -->

Each exercise ends when its sheet is scored and its repair compiles, or when you have written the exact point of confusion in the margin for the solutions lesson to answer. A stuck exercise with a written confusion is a completed exercise; an untouched one is not.

## Worked example 1: a specimen prediction, scored
<!-- bite: 9bfc6f83-c5e6-45e1-9c16-a3b852412940 -->

**What we know.** Exercise A1's shape in miniature: a `string | null` read, unguarded, under strict.

Predict before compiling: refused, message naming possibly-null on the read. Type the specimen, compile, score: verdict line correct, message line correct in substance. Repair by narrowing, compile clean, score the repair line correct.

**Answer: a fully scored specimen takes under two minutes when the prediction is written first. That pace is the exercise design.**

## Worked example 2: choosing the honest repair
<!-- bite: b63aa1f8-81a6-48ca-a005-70f6728a6526 -->

**What we know.** An indexed read refuses under `noUncheckedIndexedAccess` ([[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] flagged). Three candidate repairs: non-null assertion, guard the length, default with `?? 0`.

Score each against the domain. The assertion spends the flag's promise silently. The default invents a price where none exists. The guard asks the array whether the slot exists: honest, and it narrows for all later code in the branch.

**Answer: guard first; default only where a invented value is a stated business rule; assertion only with evidence written beside it.**

## Worked example 3: reading a design spec for its types
<!-- bite: ff73c599-c869-46be-819e-606ff28de3be -->

**What we know.** Set C's spec begins: orders are dine-in or takeaway; a takeaway never carries a table; draft prices may be absent, published prices never.

Translate line by line. The first sentence is a discriminated union on a `kind` tag. The second is the tag selecting a shape without the property. The third is `Partial<Dish>` for drafts against `Dish` published, with the transition a `Required` moment.

**Answer: union, tag, Partial against required, decided before any code. The worked translation is the exercise's first half.**

## Seeing the picture
<!-- bite: fa99c3ab-e21f-40f4-8e19-d71da472b87d -->

Look at the eight files. The exercises add a scratch folder beside them, and the solutions lesson leaves the project exactly as it found it.

![The course project map showing eight files at the end of the subject: a package file and a configuration file, four source files, an untyped helper with its declaration file, and one test file.](images/ts-project-map.svg)

## The TypeScript in this lesson
<!-- bite: f6a3b76d-90a1-42ab-8151-1029eabbf9f4 -->

1. Set A predicts verdicts on the shapes of [[languages/14-typescript/03-basic-types-and-inference|lesson 03]] to [[languages/14-typescript/08-arrays-tuples-and-enums|lesson 08]]: widening, excess properties, narrowing survivors.
2. Set B repairs refusals from [[languages/14-typescript/06-unions-literals-and-null|lesson 06]], [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]] and [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]: guards, widenings, and the two flagged options.
3. Set C designs from prose: one discriminated order union, one declaration file, flagged config.
4. Every exercise scores prediction, message, and repair lines before the solutions lesson opens.
5. `first([])`-style silences, tuple pushes and enum leaks appear as prediction items, collected in [[languages/14-typescript/13-the-caveats-collected|lesson 13]].
6. The scratch `exercises/` folder keeps each refusal attributable to its exercise number.

## Common pitfalls and traps
<!-- bite: c9b245e6-2127-4ffe-8cc6-ca4f3d84d528 -->

1. **Reading solutions as you go.** The calibration is the exercise. Peeking converts prediction into recognition and spends the whole set.
2. **Skipping the written prediction.** Verdicts felt after the fact teach nothing; the sheet is the instrument of the practice.
3. **Repairing everything with assertions.** Each assertion must carry its evidence in a comment, or it is scored wrong by the solutions lesson's rule.
4. **Designing Set C from code instead of prose.** Translate the spec into types on paper first; code written before the translation re-litigates it line by line.
5. **Leaving exercises in the project build.** Scratch files that refuse will poison later compiles. Keep them separate or checking-only.
6. **Counting only compiles as success.** A correct compile with a wrong prediction is a calibration miss worth more than a clean sheet.

## Check your understanding
<!-- bite: e9d9d581-b065-4a85-a8ee-32c1684a704d -->

Try each one before you open the answer.

1. <!-- q: mcq id="75a1b3e4" -->
   What is scored first in these exercises?

   - [x] Calibration: prediction against verdict, line by line
   - [ ] Compile cleanliness alone
   - [ ] Speed of completion
   - [ ] Code style against a linter

   <details><summary>Answer</summary>

   The prediction sheet is the instrument. Correct predictions with written reasoning are the skill; a compiling file reached by trial teaches less.

   </details>

2. <!-- q: exact id="66cd18d8" answer="2" -->
   A prediction says: refused, possibly-null read. The compiler agrees. How many of the sheet's three lines just scored?

   <details><summary>Answer</summary>

   Verdict and expected message were written and matched. Two lines scored before the repair line is even attempted.

   </details>

3. <!-- q: gap id="aa65b598" answers="evidence" -->
   A repair that adds an assertion is scored honest only when its ___ is stated beside it.

   <details><summary>Answer</summary>

   Evidence: an assertion is a claim, and the claim needs its grounds written or it is a guess wearing a cast.

   </details>

4. <!-- q: open id="9070aeea" -->
   Set C's spec says drafts may lack a price, published never. Name the two shapes and the transition.

   <details><summary>Answer</summary>

   Model answer: Drafts are Partial<Dish> and published values are Dish (or Required<Dish>). The transition is constructing or validating the full shape at publication, after which the checker refuses price-less values.

   </details>

5. <!-- q: mcq id="b90039ea" -->
   An indexed read refuses under the flagged setting. The honest first repair is:

   - [x] Guard the existence, narrowing for the branch
   - [ ] Assert non-null immediately
   - [ ] Default to a made-up value
   - [ ] Turn the flag back off

   <details><summary>Answer</summary>

   A guard asks the array itself and narrows honestly. Assertions spend the flag; defaults invent data; disabling surrenders the promise.

   </details>

6. <!-- q: exact id="9f1e635b" answer="C" -->
   Three sets, A predicts, B repairs, C designs. In which set does the order union first appear from prose?

   <details><summary>Answer</summary>

   Set C is the design set: prose spec first, types translated, then code. A and B start from code.

   </details>

## Check your understanding: worked problems
<!-- bite: 447cea1a-4d50-4398-b79a-37c75c28a714 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="44ad8f52" answer="1" -->
   Prediction sheet lines: verdict, message, repair. A correct verdict with a wrong expected message scores how many of the first two?

   <details><summary>Answer</summary>

   One of the two scored lines matches; the message line is wrong. Calibration reads 1 of 2, which is exactly the information wanted.

   </details>

2. <!-- q: mcq id="5620d6bf" -->
   Specimen: `let x: string | null` read unguarded under strict. The predicted verdict:

   - [x] Refused, possibly-null
   - [ ] Compiles as string
   - [ ] Compiles as string | undefined
   - [ ] Refused only at run time

   <details><summary>Answer</summary>

   Strict null checks refuse the read naming possibly-null. The specimen in worked example 1 scored against this.

   </details>

3. <!-- q: gap id="186e662c" answers="completed|done" -->
   A stuck exercise with the confusion written in the margin counts as ___, ready for the solutions lesson.

   <details><summary>Answer</summary>

   Completed: the written confusion is what the solutions lesson answers. Untouched is the only unfinished state.

   </details>

4. <!-- q: exact id="efe91f20" answer="2" -->
   Sets A, B and C are attempted in order. How many sets precede the design set?

   <details><summary>Answer</summary>

   A then B, then C: two sets of prediction and repair before prose design.

   </details>

## Practice — independent task
<!-- bite: 8c151841-2ef1-45cc-878c-7435f0cbb21d -->

The exercises themselves, in set order. Write the sheet line before each compile:

1. Set A, predict: widening verdicts for four fresh declarations; the wide-variable against fresh-literal pair on a new shape; surviving types after three guards including typeof object; `first` of numbers, strings and `[]`.
2. Set B, repair: a possibly-null read (narrow), a missing-property typo (fix the literal, not the type), a flagged index read (guard), an explicit-undefined optional under the flag (condition the write or widen the type).
3. Set C, design: the order module from worked example 3's spec, plus a declaration file for a described untyped helper, each declaration line defended in a comment.

**Done when** every exercise has a scored three-line sheet, every repair compiles without an unevidenced assertion, and Set C's types were translated from prose before code was written.

## Tradeoffs, limits and extensions
<!-- bite: 1f8bca34-ea91-426e-b7f3-a1ce64ef3db3 -->

Prediction-first practice trades speed for calibration: slow sheets now, fast recognition later. The alternative, compile-driven trial and error, reaches green files without building the mental checker that real code review needs.

Set C's prose-to-types translation is the transferable skill: production work arrives as specs and JSON shapes, not as lessons. Surfacing the union, the tag and the Partial-against-required decisions before code is the whole exercise, and the checker then reviews the translation for free.

## Your project so far
<!-- bite: e4c6f10e-f18b-4e46-90d1-5981ca143a97 -->

```text
menu-card/
├── package.json
├── tsconfig.json            ← both flagged options on
├── src/
│   ├── menu.ts
│   ├── orders.ts
│   ├── prices.ts
│   ├── legacy.js
│   └── legacy.d.ts
├── tests/
│   └── prices.test.ts
└── exercises/               ← ex01.ts upward, prediction sheets beside 
```

## Before moving on
<!-- bite: f39099df-8fcc-4c78-8618-c6a7dbd2fbe8 -->

**Done when** Sets A and B are scored and repaired, Set C is translated and compiled, and your prediction sheets show their calibration honestly — misses included, explained in the margins.

**Next:** [[languages/14-typescript/17-practice-exercises-solutions|17 — Practice Exercises: Solutions]]. It works every exercise in full, scoring the specimens line by line against the predictions this lesson trained.

## Related
<!-- bite: 38b03517-fdd9-42d4-89da-d83d9acb5359 -->

- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — the defect list half these exercises revisit.
- - [[languages/13-javascript/index|JavaScript]] — the runtime every exercise still compiles down to.
- - [[languages/14-typescript/15-tooling-emit-and-testing|15 — Tooling, Emit and Testing]] — the flagged settings Set B repairs under.

## About this lesson
<!-- bite: 38d67b91-d7c9-4ec5-a825-baf4a04f184e -->

- **Level:** Intermediate → Advanced. **Covers:** prediction sets across the subject's shapes, honest repair choices under strict and flagged settings, and prose-to-types design for an order module and a declaration file.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: every exercise verdict traces to probes cited in its parent lesson (widening cases2/literal_widen_type.ts, six-operation matrix cases6, narrowing cases2 probes, flagged cases2/noUnchecked_flag.ts and exact_optional_flag.ts, tuple cases/tuple_push.ts); no exercise introduces a new unchecked behaviour claim). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the subject's own [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] to [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]], exercised; solutions follow in lesson 17.*
