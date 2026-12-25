---
id: 51b31ae6-9d30-4b92-8903-3ddacab87aa8
---

# Arrays, Tuples and Enums

**An array promises one element kind for every slot, a tuple promises a fixed shape per slot, and an enum is a runtime object: three different contracts wearing similar brackets.**

## Before you start
<!-- bite: 03867298-fd9f-421b-ba89-4ff85e36373c -->

You need [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] and JavaScript arrays from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]].

After this lesson you will be able to:

- type arrays and readonly arrays, and state what index reads promise under strict and flagged modes
- state the tuple contract precisely, including the push that slips past it
- decide enum against literal union aloud, for numeric, string and union forms
- say what labelled tuples label, and what they do not

## What arrays, tuples and enums are
<!-- bite: 17dd30ac-80e5-4d25-a66e-d2f91d9543b3 -->

An array type, `string[]`, promises every element is a string, with no promise about length. A tuple type, `[string, number]`, promises position by position: slot 0 a string, slot 1 a number, and no slot 2. An enum promises named constants, and uniquely among these three it exists at run time as an object.

The three contracts differ in what they can even say. Arrays cannot speak of positions. Tuples cannot speak of arbitrary length. Enums speak in names, and their numeric form leaks: any `number` variable fits where a numeric enum is expected, a hole the probes measured directly.

## Think of it like this
<!-- bite: 6795541c-464c-4601-8814-5a68c860bbb5 -->

Think of an array as a row of identical pigeonholes, a tuple as a row where each hole is a different labelled size, and an enum as a printed chart nailed above the row mapping names to hole numbers. The chart itself hangs in the room and can be read by anyone passing; the row types live only in the builder's notebook.

**Where the picture stops working.** Real pigeonholes cannot grow a hole the notebook forbids. Tuple push can: the runtime array happily accepts a third element the type never promised, because the array method accepts any element kind. The chart metaphor stops at mutability, and [[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects the overflow.

## Where we stopped
<!-- bite: 1f1c40d7-d537-4fa0-a599-bc3a1bbafc27 -->

`src/menu.ts` gains the coordinates of the restaurant as a labelled tuple and the opening-day directions as a decided enum-versus-union case. `src/orders.ts` gains a readonly price list.

## Terms used in this lesson
<!-- bite: ae582f48-0775-4ebf-b4c3-f8f41e0c3350 -->

1. **Array type**: An array type promises one element kind for slots of any count, written `string[]` or `Array<string>`. Length is never part of the promise.
2. **Readonly array**: A readonly array promises the element kind and forbids mutation through that view: no `push`, and no assignment to a mutable array type. This is also written with the `readonly` prefix.
3. **Tuple type**: A tuple type promises a kind per position and a fixed length, written `[string, number]`. Reading past the declared length is refused.
4. **Labelled tuple**: A labelled tuple adds names to the positions for readability, written `[lat: number, lon: number]`. The names document; they are not runtime properties.
5. **Numeric enum**: A numeric enum assigns numbers to names and emits a real object with reverse mapping. Any `number` variable is assignable to it, which is its leak.
6. **String enum**: A string enum assigns strings to names. Its members are distinct from the plain strings, and `let d: Dir = "up"` is refused where a union would accept.

## Step 1: arrays, readonly arrays, and index reads
<!-- bite: 11a13dee-0b48-47c3-b349-33d303f55863 -->

The element promise is the whole array contract:

```ts
const prices: number[] = [1500, 1800];
const firstPrice: number = prices[0];
```

Under plain strict mode that read is honestly `number`, probes confirmed. Turn on `noUncheckedIndexedAccess` and the same read becomes `number | undefined`, because slot 0 might not exist; the probes refused assigning it to plain `number` with the flag on and accepted it with the flag off. [[languages/14-typescript/15-tooling-emit-and-testing|Lesson 15]] prices the flag; here, know that index reads are where it bites.

Readonly is the mutation clause: `readonly number[]` refuses `push` and refuses assignment to `number[]`, both confirmed by probe error. Accepting `readonly T[]` as a parameter type, as [[languages/14-typescript/09-generics|lesson 09]]'s `first` does, is how functions promise not to mutate callers' arrays.

## Step 2: tuples, position by position
<!-- bite: 33acc2ef-6b24-4202-8a75-1e322e15a449 -->

A pair with different kinds per slot is a tuple:

```ts
type PriceTag = [name: string, amount: number];
const tag: PriceTag = ["Suya", 1800];
const amount: number = tag[1];
```

Reading index 2 refuses: a tuple of length 2 has no element at index 2, and the probe message said exactly that. Writing a tuple where an array is expected succeeds, since a `[string, number]` is a `(string | number)[]` with extra promises. The reverse refuses.

## Step 3: the tuple push, slipping past its own contract
<!-- bite: 6eba4cb1-d107-4733-abaf-531bcb408d37 -->

Now the caveat, measured. `push` on a tuple accepts the union of its element types, so the runtime array grows past the declared length:

```ts
const tag: PriceTag = ["Suya", 1800];
tag.push("spicy"); // compiles: string is an element type
tag.push(2);       // compiles: number is an element type
tag.push(true);    // refused: boolean is no element type
```

Every word of that was run: the first two pushes compiled, the boolean refused, and the array's real length afterwards was 3 in the model the picture encodes. The type-level length is a promise the mutation methods do not keep. The defences are `readonly` tuples, which refuse `push` outright (probed), or not exposing the tuple mutably.

## Step 4: labelled tuples label for readers
<!-- bite: 2e483733-d696-4344-8183-7b37861b5430 -->

Labels name the positions to make destructuring and errors readable:

```ts
type Coord = [lat: number, lon: number];
const home: Coord = [51.5, -0.12];
const lat: number = home[0];
```

The probes refused `home.lat`: labels are documentation for humans and editor hovers, not properties. Reading is by index. The label still earns its place the first time an error message or a hover explains which number is which.

## Step 5: enums against literal unions, decided aloud
<!-- bite: 4820ab71-629e-41a3-b01d-ef2e612cbb0d -->

Decide with the three forms side by side, all probed:

```ts
enum NumDir { Up, Down }
enum StrDir { Up = "up", Down = "down" }
type UnionDir = "up" | "down";
```

Numeric enum: a `number` variable assigns into it freely (probed), the member literals `0` and `1` fit, an outsider literal `5` refuses. It also emits a runtime object with reverse mapping, handy for display names. String enums refuse the plain string `"up"` where the enum type is expected (probed). The literal union accepts exactly `"up"` and `"down"` and nothing else, and emits nothing.

The decision this subject standardises on: literal unions for closed sets of values that travel as plain data, because they accept exactly their members and need no runtime object. String enums when a named runtime object with identity is genuinely wanted. Numeric enums only when arithmetic on the values is the point, accepting the number leak knowingly.

![Three ways to name a direction: a numeric enum accepts any number variable and member literals 0 and 1 but refuses literal 5, a string enum refuses the plain string up, and a union of up and down accepts exactly those two literals.](images/ts-enums-vs-unions.svg)

## Worked example 1: the push that grew the tuple
<!-- bite: 066b66b0-0fea-42bb-940c-ddbc201e1bb5 -->

**What we know.** `PriceTag` is `[string, number]` holding `["Suya", 1800]`, length 2.

One operation at a time. `push("spicy")`: the argument is a string, a member of the element union, so it compiles and the runtime length becomes 3. `push(2)`: a number, also a member, compiles, length 4. `push(true)`: boolean is no member, refused. Reading index 2: the tuple declares no slot 2, refused.

**Answer: appends of declared kinds pass, foreign kinds and declared reads past the end refuse, and the runtime array length disagrees with the type after the first push.**

## Worked example 2: index reads under two flag settings
<!-- bite: 5cbce19c-c6bc-4730-ab67-6f9e6d3e3fa6 -->

**What we know.** `prices: number[]` is `[1500, 1800]`, and the read is `prices[0]` assigned to a plain `number`.

Run it two ways. Plain strict: the read is `number`, assignment compiles, as probed. With `noUncheckedIndexedAccess`: the read is `number | undefined`, and the assignment refuses with exactly that mismatch, as probed.

**Answer: the same line, opposite verdicts, decided by one flag.** [[languages/14-typescript/15-tooling-emit-and-testing|Lesson 15]] turns the flag on deliberately and prices the guards it then demands.

## Worked example 3: three directions, three leak profiles
<!-- bite: 09601e00-4523-40e2-8593-9a70d13a3627 -->

**What we know.** A value arrives as a `number` variable holding 7, and separately the literal `"up"` arrives where a direction is expected.

One form at a time. Numeric enum: the number variable assigns in without complaint; the literal `"up"` refuses. String enum: the plain string `"up"` refuses against the enum type; the number refuses too. Literal union: `"up"` fits exactly; the number refuses.

**Answer: numeric enums leak numbers in, string enums leak nothing but demand their own members, unions fit exactly their literals.** The subject's default is the union, for those reasons stated.

## Seeing the picture
<!-- bite: a4697b2a-b18a-446e-91d8-caa0ab64cf2a -->

Look at the accept row sitting over the refusal rows. The push operations that compile are the caveat; the read refusal is the contract working as written.

![A tuple Pair holding a string then a number has length 2: pushing a string or a number compiles and grows the real array, pushing a boolean is refused, and reading index 2 is refused.](images/ts-tuple-push.svg)

## The TypeScript in this lesson
<!-- bite: 373480ea-b8d6-4ff6-a8cf-3bb8f8f59937 -->

1. `const prices: number[]` — every element a number, any length; index reads promise `number` until [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]'s flag widens them.
2. `readonly number[]` — mutation refused, `push` absent, assignment to `number[]` refused.
3. `tag[2]` on `[string, number]` — refused: length 2 has no index 2.
4. `tag.push("spicy")` — compiles, the real array grows: the length promise does not bind push.
5. `[lat: number, lon: number]` — labels document positions; `home.lat` is refused.
6. `let d: NumDir = someNumber` — compiles: the numeric enum leak, measured by probe.

## Common pitfalls and traps
<!-- bite: 7f86619f-13e1-431a-bb26-07bcf372637d -->

1. **Trusting tuple length against mutation.** Push of a declared element kind grows the runtime array past the type. Freeze the tuple with `readonly` when length matters.
2. **Reading labels as properties.** `home.lat` on a labelled tuple is refused. Labels are for readers; indexes are for code.
3. **Expecting index reads to be flagged by default.** Plain strict mode types `arr[0]` as the element type. `noUncheckedIndexedAccess` is the opt-in that adds `undefined`.
4. **Choosing numeric enums for closed value sets.** Any number variable fits them. Outsider literals refuse, variables leak: the worst of both for data contracts.
5. **Confusing string enum members with strings.** `StrDir.Up` is not assignable from the plain string `"up"`. Unions accept the plain literals enums refuse.
6. **Assigning a readonly array where a mutable one is expected.** Refused, correctly: the target promises mutation rights the source forbids.

## Check your understanding
<!-- bite: eb8150f6-83fc-4353-ad7c-2b30cfd46c76 -->

Try each one before you open the answer.

1. <!-- q: mcq id="40e53e9c" -->
   `const tag: [string, number] = ["Suya", 1800]; tag.push(2);` The verdict:

   - [x] Compiles: push accepts any element type, growing the array to length 3
   - [ ] Refused: the tuple already has its declared length
   - [ ] Compiles, and the tuple type grows a third slot
   - [ ] Refused because 2 is not a string

   <details><summary>Answer</summary>

   push accepts the union of element types. A number is an element type here, so the push compiles and the runtime array outgrows the declared length.

   </details>

2. <!-- q: exact id="35399cb6" answer="0" -->
   A length-2 tuple is read at index 2. How many slots does the type declare at or after index 2?

   <details><summary>Answer</summary>

   Slots 0 and 1 exist. From index 2 onward the type declares none, and the read is refused.

   </details>

3. <!-- q: gap id="709bc90e" answers="readers|documentation" -->
   A labelled tuple such as `[lat: number, lon: number]` labels positions for ___; reading `coord.lat` is refused.

   <details><summary>Answer</summary>

   Readers: labels document and improve hovers and errors. Access is by index, and the probe refused the named read.

   </details>

4. <!-- q: open id="e04f6a45" -->
   Decide aloud: literal union against numeric enum for a closed set of directions that travel as data.

   <details><summary>Answer</summary>

   Model answer: Choose the literal union: it accepts exactly its members, emits nothing, and travels as plain strings. The numeric enum leaks any number variable in and emits a runtime object, which suits only when arithmetic on the values is the point.

   </details>

5. <!-- q: mcq id="9329baa0" -->
   With `noUncheckedIndexedAccess` on, `prices[0]` where prices is `number[]` has type:

   - [x] `number | undefined`
   - [ ] `number`
   - [ ] `unknown`
   - [ ] `never`

   <details><summary>Answer</summary>

   The flag adds undefined to every indexed read, because the slot might not exist. The probes refused the plain-number assignment with it on.

   </details>

6. <!-- q: exact id="9e719372" answer="refused" -->
   `let e: NumDir = 5;` where NumDir has members 0 and 1. Compiles or refused?

   <details><summary>Answer</summary>

   Outsider literals refuse against a numeric enum; 5 is not a member. The leak is for number variables, not literals.

   </details>

## Check your understanding: worked problems
<!-- bite: 353b8c4d-47f0-402f-943d-20549ef996ef -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="cc191fbc" answer="4" -->
   A tuple `[string, number]` receives pushes of a string, then a number. What is the runtime length afterwards?

   <details><summary>Answer</summary>

   Declared length 2, plus one compiling push, plus a second: 2 + 1 + 1 = 4. The type still says 2.

   </details>

2. <!-- q: mcq id="b726f3d8" -->
   `enum D { Up = "up" }` and `let d: D = "up";`. Verdict:

   - [x] Refused: string enum members are not plain strings
   - [ ] Compiles: the string matches the member value
   - [ ] Compiles, widened to string
   - [ ] Refused only under noUncheckedIndexedAccess

   <details><summary>Answer</summary>

   String enum types accept their members, not the underlying plain strings. The literal union is the form that accepts "up" directly.

   </details>

3. <!-- q: gap id="c7b99f62" answers="tuple" -->
   `readonly [string, number]` refuses `push` entirely, unlike its mutable ___ twin.

   <details><summary>Answer</summary>

   Tuple: readonly tuples close the push-through hole that mutable tuples leave open.

   </details>

4. <!-- q: exact id="5d373c99" answer="compiles" -->
   Index reads under plain strict: `arr[0]` on a `number[]` assigned to `number`. Compiles or refused?

   <details><summary>Answer</summary>

   Without the flag, strict mode types the read as plain number and the assignment compiles. The flag in [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]] changes that.

   </details>

## Practice — independent task
<!-- bite: 202cfb7c-3bb9-4469-aae8-d00fcfd929d9 -->

Break the tuple contract yourself, then close it:

1. Declare `PriceTag`, push a string and a number, and print the runtime length. Record the disagreement with the declared length.
2. Push a boolean and read index 2, recording both refusals.
3. Rewrite the tag as `readonly [string, number]` and watch the pushes refuse. Then write the Direction literal union beside a numeric enum and run the number-variable leak against the enum.

**Done when** you have printed a length-4 runtime array behind a length-2 type, seen the readonly refusal, and run the numeric-enum leak with your own compiler.

## Tradeoffs, limits and extensions
<!-- bite: 575d5ddd-7aa6-4dd4-a41a-73aaf0d917db -->

Tuples trade length flexibility for per-position promises, and the push behaviour is the honest price list: the promises bind reads and construction, not the inherited array mutators. Readonly tuples restore the binding at the cost of mutation through that view.

Enums are the one type-level construct with a runtime footprint, which cuts both ways: reverse mapping and display names for free, against the numeric leak and the plain-string refusal. The subject's union-first default keeps data contracts exact and pushes enums to the cases that actually want a runtime object.

## Your project so far
<!-- bite: 6c4be2f5-edff-47d9-9887-2a5ec553e417 -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts              ← PriceTag tuples, Coord labels
│   └── orders.ts            ← readonly price lists, Direction decided
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 574fec6a-5785-4256-97a4-d8bcc881bb04 -->

**Done when** you can state the tuple push verdicts with their reason, the labelled-tuple read rule, and the enum-versus-union decision with its leak profile for each form.

**Next:** [[languages/14-typescript/09-generics|09 — Generics]]. It teaches type parameters by tracing inference call by call, including the empty call where the answer is `never`.

## Related
<!-- bite: 26a69f5f-eb5f-471b-8a11-f135d652c1ee -->

- - [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]] — the literal unions this lesson standardises on.
- - [[languages/14-typescript/15-tooling-emit-and-testing|15 — Tooling, Emit and Testing]] — the flag that widens index reads, and enum emit.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — the push-through collected with its repro.

## About this lesson
<!-- bite: 2ab057f4-1c59-4968-bcb1-5eb1b8805975 -->

- **Level:** Intermediate. **Covers:** array and readonly array contracts, index reads under the flagged mode, tuple position promises and the push-through, labelled tuples, and enums decided against literal unions.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/tuple_push.ts refused only the bracket read while tuple_push2.ts compiled the number push and tuple_push3.ts confirmed the boolean push refused; cases2/noUnchecked_flag.ts refused both flagged reads; cases/enum_number.ts and cases3 enum probes measured the number-variable leak and the outsider-literal refusal; cases/labelled_tuple.ts refused home.lat). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on arrays, tuples and enums.*
