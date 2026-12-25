---
id: f955d5c7-d31d-4b4f-a682-02ec2ecd44a2
kind: interview-bank
---

# TypeScript Interview Questions: Types and Narrowing

TypeScript interviews test whether you can predict the checker, not recite syntax. If you can say which lines compile, which refuse and with what error code — before compiling — you have shown the model every other answer depends on. Each question links back to the lesson in [[languages/14-typescript/index|the TypeScript course]] that teaches it.

## Structural typing and its exceptions

### Structural against nominal, live
<!-- q: interview id="2b3c7057" level="intermediate" hot="2" -->

Is TypeScript structural or nominal? Show me both behaviours in code.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Structural by default: `Point` needs `x` and `y`, so a variable holding `{x, y, z}` passes by width subtyping — extra properties are allowed.
- The same three properties written fresh as a literal are refused for the extra `z`, error TS2353: the excess property check audits new literals only.
- A class with a private field is the nominal island: a plain `{x}` object is refused, TS2741 naming the missing private `#k`, because only instances of that class carry the private origin.
- So the answer is "structural, with one honest nominal island", and the island is exactly where privacy or class identity is the invariant.
- Width passes variables; freshness is what triggers the audit. Same object, opposite verdicts, on purpose.

```ts
interface Pt { x: number; y: number }
const wide = { x: 1, y: 2, z: 3 };
const p: Pt = wide;                    // compiles: width subtyping
const q: Pt = { x: 1, y: 2, z: 3 };    // TS2353: 'z' does not exist in type 'Pt'
```

**Follow-up:** The developer routes the literal through a variable to make the error go away. What did they just spend?

**Detail worth adding:** The typo protection. The excess check exists to catch a misspelt property at the moment the literal is written; storing it in a variable first spends that audit deliberately, because variables are checked by width, not audited property by property ([[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]]).

**Revise:** [[languages/14-typescript/05-objects-interfaces-and-type-aliases|Objects, Interfaces and Type Aliases]].

</details>

### The excess property check and its bypass
<!-- q: interview id="a463d863" level="intermediate" hot="1" -->

Why does `{x: 1, y: 2, z: 3}` fail against `Pt` when the wide variable passes, and is routing it through a variable a fix?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Fresh literals get an excess property audit: a property the target does not declare is refused at the literal, TS2353.
- Variables are checked structurally by width: satisfying every required property is enough, extras ignored.
- The asymmetry is deliberate and protective: new literals are where typos live, so the checker audits exactly there.
- Routing through a variable makes it compile, but it is a bypass, not a fix — the audit never runs, and a typo'd property sails through as width.
- `satisfies` keeps the audit while preserving the literal's own type, which is the honest way to get both.

```ts
const cfg = { host: "h", prot: 8080 } satisfies { host: string; port: number };
// TS2353: Object literal may only specify known properties, and
// 'prot' does not exist in type '{ host: string; port: number; }'
```

**Follow-up:** When is the bypass ever the right call?

**Detail worth adding:** Almost never as a first move. If extra properties are genuinely fine, the target type is wrong — widen it, or type the config as a `Record`. The bypass is right only where the shape contract really is "at least these", and then width through a named variable type states that contract openly instead of hiding the audit.

**Revise:** [[languages/14-typescript/05-objects-interfaces-and-type-aliases|Objects, Interfaces and Type Aliases]].

</details>

## any, unknown and never

### The decision procedure: any against unknown against never
<!-- q: interview id="baf5f2ef" level="intermediate" hot="2" -->

You have `any`, `unknown` and `never`. Give me a decision procedure, not definitions.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Run six operations and count: assign to `string`, read a property, call it, add $1$, index it, assign it to `never`.
- `any` permits $5$ of $6$ — everything except assigning it to `never` (TS2322 there); permission is the whole meaning of `any`.
- `unknown` permits $0$ of $6$ until narrowed: property reads refuse with TS18046, `'v' is of type 'unknown'`.
- `never` permits $4$ of $6$: assignable to `string`, addable, indexable, assignable to `never` itself; property reads refuse TS2339 and calls refuse TS2349.
- Procedure: boundaries arrive as `unknown`, concrete types live inside, `any` is confined to declaration files for genuinely untyped code, and `never` is what exhausted branches settle to.

```ts
declare const v: unknown;
const n: number = v;        // TS2322: Type 'unknown' is not assignable to type 'number'
declare const a: any;
const s: string = a;        // compiles — that is the problem, stated plainly
```

**Follow-up:** `never` permits four operations, so why does everyone call it the empty type?

**Detail worth adding:** Because permission here is assignability, not usability: `never` is assignable to everything, so the four "permitted" operations are ways of spending a value that cannot exist, while the two refusals (property, call) are the ones that would need a real value to act on. An exhaustive `switch` leaving `const done: never = value` compiles only when nothing remains — which is how you prove exhaustiveness ([[languages/14-typescript/06-unions-literals-and-null|lesson 06]]).

**Revise:** [[languages/14-typescript/06-unions-literals-and-null|Unions, Literals and Null]].

</details>

### Boundary data: earn the type or it is a claim
<!-- q: interview id="24ea79c0" level="intermediate" hot="2" -->

Parsed JSON arrives. Walk me through typing it without lying.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `JSON.parse` returns `any`, and `as {price: number}` relabels without inspecting: arithmetic on `price` then compiles and proves nothing about the body.
- The double cast `as unknown as Shape` also compiles — two assertions, zero guards, zero proof.
- The honest route: receive as `unknown`, narrow with guards (typeof, tag, `in`, predicates whose bodies prove their claim), and only then use the fields.
- Every assertion site is a reviewed claim with evidence named in a comment; assertions are erased at emit, so nothing at run time remembers the claim.
- The non-null assertion `value!` belongs to the same family: it compiles `s!.length` on a possibly-null string by spending the strict check.

```ts
const obj: unknown = JSON.parse("{}");
const total: number = obj;   // TS2322: Type 'unknown' is not assignable to type 'number'
```

**Follow-up:** A teammate says the assertion is safe because "the API always sends a number". What closes that gap?

**Detail worth adding:** A guard whose body checks the number, run at the boundary, plus a test parsing a malformed body. "Always" is a claim about unseen code; the checker believes labels, so the belief has to be earned where the data enters, not where it is used ([[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects this caveat first).

**Revise:** [[languages/14-typescript/13-the-caveats-collected|The Caveats, Collected]].

</details>

## Narrowing that lies

### typeof null
<!-- q: interview id="2ee011fa" level="intermediate" hot="2" -->

`typeof v === "object"` — what survives in that branch?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `typeof null` is `"object"` in JavaScript, a historical wart the checker inherits: the branch keeps `null` alongside real objects.
- Probed live: inside that branch `v` is `{x: number} | null`, and assigning it to `{x: number}` refuses TS2322 naming `null`.
- The surviving type is the confession — read the narrowed type, not the test you intended.
- Fix: pair it with an explicit null test, `typeof v === "object" && v !== null`, which compiled clean in the same probe.
- `Array.isArray` is the other member of this family: `typeof` says object for arrays too, so array tests need their own guard.

```ts
declare const v: string | { x: number } | null;
if (typeof v === "object") {
  const t: { x: number } = v;   // TS2322: Type '{ x: number; } | null' is not assignable
}
if (typeof v === "object" && v !== null) {
  const t: { x: number } = v;   // compiles
}
```

**Follow-up:** Why not just fix `typeof null` in the language?

**Detail worth adding:** Because `typeof` is JavaScript runtime behaviour that the checker inherits, not a TypeScript invention — emitted code runs the same `typeof` on the same values. The defences live in the guard you write: an explicit null test, stated once where the object case is narrowed ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).

**Revise:** [[languages/14-typescript/07-narrowing-and-control-flow|Narrowing and Control Flow]].

</details>

### The in operator and optional properties
<!-- q: interview id="9e811d94" level="intermediate" hot="1" -->

`"val" in x` narrows the union. Can I now read `x.val` as a `number`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- No: over `{kind: "a", val: number} | {kind: "b", val?: number}`, the `in` branch reads `val` as `number | undefined`.
- Probed live: assigning it to `number` refused TS2322, `Type 'undefined' is not assignable to type 'number'`.
- `in` proves the key exists, not that the value is usable — an optional property may be present-and-undefined in the narrowed type.
- Narrow the property value itself (`x.val !== undefined`) when a usable value, not a key, is what must be present.
- Assigning the read to `number | undefined` compiled clean in the same probe, which is the type telling you the truth.

```ts
type A = { kind: "a"; val: number };
type B = { kind: "b"; val?: number };
declare const v: A | B;
if ("val" in v) {
  const n: number = v.val;   // TS2322: Type 'number | undefined' is not assignable to type 'number'
}
```

**Follow-up:** The tag `kind` is right there. Why would you ever use `in` over the tag?

**Detail worth adding:** You would not, where a discriminated tag exists — tag narrowing removes the whole member, value included, which is why discriminated unions are the preferred design. `in` is for unions that genuinely have no tag, and there it must be paired with a value test before use ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).

**Revise:** [[languages/14-typescript/07-narrowing-and-control-flow|Narrowing and Control Flow]].

</details>

### Predicates and assertion functions: believed absolutely
<!-- q: interview id="e952f4b4" level="intermediate" hot="1" -->

What does a type predicate promise, and what happens when the body does not prove it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A predicate `v is Pt`, or an assertion function `asserts v is Pt`, is believed absolutely: inside the branch, or after the call, the checker uses `Pt` with no further proof.
- Probed live: a predicate whose body only tests `typeof === "object"` compiled, and reading `v.x` as a `number` inside compiled too — the body proved nothing about `x`.
- The same for assertion functions: after `assertPt(v)`, `v.x` typed as `number` compiled on the strength of the signature alone.
- So a predicate your body does not prove is a manufactured lie with a type signature, worse than an assertion because it wears a guard's clothes.
- The defence is boring: the body must perform every check the signature claims, and tests must feed it the lying inputs.

```ts
interface Pt { x: number }
function isPt(v: unknown): v is Pt {
  return typeof v === "object" && v !== null;   // never checks x
}
declare const v: unknown;
if (isPt(v)) {
  const n: number = v.x;   // compiles — believed, not proved
}
```

**Follow-up:** When is a hand-written predicate the right tool at all?

**Detail worth adding:** When the check is real but the checker cannot express it — a structural test over `unknown` that inspects every claimed property, or a branded-value validation at a trust boundary. The signature then summarises a proof the body actually carries, which is the entire contract ([[languages/14-typescript/07-narrowing-and-control-flow|lesson 07]]).

**Revise:** [[languages/14-typescript/07-narrowing-and-control-flow|Narrowing and Control Flow]].

</details>

## Closed sets, decided aloud

### Discriminated unions against enums
<!-- q: interview id="7e8afedb" level="advanced" hot="1" -->

Closed set of directions: enum or literal union? Decide out loud.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Default to the literal union `"up" | "down"`: only those two strings are ever assignable, probed with `"left"` refused TS2322.
- No runtime object is emitted, no reverse mapping, nothing to leak: the union is erased entirely.
- Enums earn their place only when a runtime value is genuinely needed — a mapping object, iteration over members — and numeric enums carry the leak proved next.
- Discriminated unions extend the same idea from values to shapes: a `kind` tag plus per-member fields, narrowed exhaustively with a `never` default.
- State the deciding question aloud: "does anything at run time need to enumerate or look this up?" If no, union.

```ts
type Dir = "up" | "down";
const a: Dir = "up";        // compiles
const b: Dir = "left";      // TS2322: Type '"left"' is not assignable to type 'Dir'
```

**Follow-up:** A union of shapes grows to twelve members. What keeps the `switch` honest?

**Detail worth adding:** The exhaustive default: `const done: never = shape` in the `default` branch compiles only when every member is handled, and refuses naming the unhandled member when a thirteenth is added — the probe compiled clean with exactly two members covered ([[languages/14-typescript/06-unions-literals-and-null|lesson 06]]).

**Revise:** [[languages/14-typescript/08-arrays-tuples-and-enums|Arrays, Tuples and Enums]].

</details>

### The numeric enum leak
<!-- q: interview id="c3fd441f" level="intermediate" hot="1" -->

`let e: Dir = someNumber` compiles. Why, and why does literal `5` refuse?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Numeric enums are assignable from any `number` variable: the probe compiled `const d: Dir = n` for `declare const n: number`.
- Outsider literals refuse alone: `const e: Dir = 5` refused TS2322, `Type '5' is not assignable to type 'Dir'`, while members `0` and `1` pass.
- The leak is specific to variables: the checker cannot distinguish a number that came from the enum from one that did not, once both are `number`.
- String enums do not leak this way: the plain string `"up"` refused TS2322 against the string enum, admitting only its own members.
- That asymmetry is the practical argument for literal unions on closed data sets, decided in the previous answer.

```ts
enum Dir { Up, Down }
declare const n: number;
const d: Dir = n;     // compiles — the leak, variables only
const e: Dir = 5;     // TS2322: Type '5' is not assignable to type 'Dir'
```

**Follow-up:** Where does this leak actually bite in production code?

**Detail worth adding:** At arithmetic boundaries: directions, statuses and priorities computed as numbers — incremented, decremented, summed — flow into enum-typed slots unchecked, and the invalid value surfaces far from where it was manufactured. A literal union refuses the same flow at the assignment that creates it ([[languages/14-typescript/08-arrays-tuples-and-enums|lesson 08]]).

**Revise:** [[languages/14-typescript/08-arrays-tuples-and-enums|Arrays, Tuples and Enums]].

</details>

## Three verbs for a literal

### satisfies against as
<!-- q: interview id="024f0344" level="intermediate" hot="2" -->

`satisfies`, `as`, annotation — three ways to put a literal next to a shape. Distinguish them with one example.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `{host: "h", port: "8080"} satisfies {host: string, port: number}` refuses TS2322 at `port`: a string is not a number — the literal is checked, its own type kept when it passes.
- The same literal with `as` refuses differently, TS2352: neither type sufficiently overlaps, `Type 'string' is not comparable to type 'number'`.
- `as` asserts and replaces the type with no check; when the shapes overlap enough it compiles and checks nothing — that is its danger and its use.
- `satisfies` verifies and preserves; annotation replaces (next question); `as` trusts. Three verbs, chosen deliberately.
- The double cast `as unknown as T` removes even the overlap refusal — two assertions, zero evidence, from the caveats collection.

```ts
const cfg = { host: "h", port: "8080" } satisfies { host: string; port: number };
// TS2322: Type 'string' is not assignable to type 'number'
const bad = { host: "h", port: "8080" } as { host: string; port: number };
// TS2352: Conversion ... may be a mistake because neither type sufficiently overlaps
```

**Follow-up:** When is `as` the honest choice rather than a smell?

**Detail worth adding:** At a boundary where a guard has already proved the shape and the checker cannot express that proof — after narrowing, beside a comment naming the evidence. There `as` summarises a check that happened; everywhere else it replaces one ([[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]]).

**Revise:** [[languages/14-typescript/05-objects-interfaces-and-type-aliases|Objects, Interfaces and Type Aliases]].

</details>

### Annotation replaces, satisfies preserves
<!-- q: interview id="47a96fbb" level="intermediate" hot="1" -->

Same literal, two declarations. What type does the variable keep?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Annotation replaces: `const cfg: {host: string, port: number} = {host: "h" as const, port: 8080}` loses the literal `"h"` — assigning `cfg.host` to `"h"` refused TS2322, `Type 'string' is not assignable to type '"h"'`.
- `satisfies` preserves: the identical literal with `satisfies` kept `"h"`, and that assignment compiled clean in the same probe.
- The keys version bites harder: a `Record<string, string>` annotation widens `keyof typeof palette` to plain `string`, so `"green"` passed as a key; under `satisfies` the keys stay `"red" | "blue"` and `"green"` refused TS2322.
- Preservation matters exactly when later code derives types from the value — `keyof typeof`, discriminants, tables of routes.
- And width still follows mutability underneath: a plain object property widens to `string` unless `as const` fixes it, which is [[languages/14-typescript/03-basic-types-and-inference|lesson 03]]'s rule operating inside both verbs.

```ts
const palette = { red: "#f00", blue: "#00f" } satisfies Record<string, string>;
type Keys = keyof typeof palette;        // "red" | "blue"
const bad: Keys = "green";               // TS2322: Type '"green"' is not assignable to type '"red" | "blue"'
```

**Follow-up:** So always `satisfies`, never annotate?

**Detail worth adding:** No: annotation is the right verb when the declared shape is the contract and the literal's own type is noise — a function parameter, a class field, a return promise. `satisfies` is for values whose exact inferred type you intend to keep and reuse ([[languages/14-typescript/05-objects-interfaces-and-type-aliases|lesson 05]]).

**Revise:** [[languages/14-typescript/05-objects-interfaces-and-type-aliases|Objects, Interfaces and Type Aliases]].

</details>

## Tuples

### The tuple push slip-through
<!-- q: interview id="e1327b72" level="intermediate" hot="1" -->

A `[string, number]` tuple has length $2$. What happens when code pushes onto it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `push` accepts the union of element types, so `push("x")` and `push(2)` both compile on a length-2 tuple — probed clean — and the runtime array grows past its declared length.
- Reading the pushed slot refuses: `t[2]` refused TS2493, `Tuple type 'Pair' of length '2' has no element at index '2'`.
- Pushing a non-element refuses correctly: `push(true)` refused TS2345 against `string | number`.
- Tuples bind reads, not `push`: the signature was written for arrays and the tuple inherits it.
- Defence: `readonly [string, number]` refuses `push` outright, TS2339 in the probe — use it wherever length is a real invariant.

```ts
type Pair = [string, number];
declare const t: Pair;
t.push("x");                    // compiles — array grows anyway
t.push(2);                      // compiles
const third = t[2];             // TS2493: Tuple type 'Pair' of length '2' has no element at index '2'
t.push(true);                   // TS2345: Argument of type 'boolean' is not assignable to parameter of type 'string | number'
```

**Follow-up:** Labels on tuple elements — `lat` and `lon` — can code read `point.lat`?

**Detail worth adding:** No: labelled tuples document, indexes access. Reading `.lat` refused in the probes while `[0]` worked — labels exist for the human reading the type, not for the property access ([[languages/14-typescript/08-arrays-tuples-and-enums|lesson 08]]).

**Revise:** [[languages/14-typescript/08-arrays-tuples-and-enums|Arrays, Tuples and Enums]].

</details>

## Related

- [[languages/14-typescript/index|the TypeScript course]]
- [[languages/14-typescript/13-the-caveats-collected|The Caveats Collected]] — every lie above with its repro
- [[languages/14-typescript/interview/02-generics-and-advanced|Generics and Advanced]] — inference, variance, flags and emit
- [[languages/13-javascript/interview/index|JavaScript interview prep]] — the runtime round underneath
