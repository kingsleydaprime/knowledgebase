---
id: c51f1cf8-c321-4c9b-ad02-ca7a530884fd
---

# Operators, Coercion and Equality

**Coercion converts values so operators can work: loose equality == converts before comparing, while strict equality === never does.**

## Before you start
<!-- bite: ffa2e47c-3f81-4695-adcb-ad79c5bf9736 -->

You should be able to list the eight kinds and the eight falsy values from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]], and predict dead-zone behaviour from [[languages/13-javascript/03-variables-hoisting-and-the-tdz|03 — Variables, Hoisting and the TDZ]].

After this lesson you will be able to:

1. Trace any `==` comparison step by step: which conversions run, in what order, and what is finally compared.
2. Use the truthiness table to predict every condition without running it.
3. Explain why `"" == 0` and `0 == "0"` are both true while `"" == "0"` is false, and why that breaks equality chains.
4. Choose `===`, and say the one job `==` is still kept for: the `null` and `undefined` pair.

## What coercion is
<!-- bite: 7caca4dc-8fc0-42e1-a339-690eb8005e75 -->

What happens when an operator meets values of different kinds, such as a word and a number joined by `+`, or a word compared with a number by `==`?

The operator does not refuse. It converts: it copies one or both values into the kind it needs, following fixed rules, then continues. That conversion is coercion. Strict equality `===` is the exception that proves the lesson — it refuses to convert at all, and simply answers false when the kinds differ. Loose equality `==` converts, and its conversion rules, applied pair by pair, explain every surprising result in this lesson, including why equality stops behaving like something you can chain.

## Think of it like this
<!-- bite: f4611987-6f60-4669-8085-2a06edb4c8b9 -->

Think of a market trader who accepts both naira and dollars at her stall. When you offer dollars she quietly converts them at her own rate and carries on selling; she never argues about the currency of your note. Loose equality is that trader: it converts first and compares second.

**Where the picture stops working.** A trader uses one honest rate. `==` uses a different rule for every pair of kinds: booleans become numbers, strings become numbers, objects become strings, and `null` converts for nobody except `undefined`. The rates contradict each other — that is the broken chain below — so converting first is not the same as comparing fairly.

## Where we stopped
<!-- bite: 67023dca-4e7f-44d3-b69c-9121c0c45cca -->

`js-lab` holds files through `03-hoisting.mjs`. This lesson adds `04-equality.mjs`, the measured equality table, and `04-coercion.mjs`, the `+` operator traces.

## Terms used in this lesson
<!-- bite: 706ee15e-d663-4157-9c84-f1e074406413 -->

1. **Coercion**: This is the conversion of a value to another kind by an operator, following fixed rules. The original value is unchanged; the operator works on a converted copy.
2. **Loose equality (==)**: This is the comparison that converts operands toward a common kind before comparing. It answers true for many cross-kind pairs, traced below.
3. **Strict equality (===)**: This is the comparison that never converts. Different kinds answer false at once; numbers compare by value, objects by identity.
4. **Truthiness table**: This is the list of what every kind of value counts as in a condition: the eight falsy values are false, and everything else is true.
5. **ToNumber, ToString, ToBoolean**: These are the three conversion routines operators use. `Number(v)`, `String(v)` and `Boolean(v)` run them explicitly, and the lesson measures their results.
6. **Identity**: This is being the very same object, not merely an equal-looking one. Two separately made objects are never identical, however alike their contents.

## The truthiness table
<!-- bite: 8d8b6f6c-d5c0-4075-8157-cee9889f9ed8 -->

Conditions test truthiness, not equality with `true`. The whole table, by kind:

| Kind | Falsy case | Truthy cases |
| --- | --- | --- |
| boolean | `false` | `true` |
| number | `0`, `-0`, `NaN` | every other number, including `Infinity` |
| string | `""` (empty) | every non-empty string, including `"0"` and `"false"` |
| bigint | `0n` | every other bigint |
| null | `null` itself | — |
| undefined | `undefined` itself | — |
| object | — none — | every object, including `[]`, `{}` and wrappers |

Eight falsy values in total, counted in [[languages/13-javascript/02-values-types-and-typeof|lesson 02]]. The consequences to memorise: an empty array is truthy, the text `"false"` is truthy, and `new Boolean(false)` is truthy. Emptiness is tested with length, never with truthiness.

## Step 1: what == does, pair by pair
<!-- bite: 2a443bc7-1b1b-41e3-a006-fe2f870db381 -->

Run `04-equality.mjs`:

```js
const cases = [
  ['"" == 0', "" == 0],
  ['"" == false', "" == false],
  ['"0" == false', "0" == false],
  ["null == undefined", null == undefined],
  ["null == 0", null == 0],
  ["null == false", null == false],
  ['true == "true"', true == "true"],
  ['"5" == 5', "5" == 5],
];
for (const [label, result] of cases) console.log(label, "=>", result);
```

## Step 1: what == does, pair by pair: what it prints
<!-- bite: 7ae7acba-4a8a-4146-b6d5-754486d7a8e3 -->

These are the comparisons themselves, written out, so the file you run is the file that was measured:

```text
"" == 0 => true
"" == false => true
"0" == false => true
null == undefined => true
null == 0 => false
null == false => false
true == "true" => false
"5" == 5 => true
```

Direct versions of the same lines give the same answers; the loop is only a compact way to print the table. In your own code, write the comparisons themselves, never `eval` them.

**Done when** you can trace `"0" == false` aloud: boolean `false` becomes number `0`, string `"0"` becomes number `0`, `0` equals `0`.

## Step 2: the conversion order inside ==
<!-- bite: 0fda363e-335a-41b1-bbf2-fa0eb287c788 -->

Loose equality follows a short ladder. Learn it as operations in order:

1. **Same kind**: compare directly. Numbers by value (with `NaN` unequal to everything, including itself), strings by text, objects by identity.
2. **null and undefined**: equal only to each other. `null == undefined` is true; `null` equals nothing else, not `0`, not `false`, not `""`.
3. **A boolean meets anything**: the boolean converts to a number first (`true` to `1`, `false` to `0`), then the comparison restarts.
4. **A number meets a string**: the string converts to a number (`"5"` to `5`, `""` to `0`, `"12px"` to `NaN`), then numbers compare.
5. **An object meets a primitive**: the object converts to a primitive — usually its text form, so `[1, 2]` becomes `"1,2"` and `{}` becomes `"[object Object]"` — then the comparison restarts.

Worked example: `true == "1"`. Step 3 converts `true` to `1`. Step 4 converts `"1"` to `1`. `1` equals `1`, so true. But `true == "true"`: step 3 gives `1`, step 4 converts `"true"` to `NaN`, and `1` never equals `NaN`. The word "true" is not the number `1`, which is why that comparison is false.

## Step 2: the conversion order inside ==: the runs
<!-- bite: afd011a0-e7cd-46bf-aac8-dad0ee34ceae -->

```js
console.log("true == 1", true == "1");
console.log("true == text-true", true == "true");
console.log("[1,2] == text", [1, 2] == "1,2");
console.log("{} == its text", {} == "[object Object]");
```

```text
true == 1 true
true == text-true false
[1,2] == text true
{} == its text true
```

**Done when** you can run the five-step ladder on `[] == false` without hesitating: `false` to `0` (step 3), `[]` to `""` (step 5), `""` to `0` (step 4), equal.

## Seeing the broken chain
<!-- bite: a9ef8894-85c6-4661-ab23-f395ff06b877 -->

![Equality cases measured in lesson 04 where loose equality converts types so the empty string and text 0 both equal 0 and false, while strict equality never converts and NaN equals nothing](images/js-coercion-equality.svg)

## Worked example 1: the chain that breaks
<!-- bite: 8bfbed4e-db4e-487c-912f-318a600613b6 -->

**What we know.** `"" == 0` and `0 == "0"` were both measured true in Step 1's ladder.

**What we want.** Whether `"" == "0"` follows.

1. `"" == 0`: kinds differ (string, number), so step 4 converts `""` to `0`. Equal.
2. `0 == "0"`: step 4 converts `"0"` to `0`. Equal.
3. `"" == "0"`: same kind, string against string, so step 1 compares the texts directly — no conversion. The texts differ.

```js
console.log("" == 0);
console.log(0 == "0");
console.log("" == "0");
```

```text
true
true
false
```

**Answer:** both `==` conversions land on `0`, but the two strings compared directly are simply different texts. Equality that converts is not transitive, so never chain `==` reasoning across a middle value of a third kind. `===` has no such hole.

## Worked example 2: strict equality and the two special numbers
<!-- bite: fe6129a0-3a19-42d6-a9b5-516256bfb38a -->

```js
console.log("5" === 5);
console.log(NaN === NaN);
console.log(0 === -0);
console.log(Object.is(NaN, NaN));
console.log(Object.is(0, -0));
const o = {};
console.log(o === o);
console.log({} === {});
```

```text
false
false
true
true
false
true
false
```

`===` converts nothing: different kinds are false at once, objects compare by identity so two fresh `{}` literals differ, and a variable equals itself. Two number quirks remain: `NaN` is the only value unequal to itself (`Object.is` fixes exactly this), and `0` and `-0` are strictly equal even though `Object.is` tells them apart ([[languages/13-javascript/06-numbers-and-bigint|lesson 06]] shows `1 / 0` against `1 / -0` revealing the sign).

**Answer:** write `===` everywhere, and use `Object.is` or `Number.isNaN` when `NaN` itself is what you are hunting.

## Worked example 3: the + operator converts toward text or number by its operands
<!-- bite: 1de92e08-4743-4933-aa37-0c5a7591c1e7 -->

`+` has two jobs: add numbers, or join text. If either operand is a string, it joins as text; otherwise it converts both to numbers and adds. The conversions run left to right, one operation at a time:

```js
console.log(1 + 2);
console.log("1" + 2);
console.log(1 + "2");
console.log(1 + 2 + "3");
console.log("1" + 2 + 3);
```

```text
3
12
12
33
123
```

Trace the last two, one operation per line. `1 + 2 + "3"`: first `1 + 2` gives `3`, then `3 + "3"` joins to `"33"`. `"1" + 2 + 3`: first `"1" + 2` joins to `"12"`, then `"12" + 3` joins to `"123"`. The position of the first string decides when the rest become text.

```js
console.log([1, 2] + [3]);
console.log([] + []);
console.log([] + {});
```

```text
1,23
(empty line)
[object Object]
```

Arrays convert to their joined text under `+`, so `[1,2] + [3]` joins `"1,2"` and `"3"` into `"1,23"`. There is no array addition; there is only text joining in disguise.

## Worked example 3: the + operator: the rule
<!-- bite: 31de0a99-78f1-4e4b-a08b-167fa0910a4d -->

**Answer:** `+` converts by kind, left to right. When text is meant, convert explicitly with `String(...)`; when numbers are meant, convert with `Number(...)` and check for `NaN`.

## Step 3: Number, String and Boolean measured
<!-- bite: 47c4c58b-3890-411f-b5e4-8ecf0fd619a1 -->

```js
console.log(Number(""), Number("  "), Number("12a"), Number(null), Number(undefined), Number(true));
console.log(String([1, 2]), String({}), String(null));
```

```text
0 0 NaN 0 NaN 1
1,2 [object Object] null
```

The conversions worth memorising: empty and whitespace-only strings become `0`; any text that is not a clean number becomes `NaN`; `null` becomes `0` but `undefined` becomes `NaN` — an asymmetry that feeds lesson 04's ladder; arrays become comma-joined text; plain objects become `"[object Object]"` unless they define their own conversion.

**Done when** you can predict `Number("")`, `Number(undefined)` and `String([1,2])` before running.

## The JavaScript in this lesson
<!-- bite: dcf51d2a-4de3-49a4-bb9b-ca64630d9ccb -->

1. **`==` and `===`**: Loose converts by the five-step ladder; strict converts nothing. Default to `===`. The one retained loose use is `v == null`, true exactly for `null` and `undefined` together.
2. **`Number(v)`**: This runs the string-to-number conversion: clean numeric text converts, empty text is `0`, anything else is `NaN`.
3. **`String(v)`**: This runs the text conversion: arrays join with commas, plain objects give `"[object Object]"`.
4. **`+` with a string on either side**: This joins as text, evaluated left to right, so `"1" + 2 + 3` and `1 + 2 + "3"` differ.
5. **`Object.is(a, b)`**: This is strict equality with the two number quirks swapped: `NaN` equals `NaN`, and `0` differs from `-0`.

## Common pitfalls and traps
<!-- bite: 513134d5-d501-4225-b2c3-8f069335a44c -->

1. **Chaining loose equality through a middle kind.** `"" == 0 == "0"` reasoning fails: each pairwise conversion is real, the conclusion is not. Compare with `===` and convert explicitly.
2. **Expecting `null == 0` or `null == false`.** `null` converts for nobody. It equals only `undefined`, which is also its one useful loose test.
3. **Expecting `"true"` to equal `true`.** The boolean becomes `1`, the text becomes `NaN`. False, measured above.
4. **Adding arrays or objects with `+`.** You get joined text (`"1,23"`), or `"[object Object]..."`, never summed contents.
5. **Testing `NaN` with `===`.** It is false by definition, even against itself. Use `Number.isNaN(v)`.
6. **Using truthiness as emptiness.** `[]`, `"0"`, `"false"` and wrapper objects are all truthy. Length and explicit comparisons test emptiness.

## Check your understanding
<!-- bite: f48e8f9a-2354-458b-967b-ea328571e429 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c01c94cb" -->
   What does `"0" == false` give, and by what conversions?

   - [x] true: false becomes 0, then "0" becomes 0
   - [ ] false: different kinds never compare equal loosely
   - [ ] true: both become the text "false"
   - [ ] undefined

   <details><summary>Answer</summary>

   `true`, by ladder steps 3 then 4: the boolean converts to `0`, the string converts to `0`, and the numbers match.

   </details>

2. <!-- q: mcq id="4f9bb27e" -->
   Which pairs are loosely equal to `null`?

   - [ ] `0`, `false` and `""`
   - [x] Only `undefined` (and `null` itself)
   - [ ] `NaN`
   - [ ] Every falsy value

   <details><summary>Answer</summary>

   `null == undefined` is the sole cross-kind true. `null` converts for nobody else, which is what makes `v == null` a precise test for "either is absent".

   </details>

3. <!-- q: exact id="3ec87af9" answer="false" -->
   Predict: `console.log("" == "0")`.

   <details><summary>Answer</summary>

   `false`. Same kind, so the texts compare directly with no conversion — the broken chain's third link.

   </details>

4. <!-- q: gap id="f0c29b6b" answers="NaN" -->
   `Number("12px")` gives ___ because the text is not a clean number.

   <details><summary>Answer</summary>

   `NaN`. `Number` is all-or-nothing on text; [[languages/13-javascript/06-numbers-and-bigint|lesson 06]]'s `parseInt` is the tool that reads a leading number and ignores the rest.

   </details>

5. <!-- q: mcq id="fdf1e819" -->
   What does `1 + 2 + "3"` print?

   - [ ] "123"
   - [x] 33 (as text)
   - [ ] 6
   - [ ] NaN

   <details><summary>Answer</summary>

   `"33"`. Left to right: `1 + 2` is `3`, then number `3` meets string `"3"` and joins.

   </details>

6. <!-- q: open id="888769ad" -->
   When, if ever, will you write `==` in new code, and what is the test?

   <details><summary>Answer</summary>

   For the `null`/`undefined` pair only: `v == null` is true exactly when `v` is either, because `null` equals nothing else. Everywhere else, `===` plus explicit conversion.

   </details>

## Check your understanding: worked problems
<!-- bite: dd47fd87-680f-42b7-a9d2-a08be7407d19 -->

Work each one before you open the answer.

1. <!-- q: exact id="c4cd94a6" answer="true" -->
   Predict: `console.log([] == false)`.

   <details><summary>Answer</summary>

   `true`, by the ladder: `false` becomes `0`; `[]` becomes `""`; `""` becomes `0`; equal.

   </details>

2. <!-- q: mcq id="5917d2d7" -->
   Predict: `console.log(true == "true")`.

   - [ ] true
   - [x] false
   - [ ] undefined

   <details><summary>Answer</summary>

   `false`. `true` becomes `1`, `"true"` becomes `NaN`, and `1` never equals `NaN`.

   </details>

3. <!-- q: exact id="19b1995d" answer="123" -->
   Predict the printed text: `console.log("1" + 2 + 3)`.

   <details><summary>Answer</summary>

   `123`. The first string makes the first `+` join (`"12"`), and the second `+` joins again (`"123"`).

   </details>

4. <!-- q: open id="97afa343" -->
   A condition `if (items)` was meant to run only when `items` is a non-empty list. Name two values that defeat it and give the correct test.

   <details><summary>Answer</summary>

   `[]` itself defeats it: every object is truthy, so an empty list passes. So does any other object. The correct test is `items.length > 0` (after confirming it is a list).

   </details>

## Practice — independent task
<!-- bite: 1cad5f56-0fc6-489d-8edb-507f7f019470 -->

Write `04-predict.mjs` holding ten equality predictions — covering at least one `null` pair, one boolean-string pair, one array pair and the broken chain — each printed with its prediction in a comment before the result in code.

**Done when** all ten predictions match the run, and you can trace the two hardest aloud by the five-step ladder.

## Tradeoffs, limits and extensions
<!-- bite: 242be9be-2c96-457a-bf6b-de78f63d1a8f -->

Loose equality exists so early web code comparing form-field strings with numbers kept working; that history is exactly why its rules are a ladder of special cases instead of one conversion. Strict equality plus explicit `Number(...)` or `String(...)` conversions say the same programs out loud and survive refactoring, because a later change of a value's kind then fails strictly instead of silently converting differently. The ladder in Step 2 never changes; what changes is whether your code depends on it.

## Before moving on
<!-- bite: 1ea91a5e-94bd-41c1-af64-bbe90161bf8b -->

**Done when** you can run the five-step ladder on a fresh pair, explain the broken chain with its three measured lines, and state the one retained use of `==`.

**Next:** [[languages/13-javascript/05-strings|05 — Strings]]. Coercion leaned on text all lesson; now text itself gets its lesson, including the character that takes two slots.

## Related
<!-- bite: 39c28d04-3b06-4cc8-aad9-eaa0aee157ca -->

- [[languages/13-javascript/03-variables-hoisting-and-the-tdz|Previous: Variables, Hoisting and the TDZ]]
- [[languages/13-javascript/02-values-types-and-typeof|Values, Types and typeof]] — the eight falsy values behind the truthiness table
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — this lesson's traps gathered with repros

## About this lesson
<!-- bite: dc6e6796-fd7e-4423-8a21-fcb12975f9c9 -->

- **Level:** Beginner to Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: coercion, the five-step loose-equality ladder, the truthiness table, and strict equality.
- Every comparison printed here was run on the authoring machine's recorded Node before writing. Run `node --version` where you work, record it, and run the same files against that record.
