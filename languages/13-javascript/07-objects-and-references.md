---
id: 6e4bcc8c-aa25-4f54-ab22-5907e8d5c2a5
---

# Objects and References

**An object value is a reference to one shared box, so assigning an object copies the pointing, not the contents, and every alias sees every mutation.**

## Before you start
<!-- bite: ac51eab3-1b80-4bb1-b31e-b3c17af07ba8 -->

You should be able to name the kinds and trace conversions from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] and [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]]. [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|Lesson 20]] explains the runtime that makes a parameter a copy of a reference rather than of the box.

After this lesson you will be able to:

1. Predict who sees a mutation, given any aliasing, parameter passing or shallow copy.
2. Say exactly what spread and `Object.assign` copy and what they share.
3. Use `Object.freeze`, `Object.create(null)`, and key-order knowledge deliberately, including the `__proto__` trap.

## What an object reference is
<!-- bite: 9618a96c-4548-4c15-b344-6104e510c6ad -->

Why does changing `b.n` change what `a.n` reads, when changing a copied number never touches its source? Because the two kinds of value are stored differently. A primitive value — number, string, boolean, bigint, symbol, `null`, `undefined` — is copied when it is assigned. An object value is a reference: the variable holds a pointer to one box, and assignment copies the pointer. Both names now point at the same box, so a write through either is a write to the one box both read. Aliasing is not a special feature that can be switched off; it is what assignment means for objects, and every surprise in this lesson is that sentence applied again.

## Think of it like this
<!-- bite: 8b3fe97b-1cb4-4316-81e5-1e03d179764c -->

Think of two paper slips tied to the same parcel. Copying a slip — writing another slip with the same parcel number — does not create a second parcel. Open the parcel and repack it through either slip, and whoever holds the other slip now sees the new contents. A photocopy of a slip for a number, by contrast, is the number itself.

**Where the picture stops working.** Parcels sit still unless someone opens them. Objects can be frozen against writes (shallowly), their contents can be other shared parcels, and copying a slip with spread makes a new parcel whose inner parcels are still the old shared ones. The nesting is where aliasing bugs breed.

## Where we stopped
<!-- bite: bb3b9bc5-eaf4-4313-8b5d-b5af79528645 -->

`js-lab` holds files through `06-bigint.mjs`. This lesson adds `07-objects.mjs`.

## Terms used in this lesson
<!-- bite: 3d76925a-1f83-47fc-a0a4-ee39eb6c02aa -->

1. **Object**: This is a box of named properties, written with braces, `{ n: 1 }`. Arrays and functions are objects too, with extra structure ([[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]] and [[languages/13-javascript/09-functions-scope-and-closures|lesson 09]]).
2. **Reference**: This is a pointer to a box. Object assignment, argument passing and property storage all copy references, never boxes.
3. **Alias**: This is any other name pointing at the same box. Aliases see each other's mutations because there is one box to mutate.
4. **Property**: This is a name–value pair inside a box. Reading a missing property gives `undefined`; it never throws.
5. **Shallow copy**: This is a new top box whose properties are copied — primitives by value, nested objects still by reference. Spread and `Object.assign` make shallow copies.
6. **Freeze**: This is `Object.freeze(box)`, which forbids adding, removing or changing the top box's properties. Nested boxes stay mutable.

## Step 1: assignment copies the pointer
<!-- bite: 72b7ab68-5215-4362-9544-360d36b0e5a1 -->

```js
let a = { n: 1 };
let b = a;
b.n = 2;
console.log(a.n, a === b);

let prim = 1;
let prim2 = prim;
prim2 = 99;
console.log(prim, prim2);
```

```text
2 true
1 99
```

`b = a` copied the reference, so `b.n = 2` wrote the one shared box and `a.n` reads `2`. The primitive copy is a genuine copy: `prim` stays `1` while `prim2` becomes `99`. Identity says the same thing: `a === b` is `true` because there is one box, while two separately written `{}` literals are never `===`, however alike.

**Done when** you can point at the box in each line and say whether the line copies a value or a reference.

## Step 2: parameters are copies of references
<!-- bite: af21380d-6688-4cdc-81af-2e9972ece183 -->

```js
function bump(o) { o.n++; }
function reassign(o) { o = { n: 99 }; }
const obj = { n: 1 };
bump(obj);
console.log(obj.n);
reassign(obj);
console.log(obj.n);
```

```text
2
2
```

The parameter `o` is a copy of the caller's reference. Mutating through it (`o.n++`) mutates the caller's box. Rebinding the parameter (`o = { n: 99 }`) only moves the local copy; the caller's box is untouched. Functions receive the pointer; what they do with property writes and rebinding follows from Step 1 alone.

**Done when** you can predict both printed values and explain the second with the word "rebinding".

## Seeing the alias
<!-- bite: 2300b526-70ee-41e0-a119-03d54ba644fa -->

![Two names pointing at one box so changing the box through the second name shows through the first, beside a spread copy that gets a new top box but shares nested boxes](images/js-references-aliasing.svg)

## Step 3: shallow copies share the insides
<!-- bite: 56b477eb-e5b4-4483-86d7-2d14f4fecfb3 -->

```js
let nested = { inner: { x: 1 } };
let copy = { ...nested };
copy.inner.x = 9;
console.log(nested.inner.x);

let top = { n: 1 };
let topCopy = { ...top };
topCopy.n = 5;
console.log(top.n, topCopy.n);
```

```text
9
1 5
```

Spread built a new top box with copied properties. The top-level number is now independent (`1` versus `5`), but `copy.inner` is the same reference as `nested.inner`, so the nested write landed in the shared inner box. `Object.assign({}, nested)` behaves identically: new top, shared insides. A deep copy needs a deep tool — [[languages/13-javascript/19-json-and-data-caveats|lesson 19]] measures `structuredClone` against the JSON shortcut.

**Done when** you can say, for any spread copy, which writes will be seen by the original and which will not.

## Worked example 1: key order and the missing property
<!-- bite: 6a35a331-3f78-4341-a225-d70b0beb3ca5 -->

```js
console.log(Object.keys({ b: 1, 2: "two", a: 3, 1: "one" }));
console.log({}.missing);
console.log("missing" in {});
console.log(Object.hasOwn({}, "missing"));
```

```text
[ '1', '2', 'b', 'a' ]
undefined
false
false
```

Object keys are strings (or symbols, [[languages/13-javascript/13-symbols-iterators-and-generators|lesson 13]]), and own string keys are ordered: integer-like keys first in ascending numeric order, then the rest in creation order. Measured above: keys `1` and `2` jump ahead of `b` and `a`. [[languages/13-javascript/19-json-and-data-caveats|Lesson 19]] turns this into a data caveat. A missing property reads `undefined`; `in` also sees inherited properties ([[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]), while `Object.hasOwn` asks about the box itself.

**Answer:** code that iterates keys in insertion order must keep integer-like keys out of its expectations, or use a `Map` ([[languages/13-javascript/18-maps-sets-and-weak-collections|lesson 18]]), which keeps true insertion order for every key kind.

## Worked example 2: freeze is shallow, seal is different
<!-- bite: 70c15bec-617d-45e4-b44f-a75253963eae -->

```js
const frozen = { x: 1, nested: { y: 2 } };
Object.freeze(frozen);
try { frozen.x = 9; } catch (e) { console.log(e.name); }
frozen.nested.y = 9;
console.log(frozen.x, frozen.nested.y);
console.log(Object.isFrozen(frozen), Object.isFrozen(frozen.nested));
```

```text
TypeError
1 9
true false
```

In strict module code, writing a frozen top property throws `TypeError`. The nested box was never frozen, so `y` becomes `9`. `Object.seal` is the middle setting: existing properties stay writable but none may be added or removed — measured in lesson writing: sealing allowed changing `x` to `2` and threw on adding `y`. Freeze the whole tree deliberately, object by object, or deep-freeze with your own walk; one call is never deep.

**Answer:** "immutable" must always be asked at which depth, and freeze answers only at the top.

## Worked example 3: the __proto__ key is not a key
<!-- bite: 6d41d694-c636-480c-81d9-a0bfb7a0ef8d -->

```js
const o = {};
o["__proto__"] = { polluted: true };
console.log(Object.keys(o));
console.log(o.polluted);
console.log(Object.getPrototypeOf(o) === Object.prototype);
```

```text
[]
true
false
```

Assigning through the key `"__proto__"` does not create a data property. It invokes the inherited setter that changes the object's prototype ([[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]), so `o` gains no own keys, reads `polluted` through its new prototype, and its prototype is no longer `Object.prototype`. The global `Object.prototype` itself is untouched here — `( {} ).polluted` stays `undefined` — but code that merges untrusted keys into objects ([[languages/13-javascript/19-json-and-data-caveats|lesson 19]]) can be steered this way, which is why `Object.create(null)` dictionaries and `Map` exist as the safe key boxes.

**Answer:** `__proto__` is a trapdoor in the key space. Treat any user-supplied key as data for a `Map` or a null-prototype object, not for a plain `{}`.

## Step 4: null-prototype boxes and JSON's blind spots
<!-- bite: 614a7eae-1607-418f-bee7-ca02bb6a68cb -->

```js
const dict = Object.create(null);
dict.x = 1;
console.log(dict.x, dict.toString);
console.log(JSON.stringify({ a: undefined, f: () => 1, b: 2 }));
```

```text
1 undefined
{"b":2}
```

A null-prototype object has no inherited `toString` or setters, so every key — including `"__proto__"` — is plain data. The price is losing all inherited behaviour, which is usually the point for dictionaries. The `JSON.stringify` line previews [[languages/13-javascript/19-json-and-data-caveats|lesson 19]]: `undefined` and function properties are dropped from objects entirely.

**Done when** you can choose between `{}`, `Object.create(null)` and `Map` for a key box, with the `__proto__` line as your reason.

## The JavaScript in this lesson
<!-- bite: ae083644-6064-42de-aa73-fd5b566f922d -->

1. **`{ ...obj }` spread**: This makes a shallow copy: new top box, copied properties, shared nested references.
2. **`Object.assign(target, source)`**: This does the same shallow copy into a target you supply. Both are shallow; neither is a clone of the tree.
3. **`Object.freeze(obj)`**: This forbids top-level writes, adds and removals, and throws on attempted writes in strict code. Nested objects remain mutable.
4. **`Object.hasOwn(obj, key)`**: This asks whether the box itself owns the key, ignoring anything inherited.
5. **`Object.create(null)`**: This makes a dictionary box with no prototype: no inherited methods, no `__proto__` setter trap.
6. **`Object.keys(obj)`**: This lists own string keys in the integer-first order measured in Worked example 1.

## Common pitfalls and traps
<!-- bite: 3a933eb3-be41-4904-a6ae-f76315b55db0 -->

1. **Assuming assignment copies contents.** It copies the reference. Mutations through any alias are visible through all of them — the classic shared-default-object bug.
2. **Calling a shallow copy a clone.** Spread and `Object.assign` share nested boxes. Mutating `copy.inner` mutates the original's inner box.
3. **Rebinding a parameter and expecting the caller to change.** `o = {...}` moves only the local copy. Property writes are the shared ones.
4. **Expecting freeze to be deep.** One call freezes one box. Nested boxes stay writable unless frozen too.
5. **Storing arbitrary keys in `{}`.** Integer-like keys reorder iteration, and `"__proto__"` changes the prototype instead of storing data. Use `Map` or a null-prototype box for untrusted keys.
6. **Reading a missing property as an error.** It is `undefined`, silently. That silence is useful and dangerous in equal measure; `Object.hasOwn` makes the distinction explicit.

## Check your understanding
<!-- bite: 15a3eb98-b865-453d-9462-4ce07f68f936 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c2b0bae7" -->
   `let b = a` where `a` is an object, then `b.n = 2`. What does `a.n` read?

   - [ ] 1, unchanged
   - [x] 2, because both names point at one box
   - [ ] An error
   - [ ] undefined

   <details><summary>Answer</summary>

   `2`. Assignment copied the reference, so the write through `b` landed in the shared box both names point at.

   </details>

2. <!-- q: mcq id="fd4491b7" -->
   A function receives an object and rebinds its parameter to a new object. What does the caller see?

   - [x] Nothing; the caller's variable still points at the original box
   - [ ] The new object
   - [ ] An error
   - [ ] A shallow copy

   <details><summary>Answer</summary>

   Nothing. The parameter is a copy of the reference; rebinding moves only the copy. Property writes, not rebinding, are visible to the caller.

   </details>

3. <!-- q: exact id="6cd5ae86" answer="9" -->
   Predict: `const o = { inner: { x: 1 } }; const c = { ...o }; c.inner.x = 9;` then read `o.inner.x`.

   <details><summary>Answer</summary>

   `9`. Spread copied the top box but shared the inner box, so the nested write is visible through the original.

   </details>

4. <!-- q: gap id="c78e3c00" answers="shallow" -->
   `Object.freeze` in this lesson is ___: nested objects stay mutable.

   <details><summary>Answer</summary>

   Shallow. One call freezes only the box it is given; Worked example 2 measured the nested `y` changing to `9`.

   </details>

5. <!-- q: mcq id="7ac0cb2d" -->
   What order does `Object.keys({ b: 1, 2: "two", a: 3, 1: "one" })` return?

   - [ ] b, 2, a, 1 as written
   - [x] 1, 2, b, a — integer-like keys first, ascending
   - [ ] Random order each run
   - [ ] Alphabetical: 1, 2, a, b

   <details><summary>Answer</summary>

   `1, 2, b, a`. Integer-like string keys sort numerically first; the remaining string keys keep creation order.

   </details>

6. <!-- q: open id="1ee1a898" -->
   Why is `o["__proto__"] = {...}` not storing a property named `__proto__`?

   <details><summary>Answer</summary>

   That key has an inherited setter on `Object.prototype` whose job is changing the object's prototype. The assignment runs the setter instead of creating an own property, so the box gains a new prototype and no own key.

   </details>

## Check your understanding: worked problems
<!-- bite: 94f4c87d-c5c3-4bd0-a586-9517e72cabcd -->

Work each one before you open the answer.

1. <!-- q: exact id="5910b470" answer="2" -->
   Predict: `let a = { n: 1 }; let b = a; b.n = 2;` then read `a.n`.

   <details><summary>Answer</summary>

   `2`, measured in Step 1. One box, two aliases.

   </details>

2. <!-- q: mcq id="7c9f30a8" -->
   Predict: passing `{ n: 1 }` to a function that does `o.n++`, then reading the caller's `n`.

   - [ ] 1
   - [x] 2
   - [ ] undefined

   <details><summary>Answer</summary>

   `2`. The parameter copy of the reference still points at the caller's box, so the property increment is shared.

   </details>

3. <!-- q: exact id="652090e7" answer="undefined" -->
   Predict: `console.log({}.missing)`.

   <details><summary>Answer</summary>

   `undefined`. Missing properties read as `undefined`; they do not throw.

   </details>

4. <!-- q: open id="ed30cc20" -->
   A shallow copy's top-level property is changed and the original does not change, yet a nested change does affect the original. Explain both halves in one breath.

   <details><summary>Answer</summary>

   The new top box owns its own copies of the property slots, so top-level writes are private. The nested value copied into the slot is the same reference, so writes inside that nested box are shared.

   </details>

## Practice — independent task
<!-- bite: fd1ff0e8-ce26-44f6-af39-70396815bfc4 -->

Write `07-alias.mjs` demonstrating all three: a mutation seen through an alias, a parameter rebind unseen by the caller, and a shallow copy whose nested change leaks. Predict each printed value before running.

**Done when** all three predictions match, and each demo is labelled with which mechanism — aliasing, rebinding, or sharing — produced the result.

## Tradeoffs, limits and extensions
<!-- bite: f3ddc97c-e789-4901-b3f3-406377836e8f -->

Reference sharing is what makes object graphs, prototypes and closures cheap: a whole structure is one pointer wherever it travels. The discipline it demands is knowing, at every assignment, whether you meant to share the box or copy it. Explicit shallow copies state intent at the top level; deep copies (`structuredClone`, [[languages/13-javascript/19-json-and-data-caveats|lesson 19]]) state it for the tree; freezing states it for writers. The bugs come from the unexamined middle: copying a reference while believing you copied the contents.

## Before moving on
<!-- bite: 8d8ebe39-8c05-42ea-953f-a5e5d05419da -->

**Done when** you can predict mutation visibility through aliases, parameters and shallow copies, explain freeze depth and integer key order, and say why `"__proto__"` must never be a plain-object key for untrusted data.

**Next:** [[languages/13-javascript/08-arrays-and-their-caveats|08 — Arrays and Their Caveats]]. Arrays are objects with integer keys and a length, and that double life produces holes, string sorting, and a mutating method zoo.

## Related
<!-- bite: 6d9804cf-e8c9-4104-804a-0cb6ea4364a5 -->

- [[languages/13-javascript/06-numbers-and-bigint|Previous: Numbers and BigInt]]
- [[languages/13-javascript/11-prototypes-and-inheritance|Prototypes and Inheritance]] — the `__proto__` setter and the chain behind `in`
- [[languages/13-javascript/19-json-and-data-caveats|JSON and Data Caveats]] — deep copying measured against the JSON shortcut

## About this lesson
<!-- bite: 9d0f90df-ea67-46cc-a9ef-7ebc5097190f -->

- **Level:** Beginner to Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: reference semantics, aliasing, shallow copies, freeze depth, key order, and the `__proto__` trap.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
