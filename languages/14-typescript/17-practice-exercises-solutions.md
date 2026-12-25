---
id: 4e99ba44-7acc-46cf-a5a0-9e803bd5a109
---

# Practice Exercises: Solutions

**Each solution restates the prediction, runs the verdict, and applies the minimal honest repair or translation, so a scored sheet can be checked line by line.**

## Before you start
<!-- bite: 3a278ba8-021f-4521-baea-e9b291a509e9 -->

You need your scored prediction sheets from [[languages/14-typescript/16-practice-exercises|16 — Practice Exercises]]. Open them beside each solution; do not read ahead of your attempt at the same exercise.

After this lesson you will be able to:

- score every Set A prediction against its verdict and surviving type
- check each Set B repair against the honest-choice rule, assertions included
- review Set C's translation from prose to types, decision by decision
- name your own calibration misses and the lesson each one sends you back to

## What these solutions are
<!-- bite: 532f67bc-53c9-4f63-9889-f510d95745e0 -->

A solution here is a scoring instrument, not a reveal. For predictions, it states the verdict and the surviving type or error the checker produces. For repairs, it applies the minimal change and names why the alternatives lost. For the design set, it walks the prose-to-types translation line by line, so a different but defensible design can still be recognised as correct where it matters.

Where your sheet disagrees, the solution names the parent lesson to revisit. That pointer is part of the answer: a miss is a routing instruction, not a failure.

## Think of it like this
<!-- bite: ed2f0a5f-e2b6-4db1-b3ac-bb373e934ee9 -->

Think of these solutions as the examiner's marking key read aloud after the test, item by item, with the reasoning spoken. The mark scheme was written before the exam for exactly this reason: fairness is visible when every awarded and withheld mark shows its rule. Your sheet is examined against rules you already knew.

**Where the picture stops working.** A marking key fits one exam sitting. Designs in Set C can legitimately differ: a different tag name or an interface instead of an alias changes nothing the checker enforces. The key's judgements stop at verdicts, survivors and honesty of repairs, which are mechanism, not taste.

## Where we stopped
<!-- bite: 432868f5-b4f9-48f9-995d-51826b4adeb9 -->

The scratch `exercises/` folder holds your scored attempts. This lesson changes no project file; it annotates the sheets, exercise by exercise, and collects the misses into a personal revisit list.

## Terms used in this lesson
<!-- bite: 3ebb50ad-1fe5-4d44-bbf5-ac63287987e1 -->

1. **Marking key**: A marking key is the written rule behind each scored line: verdict, surviving type or message, repair honesty. This lesson is the subject's key.
2. **Calibration miss**: A calibration miss is a prediction line the verdict contradicted. Each miss routes to the parent lesson that teaches its mechanism.
3. **Minimal repair**: A minimal repair is the smallest honest change: one guard, one widened member, one conditioned write. Larger rewrites of correct surrounding code lose marks.
4. **Defensible variant**: A defensible variant is a design differing in names or syntax while enforcing the same verdicts. Set C accepts variants; Set A does not, because its answers are mechanisms.

## Step 1: score Set A against the verdicts
<!-- bite: 7c785911-f31f-48fc-9abc-9cbfd9f0115b -->

**Widening quartet.** Verdicts: `let` string widens to `string`; `const` string keeps its literal; a plain object's property widens; `as const` fixes literal and readonly. Any sheet missing the property widening revisits [[languages/14-typescript/03-basic-types-and-inference|lesson 03]], Step 2.

**Width against excess.** The variable route compiles by width subtyping; the fresh literal refuses naming the extra property. A sheet predicting both refused revisits [[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]], Steps 2 to 3.

**Guard survivors.** typeof string leaves `string`; the tag test leaves the tagged member; typeof object leaves null plus the object shape. The last is the classic miss, routed to [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]], Step 5.

**First on three inputs.** Numbers give `number | undefined`, strings give `string | undefined`, and the empty call gives plain `undefined` with T as `never`. The empty call is the second classic miss, routed to [[languages/14-typescript/09-generics|lesson 09]], Step 2.

## Step 2: score Set B repairs against the honesty rule
<!-- bite: bfc7e0e0-01b0-43d6-bc61-37b09d384122 -->

**Possibly-null read.** Full marks: a narrowing guard (typeof, equality or truthiness test) or an early return. No marks: assertion, `!`, or removing the null from the type without evidence.

**Property typo.** Full marks: fix the literal's spelling and let the excess check pass. No marks: widen the shape to admit the typo, route through a variable to bypass the audit, or cast.

**Flagged index read.** Full marks: a length or existence guard narrowing the branch. Partial marks where a stated business rule justifies a default. No marks: bare `!` or disabling the flag for the file.

**Explicit undefined under exact optionality.** Full marks: condition the write so the key is omitted, or widen the property type to include `undefined` where that is the honest meaning. No marks: casting the object whole.

## Step 3: score Set C, translation first
<!-- bite: 1e8cda2f-e3ba-4164-9faf-33372537ab1c -->

**The order module.** Full marks require: a discriminated union on a literal `kind` tag; the takeaway member without `table`; a pricing function whose tag guard makes the table read legal inside its branch; drafts typed `Partial<Dish>` and publication requiring the full shape. Tag names and interface-versus-alias choices are defensible variants.

**The declaration file.** Full marks require: every export of the described helper declared with its honest kind; no `any` without stated evidence; no bodies; the sibling placement stated. A missing export or an invented parameter type loses the corresponding line, routed to [[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]], Step 5.

## Step 4: collect your misses into a revisit list
<!-- bite: 86867aa3-19b1-4eb1-a252-e9854d3caad2 -->

For each miss, write the exercise number, the parent lesson step, and the one-sentence mechanism. Examples from calibration runs generally: property widening (03 Step 2), typeof null (07 Step 5), empty-call never (09 Step 2), flagged reads (15 Steps 3 to 4). Your list is personal; the mechanisms are not. Re-attempt each missed exercise type once, fresh numbers, before calling the subject done.

## Worked example 1: scoring the guard survivors
<!-- bite: e1f20cc2-ef02-4709-b1cf-61987822080c -->

**What we know.** A Set A sheet predicted: typeof string leaves string; tag test leaves the member; typeof object leaves the object shape only.

Score line by line. Line one correct. Line two correct. Line three wrong: null survives typeof object, as the probe asserted `null | { x: number }`. The miss routes to [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]], Step 5, first lie.

**Answer: 2 of 3 lines, with the miss named and routed. That is a good sheet: the miss is information, not damage.**

## Worked example 2: scoring a repaired flagged read
<!-- bite: d86b88d1-fe3f-416b-a2b8-80b9ff457e36 -->

**What we know.** A Set B sheet repaired the flagged index read with a length guard, then read the element inside the branch.

Score the repair. The guard narrows existence before the read, so the flagged `number | undefined` becomes usable `number` inside. No assertion, no invented default. Full marks on verdict, message and repair lines.

**Answer: full marks, and the repair is the exact pattern [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]], Step 3 prescribes.**

## Worked example 3: scoring the Set C translation
<!-- bite: cc37f052-602e-43cd-9a76-d02d3ae64574 -->

**What we know.** A Set C sheet declared the order union without a shared tag, pricing by checking `"table" in order` instead.

Score the decision. The `in` guard narrows, but the second sentence of the spec (takeaway never carries a table) is only conventionally true in that design, and an optional-table member would silently admit the forbidden shape. The tag design makes the forbidden state unrepresentable.

**Answer: partial marks for a working guard, full marks only for the tag design. The spec's sentences were the requirements; the translation is graded against them.**

## Seeing the picture
<!-- bite: a9ca5a28-f5d8-48c2-9527-e0dc73508903 -->

Look at the project as the solutions leave it: unchanged. The exercises graded the reader, not the code.

![The course project map showing eight files at the end of the subject: a package file and a configuration file, four source files, an untyped helper with its declaration file, and one test file.](images/ts-project-map.svg)

## The TypeScript in this lesson
<!-- bite: a7153303-f5a1-46e3-a0d3-b96d01e99e4a -->

1. Set A verdicts restate [[languages/14-typescript/03-basic-types-and-inference|lesson 03]], [[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]], [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]] and [[languages/14-typescript/09-generics|lesson 09]]: widening, excess, survivors, empty-call never.
2. Set B repairs restate [[languages/14-typescript/06-unions-literals-and-null|lesson 06]], [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]] and [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]: narrow, fix the literal, guard the flagged read, condition the write.
3. Set C translation restates [[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]], [[languages/14-typescript/06-unions-literals-and-null|lesson 06]], [[languages/14-typescript/11-utility-types-and-mapped-types|lesson 11]] and [[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]]: tag union, Partial to required, declaration honesty.
4. Assertions score only with stated evidence; `!` never scores as a repair.
5. `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` refusals score against their flagged probes.
6. Defensible variants (tag names, interface against alias) keep full marks in Set C only.

## Common pitfalls and traps
<!-- bite: d5440c29-5312-4230-96dd-6b0734537d23 -->

1. **Reading solutions before sheets exist.** A solution read early converts the exercise into recognition and destroys the calibration it was measuring.
2. **Arguing with mechanism verdicts.** Widening, survivors and flagged reads are compiler behaviour, probed. Taste disputes belong to Set C variants only.
3. **Accepting your own unevidenced assertion on review.** The honesty rule applies to self-marking exactly as to the key.
4. **Collecting misses without mechanisms.** A revisit list entry needs the exercise, the step and the one-sentence rule, or it will not convert to memory.
5. **Re-running only the exercises you passed.** Fresh-numbers re-attempts belong to the misses; passes are already calibrated.
6. **Treating partial credit on Set C as failure.** A working non-tag design is feedback about translation precision, which is the set's whole subject.

## Check your understanding
<!-- bite: e4505952-3f03-47a2-a46c-4a49c95c0cd5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="dd96e12a" -->
   How is a Set A prediction scored?

   - [x] Against the checker verdict and surviving type, line by line
   - [ ] Against the solutions prose's opinion
   - [ ] By whether the file compiles eventually
   - [ ] By matching the instructor's preferred style

   <details><summary>Answer</summary>

   Set A answers are mechanisms: verdicts and surviving types the probes fixed. The key states them; the compiler confirms them.

   </details>

2. <!-- q: exact id="5d4701e1" answer="never" -->
   The empty call `first([])`: T settles to which type in the key?

   <details><summary>Answer</summary>

   No candidate, no default: T is never, and the return collapses to plain undefined.

   </details>

3. <!-- q: gap id="100db63e" answers="evidence" -->
   A Set B assertion scores only when its ___ is stated beside it.

   <details><summary>Answer</summary>

   Evidence: assertions are trusted claims, and the key requires their grounds in writing.

   </details>

4. <!-- q: open id="6227c2be" -->
   Your typeof-object prediction missed null. State the miss, its mechanism, and the revisit target.

   <details><summary>Answer</summary>

   Model answer: Miss: predicted only the object shape survives. Mechanism: typeof null is object, so null survives until a null test removes it. Revisit [[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]], Step 5, and re-attempt with fresh values.

   </details>

5. <!-- q: mcq id="5cb8f9de" -->
   Set C accepts which kind of variation at full marks?

   - [x] A different tag name or interface-versus-alias choice enforcing the same verdicts
   - [ ] A missing tag with an in-guard instead
   - [ ] An assertion where the spec forbade the shape
   - [ ] Partial shapes for published values

   <details><summary>Answer</summary>

   Defensible variants differ in names and syntax, not in enforced verdicts. The key grades the translation against the spec's sentences.

   </details>

6. <!-- q: exact id="aa54f9d5" answer="2/3" -->
   A sheet scores verdict and repair lines correct, message line wrong, of three. Its calibration on that exercise:

   <details><summary>Answer</summary>

   Two of three lines matched the checker. The fraction 2/3 is the calibration record for the exercise.

   </details>

## Check your understanding: worked problems
<!-- bite: 8571624b-0e73-46a3-b6b4-fbfa1da71a95 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="82da7745" answer="1" -->
   Guard survivors predicted: 3 lines, 2 correct. How many misses route to a revisit?

   <details><summary>Answer</summary>

   Three lines minus two correct leaves one miss, entered on the revisit list with its lesson step.

   </details>

2. <!-- q: mcq id="497d9c83" -->
   Specimen miss: predicted `first([])` returns `unknown | undefined`. The key says:

   - [x] Plain `undefined`, T settled to never
   - [ ] `string | undefined`
   - [ ] A compile error
   - [ ] `any`, silently

   <details><summary>Answer</summary>

   Silence settles T to never, which collapses out of the union. The specimen prediction is the classic empty-call miss.

   </details>

3. <!-- q: gap id="ed390c12" answers="table" -->
   A Set C design lacking the shared tag loses marks on the second sentence of the spec, the one about takeaway orders never carrying a ___.

   <details><summary>Answer</summary>

   Table: without the tag, the forbidden table-carrying takeaway shape stays representable, which the spec forbade.

   </details>

4. <!-- q: exact id="ffcb3412" answer="3" -->
   Revisit list entries need exercise, step and mechanism sentences. How many parts per entry?

   <details><summary>Answer</summary>

   Exercise number, parent lesson step, one-sentence mechanism: three parts make a miss convertible to memory.

   </details>

## Practice — independent task
<!-- bite: b3bea7ca-8771-49af-a467-9339cf35f767 -->

Close the loop on your own sheets:

1. Score every line of Sets A to C against this lesson, entering each miss on your revisit list with its three parts.
2. Re-attempt each missed exercise type once with fresh names and values, prediction sheet out again, before compiling.
3. Write Set C's translation guardrails as five bullets in your notes: tag, forbidden shape unrepresentable, Partial to required, declaration honesty, flagged config.

**Done when** every exercise is scored, every miss is listed with its mechanism and revisit step, each miss type has been re-attempted fresh, and the five Set C guardrails are written in your own words.

## Tradeoffs, limits and extensions
<!-- bite: 78428c36-b66e-4857-a657-bf8875e599b1 -->

Published solutions trade a little suspense for calibration speed: the same compiler answers are available in one sitting, with reasoning attached. The cost is discipline, holding the key closed until sheets exist, which is why [[languages/14-typescript/16-practice-exercises|lesson 16]] built the rule into its steps.

Variant tolerance in Set C is the honest limit of any key. Mechanisms grade exactly; designs grade against their specs. A reader who can state why two different designs both satisfy a spec has understood the subject better than one who memorised the key's design.

## Your project so far
<!-- bite: b3e6148e-9519-4629-b4de-379fefdaca92 -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts
│   ├── orders.ts
│   ├── prices.ts
│   ├── legacy.js
│   └── legacy.d.ts
├── tests/
│   └── prices.test.ts
└── exercises/               ← scored sheets, misses routed, re-attempts fresh
```

## Before moving on
<!-- bite: 4e2d6b7b-89be-4f7d-a601-e06fbdbe5140 -->

**Done when** all sheets are scored, your revisit list converts every miss into a re-attempted fresh exercise, and you can state the Set C guardrails without looking.

**Next:** the course home at [[languages/14-typescript/index|TypeScript]], which collects what this subject built and where its caveats live. The JavaScript underneath everything here is [[languages/13-javascript/index|JavaScript]], whose lessons 15 to 17 the tooling and testing lessons leaned on.

## Related
<!-- bite: 2a53d9e6-9edc-4af1-a637-18349a8fe1b0 -->

- - [[languages/14-typescript/16-practice-exercises|16 — Practice Exercises]] — the sheets these solutions score.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — the defect list behind half the misses.
- - [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]] — the async runtime your tested code compiles to.

## About this lesson
<!-- bite: 36fc0f9a-738c-4ef8-a065-4d408a6013cf -->

- **Level:** Intermediate → Advanced. **Covers:** worked solutions for every prediction, repair and design exercise, scored line by line, with misses routed to their parent lessons and defensible variants marked.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: Set A and B verdicts restate the cited probes verbatim (cases2/literal_widen_type.ts, cases/width_fresh.ts, cases2/typeof_object_narrow.ts, cases4/first_eq_undef.ts, cases2/noUnchecked_flag.ts, cases2/exact_optional_flag.ts); Set C translations restate [[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]], [[languages/14-typescript/06-unions-literals-and-null|lesson 06]], [[languages/14-typescript/11-utility-types-and-mapped-types|lesson 11]] and [[languages/14-typescript/14-modules-types-and-declaration-files|lesson 14]] designs). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the probe runs of [[languages/14-typescript/02-why-types-what-ts-adds|lesson 02]] to [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]], exercised in [[languages/14-typescript/16-practice-exercises|lesson 16]] and scored here.*
