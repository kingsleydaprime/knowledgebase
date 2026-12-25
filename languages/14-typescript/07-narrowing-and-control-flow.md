---
id: 7464318b-e356-4d8a-8249-03986790a6ec
---

# Narrowing and Control Flow

**Narrowing is the checker following your guards: inside a branch that tested a value, the type shrinks to what the test proved, and outside it, nothing changed.**

## Before you start
<!-- bite: 6842c3fa-673e-486f-9c3f-64a6d583bd40 -->

You need unions and strict null checks from [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]] and JavaScript checks from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]].

After this lesson you will be able to:

- narrow with typeof, truthiness, equality, `in`, `instanceof` and `Array.isArray`, stating the surviving type each time
- use discriminated unions so the tag picks the shape
- name the narrowing guards that lie: typeof null, optional properties under `in`, untrusted assertions
- use a type predicate guard, and say what proof it asks of you

## What narrowing is
<!-- bite: 31a23014-f37c-450c-bc40-0f8e78cfc179 -->

A union value is a promise that several shapes are possible. Narrowing is proof, collected from a test you ran, that fewer are possible here. The checker tracks the proof through the branch: test `typeof value === "string"` and inside the true branch the type is `string`; after the branch, the original union is restored, because the proof was local.

Every guard you use narrows by the same principle: the checker believes tests about kinds and tags, and it goes quiet about tests it cannot interpret. Knowing which tests it understands, and which it merely repeats back, is the whole skill of this lesson.

## Think of it like this
<!-- bite: ae7e28c6-85bf-4e12-9568-54083248c470 -->

Think of a union value as a parcel that may hold books or clothes, with the contents unknown at the packing desk. Squeezing the parcel and hearing a thud narrows the possibilities for the person holding it, in that moment, at that desk. Put the parcel back on the shelf and the next person starts from the original uncertainty. The proof travels with the branch, not with the parcel.

**Where the picture stops working.** A listener cannot be fooled by a parcel packed to thud. The checker can be fooled whenever a guard tests the wrong thing, such as `typeof` on `null`, or on data somebody already mislabelled with an assertion. The branch looks proven while the runtime disagrees, and [[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects those cases.

## Where we stopped
<!-- bite: e92e5b9a-9f1d-41f5-a243-1389b1797e0e -->

`src/orders.ts` declares the dine-in and takeaway shapes. Today it gains the guard that reads the tag and prices each shape differently, plus the boundary guard that turns `unknown` into a usable dish or a refusal.

## Terms used in this lesson
<!-- bite: d1605e5c-8c39-4c3a-9593-ec00064ab3f2 -->

1. **Narrowing**: Narrowing is the checker's local shrinking of a union inside a branch where a test has ruled members out. Outside the branch the wide type returns.
2. **Type guard**: A type guard is a test the checker understands as proof: a `typeof` comparison, an equality with a literal, an `in` check, `instanceof`, truthiness, or a function with a type predicate.
3. **Discriminated union**: A discriminated union is a union of shapes sharing one literal tag property, so a tag test selects exactly one member. This is also called a tagged union.
4. **Type predicate**: A type predicate is a return annotation such as `value is string` on a guard function, telling the checker the function proves the narrowed type, on your word.
5. **Aliasing**: Aliasing is narrowing a value into a fresh const so the proof survives closures and later assignments. The checker trusts the alias where it could not trust the original.
6. **Exhaustiveness**: Exhaustiveness is handling every member, proven by assigning the leftover to `never` in the final branch. [[languages/14-typescript/06-unions-literals-and-null|Lesson 06]] introduced the probe.

## Step 1: typeof and truthiness, the kind guards
<!-- bite: 002d1d1b-9422-40ce-9504-9b40de9d0a39 -->

The workhorse guards test the JavaScript kind:

```ts
function describe(value: string | number | null): string {
  if (typeof value === "string") return value.length + " chars";
  if (typeof value === "number") return "num " + value;
  return "empty";
}
```

Trace the narrowing one test at a time. Entry: string, number or null. After the first test fails, string is ruled out in the remainder. After the second fails, number is ruled out too, leaving null for the final return. The probes asserted the surviving type after a typeof object test was `null` plus the object shape, because `typeof null` is `"object"`, which Step 5 prices.

## Step 2: the tag guard on discriminated unions
<!-- bite: c197e97d-e1c6-4bb3-8c25-7ce5dc5635a2 -->

Give every shape the same literal property and test it:

```ts
type Order =
  | { kind: "dine-in"; table: number }
  | { kind: "takeaway" };

function charge(order: Order): number {
  if (order.kind === "dine-in") return order.table * 100;
  return 0;
}
```

Inside the true branch the checker knows the order is the dine-in member, so `.table` reads legally. The probes asserted exactly that surviving type. No cast, no optional chaining apology: the tag did the work, which is why discriminated unions are worth designing for.

## Step 3: `in`, `Array.isArray` and `instanceof`
<!-- bite: 8e75db8c-f8f6-4872-a970-13aff0845c95 -->

Three more guards the checker understands. The `in` operator narrows to members declaring the tested property. `Array.isArray` narrows `unknown` to an array type whose elements are `unknown` until narrowed further. `instanceof` narrows to the tested class, as when a value that may be a `Cat` or a `Dog` is tested against `Cat`.

```ts
declare const received: unknown;
if (Array.isArray(received)) {
  const first: unknown = received[0];
}
```

Note the element type: `unknown`, not anything narrower. Array.isArray proves arrayness only. The probes confirmed the element stays `unknown` and must earn its own guard.

## Step 4: type predicates, proof on your word
<!-- bite: a2f6b87f-360d-4cfe-a9f6-d09ef4ae3690 -->

A guard function can promise its own narrowing with a type predicate:

```ts
function isString(value: unknown): value is string {
  return typeof value === "string";
}
if (isString(received)) {
  const text: string = received;
}
```

The checker trusts the predicate completely: inside the branch, `received` is `string` because your function said so. Write the predicate carelessly and you have manufactured a lie the checker will defend everywhere. The probes asserted the narrowed type after `isString`.

## Step 5: the guards that lie
<!-- bite: 0a41ce0a-a5d9-483a-a46a-df6be771c1a3 -->

Three lies to know by name. First, `typeof null === "object"` from [[languages/13-javascript/02-values-types-and-typeof|the JavaScript course]]: a `typeof x === "object"` branch still contains `null`, and the probes asserted the surviving type was null plus the object shape until a `!== null` test is added.

Second, `in` on an optional property: with shapes `{ val?: number }` and `{ val: number }`, testing `"val" in x` narrows the read to `number | undefined`, because the first shape may carry the key with an undefined value or the check may pass while the value stays possibly undefined. The probes asserted `number | undefined` survived, and asserted that plain `number` did not.

Third, any assertion upstream: a value cast to a shape arrives pre-narrowed by fiat, and every guard after it proves things about the label, not the value. [[languages/14-typescript/13-the-caveats-collected|Lesson 13]] re-runs all three.

## Step 6: aliasing, so the proof survives
<!-- bite: feadb741-5022-4c3c-b966-07cad03e8ae4 -->

Narrowing a mutable variable inside a closure is refused by design, because the variable may change before the closure runs. Bind the narrowed value to a fresh `const` and the proof travels:

```ts
const dish = maybeDish;
if (dish !== undefined) {
  setTimeout(() => console.log(dish.length), 0);
}
```

The alias `dish` is checked at the guard and fixed thereafter. When a narrowing refusal mentions a closure or a later assignment, aliasing is almost always the honest fix.

## Worked example 1: the three-branch trace
<!-- bite: 22e325d0-be68-4b38-b103-4d703bf0953e -->

**What we know.** `value: string | number | null` enters `describe` from Step 1.

One test at a time. Entry type has 3 members. After `typeof value === "string"` fails, the remainder has 2 members, number and null. After `typeof value === "number"` fails, the remainder has 1 member, null. The probes asserted the typeof-object remainder as null plus the object member.

**Answer: 3, then 2, then 1.** The count shrinking by exactly one per failed test is the picture beside this lesson.

## Worked example 2: the optionally present property
<!-- bite: 1e2b0b60-9ffb-4ff9-8152-60ed35d776da -->

**What we know.** `A` is `{ kind: "a"; val?: number }` and `B` is `{ kind: "b"; val: number }`. The test is `"val" in x`.

Trace the surviving members. Both shapes declare `val`, so the `in` test does not discriminate between them. Reading `x.val` afterwards yields `number | undefined`, because shape A may hold the key with no usable number. The probes asserted `number | undefined` and refused the plain `number` assertion.

**Answer: the guard proves presence of the key, not presence of a number. Test the value itself when the number is what you need.**

## Worked example 3: narrowing an unknown boundary
<!-- bite: 59dd15a2-c034-4190-9e9b-cd702d03fd0e -->

**What we know.** `received: unknown` from a network body, in Step 3's shape.

One guard at a time. `Array.isArray(received)` narrows to an array with `unknown` elements. Indexing gives `unknown` again. A `typeof first === "string"` guard then narrows that element to `string`, and only there may `.length` be read.

**Answer: each guard earns exactly one fact: arrayness, then element kind. Skipping a step is what assertions pretend to do.**

## Seeing the picture
<!-- bite: db9a6054-4576-4c21-9dd5-69b0ff1dc4ef -->

Look at the count shrinking down the else edges. The never box at the end is the exhaustiveness proof from [[languages/14-typescript/06-unions-literals-and-null|lesson 06]].

![Narrowing a value of type string or number or null: the typeof string test keeps string, the typeof number test keeps number, and where both failed only null remains, provable by assigning it to never.](images/ts-narrowing-flow.svg)

## The TypeScript in this lesson
<!-- bite: aff5a0dc-ef24-4453-93dc-05c50da2af36 -->

1. `if (typeof value === "string")` — inside, `value` is `string`; outside, string is ruled out.
2. `if (order.kind === "dine-in")` — the tag test selects one union member, so `.table` reads legally inside.
3. `Array.isArray(received)` — narrows `unknown` to an array of `unknown` elements, nothing more.
4. `function isString(value: unknown): value is string` — a predicate: narrowing on your function's word.
5. `typeof x === "object"` still contains `null` — the guard that lies until paired with a null test.
6. `"val" in x` with an optional `val` — narrows the read to `number | undefined`, not `number`.

## Common pitfalls and traps
<!-- bite: 644f8ee5-2a7b-49d6-8231-e541de8df000 -->

1. **Testing typeof object and handling objects.** Null passes that test in JavaScript and in the checker. Pair it with a null comparison, as the probes showed.
2. **Trusting `in` to prove an optional value is present.** It proves the key avenue, not a usable value. Narrow the property read itself.
3. **Writing a type predicate your body does not prove.** The checker believes predicates absolutely. A careless one manufactures lies everywhere downstream.
4. **Forgetting narrowing is branch-local.** Code after the `if` sees the wide type again. Restructure with early returns so the proof covers the code that needs it.
5. **Narrowing a let that a closure captures happily.** The checker refuses for sound reasons. Alias to a const and narrow the alias.
6. **Using truthiness guards on values where `0` or `""` are legal.** Truthiness narrows away falsy members, which may include the honest values. Test the kind you mean.

## Check your understanding
<!-- bite: 0b5e2bba-9286-4414-84ed-227b2101e3c7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ee88d481" -->
   `typeof value === "object"` on `string | null | { x: number }`: what survives in the true branch?

   - [x] `null` and `{ x: number }`, because typeof null is object
   - [ ] Only `{ x: number }`
   - [ ] Only null
   - [ ] The whole union, unchanged

   <details><summary>Answer</summary>

   typeof null is "object" in JavaScript, and the checker follows that. The true branch keeps null alongside real objects until a null test removes it.

   </details>

2. <!-- q: exact id="19e541bd" answer="1" -->
   A value starts with 3 union members. Two kind tests fail in sequence. How many members remain?

   <details><summary>Answer</summary>

   3 minus the string test minus the number test leaves 1, the null member. One operation per line, three to two to one.

   </details>

3. <!-- q: gap id="775c9c61" answers="discriminated" -->
   Testing the shared literal tag property narrows a ___ union to one member.

   <details><summary>Answer</summary>

   Discriminated: the tag test selects the matching shape, so its special properties become readable.

   </details>

4. <!-- q: open id="6609864e" -->
   Why does `"val" in x` not prove `x.val` is a number when one shape declares it optional?

   <details><summary>Answer</summary>

   Model answer: The in test proves the key exists. The optional shape may carry the key while the value is still possibly undefined, so the surviving read type is number | undefined, as the probes asserted.

   </details>

5. <!-- q: mcq id="431dee6f" -->
   `Array.isArray(received)` on an `unknown`: inside the branch, an element read is typed:

   - [x] `unknown`, needing its own guard
   - [ ] `string`
   - [ ] `any`, ready to use freely
   - [ ] `never`

   <details><summary>Answer</summary>

   Array.isArray proves arrayness only. Elements stay unknown until a further guard narrows each one.

   </details>

6. <!-- q: exact id="b3f81630" answer="0" -->
   A predicate `value is string` is trusted by the checker. How many body checks does it re-run?

   <details><summary>Answer</summary>

   None: the predicate is your word, believed absolutely. That is why a careless predicate is dangerous.

   </details>

## Check your understanding: worked problems
<!-- bite: c78a67a3-ca73-46b1-82ed-590626c2bf5a -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="8cb7b94c" answer="1" -->
   Entry union has members string, number, null. After the string test fails and the number test fails, how many members remain?

   <details><summary>Answer</summary>

   3 members, minus string, minus number, leaves null alone: 1 member.

   </details>

2. <!-- q: mcq id="987df16c" -->
   Given `x: { val?: number } | { val: number }` and `"val" in x` passed, `x.val` has type:

   - [x] `number | undefined`
   - [ ] `number`
   - [ ] `undefined`
   - [ ] `unknown`

   <details><summary>Answer</summary>

   Presence of the key was proven, not presence of a number. The optional member keeps undefined in the surviving type.

   </details>

3. <!-- q: gap id="dcf7b12a" answers="class" -->
   `instanceof` narrows a union of classes to the tested ___ inside its branch.

   <details><summary>Answer</summary>

   Class: instanceof proves the value is that class (or a subclass), and the checker narrows to it.

   </details>

4. <!-- q: exact id="ccb49971" answer="2" -->
   A typeof object branch on `null | { x: number }` keeps how many members before any null test?

   <details><summary>Answer</summary>

   Null passes typeof object, and the object shape passes too. Two members survive until null is tested out.

   </details>

## Practice — independent task
<!-- bite: 8f67ec2f-a477-4f05-8f81-b6ddf6a3ce57 -->

Trace before you compile, in `src/orders.ts`:

1. Write `describe` from Step 1, predicting the surviving type at each return, then compile and break one branch deliberately to see the error name the surviving type.
2. Write the dine-in guard, then try reading `.table` outside the branch and record the refusal.
3. Write the lying guards: typeof object without a null test, and `in` on the optional-val union. Record the surviving types each error message names.

**Done when** your predicted surviving types match the checker's at every branch, including the two lying guards, and the tag guard makes `.table` legal exactly where predicted.

## Tradeoffs, limits and extensions
<!-- bite: aef074d1-4b50-4fe4-85ce-9d46189fc3d6 -->

Narrowing trades branch-local discipline for local certainty: early returns and tag tests cost structure, and they buy reads that need no casts or apologies. The discipline is cheaper the earlier the union is designed, because a tag property added at type-writing time saves a guard at every use.

The lying guards are the price of honesty about mechanisms: `typeof` follows JavaScript's historic wart, and `in` proves keys, not values. Both are predictable once named, and [[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects them so they are met as known behaviour, not surprises.

## Your project so far
<!-- bite: dacd6f17-367a-44ac-a4e9-bee6b68d493b -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts
│   └── orders.ts            ← describe guards, tag narrowing, lying guards reproduced
└── dist/
    └── orders.js
```

## Before moving on
<!-- bite: 9d2b0cb2-a0ba-4847-b9a1-3b6f27d7e491 -->

**Done when** you can state the surviving type after each guard in this lesson, including the typeof-object and optional-`in` cases, and write a predicate guard knowing it is believed absolutely.

**Next:** [[languages/14-typescript/08-arrays-tuples-and-enums|08 — Arrays, Tuples and Enums]]. It prices the collection shapes, the tuple push-through every checker should warn you about, and decides enums against literal unions aloud.

## Related
<!-- bite: f1bd30f4-49cd-4384-82d4-69d54a086a4c -->

- - [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] — the runtime typeof wart the object guard inherits.
- - [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]] — unions before guards, and the never probe this lesson spends.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — every lying guard re-run as a repro.

## About this lesson
<!-- bite: 5215ff0d-7f03-4daa-ad09-33ead8512051 -->

- **Level:** Intermediate. **Covers:** typeof, tag, in, Array.isArray, instanceof and truthiness narrowing, type predicates, aliasing, and the three guards that lie.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases2/typeof_object_narrow.ts and typeof_object_narrow2.ts, cases2/in_optional_type.ts asserted number | undefined survived while in_optional_type2.ts refused plain number, cases2/in_narrow_kind.ts, array_isarray_type.ts, guard_function.ts and truthiness_narrow.ts compiled as claimed). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on narrowing, discriminated unions and type guards.*
