---
id: 9883a0a6-f724-4ba1-aedd-290b231669db
---

# Numbers and BigInt

**JavaScript Numbers are 64-bit binary floats: decimals are approximate, integers exact only to $2^{53}-1$, and overflow becomes Infinity.**

## Before you start
<!-- bite: cc0e1b91-e568-4b07-9730-7724ec06fc46 -->

You should be able to trace a `+` conversion and predict `typeof` results from [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]] and [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]]. You need the idea of binary fractions from school mathematics; the lesson rebuilds what it uses.

After this lesson you will be able to:

1. Trace $0.1 + 0.2$ in stored binary values and say why it prints `0.30000000000000004`.
2. State the safe-integer ceiling, demonstrate the rounding past it, and choose strings or BigInt for exact big values.
3. Handle `NaN`, `Infinity` and `-0` by their rules, and never mix BigInt with Number arithmetic by accident.

## What a JavaScript number is
<!-- bite: d68044bb-5163-4ca9-96a5-8f8a9bc3b138 -->

Why does a calculator written in every other language also print `0.30000000000000004` for this sum, and what does JavaScript add on top? The float itself is the IEEE 754 double every modern language uses: 64 bits holding a sign, an exponent and a fraction, able to represent most decimals only approximately. JavaScript's own choices sit around that float: there is one number kind for integers and fractions alike, overflow becomes `Infinity` rather than an error, invalid results become the value `NaN`, and exact integer arithmetic beyond the safe ceiling needs a second kind, BigInt.

## Think of it like this
<!-- bite: c4013bac-7b66-492d-9e39-2990acc30805 -->

Think of measuring cloth with a ruler marked only in binary fractions: halves, quarters, eighths, sixteenths, and so on, finer and finer. A length of exactly one tenth of a metre falls between the marks, so the cutter settles on the nearest mark and writes that down. Add two such settled lengths and the total is the nearest mark to a slightly wrong sum. The ruler is very fine — 53 binary digits of fraction — so the error usually hides below the last printed digit, until it does not.

**Where the picture stops working.** The ruler keeps only the nearest mark, then forgets. JavaScript prints the shortest text that parses back to the stored binary value, which is why most sums print cleanly (`0.3` prints as `0.3`) while this one needs seventeen digits to round-trip honestly. The stored value is always the binary approximation, printed or not.

## Where we stopped
<!-- bite: 63b8871a-8cf9-45a1-8448-2974bae3f924 -->

`js-lab` holds files through `05-strings.mjs`. This lesson adds `06-numbers.mjs` and `06-bigint.mjs`.

## Terms used in this lesson
<!-- bite: 8702f4af-8186-4ff5-9978-9e53b3968500 -->

1. **Number**: This is the single floating-point kind, a 64-bit double. Integers, fractions, very large and very small magnitudes, `Infinity` and `NaN` are all Numbers.
2. **NaN**: This is the Number value "not a number", produced by invalid operations such as $0 / 0$. It is the only value unequal to itself.
3. **Infinity**: This is the Number value produced by overflow or division by a zero denominator with a non-zero numerator. `$5 / 0$` is `Infinity`; $-5 / 0$ is `-Infinity`.
4. **Safe integer**: This is an integer a Number can hold and recover exactly, from $-2^{53}+1$ to $2^{53}-1$. `Number.MAX_SAFE_INTEGER` is the positive ceiling, $9007199254740991$.
5. **BigInt**: This is the integer kind of any size, written with an `n` suffix such as `10n`. It holds integers exactly, and refuses arithmetic with Numbers.
6. **Epsilon**: This is `Number.EPSILON`, roughly $2.22 \times 10^{-16}$, the distance from $1$ to the next representable double. It sizes the comparisons floats can honestly make.

## Step 1: tracing 0.1 + 0.2 in stored values
<!-- bite: 6a5f211a-3991-4e8f-9041-87fd5ea2cf70 -->

```js
console.log(0.1 + 0.2);
console.log(0.1 + 0.2 === 0.3);
console.log((0.1).toPrecision(20));
console.log((0.2).toPrecision(20));
console.log((0.3).toPrecision(20));
console.log((0.1 + 0.2).toPrecision(20));
```

```text
0.30000000000000004
false
0.10000000000000000555
0.20000000000000001110
0.29999999999999998890
0.30000000000000004441
```

One operation per line, tracing the stored values at 20 significant digits. The literal `0.1` is stored as the nearest double, `0.10000000000000000555…`. The literal `0.2` is stored as `0.20000000000000001110…`. Their exact sum of stored values is then rounded to the nearest double, `0.30000000000000004441…`, whose shortest round-trip text is `0.30000000000000004`. The literal `0.3` is a different nearest double, `0.29999999999999998890…`, slightly below the sum. Hence the sum prints long and `=== 0.3` is false.

**Done when** you can narrate those three stored values and point at the line where the rounding to nearest happens.

## Seeing the stored fractions
<!-- bite: 09958b85-f29b-416b-b3e7-ef56921e5401 -->

![Zero point one plus zero point two prints 0.30000000000000004 because each decimal lands on the nearest binary fraction, next to the safe integer ceiling of 9007199254740991 and the BigInt mixing rule](images/js-number-precision.svg)

## Step 2: where integers stop being exact
<!-- bite: f9ac8065-0cee-42ca-8521-0058ae7acaa0 -->

A double has 53 bits of integer precision. Every integer up to $2^{53}-1$ is exact; past that, neighbours begin to share one stored value.

```js
console.log(Number.MAX_SAFE_INTEGER);
console.log(Number.MAX_SAFE_INTEGER + 1 === Number.MAX_SAFE_INTEGER + 2);
console.log(9007199254740992 + 1);
```

```text
9007199254740991
true
9007199254740992
```

Adding $1$ to $2^{53}$ asks for the odd integer between two representable evens, and the result rounds back to $2^{53}$, twice. The two sums are the same stored value, so they compare equal. Money in kobo or cents belongs far below this ceiling in Number integers, or in BigInt when amounts can grow; identifiers, timestamps in nanoseconds and cryptographic values do not belong in Number at all — keep them as strings ([[languages/13-javascript/19-json-and-data-caveats|lesson 19]] measures the JSON version of this loss).

**Done when** you can state the ceiling in digits and show the `+1` that vanishes.

## Worked example 1: money, three honest ways
<!-- bite: 260e2023-cf36-424a-abcf-9bc29df77b2a -->

```js
console.log(19.99 * 100);
console.log(Math.round(19.99 * 100));
const kobo = 1999;
console.log(kobo + 1);
```

```text
1998.9999999999998
1999
2000
```

Multiplying a decimal price by $100$ inherits the binary error, visible here. Rounding at the moment of conversion to minor units recovers the intended $1999$, and integer minor-unit arithmetic after that is exact (far below the ceiling). The dishonest way — storing `19.99` and multiplying whenever a total is needed — lets the error ride along into every sum.

**Answer:** convert to integer minor units once, with rounding, then do integer arithmetic; or use BigInt when the amounts themselves can outgrow safe integers.

## Worked example 2: NaN, Infinity and -0 by their rules
<!-- bite: a495cc3a-8c4d-4159-85b9-114bbdc5152e -->

```js
console.log(5 / 0, -5 / 0, 0 / 0);
console.log(1e308 * 10);
console.log(NaN < 1, NaN > 1, NaN === NaN);
console.log(Number.isNaN(NaN), Number.isNaN("foo"), isNaN("foo"));
console.log(1 / 0, 1 / -0);
console.log(Object.is(-0, 0));
```

```text
Infinity -Infinity NaN
Infinity
false false false
true false true
Infinity -Infinity
false
```

Division by zero never throws for Numbers: it signs `Infinity`, or yields `NaN` for $0/0$. `NaN` comparisons are all false, including against itself; `Number.isNaN` tests `NaN` without converting, while the older global `isNaN` converts first (`"foo"` becomes `NaN`, so it answers true — prefer `Number.isNaN`). `0` and `-0` compare equal with `===`, but `1 / -0` reveals the sign, and `Object.is` tells them apart.

**Answer:** three special values, three rules: overflow signs infinity, invalid operations become `NaN` and compare false to everything, and signed zero is equal yet distinguishable.

## Worked example 3: reading numbers out of text
<!-- bite: 7606b9bc-6504-4fbf-8bf8-90df93e8fce3 -->

```js
console.log(parseInt("12px"), parseInt("px12"), parseInt("08"), parseInt("0x10"), parseInt("10", 2));
console.log(Number("12px"));
console.log(parseFloat("12.5kg"));
```

```text
12 NaN 8 16 2
NaN
12.5
```

`parseInt` reads a leading integer and ignores the rest; `parseInt("10", 2)` reads base 2. `Number` is all-or-nothing: any trailing text makes `NaN`. `parseFloat` reads a leading decimal. Choose `Number` for data that must be wholly numeric, the `parse*` pair only for text known to carry a leading number, and always pass the radix to `parseInt` when the base is not plain decimal.

**Answer:** the three readers differ in strictness, and `Number` failing loudly with `NaN` is usually what validation wants.

## Step 3: BigInt, exact and unmixed
<!-- bite: 5fea7fc7-1d26-4257-a45f-e0f2d3a4dd02 -->

```js
console.log(10n + 1n, typeof 10n);
try { console.log(10n + 1); } catch (e) { console.log(e.name, e.message); }
console.log(10n == 10, 10n === 10, 10n < 11);
console.log(BigInt("9007199254740993"));
console.log(1n / 3n);
```

```text
11n bigint
TypeError Cannot mix BigInt and other types, use explicit conversions
true false true
9007199254740993n
0n
```

BigInt arithmetic is integer arithmetic at any size: the string `"9007199254740993"` converts exactly, past the Number ceiling. Mixing kinds in arithmetic throws a `TypeError`; comparisons across kinds are allowed, so `10n == 10` is true while `===` is false, and `10n < 11` compares values. Division truncates toward zero ($1n/3n$ is $0n$), and division by zero throws a `RangeError` where Number division gave `Infinity`. Converting `1.5` to BigInt also throws, because it is not an integer — explicit conversion is the whole design.

**Done when** you can say which operations throw across the Number–BigInt border and which compare across it.

## The JavaScript in this lesson
<!-- bite: 55df3a0b-1992-4bf2-9c14-296d98d262e9 -->

1. **`Number.MAX_SAFE_INTEGER`**: This is $2^{53}-1$, the largest integer every Number holds exactly, $9007199254740991$.
2. **`Number.isNaN(v)`**: This tests for `NaN` without converting `v` first. The global `isNaN(v)` converts, then tests.
3. **`Number.isSafeInteger(v)`**: This answers whether `v` is an integer inside the exact range; it answered false for the ceiling plus one when measured.
4. **`parseInt(text, radix)` and `parseFloat(text)`**: These read a leading number from text and ignore the rest. `Number(text)` instead requires the whole text to be numeric.
5. **`10n` and `BigInt(text)`**: These make exact integers. `BigInt` from a string is exact at any length; from a fractional Number it throws.
6. **`.toPrecision(20)`**: This prints a Number with a chosen count of significant digits, which is how the stored values in Step 1 were shown.

## Common pitfalls and traps
<!-- bite: bee9693b-32f2-4c91-9612-18daaa151c99 -->

1. **Comparing decimals with `===`.** $0.1 + 0.2$ is not $0.3$, stored value to stored value. Compare money in integer minor units, or allow an epsilon sized by `Number.EPSILON` scaled to your magnitudes.
2. **Trusting big integers in Number.** Past $9007199254740991$, `+1` can vanish. Identifiers and exact amounts belong in strings or BigInt.
3. **Mixing BigInt into arithmetic.** `10n + 1` throws. Convert explicitly with `BigInt` or `Number`, knowing each direction's loss.
4. **Testing `NaN` with `===` or the global `isNaN`.** The first is always false; the second converts values like `"foo"` into a false positive. Use `Number.isNaN`.
5. **Expecting division by zero to throw.** For Numbers it signs `Infinity` or yields `NaN`, silently. For BigInt it throws `RangeError`. Know which kind you hold.
6. **Reading text with the wrong reader.** `Number("12px")` is `NaN` by design; `parseInt("12px")` is `12`. Pick strictness deliberately, and give `parseInt` its radix.

## Check your understanding
<!-- bite: e2f56879-5933-4378-8a34-613abf246e79 -->

Try each one before you open the answer.

1. <!-- q: exact id="9128d5a7" answer="9007199254740991" -->
   What is `Number.MAX_SAFE_INTEGER`, in digits?

   <details><summary>Answer</summary>

   `9007199254740991`, which is $2^{53}-1$. Past it, neighbouring integers share one stored double.

   </details>

2. <!-- q: mcq id="fea84d4c" -->
   What does `0.1 + 0.2 === 0.3` give?

   - [ ] true
   - [x] false
   - [ ] undefined

   <details><summary>Answer</summary>

   `false`. The stored sum is the double `0.30000000000000004441…`, a different double from the literal `0.3` at `0.29999999999999998890…`.

   </details>

3. <!-- q: mcq id="94fe6640" -->
   What happens at `10n + 1`?

   - [ ] 11
   - [ ] "10n1"
   - [x] A TypeError about mixing BigInt and other types
   - [ ] NaN

   <details><summary>Answer</summary>

   A `TypeError`. Arithmetic across the Number–BigInt border refuses; comparisons across it are allowed.

   </details>

4. <!-- q: gap id="74473ab3" answers="NaN" -->
   `0 / 0` produces ___, the only value unequal to itself.

   <details><summary>Answer</summary>

   `NaN`. Every comparison with it is false, including `===` against itself; test it with `Number.isNaN`.

   </details>

5. <!-- q: mcq id="7e211147" -->
   What does `Number.MAX_SAFE_INTEGER + 1 === Number.MAX_SAFE_INTEGER + 2` give?

   - [ ] false
   - [x] true, both round to the same stored value
   - [ ] It throws a RangeError

   <details><summary>Answer</summary>

   `true`, measured in Step 2. Both sides store $9007199254740992$; the differing `+1` and `+2` vanish in rounding.

   </details>

6. <!-- q: open id="78a6ce56" -->
   A price of 19.99 must become kobo for storage. What goes wrong with a bare `19.99 * 100`, and what is done instead?

   <details><summary>Answer</summary>

   The product stores as `1998.9999999999998`, off by a fraction that poisons later sums. Convert once with rounding (`Math.round(19.99 * 100)` gives `1999`) and keep integer minor units thereafter.

   </details>

## Check your understanding: worked problems
<!-- bite: 87ee2b99-d973-4839-a7af-451e8d722d07 -->

Work each one before you open the answer.

1. <!-- q: exact id="59cdb4c2" answer="0.30000000000000004" -->
   Predict the printed text of `0.1 + 0.2`.

   <details><summary>Answer</summary>

   `0.30000000000000004`, the shortest text that round-trips to the stored sum double.

   </details>

2. <!-- q: mcq id="a67ebb6e" -->
   Predict: `console.log(1n / 3n)`.

   - [ ] 0.333…n
   - [x] 0n
   - [ ] It throws

   <details><summary>Answer</summary>

   `0n`. BigInt division truncates toward zero; there is no fractional BigInt.

   </details>

3. <!-- q: exact id="0f3648b5" answer="12" -->
   Predict: `console.log(parseInt("12px"))`.

   <details><summary>Answer</summary>

   `12`. `parseInt` reads the leading integer and ignores the trailing text (where `Number("12px")` gives `NaN`).

   </details>

4. <!-- q: open id="943a2ac5" -->
   `9007199254740993` is printed from a Number and returns `9007199254740992`. Explain in one breath, and name two kinds that would have kept it exact.

   <details><summary>Answer</summary>

   The literal is past the safe ceiling, so it rounds to the nearest representable double, $9007199254740992$. A string keeps the digits as text, and `BigInt("9007199254740993")` keeps them as an exact integer.

   </details>

## Practice — independent task
<!-- bite: df76599b-feb6-45cd-9807-f19574cdd65d -->

Write `06-money.mjs`: convert a list of decimal prices (`19.99`, `0.1`, `250`) to integer hundredths with rounding, sum them as integers, and also print the naive float sum for comparison. Predict both totals first.

**Done when** the integer total is exact, the float version shows its stored error where it has one, and you can say which total a checkout should trust.

## Tradeoffs, limits and extensions
<!-- bite: 9b8b97f3-4e3a-481e-96f1-424248717cd6 -->

One float kind makes arithmetic uniform and fast, at the price of silent approximation. The escapes are deliberate: integer minor units for money that lives well below the ceiling, BigInt for exact integers of any size, and strings for identifiers that must survive JSON ([[languages/13-javascript/19-json-and-data-caveats|lesson 19]]). Epsilon comparisons (`Math.abs(a - b) < Number.EPSILON` only suits magnitudes near $1$; scale the tolerance to the size of the values) are the honest float tool when decimals must be compared as decimals.

## Before moving on
<!-- bite: df83fe72-a9ba-4d89-ab1d-d91f49a44fc3 -->

**Done when** you can trace the $0.1 + 0.2$ stored values, state the safe ceiling with its vanishing `+1`, and say which operations throw across the BigInt border.

**Next:** [[languages/13-javascript/07-objects-and-references|07 — Objects and References]]. Numbers are values copied on assignment; objects are references, and that single difference runs the next two lessons.

## Related
<!-- bite: b2224c45-38d6-4d9d-939e-87673e2a63c5 -->

- [[languages/13-javascript/05-strings|Previous: Strings]]
- [[languages/13-javascript/19-json-and-data-caveats|JSON and Data Caveats]] — where a big integer in JSON loses the same digit
- [[languages/13-javascript/04-operators-coercion-and-equality|Operators, Coercion and Equality]] — `Number(...)` conversions measured there, used here

## About this lesson
<!-- bite: 883397c0-4561-47cc-ad58-ff688519ff7b -->

- **Level:** Beginner to Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: binary floats traced, the safe-integer ceiling, special values, text readers, and BigInt.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
