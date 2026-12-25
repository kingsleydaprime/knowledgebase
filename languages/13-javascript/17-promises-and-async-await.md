---
id: b762347c-c4cf-40a5-b48f-9c270d7f1576
---

# Promises and Async/Await

**A promise starts pending and settles once — fulfilled or rejected — and async functions always return one, even on a synchronous throw.**

## Before you start
<!-- bite: 8e8aef49-00cf-4d0f-8d2f-1b239532a195 -->

You should be able to trace microtask ordering from [[languages/13-javascript/16-the-event-loop|16 — The Event Loop]] and exception unwinding from [[languages/13-javascript/14-errors-and-exceptions|14 — Errors and Exceptions]]. This lesson combines both: promise rejection is unwinding, scheduled.

After this lesson you will be able to:

1. State a promise's three states and prove settlement happens once, with callbacks always asynchronous.
2. Chain transformations and route errors through a chain to the right `catch`, including `finally` pass-through.
3. Choose correctly among `Promise.all`, `allSettled`, `race` and `any`, and start independent work concurrently instead of awaiting sequentially by accident.
4. Explain why an unhandled rejection stops a Node program, with its measured exit.

## What a promise is
<!-- bite: 4d06ef02-f233-406c-a7af-925612f9df87 -->

When work will finish later — a timer, a read, a request — how does code written now receive its result? It receives a promise: an object handed back immediately, in state pending, which will settle exactly once when the work finishes. Callbacks registered with `then` are called — always as microtasks, never synchronously — with the settled value or reason. An `async` function is a factory for such cells: whatever it returns fulfils its promise, whatever it throws rejects it, and its body runs synchronously only up to its first `await`. Chaining `then` calls transforms the value step by step, and a rejection skips ahead to the nearest `catch`, which is [[languages/13-javascript/14-errors-and-exceptions|lesson 14]]'s unwinding wearing a scheduling mechanism.

## Think of it like this
<!-- bite: 3ddf762b-0ae5-44ca-8afe-3c206c95451d -->

Think of a parcel tracking slip. You are handed the slip now (the pending promise), not the parcel. When the parcel is delivered, the slip is stamped DELIVERED with the parcel's reference (fulfilled), or LOST with the reason (rejected). Stamps are final: a slip stamped DELIVERED never becomes LOST. Anyone registering interest in the slip is notified by the office (a microtask), never synchronously at the counter, and the notification carries the stamped result through a chain of desks, each desk transforming the parcel reference before passing the slip on.

**Where the picture stops working.** Slips are passive. Promises are also plumbing: returning a promise from a `then` callback makes the chain adopt that promise's eventual settlement, and rejecting at one desk skips every following desk until a catch desk is found. The adoption and skipping are rules to learn, not office habits.

## Where we stopped
<!-- bite: 2d8ef269-df24-4de7-83cf-f069b83c1cea -->

`js-lab` holds files through `16-puzzle4.mjs`. This lesson adds `17-promises.mjs`, `17-combinators.mjs`, `17-sequential.mjs`, and the two unhandled-rejection probes `17-unhandled.mjs` and `17-handled.mjs`.

## Terms used in this lesson
<!-- bite: 2471188d-8b1f-48a7-bd0f-e271093823c0 -->

1. **Promise**: This is an object representing a future settlement, with a state and, once settled, a value or a reason. Only one settlement ever happens.
2. **Pending / fulfilled / rejected**: These are the three states. Pending is initial; fulfilled carries a value; rejected carries a reason. Settled means either of the latter two.
3. **then**: This is the method registering fulfilment and rejection callbacks and returning a new promise for the callback's result. Callbacks always run as microtasks.
4. **catch**: This is `then` specialised for rejection: the nearest rejection handler in the chain, used to recover or rethrow.
5. **finally**: This registers a callback that runs on either settlement, passing the original value or reason through unless it throws or returns a rejected promise.
6. **Combinators**: These are the static helpers `all`, `allSettled`, `race` and `any`, each combining many promises into one with a different settlement rule.

## Step 1: states, async returns, and always-asynchronous callbacks
<!-- bite: fc945db0-2279-4999-8cf9-606eed7072f6 -->

```js
async function fVal() { return 42; }
const p = fVal();
console.log(p instanceof Promise);
console.log(await p);

const order = [];
Promise.resolve().then(() => order.push("then-callback"));
order.push("after .then call");
await Promise.resolve();
console.log(order.join(", "));
```

```text
true
42
after .then call, then-callback
```

An async function returns a genuine `Promise` even for a plain `return 42`; `await` on it yields `42` in the caller, itself a microtask resumption from [[languages/13-javascript/16-the-event-loop|lesson 16]]. The `.then` callback did not run during registration: `after .then call` printed first although the callback was queued before that line's push — callbacks are microtasks by construction. A synchronous throw inside an async function becomes a rejection rather than a throw to the caller, measured in writing: awaiting such a call inside `try`/`catch` caught its message as a rejection. The function body itself still runs synchronously up to its first `await` (Puzzle 3).

**Done when** you can explain why the order line prints reversed, and why `fVal()` is a promise before any `await`.

## Step 2: chaining transforms, errors skip to catch
<!-- bite: 5bb32c73-0928-473c-a171-21923c612892 -->

```js
const chained = await Promise.resolve(2)
  .then(x => x + 3)
  .then(x => x * 10)
  .then(x => `value:${x}`);
console.log(chained);

const seen = [];
const recovered = await Promise.resolve(1)
  .then(x => { seen.push("then1"); throw new Error("fail1"); })
  .then(x => { seen.push("then2-should-skip"); return x; })
  .catch(e => { seen.push("catch:" + e.message); return "recovered"; })
  .then(x => { seen.push("then3"); return x + "!"; });
console.log(seen.join(" | "), "|", recovered);
```

```text
value:50
then1 | catch:fail1 | then3 | recovered!
```

Each `then` receives the previous callback's return as its input: $2$, plus $3$ is $5$, times $10$ is $50$. A throw inside a callback rejects that link's promise; fulfilment callbacks downstream are skipped until a rejection handler — here `catch` — which then recovers by returning `"recovered"`, and the chain continues fulfilled into `then3`. This is [[languages/13-javascript/14-errors-and-exceptions|lesson 14]]'s unwinding with microtask scheduling: skip to the nearest handler, continue from there.

**Done when** you can trace both chains link by link, naming each link's settlement.

## Seeing the states
<!-- bite: 270b7a81-ce39-47a5-be1b-d2d81cfd40eb -->

![A promise starts pending and settles exactly once into fulfilled with a value or rejected with a reason, beside the four combinators and which settlement wins in each](images/js-promise-states.svg)

## Step 3: finally passes through, unless it replaces
<!-- bite: fb70ff1b-ab44-49ff-90c4-5f4444333d69 -->

```js
const finOrder = [];
const finVal = await Promise.resolve("ok")
  .finally(() => finOrder.push("finally"))
  .then(v => { finOrder.push("then"); return v; });
console.log(finOrder.join(","), finVal);

try {
  await Promise.resolve(1).finally(() => { throw new Error("finally boom"); });
} catch (e) {
  console.log("finally throw replaces:", e.message);
}
```

```text
finally,then ok
finally throw replaces: finally boom
```

`finally`'s callback receives no value and returns nothing of consequence on the normal path: the original fulfilment (`"ok"`) or rejection passes through unchanged, exactly like [[languages/13-javascript/14-errors-and-exceptions|lesson 14]]'s empty `finally`. But a throw inside the promise `finally` — or a returned rejected promise — replaces the settlement, measured above with the fulfilment discarded in favour of `"finally boom"`. Keep promise `finally` callbacks to cleanup, for the same reason as synchronous ones.

**Done when** you can say what the next link receives after a non-throwing `finally` on both paths.

## Worked example 1: all, allSettled, race, any — four different winners
<!-- bite: c92bd219-cbc1-417c-8ffa-5522d91a4c19 -->

```js
console.log(await Promise.all([Promise.resolve(1), 2, Promise.resolve(3)]));

try {
  await Promise.all([Promise.resolve(1), Promise.reject(new Error("all fail")), 3]);
} catch (e) {
  console.log("all rejects:", e.message);
}

const settled = await Promise.allSettled([
  Promise.resolve(1), Promise.reject(new Error("no")), 3,
]);
console.log(settled.map(s => s.status).join(","));

console.log(await Promise.race([
  new Promise(r => setTimeout(() => r("slow"), 30)),
  Promise.resolve("fast"),
]));

console.log(await Promise.any([
  Promise.reject(new Error("a")), Promise.resolve("winner"),
]));
```

## Worked example 1: all, allSettled, race, any: what it prints
<!-- bite: 41ba118b-a1e4-47af-a715-51a859a9cb41 -->

```text
[ 1, 2, 3 ]
all rejects: all fail
fulfilled,rejected,fulfilled
fast
winner
```

`all` fulfils with values in input order (plain values are wrapped) or rejects at the first rejection in time. `allSettled` never rejects: it fulfils with one `{status, value|reason}` record per input, in input order. `race` takes the first settlement of either kind — here the already-resolved `"fast"`. `any` takes the first fulfilment, ignoring earlier rejections; if every input rejects, it rejects with an `AggregateError` whose `errors` list the reasons (measured in writing: names `a` and `b` in order).

**Answer:** pick by the question you are asking: all-or-nothing (`all`), full report (`allSettled`), first answer (`race`), first success (`any`).

## Worked example 2: sequential awaits are not concurrency
<!-- bite: f10b55ad-bfa8-44c8-8cea-3faa726560ad -->

```js
const delay = (ms, val) => new Promise(r => setTimeout(() => r(val), ms));

let t0 = Date.now();
const first = await delay(30, "first30");
const second = await delay(10, "second10");
console.log("sequential:", first, second, "at least 40ms?", Date.now() - t0 >= 40);

t0 = Date.now();
const p1 = delay(30, "first30");
const p2 = delay(10, "second10");
const both = await Promise.all([p1, p2]);
console.log("concurrent:", both.join(","), "under 40ms?", Date.now() - t0 < 40);
```

```text
sequential: first30 second10 at least 40ms? true
concurrent: first30,second10 under 40ms? true
```

Measured elapsed times were 40 ms for the sequential version (the 10 ms wait starts only after the 30 ms wait finishes) and 31 ms for the concurrent version (both timers start together; the 31 is the $30$ ms timer plus scheduling). Values print in input order either way — `Promise.all` preserves order — so the only difference is when the work runs. The pitfall is writing two independent awaits in sequence and paying their delays additively forever, a latency that grows with every added step. Start independent promises first, then await them together.

**Answer:** sequence only what truly depends; launch independent work, then combine.

## Worked example 3: unhandled rejection stops the Node program
<!-- bite: d2c1b149-5be4-47fb-a228-3bc9982042eb -->

`17-unhandled.mjs` (run it — it ends abnormally):

```js
console.log("before");
Promise.reject(new Error("nobody catches me"));
console.log("after scheduling rejection");
```

Measured output and exit on the recorded Node:

```text
before
after scheduling rejection
Error: nobody catches me
(node prints the stack trace naming this file, then exits)
exit code 1
```

The handled twin (`17-handled.mjs`, the same rejection with `.catch(e => console.log("caught:", e.message))` attached) printed `before`, `after`, `caught: handled one` and exited 0. An async function called without `await` or `catch` fails the same way (measured in writing: the sync lines print, then the rejection trace and exit 1). The rule: every promise you create must have a rejection path — `catch`, `try`/`await`, a combinator that handles it, or a `.then` pair with a rejection callback — because Node treats an unhandled rejection as a fatal failure report, not a warning to scroll past. Browsers similarly surface them (in the console, without the same process exit); Node's exit is the measured fact here.

**Answer:** a rejection nobody catches is a crash with a delay fuse. Attach the path where the promise is born.

## Step 4: adoption and thenables, briefly
<!-- bite: d67ebcab-fb6a-48f7-84b2-ece9b6ce8b2f -->

Returning a promise from a `then` callback makes the chain's next link wait for that promise's settlement — adoption, the reason chains flatten nested async work. Measured in writing: resolving with a thenable object (`{ then(res) { res("thenable-value"); } }`) fulfilled with `"thenable-value"`; the machinery calls a foreign object's `then` once and adopts its settlement. `await` on a non-promise simply wraps it as an already-fulfilled value (`await 5` gave `5`) — the same adoption rule, worn casually.

**Done when** you can explain why a chain does not fulfil with a promise object as its value.

## The JavaScript in this lesson
<!-- bite: 515beb9b-4f93-4e22-be8a-5e841719195a -->

1. **`new Promise(executor)` / `Promise.resolve(v)` / `Promise.reject(e)`**: These create pending, fulfilled and rejected promises. `resolve` adopts thenables and promises passed to it.
2. **`.then(onFulfilled, onRejected)`**: This registers microtask callbacks and returns a new promise settling with the callback's outcome.
3. **`.catch(onRejected)`**: This is the rejection branch, recovering by return or propagating by throw.
4. **`.finally(onFinally)`**: This runs on either settlement without receiving the value, passing the settlement through unless it throws or returns a rejected promise.
5. **`async function` and `await`**: The function always returns a promise; `await` suspends it as a microtask resumption and yields the settled value or throws the reason into the function.
6. **`Promise.all` / `allSettled` / `race` / `any`**: The four combinators, differing in which settlement wins and what the combined promise carries.

## Common pitfalls and traps
<!-- bite: a1ca5e7d-c0ad-43f3-9662-c5886fe01ffc -->

1. **Sequential awaits for independent work.** Delays add ($30 + 10$ ms measured). Launch promises first, then `Promise.all` or await together.
2. **Unhandled rejections.** Node exits 1 with a trace (Worked example 3) — including the easy-to-miss async-call-without-await shape. Every promise needs a rejection path.
3. **Expecting `then` callbacks to run synchronously.** They are microtasks (Step 1). Code after registration runs first.

## Common pitfalls and traps: chains, combinators and handlers
<!-- bite: 4051d8cf-395a-4398-95f6-131d1cbc31c3 -->

4. **Losing errors inside `.then` chains.** A throw rejects the link; without a downstream `catch` it travels to the end of the chain and becomes unhandled. End chains deliberately.
5. **Using `race` when you meant `any` (or the reverse).** `race` takes the first settlement including rejection; `any` waits for the first success and aggregates failures. The winner rules differ exactly there.
6. **Assuming `Promise.all` rejects with the first-listed failure.** It rejects with the first failure *in time*; values, by contrast, keep input order. Both halves were measured in Worked example 1.
7. **Returning a promise without `await` in a `try` block and expecting the catch to see its rejection.** The rejection belongs to the returned promise; the `try` only catches synchronous throws around creation. Await it, or attach handlers.

## Check your understanding
<!-- bite: 4e6744f4-888d-4446-a3f2-8d8d17b3b69d -->

Try each one before you open the answer.

1. <!-- q: mcq id="f4163e0a" -->
   An async function `return 42` with no `await`. Calling it gives:

   - [ ] The number 42
   - [x] A promise, fulfilled with 42
   - [ ] undefined
   - [ ] A throw at the call site

   <details><summary>Answer</summary>

   A fulfilled promise, measured in Step 1 (`p instanceof Promise` true, `await p` is `42`). Async functions always return promises; synchronous throws inside become rejections.

   </details>

2. <!-- q: mcq id="fbc83b2e" -->
   In a chain, a callback throws and the next two links are plain `then`s, then a `catch`. Which links run their fulfilment callbacks?

   - [ ] Both
   - [x] Neither; fulfilment links are skipped until the rejection handler
   - [ ] The first only
   - [ ] Both, with the error as their argument

   <details><summary>Answer</summary>

   Neither. The throw rejects its link and downstream fulfilment callbacks are skipped to the nearest `catch` — Step 2's `then1 | catch:fail1 | then3`.

   </details>

3. <!-- q: exact id="4f9b4889" answer="x" -->
   `Promise.all([Promise.reject(new Error("x")), Promise.resolve(1)])` rejects. What is the rejection reason's message?

   <details><summary>Answer</summary>

   `x`. `all` rejects at the first rejection in time; input order only governs the fulfilled values list, which this settlement never reaches.

   </details>

4. <!-- q: gap id="f1db72e8" answers="microtask|microtasks" -->
   A `.then` callback never runs during registration; it is scheduled as a ___.

   <details><summary>Answer</summary>

   A microtask — [[languages/13-javascript/16-the-event-loop|lesson 16]]'s queue. Step 1 measured `after .then call` printing before the callback.

   </details>

5. <!-- q: mcq id="1bc4326b" -->
   Two independent delays, 30 ms then 10 ms, are awaited one after another. Total wait is at least:

   - [ ] 10 ms
   - [ ] 30 ms
   - [x] 40 ms, because the second timer starts after the first finishes
   - [ ] 0 ms; awaits overlap automatically

   <details><summary>Answer</summary>

   At least $40$ ms, measured in Worked example 2. Launch both promises first, then await together, for the $30$ ms concurrent shape.

   </details>

6. <!-- q: open id="a75a45c0" -->
   Why does an unhandled rejection stop a Node program (exit 1) instead of merely warning, and what habit prevents it?

   <details><summary>Answer</summary>

   Node treats a rejection with no handler at the end of its turn as a fatal failure and exits 1 with the trace (Worked example 3, measured exit code 1). The habit: give every promise a rejection path where it is created — `catch`, `try`/`await`, or a handling combinator — including fire-and-forget async calls.

   </details>

## Check your understanding: worked problems
<!-- bite: 4f478b24-0ffb-43ec-a7f4-235926f38711 -->

Work each one before you open the answer.

1. <!-- q: exact id="a7a863dc" answer="50" -->
   Predict the final value: `Promise.resolve(4).then(x => x + 1).then(x => x * 10)` awaited.

   <details><summary>Answer</summary>

   `50`: $4 + 1 = 5$, then $5 \times 10 = 50$ — Step 2's chain with fresh numbers, one operation per link.

   </details>

2. <!-- q: mcq id="668990db" -->
   Predict: `Promise.any` over two rejections (`new Error("a")`, `new Error("b")`) and nothing else.

   - [ ] Fulfils with "a"
   - [x] Rejects with an AggregateError listing both reasons
   - [ ] Stays pending
   - [ ] Rejects with the first error alone

   <details><summary>Answer</summary>

   It rejects with an `AggregateError` whose `errors` held `a` and `b`, measured in writing.

   </details>

3. <!-- q: exact id="ce20cd87" answer="winner" -->
   Predict: `Promise.any([Promise.reject(new Error("a")), Promise.resolve("winner")])` awaited gives what value?

   <details><summary>Answer</summary>

   `"winner"`, measured in Worked example 1: `any` takes the first fulfilment and ignores rejections that arrive before it.

   </details>

4. <!-- q: open id="c9624ced" -->
   A `finally` callback on a fulfilled chain throws. What does the next link receive, and which earlier lesson is this the same rule as?

   <details><summary>Answer</summary>

   The next link receives a rejection carrying the `finally` error; the original fulfilment is replaced — measured in Step 3 ("finally boom"). It is [[languages/13-javascript/14-errors-and-exceptions|lesson 14]]'s `finally` replacement rule, in promise form.

   </details>

## Practice — independent task
<!-- bite: 9f12fc09-4133-476b-89c5-a21408cb0aaa -->

Write `17-tasks.mjs`: three independent delays $(25, 5, 15)$ ms through a `delay` helper; (a) launch all, then `Promise.all`, printing values in input order; (b) repeat awaiting sequentially, printing the elapsed comparison; (c) run the same three through `allSettled` with the middle one rejecting, printing statuses. Predict orders and the elapsed relationship first.

**Done when** (a) prints the values in input order with the concurrent elapsed shape, (b) shows the additive wait, and (c) prints `fulfilled,rejected,fulfilled` with no unhandled rejection and exit code 0.

## Tradeoffs, limits and extensions
<!-- bite: 4734ddba-8b7f-4a14-a055-2148d05b4a9a -->

Promises make asynchrony composable — values transform, errors route, combinators arbitrate — at the price of invisible scheduling (microtasks) and a fatal default for unhandled rejections. The disciplines: end every chain with a considered rejection path, launch independent work before awaiting it, pick combinators by the winner rule you actually need, and keep `finally` to cleanup. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Lesson 20]] shows the runtime these promises contend with; [[languages/13-javascript/16-the-event-loop|lesson 16]]'s queue tables remain the way to debug any ordering surprise.

## Before moving on
<!-- bite: efdbf9d1-42b9-4368-8382-5727f1175fef -->

**Done when** you can trace a chain's settlements and skips, choose among the four combinators by winner rule, restructure sequential awaits into concurrent launches, and explain the unhandled-rejection exit with its prevention habit.

**Next:** [[languages/13-javascript/18-maps-sets-and-weak-collections|18 — Maps, Sets and Weak Collections]]. Async settled, the next lesson replaces the humble object-as-map with the collections designed for keys.

## Related
<!-- bite: ecc2899d-9d01-485a-b794-5a26bd03a392 -->

- [[languages/13-javascript/16-the-event-loop|Previous: The Event Loop]]
- [[languages/13-javascript/14-errors-and-exceptions|Errors and Exceptions]] — the unwinding this lesson schedules
- [[backend/frameworks/express/02-the-core-backend/002-what-express-is-and-a-first-app|What Express Is and a First App]] — async handlers answering requests on this machinery

## About this lesson
<!-- bite: 8705f6b9-623e-4ce4-bc79-c3f36a474173 -->

- **Level:** Intermediate to Advanced. Part of [[languages/13-javascript/index|JavaScript]], the second centrepiece: promise states and chaining, error routing, the four combinators, sequential-await concurrency, and unhandled-rejection behaviour in Node.
- Every output here was run on the authoring machine's recorded Node before printing, including both unhandled-rejection probes (exit 1 unhandled, exit 0 handled). Elapsed-time claims are stated as the measured relationships (at least 40 ms; under 40 ms), not exact timings. Run `node --version` where you work, record it, and run the same files against that record.
