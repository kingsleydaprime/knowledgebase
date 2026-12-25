---
id: e56f681e-c5d0-4ba0-a9be-23272f8fced0
---

# The Caveats Collected

**JavaScript's traps are a short list of measured behaviours — conversion, floats, sharing, capture, scheduling — each reproducible in lines.**

## Before you start
<!-- bite: 2c767514-5130-4b41-8715-da674047add3 -->

You should have worked through [[languages/13-javascript/02-values-types-and-typeof|lesson 02]] to [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]], or be reading this as a checklist with the lesson named beside each trap open beside you. Every repro here was run on the authoring machine's recorded Node before it was printed; re-run them on yours and compare.

After this lesson you will be able to:

1. Reproduce each trap from its few-line snippet without looking up its home lesson.
2. Say, for any surprise in your own code, which collected trap it is an instance of.
3. Defend your code against the list: strict equality, integer money, `let` bindings, bound callbacks, explicit sorts, checked round trips, and known loop order.

## What the caveats are
<!-- bite: d46e6ff4-1daf-4bf8-8040-238c924f8be9 -->

Why collect the traps in one lesson after teaching each in place? Because real debugging starts from a symptom — a wrong total, a silent `undefined`, a callback that never fires — and needs the shortest path to the mechanism. Each trap below is stated as its smallest runnable repro, the measured output, and the one-line rule. Together they are the checklist to run mentally over unfamiliar JavaScript: kinds and conversions first, then storage and sharing, then capture and delegation, then scheduling, then text.

## Think of it like this
<!-- bite: 85ed44a7-c0dc-4576-8334-c73d2a6d5529 -->

Think of a market woman's checklist pinned inside her stall cupboard: weights checked, labels right, firewood dry, money counted in notes not in loose coins. She does not re-derive each item daily; the list catches the one thing forgotten today. This lesson is that list for JavaScript programmes.

**Where the picture stops working.** A stall checklist is closed — done items stay done. These traps interact: a float stored wrong, sorted as text, and serialised as a rounded integer is one bug wearing three traps. The checklist catches mechanisms; only tracing catches combinations.

## Where we stopped
<!-- bite: cf9e51d1-9307-4ac8-8518-eab5629def8c -->

`js-lab` holds files through `20-phases.mjs`. This lesson adds `21-caveats.mjs` holding Traps 1 to 12 as runnable lines (the output-moving traps — event loop, sequential await, unhandled rejection, circular modules — get their own small files as in their home lessons, named where they appear).

## Terms used in this lesson
<!-- bite: 89db3d05-06d7-486f-8eb5-82252a309536 -->

1. **Caveat**: This is a measured behaviour of the language or runtime that contradicts a reasonable first expectation. Each one here comes with a repro, not an anecdote.
2. **Repro**: This is the smallest runnable snippet that exhibits the trap. If a trap cannot be reproduced, it does not belong on this list.
3. **Strict equality**: This is `===`, comparing without conversion. The default in this course's defended code.
4. **Live binding / shared box**: These are the two sharing mechanisms behind several traps: imported names and object references both point at storage someone else can change.
5. **Round trip**: This is a serialise-then-parse cycle ([[languages/13-javascript/19-json-and-data-caveats|lesson 19]]) whose losses are tabulateable in advance.

## Step 1: how to run this checklist
<!-- bite: 089d01c8-f79a-4438-90fc-2527ffaaf185 -->

Run the traps in order in one file, predicting each output before its lines run (put the prediction in a comment above each trap, as in [[languages/13-javascript/22-practice-exercises|lesson 22]]'s method). Traps 13 to 15 and 19 to 20 move or crash by design: run those in their own small files exactly as written, and record exit codes in a shell where asked.

**Done when** your file carries a prediction above Trap 1 and you have a terminal ready for the moving traps.

## Worked example 1 and Trap 1: typeof lies twice — null and arrays
<!-- bite: 71863dfe-f3fc-468e-a5fb-71aa042fad00 -->

```js
console.log(typeof null, typeof [], typeof (() => {}));
```

```text
object object function
```

Rule: test `null` with `=== null` and arrays with `Array.isArray`; `typeof` merges the first two and names the third honestly. ([[languages/13-javascript/02-values-types-and-typeof|Lesson 02]].)

## Trap 2: empty-looking values are truthy
<!-- bite: a2ee9957-3c31-421b-adab-93add4a9a977 -->

```js
console.log(Boolean([]), Boolean({}), Boolean("false"), Boolean(new Boolean(false)));
if ([]) console.log("empty array entered the branch");
```

```text
true true true true
empty array entered the branch
```

Rule: only the eight falsy values fail a condition. Test emptiness with `length` and key counts, never truthiness. ([[languages/13-javascript/02-values-types-and-typeof|Lesson 02]].)

## Trap 3: loose equality converts, and chains break
<!-- bite: ca629e5a-c4ce-4c6d-9a73-60e229ca9bbc -->

```js
console.log("" == 0, 0 == "0", "" == "0");
console.log(null == undefined, null == 0, null == false);
console.log(true == "true");
```

```text
true true false
true false false
false
```

Rule: write `===` and convert explicitly; reserve `==` for the `null`/`undefined` pair (`v == null`). ([[languages/13-javascript/04-operators-coercion-and-equality|Lesson 04]].)

## Trap 4: floats store binary neighbours, integers stop at $2^{53}$
<!-- bite: 9eeec396-6343-47d8-9f09-6db6e53bf69a -->

```js
console.log(0.1 + 0.2);
console.log(19.99 * 100);
console.log(Number.MAX_SAFE_INTEGER + 1 === Number.MAX_SAFE_INTEGER + 2);
```

```text
0.30000000000000004
1998.9999999999998
true
```

Rule: money in rounded integer minor units; exact big integers as strings or BigInt. ([[languages/13-javascript/06-numbers-and-bigint|Lesson 06]].)

## Trap 5: BigInt refuses arithmetic with Number, allows comparison
<!-- bite: 6c8ab038-eeca-4f59-8cca-58ef6cf2c2b3 -->

```js
try { console.log(10n + 1); } catch (e) { console.log(e.name); }
console.log(10n == 10, 10n === 10, 10n < 11);
```

```text
TypeError
true false true
```

Rule: convert explicitly at the border, knowing BigInt division truncates and `1n / 0n` throws `RangeError` where Number division gives `Infinity`. ([[languages/13-javascript/06-numbers-and-bigint|Lesson 06]].)

## Trap 6: assignment shares the box; copies share the insides
<!-- bite: 92ea4326-6994-4177-9b03-b4e502bc5cc5 -->

```js
const a = { n: 1, inner: { x: 1 } };
const b = a;
b.n = 2;
const copy = { ...a };
copy.inner.x = 9;
console.log(a.n, a.inner.x, a === b);
```

```text
2 9 true
```

Rule: object assignment copies the reference; spread copies the top box only. Mutations through aliases and through shared nested boxes are both visible. ([[languages/13-javascript/07-objects-and-references|Lesson 07]].)

## Trap 7: holes are not stored undefined, and delete makes them
<!-- bite: 12e90380-9b75-4e37-86aa-5182241b62b2 -->

```js
const sparse = [1, , 3];
console.log(sparse.length, 1 in sparse, sparse[1]);
const a = [1, 2, 3];
delete a[1];
console.log(a.length, a.join("-"));
console.log([10, 9, 80, 1].sort());
```

```text
3 false undefined
3 1--3
[ 1, 10, 80, 9 ]
```

Rule: test holes with `in`; remove elements with `splice`/`filter`, never `delete`; sort numbers with `(x, y) => x - y`, because the default sort compares text. `sort` also mutates in place — `const s = arr.sort(...)` leaves `s === arr` true. ([[languages/13-javascript/08-arrays-and-their-caveats|Lesson 08]].)

## Trap 8: emoji take two slots; strings cannot be edited
<!-- bite: 73c39290-85c1-4e0e-8119-d818d0929017 -->

```js
const s = "a😀b";
console.log(s.length, [...s].length);
try { let w = "abc"; w[0] = "x"; } catch (e) { console.log(e.name); }
```

```text
4 3
TypeError
```

Rule: `.length` counts UTF-16 code units; spread and `for...of` count code points. Strings are immutable — build new ones. ([[languages/13-javascript/05-strings|Lesson 05]].)

## Seeing the checklist cluster
<!-- bite: a63d1f65-b08b-4014-b35e-7dbf20b994e7 -->

![The caveats of lesson 21 grouped into clusters from equality through async to modules, each with a runnable repro in the lesson](images/js-caveats-map.svg)

## Trap 9: var in a loop shares one binding; let does not
<!-- bite: f322d9a7-dc5a-4b8f-a518-ce4ec6abbedc -->

```js
const varFns = [];
for (var i = 0; i < 3; i++) varFns.push(() => i);
console.log(varFns.map(f => f()));

const letFns = [];
for (let j = 0; j < 3; j++) letFns.push(() => j);
console.log(letFns.map(f => f()));
```

```text
[ 3, 3, 3 ]
[ 0, 1, 2 ]
```

Rule: closures capture bindings. One `var` binding ends at `3` for all; `let` mints one binding per iteration. ([[languages/13-javascript/09-functions-scope-and-closures|Lesson 09]].)

## Trap 10: dead-zone reads throw, var reads silently give undefined
<!-- bite: a98d4ac8-55f7-45b9-b919-eedf9f0c3614 -->

```js
function demo() {
  console.log("var before:", x);
  var x = 5;
}
demo();
try { console.log(y); } catch (e) { console.log("let before:", e.name); }
let y = 1;
try { console.log(typeof y2); } catch (e) { console.log("typeof TDZ:", e.name); }
let y2 = 1;
console.log(typeof neverDeclaredXYZ);
```

```text
var before: undefined
let before: ReferenceError
typeof TDZ: ReferenceError
undefined
```

Rule: hoisting prepares bindings differently per keyword. Prefer `let`/`const` so early reads fail loudly; remember `typeof` throws only inside a dead zone. ([[languages/13-javascript/03-variables-hoisting-and-the-tdz|Lesson 03]].)

## Trap 11: extracting a method loses this
<!-- bite: b3f626f7-f592-40c4-947a-65f79429350c -->

```js
const person = { name: "Ada", greet() { return `hi ${this.name}`; } };
console.log(person.greet());
const extracted = person.greet;
try { extracted(); } catch (e) { console.log(e.name); }
console.log(person.greet.bind(person)());
```

```text
hi Ada
TypeError
hi Ada
```

Rule: hand callbacks over as `() => obj.method()` or `obj.method.bind(obj)`. Arrows capture `this` from where written; they cannot recover a lost one. ([[languages/13-javascript/10-this-and-arrow-functions|Lesson 10]].)

## Trap 12: reads climb the prototype chain; writes stay home
<!-- bite: 5caf82ff-1d19-41c6-b2e8-73590ecbfafc -->

```js
function Animal(name) { this.name = name; }
Animal.prototype.speak = function () { return `${this.name} speaks`; };
const dog = new Animal("Doggo");
console.log(dog.speak(), Object.hasOwn(dog, "speak"));
dog.speak = () => "own";
console.log(dog.speak());
delete dog.speak;
console.log(dog.speak());
console.log(Object.create(Animal.prototype) instanceof Animal);
```

```text
Doggo speaks false
own
Doggo speaks
true
```

Rule: assigning `dog.speak` shadows for one instance; editing `Animal.prototype` changes all; `instanceof` only checks the chain — a forged object passes, and replacing `Foo.prototype` orphans older instances. ([[languages/13-javascript/11-prototypes-and-inheritance|Lesson 11]]–[[languages/13-javascript/12-classes|lesson 12]].)

## Trap 13: a promise beats a due timer, await queues behind sync code
<!-- bite: 5cc4147e-3325-44da-a2fe-5cb2cb4b59bc -->

```js
console.log("1 start");
setTimeout(() => console.log("4 timeout"), 0);
Promise.resolve().then(() => console.log("3 promise"));
console.log("2 end");
```

```text
1 start
2 end
3 promise
4 timeout
```

Rule: stack, then microtasks drained completely, then one macrotask. Microtasks queued during a drain join its tail; a self-renewing microtask starves timers. ([[languages/13-javascript/16-the-event-loop|Lesson 16]].)

## Trap 14: sequential awaits add their delays
<!-- bite: d3a8904d-8e0c-4c7d-882d-a60e49168001 -->

```js
const delay = (ms, v) => new Promise(r => setTimeout(() => r(v), ms));
const a = await delay(30, "first30");
const b = await delay(10, "second10");
console.log(a, b);
const both = await Promise.all([delay(30, "first30"), delay(10, "second10")]);
console.log(both.join(","));
```

```text
first30 second10
first30,second10
```

Measured elapsed: the sequential pair took at least 40 ms, the launched-together pair under 40 ms (31 ms when measured). Rule: launch independent promises first, then combine with `all` (order kept) — and pick `allSettled`/`race`/`any` by which settlement should win. ([[languages/13-javascript/17-promises-and-async-await|Lesson 17]].)

## Trap 15: an unhandled rejection is a fatal exit in Node
<!-- bite: da3138e6-6a88-47df-809c-7e7915e8bbd3 -->

Run as its own file (`21-unhandled.mjs`):

```js
console.log("before");
Promise.reject(new Error("nobody catches me"));
console.log("after scheduling rejection");
```

Measured: both lines print, then Node prints the error trace and exits with code `1`. The handled twin (same rejection with `.catch` attached, printing `caught: handled one`) exits `0`. Rule: every promise gets a rejection path where it is born — `catch`, `try`/`await`, or a handling combinator — including async functions called without `await`. ([[languages/13-javascript/17-promises-and-async-await|Lesson 17]].)

## Trap 16: automatic semicolon insertion rewrites your intent
<!-- bite: f7d97565-af75-4146-a0e1-a98365838130 -->

```js
function ret() {
  return
  42;
}
console.log(ret());

function bracket() {
  const values = [10, 20, 30];
  const first = values
  [0];
  return first;
}
console.log(bracket());
```

```text
undefined
10
```

Rule: `return` followed by a newline returns `undefined` (the `42` is a separate, unreachable statement), and a statement beginning with `[` after a value continues it as indexing — `first` became `values[0]`, the number `10`. Semicolons and closing-brace discipline are semantic, not decoration. (Measured in writing; no single earlier lesson owns this trap, which is why it is collected here.)

## Trap 17: JSON round trips drop, null, round and throw — by table
<!-- bite: 371c18eb-41d6-447e-81e5-7f6c0ac6fb70 -->

```js
console.log(JSON.stringify({ u: undefined, n: null }));
console.log(JSON.stringify([undefined, NaN]));
const back = JSON.parse(JSON.stringify({ d: new Date(0) }));
console.log(typeof back.d);
try { JSON.stringify({ big: 1n }); } catch (e) { console.log(e.name); }
console.log(JSON.parse('{"n":9007199254740993}').n);
```

```text
{"n":null}
[null,null]
string
TypeError
9007199254740992
```

Rule: objects drop unrepresentable properties, arrays null them, dates return as strings, BigInt and cycles throw, and integers past the safe ceiling round. Rebuild with replacer/reviver, tag big integers as strings, and merge parsed keys only into `Map` or null-prototype boxes. ([[languages/13-javascript/19-json-and-data-caveats|Lesson 19]].)

## Trap 18: keys reorder and __proto__ is a setter, not a key
<!-- bite: 1a01294f-1bce-4071-954a-b7c60bc4e2de -->

```js
console.log(Object.keys({ b: 1, 2: "two", a: 3, 1: "one" }));
const o = {};
o["__proto__"] = { polluted: true };
console.log(Object.keys(o), o.polluted);
```

```text
[ '1', '2', 'b', 'a' ]
[] true
```

Rule: integer-like keys iterate first, ascending; assigning `"__proto__"` changes the object's prototype and stores no key. Arbitrary keys belong in a `Map`. ([[languages/13-javascript/07-objects-and-references|Lesson 07]] and [[languages/13-javascript/18-maps-sets-and-weak-collections|lesson 18]].)

## Trap 19: Node's top-level timer-versus-immediate order is not a rule
<!-- bite: 1d7441de-e72b-4305-b7ef-2daa93e00dc9 -->

```js
setTimeout(() => console.log("timeout 0 top"), 0);
setImmediate(() => console.log("setImmediate top"));
```

Measured on the recorded Node across repeated identical runs: both orders occurred. Inside an `fs` callback, by contrast, `setImmediate` ran before the zero timer on every run, and `process.nextTick` ran before promise callbacks inside timer and I/O callbacks — while at ES-module top level the promise callbacks ran before nextTick. Rule: build only on orders measured in the context you schedule from, and record your version. ([[languages/13-javascript/16-the-event-loop|Lesson 16]] and [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|lesson 20]].)

## Trap 20: circular imports read the dead zone at top level
<!-- bite: 204b299b-ba4b-45f7-84b3-5b305e05cc0e -->

<!-- bite: d17fe27f-c77f-4e1a-b836-ace2a29f042a -->

Files `a.mjs` (imports `b`, exports `a` after logging) and `b.mjs` (imports `a`, logs `a` at top level) form a cycle. Measured in writing: evaluation of `b` reads `a`'s uninitialised `const` and Node exits 1 with `ReferenceError: Cannot access 'a' before initialization`. Rule: in a cycle, cross-reads belong inside functions called after loading, never at top level. Imports also evaluate before the importer's body, and CJS `require` caches — order is a mechanism, not a guess. ([[languages/13-javascript/03-variables-hoisting-and-the-tdz|Lesson 03]] and [[languages/13-javascript/15-modules-esm-and-cjs|lesson 15]].)

## The JavaScript in this lesson
<!-- bite: 1b9f3f01-5213-434e-ad04-2a91ca4a58c1 -->

1. **`===`, `Number.isNaN`, `Array.isArray`**: The defended tests replacing loose equality, self-comparison and `typeof` guesses.
2. **Integer minor units, strings, BigInt**: The three exact homes for money, identifiers and big integers, chosen before arithmetic starts.
3. **`let` loop bindings and `const` declarations**: Binding discipline that makes captures per-iteration and readiness explicit.
4. **`bind` and arrow wrappers**: The two defended hand-overs for methods used as callbacks.
5. **Explicit comparators and copying sorts**: `(a, b) => a - b` for numbers, `slice`-then-sort or `toSorted` where the original must survive.
6. **Replacers, revivers, `structuredClone`**: Round-trip policy and honest in-programme copying.
7. **Queue tables**: The debugging method for every ordering surprise — draw the turn, name the queue.

## Common pitfalls and traps
<!-- bite: 607cf1da-fa1f-45eb-9ff0-71a22607e171 -->

1. **Defending against one trap and walking into its neighbour.** Strict equality does not fix float storage; integer money does not fix string sorting. Run the whole checklist over new code, not the favourite item.
2. **Treating the list as history.** Every trap here is live behaviour of the recorded Node, measured for this lesson. If your run disagrees, your version is part of the finding — record it.
3. **Copying repros into production code as patterns.** The traps are demonstrations; the defended forms are in each trap's rule line and The JavaScript section.
4. **Stopping at the first mechanism.** Combinations (Trap 4 rounds, Trap 7 sorts as text, Trap 17 rounds again in transit) need the stack walked end to end.
5. **Scheduling on unmeasured order.** Trap 19's top-level pair reversed between identical runs. Context and version are part of any ordering claim.

## Check your understanding
<!-- bite: c7b9097c-e595-46f8-abf8-915ffd9aa655 -->

Try each one before you open the answer.

1. <!-- q: mcq id="490b92da" -->
   A total computed from prices arrives as `1998.9999999999998` hundredths. Which traps are acting, and what is the defended form?

   - [ ] Only loose equality; use `===`
   - [x] Binary float storage (Trap 4); convert once with rounding to integer minor units and keep integers
   - [ ] Only sorting; pass a comparator
   - [ ] Only JSON; send floats as text

   <details><summary>Answer</summary>

   Trap 4: `19.99 * 100` stores `1998.9999999999998`. `Math.round(19.99 * 100)` gives `1999`, and integer minor-unit arithmetic is exact below the safe ceiling.

   </details>

2. <!-- q: mcq id="9c824dd8" -->
   Three callbacks made in a `var` loop all print the loop's final value. The defended rewrite is:

   - [ ] Wrap each in `setTimeout`
   - [x] Use `let` in the loop head, minting a binding per iteration
   - [ ] Call them immediately inside the loop
   - [ ] Store them in a `Map`

   <details><summary>Answer</summary>

   `let` (Trap 9): `[3, 3, 3]` becomes `[0, 1, 2]` because each closure captures its own iteration binding.

   </details>

3. <!-- q: exact id="4da9db13" answer="undefined" -->
   Trap 16's `ret()` prints what, and why?

   <details><summary>Answer</summary>

   `undefined`. A newline after `return` ends the return statement; the `42` on the next line is unreachable.

   </details>

4. <!-- q: gap id="6c13684f" answers="microtasks|microtask queue" -->
   In Trap 13, the promise callback prints before the due zero timer because ___ drain first.

   <details><summary>Answer</summary>

   Microtasks — the whole microtask queue drains before the next macrotask is taken.

   </details>

5. <!-- q: mcq id="0313f7a0" -->
   A method is passed to a library that calls it plainly, and its first property read throws. The two defended hand-overs are:

   - [ ] `call` once stored in a variable, and renaming
   - [x] `obj.method.bind(obj)`, or `() => obj.method()`
   - [ ] Extracting it earlier, and `apply` with no arguments
   - [ ] Making it an arrow property in the object literal

   <details><summary>Answer</summary>

   Bind (binding travels with the function) or arrow wrapper (the method call happens inside) — Trap 11. An arrow property captures the surrounding `this`, which at module top level is `undefined`.

   </details>

6. <!-- q: open id="57cef634" -->
   Your program's output order differs between two runs with no changes. Which collected trap is the prime suspect, and what do you do before claiming a rule?

   <details><summary>Answer</summary>

   Trap 19 (and the nextTick half of Trap 13's Node rows): unordered top-level phase pairs reverse between runs. Record `node --version`, run repeatedly, and only build on orders stable in the scheduling context you use.

   </details>

## Check your understanding: worked problems
<!-- bite: 579be3bc-d3fd-4eb8-9f2c-052e7c820a0a -->

Work each one before you open the answer.

1. <!-- q: exact id="b516b55b" answer="4, 4, 4, 4" accept="4,4,4,4" -->
   Predict with fresh bound: closures from `for (var i = 0; i < 4; i++)`, called after the loop.

   <details><summary>Answer</summary>

   Four `4`s — one shared binding at its final value (Trap 9, bound 4 measured in writing for the loop lesson).

   </details>

2. <!-- q: mcq id="4b3dd066" -->
   Predict: `console.log("" == 0, 0 == "0", "" == "0")`.

   - [ ] true, true, true
   - [x] true, true, false
   - [ ] false, false, false
   - [ ] true, false, true

   <details><summary>Answer</summary>

   `true, true, false` — Trap 3's broken chain: conversions land both on `0`, direct string comparison does not convert.

   </details>

3. <!-- q: exact id="1c44f1c7" answer="10" -->
   Predict Trap 16's bracket function result for values `[10, 20, 30]` with `const first = values` continued by `[0];` on the next line.

   <details><summary>Answer</summary>

   `10`. The `[0]` indexes `values` as a continuation, so `first` is the number at index 0, measured in Trap 16.

   </details>

4. <!-- q: open id="eab3d687" -->
   A round trip turns a record's `when` field from a Date into text and its `total` from `9007199254740993` into `9007199254740992`. Name the traps and the two landing fixes.

   <details><summary>Answer</summary>

   Trap 17 twice over: dates serialise via `toJSON` to strings (revive with a reviver) and big integers land in a Number past the safe ceiling (send as strings, optionally tagged, and rebuild in the reviver).

   </details>

## Practice — independent task
<!-- bite: 92126303-9713-4a45-a563-9121ccbfba64 -->

Pick any three traps you have not yet run yourself. Write each repro from memory in `21-mine.mjs` (predicting outputs in comments first), run it, and reconcile. Then take one piece of your own earlier practice file and audit it against the full list, fixing what you find.

**Done when** the three repros match their measured outputs, and your audit lists at least the traps you checked — with any defect found and its defended fix named.

## Tradeoffs, limits and extensions
<!-- bite: 61c80608-e0a7-4ce5-b895-42505933840f -->

A checklist trades derivation for vigilance: it catches the known mechanisms fast, and stays silent about combinations and about next year's runtime facts. That is why every trap here carries its repro and its home lesson — when a symptom matches no trap, the repro habit (smallest runnable case, queue table, version recorded) is the transferable skill. Trap 19 is the standing reminder: some orders are not rules, and discovering that by repeated runs is a result, not a failure of the list.

## Before moving on
<!-- bite: e89e37b1-c04a-407b-a358-0b2a28e49ec2 -->

**Done when** you have run at least the traps you had not met first-hand, can name the defended form for each, and have audited one of your own files against the whole list.

**Next:** [[languages/13-javascript/22-practice-exercises|22 — Practice Exercises]]. The checklist becomes homework: exercises that make you reproduce the gotchas on purpose, solutions measured in the lesson after.

## Related
<!-- bite: 404d15fe-3aa4-4b31-b041-77d58288886d -->

- [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Previous: The Runtime: How Node Runs Your Code]]
- [[languages/13-javascript/16-the-event-loop|The Event Loop]] — Traps 13 and 19 in full
- [[languages/13-javascript/19-json-and-data-caveats|JSON and Data Caveats]] — Trap 17 in full

## About this lesson
<!-- bite: 0cac813d-81fc-47e1-bd90-48566dfb39a2 -->

- **Level:** Intermediate to Advanced. Part of [[languages/13-javascript/index|JavaScript]]: twenty traps collected, each with a runnable repro measured on the authoring machine's recorded Node, its rule, and its defended form.
- Repros for the moving traps (event loop, sequential await, unhandled rejection, circular modules, phase order) are the home lessons' measured runs, repeated for this lesson where stated. Run `node --version` where you work, record it, and run every repro against that record.
