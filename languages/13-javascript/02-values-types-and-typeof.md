---
id: 21915122-0551-43f4-b61b-f09ef146898f
---

# Values, Types and typeof

**JavaScript values come in eight kinds — number, string, boolean, bigint, symbol, null, undefined, object — and typeof names the kind.**

## Before you start
<!-- bite: 6bb4a203-7f1b-428c-b5ee-3749c5d2c7b7 -->

You should be able to run a `.mjs` file in `js-lab` from [[languages/13-javascript/01-installing-and-setting-up-javascript|01 — Installing and Setting Up JavaScript]] and record `node --version`. No earlier language knowledge is assumed.

After this lesson you will be able to:

1. Name all eight kinds of value and give one literal of each.
2. Predict `typeof` for any value, including the three that surprise: `null`, arrays and functions.
3. Say which values are falsy, and why an empty array is truthy.

## What a value and its type are
<!-- bite: df713d6d-bd55-4aba-9a95-12c0427dd8a9 -->

When a program adds two things, how does it know whether to add numbers or join words? In loosely typed JavaScript the answer travels with the value itself. Each value carries its kind, called its type, and operators read that kind when they run. There are exactly eight kinds, and `typeof` is the operator that names the kind of its operand — except for functions, which get their own answer, and `null`, whose answer is a decades-old mistake that stayed.

## Think of it like this
<!-- bite: 3a5fbb87-33a3-4170-923a-4b3a1fc3b1db -->

Think of luggage tags at a bus park. Every bag carries a tag saying its kind: food lugage, clothes, tools. The loaders only have to read the tag to know how to handle the bag. Wrong tags exist in real life too, and one famous tag in JavaScript, on `null`, says "object" on a bag that is nothing of the sort.

**Where the picture stops working.** A tag is glued on before travel. A JavaScript value keeps its kind for life — you never retag a number into a string — but operators can convert a copy of the value into another kind while they work. That conversion is [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]], and it is where the tags start mattering.

## Where we stopped
<!-- bite: 5e6989cf-b055-4cdb-91ab-ff6e807cb7ec -->

`js-lab` holds `VERSION.txt`, `hello.mjs` and `preview.mjs`. This lesson adds `02-types.mjs`. Every file so far in that folder is runnable with `node <file>.mjs` from inside the folder.

## Terms used in this lesson
<!-- bite: 75952bd3-8962-4647-a49d-9746f35016a4 -->

1. **Value**: This is any piece of data in a program, such as `42`, `"hello"` or a list. A value cannot change its kind; a variable can be pointed at a new value.
2. **Type**: This is the kind of a value. The eight kinds are number, string, boolean, bigint, symbol, null, undefined and object. Functions are objects with a callable kind of their own.
3. **typeof**: This is the operator that returns the kind of its operand as text, such as `"number"` or `"object"`. It never converts its operand.
4. **Literal**: This is a value written directly in the code, such as `42`, `"hi"`, `true`, `null`, `10n`, or `[]`. The brackets and braces are literals too.
5. **Falsy**: This is a value that counts as false when a condition tests it. There are exactly eight falsy values, listed below. Everything else is truthy.
6. **Wrapper object**: This is an object made to wrap a primitive, such as `new String("x")`. It is an object, not the primitive it wraps, and the difference bites in [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]].

## Step 1: the typeof row, measured
<!-- bite: 68c8e5aa-3430-4c6f-928b-ca88f02d59dd -->

Save this as `02-types.mjs` and run it:

```js
const values = [42, "hello", true, null, undefined, 10n, Symbol("s"), [], {}, function () {}];
for (const v of values) {
  console.log(typeof v);
}
console.log(typeof null);
console.log(typeof (0 / 0));
```

```text
number
string
boolean
object
undefined
bigint
symbol
object
object
function
object
number
```

Read the row slowly. `null` answers `object`. An array and a plain object both answer `object`. A function answers `function`, its own word. And `0 / 0` is a number whose value is `NaN`, "not a number", still typed number.

**Done when** the output matches line for line and you can point at the three answers that are not the kind you might have guessed.

## Step 2: null, undefined, and missing
<!-- bite: 41ba8fc8-b8d0-4c58-98f4-dffad8b49e72 -->

`null` is a deliberate empty: a value you set when there is nothing there yet. `undefined` is the absence of a value where one was expected: a variable never assigned, a property that is not there, a function that returns nothing. They are different kinds, and loose equality is the only comparison that treats them as a pair ([[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]). Reading a missing property gives `undefined`, never an error:

```js
const bag = {};
console.log(bag.missing);
console.log(typeof bag.missing);
```

```text
undefined
undefined
```

**Done when** you can say, for a missing property and for a variable set to `null`, which of the two values each one is.

## Seeing the types
<!-- bite: 055c376d-ec06-4651-9e49-accd955e57bd -->

![A typeof row measured in lesson 02 where null and arrays and plain objects all answer object while functions answer function, and the eight falsy values stand beside it](images/js-values-types.svg)

## Step 3: truthiness, the eight falsy values
<!-- bite: 19e43460-fbaf-4590-a473-e63419a550cf -->

A condition does not ask "is this `true`?"; it asks "is this falsy?" Exactly eight values are falsy: `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined` and `NaN`. Everything else is truthy, including values that look empty:

```js
console.log(Boolean("0"), Boolean("false"), Boolean([]), Boolean({}), Boolean(" "));
console.log(Boolean(new Boolean(false)));
```

```text
true true true true true
true
```

The strings `"0"` and `"false"` are non-empty text, so they are truthy. An empty array or object is a real object, so it is truthy. Even `new Boolean(false)` is truthy, because it is an object wrapping a boolean, and objects are always truthy. This is why `if (list)` never tests whether a list is empty.

```js
const falsy = [false, 0, -0, 0n, "", null, undefined, NaN];
console.log(falsy.length, falsy.every(v => !v));
```

```text
8 true
```

**Done when** you can list the eight falsy values from memory and explain why `[]` is not one of them.

## Worked example 1: typeof does not convert
<!-- bite: 050bf191-495f-42d3-8018-46f6f145da17 -->

**What we know.** `typeof` reads the kind tag and returns text; it never changes the value.

```js
console.log(typeof "42");
console.log(typeof 42);
console.log(typeof true);
console.log(typeof 42n);
```

```text
string
number
boolean
bigint
```

The text `"42"` and the number `42` keep their own kinds side by side. Conversion, when it happens, is done by other operators, in [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]].

**Answer:** predict the kind first, then run, three times until the row is boring.

## Worked example 2: wrapper objects are not primitives
<!-- bite: 3d2b0cbf-7fe6-48e8-b167-b18fba8f8453 -->

```js
const wrapped = new String("x");
console.log(typeof wrapped);
console.log(wrapped == "x");
console.log(wrapped === "x");
```

```text
object
true
false
```

Loose equality unwraps and compares the text, so it says `true`. Strict equality refuses, because an object is never strictly equal to a string. The lesson: never wrap primitives in `new String`, `new Number` or `new Boolean`. You gain an object nobody asked for and lose strict equality with the value you meant.

**Answer:** `typeof` exposes the wrap immediately, which is why it is the first check when a comparison surprises you.

## The JavaScript in this lesson
<!-- bite: 79e02ed5-dfe6-4e97-ba0c-e38f2705b14c -->

1. **`typeof v`**: This returns the kind of `v` as text. It is the only operator that names kinds, and it is how every later lesson checks a value's shape.
2. **`10n`**: This literal with the `n` suffix is a bigint, an integer of any size. [[languages/13-javascript/06-numbers-and-bigint|Lesson 06]] teaches it properly.
3. **`Symbol("s")`**: This makes a unique symbol value each call. [[languages/13-javascript/13-symbols-iterators-and-generators|Lesson 13]] uses symbols as unguessable property keys.
4. **`Boolean(v)`**: This converts a value by the truthiness rule: falsy stays false, everything else becomes `true`.
5. **`0 / 0`**: This produces `NaN`, a number value that is "not a number", created by `0` divided by `0`. [[languages/13-javascript/06-numbers-and-bigint|Lesson 06]] gives it a full section.

## Common pitfalls and traps
<!-- bite: 1e1f3a3d-e255-408a-a63c-72e841229a7d -->

1. **Trusting `typeof null`.** It says `object`. Test for `null` with `v === null`, never with `typeof`.
2. **Testing emptiness with truthiness.** `[]` and `{}` and `"0"` and `"false"` are all truthy. Test `arr.length === 0`, `str === ""` and `Object.keys(obj).length === 0` instead.
3. **Wrapping primitives.** `new Boolean(false)` is truthy and `new String("x")` is no string. Use the primitives.
4. **Expecting arrays to have their own typeof.** They answer `object`; `Array.isArray(v)` is the array test.
5. **Forgetting `undefined` is a kind, not an error.** A missing property reads as `undefined`. That is a value to handle, in [[languages/13-javascript/07-objects-and-references|lesson 07]] and [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]].

## Check your understanding
<!-- bite: 15b437c3-bc76-425b-848a-9d0efa690937 -->

Try each one before you open the answer.

1. <!-- q: mcq id="157350ee" -->
   How many kinds of value does JavaScript have?

   - [ ] Five
   - [ ] Six
   - [x] Eight
   - [ ] Ten

   <details><summary>Answer</summary>

   Eight: number, string, boolean, bigint, symbol, null, undefined and object. Functions answer `typeof` with their own word, as callable objects.

   </details>

2. <!-- q: mcq id="5b622445" -->
   What does `Boolean([])` give?

   - [ ] false, because the array is empty
   - [x] true, because every object is truthy
   - [ ] undefined
   - [ ] It throws

   <details><summary>Answer</summary>

   `true`. Emptiness is not falsiness in JavaScript; only the eight listed values are falsy.

   </details>

3. <!-- q: exact id="c494be04" answer="object" -->
   What does `typeof null` print?

   <details><summary>Answer</summary>

   `object`, the historic mislabel measured in Step 1.

   </details>

4. <!-- q: gap id="8f6be08c" answers="eight|8" -->
   There are exactly ___ falsy values in JavaScript.

   <details><summary>Answer</summary>

   Eight: `false`, `0`, `-0`, `0n`, `""`, `null`, `undefined` and `NaN`.

   </details>

5. <!-- q: mcq id="55c18fa3" -->
   Why is `new Boolean(false)` truthy?

   - [ ] Because `false` converts to `true` inside wrappers
   - [x] Because it is an object, and every object is truthy
   - [ ] Because `Boolean` objects ignore their argument
   - [ ] Because `typeof` hides wrapper objects

   <details><summary>Answer</summary>

   It is an object. The wrapped `false` inside does not make the object falsy, which is why wrappers are never used.

   </details>

6. <!-- q: open id="476b6d87" -->
   A value reads as `undefined` when a property is missing. Is that an error, and how should a condition treat it?

   <details><summary>Answer</summary>

   Not an error; `undefined` is a value, one of the eight falsy ones. A condition treats it as false, and code can test for it directly with `=== undefined` when the distinction matters.

   </details>

## Check your understanding: worked problems
<!-- bite: 875a92b3-f1c1-4ddb-bbac-91153cc8d1ff -->

Work each one before you open the answer.

1. <!-- q: exact id="1049a1d0" answer="string" -->
   Predict: `console.log(typeof "42")`.

   <details><summary>Answer</summary>

   `string`. The quotes make it text, and `typeof` only reads the tag.

   </details>

2. <!-- q: mcq id="aa48ff78" -->
   Predict: `console.log(Boolean("false"))`.

   - [ ] false
   - [x] true
   - [ ] undefined

   <details><summary>Answer</summary>

   `true`. The string is non-empty; its content is never read as a boolean.

   </details>

3. <!-- q: exact id="5189cf90" answer="function" -->
   Predict: `console.log(typeof (() => 1))`.

   <details><summary>Answer</summary>

   `function`. Arrow functions are functions; [[languages/13-javascript/09-functions-scope-and-closures|lesson 09]] makes them first-class citizens here.

   </details>

4. <!-- q: open id="50bbe69d" -->
   A check `if (settings)` is meant to skip an empty settings object `{}`. Why does it fail, and what is the correct test?

   <details><summary>Answer</summary>

   `{}` is truthy, so the branch runs. Test emptiness with `Object.keys(settings).length === 0` instead; truthiness only tests the eight falsy values.

   </details>

## Practice — independent task
<!-- bite: 0974edd4-a6aa-4171-b218-5dd9fbee4d35 -->

Write `02-check.mjs` with a list holding one literal of each of the eight kinds, and print the `typeof` of each plus `Boolean(...)` of each.

**Done when** the output names all eight kinds in order, shows `null` as `object`, and marks exactly the falsy entries in your list as `false`.

## Tradeoffs, limits and extensions
<!-- bite: c881ca1d-319a-4275-a1f2-8c043beffdca -->

`typeof` is a blunt instrument: it merges arrays with plain objects and mislabels `null`. Those are wart and consequence, recorded here because the language kept them for compatibility. The precise tools are `Array.isArray`, `v === null`, and, for objects in general, the checks [[languages/13-javascript/07-objects-and-references|lesson 07]] and [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]] develop. `Object.prototype.toString` gives a finer tag in old code; this course prefers the explicit tests.

## Before moving on
<!-- bite: 8ffe6599-e9d3-4e9a-b00b-bef2052467c5 -->

**Done when** you can name the eight kinds, predict `typeof` for `null`, `[]` and a function, and list the eight falsy values with the reason `[]` is truthy.

**Next:** [[languages/13-javascript/03-variables-hoisting-and-the-tdz|03 — Variables, Hoisting and the TDZ]]. Values need names, and naming in JavaScript has a trapdoor: the declaration is lifted, the value is not.

## Related
<!-- bite: 7ef07d2e-a7e9-4352-9fbf-6ab478774a99 -->

- [[languages/13-javascript/01-installing-and-setting-up-javascript|Previous: Installing and Setting Up JavaScript]]
- [[languages/13-javascript/04-operators-coercion-and-equality|Next but one: Operators, Coercion and Equality]] — what operators do when kinds meet

## About this lesson
<!-- bite: c1612218-42e3-453e-a87c-f47f6942602e -->

- **Level:** Beginner. Part of [[languages/13-javascript/index|JavaScript]]: the eight kinds of value, `typeof` including its wart, and truthiness.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
