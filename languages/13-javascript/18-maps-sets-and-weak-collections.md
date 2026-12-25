---
id: d8f0cf1b-e750-46d6-8c41-4864d968c0df
---

# Maps, Sets and Weak Collections

**Map keeps any value as a distinct key in insertion order, Set keeps unique values, and WeakMap entries die with their object keys.**

## Before you start
<!-- bite: c5336af1-0bf9-49b4-9af7-66197559efa7 -->

You should be able to explain object key rules and the `__proto__` trap from [[languages/13-javascript/07-objects-and-references|07 — Objects and References]], and iteration from [[languages/13-javascript/13-symbols-iterators-and-generators|13 — Symbols, Iterators and Generators]]. This lesson is the deliberate replacement for object-as-map where objects were the wrong tool.

After this lesson you will be able to:

1. Choose between a plain object, a `Map` and a `Set` by key kind, ordering and size needs, with measured differences.
2. Use insertion order, deletion, and `NaN` keys correctly in each.
3. Say what `WeakMap`, `WeakSet` and `WeakRef` guarantee — and what they deliberately cannot tell you.

## What a Map is
<!-- bite: f7589c94-86a8-4028-a15b-0ea9b7c6b80a -->

Why reach for a `Map` when an object already stores key–value pairs? Because an object's keys are strings (or symbols), ordered integer-first, with a trapdoor key named `__proto__`, and no size. A `Map` accepts any value as a key — number `1`, string `"1"`, `true`, an object, `NaN` — compares keys by identity/value equality for primitives (with `NaN` matching itself as a key), keeps true insertion order, and knows its `size`. A `Set` is the same discipline for unique values alone. The weak variants trade enumerability for lifetime: entries vanish when their object keys become unreachable, and the collection cannot be listed at all.

## Think of it like this
<!-- bite: 0b1cdb03-3de5-4fa9-9ab9-dd2443fd93d0 -->

Think of a cloakroom with numbered tickets. In a `Map`, you can hand over anything at all — a bag, a hat, a bicycle — and get a proper ticket back; tickets are handed out in arrival order, and the room's ticket count is always known. In a plain object, every item must first be relabelled with a text name, two different items can end up under the same label, and one label (the "__proto__" hook) is wired to the room's wiring instead of a shelf. Weak tickets are the kind that evaporate when their owner leaves the building for good.

**Where the picture stops working.** Cloakroom tickets wait patiently forever. Weak entries are tied to garbage collection: when the key object becomes unreachable, the entry may vanish at a time the program cannot observe or schedule, and weak collections refuse to be listed precisely so no code can depend on that timing.

## Where we stopped
<!-- bite: 783c5c45-a741-46f2-b1e7-680e8432e04c -->

`js-lab` holds files through `17-tasks.mjs`. This lesson adds `18-collections.mjs`.

## Terms used in this lesson
<!-- bite: 9c682eb1-2856-43a9-9b7d-460a6f618482 -->

1. **Map**: This is a key–value collection accepting any value as a key, keeping insertion order, with `size`, `set`, `get`, `has` and `delete`.
2. **Set**: This is a collection of unique values, deduplicated on entry, keeping first-insertion order.
3. **WeakMap**: This is a Map whose keys must be objects (or registered symbols), holding values weakly: when a key becomes unreachable its entry can disappear, collected with the key.
4. **WeakSet**: This is the weak analogue of `Set` for object membership, with the same lifetime rule.
5. **WeakRef**: This is a weak reference to an object: `ref.deref()` returns the object while it lives, `undefined` once collected.
6. **Key equality**: This is how a collection decides two keys are the same: for `Map` and `Set`, primitive values compare by value with `NaN` equal to `NaN`, and objects by identity.

## Step 1: Map keys keep their kinds and their order
<!-- bite: 5ef78469-24fa-410b-8a82-09794fae6552 -->

```js
const m = new Map();
m.set("a", 1);
m.set(1, "one");
m.set(true, "yes");
console.log(m.get("a"), m.get(1), m.size, m.has("zz"), m.get("zz"));

const typed = new Map();
typed.set(1, "num");
typed.set("1", "str");
console.log(typed.size, typed.get(1), typed.get("1"));

console.log([...new Map([[2, "b"], [1, "a"]]).keys()]);
```

```text
1 one 3 false undefined
2 num str
[ 2, 1 ]
```

Number `1` and string `"1"` are two keys in a `Map` (size 2, each retrieving its own value), where the object version of the same writes collides into one string key — measured in writing: a plain object given keys `1` then `"1"` held only the second value under the single key `"1"`. Iteration order is insertion order exactly, including numeric keys staying where they were put. `get` of a missing key is `undefined`, the same honest absence as objects; `has` distinguishes stored `undefined` from missing.

**Done when** you can storage-test any key pair in both an object and a `Map` and predict each outcome.

## Step 2: Set deduplicates, keeping first order and NaN sane
<!-- bite: bb003d7e-3064-4b52-b631-47b80c43eb75 -->

```js
const s = new Set([1, 1, 2, "2"]);
console.log([...s], s.size);
console.log(new Set(["b", "a", "b"]).has("a"));
console.log(new Set([NaN]).has(NaN));
const md = new Map([[1, "a"], [2, "b"]]);
console.log(md.delete(1), md.size);
```

```text
[ 1, 2, '2' ] 3
true
true
true 1
```

The duplicate `1` collapses; the string `"2"` stays distinct from number `2`. `NaN` is a usable key and member, matching itself — the collection equality [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]] promised `Object.is`-style `NaN` handling for. `delete` returns whether anything was removed and shrinks `size`. Neither collection reports a size for plain objects; that gap is half of why `Map` exists.

**Done when** you can predict the spread of any small `Set` literal, duplicates included.

## Seeing the collections
<!-- bite: 36061fde-3eec-42d1-8320-a497c21fee25 -->

![A Map holding number 1 and string 1 as two keys in insertion order beside a Set that drops the duplicate 1 keeping first order, while WeakMap and WeakSet keys must be objects](images/js-maps-sets.svg)

## Step 3: the weak family holds by lifetime, not by listing
<!-- bite: eb351010-6d27-4b21-a9ab-3d5a6e6c2ddd -->

```js
const wm = new WeakMap();
const keyObj = { id: 1 };
wm.set(keyObj, "data");
console.log(wm.get(keyObj), wm.has(keyObj));
try { wm.set("str", "x"); } catch (e) { console.log(e.name); }

const ws = new WeakSet();
ws.add(keyObj);
console.log(ws.has(keyObj), ws.has({}));
try { ws.add(1); } catch (e) { console.log(e.name); }

const ref = new WeakRef({ x: 1 });
console.log(typeof ref.deref());
```

```text
data true
TypeError
true false
TypeError
object
```

Weak keys must be objects: string and number keys throw `TypeError` here, measured. There is no `size`, no iteration, no `keys()` — by design, since a listable weak collection would pin its keys alive and defeat the point. `WeakRef.deref()` returned the object (typeof `object`) while it was still referenced in this run; once the only strong references go, a later collection can make `deref()` return `undefined`, at a time no code can schedule. Typical jobs: per-object caches and metadata that must die with the object, without leaking entries for objects the program has forgotten.

**Done when** you can say why `WeakMap` has no `size`, and why that absence is the feature.

## Worked example 1: the object-as-map traps, beside their Map answers
<!-- bite: f895028c-a81a-4d4b-a47f-4fa47ad133bb -->

```js
const obj = {};
obj[1] = "num-ish";
obj["1"] = "str";
console.log(obj[1], Object.keys(obj));

const safe = new Map();
safe.set("__proto__", { x: 1 });
console.log(safe.get("__proto__").x, ({}).x);

const parsed = JSON.parse('{"__proto__": {"polluted": "yes"}}');
console.log(Object.hasOwn(parsed, "__proto__"));
```

```text
str [ '1' ]
1 undefined
undefined
true
```

Three object traps from [[languages/13-javascript/07-objects-and-references|lesson 07]] and [[languages/13-javascript/19-json-and-data-caveats|lesson 19]] in one file. The number-then-string writes collide (`"str"` wins, one key). In a `Map`, `"__proto__"` is an ordinary key holding `{x: 1}` and no other object's prototype changes. `JSON.parse` itself is safe — it creates an own `__proto__` property (`true`) — which becomes dangerous only when later code copies keys with assignment into a plain object ([[languages/13-javascript/19-json-and-data-caveats|lesson 19]] measures the merge version). The `Map` is the safe landing zone for arbitrary keys.

**Answer:** keys from outside your code belong in a `Map` (or null-prototype object), never assigned blindly into `{}`.

## Worked example 2: converting between object and Map
<!-- bite: f0641f2a-62e9-47e3-b2eb-741ccb6e1fa2 -->

```js
console.log(Object.fromEntries([["a", 1], ["b", 2]]));
console.log(Object.entries({ a: 1, [Symbol("s")]: 2 }));
console.log(new Map(Object.entries({ a: 1 })));
```

```text
{ a: 1, b: 2 }
[ [ 'a', 1 ] ]
Map(1) { 'a' => 1 }
```

`Object.fromEntries` builds a plain object from entry pairs — string keys only in the result, with the usual object rules waiting. `Object.entries` lists string-keyed pairs, dropping the symbol key ([[languages/13-javascript/13-symbols-iterators-and-generators|lesson 13]]'s invisibility, in collection form). `new Map(entries)` is the safe direction for arbitrary keys. Converting is a deliberate, visible step; neither direction is a silent identity.

**Answer:** convert at the border where the key kind changes, and know that symbols and non-string keys live only on the `Map` side.

## Worked example 3: choosing the box, by the questions that decide it
<!-- bite: e994ee2b-a65d-44e4-b123-d931faa72fb1 -->

Ask, in order: (1) Are keys always trusted strings, few and static? A plain object is honest and JSON-friendly. (2) Are keys arbitrary values, need true order, `size`, or frequent deletion? A `Map`. (3) Is it just membership of unique values? A `Set`. (4) Must entries die with their object keys? A `WeakMap` or `WeakSet`, accepting unlistability. (5) Is it borrowed keys from untrusted input? A `Map`, for the `__proto__` answer in Worked example 1.

**Answer:** the choice is made by key kind and lifetime first, syntax last — the measured traps above are the decision procedure.

## The JavaScript in this lesson
<!-- bite: c36c42de-c285-4f23-b106-c3b754e1478a -->

1. **`new Map([[k, v], ...])` and `map.set(k, v)`**: These build and extend a map with any key values; `set` returns the map for chaining.
2. **`map.get(k)`, `map.has(k)`, `map.delete(k)`, `map.size`**: These read, test, remove and count, with `delete` reporting whether anything was removed.
3. **`new Set(values)` and `set.add(v)` / `set.has(v)`**: These deduplicate on entry keeping first-insertion order; `NaN` matches itself as a member.
4. **Iteration**: `for...of` over a `Map` yields `[key, value]` pairs in insertion order; over a `Set`, the values in first-insertion order.
5. **`new WeakMap()` / `new WeakSet()`**: These require object keys, throw `TypeError` otherwise, and offer no listing or size — lifetime is the point.
6. **`new WeakRef(obj).deref()`**: This returns the object while strongly referenced elsewhere, `undefined` after collection; present and measured as an object-returning function on the recorded Node.

## Common pitfalls and traps
<!-- bite: d672fda7-e9a4-4031-b66e-325dbabbfec6 -->

1. **Storing arbitrary keys in a plain object.** Number/string collisions, integer-first reordering, and the `"__proto__"` setter trap (Worked example 1). Maps answer all three.
2. **Expecting `Map.get` of a missing key to throw.** It returns `undefined`, same silence as objects. Use `has` when stored-`undefined` must be told apart from absence.
3. **Checking object size by `Object.keys(obj).length` reflexively on a Map-shaped problem.** If you need size and order, you wanted a `Map` from the start.
4. **Passing primitives to WeakMap or WeakSet.** Both throw `TypeError` (Step 3). Weak keys are objects, necessarily.
5. **Trying to list or count a weak collection.** There is deliberately no such operation; code that needs enumeration needs a strong collection and its lifetime managed itself.
6. **Depending on when a weak entry vanishes.** Collection timing is not observable or schedulable. Weak structures are for "dies eventually with the key", never for "gone by this line".

## Check your understanding
<!-- bite: 22750a2d-6a13-4c49-8e70-b122b5566b70 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1d228ad9" -->
   A `Map` is given key number `1` then key string `"1"`. Its size is:

   - [ ] 1, the keys collide as in an object
   - [x] 2, keys keep their kinds
   - [ ] It throws on the mixed kinds
   - [ ] 3, with a third invented key

   <details><summary>Answer</summary>

   `2`, measured in Step 1. The collision is an object behaviour; `Map` compares keys by kind and value.

   </details>

2. <!-- q: exact id="31cd4f63" answer="3" -->
   Predict: `new Set([1, 1, 2, "2"]).size`.

   <details><summary>Answer</summary>

   `3`. The duplicate `1` collapses; `"2"` is a different member from `2`.

   </details>

3. <!-- q: mcq id="7454e02e" -->
   Why can a `WeakMap` not offer `size` or iteration?

   - [ ] The methods were never implemented
   - [x] Listing would keep keys alive, defeating the weak lifetime — entries must be free to vanish with their keys
   - [ ] Objects cannot be counted
   - [ ] Weak keys are always primitives

   <details><summary>Answer</summary>

   Enumerability would pin every key strongly reachable, so entries could never be collected with dead keys. Absence of listing is the design (Step 3).

   </details>

4. <!-- q: gap id="8f3d04bd" answers="objects|object" -->
   `WeakMap` and `WeakSet` accept only ___ as keys; primitives throw `TypeError`.

   <details><summary>Answer</summary>

   Objects. Measured in Step 3 with both a string `WeakMap` key and a number `WeakSet` member.

   </details>

5. <!-- q: mcq id="f9dca6d5" -->
   What does `map.get(missingKey)` return, and how do you distinguish a stored `undefined`?

   - [ ] It throws; use `has` for everything
   - [x] `undefined` either way; `has` tells them apart
   - [ ] `null` for missing, `undefined` for stored
   - [ ] The key itself

   <details><summary>Answer</summary>

   `undefined` in both cases. `has(key)` is the test that separates "stored undefined" from "absent" (Step 1's `false` for `has("zz")`).

   </details>

6. <!-- q: open id="d88d5a0f" -->
   Untrusted JSON keys will be stored and looked up by a worker. Choose the box and defend it in two sentences.

   <details><summary>Answer</summary>

   A `Map`. Its keys keep their kinds and order, any string — including `"__proto__"` — is inert data (Worked example 1), and `size`/`has`/`delete` behave without object traps.

   </details>

## Check your understanding: worked problems
<!-- bite: 46db40c6-af90-4686-aa33-b9f61f6590ba -->

Work each one before you open the answer.

1. <!-- q: exact id="01484515" answer="2, 1" accept="2,1" -->
   Predict the keys order: `[...new Map([[2, "b"], [1, "a"]]).keys()]` printed joined.

   <details><summary>Answer</summary>

   `2, 1` — true insertion order, unlike object integer-key reordering. Measured in Step 1.

   </details>

2. <!-- q: mcq id="373c1f92" -->
   Predict: `new Set([NaN]).has(NaN)`.

   - [ ] false, NaN equals nothing
   - [x] true; collection equality matches NaN to itself
   - [ ] It throws

   <details><summary>Answer</summary>

   `true`, measured in Step 2 — while `[NaN].indexOf(NaN)` was `-1` back in [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]].

   </details>

3. <!-- q: exact id="0a7dc7ae" answer="true" -->
   Predict: after `md.delete(1)` removes a present key from a two-entry map, the return value is what?

   <details><summary>Answer</summary>

   `true` (and size drops to 1) — measured in Step 2.

   </details>

4. <!-- q: open id="e24ec923" -->
   A cache must not leak entries for objects the program has dropped. Which collection, what is given up, and what is gained?

   <details><summary>Answer</summary>

   A `WeakMap` keyed by those objects: entries can be collected with their keys (no leak), at the cost of enumerability and `size` — you can look up by key but never list or count.

   </details>

## Practice — independent task
<!-- bite: 98643523-8a7e-4dee-b210-363246ecb440 -->

Write `18-keys.mjs`: store the keys `1`, `"1"`, `true`, `NaN` and an object in both a plain object (where applicable) and a `Map`, print sizes and retrievals, then add the same objects to a `WeakMap` and show a primitive key throwing (caught). Predict collisions first.

**Done when** the `Map` reports five distinct keys with correct retrievals, the object shows its collisions, and the `TypeError` is caught and printed by name.

## Tradeoffs, limits and extensions
<!-- bite: 5a409d94-b09e-4d42-8de5-3591fc1cf037 -->

Objects remain the right box for fixed, trusted, JSON-shaped records — that is most data in these courses. `Map` and `Set` buy key freedom, honest order and size, paying with a different syntax and no JSON round trip without conversion. The weak family buys lifetime coupling, paying with unobservability: entries vanish on the collector's schedule, so use weak structures for caches and metadata that must not outlive their keys, never for anything whose presence you must prove at a line of code.

## Before moving on
<!-- bite: 7aad136b-a613-4bab-8c9d-51c0fad444b8 -->

**Done when** you can predict Map/Set key behaviour including `NaN`, defend the box choice for untrusted keys, and state why weak collections cannot be listed.

**Next:** [[languages/13-javascript/19-json-and-data-caveats|19 — JSON and Data Caveats]]. Collections settled, the next lesson measures what survives the most common round trip in computing — and what quietly does not.

## Related
<!-- bite: 59d88149-71bc-4c20-aa20-41bd1cd9ae2f -->

- [[languages/13-javascript/17-promises-and-async-await|Previous: Promises and Async/Await]]
- [[languages/13-javascript/07-objects-and-references|Objects and References]] — the traps these collections replace
- [[languages/13-javascript/19-json-and-data-caveats|JSON and Data Caveats]] — converting at the border, measured

## About this lesson
<!-- bite: 3cee0c6f-08bf-4f16-af43-820a4fb54f30 -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: Map and Set key rules and order, the weak family and its lifetime bargain, and object-to-Map conversion at borders.
- Every output here was run on the authoring machine's recorded Node before printing. Weak-collection disappearance itself is collection-timing behaviour this lesson does not claim to schedule; what was measured is the key-type refusals and the live lookups. Run `node --version` where you work, record it, and run the same files against that record.
