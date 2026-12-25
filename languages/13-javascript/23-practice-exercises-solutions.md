---
id: 66472566-d6f9-44ad-b134-a2bdcbfc064f
---

# Practice Exercises: Solutions

**Each solution below is the measured run of its exercise on the authoring machine's recorded Node — predict-and-reconcile against these lines, and treat any mismatch on your machine as a version finding to trace, not a typo to ignore.**

## Before you start
<!-- bite: 47327cdc-46a2-4a22-89b1-eed10fe408de -->

You should have attempted every exercise in [[languages/13-javascript/22-practice-exercises|22 — Practice Exercises]] with predictions written before running. Read a solution only after your own reconciliation for that exercise, or the comparison this lesson exists for is lost.

After this lesson you will be able to:

1. Check each of your twelve reconciliations against a measured output, line by line.
2. Name the mechanism behind any line where yours differed.
3. Say which defended forms you will now write by default.

## What the solutions show
<!-- bite: 8ea5a1b4-fc1e-4c7a-8198-db177d687783 -->

What did your run print for the queue puzzle, the bound-5 closures, the fatal rejection — and where it differed, which turn of which mechanism moved? Each solution below gives the defended code (or the reproducing code, where reproduction was the point), the measured output, and the one-line mechanism. Elapsed-time and phase-order claims are stated as measured relationships, exactly as in their home lessons; exit codes are the recorded ones.

## Think of it like this
<!-- bite: fb226907-be73-485a-8c94-f57461ff2637 -->

Think of the answer key at the back of a driving manual, photographs of the skid lot from the instructor's seat. Your own skid will differ in angle and speed; what must match is the correction. Comparing line by line against a measured run is that correction check.

**Where the picture stops working.** A photograph is one moment. Node outputs that are genuinely unordered (Trap 19's top-level pair) will differ run to run on any machine, including this one — the solutions flag those rows instead of printing one order as law.

## Where we stopped
<!-- bite: 318d5cdc-5070-4192-8f55-58754e22d05e -->

Your `js-lab` should hold `22-ex1.mjs` to `22-ex12.mjs` (Exercise 8's file cured). This lesson is the check against them; it adds no new lab files of its own beyond your corrections.

## Terms used in this lesson
<!-- bite: 6b3febb8-77aa-47e7-9bbc-b6149850b9bc -->

1. **Measured output**: This is the text a run on the recorded Node actually printed, quoted here. It outranks recollection, including recollection of what a trap "should" do.
2. **Reconciliation**: This is your line-by-line accounting of prediction versus run, completed in [[languages/13-javascript/22-practice-exercises|lesson 22]] and checked here.
3. **Defended form**: This is the corrected idiom applied in solutions where fixing was the point: strict tests, integer money, `let`, binding, comparators, launched promises, revivers.

## Step 1: how to check a solution
<!-- bite: 0beafda7-ac8b-4278-84b7-9cc8c072a620 -->

For each exercise, place your run beside the solution's measured output and mark every differing line with its trap number from [[languages/13-javascript/21-the-caveats-collected|lesson 21]] before reading that solution's mechanism sentence. Exact-value claims (identities, exit codes, digits) must match or be traced; relational claims (elapsed times, top-level phase order) must match as relationships.

**Done when** your margin notes for Solution 1 name differences by trap number, not by "mine differs".

## Worked example and Solution 1: the broken chain, hunted
<!-- bite: 3f453184-0fe9-4b81-9fa3-e4d27844a5e7 -->

Measured with `a = ""`, `b = 0`, `c = "0"`:

```js
const a = "", b = 0, c = "0";
console.log(a == b, b == c, a == c);
console.log(a === b, b === c);
```

```text
true true false
false false
```

Trace: `"" == 0` converts the string to `0` (equal); `0 == "0"` converts `"0"` to `0` (equal); `"" == "0"` is same-kind string comparison with no conversion (unequal). Strict equality refuses both cross-kind pairs. Any other working triple from the allowed set earns full credit if its three lines trace the same way — the mechanism, not the letters, is the answer. ([[languages/13-javascript/04-operators-coercion-and-equality|Lesson 04]].)

## Solution 2: money that drifts
<!-- bite: 153b2b7e-0cb5-478e-be3d-1d1b27abff47 -->

Measured form (your chosen price may differ; the pattern is the answer):

```js
const prices = [19.99, 0.07, 1.13];
console.log(prices.map(p => p * 100));
const floatTotal = prices.reduce((s, p) => s + p * 100, 0);
const intTotal = prices.reduce((s, p) => s + Math.round(p * 100), 0);
console.log(floatTotal, intTotal);
```

```text
[ 1998.9999999999998, 7.000000000000001, 112.99999999999999 ]
2118.9999999999995 2119
```

The float path carries binary error into the total; rounding at conversion to integer hundredths makes the integer path exact. Defended form: convert once, then integer arithmetic. ([[languages/13-javascript/06-numbers-and-bigint|Lesson 06]].)

## Solution 3: the vanishing +1
<!-- bite: 268682de-8313-45d3-bc62-9d7f3efd48f0 -->

```js
const MAX = Number.MAX_SAFE_INTEGER;
console.log(MAX);
console.log(MAX + 1 === MAX, MAX + 1 === MAX + 2);
console.log(Number.isSafeInteger(MAX + 1));
console.log(BigInt("9007199254740993"));
```

```text
9007199254740991
false true
false
9007199254740993n
```

The second line is the lesson in one print: `MAX + 1` stores as $9007199254740992$, so it is not equal to `MAX` itself (`false`), and it equals `MAX + 2`, which stores as the identical double (`true`). Past $2^{53}-1$, neighbours share one stored double, `isSafeInteger` refuses the result, and BigInt-from-string keeps the exact digits. ([[languages/13-javascript/06-numbers-and-bigint|Lesson 06]].)

## Seeing the measured anchors
<!-- bite: 06e047a3-f7bd-46dd-be6b-0223b387bb87 -->

![Solution outputs measured in lesson 23 in three rows: the float sum printing 0.30000000000000004, the event loop puzzle printing 1 start then 2 end then 3 promise then 4 timeout, and the var loop printing 3, 3, 3](images/js-solution-outputs.svg)

## Solution 4: closures at bound 5
<!-- bite: 80ce3739-73df-4a2c-a6d1-757c996e4a0f -->

```js
const varFns = [];
for (var i = 0; i < 5; i++) varFns.push(() => i);
console.log(varFns.map(f => f()));

const letFns = [];
for (let j = 0; j < 5; j++) letFns.push(() => j);
console.log(letFns.map(f => f()));

const iifeFns = [];
for (var k = 0; k < 5; k++) ((kk) => iifeFns.push(() => kk))(k);
console.log(iifeFns.map(f => f()));
```

```text
[ 5, 5, 5, 5, 5 ]
[ 0, 1, 2, 3, 4 ]
[ 0, 1, 2, 3, 4 ]
```

Measured at bound 5 in writing: one shared `var` binding ends at 5 for every closure, while per-iteration `let` and IIFE bindings give 0 to 4. ([[languages/13-javascript/03-variables-hoisting-and-the-tdz|Lesson 03]] and [[languages/13-javascript/09-functions-scope-and-closures|lesson 09]].)

## Solution 5: the lost introduction, four ways
<!-- bite: 74614d05-1813-4ec9-940c-90828aa68a2c -->

```js
const person = { name: "Ada", greet() { return `hi ${this.name}`; } };
function callPlain(fn) { return fn(); }
console.log(person.greet());
try { callPlain(person.greet); } catch (e) { console.log(e.name); }
console.log(callPlain(person.greet.bind(person)));
console.log(callPlain(() => person.greet()));
```

```text
hi Ada
TypeError
hi Ada
hi Ada
```

Rules in order: method call binds the object; plain call in strict code binds `undefined` and the property read throws; `bind` fixes the object into the function; the arrow wrapper performs a fresh method call inside. ([[languages/13-javascript/10-this-and-arrow-functions|Lesson 10]].)

## Solution 6: your own queue puzzle — the reference trace
<!-- bite: f6a6bc45-9f7b-437b-bd81-6633dd6f694f -->

Because Exercise 6 asks for your own design, here is the reference puzzle and its measured trace; reconcile your table against the method, line by line, rather than expecting identical labels.

```js
async function f() {
  console.log("f1");
  await Promise.resolve();
  console.log("f2");
}
console.log("start");
f();
Promise.resolve().then(() => console.log("micro"));
setTimeout(() => {
  console.log("timer");
  Promise.resolve().then(() => console.log("micro in timer"));
}, 0);
console.log("end");
```

```text
start
f1
end
f2
micro
timer
micro in timer
```

Turns: script (`start`, `f1` sync-to-await, queue f-continuation then micro, timer scheduled, `end`); drain (`f2`, then `micro`); macrotask (`timer`, queueing its microtask); drain (`micro in timer`). Your puzzle passes if every printed line has a turn in your table and every table row prints. ([[languages/13-javascript/16-the-event-loop|Lesson 16]], Puzzles 3 and 4 combined.)

## Solution 7: additive delays, restructured
<!-- bite: 465e4164-9be6-4743-a8a0-c90524b56937 -->

```js
const delay = (ms, v) => new Promise(r => setTimeout(() => r(v), ms));
let t0 = Date.now();
await delay(25, "a");
await delay(15, "b");
console.log("sequential at least 40?", Date.now() - t0 >= 40);

t0 = Date.now();
const both = await Promise.all([delay(25, "a"), delay(15, "b")]);
console.log(both.join(","), "under 40?", Date.now() - t0 < 40);

const settled = await Promise.allSettled([
  delay(5, "ok"), Promise.reject(new Error("no")),
]);
console.log(settled.map(s => s.status).join(","));
```

```text
sequential at least 40? true
a,b under 40? true
fulfilled,rejected
```

Values keep input order under `all` while the waiting overlaps; `allSettled` reports both outcomes and handles the rejection, so the process exits 0. Elapsed claims are the measured inequalities, not exact milliseconds. ([[languages/13-javascript/17-promises-and-async-await|Lesson 17]].)

## Solution 8: the fatal rejection, then its cure
<!-- bite: 20caa85f-3f36-45e2-a87d-a30986c46d20 -->

Unhandled version, run separately — measured ending:

```text
before
after scheduling rejection
Error: nobody catches me
(node prints the stack trace, then exits)
exit code 1
```

Cured version (add the path where the promise is born):

```js
Promise.reject(new Error("nobody catches me"))
  .catch(e => console.log("caught:", e.message));
```

Measured cured ending: the two sync lines, then `caught: nobody catches me`, exit code `0`. The async-without-await variant (`async function boom() { throw new Error("async boom unhandled"); } boom();` between logs) measured the same shape: sync lines, trace, exit 1. Cure for that shape: `await` it inside `try`, or attach `.catch` to the returned promise. ([[languages/13-javascript/17-promises-and-async-await|Lesson 17]].)

## Solution 9: holes, three tools
<!-- bite: 6ea4f40a-f916-41cf-a245-6bd94e85bac5 -->

```js
const arr = [1, , 3];
console.log(arr.length, 1 in arr);
console.log(arr.map(x => x * 10));
const viaForOf = [];
for (const v of arr) viaForOf.push(v);
console.log(viaForOf, viaForOf.length);
const spread = [...arr];
console.log(1 in spread, spread[1]);
const sliced = arr.slice();
console.log(1 in sliced);
```

```text
3 false
[ 10, <1 empty item>, 30 ]
[ 1, undefined, 3 ] 3
true undefined
false
```

`map` skips and preserves the hole; `for...of`/spread ride the iterator, which yields `undefined` for the hole (dense copy, `1 in` true); `slice` copies slots faithfully (hole preserved, `1 in` false). ([[languages/13-javascript/08-arrays-and-their-caveats|Lesson 08]] and [[languages/13-javascript/13-symbols-iterators-and-generators|lesson 13]].)

## Solution 10: the lossy round trip, rebuilt
<!-- bite: 692fae70-9ad8-4e75-8475-6e5de26e8510 -->

First attempt, measured field by field (a record without the BigInt field, so text exists):

```js
const rec1 = { when: new Date(0), vals: [undefined, NaN], prob: undefined, fn: () => 1, n: 9007199254740993 };
console.log(JSON.stringify(rec1));
try { JSON.stringify({ amount: 10n }); } catch (e) { console.log(e.name); }
```

```text
{"when":"1970-01-01T00:00:00.000Z","vals":[null,null],"n":9007199254740992}
TypeError
```

The `prob` and `fn` fields are absent from the text, the array entries became `null`, the date became its ISO string, and the bare integer rounded to `9007199254740992`. Adding the BigInt field makes the whole `stringify` throw `TypeError` before any text exists.

Rebuilt landing, with replacer tagging the BigInt and a reviver restoring the date and the exact integer string:

```js
const record = {
  when: new Date(0),
  amount: 10n,
  ref: "9007199254740993",
};
const text = JSON.stringify(record,
  (k, v) => typeof v === "bigint" ? v.toString() + "n" : v);
const back = JSON.parse(text, (k, v) => {
  if (k === "when") return new Date(v);
  if (k === "amount") return BigInt(String(v).slice(0, -1));
  return v;
});
console.log(text);
console.log(back.when instanceof Date, back.amount, back.ref);
```

```text
{"when":"1970-01-01T00:00:00.000Z","amount":"10n","ref":"9007199254740993"}
true 10n 9007199254740993
```

The naive parse of the bare big number rounds to `9007199254740992` (Solution 3's ceiling in transit); the string form arrives exact. Function and `undefined` object fields do not survive any JSON trip — by the table, not by accident. ([[languages/13-javascript/19-json-and-data-caveats|Lesson 19]].)

## Solution 11: the corrupted original, then preserved
<!-- bite: 5676da76-05b3-4bdf-9b1c-dae6c96720df -->

```js
const entered = [10, 9, 80, 1];
const naive = entered.sort((a, b) => a - b);
console.log(naive, entered, naive === entered);

const entered2 = [10, 9, 80, 1];
const defended = entered2.slice().sort((a, b) => a - b);
console.log(defended, entered2);
```

```text
[ 1, 9, 10, 80 ] [ 1, 9, 10, 80 ] true
[ 1, 9, 10, 80 ] [ 10, 9, 80, 1 ]
```

The naive half corrupts the original (same array, identity true), so any second listing built from it starts from sorted order — the exercise's predicted sting. The defended half copies first. ([[languages/13-javascript/08-arrays-and-their-caveats|Lesson 08]].)

## Solution 12: the ASI hunt
<!-- bite: 3a93500d-7e0c-4098-bdee-4502db6a6a37 -->

```js
function ret() {
  return
  42;
}
console.log(ret());

function retFixed() {
  return 42;
}
console.log(retFixed());
```

```text
undefined
42
```

The newline after `return` ends the statement (automatic semicolon insertion); the `42` becomes an unreachable expression statement. The defended form puts the value on the return line. The bracket cousin from Trap 21: a line beginning `[0]` after `const first = values` indexes `values`, printing the element — same family, same cure (terminate statements, mind leading brackets). ([[languages/13-javascript/21-the-caveats-collected|Lesson 21]], Trap 16.)

## The JavaScript in this lesson
<!-- bite: 1dacc7d2-8ae0-4999-af8e-a47372fe5f0f -->

1. **Live-binding and capture fixes**: `let` per iteration and IIFE environments, measured at bound 5's pattern.
2. **Bound callbacks and wrappers**: The two defended hand-overs, printed working in Solution 5.
3. **Launched promises with combinators**: `all` for ordered values, `allSettled` for full reports, exit 0 with rejections handled.
4. **Replacer/reviver round trips**: Tagged BigInt strings and revived dates landing exact.
5. **Copy-then-sort**: `slice()` before a mutating sort wherever the original order must survive.

## Common pitfalls and traps found in grading your own work
<!-- bite: 7bc07f39-724f-4cbc-9e0a-2bb6c120dacd -->

1. **Reconciling to the prediction instead of the run.** The measured line wins disputes, including between your machine and these solutions — version-record and re-trace.
2. **Fixing Exercise 8 in place before recording exit 1.** The unrecorded crash teaches nothing; the file must show both endings in its history (comments) and end cured.
3. **Accepting "close" on Solutions 3 and 10.** Safe-ceiling lines are exact-value claims; off-by-one there is the lesson.
4. **Treating Solution 6's labels as required.** Your puzzle's labels are yours; the turns and queues are the graded substance.
5. **Leaving the top-level timer/immediate bonus as a claimed rule.** Both orders are correct results there. The stable inside-I/O order is the only rule the bonus can claim.

## Check your understanding
<!-- bite: 2a9bfbff-2d3d-4bb6-b919-0159f1d76cb4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f31b6e5d" -->
   Solution 3's second measured line (`MAX + 1 === MAX`, then `MAX + 1 === MAX + 2`) prints:

   - [ ] true, true
   - [x] false, true
   - [ ] true, false
   - [ ] false, false

   <details><summary>Answer</summary>

   `false, true`. `MAX + 1` and `MAX + 2` store the same double ($9007199254740992$), which is not `MAX` itself.

   </details>

2. <!-- q: mcq id="8c9d2061" -->
   In Solution 9, which copy reports `1 in copy` as false?

   - [ ] The spread copy
   - [ ] The `for...of` collection
   - [x] The `slice()` copy
   - [ ] None; all preserve the hole

   <details><summary>Answer</summary>

   `slice()` — it copies slots faithfully and keeps the hole, while iterator-driven copies densify to a present `undefined`.

   </details>

3. <!-- q: exact id="3d86c405" answer="1" -->
   Solution 8's unhandled version exits with which code?

   <details><summary>Answer</summary>

   `1`, after printing both sync lines and the trace. The cured version exits `0`.

   </details>

4. <!-- q: gap id="ab6e591e" answers="textual|retraced" -->
   When your run and a printed solution disagree, the lesson's rule is to record your version and ___ the mechanism until the differing line is explained.

   <details><summary>Answer</summary>

   Retrace it (re-derive by tracing the mechanism): queue table, conversion ladder, binding ownership. A differing line is a finding about context, not a typo to wave away.

   </details>

5. <!-- q: mcq id="148b7a66" -->
   Solution 11's naive half proves `naive === entered` is:

   - [ ] false; sort reports a copy
   - [x] true; sort mutated the original in place
   - [ ] undefined
   - [ ] true only for numeric comparators

   <details><summary>Answer</summary>

   `true`, printed in Solution 11. The defended half's `slice()` first is what preserves the entered order.

   </details>

6. <!-- q: open id="da16631c" -->
   Which two solutions are stated as relationships rather than exact outputs, and why?

   <details><summary>Answer</summary>

   Solution 7's elapsed times (stated as at-least-40 versus under-40, because exact milliseconds vary) and the timer/immediate bonus rows (order genuinely reverses at top level). Exact-value solutions like 3 and 10 admit no such slack.

   </details>

## Check your understanding: worked problems
<!-- bite: ed3f66bb-a690-410f-b469-e01edcaccb35 -->

Work each one before you open the answer.

1. <!-- q: exact id="283b83d0" answer="2119" -->
   Fresh money variant from Solution 2's pattern: prices 19.99, 0.07 and 1.13 converted by rounding each to hundredths, then summed as integers. What is the integer total?

   <details><summary>Answer</summary>

   `2119`: $1999 + 7 + 113 = 2119$, one operation per line — while the float route summed to `2118.9999999999995` in Solution 2's measured run.

   </details>

2. <!-- q: mcq id="415667bc" -->
   Predict Solution 12's first printed value for the newline-after-`return` function.

   - [ ] 42
   - [x] undefined
   - [ ] It throws SyntaxError
   - [ ] NaN

   <details><summary>Answer</summary>

   `undefined`. The return statement ended at the newline; `42` is unreachable (Solution 12).

   </details>

3. <!-- q: exact id="2319171e" answer="true" -->
   Predict: in Solution 10's rebuilt record, `back.when instanceof Date` is what?

   <details><summary>Answer</summary>

   `true` — the reviver rebuilt the date during parse, printed in Solution 10.

   </details>

4. <!-- q: open id="697d0fdb" -->
   Your Exercise 6 table predicted the timer before a microtask your code queued inside an earlier promise. Which solution turn corrects the table, and what is the rule?

   <details><summary>Answer</summary>

   Solution 6's drain rows: microtasks queued during a drain (or during a callback) run before the next macrotask. The timer turn only arrives once the microtask queue is empty.

   </details>

## Practice — independent task
<!-- bite: b67ff303-59f6-4655-ab69-11657d20421d -->

Re-run every exercise file once more from a clean terminal, recording `node --version` at the top of your reconciliation notes. For any line differing from these solutions, add a dated note naming the trap number and the traced mechanism, and keep the differing output beside the measured one.

**Done when** all twelve reconciliations match these solutions or carry a traced, version-recorded explanation — and your combined bonus exercise from [[languages/13-javascript/22-practice-exercises|lesson 22]] is filed with its own reconciliation.

## Tradeoffs, limits and extensions
<!-- bite: d4934893-d5ac-4e8b-9b57-b6a03a48e0df -->

Solutions trade the struggle of derivation for verification speed: they are exact where the mechanism is exact (values, identities, exit codes) and relational where reality is (elapsed times, phase orders at top level). The residual risk is copying instead of reconciling; the defence is the order of lessons — attempt first, read second — enforced by your own honesty, since no grader here can tell the difference except your future debugging speed.

## Before moving on
<!-- bite: 1bbdf887-306e-44cd-b3ec-7151e982b578 -->

**Done when** all twelve reconciliations agree with these measured solutions or carry traced explanations, Exercise 8 ends cured, and you can name the defended form for each trap without scrolling.

**Next:** nothing further in this subject — you have the language, its runtime, and its caveat checklist. Carry the `js-lab` folder and `VERSION.txt` into the framework subjects, where these same mechanisms run underneath every request.

## Related
<!-- bite: 260332df-1e4e-4b8d-92bc-90b161c40f15 -->

- [[languages/13-javascript/22-practice-exercises|Previous: Practice Exercises]]
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — the trap list these solutions discharge
- [[languages/13-javascript/index|JavaScript]] — the subject reading order, for revisits

## About this lesson
<!-- bite: b82ac6f3-dfb1-45f3-8583-8ac25ed0f204 -->

- **Level:** Intermediate. Lesson 23 of [[languages/13-javascript/index|JavaScript]]: measured solutions to the twelve reproduction exercises, with exact-value claims separated from relational ones.
- Every output quoted here was run on the authoring machine's recorded Node before printing, including the bound-5 closure lists of Solution 4 and the combined queue puzzle of Solution 6, each run as its own file. Run `node --version` where you work, record it, and reconcile against that record.
