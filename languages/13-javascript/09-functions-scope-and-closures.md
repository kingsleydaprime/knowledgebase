---
id: 1d31d78a-3a6f-456a-9060-46e22def564b
---

# Functions, Scope and Closures

**A function is an object that remembers the environment where it was created, so a closure returned from its maker keeps reading variables no longer on the call stack.**

## Before you start
<!-- bite: a64f7bcf-ebb7-43df-ad2b-91ba7075f1ee -->

You should be able to predict binding behaviour from [[languages/13-javascript/03-variables-hoisting-and-the-tdz|03 — Variables, Hoisting and the TDZ]] and aliasing from [[languages/13-javascript/07-objects-and-references|07 — Objects and References]]. This lesson uses the loop-binding difference from [[languages/13-javascript/03-variables-hoisting-and-the-tdz|lesson 03]] as its centrepiece.

After this lesson you will be able to:

1. Explain a closure as a function plus the environment it captured, and trace a counter that no local variable can reach.
2. Reproduce the var-in-a-loop trap, fix it with `let`, and explain both from binding creation.
3. Walk the scope chain for a name, and say what `arguments`, rest parameters and an arrow's missing `arguments` each do.

## What a closure is
<!-- bite: 8f528d4a-9f6e-46d4-96e8-503af8a8ed4a -->

When a function returns a function, what happens to the outer function's local variables — the ones that only existed while it ran? They outlive the call. The inner function carries a reference to the environment where it was created, an environment holding those variables, and reads and writes them on every later call, long after the outer frame is gone. That carried environment is a closure. It is why two counters made by the same maker stay independent: each returned function captured a different call's environment.

## Think of it like this
<!-- bite: 609b676a-f5ff-4401-86ce-ce21df4639f0 -->

Think of a recipe card written inside a cook's notebook, with the page still attached. The cook goes home, but anyone holding the card can flip back to that notebook page and read the quantities written there. Two cards written on different days are attached to different pages; changing one page's numbers never touches the other. The card is the inner function; the notebook page is the captured environment.

**Where the picture stops working.** A notebook page is read at face value. A captured environment is live storage: the inner function can also write it, and every closure sharing that environment sees the writes. One maker call, several returned functions, one page — they cooperate through the shared page, which is a feature with sharp edges.

## Where we stopped
<!-- bite: c298b76e-afc1-4e52-a83d-36157f025375 -->

`js-lab` holds files through `08-arrays.mjs`. This lesson adds `09-closures.mjs`.

## Terms used in this lesson
<!-- bite: 9a1523e8-2906-40b1-9fa1-d7a1edc0fe11 -->

1. **Closure**: This is a function paired with the environment where it was created. Calling the function later still reads that environment.
2. **Environment**: This is a scope's set of bindings at a moment: names to values, kept alive as long as a closure references it.
3. **Scope chain**: This is the lookup order for a name: the current environment, then the environment where the function was created, then outward to the module. Creation place, not call place, decides.
4. **Lexical scope**: This is scoping by where code is written. A function reads names from its written surroundings, wherever it is called.
5. **Capture**: This is a closure keeping a binding — the variable itself, not a frozen copy of its value at creation time.
6. **IIFE**: This is an immediately-invoked function expression, written `(() => { ... })()`, used historically to give each loop iteration a fresh environment under `var`.

## Step 1: the counter no outsider can reach
<!-- bite: 88a21f21-7094-4804-9c89-17d3122f4656 -->

```js
function makeCounter(start) {
  let count = start;
  return {
    inc() { return ++count; },
    get() { return count; },
  };
}
const c1 = makeCounter(10);
const c2 = makeCounter(0);
console.log(c1.inc(), c1.inc(), c2.inc(), c1.get(), c2.get());
```

```text
11 12 1 12 1
```

Each `makeCounter` call created its own environment holding its own `count`. The returned objects' methods captured those environments. `c1`'s increments move only `c1`'s page: 11, 12, and `get` still 12 while `c2` independently reaches 1. No property on either object stores the count; the closure is the only handle.

**Done when** you can explain why `c1.get()` is 12 after `c2.inc()`, without mentioning the objects' properties.

## Step 2: the var loop trap, and the let fix
<!-- bite: 7cc246ec-fe33-4ef0-ad02-b2b208688a1a -->

```js
const varFns = [];
for (var i = 0; i < 3; i++) {
  varFns.push(() => i);
}
console.log(varFns.map(f => f()));

const letFns = [];
for (let j = 0; j < 3; j++) {
  letFns.push(() => j);
}
console.log(letFns.map(f => f()));
```

```text
[ 3, 3, 3 ]
[ 0, 1, 2 ]
```

`var` creates one binding for the whole loop ([[languages/13-javascript/03-variables-hoisting-and-the-tdz|lesson 03]]: function scope). All three closures captured that one binding, whose final value after the loop is `3` — so all three print `3`, whenever they are called. `let` in a `for` head creates a fresh binding per iteration; each closure captured its own, holding `0`, `1`, `2`.

## Step 2: the var loop trap, and the let fix: the IIFE variant
<!-- bite: 8b694a88-71fa-463f-b15f-bfdfa145242d -->

The historical fix, still seen in older code, forces a fresh environment per iteration with an IIFE:

```js
const iifeFns = [];
for (var k = 0; k < 3; k++) {
  ((kk) => iifeFns.push(() => kk))(k);
}
console.log(iifeFns.map(f => f()));
```

```text
[ 0, 1, 2 ]
```

**Done when** you can run the var version by hand — one binding, final value 3 — and name the per-iteration binding that `let` creates.

## Seeing the captured environments
<!-- bite: 7f6e9559-484f-4161-93bb-19ef97496446 -->

![Two kept environments side by side: three closures from a var loop share one binding and all read 3, while three closures from a let loop each keep their own binding reading 0, 1 and 2](images/js-closure-environments.svg)

## Step 3: the scope chain decides by creation place
<!-- bite: d0ee9da8-744b-4ff7-81c8-356b7a8a7ca2 -->

```js
let label = "module";
function scopeDemo() {
  let label = "function";
  function inner() { return label; }
  return inner();
}
console.log(scopeDemo());

function readLabel() { return label; }
function caller() {
  let label = "caller";
  return readLabel();
}
console.log(caller());
```

```text
function
module
```

`inner` was created inside `scopeDemo`, so its chain finds `scopeDemo`'s `label` first. `readLabel` was created at module top level, so it reads the module's `label` — even though it is called from `caller`, where a different `label` is in scope. Lookup follows creation, never the call stack. That is lexical scope, and it is what makes closures predictable once seen.

**Done when** you can predict a nested read by naming the environment where the reading function was written.

## Worked example 1: closures sharing one environment cooperate
<!-- bite: 8ed2b450-3932-4ca6-a1b8-462ade58ba4e -->

```js
function makePair() {
  let total = 0;
  return {
    add(n) { total += n; return total; },
    read() { return total; },
  };
}
const p = makePair();
console.log(p.add(5), p.add(7), p.read());
```

```text
5 12 12
```

Both returned methods were created in the same call, so they captured the same environment and the same `total` binding. One writes it, the other reads it. This is the deliberate version of the var-loop sharing: shared capture as a communication channel, with the sharing chosen, not stumbled into.

**Answer:** one maker call, one environment, cooperating closures; two maker calls, two environments, independent state.

## Worked example 2: recursion, parameters and rest
<!-- bite: 6c202827-f6b1-4f6b-9ff8-f40970909fa7 -->

```js
function fact(n) { return n <= 1 ? 1 : n * fact(n - 1); }
console.log(fact(5));

function sumAll(...nums) {
  let s = 0;
  for (const n of nums) s += n;
  return s;
}
console.log(sumAll(1, 2, 3));
```

```text
120
6
```

A function declaration's name is visible inside its own body through its captured environment, which is what makes recursion direct. Rest parameters collect the tail of the argument list into a real array. The older `arguments` object is addressed in Step 4, because modern code reaches for rest instead.

**Answer:** recursion works because the name lives in the creation environment; rest gives the arguments as an array with array tools.

## Worked example 3: a function declaration and an assigned arrow differ in readiness
<!-- bite: 790bc229-aa80-4ccf-bbab-370bece64678 -->

```js
console.log(declared());
function declared() { return "declared"; }

try { notYet(); } catch (e) { console.log(e.name); }
const notYet = () => "arrow";
console.log(notYet());
```

```text
declared
ReferenceError
arrow
```

[[languages/13-javascript/03-variables-hoisting-and-the-tdz|Lesson 03]]'s hoisting meeting this lesson's functions: the declaration is callable above its line in the same scope; the `const` arrow sits in its dead zone until its line. Both are functions with closures; only their readiness differs.

**Answer:** choose declarations for helpers used throughout a scope, arrows assigned to `const` for values passed and stored — and never call either before its readiness point.

## Step 4: arguments, arrows, and length
<!-- bite: 6e2b3af1-fc7e-4870-8a31-0ebfc5f96c0f -->

```js
function sumArgs() {
  let s = 0;
  for (const n of arguments) s += n;
  return s;
}
console.log(sumArgs(1, 2, 3));
const viaRest = (...a) => a;
console.log(viaRest(1, 2, 3));

function named(a, b = 1, ...rest) {}
console.log(named.length, named.name);
```

```text
6
[ 1, 2, 3 ]
1 named
```

A plain function carries an `arguments` object holding everything passed, even undeclared parameters. An arrow has no `arguments` of its own; at module top level, reading `arguments` inside an arrow throws `ReferenceError` (measured in writing), because there is no enclosing function to capture from. Inside a plain function, an arrow would capture that function's `arguments` — arrows borrow lexical bindings, exactly like `this` in [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]]. A function's `length` counts parameters before the first default: `named` has length `1`, since `b` has a default. `name` is its declared name.

**Done when** you can say why the arrow version needs rest parameters, and what `length` counted.

## The JavaScript in this lesson
<!-- bite: 09ed3c20-bab5-4488-b2e5-c6dc01cb525b -->

1. **Closures**: Functions created inside a call capture that call's environment. Returning the function keeps the environment alive, privately, per call.
2. **`let` in a `for` head**: This creates a fresh binding per iteration, the modern fix for the var-loop trap, needing no IIFE.
3. **Scope chain by creation**: A name resolves through the environments where the reading code was written, outward to the module.
4. **`arguments`**: This is the plain function's list-like hold-all of passed values. Arrows do not have their own; use a rest parameter.
5. **Rest parameters `...nums`**: These collect remaining arguments into a real array.
6. **Function `name` and `length`**: These are readable properties: the declared (or inferred) name, and the count of parameters before the first default.

## Common pitfalls and traps
<!-- bite: 25fa91b6-f343-4b63-bdb8-a9d122b99ffb -->

1. **Closing over a `var` loop variable.** One shared binding, final value everywhere: `[3, 3, 3]`. Use `let`, or an IIFE in legacy code, and verify by calling immediately in old code.
2. **Believing closures copy values at creation.** They capture bindings. A closure made before a variable changes reads the later value, because it reads the binding.
3. **Expecting call-site scope to matter.** It never does: `readLabel` above read the module label from inside a caller with its own. Creation place decides.
4. **Reaching for `arguments` inside an arrow.** Arrows have none of their own. Rest parameters are the arrow-native answer.
5. **Assuming sibling closures are independent.** Closures from one call share that call's environment and cooperate — or collide — through it. Decide whether sharing is intended.
6. **Calling a `const` arrow before its line.** Dead zone, `ReferenceError`. Declarations hoist callable; assigned arrows wait.

## Check your understanding
<!-- bite: f46797dd-ba4c-446b-9842-748c78ba787e -->

Try each one before you open the answer.

1. <!-- q: mcq id="ed097c8a" -->
   Three closures are pushed in a `for (var i = 0; i < 3; i++)` loop. Called later, they print:

   - [ ] 0, 1, 2
   - [x] 3, 3, 3
   - [ ] 2, 2, 2
   - [ ] undefined each

   <details><summary>Answer</summary>

   `3, 3, 3`. `var` made one binding for the loop, all closures captured it, and its final value is `3`.

   </details>

2. <!-- q: mcq id="552e5990" -->
   With `for (let j = 0; j < 3; j++)`, the same closures print:

   - [ ] 3, 3, 3
   - [x] 0, 1, 2
   - [ ] 2, 1, 0
   - [ ] It throws

   <details><summary>Answer</summary>

   `0, 1, 2`. `let` in the loop head creates a fresh binding per iteration, and each closure keeps its own.

   </details>

3. <!-- q: exact id="6094de63" answer="12" -->
   `makeCounter(10)` from Step 1 is incremented twice through its `inc`. What does its `get` then return?

   <details><summary>Answer</summary>

   `12`. Both increments wrote the one captured `count` binding in that call's private environment.

   </details>

4. <!-- q: gap id="fcde6260" answers="written|created" -->
   A function's scope chain is decided by where it was ___, never by where it is called.

   <details><summary>Answer</summary>

   Written (created). That is lexical scope: `readLabel` in Step 3 read the module label from inside a caller holding a different one.

   </details>

5. <!-- q: mcq id="dae110bf" -->
   Why does an arrow function at module top level have no usable `arguments`?

   - [ ] Arrows forbid all parameters
   - [x] Arrows have no `arguments` of their own and there is no enclosing function to capture one from
   - [ ] `arguments` was removed from the language
   - [ ] Rest parameters replace it only in strict mode

   <details><summary>Answer</summary>

   An arrow captures lexical bindings instead of creating its own function environment, so at top level there is nothing to capture. Measured: reading it throws `ReferenceError`; rest parameters are the replacement.

   </details>

6. <!-- q: open id="49f96c65" -->
   Two counters from the same maker are independent, yet two methods from one counter share state. What single rule explains both?

   <details><summary>Answer</summary>

   Closures capture the environment of the call that created them. Separate calls have separate environments (independent counters); methods from one call share that call's environment (shared `count`).

   </details>

## Check your understanding: worked problems
<!-- bite: 15a76d3d-1685-4ae2-9053-ac3f85af026f -->

Work each one before you open the answer.

1. <!-- q: exact id="4735af6c" answer="4, 4, 4, 4" accept="4,4,4,4" -->
   Predict the printed list: closures pushed in `for (var i = 0; i < 4; i++)`, then called.

   <details><summary>Answer</summary>

   Four `4`s. One shared `var` binding ends at `4`; every closure reads that final binding. (Measured in writing for bound 4.)

   </details>

2. <!-- q: mcq id="93a4c4ec" -->
   Predict: closures pushed in `for (let j = 0; j < 4; j++)`, then called in order.

   - [ ] 4, 4, 4, 4
   - [x] 0, 1, 2, 3
   - [ ] 3, 2, 1, 0

   <details><summary>Answer</summary>

   `0, 1, 2, 3` — one fresh `let` binding per iteration (measured for bound 4 in writing).

   </details>

3. <!-- q: exact id="cba1b7dc" answer="module" -->
   A top-level function `reader` returns the module variable `label` (`"module"`). It is called from a function holding its own `label = "caller"`. What does `reader` return?

   <details><summary>Answer</summary>

   `"module"`. Lookup follows where `reader` was written, not where it was called — measured in Step 3.

   </details>

4. <!-- q: open id="9e9eb72a" -->
   A `fact` function must compute $5! = 120$ using recursion. Which name does its body call, and where does that name live?

   <details><summary>Answer</summary>

   It calls `fact` itself — the function's own name, bound in the environment where the declaration was created and captured by the body. That is why no extra setup is needed.

   </details>

## Practice — independent task
<!-- bite: 644d2bb0-efc5-43e9-b5c2-279ec590d4e5 -->

Write `09-bank.mjs`: a `makeAccount(opening)` maker returning `deposit(n)` and `balance()` sharing one captured balance, starting from `100`. Predict the balance after deposits of 25 and 5 before running.

**Done when** `balance()` prints `130`, a second account from the same maker shows its own independent balance, and you can point at the one environment they each captured.

## Tradeoffs, limits and extensions
<!-- bite: 2652ecc7-5b91-4fb3-90f0-60066df17040 -->

Closures turn functions into the language's state containers: private environment per call, shared exactly where intended. The costs are the traps in this lesson — capture is by binding, so loops and late calls read later values — and a lifetime rule to respect: a captured environment lives as long as any closure referencing it, which is correct and occasionally keeps large structures reachable longer than expected. Reach for `let` loop bindings, declarations for hoisted helpers, and rest for arguments; the remaining function machinery, `this`, is [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]].

## Before moving on
<!-- bite: f927627d-da70-44ba-ba11-d1dc3f5e2a75 -->

**Done when** you can reproduce `[3, 3, 3]` and `[0, 1, 2]` on demand with the binding reason for each, trace a scope-chain read by creation place, and state why arrows need rest parameters.

**Next:** [[languages/13-javascript/10-this-and-arrow-functions|10 — this and Arrow Functions]]. Functions captured their creation environment for names; `this` is the one name decided at call time instead.

## Related
<!-- bite: de5af146-3a8a-45e3-9722-0afdd677d74e -->

- [[languages/13-javascript/03-variables-hoisting-and-the-tdz|Previous: Variables, Hoisting and the TDZ]]
- [[languages/13-javascript/10-this-and-arrow-functions|this and Arrow Functions]] — the call-time exception to lexical capture
- [[languages/13-javascript/11-prototypes-and-inheritance|Prototypes and Inheritance]] — methods living on the shared prototype box

## About this lesson
<!-- bite: 938b712d-f21c-429b-99a9-bae49ce462d6 -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: closures and environments, the var-loop trap and its let fix, lexical scope chains, `arguments` and rest.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
