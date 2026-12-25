---
id: 74477e2b-7052-4361-8926-fee283d65621
---

# Symbols, Iterators and Generators

**Symbol() mints unguessable keys, Symbol.for shares one, and the iterator protocol of next() returning value and done powers for...of.**

## Before you start
<!-- bite: 14fb02db-cc71-42d7-aa1a-c6bea5b0627c -->

You should be able to explain object keys and prototype lookup from [[languages/13-javascript/07-objects-and-references|07 — Objects and References]] and [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]]. Loops over arrays will now be explained rather than merely used.

After this lesson you will be able to:

1. Choose between `Symbol()`, `Symbol.for` and string keys, and say which code can see each.
2. Drive an iterator by hand with `next()`, and build an iterable whose `[Symbol.iterator]()` mints a fresh cursor per pass.
3. Trace a generator's suspension and resumption, including `return()` on early exit.

## What symbols and iterators are
<!-- bite: fb43c55b-b3aa-4e6f-8e0f-de2a3a465a4d -->

Object keys so far have been strings anyone can guess — including `"__proto__"`, with consequences in [[languages/13-javascript/07-objects-and-references|lesson 07]]. Symbols are the third key kind: values a caller cannot reconstruct by spelling, created fresh by each `Symbol("id")` call. Iterators answer a different question: how does `for...of` get the next item from anything at all — an array, a string, a hand-made counter? By a small protocol. An iterable hands out an iterator; an iterator answers `next()` with `{ value, done }` until `done` is true. `for...of`, spread, `Array.from` and generators are all clients of that protocol, which this lesson first drives by hand, then generates.

## Think of it like this
<!-- bite: 6358a243-446f-4dea-9f9d-7fce8a7e93ac -->

Think of a ticket machine at a park gate. An iterable is the machine; pressing it gives you a personal ticket stub-machine. Each press of `next()` advances your own machine and hands you the next ticket, until it stamps DONE and hands over nothing. Your neighbour's machine is separate, starting from the beginning. A generator is a machine whose ticket sequence is written by a program that pauses after printing each ticket.

**Where the picture stops working.** A park machine gives tickets in a fixed stack. A generator's program can compute each ticket from state it keeps while suspended — counters, files, other generators delegated to it. The pause-and-resume is the mechanism; the fixed stack is only its simplest program.

## Where we stopped
<!-- bite: 7599bfb4-2a9d-4ab1-8279-5ce518708b61 -->

`js-lab` holds files through `12-classes.mjs`. This lesson adds `13-iterators.mjs` and `13-generators.mjs`.

## Terms used in this lesson
<!-- bite: 9253243a-9f53-4320-9d81-39cc1acde45e -->

1. **Symbol**: This is a primitive value that is unique each time `Symbol(description)` is called. Two symbols with the same description are still different keys.
2. **Symbol.for(key)**: This looks up (or creates) the shared symbol for a string key in the global registry. `Symbol.keyFor(sym)` reverses it.
3. **Iterable**: This is an object with a `[Symbol.iterator]()` method returning a fresh iterator. Arrays, strings, Maps and Sets are iterables.
4. **Iterator**: This is an object with `next()` returning `{ value, done }` — a value until `done` becomes true, then final. `for...of` drives exactly thisshape.
5. **Generator**: This is an iterator created by a `function*` containing `yield`. Calling it runs no body; each `next()` resumes it to the next `yield`.
6. **Well-known symbol**: This is a built-in symbol such as `Symbol.iterator`, used by the language itself as a protocol key.

## Step 1: Symbol() mints unique keys; Symbol.for shares one
<!-- bite: 15881b1b-f7ac-45e9-af86-47d5335377d1 -->

```js
const s1 = Symbol("id");
const s2 = Symbol("id");
console.log(s1 === s2);
console.log(Symbol.for("id") === Symbol.for("id"));
console.log(Symbol.for("id") === s1);
console.log(Symbol.keyFor(Symbol.for("id")), Symbol.keyFor(s1));
```

```text
false
true
false
id undefined
```

Each call to `s1 === s2` is `false` (each `Symbol()` mints fresh, despite the same description); the registry pair is `true` (one entry); the private symbol never equals the registry one (third line `false`); and `keyFor` returns `"id"` for the registry symbol and `undefined` for a private one (last line).

Use `Symbol()` for keys nobody else should guess — private-ish slots on shared objects. Use `Symbol.for` when separate modules must agree on the same key without importing it. String keys remain the visible, serialisable defaults ([[languages/13-javascript/19-json-and-data-caveats|lesson 19]] shows symbols vanishing from JSON, which is sometimes the point).

**Done when** you can say which of the two makes a hidden key and which makes a shared one, and how to check which you hold.

## Step 2: symbol keys hide from everyday listings
<!-- bite: 3f580ff8-ca51-4463-b6a0-d6a6023c315f -->

```js
const bag = { visible: 1, [Symbol("secret")]: 42 };
console.log(Object.keys(bag));
console.log(Object.getOwnPropertySymbols(bag).length);
console.log(JSON.stringify(bag));
```

```text
[ 'visible' ]
1
{"visible":1}
```

`Object.keys` lists string keys only. `getOwnPropertySymbols` admits there is one symbol key. `JSON.stringify` drops symbol-keyed properties entirely. Symbols are keys for the code that holds the symbol value; enumeration tools built for strings step over them quietly. Well-known symbols such as `Symbol.iterator` work the same way, with the language holding the reference.

**Done when** you can name a listing tool that sees symbol keys and one that cannot.

## Step 3: driving for...of by hand
<!-- bite: 0410209c-dc48-4281-b66b-391810d108f5 -->

```js
const counter = {
  [Symbol.iterator]() {
    let n = 0;
    return {
      next() {
        n++;
        return n <= 3 ? { value: n, done: false } : { value: undefined, done: true };
      },
    };
  },
};
console.log([...counter]);

const it = ["a", "b"][Symbol.iterator]();
console.log(it.next());
console.log(it.next());
console.log(it.next());
```

```text
[ 1, 2, 3 ]
{ value: 'a', done: false }
{ value: 'b', done: false }
{ value: undefined, done: true }
```

This is the whole protocol. `[Symbol.iterator]()` mints a new iterator object whose closure holds the cursor `n`. Each `next()` returns the pair `for...of` expects: a value with `done: false`, then a final `done: true` that ends the loop without yielding its `value`. Spreading `[...counter]` ran the protocol to exhaustion. Because each `[Symbol.iterator]()` call mints a fresh cursor, `counter` is reusable: measured in writing, spreading it twice both gave `[1, 2, 3]`. An array's iterator behaves identically, including reporting `done: true` forever once exhausted.

**Done when** you can write the hand iterator for `1, 2, 3` from memory and say why it restarts each pass.

## Seeing the protocol run
<!-- bite: ac753ed1-1cab-4115-9183-83eecb9ce1c2 -->

![A generator trace where creating it runs no body, the first next call runs to the first yield, later next calls resume after each yield, and a return value arrives with done true](images/js-iterators-generators.svg)

## Step 4: generators suspend at yield
<!-- bite: 413ca566-3827-428f-bd9e-ca759e3662b7 -->

```js
function* gen() {
  console.log("gen start");
  yield 1;
  console.log("gen resumed 1");
  yield 2;
  return 99;
}
const g = gen();
console.log("created, body not started");
console.log(g.next());
console.log(g.next());
console.log(g.next());
console.log(g.next());
```

## Step 4: generators suspend at yield: what it prints
<!-- bite: de9d2a0a-0b6e-44d0-b09b-13969039e0a5 -->

```text
created, body not started
gen start
{ value: 1, done: false }
gen resumed 1
{ value: 2, done: false }
{ value: 99, done: true }
{ value: undefined, done: true }
```

Calling `gen()` created the generator without running one line of its body. The first `next()` ran it to `yield 1`, handed back `{ value: 1, done: false }` and suspended with locals intact. The second resumed after the yield, printed, and yielded `2`. The third ran to `return 99`, delivering `{ value: 99, done: true }`. After that, every `next()` answers `{ value: undefined, done: true }`. Note what `for...of` does with the `99`: nothing. The loop yields only values delivered with `done: false`; measured in writing, `[...gen()]` is `[1, 2]`, the return value discarded by the consuming protocol.

Interleaving two generators shows suspension is per-generator state: measured `letters` and `numbers` advanced alternately gave `a, 1, b, 2` in call order. Delegation with `yield*` forwards another iterable's values, measured as `[1, 2, 3]` for `yield* [1, 2]` then `yield 3`.

**Done when** you can trace the four `next()` calls above, including which lines print between them.

## Worked example 1: early exit calls return()
<!-- bite: 06f4e404-d19d-491d-ab98-d3c63c1b3d24 -->

```js
function* finite() {
  try {
    yield 1;
    yield 2;
    yield 3;
  } finally {
    console.log("generator finally runs");
  }
}
const f = finite();
console.log(f.next().value);
console.log(f.return("early"));
console.log(f.next());

for (const v of finite()) {
  console.log("got", v);
  break;
}
```

## Worked example 1: early exit calls return(): what it prints
<!-- bite: e779bfaf-3426-4f6f-bb01-9795c1419484 -->

```text
1
generator finally runs
{ value: 'early', done: true }
{ value: undefined, done: true }
got 1
generator finally runs
```

An explicit `return()` on a suspended generator resumes it as if a `return` statement ran at the suspension point: `finally` blocks execute, then the generator is done. Breaking out of `for...of` early does the same thing — the loop calls the iterator's `return()` on abrupt exit — which is how an infinite generator (measured in writing with a `while (true)` counter) can be broken after `[0, 1]` and still run its cleanup.

**Answer:** suspension is not abandonment. `return()` and early loop exit both unwind through `finally`.

## Worked example 2: strings iterate code points
<!-- bite: 6cbb1b73-46a4-40c6-bc14-6387a85bb953 -->

```js
console.log([..."a😀b"]);
console.log("a😀b".length);
```

```text
[ 'a', '😀', 'b' ]
4
```

[[languages/13-javascript/05-strings|Lesson 05]]'s split, explained by this lesson's protocol: the string iterator yields code points (surrogate pairs whole), while `.length` counts code units. Spread goes through the iterator; that is also why spreading a sparse array densified holes to `undefined` in [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]] — the iterator yields a value for every index.

**Answer:** character-wise tools ride the iterator; unit-wise tools read the storage. Choose by which count you mean.

## Worked example 3: one-shot iterators versus reusable iterables
<!-- bite: 3bbcf6be-2a4d-41f6-b6cb-8cac1b451b6c -->

```js
const cursor = [1, 2, 3][Symbol.iterator]();
console.log([...cursor]);
console.log([...cursor]);

const reusable = [1, 2, 3];
console.log([...reusable], [...reusable]);
```

```text
[ 1, 2, 3 ]
[]
[ 1, 2, 3 ] [ 1, 2, 3 ]
```

An iterator is a cursor: once exhausted it stays exhausted, because it *is* the progress. An iterable is a factory: each `[Symbol.iterator]()` mints a new cursor. Arrays are iterables, so they restart per pass. A generator object is its own iterator, so a generator is one-shot: `[...g]` twice gives the values once and then `[]`. This is the same distinction the Python course's iterator lesson teaches, arrived at from the other side.

**Answer:** request a fresh iterator — from the iterable or a fresh generator call — whenever a second pass is meant.

## The JavaScript in this lesson
<!-- bite: 2648a010-5710-45e2-9b40-da43213608a7 -->

1. **`Symbol(description)`**: This mints a unique primitive key. The description is a label for humans; it does not affect identity.
2. **`Symbol.for(key)` / `Symbol.keyFor(sym)`**: These use the global registry to share one symbol per string key, and to look a registry key back up.
3. **`obj[Symbol.iterator]()`**: This is the iterable protocol entry point: mint a fresh iterator with a `next()` method.
4. **`iterator.next()`**: This returns `{ value, done }`. `for...of` and spread stop at the first `done: true` and ignore that result's `value`.
5. **`function*` and `yield`**: A generator function contains `yield`; calling it starts nothing. Each `next()` resumes it to the next `yield` or the end.
6. **`yield* iterable`**: This delegates: yield everything the other iterable yields, in order, then continue.

## Common pitfalls and traps
<!-- bite: 72f27faa-fcff-4efc-bda7-0651de77a8c3 -->

1. **Expecting `Symbol("id")` twice to match.** Each call mints fresh. Shared agreement needs `Symbol.for` or a passed reference.
2. **Losing data to symbol invisibility.** Symbol-keyed properties are skipped by `Object.keys` and by JSON serialisation. Debugging a "missing" property may be a symbol key.
3. **Treating an iterator as restartable.** A cursor stays exhausted. Re-iterate the iterable, or call the generator function again.
4. **Expecting the generator's `return` value in a loop.** `for...of` discards the `done: true` result's value. Read it with a manual `next()`.
5. **Forgetting early exit still unwinds.** `break` in `for...of` calls `return()`; `finally` blocks in the generator run. Cleanup placed there is reliable — and surprising if unexpected.
6. **Assuming spread counts storage.** Spread rides the iterator: code points for strings, `undefined` for holes in sparse arrays. Length and spread answer different questions ([[languages/13-javascript/05-strings|lesson 05]] and [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]]).

## Check your understanding
<!-- bite: 38fab163-4b2e-490a-98cb-0f1d1caaa643 -->

Try each one before you open the answer.

1. <!-- q: mcq id="81d9d92c" -->
   `Symbol("id") === Symbol("id")` gives:

   - [ ] true, descriptions match
   - [x] false, each call mints a unique symbol
   - [ ] It throws
   - [ ] undefined

   <details><summary>Answer</summary>

   `false`, measured in Step 1. Identity for private symbols is per call; the description is only a label.

   </details>

2. <!-- q: mcq id="c7811235" -->
   Which expression reliably gives the same symbol in two separate modules without sharing a variable?

   - [ ] `Symbol("app")`
   - [x] `Symbol.for("app")`
   - [ ] The string `"app"`
   - [ ] `Object.create(null)`

   <details><summary>Answer</summary>

   `Symbol.for("app")` — the global registry hands back one shared symbol per key, where a string key is guessable and a fresh `Symbol()` never matches.

   </details>

3. <!-- q: exact id="515a8e7d" answer="[]" -->
   Predict the second value: spreading one array iterator twice gives the elements, then what?

   <details><summary>Answer</summary>

   `[]` — the cursor is exhausted and stays exhausted (Worked example 3). The iterable array itself would restart.

   </details>

4. <!-- q: gap id="0df9d6fc" answers="nothing|no body" -->
   Calling a generator function runs ___ of its body until the first `next()`.

   <details><summary>Answer</summary>

   Nothing. The body starts only when the first `next()` resumes it to the first `yield` — the order printed in Step 4.

   </details>

5. <!-- q: mcq id="7e7db50f" -->
   What does `for...of` do with a generator's `return 99` value?

   - [ ] Yields it as the last item
   - [x] Discards it; only `done: false` values are yielded
   - [ ] Throws, generators may not return
   - [ ] Stores it on the iterator

   <details><summary>Answer</summary>

   It discards it. `[...gen()]` measured `[1, 2]`; the `99` arrives only to a manual `next()` caller as `{ value: 99, done: true }`.

   </details>

6. <!-- q: open id="bc7abe66" -->
   Why does `[...counter]` restart each time for the hand-built counter, while `[...cursor]` does not?

   <details><summary>Answer</summary>

   `counter` is an iterable: each `[Symbol.iterator]()` call mints a fresh iterator with its own cursor. `cursor` is one iterator object; spreading consumes that single cursor to exhaustion.

   </details>

## Check your understanding: worked problems
<!-- bite: 9d6f000c-9c7a-4d2a-8187-f4eab203bbde -->

Work each one before you open the answer.

1. <!-- q: exact id="229e6221" answer="1" -->
   Predict: in the Step 3 hand iterator, what is the `value` of the first `next()` result?

   <details><summary>Answer</summary>

   `1`, with `done: false`. The cursor increments to 1 on the first call.

   </details>

2. <!-- q: mcq id="c7756175" -->
   Predict: an infinite `while (true) yield i++` generator, broken from `for...of` after value 2 is seen (values taken while `< 2`).

   - [ ] It loops forever; break cannot exit a generator loop
   - [x] It exits with `[0, 1]` taken, after calling the generator's `return()`
   - [ ] It throws a RangeError

   <details><summary>Answer</summary>

   It exits having taken `[0, 1]`, measured in writing. Loop exit calls `return()`, which unwinds the generator through any `finally`.

   </details>

3. <!-- q: exact id="c4dc779f" answer="a" -->
   Predict the first `next().value` from interleaving `letters` (`"a"`, `"b"`) and `numbers` (`1`, `2`) by calling letters first.

   <details><summary>Answer</summary>

   `"a"`, then `1`, then `"b"`, then `2` were measured when both were advanced alternately — each generator resumes only its own suspension.

   </details>

4. <!-- q: open id="dfd9cb93" -->
   `Object.keys(bag)` omits a property that is plainly set on the object. How do you confirm it is a symbol key, and name it?

   <details><summary>Answer</summary>

   `Object.getOwnPropertySymbols(bag)` lists the symbol keys (Step 2 measured one such key while `Object.keys` showed only `visible`).

   </details>

## Practice — independent task
<!-- bite: 2ba2831c-6e1d-4ae8-a78a-32af8a9763fd -->

Write `13-contract.mjs`: your own iterable of the first three multiples of a step you choose, built with only `[Symbol.iterator]` and `next()`, spread twice to prove restartability; plus a `function*` version yielding the same numbers with a `finally` that logs on early break.

**Done when** both spreads print the same three numbers, the hand iterator reports `done: true` after them, and breaking the generator loop prints the finally line.

## Tradeoffs, limits and extensions
<!-- bite: 0bc09f6e-4c8d-48d1-bdc6-dd39aba66b96 -->

Symbols buy unguessable, collision-free keys at the price of invisibility to string tooling — a deliberate hiding, with `getOwnPropertySymbols` as the admitted back door. Iterators buy one protocol for every sequence shape, at the price of cursor semantics: know whether you hold a factory or a cursor before a second pass. Generators add suspendable programs to that protocol; their `return()` unwinding makes them safe to abandon early, provided cleanup lives in `finally` where the unwinding will find it.

## Before moving on
<!-- bite: ff38e1ce-0cdb-4644-b478-89693285cbbe -->

**Done when** you can drive `next()` by hand, say which symbol maker shares and which mints, and trace a generator through creation, yields, `return()` and exhaustion.

**Next:** [[languages/13-javascript/14-errors-and-exceptions|14 — Errors and Exceptions]]. Suspended generators unwind through `finally`; the next lesson teaches the same unwinding as the language's error mechanism.

## Related
<!-- bite: 1ccc23a8-6ba8-4754-bd7c-6989db0415f9 -->

- [[languages/13-javascript/12-classes|Previous: Classes]]
- [[languages/06-python/06-iterators-generators-and-comprehensions|Python Iterators and Generators]] — the same cursor idea in the vault's Python course

## About this lesson
<!-- bite: af8345f9-94b7-49c5-ad1d-e1a26b7bba82 -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: symbols and the registry, the iterator protocol driven by hand, and generator suspension, delegation and unwinding.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
