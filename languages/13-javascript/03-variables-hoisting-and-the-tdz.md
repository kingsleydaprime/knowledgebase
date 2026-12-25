---
id: 52e462ad-d635-4c2d-89c5-a88ffcd56daf
---

# Variables, Hoisting and the TDZ

**Hoisting creates a scope's bindings before its lines run: var as undefined, functions callable, and let or const locked in the temporal dead zone.**

## Before you start
<!-- bite: 3eb9b2e2-fd2a-4122-ba71-421596b2c849 -->

You should be able to run a file and predict `typeof` for each kind, from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]]. The module files you write have been ES modules, which run in strict mode; that matters in [[languages/13-javascript/05-strings|lesson 05]]'s string rules.

After this lesson you will be able to:

1. Predict what each declaration keyword gives you before its line runs.
2. Explain the temporal dead zone, and why `typeof` throws inside it for `let` yet answers for a never-declared name.
3. Choose `const` and `let` over `var` and say what each choice protects.

## What hoisting is
<!-- bite: 4cd63e1e-9b57-4a70-a309-4ff1f9c49f51 -->

You call a function on line 3 that is written on line 20, and it works. You read a variable on line 1 that is declared on line 5, and Node either answers `undefined` or throws — depending on one word in the declaration. Why does the same "before its line" read give three different answers?

Because when Node starts a scope, it first creates every binding the scope declares, before a single line runs. That creation is hoisting. What gets created, and with what initial value, is decided by the keyword: `var` creates the binding already holding `undefined`; a function declaration creates it holding the function; `let` and `const` create it locked, in a temporal dead zone, until their line executes. Hoisting is not lines moving. It is bindings being prepared early, differently per keyword.

## Think of it like this
<!-- bite: d1d2fec5-8f5c-4384-8597-2d870f77de71 -->

Think of a class register prepared before the lesson. The teacher writes every pupil's name on the board before anyone sits down. A `var` pupil is on the board with the note "not arrived yet" — present, empty. A function-declaration pupil is on the board already dressed and ready to answer. A `let` pupil's name is there but covered with paper until their turn comes; lifting the paper early is the error.

**Where the picture stops working.** A covered name on a board is just hidden. The dead zone is a real state of the binding: reading it, writing it, or even `typeof`-ing it throws a `ReferenceError`, while a name that was never declared at all answers `undefined` to `typeof`. Cover and absence are different states, and JavaScript keeps them different.

## Where we stopped
<!-- bite: de0f04d0-26ba-49e4-ae38-843e8338cd05 -->

`js-lab` holds the files through `02-types.mjs`. This lesson adds `03-hoisting.mjs`, which reads bindings before their lines on purpose, each in its own function or `try` block so one throw cannot hide the next result.

## Terms used in this lesson
<!-- bite: 36cb5096-aa46-429f-880a-e422fed762ff -->

1. **Binding**: This is a name joined to a value in a scope. Declaring a variable creates a binding; assigning gives it a value.
2. **Declaration**: This is the statement that creates a binding, with `var`, `let`, `const`, or a function declaration. The keywords differ in scope and in what hoisting prepares.
3. **Scope**: This is the region of code where a binding can be used. `var` binds to the nearest function or module; `let` and `const` bind to the nearest block.
4. **Hoisting**: This is the early creation of a scope's bindings before its lines run. The values prepared depend on the keyword, which is the whole lesson.
5. **Temporal dead zone (TDZ)**: This is the locked state of a `let` or `const` binding between the start of its scope and its declaration line. Any access in that window throws a `ReferenceError`.
6. **Block**: This is a region inside braces, such as an `if` body or a bare `{ }`. `let` and `const` live and die with their block; `var` ignores blocks.

## Step 1: var and function declarations arrive early
<!-- bite: d1cc9c2e-6326-4c38-9207-1cf6b3d57ced -->

```js
function demo() {
  console.log("x before its line:", x);
  var x = 5;
  console.log("x after its line:", x);
}
demo();
console.log(typeof later);
function later() { return 7; }
console.log(later());
```

```text
x before its line: undefined
x after its line: 5
function
7
```

`var x` was created holding `undefined` before the function body ran, so the first read is legal and empty. The function declaration `later` was created holding the function itself, callable from anywhere in the scope, before or after its line.

**Done when** you can explain why the first read prints `undefined` instead of throwing, and why `later()` works above its line.

## Step 2: let and const are locked until their line
<!-- bite: 8f922773-ec82-4c17-ae0d-5897d1c6b241 -->

```js
try { console.log(y); } catch (e) { console.log("let read:", e.name); }
let y = 1;

try { console.log(typeof t); } catch (e) { console.log("typeof in TDZ:", e.name); }
let t = 1;

console.log(typeof neverDeclared);
```

```text
let read: ReferenceError
typeof in TDZ: ReferenceError
undefined
```

Three different answers for "before". A `let` read in the dead zone throws. A `typeof` in the dead zone also throws — the only place `typeof` can throw on a name. And `typeof` of a name declared nowhere answers `"undefined"` without throwing, the old safety rule for probing globals.

**Done when** you can state which of the three throws, which answers, and why the dead zone and absence differ.

## Seeing the dead zone
<!-- bite: e13f09a0-0102-4845-b33a-2e7c4b72b438 -->

![Three bindings before their lines run: var reads as undefined before assignment, a function declaration is already callable, and let or const throw a ReferenceError from the temporal dead zone](images/js-hoisting-tdz.svg)

## Step 3: scope decides where the binding lives
<!-- bite: fcc36628-c3cb-4e46-9e90-3757fdb52d6e -->

```js
function blockVar() {
  if (true) { var inside = 5; }
  return inside;
}
console.log(blockVar());

function blockLet() {
  if (true) { let insideLet = 5; }
  try { return insideLet; } catch (e) { return e.name; }
}
console.log(blockLet());

let shadow = "outer";
{ let shadow = "inner"; console.log("block shadow:", shadow); }
console.log("after block:", shadow);
```

```text
5
ReferenceError
block shadow: inner
outer again
```

`var` ignores the block and binds to the function, so `inside` is still there after the `if`. `let` binds to the block, so outside it the name is not just empty — the read throws. Inside a nested block, `let shadow` creates a second binding that hides the outer one until the block ends.

**Done when** you can predict both function results and say which keyword each one proves.

## Worked example 1: an arrow assigned with const is not hoisted callable
<!-- bite: 854bb37c-587c-4db6-aeca-9514125c9a34 -->

```js
try { early(); } catch (e) { console.log("early const arrow:", e.name); }
const early = () => 1;
console.log(early());
```

```text
early const arrow: ReferenceError
1
```

An arrow assigned to a `const` is a value, not a declaration: the binding sits in the dead zone until the assignment line runs, exactly like any other `const`. Contrast Step 1, where a function declaration was callable before its line.

**Answer:** declarations hoist callable; assigned values, arrow or not, wait for their line under `const` and `let`.

## Worked example 2: the var function arrives as undefined, not callable
<!-- bite: 964a8f78-2b00-4751-b495-90c6d42979fa -->

```js
let fn;
console.log(typeof fn);
fn = () => 9;
console.log(fn());
```

```text
undefined
9
```

(This is the measured shape of `var`: before assignment the binding exists holding `undefined`, so `typeof` answers and calling it would fail as "not a function" rather than as a dead-zone error. The `let` version above shows the locked alternative.)

**Answer:** hoisting prepares the binding, not the value. `var` prepares `undefined`; `let` and `const` prepare a lock.

## The JavaScript in this lesson
<!-- bite: fca761c9-09f3-4bd7-8176-69f8e653368e -->

1. **`var x = 5`**: This creates the binding in the function scope holding `undefined`, then assigns `5` at its line. Prefer `let` and `const`; `var` appears here because its behaviour must be recognised in old code.
2. **`let y = 1` and `const z = 1`**: These create block bindings locked until their line runs. `const` additionally refuses later rebinding of the name.
3. **`function later() {}`**: This declaration creates a fully callable binding at scope entry, usable above its line.
4. **`catch (e)` with `e.name`**: This catches the `ReferenceError` a dead-zone read throws and prints its type name. [[languages/13-javascript/14-errors-and-exceptions|Lesson 14]] teaches errors properly.
5. **`typeof neverDeclared`**: This answers `"undefined"` for a name declared nowhere — the one `typeof` question that never throws.

## Common pitfalls and traps
<!-- bite: 8b58a31e-6782-4b3a-a8db-1855e604fd29 -->

1. **Reading a var before assignment and trusting the empty.** It prints `undefined` silently, then works later. That silent wrong value is how `var` bugs hide; `let` turns the same read into a loud throw.
2. **Assuming `typeof` is always safe.** Inside a dead zone it throws. Probe with `typeof` only for names you believe are declared with `var` or not at all.
3. **Treating an assigned arrow like a declaration.** `const f = () => {}` waits for its line. Hoisted callability belongs to function declarations only.
4. **Expecting `var` to respect blocks.** It binds to the function. Code that "declares in a block, uses after" works by accident under `var` and throws under `let` — correctly.
5. **Rebinding a `const`.** The binding cannot be pointed at a new value. Mutating the properties of a `const` object is still allowed; [[languages/13-javascript/07-objects-and-references|lesson 07]] separates the two.

## Check your understanding
<!-- bite: a6427298-3dd4-4c02-a8ea-6e1ea3e9ffd5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d884c129" -->
   Inside a function, `console.log(x)` runs before `var x = 5`. What prints?

   - [ ] An error is thrown
   - [x] undefined
   - [ ] 5
   - [ ] null

   <details><summary>Answer</summary>

   `undefined`. The `var` binding was created at scope entry holding `undefined`; the assignment has not run yet.

   </details>

2. <!-- q: mcq id="e7ede1ef" -->
   What does reading a `let` binding before its line do?

   - [x] Throws a ReferenceError from the temporal dead zone
   - [ ] Prints undefined
   - [ ] Prints null
   - [ ] Works, like a function declaration

   <details><summary>Answer</summary>

   It throws. The binding exists but is locked until its declaration line runs; that locked window is the dead zone.

   </details>

3. <!-- q: exact id="129e2458" answer="ReferenceError" -->
   What error name does `typeof` of a `let` name in its dead zone produce when caught?

   <details><summary>Answer</summary>

   `ReferenceError`. It is the one case where `typeof` on a name throws instead of answering.

   </details>

4. <!-- q: gap id="69100d31" answers="function" -->
   A ___ declaration is callable above its line, because hoisting prepares it holding the function itself.

   <details><summary>Answer</summary>

   Function declaration. An arrow assigned to `const` is a value and waits for its line, as Worked example 1 showed.

   </details>

5. <!-- q: mcq id="a2597ab7" -->
   `var` declared inside an `if` block is read after the block, inside the same function. What happens?

   - [ ] ReferenceError, because blocks scope var too
   - [x] The value is there; var binds to the function, not the block
   - [ ] undefined, reset when the block ends
   - [ ] null

   <details><summary>Answer</summary>

   The value is there. `var` ignores blocks and binds to the nearest function or module scope, measured in Step 3.

   </details>

6. <!-- q: open id="aea3477a" -->
   Why do modern lessons prefer `let` and `const` over `var`, in one or two sentences?

   <details><summary>Answer</summary>

   `let` and `const` scope to the block you can see and throw loudly on early reads, instead of silently supplying `undefined` and leaking out of blocks. The failures become errors at the read, not wrong values downstream.

   </details>

## Check your understanding: worked problems
<!-- bite: 35c70e53-35cc-47d1-9aff-fa0c8d6cbaf8 -->

Work each one before you open the answer.

1. <!-- q: exact id="885dfaba" answer="undefined" -->
   Predict the first line: a function logs `x`, then runs `var x = 5;`, then logs `x` again. What is the first line?

   <details><summary>Answer</summary>

   `undefined`: the hoisted binding before assignment. The second line is `5`.

   </details>

2. <!-- q: mcq id="9a1f48c1" -->
   Predict: `try { early(); } catch (e) { console.log(e.name); }` followed by `const early = () => 1;`.

   - [x] ReferenceError
   - [ ] TypeError
   - [ ] 1 is printed without an error

   <details><summary>Answer</summary>

   `ReferenceError`. The `const` binding is in its dead zone at the call, unlike a hoisted function declaration.

   </details>

3. <!-- q: exact id="6aaa5ff0" answer="outer" -->
   Predict the last line: `let s = "outer"; { let s = "inner"; } console.log(s);`.

   <details><summary>Answer</summary>

   `outer`. The inner `let` was a separate block binding; when the block ended, the outer one showed again.

   </details>

4. <!-- q: open id="3f3b8667" -->
   `console.log(typeof missing)` prints `undefined` with no throw, yet `console.log(typeof t)` before `let t` throws. Explain the difference in one breath.

   <details><summary>Answer</summary>

   `missing` was never declared, and `typeof` answers `undefined` for undeclared names. `t` is declared but locked in its dead zone, and any access — including `typeof` — throws until its line runs.

   </details>

## Practice — independent task
<!-- bite: 14f88691-d6a2-40ec-b78c-5aef42036ac0 -->

Write `03-predict.mjs`: three small functions, one reading a `var` before its line, one calling a function declaration above its line, one catching a `let` dead-zone read. Predict every line on paper first.

**Done when** your predictions match the run exactly, including which lines threw and were caught.

## Tradeoffs, limits and extensions
<!-- bite: 9ebe9952-60eb-4eb3-87dd-517a76a1625e -->

`var` survives for compatibility and still appears in older code and in [[languages/13-javascript/09-functions-scope-and-closures|lesson 09]]'s loop trap, where its single shared binding is the point. New code in this course uses `const` for bindings that never rebind and `let` for the rest; the dead zone then does useful work, turning ordering bugs into immediate throws. Function declarations remain the hoisted, callable form, used where a helper must be visible throughout a scope.

## Before moving on
<!-- bite: 970051c4-5781-46bd-adb5-1f0cfa5beba7 -->

**Done when** you can predict the three "before its line" answers — `undefined`, callable, throws — and explain the dead zone, the `typeof` exception inside it, and why `var` escapes a block while `let` does not.

**Next:** [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]]. Names sorted, the next surprise is operators quietly changing kinds to make an operation fit.

## Related
<!-- bite: 07239250-d8a5-4280-9e0d-24558bd41e1e -->

- [[languages/13-javascript/02-values-types-and-typeof|Previous: Values, Types and typeof]]
- [[languages/13-javascript/09-functions-scope-and-closures|Functions, Scope and Closures]] — where the var binding's scope does its loop damage

## About this lesson
<!-- bite: 1b27e38f-3904-4cfe-8520-1e5cfab9f48a -->

- **Level:** Beginner. Part of [[languages/13-javascript/index|JavaScript]]: hoisting per keyword, block scope, and the temporal dead zone.
- Every output here was measured on the authoring machine's recorded Node. Run `node --version` where you work, record it, and run the same files against that record.
