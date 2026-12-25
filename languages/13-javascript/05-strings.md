---
id: 658414a7-33b1-4602-810d-8178dc4f71d9
---

# Strings

**A JavaScript string is an immutable sequence of UTF-16 code units, so its length counts units, an emoji takes two of them, and changing one character by index is impossible.**

## Before you start
<!-- bite: 513ed1b6-bd44-4c4f-bf49-deba9e9c6475 -->

You should be able to predict `typeof` and truthiness from [[languages/13-javascript/02-values-types-and-typeof|02 — Values, Types and typeof]] and trace conversions from [[languages/13-javascript/04-operators-coercion-and-equality|04 — Operators, Coercion and Equality]]. Your files are ES modules, which run in strict mode — that decides what happens when you try to assign into a string.

After this lesson you will be able to:

1. Explain why `"a😀b".length` is `4` while spreading it gives `3` items.
2. Choose between indexing, `codePointAt`, spreading and `for...of` by what each one counts.
3. Use template strings, `slice`, `split`, `replace` and their traps without guessing.

## What a string is
<!-- bite: 1ebba98a-5799-4bcf-9419-391e885b0c03 -->

What is the third character of `"a😀b"`? It depends on what a "character" is, and JavaScript's answer is the one this lesson exists to teach: a string is a sequence of 16-bit code units, and `.length` counts those units. Most everyday text is one unit per character, so length and character count agree — until an emoji, or a character outside the basic multilingual plane, takes a pair of units called a surrogate pair. Then length, indexing and splitting by units all disagree with counting by characters, and code that confuses the two cuts characters in half.

## Think of it like this
<!-- bite: 1b81dca2-4082-4ef8-a53d-83a9949e0096 -->

Think of strings as rows of pigeonholes, each hole holding one 16-bit unit. Ordinary letters take one hole each. An emoji is a big bird that needs two neighbouring holes, marked as a pair. Counting holes gives `.length`; counting birds gives the spread count. Reaching into a hole and repainting it does nothing, because the row of holes is cast in concrete: strings are immutable, and every "change" builds a new row.

**Where the picture stops working.** Holes in a row are independent. A surrogate pair is not two units that happen to sit together; its two halves are meaningless apart, and reading the second hole alone hands you a lone surrogate that renders as the replacement character. The pair must be handled together, which is what code-point iteration does.

## Where we stopped
<!-- bite: 4daa4af9-4ffd-478e-bb1b-5c5e9b8a604b -->

`js-lab` holds files through `04-equality.mjs` and `04-coercion.mjs`. This lesson adds `05-strings.mjs`.

## Terms used in this lesson
<!-- bite: bfbdc7cf-c577-4bcc-8d17-f88539888336 -->

1. **String**: This is text made of UTF-16 code units, written with single quotes, double quotes, or backticks. Both quote styles are the same kind.
2. **Code unit**: This is one 16-bit slot in a string. `.length` and bracket indexing work in code units.
3. **Code point**: This is one Unicode character, which may take one code unit or, for characters outside the basic plane, two. Spreading a string iterates code points.
4. **Surrogate pair**: This is the two-unit encoding of a code point above U+FFFF, such as most emoji. Each half alone is a lone surrogate.
5. **Immutable**: This means a string cannot be changed after creation. Methods return new strings; the original is untouched.
6. **Template string**: This is a backtick string with `${...}` holes where expressions are converted to text and joined. It is also called a template literal.

## Step 1: length counts units, spreading counts characters
<!-- bite: 44cd9999-9e93-48de-afcb-acb462173e07 -->

```js
const s = "a😀b";
console.log(s.length);
console.log([...s].length);
console.log([...s]);
console.log(s.codePointAt(1).toString(16));
```

```text
4
3
[ 'a', '😀', 'b' ]
1f600
```

The emoji is one code point, U+1F600, stored as two code units at indexes 1 and 2. So the string has 4 units, indexes `0` to `3`, but 3 characters when spread. `codePointAt(1)` reads the pair starting at unit 1 as one code point, whose hex value is `1f600`.

**Done when** you can say which indexes the emoji occupies and why `s[1]` alone is half a character.

## Step 2: indexing hands you units, even broken ones
<!-- bite: b9d28359-f73f-44ac-a66d-4a53ab924436 -->

```js
const s = "a😀b";
console.log(s[0]);
console.log(s[1].length, s[2].length);
console.log(s.at(-1));
```

```text
a
1 1
b
```

`s[1]` and `s[2]` are each one code unit — a lone surrogate half — and each has length 1. Printing them shows the replacement character on the terminal used while writing, because a lone surrogate is not a printable character. `.at(-1)` counts from the end in units too, and here lands on `b`.

For character-wise work, iterate code points instead:

```js
for (const ch of "a😀b") console.log(ch);
```

```text
a
😀
b
```

**Done when** you can choose the right tool for "the third character": spread or `for...of` for characters, indexing only when units are truly what you want.

## Seeing the units
<!-- bite: c9b9e2c8-0d09-4b06-b80a-5bf39dfc95d2 -->

![The string made of a, one emoji, and b has length 4 in UTF-16 code units with the emoji taking units 1 and 2, while spreading it gives 3 code points](images/js-strings-units.svg)

## Step 3: strings cannot be edited in place
<!-- bite: a6b7161b-3391-4b3a-9225-82f77153d9b8 -->

```js
let word = "abc";
try {
  word[0] = "x";
} catch (e) {
  console.log(e.name);
}
console.log(word);
```

```text
TypeError
abc
```

Module code is strict, so assigning to a string index throws a `TypeError` instead of silently doing nothing. Either way the string is unchanged. Build a new string to "change" one:

```js
let word = "abc";
word = "x" + word.slice(1);
console.log(word);
```

```text
xbc
```

**Done when** you can explain why `word[0] = "x"` can never work, in strict or sloppy code, and what you wrote instead.

## Worked example 1: building text with templates
<!-- bite: e34715f1-fae8-4c47-859b-6af3e912bf00 -->

```js
const name = "Ada";
const plates = 3;
console.log(`${name} has ${plates} plates`);
console.log(`double is ${plates * 2}`);
```

```text
Ada has 3 plates
double is 6
```

Inside `${...}` any expression is converted to text — numbers, and indeed anything `String(...)` accepts, per [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]. Note the conversion is the [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]] one: an array inside a template joins with commas.

**Answer:** templates are the explicit, readable form of the `+` joining [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]] traced; prefer them when text is being built.

## Worked example 2: extracting, searching, replacing
<!-- bite: 6f8fea39-9ff4-4571-aca7-70ff73f10482 -->

```js
console.log("hello world".slice(-5));
console.log("hello".substring(-2));
console.log("a,b,c".split(","));
console.log("aaa".replace("a", "b"));
console.log("aaa".replaceAll("a", "b"));
console.log("hello".indexOf("z"));
```

```text
world
hello
[ 'a', 'b', 'c' ]
baa
bbb
-1
```

Three traps in six lines. `slice` counts negative indexes from the end; `substring` treats a negative as `0`, so it returns the whole `"hello"` where `slice(-2)` would give `"lo"`. `replace` with a string pattern replaces only the first match; `replaceAll` does every one. A missing search gives `-1` from `indexOf`, a number that is also truthy when converted — classic condition bait.

**Answer:** `slice` for extraction, `replaceAll` when every occurrence is meant, and test `indexOf` against `-1` explicitly (or use `includes`).

## Worked example 3: comparison is lexicographic, then numeric only by conversion
<!-- bite: f3a779fe-b4af-4c07-a1c5-c6a52f569b60 -->

```js
console.log("10" < "9");
console.log("10" < 9);
console.log("2" > "12");
console.log("2" > 12);
```

```text
true
false
true
false
```

Two strings compare as text, character by character: `"10"` sorts before `"9"` because the first unit `1` precedes `9`. A string against a number converts the string to a number first, per [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]'s ladder, so `"10" < 9` is the numeric `10 < 9`, false. `sort` without a comparator inherits the text comparison — [[languages/13-javascript/08-arrays-and-their-caveats|lesson 08]]'s numeric sort trap is this paragraph in costume.

**Answer:** say which comparison you mean by converting explicitly: compare text with text, numbers with numbers.

## Step 4: the everyday methods, measured
<!-- bite: 72243750-241d-4790-aada-c7268f275971 -->

```js
console.log("ab".repeat(3));
console.log("  hi  ".trim());
console.log("hello".startsWith("he"));
console.log("7".padStart(3, "0"));
console.log("abc".toUpperCase());
console.log(String(123), String(null), String([1, 2]));
```

```text
ababab
hi
true
007
ABC
123 null 1,2
```

All of these return new strings; none touches the original. `trim` removes edge whitespace. `padStart` pads on the left to a target length in units. `String(...)` is [[languages/13-javascript/04-operators-coercion-and-equality|lesson 04]]'s conversion, printed here to fix its outputs.

**Done when** you can predict each line before running, including the `007`.

## The JavaScript in this lesson
<!-- bite: 23d72ed0-9048-4ab6-875c-152940eb2b39 -->

1. **`.length`**: This counts UTF-16 code units, not characters. It is right for capacity checks and slicing by the same unit arithmetic, wrong as a character count.
2. **`[...s]` and `for...of`**: These iterate code points, keeping surrogate pairs together. Use them for character-wise work.
3. **`codePointAt(i)`**: This reads the whole code point starting at unit `i`, returning its number value.
4. **Template strings with backticks**: Expressions inside `${...}` are converted to text and joined. They are the controlled form of `+` joining.
5. **`.at(-1)`**: This indexes units from the end. Negative indexes work with `at`; `s[-1]` is simply a missing property, `undefined`.

## Common pitfalls and traps
<!-- bite: 6f28ba48-ec74-4385-b011-c8d884934514 -->

1. **Counting characters with `.length`.** Emoji and other astral characters take two units. Spread to count characters.
2. **Cutting a surrogate pair with `slice` by units.** Slicing between the halves produces lone surrogates that render broken. Slice ranges you computed in code points, or iterate.
3. **Editing by index.** Strings are immutable; assignment into one throws in strict module code. Build a new string.
4. **Expecting `replace` to replace all.** A string pattern replaces the first match only. `replaceAll` is the every-match tool (and a regular expression with the global flag also works).
5. **Confusing `slice` and `substring` negatives.** `slice(-5)` takes from the end; `substring(-2)` treats the negative as `0`. Pick `slice` and know its rule.
6. **Trusting `indexOf` truthiness.** `-1` (not found) is truthy. Compare explicitly or use `includes`, which answers a clean boolean.

## Check your understanding
<!-- bite: 8c49e4c0-e23c-4bd7-b3b2-08ffc5ea6b02 -->

Try each one before you open the answer.

1. <!-- q: mcq id="222636aa" -->
   What is `"a😀b".length`?

   - [ ] 3
   - [x] 4
   - [ ] 5
   - [ ] It throws

   <details><summary>Answer</summary>

   `4`. The emoji occupies two UTF-16 code units, at indexes 1 and 2, so units total four while characters total three.

   </details>

2. <!-- q: mcq id="508ce956" -->
   Which expression counts the characters in `s`?

   - [ ] `s.length`
   - [x] `[...s].length`
   - [ ] `s.charAt(0).length`
   - [ ] `String(s).length`

   <details><summary>Answer</summary>

   `[...s].length` counts code points, because spreading iterates characters. `.length` counts code units.

   </details>

3. <!-- q: exact id="7a2e248d" answer="TypeError" -->
   In a module (strict mode), assigning `"x"` to `word[0]` for `let word = "abc"` throws an error whose name is what?

   <details><summary>Answer</summary>

   `TypeError`: cannot assign to a read-only property of a string. In sloppy code it would silently fail instead; either way the string is unchanged.

   </details>

4. <!-- q: gap id="21629982" answers="first" -->
   `"aaa".replace("a", "b")` replaces only the ___ match, giving `"baa"`.

   <details><summary>Answer</summary>

   First. `replaceAll` replaces every match; a string pattern to `replace` replaces one.

   </details>

5. <!-- q: mcq id="b635cda4" -->
   What does `"10" < "9"` give?

   - [ ] false, because ten is greater than nine
   - [x] true, because text compares character by character
   - [ ] undefined
   - [ ] It throws

   <details><summary>Answer</summary>

   `true`. Two strings compare lexicographically: `1` precedes `9`. Numeric comparison happens only when a number is one of the operands and conversion runs.

   </details>

6. <!-- q: open id="c7b5c945" -->
   You need the third character of a user-supplied name that may contain emoji. Which tools do you use and which do you avoid?

   <details><summary>Answer</summary>

   Spread or `for...of` to get code points, then index that array. Avoid `s[2]` and `s.length` arithmetic, which count units and can hand you half a character.

   </details>

## Check your understanding: worked problems
<!-- bite: 0f22f100-e747-4198-b16c-bf0efe652927 -->

Work each one before you open the answer.

1. <!-- q: exact id="94275425" answer="2" -->
   Predict: `console.log("😀".length)`.

   <details><summary>Answer</summary>

   `2`. One emoji, one code point, two code units — measured in Step 1.

   </details>

2. <!-- q: mcq id="846a11a2" -->
   Predict: `console.log("hello world".slice(-5))`.

   - [ ] "hello"
   - [x] "world"
   - [ ] ""
   - [ ] "o world"

   <details><summary>Answer</summary>

   `"world"`. Negative indexes count from the end for `slice`.

   </details>

3. <!-- q: exact id="4f81ad60" answer="007" -->
   Predict: `console.log("7".padStart(3, "0"))`.

   <details><summary>Answer</summary>

   `"007"`: padded on the left with `0` to length 3 in code units.

   </details>

4. <!-- q: open id="50aef67b" -->
   `substring(-2)` on `"hello"` returns the whole string. Why, and which method gives `"lo"`?

   <details><summary>Answer</summary>

   `substring` clamps a negative start to `0` instead of counting from the end. `slice(-2)` gives `"lo"`.

   </details>

## Practice — independent task
<!-- bite: b1e76459-6fcc-4287-9ece-41a95fd226f3 -->

Write `05-count.mjs`: a function that reports both the code-unit length and the code-point count of a string, plus its first and last characters by code point. Test it on `"Ada"` and on `"a😀b"`.

**Done when** `"Ada"` reports 3 and 3, `"a😀b"` reports 4 units and 3 characters, and the emoji is returned whole as a first-or-last character where it belongs.

## Tradeoffs, limits and extensions
<!-- bite: 3d17e318-2521-485c-b21f-7b0b00ae5bd0 -->

Code-unit arithmetic is the fast, predictable layer — slicing, padding and capacity checks all speak units, and the engine is built on them. Character-wise work costs an iteration. Pay it exactly where humans mean characters: display truncation, initials, grapheme-aware previews. Full grapheme clusters (a flag, or a family emoji joined with zero-width joiners) are one more layer above code points; this course names the layer and uses code points, which is where the measured surprises live.

## Before moving on
<!-- bite: 1d7eb96b-138c-4294-ace8-4f44302ba745 -->

**Done when** you can explain the 4-units-3-characters split, refuse to edit a string by index, and pick `slice`, `replaceAll` and code-point iteration correctly on sight.

**Next:** [[languages/13-javascript/06-numbers-and-bigint|06 — Numbers and BigInt]]. Text sorted, the next lesson traces why decimals are not stored as written and where integers stop being exact.

## Related
<!-- bite: d06b4418-d102-4522-b7e9-5a26615e6fb4 -->

- [[languages/13-javascript/04-operators-coercion-and-equality|Previous: Operators, Coercion and Equality]]
- [[languages/13-javascript/08-arrays-and-their-caveats|Arrays and Their Caveats]] — where string sorting returns as the array sort trap

## About this lesson
<!-- bite: 7d0fbea9-0c6b-4809-9c55-43db55028865 -->

- **Level:** Beginner. Part of [[languages/13-javascript/index|JavaScript]]: code units versus code points, immutability, templates, and the extraction methods.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
