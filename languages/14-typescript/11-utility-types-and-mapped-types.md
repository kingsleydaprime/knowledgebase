---
id: ad095cfc-a256-4503-8b16-eac7126cadb2
---

# Utility Types and Mapped Types

**A mapped type builds a new shape by copying each key of an old one and transforming its modifiers or values, and the utility types are those copies with names.**

## Before you start
<!-- bite: bed52d9e-72cf-401d-9931-3b7b08172a7d -->

You need [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] and [[languages/14-typescript/09-generics|09 — Generics]] for type parameters. Conditional types wait in [[languages/14-typescript/12-conditional-types-and-infer|lesson 12]].

After this lesson you will be able to:

- build Partial by hand as a mapped type, one operation per line
- build Readonly and Required by flipping the two modifiers a mapped type controls
- use Pick, Omit and Record, and say what each keeps and drops
- state the shallowness of every utility: nested shapes are untouched

## What a mapped type is
<!-- bite: 2e618e08-3a59-4fc0-b062-3c19fded02ba -->

A mapped type takes an existing shape and, for each key in it, writes a new property. The copying is the mechanism: iterate `keyof Pt`, name each key `K`, and the new shape's property for `K` is written by transforming the old one. Add a question mark and every copied property becomes optional. Add `readonly` and every copied property becomes read-only.

The famous utilities are exactly these copies with the transformation chosen. `Partial` adds the question mark. `Required` removes it. `Readonly` adds the modifier. `Pick` copies a named subset of keys. `Omit` copies all but a named few. `Record` builds a shape from a union of keys and one value type. Knowing the copying removes the memorisation.

## Think of it like this
<!-- bite: a5290bfa-d494-40fe-9220-8f7d54597850 -->

Think of a mapped type as a photocopier with two knobs on the lid. Every page fed in is copied key by key, and the knobs decide what changes on the copy: one knob makes every line faint enough to be optional, the other seals every line read-only. The words on the copy are the original words, per key, in order. Nothing inside a nested paragraph is reworded.

**Where the picture stops working.** A copier knob affects the whole page uniformly, and so does a mapped type: every copied key gets the same modification. Types that need per-key judgement, such as making only `note` optional, are not one knob turn; they need a conditional inside the mapping, which [[languages/14-typescript/12-conditional-types-and-infer|lesson 12]]'s machinery supplies.

## Where we stopped
<!-- bite: af9ce3ad-d5ca-40ea-8a0e-0cb1c8aac9fc -->

`src/menu.ts` gains a draft dish shape that starts life partial and becomes required, plus a read-only published card, all built by hand first and then by the named utilities.

## Terms used in this lesson
<!-- bite: f94904fe-40ed-4da5-96f4-3d32499b9929 -->

1. **Mapped type**: A mapped type is a type built by iterating the keys of another type and writing one transformed property per key. It is the engine under the utility types.
2. `keyof`**: `keyof T` is the union of T's property names as literal types. Iterating it is how a mapped type visits every key.
3. **Homomorphic mapping**: A homomorphic mapping copies modifiers along with keys when it iterates `keyof T` directly. This is why `Partial` and friends preserve other traits per key.
4. **`Partial`**: `Partial<T>` is T with every property optional. Drafts, patches and partial updates are its home ground.
5. **`Required`**: `Required<T>` is T with optionality removed from every property. The probes refused `{}` where `Required` demanded the key.
6. **`Readonly`**: `Readonly<T>` makes every top-level property read-only. It is shallow: nested objects stay mutable.
7. **`Pick` and `Omit`**: `Pick<T, K>` copies only the named keys; `Omit<T, K>` copies every key except the named ones. Both are mapped copies over subsets.
8. **`Record`**: `Record<K, V>` builds a shape whose keys are exactly the union K, each holding a V. It is the typed dictionary constructor.

## Step 1: build Partial by hand, one line at a time
<!-- bite: 0841c070-0691-4737-87a1-69d33d769bb2 -->

Start from the point shape and copy it with the optional knob turned:

```ts
type Pt = { x: number; y: number };
type PartialPt = { [K in keyof Pt]?: Pt[K] };
const draft: PartialPt = { x: 1 };
```

Trace the construction one operation at a time. `keyof Pt` gives the key union `"x" | "y"`. The mapped clause visits `x` first: the new property is named `x`, made optional by the question mark, and typed `Pt["x"]`, which reads as `number`. Then `y` likewise: optional `number`. The resulting shape is `{ x?: number; y?: number }`, and `{ x: 1 }` fits it, as the probes compiled.

**Done when** you can write PartialPt from memory and narrate both keys through it.

## Step 2: Readonly and Required are the other knobs
<!-- bite: ad3b01eb-dc25-48d3-9942-6f1a7db313dd -->

The same clause, different modifiers. Prefix `readonly` and every copied property is sealed:

```ts
type SealedPt = { readonly [K in keyof Pt]: Pt[K] };
```

Remove optionality with the minus-question-mark modifier instead:

```ts
type SolidPt = { -readonly [K in keyof Pt]-?: Pt[K] };
```

The probes confirmed the built-in twins: `Readonly<Pt>` refused a property assignment with the read-only error, and `Required<{ x?: number }>` refused `{}` for the missing required key, while `Partial<Pt>` accepted the empty draft and read `x` back as `number | undefined`.

## Step 3: Pick and Omit copy subsets
<!-- bite: b7917545-1947-460c-bf63-ddbf01efba0b -->

Subset utilities restrict which keys the copy visits:

```ts
type Pt3 = { x: number; y: number; z: number };
type OnlyX = Pick<Pt3, "x">;
type NoZ = Omit<Pt3, "z">;
```

`Pick` copies exactly the named keys, here one. `Omit` copies every key except the named ones, here the point minus `z`. The probes compiled values of exactly those shapes. Both preserve the copied properties' types and modifiers, because the copying is homomorphic over the key set.

## Step 4: Record builds from a key union
<!-- bite: 940911d5-c167-4ee5-bd73-2c05fa6bd6af -->

`Record` runs the machine backwards: keys first, one value type for all:

```ts
type MenuPrices = Record<"jollof" | "suya", number>;
const prices: MenuPrices = { jollof: 1500, suya: 1800 };
```

Every key in the union must be present, and no others may be added fresh. The probes accepted this exact shape. [[languages/14-typescript/08-arrays-tuples-and-enums|Lesson 08]]'s caveat rides along: reading `prices["kebab"]` through the bracket signature that `Record` creates compiles under default flags and yields `number`, even for absent keys. The flag that fixes it waits in [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]].

## Step 5: shallowness, stated plainly
<!-- bite: 248ea01e-ddbb-4f9d-a6a9-e3b6ded905db -->

Every utility here touches the top level only. `Readonly` on a config whose `inner` is an object seals the `inner` assignment and leaves `inner.x` writable, which the probes ran both ways: the outer refused, the inner mutation compiled. `Partial` likewise makes only top-level keys optional; a nested required shape stays required inside.

When depth is needed, apply the utility at each level deliberately, or write the mapped type with a recursive conditional ([[languages/14-typescript/12-conditional-types-and-infer|lesson 12]]). The shallowness is not a bug; it is the knob metaphor keeping its promise.

## Worked example 1: PartialPt under the copier
<!-- bite: 5102a8fe-d649-4718-a67e-87cabd28c3e2 -->

**What we know.** `Pt` is `{ x: number; y: number }` and the mapped type adds `?` per key.

One operation at a time. Step one: `keyof Pt` is `"x" | "y"`. Step two: take key `x`, write property `x`, value type `Pt["x"]` which is `number`, optional by the added mark. Step three: take key `y`, likewise, `number` optional. Result: `{ x?: number; y?: number }`.

**Answer: both keys optional numbers, which is exactly `Partial<Pt>`.** The probes compiled the draft `{ x: 1 }` against the hand-built and the built-in forms.

## Worked example 2: Required refusing the empty draft
<!-- bite: 8756d66d-9747-448f-9bf7-b18ed55f140e -->

**What we know.** `Required<{ x?: number }>` and the value `{}`.

One operation at a time. `Required` copies key `x` and strips its optionality. The target shape now demands `x: number`. The value `{}` supplies no `x`. Refuse, naming the missing property, as the probe printed.

**Answer: refused for the missing key. Partial accepted the same empty object in the opposite direction, which is why drafts are Partial and publications are Required.**

## Worked example 3: Readonly sealing one level deep
<!-- bite: c565407d-e603-4b39-b3e3-df407db63b60 -->

**What we know.** `Cfg` is `{ readonly inner: { x: number } }` after `Readonly` is applied, and two assignments are attempted.

One at a time. Assigning `c.inner = { x: 2 }` refuses with the read-only property error, probed. Assigning `c.inner.x = 2` compiles, probed, because only the top level was sealed.

**Answer: outer refused, inner mutation accepted. Depth is the caller's deliberate choice, level by level.**

## Seeing the picture
<!-- bite: 988ffd01-e0a5-45be-b335-fc568b276128 -->

Look at the middle two boxes. Copying keys, then reading each value type, is the entire mechanism; the modifiers are the last step.

![A mapped type built one operation per line: start from a point with x and y, copy each key, read the value type per key, then make every key optional for Partial or read-only for Readonly.](images/ts-mapped-types.svg)

## The TypeScript in this lesson
<!-- bite: 26a99db1-a598-4909-9870-eb8eaefe99f8 -->

1. `{ [K in keyof Pt]?: Pt[K] }` — Partial by hand: copy each key, optionalise it, keep its value type.
2. `{ readonly [K in keyof Pt]: Pt[K] }` — Readonly by hand: the modifier knob, top level only.
3. `{ -readonly [K in keyof Pt]-?: Pt[K] }` — Required and unsealed: both knobs turned the other way.
4. `Pick<Pt, "x">` and `Omit<Pt, "z">` — subset copies, preserving copied types and modifiers.
5. `Record<"jollof" | "suya", number>` — a shape built from the key union, every key required.
6. `keyof Pt` gives `"x" | "y"` — the iteration list every mapped type walks.

## Common pitfalls and traps
<!-- bite: f383c9f1-c55c-475e-bad0-78f7e6a7e2c1 -->

1. **Expecting Partial to reach nested shapes.** It optionalises the top-level keys only. A nested required object stays required inside a partial draft.
2. **Memorising utilities as magic.** Each is one mapped clause: subset, value transform, modifier knobs. Build the hand version once and the names become labels, not spells.
3. **Applying Readonly, then mutating nested objects happily.** The seal is one level deep by construction. Freeze or type each level you mean to seal.
4. **Reading absent Record keys as guaranteed values.** Under default flags the read types as the value type even for missing keys. [[languages/14-typescript/15-tooling-emit-and-testing|Lesson 15]]'s flag is the fix.
5. **Forgetting homomorphic copying preserves modifiers.** A mapped copy over `keyof T` carries existing `readonly` and `?` marks unless the clause overrides them. Read the clause, not the intention.
6. **Using Omit to remove a key and expecting an error elsewhere.** Shapes are structural: consumers of the narrower shape simply never see the key. That silence is by design.

## Check your understanding
<!-- bite: e3bf9627-0f8b-43ed-86dc-e34e6caf62b2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d6895d6a" -->
   `{ [K in keyof Pt]?: Pt[K] }` where Pt is `{ x: number; y: number }` builds:

   - [x] `{ x?: number; y?: number }`
   - [ ] `{ x: number; y: number }` unchanged
   - [ ] `Record<"x" | "y", Pt>`
   - [ ] A union of the two property types

   <details><summary>Answer</summary>

   The clause visits both keys, keeps each value type, and adds optionality. That is Partial built by hand.

   </details>

2. <!-- q: exact id="d022bb8a" answer="refused" -->
   `Required<Pt>` applied to `{ x?: number }`, given `{}`: compiles or refused?

   <details><summary>Answer</summary>

   Required strips optionality, so x is demanded and the empty object lacks it. The probe refused naming the missing key.

   </details>

3. <!-- q: gap id="c2604810" answers="top" -->
   `Readonly<T>` seals the ___ level only; nested objects stay mutable.

   <details><summary>Answer</summary>

   Top: the copy adds readonly per copied key, and copying stops there. Depth is applied deliberately, level by level.

   </details>

4. <!-- q: open id="f63a24e2" -->
   In one sentence each: what do Pick and Omit copy, and what does Record start from?

   <details><summary>Answer</summary>

   Model answer: Pick copies exactly the named keys of T; Omit copies every key except the named ones. Record starts from a key union and one value type, building the shape wholesale.

   </details>

5. <!-- q: mcq id="f87db51c" -->
   `Partial<Pt>` read back: `draft.x` where x was optional. Its type:

   - [x] `number | undefined`
   - [ ] `number`
   - [ ] `unknown`
   - [ ] Refused to read at all

   <details><summary>Answer</summary>

   An optional property may be absent, so the read yields number or undefined. The probes read it back exactly that way.

   </details>

6. <!-- q: exact id="8dc874a6" answer="1" -->
   `Pick<Pt3, "x">` where Pt3 has keys x, y, z. How many properties in the result?

   <details><summary>Answer</summary>

   Pick copies the named subset only: one key, x. One property.

   </details>

## Check your understanding: worked problems
<!-- bite: 560a5b54-4c4f-494e-80db-485828b3342c -->

Work each one before you open the answer, one operation per line.

1. <!-- q: exact id="f03f1beb" answer="2" -->
   `Record<"jollof" | "suya", number>` requires exactly which keys to be present?

   <details><summary>Answer</summary>

   The key union has two members, and Record demands each present with a number. Two keys.

   </details>

2. <!-- q: mcq id="0fe39491" -->
   `Readonly<Cfg>` then `cfg.inner.x = 2` where inner is a nested object. Verdict:

   - [x] Compiles: readonly seals only the top level
   - [ ] Refused: readonly is deep
   - [ ] Refused only if inner was also readonly
   - [ ] Compiles, and inner.x becomes readonly too

   <details><summary>Answer</summary>

   The seal stops at the copied level. The probes accepted the inner mutation and refused the outer assignment.

   </details>

3. <!-- q: gap id="d33ec58a" answers="copies|preserves" -->
   A homomorphic mapped type iterates `keyof T` and thereby ___ the source modifiers unless overridden.

   <details><summary>Answer</summary>

   Copies: homomorphic mapping carries readonly and optional marks along, which the clause can then remove or add.

   </details>

4. <!-- q: exact id="69a1476c" answer="2" -->
   `Omit<Pt3, "z">` keeps x and y. How many keys survive?

   <details><summary>Answer</summary>

   Three keys minus the omitted z leaves two: x and y.

   </details>

## Practice — independent task
<!-- bite: b6e9292c-323a-4f89-8edf-82c47a1ffc53 -->

Build each utility by hand once, then use the name:

1. Write Partial, Readonly and Required as mapped clauses over `Pt`, and compile a draft, a sealed point and a solid point against each.
2. Apply `Readonly` to a nested config and run both assignment attempts from worked example 3, recording which refuses.
3. Build `MenuPrices` with Record, forget the `suya` key, and record the refusal; then read a missing key under default flags and record the too-trusting type.

**Done when** your three hand-built utilities compile against their probe values, the nested Readonly pair shows outer-refused and inner-accepted, and the Record missing-key read is recorded as a caveat for [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]].

## Tradeoffs, limits and extensions
<!-- bite: ab7aefd2-e14f-48ed-8280-a25e38335804 -->

Mapped types trade a clause of mechanism for a family of shapes derived from one source of truth: change `Pt` once and every derived shape follows. The cost is indirection at read time, where an error names the mapped result and the reader must unfold the clause mentally.

Shallowness is the standing trade. One-level transforms cover drafts, publications and seals honestly; deep transforms need recursion ([[languages/14-typescript/12-conditional-types-and-infer|lesson 12]]) and should be written only when the depth is a real domain rule, not a reflex.

## Your project so far
<!-- bite: ac34c6f4-f14e-48d6-84da-d78392e45782 -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts              ← DishCard, draft Partial shapes, MenuPrices Record
│   ├── orders.ts
│   └── prices.ts
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 36c2c501-2746-4ecd-a023-eb587bdffb90 -->

**Done when** you can build Partial, Readonly, Required, Pick, Omit and Record from the one mapped clause, narrate the copying key by key, and state the shallowness limit with its probe.

**Next:** [[languages/14-typescript/12-conditional-types-and-infer|12 — Conditional Types and infer]]. It settles type variables by matching patterns instead of arguments, distributing over unions on the way.

## Related
<!-- bite: 5d062b75-8834-4542-a829-3c9600c37db2 -->

- - [[languages/14-typescript/09-generics|09 — Generics]] — type parameters settled by argument, before patterns settle them.
- - [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] — the shapes being copied.
- - [[languages/14-typescript/13-the-caveats-collected|13 — The Caveats, Collected]] — Record reads and shallow seals reappear as repros.

## About this lesson
<!-- bite: 36689896-6a4e-4c9d-b3dd-8ec01667f4a8 -->

- **Level:** Intermediate → Advanced. **Covers:** mapped types built operation by operation, the modifier knobs, Pick and Omit subsets, Record construction, and the shallowness of every utility.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/mapped.ts compiled the hand-built Partial, cases7/partial_utility.ts, required_utility.ts, readonly_util_mut.ts, pick_omit.ts and record_missing_read.ts gave the utility verdicts quoted). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on mapped types and utility types.*
