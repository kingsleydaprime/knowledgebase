---
id: 179a5fdf-11b5-468c-861d-41093c2ad8cf
---

# The Runtime: How Node Runs Your Code

**Node runs your JavaScript on one main thread through loop phases — timers, poll, check, close — with heavy work offloaded to a thread pool.**

## Before you start
<!-- bite: 3494c545-c73b-4eb3-a472-bd9d2df13ecd -->

You should be able to trace the two-queue model of [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]] and run multi-file modules from [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules: ESM and CJS]]. This lesson replaces the browser's single macrotask queue with Node's measured phases, keeping every claim to runs repeated on the recorded Node.

After this lesson you will be able to:

1. Name Node's loop phases in order and place timers, I/O callbacks, `setImmediate` and close callbacks in them.
2. Explain why a synchronous blocking loop delays a due timer by its full duration, measured at 250 ms.
3. State what runs on the main thread, what the thread pool does, and how process exit codes report success and failure.

## What the Node runtime is
<!-- bite: 43684ccd-cc3f-4dd8-9ef2-c3cafb0b04c7 -->

[[languages/13-javascript/16-the-event-loop|Lesson 16]]'s model had one macrotask queue. Node's real loop is a cycle of named phases with different kinds of callbacks in each, plus its own urgent queues. Your JavaScript still runs one callback at a time on the main thread — a blocking loop blocks everything, measured below. What Node adds around that thread: a poll phase where file and network completions land, timers and check phases with distinct eligibility rules, a `process.nextTick` queue, and a thread pool (libuv) that executes file I/O and cryptographic work off the main thread and delivers results back as callbacks. The browser shares the microtask drain; the phase machinery is Node's own.

## Think of it like this
<!-- bite: ad396e24-a927-4ad5-acaa-a2769587216e -->

Think of a station master walking a fixed round of platforms. At the timers platform, only trains whose departure time has arrived are running. At the poll platform, whatever just pulled in from the network or the filesystem is unloaded. At the check platform, the "run me as soon as this round finishes" messages are read immediately. Between every announcement, the urgent notices (nextTick and microtasks) are cleared before the walk continues.

**Where the picture stops working.** Trains on a round can be compared by timetable. Node's top-level comparison between a zero timer and a check-phase immediate has no timetable — the same programme printed both orders across runs. The round explains eligibility; it does not promise that order at the top level, and this lesson's honesty lives in that gap.

## Where we stopped
<!-- bite: 7735c2f1-0223-4088-af92-5249059e804d -->

`js-lab` holds files through `19-clone.mjs`. This lesson adds `20-runtime.mjs` (blocking, argv, versions), `20-phases.mjs` (the fs-callback ordering), and two exit probes run from the command line.

## Terms used in this lesson
<!-- bite: 6eba7e3b-86a2-41ea-86c3-ac42d60b7d10 -->

1. **Main thread**: This is the single thread running your JavaScript callbacks one at a time. While it runs synchronous code, nothing else JavaScript-side progresses.
2. **Event loop phases**: These are the round's stops in order: timers, pending callbacks, idle/prepare, poll, check, close callbacks. This lesson measures timers, poll and check directly.
3. **Poll phase**: This is where I/O completions are delivered — an `fs.readFile` callback runs here once its read finishes.
4. **Check phase**: This is where `setImmediate` callbacks run, in the iteration after the current poll activity.
5. **Thread pool**: This is libuv's worker set executing blocking jobs (file reads, `crypto.pbkdf2`) off the main thread; results return as poll-phase callbacks.
6. **Exit code**: This is the number a process ends with: `0` for normal completion, `1` for an uncaught failure, or an explicit `process.exit(n)` value.

## Step 1: phases, placed by runs inside an I/O callback
<!-- bite: 2d3c0156-229b-46e7-9677-0340008b59dc -->

<!-- bite: e58e8954-5ebb-4ca2-a5f7-ccb04ee0fbd4 -->

```js
import fs from "node:fs";
console.log("top sync");
fs.readFile(import.meta.url, () => {
  console.log("inside fs callback");
  setTimeout(() => console.log("timeout 0 inside fs"), 0);
  setImmediate(() => console.log("setImmediate inside fs"));
  process.nextTick(() => console.log("nextTick inside fs"));
  Promise.resolve().then(() => console.log("promise inside fs"));
});
setTimeout(() => console.log("timeout 0 top"), 0);
setImmediate(() => console.log("setImmediate top"));
```

## Step 1: phases, placed by runs inside an I/O callback: what it prints
<!-- bite: f2285012-fa64-4c8f-bb94-3e420d96d853 -->

Measured, repeated runs of this file (the `timeout 0 top` / `setImmediate top` pair swapped places between runs; the inside-fs order below held on every run):

```text
top sync
inside fs callback
nextTick inside fs
promise inside fs
setImmediate inside fs
timeout 0 inside fs
```

Reading it as phases: the top-level pair runs in whichever of the timers or check phases the first iteration reaches with work ready — hence both orders on different runs, stated plainly rather than smoothed. The fs callback runs in poll. From inside poll, the urgent queues drain first (nextTick, then the promise callback — [[languages/13-javascript/16-the-event-loop|lesson 16]]'s table), then the loop proceeds to check, where the immediate runs in this same iteration, while the zero timer waits for the timers phase of the next iteration. That is why, inside I/O, immediate beat zero timer on every measured run.

**Done when** you can place each of the six lines in a phase or drain, and say which pair is unordered at top level.

## Step 2: blocking code freezes the round
<!-- bite: 7808a6c3-477a-47fd-bed4-8bb61af71c2a -->

<!-- bite: 43c6c06b-2a78-4b57-9f07-c54db674b5a3 -->

```js
const start = Date.now();
setTimeout(() => {
  console.log("timer callback ran after ms:", Date.now() - start);
}, 0);
const end = Date.now() + 250;
while (Date.now() < end) {}
console.log("blocking loop done");
```

```text
blocking loop done
timer callback ran after ms: 250
```

The zero timer became due immediately and ran 250 ms late, behind the synchronous loop, because the main thread executes one thing at a time and the loop was that thing. This is the fact behind every "the server froze" investigation: long synchronous work (a huge parse, an accidental quadratic loop) delays every timer, request and promise continuation behind it, by exactly its duration. Async APIs exist so the round can keep walking while work proceeds elsewhere.

**Done when** you can explain the 250 in the output as queueing behind the main thread, not as timer inaccuracy.

## Seeing the phases
<!-- bite: fe5ab5b9-68b5-4c58-9fa9-c909f23eaaf6 -->

![Node loop phases timed in lesson 20 running timers then pending callbacks then poll then check for setImmediate then close callbacks, with the honest note that a top level zero timer against setImmediate reversed between runs](images/js-node-phases.svg)

## Step 3: the thread pool works while the round walks
<!-- bite: 89bee921-8aec-47d5-8168-ff6c894c0f64 -->

<!-- bite: d22ecb0b-c46a-4542-a893-53d5abc9def6 -->

```js
import crypto from "node:crypto";
crypto.pbkdf2("password", "salt", 100000, 32, "sha256", (err, key) => {
  console.log("pbkdf2 callback, key bytes", key.length);
});
console.log("pbkdf2 started, sync continues");
```

```text
pbkdf2 started, sync continues
pbkdf2 callback, key bytes 32
```

The synchronous line printed first: password hashing ran off the main thread in the pool, and its callback arrived later through poll. File reads behave the same way (Step 1's `fs.readFile`). The pool is finite (libuv's default size is a configuration this lesson does not depend on); what matters here is the division of labour — JavaScript orchestration on the main thread, blocking system work on pool threads, results rejoining as poll callbacks. A busy main thread still delays those rejoins, exactly as Step 2's timer waited.

**Done when** you can say which thread ran the hashing and which thread printed the sync line.

## Worked example 1: process facts, argv, and the recorded version
<!-- bite: ad8f7981-26f9-4c2c-a815-20f769d9145a -->

<!-- bite: 284be24f-08f6-4db8-8737-2f9a69cf060f -->

```js
console.log(process.argv.slice(2));
console.log(process.versions.node);
console.log(typeof globalThis.window);
console.log(typeof globalThis.setTimeout, typeof globalThis.queueMicrotask);
```

Run as `node 20-runtime.mjs hello world` it printed (on the authoring machine):

```text
[ 'hello', 'world' ]
26.13.1
undefined
function function
```

`process.argv` begins with the Node executable and the script path, so user arguments start at index 2 — the `slice(2)` is the lesson, and it was measured with the two arguments above. `process.versions.node` is the runtime's own version record (the same `v26.13.1` the course records, without the `v`). There is no `window` in Node: `typeof globalThis.window` is `undefined`, while timers and `queueMicrotask` are present functions on the global. Browser code reaching for `window` fails here by absence, not by error — a `typeof` probe is how such portability questions are answered.

**Answer:** the process object is Node's window into its own runtime: arguments, versions, platform facts. Record `process.versions.node` beside `node --version` when a run matters.

## Worked example 2: exit codes report the ending
<!-- bite: 14e4131a-357d-46d9-906f-e5a0cbdc6018 -->

<!-- bite: ba65d1f1-fc77-4644-b1d5-16d895ddfe3d -->

```bash
node 20-runtime.mjs hello world; echo "exit code: $?"
```

Three measured endings from this lesson's probes:

| Ending | Command shape | Exit code |
| --- | --- | --- |
| Normal completion | a file that simply finishes | 0 |
| Explicit exit | `process.exit(3)` after a log line | 3 (the line after it never prints) |
| Uncaught throw | `throw new Error("uncaught")` unhandled | 1, with the stack trace printed |

[[languages/13-javascript/17-promises-and-async-await|Lesson 17]]'s unhandled rejection lands in the third row (exit 1). `process.exit(n)` stops the process at once with code `n`, skipping pending callbacks — a deliberate tool for CLI endings, and a way to strand queued work if used carelessly mid-flight. Shell scripts and task runners read these codes; a program that ends 0 while having failed to do its work is lying to them.

**Answer:** success, deliberate exit, and failure are three different numbers; know which one yours ends with and why.

## Worked example 3: timers, intervals, and clearing
<!-- bite: 66199ffd-c967-42a6-98c9-a4aa3744a70b -->

<!-- bite: 9778d7da-c115-422f-97e7-c816192fab12 -->

```js
let count = 0;
const iv = setInterval(() => {
  count++;
  console.log("interval tick", count);
  if (count >= 2) clearInterval(iv);
}, 10);
console.log("interval scheduled");
```

```text
interval scheduled
interval tick 1
interval tick 2
```

An interval re-queues itself as a macrotask each firing until cleared; the clear inside the second firing stops the third. Measured here with the sync line first, then two ticks. An uncleared interval keeps the process alive — the loop has pending work — which is why servers (with their listening sockets) run until stopped, and why a forgotten interval in a script makes it hang at the end. `clearTimeout`/`clearInterval` with the returned handle is the cancellation tool.

**Answer:** pending timers are pending life; clear what you no longer need or the process stays.

## The JavaScript in this lesson
<!-- bite: 76a0f5e8-c810-4195-a28a-307c9ec1c029 -->

1. **Loop phases**: Timers (due `setTimeout` callbacks), poll (I/O completions including `fs` and pool results), check (`setImmediate`), and close callbacks, cycled with urgent-queue drains between.
2. **`setImmediate(fn)`**: This schedules into check. Inside an I/O callback it beat a zero timer on every measured run; at top level against a zero timer the order varied.
3. **`process.nextTick(fn)`**: This is Node's urgent queue, ordered against microtasks per [[languages/13-javascript/16-the-event-loop|lesson 16]]'s measured table — context decides, version recorded.
4. **`process.argv` / `process.versions`**: These expose invocation arguments (user args from index 2) and runtime version facts.
5. **`process.exit(code)`**: This ends the process now with the given code, abandoning pending callbacks. Normal completion is `0`; uncaught failure is `1`.
6. **Thread pool offload**: `fs` operations and `crypto.pbkdf2` run on libuv pool threads and return via poll; the main thread stays free to walk its round.

## Common pitfalls and traps
<!-- bite: d07bc0bb-9704-494b-8045-207b73da79d6 -->

1. **Building on top-level timer-versus-immediate order.** Identical runs printed both orders. Inside I/O callbacks the immediate won consistently — use contexts whose order was measured, or none.
2. **Blocking the main thread and blaming timers.** A 250 ms sync loop delayed a due timer by 250 ms, measured. Long synchronous work is queueing delay for everything.
3. **Assuming async APIs run on the main thread.** Pool work (files, hashing) runs elsewhere and rejoins via poll; only orchestration is main-thread.
4. **Quoting nextTick order as a universal.** [[languages/13-javascript/16-the-event-loop|Lesson 16]]'s table: it depends where scheduled, including the ES-module top-level exception on the recorded Node.
5. **Ending processes with the wrong code.** `process.exit(3)` measured 3; uncaught failures end 1. Scripts that only finish "without error text" but exit 1 break their callers.
6. **Leaking intervals.** An uncleared `setInterval` keeps the loop — and the process — alive indefinitely. Clear handles you create.

## Check your understanding
<!-- bite: b6086f33-9072-4df5-bf8d-a0170a800556 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f212213c" -->
   Inside an `fs.readFile` callback, `setImmediate` against a zero timer printed, on every measured run:

   - [ ] Timer first
   - [x] setImmediate first — check phase of this iteration beats next iteration's timers phase
   - [ ] Random per run
   - [ ] The promise microtask first, then timer

   <details><summary>Answer</summary>

   `setImmediate` first, held on every repetition in Step 1. The immediate is eligible in the current iteration's check phase; the zero timer waits for the next timers phase.

   </details>

2. <!-- q: exact id="5d779ddc" answer="250" -->
   A zero timer is scheduled, then the main thread busy-loops for 250 ms. About how many milliseconds after scheduling does the timer callback run?

   <details><summary>Answer</summary>

   About `250` — measured exactly in Step 2 because the callback waited behind the synchronous loop for its whole duration.

   </details>

3. <!-- q: mcq id="c142fd44" -->
   Repeated identical top-level runs of `setTimeout(0)` against `setImmediate` showed:

   - [x] Both orders on different runs
   - [ ] Timer always first
   - [ ] Immediate always first
   - [ ] They never both run

   <details><summary>Answer</summary>

   Both orders occurred (Step 1). At top level neither phase has a guaranteed head start; inside I/O callbacks the immediate's win was consistent.

   </details>

4. <!-- q: gap id="831ee411" answers="2" -->
   User command-line arguments in `process.argv` start at index ___.

   <details><summary>Answer</summary>

   `2`, after the executable path and the script path — measured with `hello world` in Worked example 1.

   </details>

5. <!-- q: mcq id="614dbd3b" -->
   `crypto.pbkdf2` with a callback: where does the hashing run, and where does the callback print?

   - [ ] Both on the main thread
   - [x] Hashing on a thread-pool thread; callback delivered on the main thread via poll
   - [ ] Hashing on the main thread; callback on a pool thread
   - [ ] Both on pool threads

   <details><summary>Answer</summary>

   The work runs in the pool while the main thread continues (the sync line printed first, Step 3); the callback rejoins on the main thread in poll.

   </details>

6. <!-- q: open id="d49b5c49" -->
   A script prints all its expected output yet its caller shell treats it as failed. What single number explains it, and which endings produce 0, 1 and a custom code?

   <details><summary>Answer</summary>

   The exit code. Normal completion ends `0`; an uncaught throw or unhandled rejection ends `1` with a trace; `process.exit(n)` ends with exactly `n` — all three measured in Worked example 2.

   </details>

## Check your understanding: worked problems
<!-- bite: edf5dd01-cf3e-4ffd-975b-446f1da4b927 -->

Work each one before you open the answer.

1. <!-- q: exact id="c0a32e9c" answer="check" -->
   The `setImmediate` callbacks run in which named phase of Node's loop?

   <details><summary>Answer</summary>

   The check phase — the phase that runs right after poll in each iteration.

   </details>

2. <!-- q: mcq id="20d6d52a" -->
   Predict the measured exit code: a script whose last acts are a log line, then `process.exit(3);`, then another log line.

   - [ ] 0, because the first log printed
   - [x] 3, and the second log line never prints
   - [ ] 1, the standard failure code
   - [ ] undefined

   <details><summary>Answer</summary>

   `3`. `process.exit` ends the process at once with the given code, as measured; code after it does not run.

   </details>

3. <!-- q: exact id="a5f157dc" answer="poll" -->
   An `fs.readFile` completion callback runs in which phase?

   <details><summary>Answer</summary>

   Poll — where I/O completions are delivered, and the context from which Step 1's inside-fs ordering was measured.

   </details>

4. <!-- q: open id="1cfaa83b" -->
   A server's timers all fire late by roughly a constant amount during one expensive request handler. Name the mechanism and the fix direction.

   <details><summary>Answer</summary>

   The handler's synchronous work blocks the main thread, so every due callback queues behind it (Step 2's 250 ms shape). The fix direction is to move the expensive work off the synchronous path — async APIs/thread pool or smaller chunks — so the round keeps walking.

   </details>

## Practice — independent task
<!-- bite: 6b2dad26-db68-437c-9a4d-c12d7af0a2f3 -->

Write `20-phases.mjs` from Step 1, run it five times, and record the orders. Then write a variant whose only difference is doing the same scheduling inside a timer callback, run it five times, and compare which orders are stable.

**Done when** your five-run records show the top-level pair reversing at least once (or you note its absence honestly with your version), the inside-callback orders stable, and each stable order explained by its phase.

## Tradeoffs, limits and extensions
<!-- bite: b1c3d40f-9dd1-4752-8fba-1ebf5ab1b75f -->

Node's phase loop trades the browser's single-queue simplicity for systems observability: I/O, timers and immediates each have a named home, and heavy work leaves the main thread to a pool. The costs measured here are the ones to respect: top-level order between some phases is genuinely unordered, the main thread remains one-at-a-time, and urgent-queue order against nextTick is context-shaped. [[languages/13-javascript/21-the-caveats-collected|Lesson 21]] gathers these runtime traps with the language ones; the Express course builds servers on exactly this round.

## Before moving on
<!-- bite: f584b56e-7737-420e-bb9d-c7d2ce91440c -->

**Done when** you can place callbacks in phases from a run, explain blocking delay quantitatively, say what the pool does, and read an exit code as a report.

**Next:** [[languages/13-javascript/21-the-caveats-collected|21 — The Caveats Collected]]. Every trap from the course, one checklist, a runnable repro each — the lesson this subject was built towards.

## Related
<!-- bite: dd0b2f80-70e9-4b14-a1be-07a01789bfe1 -->

- [[languages/13-javascript/19-json-and-data-caveats|Previous: JSON and Data Caveats]]
- [[languages/13-javascript/16-the-event-loop|The Event Loop]] — the two-queue core these phases extend
- [[backend/frameworks/node/index|Node.js]] — the runtime subject, continuing from here
- [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|What Express Is and a First App]] — the loop answering requests

## About this lesson
<!-- bite: 403e021b-40bd-4ba3-8591-31d8f67ec1cd -->

- **Level:** Advanced. Part of [[languages/13-javascript/index|JavaScript]]: Node's loop phases measured, main-thread blocking quantified, thread-pool offload, argv and versions, and exit codes.
- Every ordering and exit claim here was run repeatedly on the authoring machine's recorded Node `v26.13.1` before printing, including the five-run reversals noted. Phase internals beyond the measured placements are named as the loop's structure, not as timed guarantees. Run `node --version` where you work, record it, and run the same files against that record.
