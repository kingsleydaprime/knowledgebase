---
id: d61e3b43-e513-4790-89db-5bf670e3285a
---

# this and Arrow Functions

**this is bound by the call, not the writing: method calls take the object, plain strict calls get undefined, and arrows inherit theirs.**

## Before you start
<!-- bite: 570a34b4-46c8-4908-b779-6ce8990dd789 -->

You should be able to explain closures and creation-place scope from [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]], and object references from [[languages/13-javascript/07-objects-and-references|07 — Objects and References]]. Your files are modules, so they run in strict mode: a plain call's `this` is `undefined`, not a global object.

After this lesson you will be able to:

1. Predict `this` for any call shape: method, plain, extracted, `call`/`apply`/`bind`, `new`, and arrow.
2. Explain why extracting a method loses its object, and fix it three ways.
3. Say where an arrow's `this` comes from, and when that is a gift or a trap.

## What this is
<!-- bite: de5d2c3f-bc24-44b5-8bad-a49fd674ecf1 -->

[[languages/13-javascript/09-functions-scope-and-closures|Lesson 09]] ended with a rule: names resolve by creation place. `this` is the famous exception. Inside an ordinary function, `this` is not captured from where the function was written; it is supplied by the call. The same function called two ways has two different `this` values, and called a third way — extracted into a variable, then called plainly — it has none at all, `undefined` in strict code. Arrow functions flip the exception back: they have no `this` of their own and capture the `this` of the code around them, lexically, like any other variable.

## Think of it like this
<!-- bite: 06e6b8af-6afe-43d2-91e7-9ef4a9930edb -->

Think of a singer who sings "my song" — who "my" is depends on how she was introduced. Introduced as the lead singer of this band, "my" is the band. Pushed on stage with no introduction, "my" points at nobody. Handed a name card saying "you are tonight's guest", "my" is the guest. An arrow function never introduces itself; it sings with the voice of whoever stood next to it when the song was written.

**Where the picture stops working.** Singers keep their voice. A function can be reintroduced every call, and `bind` nails the introduction down permanently. Also, giving a fresh singer to every performance (`new`) manufactures the very person the song is about. The four rules below are the introductions, exhaustively.

## Where we stopped
<!-- bite: 7b01dc23-a2a8-41b1-abee-f8795393167f -->

`js-lab` holds files through `09-closures.mjs`. This lesson adds `10-this.mjs`.

## Terms used in this lesson
<!-- bite: 3dcc5833-b9ea-4e3b-b7b4-22509a3e596c -->

1. **this**: This is the object a plain function call is bound to, decided by the call shape. It is not a property of where the function lives.
2. **Method call**: This is a call through an object, `obj.fn()`, which binds `this` to `obj` — the object before the dot in that call.
3. **Extraction**: This is copying a method reference into a variable or passing it as a callback, `const f = obj.fn`. The object before the dot is lost, and with it the binding.
4. **Explicit binding**: This is supplying `this` yourself with `fn.call(obj)` or `fn.bind(obj)`. `bind` returns a new function with `this` fixed permanently.
5. **Lexical this**: This is an arrow function's `this`, captured from the enclosing code where the arrow was written. Arrows cannot be given a new `this` by call, bind or extraction.
6. **Strict plain call**: This is calling a function with no object, `fn()`, in strict (module) code, where `this` is `undefined`.

## The four rules, and the arrow exception
<!-- bite: 6899819d-5b90-4f39-833c-c4c0196b149d -->

In priority order, as measured below:

1. **Method**: `obj.fn()` binds `this` to `obj`.
2. **Plain call**: `fn()` in strict code binds `this` to `undefined`. Reading a property of it throws.
3. **Explicit**: `fn.call(obj)`, `fn.apply(obj)`, `fn.bind(obj)` bind `this` to the object you name. `bind` fixes it for the returned function forever.
4. **New**: `new Maker()` binds `this` to a fresh object linked to `Maker.prototype`.
5. **Arrow exception**: an arrow uses the `this` of its enclosing scope at writing time, whatever the call shape.

## Step 1: method calls, extraction, and the lost object
<!-- bite: b546d3fd-3003-4fae-8cb1-87b6b57af790 -->

```js
const person = {
  name: "Ada",
  greet() { return `hi ${this.name}`; },
};
console.log(person.greet());

const extracted = person.greet;
try { extracted(); } catch (e) { console.log(e.name); }
```

```text
hi Ada
TypeError
```

The method call binds `person`. Extraction copies only the function reference; the call `extracted()` is a plain strict call, so `this` is `undefined` and reading `this.name` throws `TypeError`. The function did not change. The introduction did.

**Done when** you can explain the `TypeError` by naming the rule that replaced method binding with plain-call binding.

## Step 2: naming this explicitly, and permanently
<!-- bite: 7fb2ade3-8677-4f76-a060-3dee10493fb0 -->

```js
console.log(person.greet.call({ name: "Explicit" }));
const bound = person.greet.bind(person);
const again = bound;
console.log(again());
```

```text
hi Explicit
hi Ada
```

`call` invokes at once with your chosen `this`. `bind` returns a new function with `this` bolted down: extracting `bound` again loses nothing, because the binding travels with the function now. `apply` is `call` with an argument array; both were measured giving `hi Applied` in writing with the same greeting function.

**Done when** you can fix an extracted method two ways — arrow wrapper or `bind` — and say which survives further extraction unharmed.

## Seeing the matrix
<!-- bite: 6bcf8c74-f240-4c73-8581-eaab63399cd8 -->

![The this rules as a matrix: a method call takes the object before the dot, a plain strict call gets undefined so extracting a method loses its base, call and bind name the base, new builds it, and an arrow inherits it from where it was written](images/js-this-matrix.svg)

## Step 3: new manufactures this
<!-- bite: 556792a0-a051-4900-963a-993ed135ad7f -->

```js
function Maker(name) { this.name = name; }
const made = new Maker("NewAda");
console.log(made.name, made instanceof Maker);
```

```text
NewAda true
```

With `new`, the engine creates a fresh object, binds it as `this`, runs the function with that binding, and (when the function returns no object) hands back the fresh object. `made.name` is the assignment to that fresh `this`. [[languages/13-javascript/11-prototypes-and-inheritance|Lesson 11]] shows where the fresh object's `instanceof` truth comes from; [[languages/13-javascript/12-classes|lesson 12]] replaces this constructor shape with `class`.

**Done when** you can say who created `made` — no object literal did — and what `this` was during the constructor body.

## Worked example 1: arrows inherit, methods do not
<!-- bite: 456ca5d4-78b4-4eed-9ea5-4df50a6716b4 -->

```js
const host = {
  name: "Lex",
  make() { return () => this.name; },
};
console.log(host.make()());

const maker = host.make;
try { maker()(); } catch (e) { console.log(e.name); }
```

```text
Lex
TypeError
```

Called as `host.make()`, the arrow is created inside a method call whose `this` is `host`, so the arrow captured `host` and later returns `"Lex"` however it is called. Extract `make` first and the plain call sets `this` to `undefined`; creating the arrow then throws when it is invoked — the arrow faithfully inherited an undefined `this`. Arrows do not fix lost `this`; they freeze whichever `this` surrounded their creation.

**Answer:** arrows preserve the enclosing `this`; they cannot recover one that was already lost.

## Worked example 2: callbacks lose this, wrappers keep it
<!-- bite: be678b37-7017-4383-a890-8f925cb7e606 -->

```js
function callLater(fn) { return fn(); }
try { callLater(person.greet); } catch (e) { console.log(e.name); }
console.log(callLater(() => person.greet()));
```

```text
TypeError
hi Ada
```

Passing `person.greet` as a callback hands over the bare function; the callee's plain call loses the object, exactly like extraction. Wrapping in an arrow keeps the method call inside, so `person.greet()` still runs as a method. This is the everyday shape of the trap: libraries and timers call what you hand them, plainly.

**Answer:** hand over `() => obj.method()` or a bound function whenever the method needs its object.

## Worked example 3: top level, and the plain function
<!-- bite: 7a2b0c3d-c50d-4ef0-9b10-998eab3a437d -->

```js
function plain() { return this; }
console.log(plain());
console.log(plain.call({ id: 1 }));
const topArrow = () => this;
console.log(topArrow());
```

```text
undefined
{ id: 1 }
undefined
```

Module top level has no `this` object: in an ES module it is `undefined`, and an arrow written there captures that. (In a browser classic script the top level has a global object instead; Node module files, this course's medium, do not.) A plain function called plainly also gets `undefined` in strict code — sloppy script code would substitute the global object, one more reason module strictness is worth keeping.

**Answer:** `undefined` is the truthful answer for "no introduction", and strict code is what lets it say so.

## The JavaScript in this lesson
<!-- bite: 71b5373e-38a6-4715-9de8-282a2c826337 -->

1. **`obj.method()`**: This binds `this` to `obj` for that call only. The same function extracted and called plainly gets `undefined`.
2. **`fn.call(obj)` / `fn.apply(obj)`**: These invoke `fn` at once with `this` set to `obj`. `apply` passes arguments as one array; `call` lists them.
3. **`fn.bind(obj)`**: This returns a new function with `this` permanently set to `obj`, safe to extract and pass as a callback.
4. **`new Maker()`**: This creates a fresh object, binds it as `this`, runs the constructor, and returns the fresh object (absent an explicit object return).
5. **Arrow functions**: These capture `this` lexically from where they are written. No call shape — not `call`, not `bind` — can rebind an arrow's `this`.
6. **`const f = obj.method`**: This copies the function reference only. The object before the dot is not part of what was copied.

## Common pitfalls and traps
<!-- bite: 58f300f3-8453-4ae1-8a17-3d0ab9fcd7ef -->

1. **Extracting a method and calling it plainly.** The object is gone; `this` is `undefined` and the first property read throws. This is the lesson's central trap, in callbacks above all.
2. **Passing a method as a callback.** Timers, array utilities and libraries call it plainly. Wrap it in an arrow that calls the method, or bind it.
3. **Expecting an arrow property to act like a method.** An arrow written in an object literal captures the surrounding `this` — `undefined` at module top level — not the object it sits in. Object literal methods are written as methods, not arrows, for this reason.
4. **Rebinding an arrow with `call` or `bind`.** It silently does nothing to `this`: arrows keep their captured binding whatever you pass.
5. **Debugging `this` by its writing place.** `this` cares about the call, for plain functions. The same function legitimately has different `this` values on different calls.
6. **Assuming sloppy-mode global substitution.** Module code is strict, so a plain call's `this` is `undefined` and fails loudly. That loudness is a feature to keep.

## Check your understanding
<!-- bite: abbb6e05-06cc-45e6-98fd-e14d8d405fe2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3fd80861" -->
   `const g = person.greet; g();` in strict module code does what?

   - [ ] Prints the greeting; the method carries its object
   - [x] Throws TypeError, because the plain call's `this` is undefined
   - [ ] Prints `hi undefined` without error
   - [ ] Binds `this` to the global object

   <details><summary>Answer</summary>

   It throws. Extraction lost the method-call binding, the plain call binds `undefined`, and reading `this.name` fails — measured in Step 1.

   </details>

2. <!-- q: mcq id="e03f6b26" -->
   Which fix survives being passed as a callback to a library that calls it plainly?

   - [ ] The extracted function itself
   - [x] `person.greet.bind(person)`, or an arrow wrapper `() => person.greet()`
   - [ ] `person.greet.call(person)` stored in a variable
   - [ ] Renaming the extracted variable

   <details><summary>Answer</summary>

   A bound function (binding travels with it) or an arrow wrapper (the method call happens inside). Storing the result of `call` is not a function at all, just its return value.

   </details>

3. <!-- q: exact id="68308e23" answer="undefined" -->
   In a module, a plain function `function f() { return this; }` is called as `f()`. What does it return?

   <details><summary>Answer</summary>

   `undefined`. Strict plain calls bind nothing; measured in Worked example 3.

   </details>

4. <!-- q: gap id="76650fe7" answers="written" -->
   An arrow function's `this` is the `this` of the code around it where it was ___.

   <details><summary>Answer</summary>

   Written. Arrows capture `this` lexically, so `host.make()()` returned `"Lex"` however the arrow was later called.

   </details>

5. <!-- q: mcq id="0912fed6" -->
   Inside `new Maker("Ada")`, what is `this` before the constructor body runs?

   - [ ] The Maker function itself
   - [x] A fresh object, linked to `Maker.prototype`
   - [ ] The argument string
   - [ ] undefined until assigned

   <details><summary>Answer</summary>

   A fresh object. `new` manufactures it, binds it as `this`, runs the body, and returns it.

   </details>

6. <!-- q: open id="e01b6b4b" -->
   A library calls your callback plainly every time. Your method needs its object. Name two correct hand-overs and say why each works.

   <details><summary>Answer</summary>

   `obj.method.bind(obj)` — the function's `this` is fixed at bind time, so the plain call cannot lose it. Or `() => obj.method()` — the arrow body performs a real method call each time, so the binding is remade at the call site inside.

   </details>

## Check your understanding: worked problems
<!-- bite: f1f41aec-fc01-4952-a153-f14a919b42ab -->

Work each one before you open the answer.

1. <!-- q: exact id="79729aff" answer="Explicit" -->
   Predict: `person.greet.call({ name: "Explicit" })` where `greet` returns the greeting with its `this.name`. What name appears?

   <details><summary>Answer</summary>

   `Explicit` — `hi Explicit`, measured in Step 2. `call` names the object himself.

   </details>

2. <!-- q: mcq id="c0abfe34" -->
   Predict: `const make = host.make; make()();` where `make` returns an arrow reading `this.name`, all in strict module code.

   - [ ] "Lex"
   - [x] A TypeError when the arrow runs
   - [ ] "undefined"

   <details><summary>Answer</summary>

   A `TypeError`. The extracted plain call binds `this` to `undefined`, and the arrow captures that nothing faithfully — Worked example 1.

   </details>

3. <!-- q: exact id="5dffd19f" answer="hi Ada" -->
   Predict: `const bound = person.greet.bind(person); const again = bound; again()` — what prints?

   <details><summary>Answer</summary>

   `hi Ada`. Binding travels with the returned function, so re-extraction loses nothing (Step 2).

   </details>

4. <!-- q: open id="b6051ae2" -->
   An object defines `arrowGreet: () => this.name` at module top level and the property is called as a method. Why does it not read the object's name?

   <details><summary>Answer</summary>

   The arrow captures the `this` surrounding its written place — module top level, `undefined` — not the object it happens to sit in. Method calls cannot rebind an arrow, so the captured `undefined` is what the body reads (and throws on, without optional chaining).

   </details>

## Practice — independent task
<!-- bite: 6a905915-68ec-45ba-aa5d-6bdbda7ea275 -->

Write `10-callbacks.mjs` with an object whose method reads its own property, then demonstrate all three hand-overs to a plain-calling helper: extracted (throws), arrow wrapper (works), bound (works). Predict each outcome first.

**Done when** the run shows one `TypeError` caught and printed, then the greeting twice, and you can label which rule decided each.

## Tradeoffs, limits and extensions
<!-- bite: ebe5cc3d-07a8-41c3-acaa-97045e18143f -->

Call-site `this` makes plain functions reusable across objects — one `greet` serves any object with a `name` — at the price of extraction losing the introducer. `bind` buys permanence by manufacturing a new function; arrow wrappers buy it by keeping the method call textual. Arrows themselves are for capturing the surrounding `this` on purpose, inside methods and constructors, and are the wrong tool for object methods that expect to be introduced by their object. [[languages/13-javascript/12-classes|Lesson 12]]'s classes inherit all of these rules unchanged.

## Before moving on
<!-- bite: 6dad0e26-627a-41ca-a89e-9a137292fe4e -->

**Done when** you can predict `this` for method, plain, extracted, `call`, `bind`, `new` and arrow calls, and fix a lost-`this` callback two different ways.

**Next:** [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]]. The fresh object `new` manufactures inherits through a chain; this lesson walks it hop by hop.

## Related
<!-- bite: 02eeff17-6ab5-4ae1-a848-2580ec38e5f2 -->

- [[languages/13-javascript/09-functions-scope-and-closures|Previous: Functions, Scope and Closures]]
- [[languages/13-javascript/12-classes|Classes]] — the same `this` rules wearing `class` syntax
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — lost `this` gathered with its repro

## About this lesson
<!-- bite: 31e85ad0-e6a8-42df-a098-111722ea8b9c -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: the four `this` rules, extraction loss, explicit binding, and lexical `this` in arrows.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record; module top-level `this` described here is the ES-module behaviour those runs used.
