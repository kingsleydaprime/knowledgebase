---
id: 42b485a8-e68f-4f21-b731-d6d347b14e47
---

# Objects, Interfaces and Type Aliases

**An object type names the properties a value must carry, matched by structure: extras in a variable pass, extras in a fresh literal do not.**

## Before you start
<!-- bite: b53502b6-3149-463b-bc00-fd270a4f7996 -->

You need [[languages/14-typescript/03-basic-types-and-inference|03 — Basic Types and Inference]] and objects from [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] for what the runtime object is underneath.

After this lesson you will be able to:

- write an interface and a type alias for the same shape, and choose between them deliberately
- trace width subtyping and the excess property check on fresh literals, step by step
- use optional and readonly properties, and say what each refuses
- explain why `satisfies` checks a literal without taking its type away

## What an object type is
<!-- bite: d480b789-7bfa-4527-aef6-bfe365570bac -->

An object type is a written list of properties: this name, that kind, optional or required, writable or read-only. A value matches the type when it carries at least those properties with compatible kinds. That is structural typing: the checker compares shapes, never origins or class names.

Two syntaxes write the same list. An `interface` names a shape for merging and extension; a `type` alias names any type at all, including unions, which interfaces cannot express. For plain object shapes they are interchangeable at every use site; the differences that matter are declaration merging and expressiveness, and this lesson decides with cases.

## Think of it like this
<!-- bite: 4e50ed8e-7e8d-49c1-9edb-31b8846f2921 -->

Think of an object type as a luggage label template: name, weight limit, fragile mark. Any suitcase fitting the template may travel under it, whatever brand made the suitcase. A suitcase bought years ago under a different label still fits if its measurements match. But a suitcase packed fresh at the desk gets every item checked, including the tinned fish that was never on the template.

**Where the picture stops working.** Real templates do not check the contents of pockets already packed. The fresh-literal check does exactly that, which is why the same object passes through a variable and fails written inline. The template metaphor stops at that asymmetry, and the asymmetry is the lesson.

## Where we stopped
<!-- bite: 472aba23-1c5b-4a98-97bf-d16ab1e8ad6b -->

`src/menu.ts` dishes are loose literals still. Today a named `Dish` shape arrives, the dish list is annotated with it, and the first fresh-literal surprise is reproduced and then explained rather than worked around blindly.

## Terms used in this lesson
<!-- bite: 496dcd6d-7fe2-40d8-9b1b-b1e14105becc -->

1. **Structural typing**: Structural typing is matching by shape: a value fits a type when it carries the required properties with fitting kinds, regardless of where it was made. This is also called duck typing made checkable.
2. **Width subtyping**: Width subtyping is the rule that a value with extra properties still fits a narrower type, when it reaches the check through a variable. Wider shapes are subtypes of the shapes they contain.
3. **Excess property check**: The excess property check is the extra refusal applied to fresh object literals: properties the target type does not declare are refused, catching typos at the moment of writing.
4. **Interface**: An interface is a named object shape declaration that can be extended and merged with later declarations of the same name. It describes objects only.
5. **Type alias**: A type alias is a name for any type at all: objects, unions, primitives, functions. For object shapes it matches the interface exactly at use sites.
6. **`satisfies`**: `satisfies` checks a value against a type and keeps the value's own inferred type, the readable middle between annotating (which replaces the type) and asserting (which trusts without checking).

## Step 1: one shape, two syntaxes
<!-- bite: 17575e65-f0bd-4c14-8b77-4a4e91a529e9 -->

Write the dish shape both ways and confirm they accept identical values:

```ts
interface Dish {
  name: string;
  price: number;
  available: boolean;
}
type DishAlias = {
  name: string;
  price: number;
  available: boolean;
};
```

Everywhere a `Dish` is expected, a `DishAlias` is accepted and the reverse. Choose `interface` for shapes you expect to extend, and `type` whenever the right-hand side is not a plain object: a union, a function type, a tuple. [[languages/14-typescript/11-utility-types-and-mapped-types|Lesson 11]] builds the utilities over both without caring which wrote the shape.

## Step 2: width subtyping, with the variable first
<!-- bite: 9cacb05a-2c34-48ef-9e27-75f9bd4557a6 -->

Give a wide value a name before offering it where a `Dish` is expected:

```ts
const special = { name: "Suya", price: 1800, available: true, spicy: true };
const dish: Dish = special;
```

This compiles, and the probe run confirmed it. The variable carries the three required properties at the right kinds; the extra `spicy` is ignored by width subtyping. Nothing was lost: `special.spicy` still reads fine through the variable's own wider type.

## Step 3: the same object fresh, refused
<!-- bite: 1ae549b0-b8b1-469b-bd70-c927a6d6d76a -->

Now write the identical object inline, where a `Dish` is expected:

```ts
const dish2: Dish = { name: "Suya", price: 1800, available: true, spicy: true };
```

This refuses with the excess property error: `spicy` does not exist in type `Dish`. The asymmetry is deliberate. A pre-existing variable was made for its own reasons and merely happens to fit; a fresh literal was plainly written for this slot, so the checker audits its every property and catches the typo class (`prce` for `price`) at writing time.

**Done when** you can state both verdicts and the reason they differ, in one sentence each.

## Step 4: optional and readonly properties
<!-- bite: 31394b16-1896-4bc9-805d-1974fadb86da -->

Two modifiers refine the list. A question mark makes a property omittable; `readonly` forbids reassignment after creation:

```ts
interface DishCard {
  name: string;
  price: number;
  note?: string;
  readonly code: string;
}
```

A `DishCard` without `note` fits. Assigning `card.code = "X2"` refuses. Note the boundary exactOptionalPropertyTypes patrols in [[languages/14-typescript/15-tooling-emit-and-testing|lesson 15]]: without that flag, `note: undefined` fits an optional property; with it, only omission does.

## Step 5: `satisfies`, the check that keeps your type
<!-- bite: 429e0ab1-a9c9-4a3d-9b3f-77ce7f05293f -->

Annotating a literal replaces its type with the annotation. `satisfies` instead checks the literal against a type and keeps what inference found:

```ts
const config = { host: "localhost", port: 8080 } satisfies { host: string; port: number };
const portNumber: number = config.port;
```

`config` keeps its literal-inferred shape, per property kinds, while the checker guarantees the declared contract. Change `port` to a string and `satisfies` refuses, as the probes confirmed, while the literal's other properties stay yours to read precisely. Contrast `as`, which asserts a new type unchecked and refuses only when the shapes barely overlap: `{ port: "x" } as { port: number }` was refused by the probes for insufficient overlap, not accepted.

![Two ways to bring a config object next to a required shape: satisfies checks the literal and refuses it when port is a string instead of a number while keeping the literal type when it passes, and as replaces the type unchecked and is refused for this literal for insufficient overlap.](images/ts-satisfies-vs-as.svg)

## Worked example 1: the variable passes, the literal refuses
<!-- bite: b336ae8d-6132-4d99-ac5c-1be30f9b746f -->

**What we know.** `interface Dish` needs `name`, `price` and `available`. The wide object carries those three plus `spicy`.

Trace the variable route one step at a time. The variable's inferred type includes all four properties. The target needs three of them at matching kinds. Extra properties in a named value are permitted by width subtyping. Accept.

Trace the fresh route. The literal is written for a `Dish` slot, so the excess check audits every property against the list. `spicy` is not on the list. Refuse, naming `spicy`.

**Answer: same object, opposite verdicts, and the fresh-literal audit is why.**

## Worked example 2: choosing interface against alias
<!-- bite: 830d2c00-9549-413e-bf26-d5bd44b076c5 -->

**What we know.** Three needs: a dish shape to extend next month, a union of order shapes, and a function type for discounts.

One at a time. The extendable dish shape suits an `interface`, whose later declarations merge. The order union cannot be an interface at all, so it is a `type` alias. The discount function type is likewise a `type` alias, as [[languages/14-typescript/04-functions-typing|lesson 04]] wrote it.

**Answer: interface for extensible object shapes, alias for everything else, and either accepts the same values at use sites.**

## Worked example 3: `satisfies` keeps, annotation replaces
<!-- bite: fafe370f-d445-4435-aa1a-1dcbb1777d1e -->

**What we know.** `const c = { mode: "up" } satisfies { mode: string };` and its twin with `as const`.

Trace the `satisfies` line. The check against `{ mode: string }` passes, since `"up"` is a string. The kept type of `c.mode` is `string`, because the literal widened on its own. Trace the literal-context line, `{ mode: "up" } satisfies { mode: "up" | "down" }`: the check passes against the narrower contract and the kept type stays the literal `"up"`, as the probes asserted.

**Answer: satisfies preserves inference and adds a checked contract; annotation would have replaced the mode type with `string` in both cases.**

## Seeing the picture
<!-- bite: 9e030fdd-1a9f-47e1-8ebd-29f69f593db5 -->

Look at the three verdicts. The variable passes, the fresh literal refuses, and the private-field class refuses a plain object outright.

![Structural typing in action: a Point needing x and y accepts a variable holding x, y and z through width subtyping, refuses the same three properties written as a fresh literal for the extra z, and refuses a plain object for a class with a private field.](images/ts-structural-vs-nominal.svg)

## The TypeScript in this lesson
<!-- bite: 190bbf9b-ca30-45df-9d2b-0d40e0f49f42 -->

1. `interface Dish { name: string; price: number; available: boolean }` — a named shape, extensible by merging.
2. `type DishAlias = { ...same list... }` — identical acceptance at every use site; pick by extensibility and expressiveness.
3. `const dish: Dish = special;` — compiles by width subtyping: the variable's extra `spicy` is permitted.
4. `const dish2: Dish = { ..., spicy: true }` — refused: the excess property check audits fresh literals.
5. `note?: string` — omittable; `readonly code: string` — created once, reassignment refused.
6. `{ ... } satisfies { host: string; port: number }` — checked against the contract, literal type kept.

## Common pitfalls and traps
<!-- bite: 056f7c1d-1ae7-47e2-b528-7cc79138c545 -->

1. **Calling width subtyping a loophole and disabling it mentally.** Extra properties through variables are a feature: payloads carry more than one consumer needs. The fresh-literal audit is the guardrail.
2. **Fighting the excess check with a cast.** Routing the literal through a variable or an assertion hides the typo the check exists to catch. Fix the literal or widen the type honestly.
3. **Believing interfaces and aliases differ at use sites.** For object shapes they accept identical values. The real differences are merging and what each can express.
4. **Forgetting `readonly` is type-level only.** It refuses reassignment in checked code and evaporates at run time. Frozen data needs `Object.freeze` at run time.
5. **Reaching for `as` where `satisfies` was meant.** An assertion trusts; `satisfies` verifies and preserves. Annotation replaces. Three different verbs, choose deliberately.
6. **Assuming an optional property may hold `null`.** `note?: string` admits omission and, by default, explicit `undefined`. `null` needs to be written in the type ([[languages/14-typescript/06-unions-literals-and-null|lesson 06]]).

## Check your understanding
<!-- bite: 0d6e3ecc-2565-4531-b320-a13a57df7257 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6f4387af" -->
   A variable holding `{ name, price, available, spicy }` is assigned where a `Dish` is expected. The verdict:

   - [x] Compiles by width subtyping: extra properties through a variable are permitted
   - [ ] Refused for the extra `spicy`, exactly as a fresh literal would be
   - [ ] Compiles, and `spicy` is deleted from the variable
   - [ ] Refused unless `spicy` is first removed

   <details><summary>Answer</summary>

   Width subtyping permits extra properties in named values. The excess property check applies to fresh literals, not to pre-existing variables.

   </details>

2. <!-- q: exact id="14bcd392" answer="1" -->
   The fresh literal `{ name: "Suya", price: 1800, available: true, spicy: true }` where `Dish` is expected: how many excess-property errors?

   <details><summary>Answer</summary>

   One property, spicy, is not on the Dish list, so one excess property error names it.

   </details>

3. <!-- q: gap id="6b8a92b6" answers="property" -->
   The check that audits fresh literals property by property is called the excess ___ check.

   <details><summary>Answer</summary>

   Excess property check: it exists to catch typos like prce for price at the moment of writing.

   </details>

4. <!-- q: open id="30b9d886" -->
   When do you choose an interface over a type alias for an object shape, and when is the alias forced?

   <details><summary>Answer</summary>

   Model answer: Choose an interface when the shape should be extended or merged later; for plain object shapes acceptance is identical. The alias is forced for anything that is not an object shape: unions, function types, tuples and primitives.

   </details>

5. <!-- q: mcq id="011e2125" -->
   `{ mode: "up" } satisfies { mode: "up" | "down" }` keeps what type for `mode`?

   - [x] The literal `"up"`, the value's own inferred type
   - [ ] `"up" | "down"`, the satisfies type replacing it
   - [ ] `string`, widened by default
   - [ ] `unknown`, until read

   <details><summary>Answer</summary>

   satisfies checks against the contract and preserves the literal's inferred type. The probes asserted the kept literal type.

   </details>

6. <!-- q: exact id="0e375423" answer="0" -->
   A `DishCard` declares `readonly code: string`. After creation, how many assignments to `code` compile?

   <details><summary>Answer</summary>

   Readonly forbids reassignment in checked code, so zero assignments compile.

   </details>

## Check your understanding: worked problems
<!-- bite: c7acd1f2-c8b3-432d-a116-556dafe14176 -->

Work each one before you open the answer, one operation per line.

1. <!-- q: mcq id="d965c686" -->
   `const special = { ..., spicy: true }; const dish: Dish = special;` then `special.spicy` is read. Verdict:

   - [x] Compiles: the variable keeps its wider inferred type
   - [ ] Refused: the Dish assignment narrowed the variable
   - [ ] Compiles only inside the assignment line
   - [ ] Refused, because spicy was never declared

   <details><summary>Answer</summary>

   The assignment checks special against Dish; it does not change special's own type. Reading spicy through special remains legal.

   </details>

2. <!-- q: gap id="9d67eb3e" answers="typo" -->
   Routing a fresh literal through a temporary variable to dodge the excess check hides the ___ class it exists to catch.

   <details><summary>Answer</summary>

   Typo: the audit catches misspelled and unwanted properties at writing time; bypassing it spends that protection.

   </details>

3. <!-- q: exact id="4b3d8474" answer="1" -->
   A config satisfies `{ host: string; port: number }` but port is written `"8080"`. How many properties break the contract?

   <details><summary>Answer</summary>

   Host fits as a string; port as a string breaks the number promise. One broken property, and satisfies refuses the line.

   </details>

4. <!-- q: exact id="1a657d83" answer="refused" -->
   `{ host: "h", port: "x" } as { host: string; port: number }`: compiles or refused for insufficient overlap?

   <details><summary>Answer</summary>

   The probes refused this direct assertion: neither type sufficiently overlaps, so tsc suggests unknown first. Answer: refused.

   </details>

## Practice — independent task
<!-- bite: 068edcf4-cf2a-4591-8209-35fc3b22a87e -->

Reproduce the asymmetry yourself, in `src/menu.ts`:

1. Declare `Dish` and the wide `special` variable, assign it to a `Dish`, and compile. Then write the same object fresh and compile again, recording both verdicts.
2. Add `note?: string` and `readonly code: string` to a `DishCard`, construct one with and one without `note`, and try reassigning `code`.
3. Rewrite a config literal three ways, annotated, asserted with `as`, and with `satisfies`, breaking the port type in each, and record which mechanism refuses which way.

**Done when** both structural verdicts are reproduced and explained in your notes, the readonly refusal is seen, and your three-way comparison shows satisfies refusing what `as` spent or was itself refused for.

## Tradeoffs, limits and extensions
<!-- bite: da8a02ba-f6df-4d52-866e-5750a4e54bcc -->

Structural typing trades nominal safety for flexibility: anything with the right shape fits, which makes composing payloads effortless and makes intent invisible at a glance. The fresh-literal audit and `readonly` are the compensating guards, each buying back one class of accident.

Interfaces against aliases is a low-stakes choice with one sharp edge each way: merging can surprise you years later when two files extend one name, and aliases express what interfaces cannot. Pick per need, and let linters settle the rest of the style.

## Your project so far
<!-- bite: f91133a4-e7a9-44dc-b7ea-8130c862bb2e -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   └── menu.ts              ← Dish interface, wide special, fresh literal lesson
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 705b289a-2300-49c0-8d2c-0e6c49930300 -->

**Done when** you can reproduce the variable-passes, literal-refuses pair, state why they differ, and choose among annotation, `satisfies` and `as` with the refusal behaviour of each in mind.

**Next:** [[languages/14-typescript/06-unions-literals-and-null|06 — Unions, Literals and Null]]. It widens the shapes to alternatives, puts `null` and `undefined` under strict control, and prices `any` against `unknown` against `never` with code that errors.

## Related
<!-- bite: 6eefabb3-9abe-459f-8479-a0b4d9b2057c -->

- - [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] — the runtime objects these shapes describe.
- - [[languages/14-typescript/03-basic-types-and-inference|03 — Basic Types and Inference]] — widening inside object properties.
- - [[languages/14-typescript/10-classes-typing|10 — Classes, Typed]] — where private fields make typing nominal after all.

## About this lesson
<!-- bite: 07f7aa2f-893c-4fba-a60b-160e79f7cc41 -->

- **Level:** Beginner → Intermediate. **Covers:** structural typing, width subtyping, the excess property check on fresh literals, interfaces against aliases, optional and readonly properties, and satisfies against as.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/width_variable.ts compiled and cases/width_fresh.ts plus cases/width_fresh_var_arg.ts refused with TS2353, cases4/satisfies_bad_type.ts and cases3 as-assertions refused, cases5/sat_literal_ctx.ts asserted the kept literal). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on structural typing, interfaces, and the satisfies operator.*
