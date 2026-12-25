---
id: 333d0584-8900-42ac-921a-221cc9027a67
---

# JSON and Data Caveats

**JSON.stringify writes only plain data text: it drops some values, nulls others in arrays, and throws on BigInt and circular structures.**

## Before you start
<!-- bite: cc09e45e-cdb6-4d0a-9769-135a363a9218 -->

You should be able to trace key rules from [[languages/13-javascript/18-maps-sets-and-weak-collections|18 — Maps, Sets and Weak Collections]] and the safe-integer ceiling from [[languages/13-javascript/06-numbers-and-bigint|06 — Numbers and BigInt]]. This lesson measures the losses of the world's most common data round trip.

After this lesson you will be able to:

1. Predict what `JSON.stringify` does to every kind of value, in objects and in arrays separately.
2. Name the three throwing cases — BigInt, circular structures, and parse failures — with their error kinds.
3. Round-trip data deliberately: replacers and revivers, date handling, integer safety, and when `structuredClone` is the honest copy instead.

## What JSON is
<!-- bite: a08ddf3e-37f0-4dc3-8b42-0cae1de275d1 -->

JSON is text shaped like a small subset of JavaScript literals: objects with string keys, arrays, strings, numbers, booleans and `null`. `JSON.stringify(value)` walks a value and writes that text, applying silent rules to everything outside the subset. `JSON.parse(text)` reads text back into values — strings where dates were, Numbers where big integers were, plain objects where class instances were. The round trip is lossy by design, and the losses are systematic enough to tabulate, which is what this lesson does from measured runs rather than from warnings.

## Think of it like this
<!-- bite: 9c2e5ae1-775b-4149-b59f-829bac55d8be -->

Think of posting a parcel by writing its contents on a customs form. The form has boxes only for certain kinds of things: liquids are crossed out, smells are left blank, and anything too perfectly circular for the form's lines makes the clerk refuse the parcel outright. At the other end, the receiver rebuilds parcels from the form alone — a "date" written on the form arrives as the words of a date, not the date itself.

**Where the picture stops working.** A customs form never invents contents. JSON does in two places: values it cannot represent in an array become `null` (contents invented), and numbers past the safe ceiling are written rounded, so the receiver faithfully rebuilds a slightly different number. The clerk's honesty has fine print.

## Where we stopped
<!-- bite: 18566e65-7fff-4ed9-8f03-cad5b542874b -->

`js-lab` holds files through `18-collections.mjs`. This lesson adds `19-json.mjs` and `19-clone.mjs`.

## Terms used in this lesson
<!-- bite: a15680f0-ac7d-4c04-bdb6-7303fcf85fb8 -->

1. **Serialise**: This is turning a value into text with `JSON.stringify`. The reverse, `JSON.parse`, is deserialising. A round trip does both.
2. **Replacer**: This is the second argument to `stringify`: either an allow-list array of keys, or a function `(key, value) => newValue` rewriting each pair before writing.
3. **Reviver**: This is the second argument to `parse`: a function `(key, value) => newValue` rebuilding values (dates, big integers from strings) as the tree is read.
4. **toJSON**: This is a method an object may define; `stringify` calls it and serialises its return value instead of the object. `Date` uses it, producing the ISO string.
5. **Circular structure**: This is a value graph where following references loops back, such as an object containing itself. `stringify` cannot write it and throws.
6. **structuredClone**: This is the built-in deep copy for rich values — dates stay dates, nested objects copied truly — where JSON cloning is lossy. It handles only clonable values, not functions.

## Step 1: dropping in objects, nulling in arrays
<!-- bite: e4a83203-2d70-431b-85d0-4eda4bdf0a7c -->

```js
console.log(JSON.stringify({ n: null, u: undefined, f: () => 1, s: Symbol("x") }));
console.log(JSON.stringify([undefined, () => 1, Symbol("x"), null]));
console.log(JSON.stringify({ a: NaN, b: Infinity, c: -Infinity }));
console.log(JSON.stringify([NaN, Infinity]));
```

```text
{"n":null}
[null,null,null,null]
{"a":null,"b":null,"c":null}
[null,null]
```

In an object, `undefined`, function and symbol properties are dropped — all three keys vanish, only `null` survives. In an array the same three values cannot be dropped (positions matter), so each becomes `null`. `NaN` and both infinities are numbers JSON cannot write, so they become `null` in both positions. Top-level `undefined`, a function, or a symbol serialise to the value `undefined` (measured: `JSON.stringify(undefined)` is `undefined`, not text) — a result that surprises code expecting a string.

**Done when** you can fill the object/array table for all six unrepresentable kinds without running it.

## Step 2: the throwing cases
<!-- bite: dc482c5c-6dcd-4235-9e2a-39c16f00201d -->

```js
try { JSON.stringify({ big: 10n }); } catch (e) { console.log(e.name, e.message); }
const circ = {};
circ.self = circ;
try { JSON.stringify(circ); } catch (e) { console.log(e.name); }
try { JSON.parse("{bad"); } catch (e) { console.log(e.name); }
```

```text
TypeError Do not know how to serialize a BigInt
TypeError
SyntaxError
```

Three refusals, two kinds. A BigInt anywhere in the value makes `stringify` throw `TypeError` — the whole operation fails, nothing partial is written. A circular structure likewise throws `TypeError` ("Converting circular structure to JSON" in the measured message). Malformed input to `parse` throws `SyntaxError`, the same kind [[languages/13-javascript/14-errors-and-exceptions|lesson 14]] caught from a broken literal. Note the asymmetry: `undefined` in an object is silently dropped, but one BigInt neighbour poisons the entire write.

**Done when** you can name the three triggers and their error kinds.

## Seeing the round trip
<!-- bite: e5a96f46-fbec-4e38-81ed-29dc43a36299 -->

![A JSON round trip where an object loses its undefined and function and symbol values, an array turns those same values into null, NaN becomes null, and a BigInt makes the whole stringify throw](images/js-json-roundtrip.svg)

## Step 3: dates, toJSON, and what parse hands back
<!-- bite: 4e04fec7-483f-4e7d-b9f6-e9405ec017d6 -->

```js
console.log(JSON.stringify({ d: new Date(0) }));
const back = JSON.parse(JSON.stringify({ d: new Date(0) }));
console.log(typeof back.d, back.d);
const revived = JSON.parse('{"d":"2024-01-01T00:00:00.000Z"}',
  (k, v) => k === "d" ? new Date(v) : v);
console.log(revived.d instanceof Date);
```

```text
{"d":"1970-01-01T00:00:00.000Z"}
string 1970-01-01T00:00:00.000Z
true
```

`Date` defines `toJSON`, producing its ISO string on the way out. On the way back, `parse` knows nothing of dates: the value is a string, and stays one until a reviver rebuilds it — measured `true` for the rebuilt `instanceof Date`. A custom `toJSON` works the same way, measured in writing (`{x: 1, toJSON() { return {wrapped: this.x}; }}` serialised as `{"wrapped":1}`): the method's return replaces the object in the output.

**Done when** you can say what a date is after a plain round trip, and which argument rebuilds it.

## Worked example 1: replacers omit and allow-list
<!-- bite: fc02343b-800a-4286-99f3-8fa46b48d575 -->

```js
console.log(JSON.stringify({ a: 1, secret: 2, b: 3 },
  (k, v) => k === "secret" ? undefined : v));
console.log(JSON.stringify({ a: 1, b: 2, c: 3 }, ["a", "c"]));
console.log(JSON.stringify({ big: 10n },
  (k, v) => typeof v === "bigint" ? v.toString() + "n" : v));
```

```text
{"a":1,"b":3}
{"a":1,"c":3}
{"big":"10n"}
```

A replacer function returning `undefined` for a key drops that key — the deliberate version of Step 1's silent dropping — and the same hook converts BigInt values to tagged strings (`"10n"`), rescuing values that would otherwise throw. An allow-list array keeps only the named keys. Pretty-printing is the third argument's job: `JSON.stringify({a: 1}, null, 2)` was measured printing the two-space-indented block.

**Answer:** the replacer is where policy lives: omit secrets, tag big integers, shape output — explicitly, per key.

## Worked example 2: numbers that lose digits in transit
<!-- bite: 0fde313e-b02b-4aef-81a9-510f53c8fac7 -->

```js
console.log(JSON.parse('{"n":9007199254740993}').n);
console.log(JSON.parse('{"a":1,"a":2}'));
```

```text
9007199254740992
{ a: 2 }
```

[[languages/13-javascript/06-numbers-and-bigint|Lesson 06]]'s ceiling, in transit: the text holds the exact integer, but `parse` builds a Number, which rounds past $2^{53}-1$ to `9007199254740992`. Identifiers and exact amounts therefore travel as strings (or tagged strings rebuilt by a reviver), never as bare JSON numbers. Duplicate keys in the text are accepted with last-value-wins, measured as `{a: 2}`.

**Answer:** the text was exact; the landing kind was not. Choose the landing kind deliberately.

## Worked example 3: cloning honestly — structuredClone against JSON
<!-- bite: 57152274-d904-40b1-9d39-9b493e554440 -->

```js
const original = { d: new Date(0), nested: { x: 1 } };
const cloned = structuredClone(original);
cloned.nested.x = 9;
cloned.d.setTime(5000);
console.log(original.nested.x, original.d.getTime(), cloned.d instanceof Date);

const viaJson = JSON.parse(JSON.stringify(original));
console.log(typeof viaJson.d);
```

```text
1 0 true
string
```

`structuredClone` deep-copies the tree: the clone's nested write left the original at `1`, its date mutation left the original's time at `0`, and the clone's date is a real `Date`. The JSON clone's date is a string, and its nested objects are copies only because JSON rebuilt them from text — the classic pre-`structuredClone` trick, with all of Steps 1–3's losses riding along. Neither tool copies functions; that limitation belongs to the values themselves ([[languages/13-javascript/13-symbols-iterators-and-generators|lesson 13]]'s symbols and functions are not data).

**Answer:** copying data for use in the same program: `structuredClone`. Sending data as text: JSON, losses accepted and revived where they matter.

## Step 4: merging parsed data is where __proto__ bites
<!-- bite: 24e6173a-e1e5-4c4f-878c-221397ecae3d -->

[[languages/13-javascript/18-maps-sets-and-weak-collections|Lesson 18]] measured that `JSON.parse` creates an **own** `__proto__` property safely. The bite comes at merge time, when parsed keys are assigned into a plain object by hand:

```js
const payload = JSON.parse('{"__proto__": {"polluted": "yes"}}');
const target = {};
Object.assign(target, payload);
console.log(Object.keys(target), target.polluted, ({}).polluted);
```

```text
[] yes undefined
```

`Object.assign` copies by assignment, so the `__proto__` setter fires on the target: no own keys result (`[]`), the target's prototype becomes the payload object (so `target.polluted` reads `"yes"` through its new prototype), and — measured — the global `Object.prototype` is *not* polluted here (`({}).polluted` stays `undefined`) because the setter changed only `target`'s own link. The defence is still [[languages/13-javascript/18-maps-sets-and-weak-collections|lesson 18]]'s: merge into a `Map` or a null-prototype object, or reject `__proto__` keys at the border. The trap is the assignment-into-`{}`, not the parsing.

**Done when** you can explain why the parser is innocent and the merge is guilty.

## The JavaScript in this lesson
<!-- bite: e18cd86d-62f4-4d9d-9f92-45f57c72b64d -->

1. **`JSON.stringify(value)`**: This writes JSON text, dropping `undefined`/function/symbol object properties, nulling them in arrays, nulling `NaN` and infinities, and throwing on BigInt and cycles.
2. **`JSON.parse(text)`**: This builds values from text: numbers become Number ([[languages/13-javascript/06-numbers-and-bigint|lesson 06]]'s ceiling applies), dates become strings, duplicate keys keep the last.
3. **Replacer (array or function)**: This allow-lists keys or rewrites each pair; returning `undefined` drops a key, and the hook can rescue BigInt values as tagged strings.
4. **Reviver function**: This rebuilds values during parse — dates from strings, big integers from tagged text — bottom-up.
5. **`toJSON()`**: This lets a value choose its serialised form; `Date` uses it for ISO strings.
6. **`structuredClone(value)`**: This deep-copies clonable data (dates, maps, sets, nested objects) with no text losses, where JSON cloning loses kinds by design.

## Common pitfalls and traps
<!-- bite: 79154a51-7a98-4834-b1f4-53fa168aa340 -->

1. **Assuming the round trip is identity.** Functions, symbols, `undefined`, dates-as-dates, `NaN`, prototypes and methods all change or vanish. Tabulate the losses (Steps 1–3) for your data before trusting it.
2. **Poisoning a write with one BigInt.** The whole `stringify` throws. Convert BigInts deliberately (replacer to tagged strings) or keep them out of JSON data.
3. **Feeding circular graphs to `stringify`.** It throws `TypeError`. Break cycles or project a tree-shaped view first.
4. **Sending exact integers as JSON numbers.** Past the safe ceiling they round in transit (Worked example 2). Send strings.
5. **Merging parsed keys into plain objects.** The `__proto__` assignment trap (Step 4): parsers are safe, naive merges are not. Merge into `Map` or null-prototype boxes.
6. **JSON-cloning rich values in-programme.** Dates become strings and functions vanish. `structuredClone` is the honest in-programme copy.

## Check your understanding
<!-- bite: 8334ab6f-3cde-44da-83e7-a58881629785 -->

Try each one before you open the answer.

1. <!-- q: mcq id="40187ebe" -->
   `JSON.stringify({ u: undefined, f: () => 1, n: null })` gives:

   - [ ] `{"u":null,"f":null,"n":null}`
   - [x] `{"n":null}` — the other two properties are dropped
   - [ ] It throws
   - [ ] `{}`

   <details><summary>Answer</summary>

   `{"n":null}`, measured in Step 1. In objects, `undefined` and function properties are dropped; in arrays they would become `null`.

   </details>

2. <!-- q: mcq id="f626ab22" -->
   What text does `JSON.stringify([undefined, NaN])` produce?

   - [ ] It throws a TypeError
   - [x] `[null,null]`
   - [ ] `[undefined,NaN]`
   - [ ] `[]`

   <details><summary>Answer</summary>

   `[null,null]`. Arrays cannot drop positions, so unrepresentable entries become `null` — Step 1 measured the four-entry version of exactly this.

   </details>

3. <!-- q: exact id="412c080c" answer="TypeError" -->
   A value containing `10n` anywhere is passed to `JSON.stringify` unreplaced. What error name is thrown?

   <details><summary>Answer</summary>

   `TypeError` ("Do not know how to serialize a BigInt"), measured in Step 2. One BigInt fails the whole write.

   </details>

4. <!-- q: gap id="094291c1" answers="string" -->
   After a plain JSON round trip, a `Date` value comes back as a ___.

   <details><summary>Answer</summary>

   String — its ISO text. A reviver function rebuilds the `Date` during parse (Step 3).

   </details>

5. <!-- q: exact id="fefd3fce" answer="9007199254740992" -->
   Predict: `JSON.parse('{"n":9007199254740993}').n`.

   <details><summary>Answer</summary>

   `9007199254740992`. The text is exact, but it lands in a Number past the safe ceiling and rounds (Worked example 2).

   </details>

6. <!-- q: open id="1f1ce4b1" -->
   When is `structuredClone` the right copy and JSON the wrong one, in one sentence?

   <details><summary>Answer</summary>

   For copying rich in-programme data (dates stay dates, nesting truly copied — Worked example 3): `structuredClone`. JSON cloning changes kinds by design, so it is right only when text is genuinely the destination.

   </details>

## Check your understanding: worked problems
<!-- bite: ccfe8095-e7fe-4fdf-9480-02ed1359c8bd -->

Work each one before you open the answer.

1. <!-- q: mcq id="027ead75" -->
   Predict the text: `JSON.stringify({ a: 1, b: 2, c: 3 }, ["a", "c"])`.

   - [x] `{"a":1,"c":3}`
   - [ ] `{"a":1,"b":2,"c":3}`
   - [ ] `{"c":3}`
   - [ ] It throws

   <details><summary>Answer</summary>

   `{"a":1,"c":3}` — the allow-list keeps only `a` and `c`, measured in Worked example 1.

   </details>

2. <!-- q: mcq id="c8b47163" -->
   Predict: `JSON.stringify({ d: new Date(0) })`.

   - [ ] `{"d":0}`
   - [x] `{"d":"1970-01-01T00:00:00.000Z"}`
   - [ ] `{}`
   - [ ] It throws

   <details><summary>Answer</summary>

   The ISO string, via `Date`'s `toJSON` — measured in Step 3.

   </details>

3. <!-- q: exact id="ab8a0e5a" answer="string" -->
   Predict: `typeof JSON.parse(JSON.stringify({ d: new Date(0) })).d`.

   <details><summary>Answer</summary>

   `"string"`. The date's text survives; its kind does not, until a reviver rebuilds it.

   </details>

4. <!-- q: open id="a126432f" -->
   A parsed payload is merged into `{}` with `Object.assign` and comes out with no own keys while the target gains the payload's properties by lookup. Name the mechanism and the safe merge target.

   <details><summary>Answer</summary>

   The `__proto__` setter fired on assignment, changing the target's prototype instead of creating an own property (Step 4). Merge into a `Map` or a null-prototype object, where the key is plain data.

   </details>

## Practice — independent task
<!-- bite: bf058a54-a9b3-43d3-a84b-ebbd80815820 -->

Write `19-roundtrip.mjs`: a record holding a date, a `NaN`, an `undefined` field, a function field, an array with a hole neighbour `undefined`, a big integer as a string, and a nested object. Print its JSON form, parse it back, print each field's resulting kind, then rebuild the date and the big integer with a reviver. Predict each kind before running.

**Done when** every predicted loss matches the run, the revived date is a `Date` again, and the big integer returns exact from its string form.

## Tradeoffs, limits and extensions
<!-- bite: bcac8d7b-af0c-4742-a215-1c2a2556f443 -->

JSON's losses are the price of a universal, language-neutral text — every receiver can read it precisely because behaviour, functions and exotic kinds were left out. The craft taught here is accounting: know the drop/null/throw table, tag what must survive (big integers, dates) and revive it on landing, and never merge untrusted keys into plain objects. For same-programme copying, `structuredClone` skips the customs form entirely.

## Before moving on
<!-- bite: 1ae26ad4-cc1d-43b2-bba3-e597064a185b -->

**Done when** you can fill the drop/null/throw table from memory, name the BigInt and circular refusals, revive a date and a big integer, and explain why parsed data merges safely only into `Map` or null-prototype boxes.

**Next:** [[languages/13-javascript/20-the-runtime-how-node-runs-your-code|20 — The Runtime: How Node Runs Your Code]]. Data round trips measured, the last mechanism lesson opens the runtime itself: phases, blocking, and exits.

## Related
<!-- bite: 03f89940-09c2-4a28-b954-4eded1592b3d -->

- [[languages/13-javascript/18-maps-sets-and-weak-collections|Previous: Maps, Sets and Weak Collections]]
- [[languages/13-javascript/06-numbers-and-bigint|Numbers and BigInt]] — the ceiling that rounds in transit
- [[languages/13-javascript/21-the-caveats-collected|The Caveats Collected]] — the merge trap gathered

## About this lesson
<!-- bite: e454b47b-a20a-4ce5-9c48-fcbf7fa702df -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: JSON's drop/null/throw table measured, replacers and revivers, date and integer transit losses, the merge trap, and `structuredClone` as the honest copy.
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
