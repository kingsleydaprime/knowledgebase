---
id: 84f1bcd5-e401-4c20-9d91-60940b47da2e
kind: interview-bank
---

# Frontend Interview Questions: JavaScript and TypeScript

Every frontend and full-stack interview has a language round, and it's the one people under-prepare, because they've been writing framework code instead of language code. These questions check that you know what JavaScript itself does: the event loop, closures, coercion, `this`, promises and memory, and what TypeScript does and doesn't promise.

## How JavaScript runs

### The event loop
<!-- q: interview id="0bc50940" level="beginner" hot="2" -->

Explain the event loop.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Your code runs on one thread with one call stack; when the stack empties, the event loop takes the next job from a queue.
- Timers, network and file I/O are handled outside the JS thread (by the browser, or libuv in Node), and their callbacks are queued when ready.
- There are two kinds of queue: microtasks (promise callbacks, `queueMicrotask`) drain completely after each macrotask; macrotasks (timers, I/O, events) run one per turn.
- So a promise callback always runs before a `setTimeout(…, 0)` queued earlier, and `setTimeout(fn, 0)` means "after the current stack, and no sooner than a clamped minimum", not "now".
- A long synchronous loop blocks everything, rendering and input included; that's what Web Workers are for.

**Follow-up:** Does `Promise.all` make CPU-heavy work faster?

**Detail worth adding:** No. Asynchronous isn't parallel: it's one thread taking turns. `Promise.all` only helps when the work already happens off the thread, like network calls, by letting them wait at the same time. CPU-bound work needs a Worker in the browser or a worker thread or separate process in Node. And a microtask that keeps queuing microtasks starves the macrotask queue, freezing the page in a way an endless `setTimeout` chain doesn't.

**Revise:** [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|Runtime and Concurrency Models 2: The Event Loop, Measured]], [[backend/01-foundations/08-runtime-and-concurrency-models-3/index|Runtime and Concurrency Models 3: Node's Hidden Queues]].

</details>

### Promises and concurrent work
<!-- q: interview id="8453dfa6" level="intermediate" hot="1" -->

Explain promises and `async`/`await`. How do you run several pieces of async work at once?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A promise stands for a future value and is pending, fulfilled or rejected; `async`/`await` is syntax over it, and `await` hands control back to the event loop.
- `await Promise.all([fetchA(), fetchB()])` runs both at once; awaiting them one after another takes twice as long.
- `Promise.all` rejects on the first failure while the others keep running; `Promise.allSettled` gives you every result.
- `await` inside a `for` loop is sequential; `.map` plus `Promise.all` is concurrent.
- Every network call needs a timeout, through `AbortController`, and an unhandled rejection crashes a modern Node process.

**Follow-up:** You need to fetch 10,000 URLs. What goes wrong with `Promise.all(urls.map(fetch))`?

**Detail worth adding:** It starts all 10,000 at once: thousands of open sockets, rate limits hit, memory spikes, and the server may treat you as an attack. Cap the concurrency, for example a pool of 10 workers pulling from the list, or a library like `p-limit`. It's the same mistake as unbounded fan-out in Python's asyncio, and seeing that it's one bug in two languages is what a strong answer sounds like.

**Revise:** [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|Runtime and Concurrency Models 2]], [[languages/06-python/17-asyncio-in-depth|asyncio in depth]].

</details>

### Memory and leaks
<!-- q: interview id="82d762ba" level="advanced" hot="1" -->

How does JavaScript manage memory, and how do frontend apps leak it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A tracing garbage collector keeps anything reachable from a root, and is generational, with a fast area for short-lived objects.
- Event listeners not removed when a component unmounts keep the handler's closure, and everything it captured, alive.
- Timers and intervals that are never cleared.
- Detached DOM nodes that JavaScript still references.
- Caches and module-level arrays that only grow, and closures capturing far more than they need.

**Follow-up:** How would you find a leak?

**Detail worth adding:** In Chrome DevTools, take heap snapshots before and after repeating the same interaction a few times, compare the retained sizes, and look for detached nodes and objects that keep growing. A memory line that climbs with each repeat in the Performance panel is the signal. In React, the effect's cleanup function is the fix, and StrictMode's double mount exists to expose a missing one.

**Revise:** [[programming-fundamentals/15-how-types-actually-work|How Types Actually Work]].

</details>

## The language itself

### Closures
<!-- q: interview id="8029dbb0" level="intermediate" hot="2" -->

What's a closure, and where have you actually used one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A closure is a function bundled with the variables of the scope it was created in, which stay alive after the outer function returns.
- Example: `function counter() { let n = 0; return () => ++n; }`; each returned function keeps its own `n`.
- Real uses: private variables in a module, event handlers that capture the props of the render that made them, and debounce or throttle, where the pending timer ID lives in the closure.
- React hooks depend on it: hook state lives in a closure, which is part of why hooks can't be called conditionally.

**Follow-up:** What's a stale closure? Show the bug and the fix.

**Detail worth adding:** In `useEffect(() => { const id = setInterval(() => setCount(count + 1), 1000); return () => clearInterval(id); }, [])`, the callback captured `count` from the first render, so it sets 0 + 1 forever. Fix it with the updater form `setCount(c => c + 1)`, or by adding `count` to the dependencies. It's the most common React bug caused by a language feature, and the same late-binding trap as Python closures in a loop.

**Revise:** [[programming-fundamentals/08-functions|Functions]], [[frontend/frameworks/react/02-the-browser/003-from-jsx-to-the-dom|From JSX to the DOM]].

</details>

### == versus ===
<!-- q: interview id="6e43b85c" level="intermediate" hot="2" -->

What's the difference between `==` and `===`, and what actually surprises people?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `===` compares without converting types; `==` converts first, using rules that are documented but surprising, so use `===`.
- The one fair use of `==`: `x == null` is true for both `null` and `undefined`.
- `NaN !== NaN`; test with `Number.isNaN`, because the global `isNaN("foo")` converts and returns true.
- `0 == "0"` and `0 == []` are true but `"0" == []` is false, so `==` isn't even transitive; and `typeof null` is `"object"`, a 1995 bug kept for compatibility.
- Objects compare by reference, so `{} === {}` is false.

**Follow-up:** Why does this matter in real code rather than as trivia?

**Detail worth adding:** Coercion bugs appear where data arrives as strings: query parameters, form inputs, environment variables, JSON. Parse and convert at that boundary (turn `"3"` into `3`, `"false"` into `false`) and the rest of your code never meets the question.

**Revise:** [[frontend/01-foundations/03-javascript-basics|JavaScript Basics]], [[programming-fundamentals/05-variables-and-types|Variables and Types]].

</details>

### What `this` refers to
<!-- q: interview id="fc3e0cd1" level="intermediate" hot="1" -->

What is `this` in JavaScript, and how is it decided?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- In a normal function, `this` depends on *how* the function is called, not where it's written.
- Four rules, strongest first: called with `new`; set explicitly with `call`, `apply` or `bind`; called as a method (the object before the dot); otherwise the default (`undefined` in strict mode and modules).
- Arrow functions have no `this` of their own; they use the surrounding scope's, which is right for callbacks and wrong for object methods or constructors.
- The classic bug: inside `greet() { setTimeout(function () { console.log(this.name) }, 0) }` the timer calls the function with no object, so `this.name` is undefined.

**Follow-up:** How do you fix that `setTimeout` bug, and why does modern code rarely hit it?

**Detail worth adding:** Use an arrow function, which keeps `greet`'s `this`, or `.bind(this)`. Modern code with arrow functions, modules and fewer classes sidesteps most of it, but you still need to read it in older codebases and library internals.

**Revise:** [[programming-fundamentals/13-objects-and-classes|Objects and Classes]].

</details>

### What TypeScript gives you
<!-- q: interview id="431f0fa4" level="intermediate" hot="2" -->

What does TypeScript actually give you, and what doesn't it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Type checking at compile time, which is erased completely at runtime; it catches type errors early and powers editor tooling.
- It's structural, not nominal: anything with the right shape fits the type.
- `any` turns checking off and spreads; prefer `unknown`, which forces you to narrow with `typeof`, `instanceof`, `in` or a custom type guard.
- Generics relate input and output types; `strict` mode, especially `strictNullChecks`, removes a whole class of bugs.
- It does *not* check data at runtime.

**Follow-up:** What's wrong with `const user: User = await res.json()`?

**Detail worth adding:** It's a lie: `res.json()` returns `any`, so nothing checked the shape. If the API changes you have a `User`-shaped hole that crashes somewhere unrelated. Validate at the boundary with a schema library such as zod or valibot, so the type is earned, not asserted. A codebase full of `any` and `as` casts pays TypeScript's build cost and gets none of its benefit.

**Revise:** [[programming-fundamentals/15-how-types-actually-work|How Types Actually Work]], [[backend/frameworks/node/08-production/087-env-validation|Env validation]].

</details>

## Related
<!-- bite: fab30933-bea5-4e60-8925-b9137c337b26 -->
- [[frontend/interview/01-react-rendering-and-performance|React, rendering and performance]]
- [[frontend/interview/03-state-data-and-architecture|State, data and architecture]]
- [[backend/frameworks/node/index|The Node runtime]]: the event loop, server-side
- [[backend/interview/02-node-runtime-and-api|Node interview prep]]
