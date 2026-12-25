---
id: 95e1c44f-dc0a-4871-85c5-00b58d9ee662
---

# Errors and Exceptions

**Throwing unwinds the call stack to the nearest matching catch, finally always runs on the way out — and it replaces the outcome if it returns or throws itself.**

## Before you start
<!-- bite: ce0097a8-3326-47a2-9ab9-f313611816d1 -->

You should be able to follow calls and closures from [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]] and generator unwinding from [[languages/13-javascript/13-symbols-iterators-and-generators|13 — Symbols, Iterators and Generators]]. [[languages/13-javascript/17-promises-and-async-await|Lesson 17]] shows the promise version of this unwinding.

After this lesson you will be able to:

1. Trace a throw through nested calls to its `catch`, and say what `finally` does in each of its three outcomes.
2. Distinguish the built-in error kinds and read `name`, `message`, `stack` and `cause`.
3. Throw and catch values deliberately, define a custom error class, and never let `finally`'s replacement surprise you.

## What an exception is
<!-- bite: 225403e9-13b2-492b-b499-deb42fd835b0 -->

What happens when code in the middle of three nested calls discovers it cannot continue? It does not return a special value up the chain for every caller to check. It throws: execution unwinds out of the current function, then its caller, then that caller, looking for a `try` whose `catch` is nearby — unless a `finally` block intercepts the exit to run cleanup on the way past. The nearest enclosing `catch` that the unwinding reaches handles the thrown value; if none does, the program stops with that value as its failure. An exception is a thrown value plus this unwinding, and in JavaScript the thrown value need not be an error object at all.

## Think of it like this
<!-- bite: d84596db-3be8-47d6-a313-002eeca0426e -->

Think of a fire alarm in a building. Everyone stops work, drops what they hold, and walks out floor by floor. On each floor a warden (`finally`) checks the fire doors are shut as people pass — that duty happens whether the alarm was a false one or real. On one floor, the fire officer (`catch`) takes charge of the incident. If no officer is present all the way down, the street outside (the process) receives the whole story.

**Where the picture stops working.** A warden who shouts a second alarm while people are leaving replaces the first incident in everyone's report: a `return` or `throw` inside `finally` does not add to the original outcome, it overwrites it. Real wardens may not shout; the language lets `finally` do exactly that, and Step 2 measures the overwrite.

## Where we stopped
<!-- bite: 463b7ae1-d1cf-4543-ad3d-fb5f045e7f98 -->

`js-lab` holds files through `13-generators.mjs`. This lesson adds `14-errors.mjs`.

## Terms used in this lesson
<!-- bite: 082054b2-f362-47a9-9ff3-9f0d65233bac -->

1. **Exception**: This is a thrown value together with the unwinding it causes. Execution leaves the throwing function immediately; no value is returned from it.
2. **throw**: This is the statement `throw value`, which starts unwinding with that value. Any value may be thrown, though error objects are the professional habit.
3. **try / catch**: This brackets code that may throw and handles the thrown value in `catch` if unwinding reaches it. The catch binding may be omitted when the value is not needed.
4. **finally**: This is the block that runs on every exit from `try` — normal, caught, returned, or thrown — before control continues outward.
5. **Error object**: This is a built-in failure value with `name`, `message` and `stack`, from which `Error`, `TypeError`, `SyntaxError` and kin derive.
6. **Stack trace**: This is the `stack` text naming the creation path of an error, printed when an uncaught error stops the program. It is a debugging aid, line-shaped and version-shaped, not a contract.

## Step 1: catching, and the built-in kinds
<!-- bite: 48d646b7-22df-40c3-8df6-bd48c5083d25 -->

```js
try { throw new Error("boom"); } catch (e) { console.log(e.name, e.message, e instanceof Error); }
try { null.x; } catch (e) { console.log(e.name, e instanceof TypeError); }
try { JSON.parse("{oops"); } catch (e) { console.log(e.name); }
try { new Array(-1); } catch (e) { console.log(e.name, e.message); }
```

```text
Error boom true
TypeError true
SyntaxError
RangeError Invalid array length
```

The kinds you will meet daily: `Error` (general), `TypeError` (wrong kind of operation or value, such as reading a property of `null`), `ReferenceError` (the dead zone and undeclared reads of [[languages/13-javascript/03-variables-hoisting-and-the-tdz|lesson 03]] and [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]]), `SyntaxError` (unparsable text, here from `JSON.parse`), `RangeError` (a value outside its allowed range, here a negative array length), and `URIError` (malformed URI escapes, measured in writing from `decodeURIComponent("%")`). All are `instanceof Error`. The stack's first line for a thrown `Error("boom")` read `Error: boom` when measured; stack formats are engine text, useful to humans and unfit for parsers.

**Done when** you can name the kind for each of the four failures above from its cause alone.

## Step 2: finally runs always — and can replace the outcome
<!-- bite: a9fc96e8-8d3c-4ba3-a3eb-fa6284d53d88 -->

```js
function returnsTry() {
  try { return "try value"; } finally { console.log("finally ran"); }
}
console.log(returnsTry());

function finallyReplaces() {
  try { return "try value"; } finally { return "finally value"; }
}
console.log(finallyReplaces());

function finallyThrows() {
  try { return 1; } finally { throw new Error("from finally"); }
}
try { finallyThrows(); } catch (e) { console.log("caught:", e.message); }
```

```text
finally ran
try value
finally value
caught: from finally
```

Three exits, one rule. An empty `finally` is a pass-through: cleanup runs, the `try` outcome continues. A `return` inside `finally` discards the `try`'s return and from that moment determines the function's result. A `throw` inside `finally` discards everything — including the return, and including an in-flight original error — and unwinds with the new one. When `finally` neither returns nor throws, an original throw continues outward after cleanup, measured in writing with the message intact.

**Done when** you can predict all three function results and say which line overwrote which.

## Seeing the unwinding
<!-- bite: 6f1744b9-6bca-4398-9d74-9dc21e3acea5 -->

![One try catch finally flow where a throw skips to catch, finally always runs on the way out, and a return or throw inside finally replaces the original outcome](images/js-errors-flow.svg)

## Step 3: cleanup is finally's honest job
<!-- bite: d7e0d1c9-88ed-48e8-af74-d2c5fef4202d -->

```js
function withResource() {
  let closed = false;
  try {
    throw new Error("work failed");
  } finally {
    closed = true;
    console.log("cleanup ran, closed =", closed);
  }
}
try { withResource(); } catch (e) { console.log("caller sees", e.message); }
```

```text
cleanup ran, closed = true
caller sees work failed
```

Nothing is caught inside `withResource`, yet its `finally` ran before the caller caught the error. This is the pattern generators in [[languages/13-javascript/13-symbols-iterators-and-generators|lesson 13]] also used: put per-attempt cleanup in `finally`, let the failure continue to whoever can handle it. The discipline is to keep `finally` free of `return` and `throw` unless replacement is the deliberate intent.

**Done when** you can explain why "cleanup ran" prints before "caller sees", although the throw originated inside.

## Worked example 1: cause chains the story
<!-- bite: de7992db-2314-4cb9-9e7f-7e70430f9ecf -->

```js
try {
  try { throw new Error("inner"); }
  catch (inner) { throw new Error("outer", { cause: inner }); }
} catch (e) {
  console.log(e.message, "| cause:", e.cause.message, "| cause is Error:", e.cause instanceof Error);
}
```

```text
outer | cause: inner | cause is Error: true
```

The `cause` option attaches the underlying failure to the error you throw in its place, so handling code can report an outer, actionable failure while keeping the inner evidence reachable. Measured: message `outer`, cause message `inner`, cause an `Error` instance.

**Answer:** wrap with `cause` when you translate an error; never swallow the original silently.

## Worked example 2: a custom error class
<!-- bite: 2d61ced2-5bca-49ce-aa8b-f78c2344d7a1 -->

```js
class AppError extends Error {
  constructor(message, code) {
    super(message);
    this.name = "AppError";
    this.code = code;
  }
}
const ae = new AppError("bad input", 400);
console.log(ae.name, ae.code, ae instanceof Error, ae instanceof AppError);
```

```text
AppError 400 true true
```

Extending `Error` ([[languages/13-javascript/12-classes|lesson 12]]'s machinery, unchanged) gives a named, coded failure that is still `instanceof Error` for generic catch blocks, and `instanceof AppError` for specific handling. Setting `name` explicitly keeps printed stacks honest, since the inherited name would otherwise read `Error`.

**Answer:** custom kinds exist so catch blocks can route by type; the `instanceof Error` guarantee keeps them visible to generic handlers.

## Worked example 3: anything may be thrown — throw errors anyway
<!-- bite: 8866c474-04ff-421a-98a6-0076868f551f -->

```js
try { throw "just a string"; } catch (e) { console.log(typeof e, e); }
try { throw 42; } catch (e) { console.log(typeof e, e); }
try { throw new Error("x"); } catch { console.log("catch without binding works"); }
```

```text
string just a string
number 42
catch without binding works
```

The language permits throwing strings and numbers, and `catch` receives them unchanged. The professional habit is still error objects: they carry `name`, `message`, `stack` and `cause`, they satisfy `instanceof Error` checks in libraries, and uncaught ones print a trace instead of a bare value. Catching without a binding (`catch { ... }`) is for handlers that deliberately ignore the value.

**Answer:** the mechanism is value-agnostic; the convention exists because error objects carry the evidence.

## The JavaScript in this lesson
<!-- bite: 1ccb5873-0e4a-42b0-9bc7-16cb071d1c4d -->

1. **`throw value`**: This begins unwinding with any value. Throwing `new Error(...)` objects is the convention that carries evidence.
2. **`try { ... } catch (e) { ... }`**: This handles a thrown value unwinding through it. `e.name` and `e.message` read the failure's identity and text.
3. **`finally { ... }`**: This runs on every exit path. `return` or `throw` inside it replaces the pending outcome — use it only deliberately.
4. **`instanceof Error` / `instanceof TypeError`**: These test the error's family chain ([[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]). All built-in kinds are `Error` instances.
5. **`new Error(message, { cause })`**: This attaches an underlying failure as `e.cause` when translating errors.
6. **`class AppError extends Error`**: This defines a routable custom kind while remaining an `Error` for generic handling.

## Common pitfalls and traps
<!-- bite: 9367d1fe-e78c-4566-bef0-bd17d14369b9 -->

1. **Returning or throwing from `finally` by accident.** It silently replaces the `try`'s return *and* any in-flight error. Keep `finally` to cleanup; replacement must be a visible decision.
2. **Catching everything and swallowing it.** An empty or log-only `catch` converts failures into wrong behaviour downstream. Handle, translate with `cause`, or rethrow.
3. **Throwing bare strings or numbers in library code.** Callers checking `instanceof Error` and stacks will miss them. Throw error objects.
4. **Testing error kinds by message text.** Messages are human text, here and everywhere; route by `instanceof` and `name`, never by matching strings.
5. **Assuming a missing stack is a bug.** `stack` text is engine-shaped and line-shaped. Print it for humans; never parse it for logic.
6. **Forgetting the no-handler destination.** An unwinding that reaches the top stops the program (in Node, exit code 1 with the trace printed — [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]] measures it). Throwing is a promise that someone above can handle it.

## Check your understanding
<!-- bite: 210cf617-1267-4657-aea0-0832f1b88bb1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4dd3861c" -->
   A `try` block returns `"try value"` and its `finally` returns `"finally value"`. What does the function return?

   - [ ] "try value"
   - [x] "finally value"
   - [ ] A TypeError
   - [ ] undefined

   <details><summary>Answer</summary>

   `"finally value"`, measured in Step 2. A `return` inside `finally` replaces the pending outcome outright.

   </details>

2. <!-- q: mcq id="362e85f8" -->
   `null.x` in a `try` block is caught. What kind is the caught error?

   - [ ] ReferenceError
   - [x] TypeError
   - [ ] SyntaxError
   - [ ] RangeError

   <details><summary>Answer</summary>

   `TypeError` — reading a property of `null` is a kind-of-value failure, and it is an `instanceof Error` (Step 1).

   </details>

3. <!-- q: exact id="ec007a2e" answer="true" -->
   Predict: does a `finally` block run when the `try` block returns normally?

   <details><summary>Answer</summary>

   Yes — it runs on every exit path, printed before the return value in Step 2's measured output.

   </details>

4. <!-- q: gap id="da6359b1" answers="cause" -->
   When translating a caught failure into a new error, attach the original with the ___ option so the chain survives.

   <details><summary>Answer</summary>

   `cause`, as in `new Error("outer", { cause: inner })` — measured in Worked example 1.

   </details>

5. <!-- q: mcq id="eb7a402e" -->
   Which value is caught from `throw 42`?

   - [ ] An Error object wrapping 42
   - [x] The number 42 itself
   - [ ] A TypeError
   - [ ] Nothing; numbers cannot be thrown

   <details><summary>Answer</summary>

   The number `42`. The mechanism is value-agnostic (Worked example 3); error objects are convention, not enforcement.

   </details>

6. <!-- q: open id="de1e2664" -->
   Why is a `return` statement in `finally` treated as dangerous even though it is legal?

   <details><summary>Answer</summary>

   It discards whatever the `try` was returning — and, worse, discards an in-flight thrown error that some outer handler was counting on seeing. Cleanup that replaces outcomes hides failures; `finally` should clean up and pass through.

   </details>

## Check your understanding: worked problems
<!-- bite: a3c19bdb-1412-4d5c-b997-398bbfa4635d -->

Work each one before you open the answer.

1. <!-- q: exact id="ce9f7cea" answer="RangeError" -->
   Predict the caught `name`: `new Array(-1)` inside a `try`.

   <details><summary>Answer</summary>

   `RangeError`, with message "Invalid array length" — measured in Step 1.

   </details>

2. <!-- q: mcq id="3ac9f6c6" -->
   Predict the outcome: `try { return 1; } finally { throw new Error("from finally"); }`, called inside a `try`/`catch`.

   - [ ] The caller receives 1
   - [x] The catch receives the "from finally" error; the return is discarded
   - [ ] Both happen
   - [ ] Nothing runs

   <details><summary>Answer</summary>

   The catch receives `"from finally"`. A throw in `finally` replaces the pending return — Step 2's third function.

   </details>

3. <!-- q: exact id="bf66719c" answer="AppError" -->
   A custom class extends `Error` and sets `this.name = "AppError"`. What does its instance's `name` read?

   <details><summary>Answer</summary>

   `"AppError"` — printed in Worked example 2, whose instances also satisfy `instanceof Error`.

   </details>

4. <!-- q: open id="90f4bbc9" -->
   Cleanup code acquired a resource, did work that threw, and the caller must still see the original error. Where does cleanup go, and what must it avoid?

   <details><summary>Answer</summary>

   In `finally`, where it runs on the way out while the original throw continues outward (Step 3). It must avoid `return` and `throw`, which would replace the original error.

   </details>

## Practice — independent task
<!-- bite: 68cb63d7-142e-4969-9e67-a25c3b8d7935 -->

Write `14-cleanup.mjs`: a function that "opens" a flag, throws midway, and closes the flag in `finally`, with a custom `AppError` (carrying a `code`) thrown from the work and rethrown wrapped with `cause` at an outer layer. Predict the print order first.

**Done when** cleanup prints before the outer catch, the caught error shows the wrapper message with its `cause` chain intact, and no `return` hides in the `finally`.

## Tradeoffs, limits and extensions
<!-- bite: 3d69e00f-ed6d-4db9-b81e-6711cd5b0b8b -->

Exceptions trade checked plumbing for unwinding: failure paths stay out of the success code, at the price of invisible control flow and the `finally` replacement power. The disciplines that keep it safe are in this lesson: throw evidence-carrying objects, translate with `cause`, clean up in `finally` without replacing, and always know who above catches. [[languages/13-javascript/17-promises-and-async-await|Lesson 17]] replays the same unwinding for rejected promises, where an unhandled rejection stops a Node program just as surely.

## Before moving on
<!-- bite: ab126d55-433d-4ac3-aec3-7d649223b138 -->

**Done when** you can trace a throw to its catch, predict all three `finally` outcomes, name the built-in kinds by cause, and say why custom errors extend `Error`.

**Next:** [[languages/13-javascript/15-modules-esm-and-cjs|15 — Modules: ESM and CJS]]. Errors handled, the next lesson splits code between files — and measures how import order runs whole files before your first line.

## Related
<!-- bite: 0b52d327-8a89-4251-9259-5ea2203154dc -->

- [[languages/13-javascript/13-symbols-iterators-and-generators|Previous: Symbols, Iterators and Generators]]
- [[languages/13-javascript/17-promises-and-async-await|Promises and Async/Await]] — this same unwinding, for rejected promises
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — the `finally` replacement trap gathered

## About this lesson
<!-- bite: 582eb46d-ac4b-41f4-9eeb-473a0a4da6b0 -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: throwing and unwinding, the built-in kinds, `finally` replacement, `cause` chains, and custom error classes.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
