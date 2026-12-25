---
id: b7e7d742-4017-451f-94e0-3f84f02232b5
---

# Practice Exercises

**These exercises make you reproduce the course's gotchas on purpose — predict first, run second, reconcile third — until each trap is a reflex rather than a surprise.**

## Before you start
<!-- bite: d77525b2-e56e-44cb-83a5-3e8da950f7ba -->

You should have finished [[languages/13-javascript/02-values-types-and-typeof|lesson 02]] to [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]] and run the repros of [[languages/13-javascript/21-the-caveats-collected|21 — The Caveats Collected]] at least by eye. Your `js-lab` folder and recorded `node --version` from [[languages/13-javascript/01-installing-and-setting-up-javascript|01 — Installing and Setting Up JavaScript]] must be ready; several exercises compare your outputs against measured ones.

After this lesson you will be able to:

1. Reproduce the equality, float, capture, `this`, scheduling, round-trip and sorting traps from scratch.
2. Predict outputs in writing before running, including queue traces for ordering puzzles.
3. Fix each reproduction with its defended form and say which lesson-21 trap it discharges.

## What these exercises reproduce
<!-- bite: 876ff63e-4648-4785-8f5a-538b71d06d1d -->

Reading a trap list is not the same as having been bitten by each trap yourself. Each exercise here engineers the bite: a comparison that converts, a closure that reads the wrong binding, a callback that loses its object, a timer that loses to a promise. Your job is always three moves in the same order — predict the output on paper or in a comment, run the file, then reconcile every differing line against its mechanism. The solutions lesson grades nothing; it shows the measured outputs your reconciliation should land on.

## Think of it like this
<!-- bite: 049177c5-5e60-4929-8478-7e86a9e47b66 -->

Think of a driving instructor taking you to an empty lot to practise skids on purpose. Nobody learns recovery from a lecture about ice; you feel the slide at low speed, correct it, and only then drive in traffic. These files are the empty lot: small, safe, and deliberately slippery.

**Where the picture stops working.** A skid recovered is a reflex. A trap reproduced once is knowledge; reproduced with a fresh variant (different bound, different labels) it becomes recognition. That is why several exercises ask for your own numbers after the given ones.

## Where we stopped
<!-- bite: 9bf5a57f-fed3-4829-a3f4-c46205a44091 -->

`js-lab` holds files through `21-caveats.mjs`. Work these exercises in new files `22-ex1.mjs`, `22-ex2.mjs`, and so on, one per exercise, each with your prediction recorded in a comment at the top before you run it.

## Terms used in this lesson
<!-- bite: 901491e9-d7b9-451e-b52f-a8d982cf705a -->

1. **Prediction**: This is your written output forecast before running. It is the exercise: a run without one only shows you what happened, not what you understood.
2. **Reconciliation**: This is accounting for every line where prediction and run differ, by naming the mechanism (conversion, capture, queue turn) that produced the actual line.
3. **Defended form**: This is the corrected idiom for a trap — `===`, integer minor units, `let`, `bind`, comparators, revivers — applied after reproducing the failure.

## Step 1: the predict-run-reconcile loop
<!-- bite: 64159525-d472-418b-8939-892e8732b8da -->

For every exercise: write the prediction comment first, then the code, then run with `node <file>.mjs` from `js-lab`, then append a short reconciliation comment naming each mechanism. Never edit the prediction after running; wrong predictions are the data. The worked example below does one full loop so the rhythm is set.

**Done when** every exercise file carries its three parts in order: prediction, code, reconciliation.

## Worked example 1: one full loop, the sorting alias
<!-- bite: 141e2d44-941a-4e74-a951-632d2c85736c -->

Exercise shape, demonstrated. A report needs prices ascending while the original order must survive for a later "as entered" listing.

Prediction (written before running): default sort of `[10, 9, 80]` prints text order; numeric comparator on a copy prints `[9, 10, 80]`; but `const s = prices.sort(...)` — predict what `prices` itself prints afterwards.

```js
const prices = [10, 9, 80];
console.log(prices.slice().sort());
const ascending = prices.slice().sort((a, b) => a - b);
console.log(ascending, prices);
const direct = prices.sort((a, b) => a - b);
console.log(direct === prices, prices);
```

```text
[ 10, 80, 9 ]
[ 9, 10, 80 ] [ 10, 9, 80 ]
true [ 9, 10, 80 ]
```

Reconciliation: default sort converted to text (Trap 7); `slice()` first made the numeric sort a copy-sort, original intact; the direct `sort` call mutated `prices` itself and returned the same array. Defended form: copy first (`slice`, spread or `toSorted` where available), comparator explicit for numbers.

**Done when** your prediction comment for this shape matches all three lines before you trust yourself on Exercise 6.

## Seeing the practice plan
<!-- bite: 741eb895-f305-4690-8c5f-7223596eedf5 -->

![The practice plan in lesson 22 with five exercise groups that reproduce the gotchas by predicting output first and only then running the file](images/js-practice-plan.svg)

## Step 2: equality and floats (Exercises 1 to 3)
<!-- bite: 8631b0ba-a34a-44d1-8b77-fb56cb44d124 -->

**Exercise 1 — the broken chain, hunted.** Using only values from `""`, `"0"`, `"1"`, `0`, `1`, `false`, `true`, `null`, `undefined`: find three values `a`, `b`, `c` with `a == b` and `b == c` both true but `a == c` false, print the three comparisons, and trace each by [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]'s five-step ladder. Then find the pair among them that `===` refuses. Fragment to complete, not a runnable file until you fill the values:

```js
// prediction: ???
console.log(a == b, b == c, a == c);
```

**Exercise 2 — money that drifts.** Reproduce Trap 4 with a price you choose (not 19.99): print `price * 100` raw, `Math.round(price * 100)`, and a sum of three such conversions computed both ways (float-then-sum against integer-minor-units sum). Reconcile the differing line.

**Exercise 3 — the vanishing +1.** Print `Number.MAX_SAFE_INTEGER`, then the comparisons `MAX + 1 === MAX`, `MAX + 1 === MAX + 2`, and `Number.isSafeInteger(MAX + 1)`. Predict each, run, and explain the rounding in one sentence. Finish by printing `BigInt("9007199254740993")` exactly.

**Done when** each file's reconciliation names its mechanism: conversion ladder, binary storage with rounding-at-conversion, safe-ceiling rounding.

## Step 3: capture, this, and holes (Exercises 4, 5, 9)
<!-- bite: c895eaa2-92e6-48db-84be-c34b8c9fcdb1 -->

**Exercise 4 — closures at bound 5.** Push closures in `for (var i = 0; i < 5; i++)`, predict the called list, run, then rewrite with `let` and predict again before running. Add the IIFE historically-fixed version as a third list. Reconcile all three.

**Exercise 5 — the lost introduction.** Build an object with a method reading `this`, a `callPlain(fn)` helper that calls its argument plainly, and demonstrate: direct method call (works), passed extracted (throws, caught by name), passed bound (works), passed arrow wrapper (works). Predict the four outcomes before running.

**Exercise 9 — holes, three tools.** Start from `[1, , 3]`: print `length`, `1 in arr`, a `map` result, a `for...of` collection, `[...arr]` with its `1 in` test, and `arr.slice()` with its `1 in` test. Predict which copies keep the hole before running.

**Done when** the capture lists show shared-versus-per-iteration bindings, the four `this` outcomes are labelled by rule, and the hole tests name which tools densify.

## Step 4: scheduling and concurrency (Exercises 6, 7, 8)
<!-- bite: 5e165373-784b-4965-ac78-9fb9a25d97dd -->

**Exercise 6 — your own queue puzzle.** Design a script with at least: two sync logs, a promise whose callback queues a second promise, an async function logging before and after an `await`, a zero timer logging, and inside that timer a promise log. Predict at least eight lines in a table (turn, queue, prints) before running. Reconcile any line your table missed.

**Exercise 7 — additive delays, restructured.** With a `delay(ms, v)` helper: await 25 ms then 15 ms sequentially (print elapsed-at-least check), then launch both and `Promise.all` (print values in input order and the under-40 check). Predict which total is larger before running. Then run the pair through `allSettled` with the second rejecting and print statuses — exit code must be 0.

**Exercise 8 — the fatal rejection, then its cure.** Create `22-ex8.mjs` that schedules an uncaught rejection between two logs. Run it from the shell, record the printed lines and the exit code. Then add the `.catch` path and re-run to exit 0. Also create the async-without-await variant (`async function boom(){ throw ... }` called bare) and record its ending. Do not leave the unhandled version as your final file state.

**Done when** Exercise 6's table accounts for every line, Exercise 7 shows sequential-at-least-40 against concurrent-under-40 with correct input order, and Exercise 8 records exit 1 then exit 0 with the cure attached.

## Step 5: round trips, sorting aliases, and traps of your own (Exercises 10 to 12)
<!-- bite: 9cc6bdc4-a372-4d89-9ba3-f10ebff1a984 -->

**Exercise 10 — the lossy round trip.** Round-trip a record containing a date, a `NaN`, an `undefined` field, a function field, an array holding `undefined`, a BigInt field (first attempt unreplaced), and a big integer as a bare number past the safe ceiling. Print the serialised text where it succeeds, each field's kind after parsing, and the thrown error's name for the BigInt attempt. Then rebuild with replacer (BigInt to tagged string) and reviver (date, tagged integer). Predict the table before running.

**Exercise 11 — the corrupted original.** Given "entered order" `[10, 9, 80, 1]`, produce the ascending numeric listing **twice** — once the naive way (watch the original afterwards), once defended — printing the original after each. Predict the second listing's starting order before running the naive half.

## Step 5: round trips, sorting aliases, and traps of your own: Exercise 12
<!-- bite: a6e049f3-fc93-44de-9d7c-54fe99149f18 -->

**Exercise 12 — ASI hunt.** Take this fragment (labelled fragment: it needs the surrounding function from Trap 16 to run — restore that context yourself):

```js
  return
  42;
```

Complete it into a runnable file that prints `undefined`, then rewrite it the defended way (value on the return line) and print `42`. Explain in your reconciliation why the newline, not the value, decided.

Bonus for the fast: reproduce the `setTimeout(0)` against `setImmediate` top-level pair five times and record the orders; then inside an `fs.readFile` callback and record again. State which context gave a stable rule.

**Done when** Exercise 10's prediction table matches the run field by field after revival, Exercise 11 shows the corrupted-then-preserved originals, and Exercise 12 prints both `undefined` and `42` from its two versions with the newline named as the cause.

## The JavaScript in this lesson
<!-- bite: eda80558-6917-4a64-817b-54f1fe825c94 -->

1. **Predictions in comments**: Each exercise file records its forecast before code, so reconciliation compares against your own words, not memory.
2. **Small `delay` helpers and combinators**: Independent work launched first, combined with `all`/`allSettled` — Exercise 7's restructuring under test.
3. **Exit-code recording**: Shell `echo "exit code: $?"` after a run turns Exercise 8's crash into a number you can reconcile.
4. **Replacer/reviver round trips**: Exercise 10's defended landing forms, tagged strings for big integers, dates rebuilt.

## Common pitfalls and traps
<!-- bite: 812fd06d-1cfc-41d3-8735-a11e580d51e8 -->

1. **Running before predicting.** A run you did not predict teaches nothing about your model. The comment goes first, always.
2. **Editing the prediction afterwards.** Wrong predictions are the exercise data. Reconcile below them; never rewrite them.
3. **Fixing before reproducing.** Exercise 8's cure only means something after you have recorded exit 1. Break it first, on purpose, in its own file.
4. **One variant only.** Traps hide in the second numbers: bound 5 after bound 3, your own price after 19.99. Vary after reproducing.
5. **Leaving unhandled files around.** The fatal-rejection exercise ends cured; an unhandled file left in the lab will confuse later runs and tools.

## Check your understanding
<!-- bite: 1b8003a9-8fba-4f78-b4ca-888fd94ccaa0 -->

Try each one before you open the answer. These use fresh numbers, not the exercises' own.

1. <!-- q: mcq id="b41b95c2" -->
   Closures pushed in `for (var n = 0; n < 2; n++)` and called after the loop print:

   - [ ] 0, 1
   - [x] 2, 2
   - [ ] 1, 1
   - [ ] undefined, undefined

   <details><summary>Answer</summary>

   `2, 2`. One shared `var` binding, final value 2 — Exercise 4's mechanism at a fresh bound.

   </details>

2. <!-- q: mcq id="bc0d20be" -->
   A helper calls its argument plainly. Handing it `obj.method, bind` results in:

   - [ ] A plain call losing `this` again
   - [x] A working call; the bound function's `this` is fixed
   - [ ] An immediate call at hand-over time
   - [ ] A TypeError at bind time

   <details><summary>Answer</summary>

   A working call. `bind` fixes `this` into the returned function, so the plain call cannot lose it (Exercise 5).

   </details>

3. <!-- q: exact id="a7ddc319" answer="true" -->
   Predict: after `const t = [3, 1]; const s = t.sort((a, b) => a - b);`, what is `s === t`?

   <details><summary>Answer</summary>

   `true`. `sort` mutates and returns the same array, so `s === t` holds and `t` itself is now `[1, 3]` — the original changed (the very effect Exercise 11 makes you watch).

   </details>

4. <!-- q: gap id="fb53873f" answers="drain|drains" -->
   In Exercise 6's table, a zero timer always waits until the microtask queue ___ completely.

   <details><summary>Answer</summary>

   Drains. Stack, full drain, one macrotask — the loop of [[languages/13-javascript/16-the-event-loop|lesson 16]].

   </details>

5. <!-- q: mcq id="9ab06611" -->
   Exercise 7's concurrent pair (30 ms and 10 ms launched together, awaited via `all`) finishes in about:

   - [ ] 40 ms or more, delays add
   - [x] 30 ms of timer time, because both timers started together
   - [ ] 10 ms, only the shorter counts
   - [ ] 0 ms, `all` is synchronous

   <details><summary>Answer</summary>

   About `30` ms (31 measured in writing with scheduling). The values still print in input order; only the waiting overlaps.

   </details>

6. <!-- q: open id="323373d6" -->
   Why does Exercise 8 insist on recording the exit code separately from the printed output?

   <details><summary>Answer</summary>

   Because the fatal part is the ending: both lines print in the unhandled version, yet the process exits 1, while the cured version exits 0. Output alone cannot tell those apart; the code is the verdict.

   </details>

## Check your understanding: worked problems
<!-- bite: dd31a0b4-02e6-4336-9486-4f68c987e371 -->

Work each one before you open the answer.

1. <!-- q: exact id="485b47ad" answer="3, 3, 3" accept="3,3,3" -->
   Fresh variant: closures from `for (var i = 0; i < 3; i++)` already measured — now predict the same closures' list if the bound were `3` but the body pushed `() => i * 10`. What list prints?

   <details><summary>Answer</summary>

   `30, 30, 30`. One shared binding ends at `3`; each closure computes `3 * 10` at call time.

   </details>

2. <!-- q: mcq id="5c116513" -->
   Predict: `console.log("" == false, "0" == false, null == false)`.

   - [x] true, true, false
   - [ ] true, true, true
   - [ ] false, false, false

   <details><summary>Answer</summary>

   `true, true, false`. The first two convert through `0`; `null` converts for nobody except `undefined`.

   </details>

3. <!-- q: exact id="a375f6c5" answer="TypeError" -->
   Predict Exercise 10's first BigInt attempt error name: `JSON.stringify` of a record containing `1n` with no replacer.

   <details><summary>Answer</summary>

   `TypeError` — one BigInt fails the whole write (Trap 17).

   </details>

4. <!-- q: open id="059f5f96" -->
   In Exercise 9, `[...arr]` and `arr.slice()` disagree on `1 in copy`. Which preserves the hole and why, in one breath?

   <details><summary>Answer</summary>

   `slice()` preserves it (copies slots faithfully, hole included). Spread rides the iterator, which yields `undefined` for the hole, so the spread copy is dense with a present `undefined`.

   </details>

## Practice — independent task
<!-- bite: f7c58786-c2c6-43bb-a0cd-56c690107066 -->

The twelve exercises above are the practice. Add one exercise of your own design that combines two traps (for example: a `var`-loop closure list, sorted with the default sort, then JSON-round-tripped) with its prediction, run, and reconciliation.

**Done when** all twelve files show prediction, code and reconciliation; Exercise 8 ends cured at exit 0; and your own combined exercise's reconciliation names both mechanisms in its output.

## Tradeoffs, limits and extensions
<!-- bite: 989d1460-1ee0-4496-8d68-33c43de97d8e -->

Reproduction-first practice spends time feeling each failure before the fix, which is slower than reading defended forms — and is what makes the defended forms stick under pressure. The limit is safety by design: every crash here happens in your own scratch file with a known exit code, never against a service. Keep the lab folder; later framework work will meet these same traps wearing larger costumes.

## Before moving on
<!-- bite: 3a31354a-97fa-4800-bf9f-28161cff3c0f -->

**Done when** all twelve exercises are predicted, run and reconciled, with the fatal-rejection file cured and exit codes recorded where the exercise asked.

**Next:** [[languages/13-javascript/23-practice-exercises-solutions|23 — Practice Exercises: Solutions]]. Every exercise solved with its measured output — read yours against these, line by line, and only then fix the mismatches.

## Related
<!-- bite: ac52daf0-2733-442d-ba07-6f36de72b9cd -->

- [[languages/13-javascript/21-the-caveats-collected|Previous: The Caveats Collected]]
- [[languages/13-javascript/16-the-event-loop|The Event Loop]] — Exercise 6's tracing method
- [[languages/13-javascript/19-json-and-data-caveats|JSON and Data Caveats]] — Exercise 10's table

## About this lesson
<!-- bite: e82992e5-49c6-43fa-8c16-d4affee53902 -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: twelve reproduction exercises across equality, floats, capture, `this`, scheduling, concurrency, exits, round trips, sorting and insertion traps.
- Exercise statements use measured outputs from their home lessons; the solutions lesson quotes the runs. Record your `node --version` and run every file against it; where your output differs, the tracing method in each exercise is how to find which mechanism moved.
