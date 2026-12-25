---
id: ae092907-dc57-41da-a610-9c2f01bb6364
---

# Arrays and Their Caveats

**A JavaScript array is an object with integer keys, a following length, and holes where indexes have no elements.**

## Before you start
<!-- bite: 1d33aca7-633a-44da-8ceb-b24bfbaf3d23 -->

You should be able to predict aliasing and shallow copies from [[languages/13-javascript/07-objects-and-references|07 — Objects and References]], and string comparison from [[languages/13-javascript/05-strings|05 — Strings]]. Arrays being objects is the fact that connects them.

After this lesson you will be able to:

1. Explain holes: how `length` can be 3 while index 1 holds nothing, and which operations skip, denoise or preserve the hole.
2. Predict default `sort()` on numbers by its string conversion, and sort numerically or descend on purpose.
3. Classify every common array method as mutating or copying before you call it.

## What an array is
<!-- bite: 8d258d7f-0838-4e58-a618-f6448b8bbe1c -->

Why can an array have a length of 3, a missing middle element, and a sort that puts `80` before `9`? Because an array is not a packed row of slots as in a statically sized language. It is an object whose property keys are integer indexes, plus a special `length` property that follows the highest index ever touched. Nothing fills the gaps: an index with no property is a hole, distinct from an element holding `undefined`. And methods written for a general object world lean on text conversion, which is why the default sort compares string forms.

## Think of it like this
<!-- bite: 4dd2516c-202c-47aa-a249-6542c41067ca -->

Think of a row of coat hooks numbered from 0, with a counter above claiming "hooks used up to number 3". Hooks can be empty while numbered inside the count; the counter only remembers the highest number reached, not which hooks hold coats. Length is that counter. Reassigning the counter lower throws the top hooks away; raising it leaves empty hooks that were never filled.

**Where the picture stops working.** Coat hooks in a row are always present as hooks. A hole is a hook that was never installed: `1 in arr` is false, iteration skips it, and some tools (spread, `Array.from`) install a placeholder `undefined` hook while others (`slice`, `map`) preserve the gap. Knowing which tool does which is the lesson.

## Where we stopped
<!-- bite: dbddfb37-5a82-4019-ab7a-20f8bf074fa0 -->

`js-lab` holds files through `07-objects.mjs`. This lesson adds `08-arrays.mjs`.

## Terms used in this lesson
<!-- bite: 8b0b9658-29d0-49a6-b8ce-58fe127f76c2 -->

1. **Index**: This is an integer property key of an array, starting at `0`. Index keys are strings internally, ordered by the integer-key rule from [[languages/13-javascript/07-objects-and-references|lesson 07]].
2. **Length**: This is the array's `length` property: one more than the highest index ever assigned. It can be set directly, truncating or extending with holes.
3. **Hole**: This is an index inside the length range with no element. `1 in [1, , 3]` is false, although `[1, , 3][1]` reads `undefined`.
4. **Dense**: This describes an array with no holes: every index from `0` to `length - 1` holds an element, possibly `undefined`.
5. **Mutating method**: This is a method that changes the array it is called on — `push`, `sort`, `splice`, `reverse`, `fill` and kin. The copying family — `slice`, `concat`, `map`, `filter`, `toSorted` — returns new arrays.
6. **Comparator**: This is the function `sort` calls with two elements, expected to return a negative number, zero, or a positive number. Omitting it sorts by text conversion.

## Step 1: holes, and length as a dial
<!-- bite: 0d8b2dde-8f61-4355-bfa8-45583048a07d -->

```js
const sparse = [1, , 3];
console.log(sparse.length, 1 in sparse, sparse[1]);
console.log(sparse.map(x => x * 10));
console.log([1, , 3].join("-"));
const grown = [1];
grown.length = 3;
console.log(grown.length, 1 in grown);
```

```text
3 false undefined
[ 10, <1 empty item>, 30 ]
1--3
3 false
```

The middle index has no element: `in` says false while reading gives `undefined`, the same text a present `undefined` element gives. `map` skips the hole and preserves it in the result; `join` renders the hole as empty between the dashes. Setting `length` up creates holes; setting it down truncates, as measured in writing: `[1,2,3,4]` with `length = 2` becomes `[1, 2]`.

**Done when** you can distinguish a hole from a stored `undefined` with the `in` test.

## Step 2: densifying happens quietly in some tools
<!-- bite: f288bcd0-2fa9-4605-a41e-9bcfe83af82c -->

```js
console.log(1 in [1, , 3].slice());
console.log(1 in [...[1, , 3]]);
console.log(1 in Array.from([1, , 3]));
console.log([, ,].includes(undefined));
console.log([NaN].includes(NaN), [NaN].indexOf(NaN));
```

```text
false
true
true
true
true -1
```

`slice` preserves holes faithfully. Spread and `Array.from` go through the iterator, which yields `undefined` for a hole, so the copies are dense with present `undefined` elements. `includes` treats holes as `undefined` when searching. The last line is the equality split from [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]: `includes` uses a comparison under which `NaN` matches `NaN`, while `indexOf` uses strict equality and reports `-1` for `NaN` in the same array.

**Done when** you can say which of `slice`, spread and `Array.from` preserves a hole, and why `includes` finds `NaN`.

## Seeing holes and sorting
<!-- bite: ee4906bd-065b-47f5-8dbd-bcd18c30137b -->

![An array with a hole at index 1 has length 3 but no entry there, and the default sort turns numbers into strings so 10, 9, 80 and 1 come out sorted as 1, 10, 80, 9](images/js-array-holes-sort.svg)

## Step 3: sort converts to strings unless you say otherwise
<!-- bite: 4b4cc689-5d64-4c87-a665-2be0bf2f36f6 -->

```js
console.log([10, 9, 80, 1].sort());
console.log([10, 9, 80, 1].sort((a, b) => a - b));
console.log([1, 3, 2].sort((a, b) => b - a));
console.log(["banana", "apple"].sort());
```

```text
[ 1, 10, 80, 9 ]
[ 1, 9, 10, 80 ]
[ 3, 2, 1 ]
[ 'apple', 'banana' ]
```

The default comparator converts each element to text and compares lexicographically ([[languages/13-javascript/05-strings|lesson 05]]): `"1"`, `"10"`, `"80"`, `"9"`. The comparator form is a contract: return `a - b` for ascending numeric order, `b - a` for descending, and never a boolean — a comparator returning `true` or `false` coerces them to `1` and `0`, which cannot express "less" and produces order-dependent nonsense.

**Done when** you can predict the default sort of a fresh number list by writing out the text forms first.

## Worked example 1: delete leaves a hole, splice does not
<!-- bite: b2110c6a-9411-4c23-bde2-fe3ce5776d4c -->

```js
const a = [1, 2, 3];
delete a[1];
console.log(a.length, 1 in a, a.join("-"));
const b = [1, 2, 3];
const removed = b.splice(1, 1);
console.log(removed, b);
```

```text
3 false 1--3
[ 2 ] [ 1, 3 ]
```

`delete` removes the property and leaves a hole at the same length. `splice` actually removes the element, shifts the tail down, shrinks the length, and returns the removed elements as an array. Reaching for `delete` on an array almost always wants to be `splice` — or `filter` when a copy is acceptable.

**Answer:** `delete` is for object properties. On arrays it manufactures holes.

## Worked example 2: the mutating zoo, listed
<!-- bite: 922477bc-d5ae-48ba-824c-7ff142e34a61 -->

```js
const a = [3, 1, 2];
console.log(a.sort((x, y) => x - y) === a);
console.log(a.push(4));
console.log(a.pop(), a.shift());
console.log(a.toSorted((x, y) => y - x), a);
```

```text
true
4
4 1
[ 3, 2 ]
[ 2, 3 ]
```

The mutating family — the original array is changed, and (for `sort`, `reverse`, `fill`, `splice`) the same array is returned: `push` (returns the new length), `pop` and `shift` (return the removed element), `unshift`, `splice`, `sort`, `reverse`, `fill`, `copyWithin`. The copying family returns new arrays and leaves the original alone: `slice`, `concat`, `map`, `filter`, `flat`, `toSorted`, `toReversed`, `toSpliced` where available. `toSorted` was present and measured on the authoring machine's Node; it sorted a copy descending and left `a` at `[2, 3]`.

The trap shape: `const sorted = arr.sort(...)` does not sort a copy. `sorted` and `arr` are one array, and every other alias from [[languages/13-javascript/07-objects-and-references|lesson 07]] sees the new order too.

**Answer:** before calling any array method, say its family aloud — mutating or copying — because the original's fate depends on it.

## Worked example 3: length, flat and assignment growth
<!-- bite: 6108c637-e0a3-41bd-b007-bd3fb33ef71a -->

```js
const a = [1];
a[5] = 9;
console.log(a.length, 3 in a);
console.log([1, [2, [3]]].flat(2));
const filled = [, ,].fill(0);
console.log(filled);
```

```text
6 false
[ 1, 2, 3 ]
[ 0, 0 ]
```

Assigning at index 5 stretched length to 6 and left holes at 1 to 4. `flat(2)` unwraps two levels. `fill` overwrites every slot, holes included, which makes it a densifying write. Note `fill` mutates its array in place, per the zoo above.

**Answer:** length follows the highest touched index, however the touch happened — assignment, growth, or truncation.

## The JavaScript in this lesson
<!-- bite: aec6e9a8-462e-449b-95bb-f03110cd68be -->

1. **`arr[i]` and `i in arr`**: Bracket reads give `undefined` for holes and elements alike; the `in` operator is the hole test.
2. **`arr.length = n`**: This sets the counter: lower truncates elements away, higher extends with holes.
3. **`arr.sort(compareFn)`**: Without a comparator this sorts by text conversion; with one, the return sign decides order. It mutates and returns the same array.
4. **`arr.slice()` and spread copy**: `slice` preserves holes; spreading through the iterator densifies holes to present `undefined` elements. `Array.from` densifies the same way.
5. **`arr.includes(v)`**: This searches with a comparison that matches `NaN`, and treats holes as `undefined`. `indexOf` matches neither behaviour.
6. **`arr.flat(depth)`**: This unwraps nested arrays to the given depth, `1` by default when the argument is omitted — `flat()` unwraps one level.

## Common pitfalls and traps
<!-- bite: 40d54d00-f1a5-4997-b14d-5382ba59842e -->

1. **Sorting numbers by default.** The text conversion puts `80` before `9`. Always pass `(a, b) => a - b` (or `b - a`) for numbers.
2. **Believing `const s = arr.sort()` copies.** `sort` mutates and returns the same array. Use `[...arr].sort(...)` or the copying `toSorted` where you need the original preserved.
3. **Using `delete` on arrays.** It leaves a hole at the same length. `splice` removes and shifts.
4. **Assuming iteration visits every index.** `forEach` and `map` skip holes; `for...of` yields `undefined` for them via the iterator. A `length`-loop visits them all. Choose knowingly.
5. **Forgetting length is writable, not derived.** Assigning `arr.length` truncates real elements or invents holes. Nothing warns you.
6. **Returning booleans from a comparator.** `a > b` returns `true`/`false`, coerced to `1`/`0` — never negative — so "a before b" is inexpressible and order turns arbitrary. Subtract.

## Check your understanding
<!-- bite: 0f9f999e-0f95-4968-be55-995d234818ad -->

Try each one before you open the answer.

1. <!-- q: mcq id="7d7aeb2d" -->
   What is `[1, , 3].length`, and is `1 in [1, , 3]` true?

   - [ ] Length 2, and true
   - [x] Length 3, and false — index 1 is a hole
   - [ ] Length 3, and true, holding undefined
   - [ ] Length 2, and false

   <details><summary>Answer</summary>

   Length `3` with a hole at index 1. Reading the hole gives `undefined`, but the `in` test proves no element is stored there.

   </details>

2. <!-- q: exact id="6caa273e" answer="80" -->
   Predicting as text: in `[10, 9, 80, 1].sort()` with no comparator, which number lands third?

   <details><summary>Answer</summary>

   `"80"` as the third text (`"1"`, `"10"`, `"80"`, `"9"`), so the element `80` sits third.

   </details>

3. <!-- q: mcq id="6831f6f2" -->
   `const s = arr.sort((a, b) => a - b);` — what is `s === arr`?

   - [ ] false, sort reports the sorted copy
   - [x] true, sort mutates and returns the same array
   - [ ] undefined
   - [ ] It depends on the comparator

   <details><summary>Answer</summary>

   `true`, measured in Worked example 2. `sort` is in the mutating family; a copy needs spread, `slice` first, or `toSorted`.

   </details>

4. <!-- q: gap id="29a16bbf" answers="string|text" -->
   The default sort converts elements to ___ before comparing them.

   <details><summary>Answer</summary>

   String (text). That is why numbers sort lexicographically — `1, 10, 80, 9` — inside a numeric array.

   </details>

5. <!-- q: mcq id="d1974763" -->
   Which copy of `[1, , 3]` preserves the hole?

   - [ ] `[...arr]`
   - [ ] `Array.from(arr)`
   - [x] `arr.slice()`
   - [ ] `arr.map(x => x)`

   <details><summary>Answer</summary>

   `slice()` preserves holes. Spread and `Array.from` go through the iterator and densify; `map` also preserves a hole but adds a callback pass (its result kept the hole in Step 1's measured output too, since `map` skips holes — the cleanest deliberate choice is `slice`).

   </details>

6. <!-- q: open id="38bfe1a8" -->
   A comparator written as `(a, b) => a > b` mis-sorts some inputs. Why, mechanically?

   <details><summary>Answer</summary>

   Sort reads the sign: negative means a first, positive means b first, zero means keep relative order. A boolean coerces to `1` or `0`, never negative, so "a first" can never be requested and the result depends on the engine's comparison sequence.

   </details>

## Check your understanding: worked problems
<!-- bite: 8c8f0b23-cb95-4767-b0af-a9f0dfea6b54 -->

Work each one before you open the answer.

1. <!-- q: exact id="fbc4dd43" answer="6" -->
   Predict: `const a = [1]; a[5] = 9;` then read `a.length`.

   <details><summary>Answer</summary>

   `6`. Length is one past the highest assigned index; indexes 1 to 4 are holes.

   </details>

2. <!-- q: mcq id="0e56afb1" -->
   Predict: `[3, 1, 2].sort((a, b) => b - a)`.

   - [ ] [1, 2, 3]
   - [x] [3, 2, 1]
   - [ ] [2, 3, 1]

   <details><summary>Answer</summary>

   `[3, 2, 1]`. `b - a` inverts the sign, giving descending order.

   </details>

3. <!-- q: exact id="a2eafbc3" answer="true" -->
   Predict: `console.log([NaN].includes(NaN))`.

   <details><summary>Answer</summary>

   `true`. `includes` matches `NaN` where strict-equality `indexOf` reports `-1` for the same array.

   </details>

4. <!-- q: open id="63550205" -->
   `delete a[1]` on `[1, 2, 3]` leaves length 3 and `a.join("-")` as `1--3`. What operation removes the element for real, and what does it return?

   <details><summary>Answer</summary>

   `a.splice(1, 1)`: it removes the element, shifts the tail, shrinks length to 2, and returns the removed elements as `[2]`.

   </details>

## Practice — independent task
<!-- bite: c9139538-dd45-4b9c-99ba-ce7b354273bb -->

Write `08-triage.mjs`: given `[10, 9, 80, 1, 2]`, print the default-sort result, the ascending numeric result, and the descending numeric result on a copy that leaves the original untouched — predicting all three first.

**Done when** the original prints unchanged at the end, the three orders match your predictions, and the copying used is named in a comment.

## Tradeoffs, limits and extensions
<!-- bite: 292ae7d3-383e-40b5-b1aa-57e5243cd275 -->

Arrays-as-objects trade the guarantees of packed arrays for flexibility: any index can be assigned, length is a dial, and gaps are legal. Most real code wants dense arrays; the defence is to construct them densely (`push`, `map` over dense sources), avoid `delete` and sparse length games, and sort explicitly. Where a copying sort is available, prefer it when the original order still matters; where it is not, copy first with `slice` (hole-preserving) or spread (densifying) consciously.

## Before moving on
<!-- bite: e147ae95-f974-4c0b-a6f0-23e6409041bd -->

**Done when** you can spot a hole with `in`, predict a default sort by its text forms, and classify the method zoo as mutating or copying without looking.

**Next:** [[languages/13-javascript/09-functions-scope-and-closures|09 — Functions, Scope and Closures]]. Arrays stored values; functions store environments, and the var-loop trap waits there.

## Related
<!-- bite: a9accdb7-67a8-4067-aef1-3c2c114a7bc9 -->

- [[languages/13-javascript/07-objects-and-references|Previous: Objects and References]]
- [[languages/13-javascript/05-strings|Strings]] — the lexicographic comparison behind the default sort
- [[languages/13-javascript/13-symbols-iterators-and-generators|Symbols, Iterators and Generators]] — why spread densifies holes

## About this lesson
<!-- bite: 4d650a35-688c-4c6e-841c-a00322ecaaec -->

- **Level:** Beginner to Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: holes and length, densifying copies, string-default sort, and the mutating method family.
- Every output here was run on the authoring machine's recorded Node before printing (the copying sort `toSorted` was present there). Run `node --version` where you work, record it, and run the same files against that record.
