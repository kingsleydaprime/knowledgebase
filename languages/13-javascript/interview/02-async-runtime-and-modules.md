---
id: 49c29701-08f7-499e-86c0-f236f75b9870
kind: interview-bank
---

# JavaScript Interview Questions: Async, Runtime and Modules

The second half of the JavaScript round: ordering, promises, modules and the runtime underneath them. Every ordering below was derived queue by queue first, then run on Node `v26.13.1` — the traces and the runs agree, and where Node's own queues break the browser picture, the question says so with its version attached. Each question links to the lesson in [[languages/13-javascript/index|the JavaScript course]] that teaches it.

## Ordering

### Event-loop ordering puzzles
<!-- q: interview id="89dd080d" level="intermediate" hot="2" -->

Predict both programs in full before running them. First: sync lines, a zero timer, and a promise whose callback queues another promise. Second: an async function, a plain `.then` queued after its call, and the sync lines around them.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Puzzle one prints `A sync`, `E sync`, `B micro`, `C nested micro`, `D timer`: both sync lines finish first (the stack empties), then microtasks drain completely — including `C`, enqueued *during* the drain, joining the tail of the same drain — and only then does the timer macrotask run.
- A zero-millisecond timer loses to every microtask not because it is slow but because the loop never consults the timer queue while microtasks remain. "Zero" means eligible at the next timers turn.
- Puzzle two prints `top 1`, `load start`, `top 2`, `load resumed`, `plain micro`: an async function runs synchronously to its first `await`, so `load start` precedes `top 2`; the resumption after `await` is a microtask queued before the `.then` registered after the call, so it drains first.
- `await` on an already-resolved promise still yields: the continuation is queued as a microtask, always.
- The method worth naming out loud: stack first, drain microtasks to empty (entries added during draining join the tail), then take exactly one macrotask, drain again.

```js
console.log("A sync");
setTimeout(() => console.log("D timer"), 0);
Promise.resolve().then(() => {
  console.log("B micro");
  Promise.resolve().then(() => console.log("C nested micro"));
});
console.log("E sync");
// A sync / E sync / B micro / C nested micro / D timer
```

```js
async function load() {
  console.log("load start");
  await Promise.resolve();
  console.log("load resumed");
}
console.log("top 1");
load();
Promise.resolve().then(() => console.log("plain micro"));
console.log("top 2");
// top 1 / load start / top 2 / load resumed / plain micro
```

**Follow-up:** Inside a timer callback you queue a promise and a second zero timer. What runs next, in what order?

**Detail worth adding:** The timer callback finishes, then microtasks drain (the promise callback), then the second timer runs as the next macrotask — the drain-after-every-macrotask rule, measured as Puzzle 4 in the lesson. If the interviewer pushes on Node specifically: Node adds its own `process.nextTick` queue, and at ES-module top level on Node `v26.13.1` the promise callback ran *before* the nextTick callback, reversing the folklore order — quote the context and version, never a universal rule ([[languages/13-javascript/16-the-event-loop|lesson 16]]).

**Revise:** [[languages/13-javascript/16-the-event-loop|The Event Loop]].

</details>

### Microtask starvation
<!-- q: interview id="a036dd6e" level="intermediate" hot="1" -->

A microtask keeps queueing another microtask. What happens to the pending timer — and how do you prove the mechanism without hanging the machine?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The drain runs until the microtask queue is *empty*, and each renewal adds one more entry — so an unconditional self-renewing chain never lets the drain finish, and no macrotask turn ever arrives. The timer, I/O callbacks and rendering all starve behind it.
- The bounded version here (three renewals, then stop) prints `sync done`, `micro 1`, `micro 2`, `micro 3`, `timer` — the identical rule, with a finish line so the run completes.
- This is a hang you choose in code, not a race: any unbounded `queueMicrotask` loop, promise chain that re-queues itself, or `await` in a tight `while` with an always-true condition does it.
- The escape hatches schedule *macrotasks*: `setTimeout(..., 0)` or `setImmediate` yields a full turn, breaking the drain.
- Naming the failure mode matters for the fix: the program is not slow, it is not deadlocked on a lock — it never reaches the turn where timers live.

```js
let n = 0;
function again() {
  n += 1;
  console.log("micro", n);
  if (n < 3) queueMicrotask(again);
}
queueMicrotask(again);
setTimeout(() => console.log("timer"), 0);
console.log("sync done");
// sync done / micro 1 / micro 2 / micro 3 / timer
```

**Follow-up:** A tight recursive `await Promise.resolve()` loop with a counter that stops at a million — same hang?

**Detail worth adding:** Same shape, slower fuse: each iteration queues a microtask continuation, the drain never empties while the counter runs, and timers wait out the whole million. Bounded microtask work is legitimate; unbounded is starvation with extra steps. Scheduling the next chunk with a timer macrotask is the standard cooperative-yield fix ([[languages/13-javascript/16-the-event-loop|lesson 16]]).

**Revise:** [[languages/13-javascript/16-the-event-loop|The Event Loop]].

</details>

## Promises

### Choosing a combinator
<!-- q: interview id="6df051c5" level="intermediate" hot="2" -->

You have several promises to combine. How do `all`, `allSettled`, `race` and `any` differ — and which do you reach for when?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `Promise.all`: fulfils with values in *input order* if all fulfil; rejects with the first rejection *in time* (not first in the list). All-or-nothing.
- `Promise.allSettled`: never rejects; fulfils with one `{status, value}` or `{status, reason}` record per input, in input order. The full report.
- `Promise.race`: takes the *first settlement of either kind* — a fast rejection beats a slow fulfilment. Timeouts are built this way.
- `Promise.any`: takes the *first fulfilment*, ignoring rejections that arrive earlier; if every input rejects, it rejects with an `AggregateError` listing all reasons.
- The selection sentence: all-or-nothing (`all`), full report (`allSettled`), first answer (`race`), first success (`any`) — pick by which settlement you actually want to win.

```js
try {
  await Promise.all([Promise.resolve(1), Promise.reject(new Error("boom"))]);
} catch (e) {
  console.log("all:", e.message); // all: boom
}
const settled = await Promise.allSettled([
  Promise.resolve(1), Promise.reject(new Error("no")),
]);
console.log(settled.map((s) => s.status).join(",")); // fulfilled,rejected
console.log(await Promise.any([
  Promise.reject(new Error("x")), Promise.resolve("backup"),
])); // backup
console.log(await Promise.race([
  new Promise((r) => setTimeout(() => r("slow"), 20)),
  Promise.resolve("ready"),
])); // ready
```

**Follow-up:** `all` rejects fast — do the other promises keep running, and can their rejections hurt you?

**Detail worth adding:** Yes and yes: the inputs are already running and `all` cannot cancel them, and a later rejection from a losing input still needs a handler or it becomes an unhandled rejection (next-but-one question). That is why fan-out code either uses `allSettled` or attaches handlers to every input regardless of which combinator arbitrates ([[languages/13-javascript/17-promises-and-async-await|lesson 17]]).

**Revise:** [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]].

</details>

### The sequential-await pitfall
<!-- q: interview id="e2c23ff9" level="intermediate" hot="2" -->

Two independent waits, $25$ ms and $15$ ms, are awaited one after another. How long does the code take, and how do you restructure it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Sequentially, at least $40$ ms ($25 + 15$): the second timer only starts after the first `await` resumes. The run confirms `at least 40ms: true`.
- Concurrently — launch both promises first, then `await Promise.all([...])` — both timers start together, so the total is the maximum, under $40$ ms here. The run confirms both halves.
- Values print in input order either way: `Promise.all` preserves order, so concurrency costs you nothing in readability of the result.
- The pitfall's shape: independent `await`s written in sequence look harmless line by line and add latency forever, growing with every step added.
- The rule: sequence only what truly depends; launch independent work, then combine.

```js
const delay = (ms, v) => new Promise((r) => setTimeout(() => r(v), ms));
let started = performance.now();
await delay(25, "a");
await delay(15, "b");
console.log("sequential at least 40ms:", performance.now() - started >= 40);
// sequential at least 40ms: true
started = performance.now();
const pa = delay(25, "a");
const pb = delay(15, "b");
console.log(await Promise.all([pa, pb]), "under 40ms:", performance.now() - started < 40);
// [ 'a', 'b' ] under 40ms: true
```

**Follow-up:** Launching everything at once is fast. When is unlimited concurrency itself the bug?

**Detail worth adding:** When the downstream is the scarce resource — a thousand simultaneous fetches against one server, or memory for a thousand in-flight bodies. Then the launch-first shape stays, but a bound goes in front of it (the capstone's hand-rolled semaphore over `fetch` is the course's worked example). Concurrency first, bound second, sequence only for real dependencies ([[languages/13-javascript/17-promises-and-async-await|lesson 17]]).

**Revise:** [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]].

</details>

### Unhandled rejection in Node
<!-- q: interview id="1fdce03b" level="intermediate" hot="2" -->

A promise rejects and nobody catches it. What does Node do — exactly, including the exit behaviour?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- On the recorded Node (`v26.13.1`), the two sync lines print, then Node prints the error and its stack trace naming the file, and exits with code $1$. Measured, not folklore: the unhandled run ended `exit:1`.
- The handled twin — the same rejection with `.catch(...)` attached — printed `before`, `after scheduling`, `caught: handled one` and exited $0$.
- Node treats a rejection with no handler at the end of its turn as a fatal failure report, not a warning to scroll past (browsers surface the same event in the console without a process exit — there is no process to exit).
- The easy-to-miss shape: calling an `async` function without `await` or `catch` and never capturing the returned promise is the same bug — the rejection belongs to nobody.
- The habit: every promise gets a rejection path where it is born — `catch`, `try`/`await`, or a handling combinator.

```js
console.log("before");
Promise.reject(new Error("nobody catches me"));
console.log("after scheduling");
// before / after scheduling / Error: nobody catches me (stack trace) / exit 1
```

```js
console.log("before");
Promise.reject(new Error("handled one"))
  .catch((e) => console.log("caught:", e.message));
console.log("after scheduling");
// before / after scheduling / caught: handled one / exit 0
```

**Follow-up:** The rejection is caught, but an hour later. Is that soon enough?

**Detail worth adding:** Node reports unhandled rejections at the turn where no handler exists yet — attaching one in the same turn is the safe shape, and code that attaches handlers late (after an `await` elsewhere, say) can still trip the fatal path depending on timing. Attach at creation: the promise and its plan for failure should be written in the same breath ([[languages/13-javascript/17-promises-and-async-await|lesson 17]]).

**Revise:** [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]].

</details>

### Async error propagation
<!-- q: interview id="c7b3f7fb" level="intermediate" hot="1" -->

An inner async function throws. Who catches it, and what changes if the outer function merely *returns* the inner promise?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The throw inside `inner` rejects its promise; `await inner()` inside `outer` rethrows that reason as a throw in `outer`, whose own promise rejects — so one `try`/`catch` around `await outer()` catches the original `inner fail`, message intact.
- Returning the promise (`return inner()`) instead of awaiting it still propagates the *settlement*: awaiting the outer call rejects with the same reason — the second half of the run.
- What returning-without-await does *not* give you: a `try` block around the bare call catches only synchronous throws around creation. The rejection belongs to the returned promise; nobody is awaiting it inside the `try`.
- `finally` (promise form) runs on either settlement and passes it through — unless it throws or returns a rejected promise, which replaces the settlement. [[languages/13-javascript/14-errors-and-exceptions|Lesson 14]]'s `finally` replacement rule, scheduled.
- Chain errors skip fulfilment links to the nearest `catch`, which may recover by returning a value — unwinding with microtask scheduling.

```js
async function inner() { throw new Error("inner fail"); }
async function outer() { await inner(); }
try {
  await outer();
} catch (e) {
  console.log("outer catch:", e.message); // outer catch: inner fail
}
async function returnsInner() { return inner(); }
try {
  await returnsInner();
} catch (e) {
  console.log("returned promise still rejects:", e.message);
  // returned promise still rejects: inner fail
}
```

**Follow-up:** `outer` catches, logs, and rethrows a new error. What should the new error carry?

**Detail worth adding:** The cause: wrap with `new Error("...", { cause: e })` so the chain survives in logs — the promise-age version of [[languages/13-javascript/14-errors-and-exceptions|lesson 14]]'s `cause` chains. Swallowing the original into a bare new message is how production traces lose the layer that actually failed ([[languages/13-javascript/17-promises-and-async-await|lesson 17]]).

**Revise:** [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]].

</details>

## Modules

### ESM vs CJS, and live bindings
<!-- q: interview id="db698a37" level="intermediate" hot="1" -->

How do ESM and CJS modules differ in loading — and what does it mean that an ESM import is a *live binding*?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- ESM imports are resolved and evaluated *before* the importing module's body runs, in dependency order; the importer's names are bindings into the exporter's variables, not copies.
- So when `bump()` changes the exported `count`, the importer's next read of `count` sees the new value: the run prints $0$, bumps, prints $1$. A destructured CJS `require` copies the value at require time and would still read $0$.
- CJS `require` runs on demand when the line executes, evaluates the file *once* and caches the exports object — requiring twice returns the same object ([[languages/13-javascript/15-modules-esm-and-cjs|lesson 15]]'s `one evaluation` run).
- Interop is asymmetric in practice: ESM can import CJS (default export is `module.exports`), CJS requiring ESM was historically refused and now works under conditions — version-shaped, so record your Node and test on it.
- Circular imports expose the model: a module read while its dependency is mid-evaluation hits the dead zone — the binding exists, uninitialised, `ReferenceError` at top level.

```js
// counter.mjs
export let count = 0;
export function bump() { count += 1; }
```

```js
// main.mjs
import { count, bump } from "./counter.mjs";
console.log(count); // 0
bump();
console.log(count); // 1 — live binding, not a snapshot
```

```js
// lib.cjs
exports.answer = 42;
```

```js
// main.cjs
const { answer } = require("./cjs-lib.cjs");
console.log(answer); // 42 — a copy taken at require time
```

**Follow-up:** Mocking in tests: why does the live binding make ESM awkward to stub?

**Detail worth adding:** Because the importer's `count` is not a writable local — you cannot assign to an imported binding, so tests stub at the module boundary (a fake module, an injected dependency) rather than patching the imported name after the fact. CJS's cached mutable exports object is patchable, which is convenience and footgun in one ([[languages/13-javascript/15-modules-esm-and-cjs|lesson 15]]).

**Revise:** [[languages/13-javascript/15-modules-esm-and-cjs|Modules: ESM and CJS]].

</details>

### Top-level await
<!-- q: interview id="f4a421f8" level="intermediate" hot="1" -->

What does top-level `await` do to the module that uses it — and to the module that imports it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- In an ES module, `await` may appear at top level: the module's evaluation suspends at the `await` and resumes as a microtask when the awaited promise settles — the two-file run shows `dep before await`, `dep after await`, then the importer's body.
- Dependents wait: a module importing a top-level-await module does not run its body until the dependency finishes evaluating, so `main body:` prints last with the settled value ready.
- It is ESM-only: CJS files have no top-level `await` (wrap in an async function or use `.then`).
- The cost to name: top-level `await` makes module graph evaluation asynchronous — importers higher up the graph are suspended too, which surprises in cycles and in slow initialisation.
- The disciplined use is initialisation that must complete before dependents run (config, a connection); anywhere else, an exported async `init()` keeps the graph synchronous and the waiting explicit.

```js
console.log("before await");
const value = await Promise.resolve("ready");
console.log("after:", value);
// before await / after: ready
```

```js
// dep.mjs
console.log("dep before await");
const value = await Promise.resolve("ready value");
console.log("dep after await");
export { value };
```

```js
// main.mjs
import { value } from "./dep.mjs";
console.log("main body:", value);
// dep before await / dep after await / main body: ready value
```

**Follow-up:** A library uses top-level `await` to fetch config at import. What breaks for its consumers?

**Detail worth adding:** Every importer now suspends until that fetch settles — and if it never settles or rejects, the whole graph stalls or fails at import time, before any of the consumer's own error handling exists. Top-level `await` in code you *consume* is a hidden async boundary; only use it in entry points you own ([[languages/13-javascript/15-modules-esm-and-cjs|lesson 15]]).

**Revise:** [[languages/13-javascript/15-modules-esm-and-cjs|Modules: ESM and CJS]].

</details>

## Runtime honesty

### GC and engines — what is reference, what is measured
<!-- q: interview id="da693371" level="advanced" hot="0" -->

What does the engine do with garbage, and how much of that answer is measured fact versus reference knowledge?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Measured here: `WeakMap` keys must be objects (a string key throws `TypeError`, shown below), and entries are permitted to vanish when the key object becomes unreachable — the *permission* is the contract, not a timing promise.
- Measured here: `typeof globalThis.gc` is `undefined` in a plain run — there is no collect-now button unless the host exposes one (`--expose-gc`), so no honest test can assert *when* collection happens.
- [reference] V8 basics, not measured in this course: engines tier code from interpreter to optimising JIT as hot loops prove stable, and garbage collection is generational (young objects collected cheaply and often, survivors promoted, old generation collected rarely with marking). Labelled reference because no run in this bank can see tiering events.
- [reference] The practical corollaries people actually use: allocation churn in hot loops costs GC pauses; reachable is the only retention rule (a forgotten reference in a closure, a cache `Map`, or a timer keeps the graph alive); `WeakMap`/`WeakSet` exist so caches do not pin their keys.
- The interview move is the labelling itself: say which claims you measured (weak-key lifetime contract, no `gc` handle) and which are engine reference — conflating them is the tell.

```js
const weak = new WeakMap();
const key = {};
weak.set(key, 1);
console.log(weak.get(key)); // 1
try { weak.set("text", 1); } catch (e) { console.log(e.constructor.name); }
// TypeError — keys must be objects
console.log(typeof globalThis.gc); // undefined without --expose-gc
```

**Follow-up:** A `Map` cache grows forever. Is that a GC bug?

**Detail worth adding:** No — every entry is reachable from the cache itself, so the collector is correctly keeping live data; the bug is the cache having no eviction rule. Reachability is the whole law: the collector frees the unreachable, and only the program decides what stays reachable ([[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]]).

**Revise:** [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|The Runtime: How Node Runs Your Code]].

</details>

### Single-threaded, yet async scales
<!-- q: interview id="0d432440" level="advanced" hot="2" -->

JavaScript is single-threaded. Why doesn't that make it useless for servers — and what should you never do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- One call stack runs one callback at a time. While code waits on I/O it is *not* on the stack: the wait happens in the OS and Node's thread pool, and completions re-enter as callbacks. "Single-threaded" describes user code; the waiting is parallel underneath.
- What it costs: a blocking line freezes everything — the run below shows a $120$ ms busy loop delaying even a $0$ ms timer (`start`, `blocking done`, `timer fired late`). Long synchronous work is the one unforgivable sin on this runtime.
- What it buys: no data races in user code, no locks, no interleavings mid-statement — the event loop's determinism that the ordering puzzles rely on.
- Scaling out is still horizontal: multiple processes (the cluster pattern), multiple containers/machines behind a load balancer, and `worker_threads` when CPU work must genuinely run beside the loop. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Lesson 20]] measured Node's pool doing file work while the loop walks its phases.
- The working rule: keep callbacks short, move waits off the stack (async I/O), move heavy CPU to workers or other processes, and measure before optimising anything.

```js
console.log("start");
const until = Date.now() + 120;
while (Date.now() < until) {}
console.log("blocking done");
setTimeout(() => console.log("timer fired late"), 0);
// start / blocking done / timer fired late
```

**Follow-up:** The loop is shared, so one slow request handler delays every other request. How do you answer that in an interview without hand-waving?

**Detail worth adding:** Concede the mechanism, then bound it: handlers must stay short (that is the discipline, and the blocking run is the proof of its price), with queueing delay measured in milliseconds when they do; then scale the *number of loops* — processes per core, containers per fleet — which is how Node servers actually grow. "Single-threaded per process, many processes per machine" is the complete sentence ([[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]]).

**Revise:** [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|The Runtime: How Node Runs Your Code]].

</details>

## Related

- [[languages/13-javascript/interview/index|JavaScript interview prep]] — how this bank fits the round
- [[languages/13-javascript/interview/01-the-language-round|The Language Round]] — the first file of this bank
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — the runtime traps with repros
- [[backend/interview/index|Backend interview prep]] — where the Node runtime questions continue
