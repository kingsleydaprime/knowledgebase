---
id: db06eca5-ccdc-4ae2-a752-9e77814f1a89
---

# The Event Loop

**One call stack runs one callback at a time; microtasks drain completely between callbacks, before the next timer or macrotask runs.**

## Before you start
<!-- bite: e8883a82-8d25-4286-b674-24b7f38bd893 -->

You should be able to read the promise and timer code of [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]] and [[languages/13-javascript/14-errors-and-exceptions|14 — Errors and Exceptions]], and run a file whose output you predict line by line. [[languages/13-javascript/17-promises-and-async-await|Lesson 17]] builds promises fully; here only `Promise.resolve().then(...)` and `setTimeout(..., 0)` are needed, as ordering devices.

After this lesson you will be able to:

1. Trace any ordering puzzle queue by queue: stack first, microtask queue drained completely, then one macrotask, then drain again.
2. Explain `await` ordering as microtask ordering, including why the ".then callback" always runs after the synchronous lines around it.
3. State honestly where Node stopped matching the browser picture in the runs of this lesson: `process.nextTick`, and timer-versus-immediate order at top level.

## What the event loop is
<!-- bite: 48d3b628-fb20-48fb-be62-11b7d778fad7 -->

Your code schedules two things to run "next": a promise callback and a zero-millisecond timer. The timer's time is already up. Why does the promise still go first, every time? Because "next" is not one queue. The runtime keeps at least two: a microtask queue, drained completely whenever the call stack empties and after every callback, and a macrotask queue (timers, I/O completions and their kin), from which exactly one callback is taken per turn. The loop is the alternation: empty the stack, drain microtasks to empty, take one macrotask, repeat. Every puzzle in this lesson is that alternation, traced.

## Think of it like this
<!-- bite: 4d8ddce8-1c12-4d9e-8b2c-8f7880ffeb41 -->

Think of a cook with two ticket rails. The urgent rail (microtasks) is cleared to the last ticket before anything else happens — even tickets pinned up while clearing it. Only when the urgent rail is empty does she take the next ticket from the ordinary rail (macrotasks: timers, network completions), cook it fully, then clear the urgent rail again.

**Where the picture stops working.** Real rails interleave by human judgement. The runtime's rule is mechanical and total: microtasks added during draining join the same drain, so a self-renewing microtask can starve every macrotask forever (Step 5 bounds this to three renewals so the run finishes). And in Node the ordinary rail is not one queue but a loop of phases — [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]] measures that difference; the two-queue model below is the part the browser and Node share, verified by the puzzles.

## Where we stopped
<!-- bite: 633b8fbe-1b1b-4e30-a547-a331b2e0f51b -->

`js-lab` holds files through `15-modules-esm-and-cjs.md`. This lesson adds `16-puzzle1.mjs` through `16-puzzle4.mjs`, one file per puzzle so each output is a clean run, plus `16-nexttick.mjs` probes in section "Node's own queue".

## Terms used in this lesson
<!-- bite: 4c30f861-bda1-4af4-8df5-ea6e9f7b08dc -->

1. **Call stack**: This is the pile of running function calls. Code runs only while the stack is non-empty; when it empties, the loop may take queued work.
2. **Microtask**: This is a small job run by the microtask queue: promise callbacks, `queueMicrotask` callbacks, and async/await continuations. The queue drains completely between macrotasks.
3. **Macrotask**: This is a larger scheduled callback — a timer firing, an I/O completion — taken one at a time from its queue, with a microtask drain after it.
4. **Event loop**: This is the repeating alternation: run the stack empty, drain microtasks, take one macrotask callback, drain again.
5. **nextTick queue**: This is Node's own urgent queue for `process.nextTick` callbacks, separate from promise microtasks. Its interleaving with microtasks is measured in this lesson, and it is not uniform.
6. **Starvation**: This is a queue that never empties because its jobs keep adding jobs, so later queues — timers included — never run.

## Worked example 1 — Puzzle 1: the timer loses to the promise
<!-- bite: e676d007-7b6f-46f9-9a98-413775e4c9e6 -->

<!-- bite: 93b7389a-e90c-4ab1-8c26-fd6c38604032 -->

```js
console.log("1 start");
setTimeout(() => console.log("4 timeout"), 0);
Promise.resolve().then(() => console.log("3 promise"));
console.log("2 end");
```

## Puzzle 1: the timer loses to the promise: what it prints
<!-- bite: dc89d16b-b4f6-4668-b683-aad978ce7407 -->

```text
1 start
2 end
3 promise
4 timeout
```

Queue trace, one turn at a time (the numbers are the printed labels, not step numbers):

| Turn | Stack runs | Microtask queue after | Macrotask queue after | Printed |
| --- | --- | --- | --- | --- |
| Script | `1`, schedule timer, schedule promise, `2` | promise callback waiting | timer callback waiting | 1 start, 2 end |
| Stack empty: drain microtasks | — | emptied by running the promise callback | timer still waiting | 3 promise |
| Take one macrotask | timer callback runs | — | emptied for next turn | 4 timeout |

The zero timer does not lose because it is slow. It loses because the rules never consult it while microtasks remain. "Zero milliseconds" means "eligible at the next timers turn", and microtasks drain before that turn exists.

**Done when** you can reproduce the table from the code without looking at the right-hand column.

## Puzzle 2: microtasks enqueued during draining queue behind existing ones
<!-- bite: 42931a01-7d77-4651-bb62-01c5c29be5ee -->

<!-- bite: c62e5a7d-00cb-4492-83ff-f927de110c2f -->

```js
console.log("A");
Promise.resolve().then(() => {
  console.log("B");
  Promise.resolve().then(() => console.log("C"));
});
Promise.resolve().then(() => console.log("D"));
console.log("E");
```

## Puzzle 2: microtasks enqueued during draining: what it prints
<!-- bite: 162c4449-ac3a-4f73-b38e-f8817fed2aa7 -->

```text
A
E
B
D
C
```

Queue trace:

| Turn | Action | Microtask queue afterwards | Printed now |
| --- | --- | --- | --- |
| Script runs | A prints; B-callback queued; D-callback queued; E prints | [B, D] | A, E |
| Drain: run B | B prints; C-callback enqueued at the tail | [D, C] | B |
| Drain: run D | D prints | [C] | D |
| Drain: run C | C prints | [] | C |
| Next macrotask turn | (none scheduled) | — | — |

The drain is a queue, not a stack: work added during draining waits its turn behind work already waiting. That single fact explains most "surprising" orderings in real promise chains ([[languages/13-javascript/17-promises-and-async-await|lesson 17]]).

**Done when** you can point at the row where `C` enters the queue and say who is ahead of it.

## Seeing the queues
<!-- bite: 4647f22f-14fc-431d-8b45-bc15d9eac90a -->

![The event loop queues in puzzle 1 where synchronous lines print 1 start and 2 end, the drained microtask queue prints 3 promise, and only then does the timer queue print 4 timeout](images/js-event-loop-queues.svg)

## Puzzle 3: await is a microtask in disguise
<!-- bite: 54668c67-4922-4440-823d-f9e405093ebe -->

<!-- bite: f883703e-7c29-4ccd-97b9-f28f78ff409d -->

```js
async function f() {
  console.log("f1");
  await Promise.resolve();
  console.log("f2");
}
console.log("start");
f();
Promise.resolve().then(() => console.log("micro"));
console.log("end");
```

## Puzzle 3: await is a microtask in disguise: what it prints
<!-- bite: 240c861f-92fc-47f8-af70-c92bfbee933e -->

```text
start
f1
end
f2
micro
```

Queue trace:

| Turn | Action | Queue afterwards | Printed now |
| --- | --- | --- | --- |
| Script | start prints; `f()` runs sync to its `await`, scheduling its continuation; the `.then` queues `micro`; end prints | [f-continuation, micro] | start, f1, end |
| Drain: f resumes | `f2` prints; `f` returns, fulfilling its promise | [micro] | f2 |
| Drain: micro callback | prints | [] | micro |

An async function runs synchronously until its first `await` — hence `f1` before `end`. The resumption after `await` is scheduled as a microtask, ahead of a `.then` queued after the call, because it was queued first. Awaiting an already-resolved promise still yields: `await` always defers the continuation to the microtask queue. [[languages/13-javascript/17-promises-and-async-await|Lesson 17]] uses this constantly.

**Done when** you can explain "async function always returns a promise" and "runs synchronously to the first await" as this one trace.

## Puzzle 4: microtasks drain after every timer callback, too
<!-- bite: 5d1a1808-8a3d-4b2b-b576-ddd19e88008c -->

<!-- bite: 852c6df3-069c-4b8a-99af-c98c1de9b6d4 -->

```js
console.log("sync 1");
setTimeout(() => {
  console.log("timer outer");
  Promise.resolve().then(() => console.log("micro in timer"));
  setTimeout(() => console.log("timer inner"), 0);
}, 0);
Promise.resolve().then(() => console.log("micro top"));
console.log("sync 2");
```

## Puzzle 4: microtasks drain after every timer: what it prints
<!-- bite: 9163b319-bcc3-4953-9ecd-33fe7cb994ba -->

```text
sync 1
sync 2
micro top
timer outer
micro in timer
timer inner
```

Queue trace:

| Turn | Runs | Queues afterwards | Printed now |
| --- | --- | --- | --- |
| Script | sync 1; outer timer scheduled; top microtask queued; sync 2 | micro: [top]; timers: [outer] | sync 1, sync 2 |
| Drain microtasks | top microtask | micro: []; timers: [outer] | micro top |
| One macrotask: outer timer | prints outer; queues inner microtask and inner timer | micro: [inner-micro]; timers: [inner] | timer outer |
| Drain microtasks | inner microtask | micro: []; timers: [inner] | micro in timer |
| One macrotask: inner timer | prints inner | all empty | timer inner |

The drain-after-each-callback rule is the whole lesson in this table: the inner microtask, created inside a timer, still runs before the next timer — even though its own timer was scheduled in the same breath.

**Done when** you can trace all five turns and defend every row from the two scheduling calls.

## Step 5: starvation, bounded so the run finishes
<!-- bite: 1a27c189-68e0-4d11-8733-4df7d4cfee74 -->

<!-- bite: f04fb3cb-6c24-4ce9-ab78-65898b560a71 -->

```js
let count = 0;
function requeue() {
  count++;
  console.log("micro requeue", count);
  if (count < 3) queueMicrotask(requeue);
}
queueMicrotask(requeue);
setTimeout(() => console.log("timer after micro requeues"), 0);
```

```text
micro requeue 1
micro requeue 2
micro requeue 3
timer after micro requeues
```

Each microtask enqueues the next, and the timer waits through all three — the drain-to-empty rule. The bounded version here was run and finished. The unbounded version (always requeue) follows by the same rule and was deliberately not run to completion: it would starve the timer indefinitely, freezing the program's timers while the stack stays busy in microtasks. Treat any self-renewing microtask chain as a hang you have chosen.

**Done when** you can state why the timer printed last without mentioning its delay.

## Node's own queue: process.nextTick, measured honestly
<!-- bite: 1c0456fa-ffc3-4a9e-a768-ca695e5c71c8 -->

<!-- bite: 08474f8a-bb23-4ce6-922b-57d6aad93a4b -->

Node adds a second urgent queue, for `process.nextTick` callbacks. The folklore says "nextTick always runs before promise microtasks". The runs of this lesson, on the authoring machine's recorded Node (`v26.13.1`), say something narrower — and the narrowing is the point:

| Where scheduled | Measured order |
| --- | --- |
| In a CommonJS file, top level | nextTick callback, then promise callback |
| In an ES module, top level | promise and `queueMicrotask` callbacks, then nextTick callback |
| Inside a timer callback | nextTick callback, then promise callback |
| Inside an `fs` read callback | nextTick callback, then promise callback |

## Node's own queue: the ES-module top-level run
<!-- bite: 42c9ce66-cebb-4534-9c52-d8991c441605 -->

Top level as an ES module:

```js
console.log("sync");
process.nextTick(() => console.log("nextTick"));
Promise.resolve().then(() => console.log("promise"));
console.log("sync end");
```

```text
sync
sync end
promise
nextTick
```

The same three scheduling lines in a `.cjs` (CommonJS) file printed `nextTick` before `promise`. Inside callbacks the nextTick-first order held in every run of this lesson. The ES-module top-level difference is a loading-phase effect also visible in [[languages/13-javascript/15-modules-esm-and-cjs|lesson 15]]'s "imports evaluate before the body" timing: during initial module evaluation, the microtask checkpoint and the loop's nextTick drain happen in the observed order. This lesson does not paper over it with a universal rule. If your code depends on nextTick-versus-promise order at the top of an ES module, record your Node version and test on it — that is the honest form of the rule today.

**Done when** you can state the four measured rows and which row is the exception.

## Where Node differs from the browser picture
<!-- bite: 7a511ca3-3db5-4a7d-8842-f5603593b8cc -->

<!-- bite: 7510a54d-921e-482c-ae44-4cfefafeeb80 -->

What the puzzles verified identically in both models: stack empties, microtasks drain completely, one macrotask runs, drain again. `queueMicrotask` and promise callbacks are both microtasks in both. Where Node goes beyond the browser picture:

1. **Phases instead of one macrotask queue.** Node's loop walks named phases — timers, pending callbacks, poll (I/O), check (`setImmediate`), close callbacks — draining urgent queues between phases and callbacks. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Lesson 20]] traces them with runs.
2. **The nextTick queue**, above: a Node-only urgent queue with the measured, context-dependent ordering just shown.
3. **Timer against immediate at top level is unordered.** Repeated runs of a top-level `setTimeout(0)` against `setImmediate` printed both orders on the authoring machine. Inside an I/O callback, `setImmediate` won every time measured. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Lesson 20]] gives the runs; the lesson here is that top-level order between those two is not a rule to build on.

Claims beyond these rows — exact phase timings, thread-pool completion orders — belong to [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]], where they were measured, or are left unclaimed.

## The JavaScript in this lesson
<!-- bite: 451366ef-db6e-43d4-ac36-d6fddfd5e988 -->

1. **`setTimeout(fn, 0)`**: This schedules `fn` as a macrotask eligible at the next timers turn. Zero means "soon", never "before microtasks".
2. **`Promise.resolve().then(fn)`** and **`queueMicrotask(fn)`**: These schedule microtasks. Both run when the current drain reaches them, before any pending macrotask.
3. **`await` in an async function**: This runs the function synchronously to the `await`, then schedules the resumption as a microtask.
4. **`process.nextTick(fn)`**: This is Node's own urgent queue. Its order against microtasks depends on where it is scheduled, per the measured table.
5. **`setImmediate(fn)`**: This is Node's check-phase macrotask, usually the "run after I/O soon" tool. Against a zero timer at top level its order varied between runs.

## Common pitfalls and traps
<!-- bite: 072d023d-688d-4e97-90de-cadcb75b3930 -->

1. **Expecting a zero timer to beat a promise.** Microtasks drain first, always, in every puzzle above.
2. **Treating `await` as instant for resolved values.** The continuation is queued as a microtask, so surrounding synchronous lines and earlier-queued microtasks run first.
3. **Believing enqueued-during-drain microtasks jump the queue.** They join the tail (Puzzle 2: `C` after `D`).
4. **Self-renewing microtasks.** An unbounded chain starves timers and I/O forever. The bounded run in Step 5 is the shape; remove the bound and you have a hang.
5. **Quoting "nextTick always first" without context.** Top-level ES-module evaluation measured the opposite order on the recorded Node. State where scheduled, and your version.
6. **Depending on top-level timer-versus-immediate order.** Both orders occurred across identical runs. Inside I/O callbacks the immediate won consistently — use that context deliberately or not at all.

## Check your understanding
<!-- bite: 4df090bb-8fbc-42cc-b60d-15dded3553d0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ffedc97f" -->
   Puzzle 1 prints `3 promise` before `4 timeout`. The rule responsible is:

   - [ ] Timers need at least one millisecond, promises need none
   - [x] The microtask queue drains completely before the next macrotask is taken
   - [ ] Promises run on a separate thread
   - [ ] The timer was scheduled second

   <details><summary>Answer</summary>

   The drain rule. The timer was already eligible; the loop simply never consults the timer queue while microtasks remain.

   </details>

2. <!-- q: mcq id="9480cb4b" -->
   Puzzle 2 prints `B`, then `D`, then `C`. Why is `C` after `D` although `C` was created by `B`'s callback?

   - [ ] `C` is a macrotask
   - [x] Draining is a queue: `C` joined the tail, behind the already-queued `D`
   - [ ] `B` returns before `C` is scheduled
   - [ ] Promises created in callbacks are deferred a full turn

   <details><summary>Answer</summary>

   Queue order. When `B` runs, `D` is already waiting, so the newly enqueued `C` goes behind it — Puzzle 2's table.

   </details>

3. <!-- q: exact id="b66439ba" answer="end" -->
   In Puzzle 3, the synchronous line printed right after `f1` is which word?

   <details><summary>Answer</summary>

   `end`. `f` ran synchronously to its `await`, then the script's own `end` line printed before any microtask ran — `start, f1, end, f2, micro`.

   </details>

4. <!-- q: gap id="f12a7368" answers="microtask" -->
   After a timer callback runs, the runtime drains the ___ queue before taking the next timer.

   <details><summary>Answer</summary>

   Microtask queue. Puzzle 4's inner microtask ran between the outer and inner timers for exactly this reason.

   </details>

5. <!-- q: mcq id="1397ce3e" -->
   At the top level of an ES module on the recorded Node, scheduling `process.nextTick` then a promise callback printed:

   - [x] Promise callback first, then the nextTick callback
   - [ ] NextTick callback first, always
   - [ ] Both after a zero timer
   - [ ] It throws in modules

   <details><summary>Answer</summary>

   Promise first, in that context — the measured exception row. In CommonJS top level, timer callbacks and I/O callbacks, nextTick ran first.

   </details>

6. <!-- q: open id="d7051e57" -->
   A microtask keeps requeueing itself unconditionally. What happens to a pending zero timer, and what did the bounded version in Step 5 prove?

   <details><summary>Answer</summary>

   The timer never runs: the drain never empties, so no macrotask turn arrives — starvation. The bounded run (three requeues, then `timer after micro requeues`) measured the mechanism without hanging the machine.

   </details>

## Check your understanding: worked problems
<!-- bite: 534524c2-db42-4bb9-830b-7b934d069ccd -->

Work each one before you open the answer. Predict each output in full before opening the answer.

1. <!-- q: mcq id="6634edd4" -->
   A script logs `sync`, schedules a promise callback logging `micro`, schedules a zero timer logging `timer`, then ends. Predict the full printed order.

   - [ ] sync, timer, micro
   - [x] sync, micro, timer
   - [ ] micro, sync, timer
   - [ ] timer, micro, sync

   <details><summary>Answer</summary>

   `sync, micro, timer`. The stack prints sync and schedules both; the microtask drain runs `micro`; the next macrotask turn runs the timer — Puzzle 1's shape.

   </details>

2. <!-- q: mcq id="de72dc57" -->
   Predict Puzzle 2 with the labels changed: sync `X`, first promise prints `P` and queues `Q`, second queued promise prints `R`, then sync `Y`. Full order?

   - [ ] X, P, Q, R, Y
   - [x] X, Y, P, R, Q
   - [ ] X, P, R, Y, Q

   <details><summary>Answer</summary>

   `X, Y, P, R, Q`. Both sync lines print before the drain; inside the drain, `Q` (created by `P`) queues behind the already-waiting `R`.

   </details>

3. <!-- q: exact id="fb12025c" answer="micro" -->
   In Puzzle 3's labels, which callback prints last of the two microtask-queue entries?

   <details><summary>Answer</summary>

   `micro`. The awaited continuation (`f2`) was queued by the earlier `await`, so it drains ahead of the `.then` queued after the call.

   </details>

4. <!-- q: open id="5ce16fee" -->
   Inside a timer callback you schedule a promise callback and a second zero timer. State the next three events in order and the rule for each.

   <details><summary>Answer</summary>

   The timer callback finishes; the promise callback runs (microtasks drain after every macrotask); then the second timer runs (next macrotask turn) — Puzzle 4's last three rows.

   </details>

## Practice — independent task
<!-- bite: 2483bd56-cd10-4981-af3f-2124c697bb6d -->

Write `16-puzzle.mjs` of your own design containing: two sync lines, a nested promise pair (a promise whose callback queues another), an async function with an `await` between two logs, and a zero timer that queues a promise. Predict the full output in a comment at the top before running, then run and reconcile every line against your queue trace.

**Done when** your predicted order matches the run exactly across at least eight printed lines, and you can defend each line with a turn of the loop.

## Tradeoffs, limits and extensions
<!-- bite: 92542b51-5826-4997-9e3c-815d41c11319 -->

The two-queue model is the shared core — browser and Node both drain microtasks between macrotasks — and it is enough to predict every puzzle run here. Node's phases, its nextTick queue, and its thread pool decide *which* macrotask arrives at a given turn; [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]] measures those arrivals and keeps the claims to what repeated runs showed. The practical payoff is a debugging method: when order surprises you, write the queue table for the first turn. The surprise almost always becomes a row you had not drawn.

## Before moving on
<!-- bite: e1db6424-a21b-4237-85df-7f0fc6fb58e4 -->

**Done when** you can trace all four puzzles queue by queue from memory, explain `await` as a queued microtask, state the starvation rule, and quote the nextTick table row for ES-module top level with its version caveat.

**Next:** [[languages/13-javascript/17-promises-and-async-await|17 — Promises and Async/Await]]. The loop explains the order; promises are the values whose ordering you will now shape deliberately.

## Related
<!-- bite: 6bcfbb9c-5e43-4e83-b890-df8524cbbad6 -->

- [[languages/13-javascript/15-modules-esm-and-cjs|Previous: Modules: ESM and CJS]]
- [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]] — chains, errors and combinators on this loop
- [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|The Runtime: How Node Runs Your Code]] — phases, nextTick and blocking, measured
- [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|What Express Is and a First App]] — this loop answering one request at a time, in context

## About this lesson
<!-- bite: 1a06b3a6-4167-4373-bc19-d8eda6c689cd -->

- **Level:** Intermediate to Advanced. Part of [[languages/13-javascript/index|JavaScript]], the first centrepiece: call stack, microtask and macrotask queues, four traced ordering puzzles, starvation, and Node's measured differences.
- Every puzzle output here was run on the authoring machine before printing, on its recorded Node `v26.13.1` (see the subject index). The orderings in Puzzles 1 to 4 are the shared browser-and-Node rules; the nextTick and timer-versus-immediate rows are stated exactly as observed there, repeated runs included. Run `node --version` where you work, record it, and re-run the puzzle files against that record.
