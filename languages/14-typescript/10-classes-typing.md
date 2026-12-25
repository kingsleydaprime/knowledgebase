---
id: f2edbe01-14e5-418a-9a52-8be923c969eb
---

# Classes, Typed

**A typed class promises its fields and methods on every instance, and its private members are the one place TypeScript typing stops being structural and becomes nominal.**

## Before you start
<!-- bite: d5bd69ba-ef80-4710-9b60-c638eb73ca44 -->

You need [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] for structural shapes and JavaScript classes from [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] and [[languages/13-javascript/10-this-and-arrow-functions|10 — This and Arrow Functions]].

After this lesson you will be able to:

- type fields, methods and constructors, including parameter properties
- say which class modifiers exist only in the checker and which survive into JavaScript
- explain why a private field makes a class nominal, with the refused plain object
- use `implements` to hold a class to an interface without inheriting from it

## What a typed class is
<!-- bite: 4b155a55-42e6-4ae3-a472-254f40a93e84 -->

At run time a class is still the JavaScript constructor and prototype the [[languages/13-javascript/11-prototypes-and-inheritance|JavaScript course]] built. Typing adds a per-instance contract: these fields, of these kinds; these methods, with these signatures; this constructor, taking these arguments. The contract is checked at construction and at every use.

Most of the contract is structural, exactly like an interface describing the same instance. The exception is privacy: a class declaring a `private` field can only be satisfied by instances of that class, because no other value can carry the private origin. That single exception is where nominal typing enters an otherwise structural language, and it is worth meeting precisely.

## Think of it like this
<!-- bite: 46a68657-ee66-44c0-89fc-3e2bebea0840 -->

Think of a class type as a staff badge template printed by one office. Any contractor whose badge carries the printed fields can enter, whatever coat they wear, which is structural typing. But the badge also carries a private hologram only that office issues: a home-printed card matching every printed field still fails at the door for want of the hologram.

**Where the picture stops working.** A hologram is physical. The private-field requirement is a checker rule about declaration origin, checked only in typed code and invisible in the emitted JavaScript. Untyped callers sail past the door entirely, hologram or not, which [[languages/14-typescript/13-the-caveats-collected|lesson 13]] collects.

## Where we stopped
<!-- bite: ea1af3fc-3227-4ac3-9e2c-a8b96aece3b0 -->

`src/menu.ts` gains a `DishCard` class behind the dish data: public name and price, a private kitchen note, a constructor taking its fields, and an interface it implements for the menu printer.

## Terms used in this lesson
<!-- bite: 7eceb6ae-7a6c-406b-8146-57e84789d4ce -->

1. **Instance type**: An instance type is the shape of a value one class creates: its public fields and methods. A variable annotated with the class name holds instance values.
2. **Parameter property**: A parameter property is a constructor parameter that also declares a field, written `constructor(public price: number)`. One line declares and assigns.
3. **Access modifier**: An access modifier (`public`, `private`, `protected`) restricts use in checked code. `private` additionally makes the instance type nominal; all three are erased at run time.
4. **Nominal island**: A nominal island is a class with private members, where typing stops matching by shape and starts requiring that exact class origin. Everywhere else, matching is structural.
5. **`implements`**: `implements` asserts in checked code that a class satisfies an interface. It adds a compile-time check and emits nothing; it does not inherit behaviour.
6. **Abstract class**: An abstract class is a class that cannot be instantiated directly and whose abstract members subclasses must supply. The `abstract` keyword is erased like other modifiers.

## Step 1: fields and the constructor contract
<!-- bite: c104a348-009d-43c9-b8b1-6d7f84624b45 -->

Declare the instance shape and the construction promise together:

```ts
class DishCard {
  name: string;
  price: number;
  constructor(name: string, price: number) {
    this.name = name;
    this.price = price;
  }
}
```

The fields state the instance type. The constructor parameters state what creation accepts, and `new DishCard("Suya")` with the price missing refuses at the call. Field types without initialisers are exactly the strict-mode demand that every field be assigned: the checker will not invent a value for you.

## Step 2: parameter properties, erased honestly
<!-- bite: c3531fd6-5bba-4ed7-85f5-d368759c8b23 -->

The same class with parameter properties collapses the boilerplate:

```ts
class DishCard {
  constructor(public name: string, public price: number) {}
}
```

Each parameter declares its field, its type and its assignment in one stroke. [[languages/14-typescript/01-installing-and-setting-up-typescript|Lesson 01]]'s emit probe showed the pattern's other half: `public` survives as a normal field in JavaScript, while `private` (the probes' `y`) refused outside reads at compile time and leaves a plain field at run time unless the native `#field` syntax is used. The modifier is a checker rule; the field is real.

## Step 3: the nominal island, private fields
<!-- bite: d0b15cea-5fdc-4030-80aa-884cf3b9154a -->

Add one private member and structural matching ends:

```ts
class VaultDish {
  #secret = "recipe";
  name = "Suya";
}
const plain: VaultDish = { name: "Suya" };
```

The probe refused that assignment: property `#secret` is missing but required. A plain object with every public field still fails, because the private origin cannot be supplied by shape. Two classes with identical public shapes and different private fields are now incompatible with each other too. This is the one structural exception, and it is deliberate: privacy is a promise that only the class can keep.

## Step 4: `implements`, the checked promise
<!-- bite: 3e7ea220-1429-436f-b6ca-9012ec4786dc -->

Hold the class to an interface without inheriting anything:

```ts
interface Priced { price: number; label(): string; }
class DishCard implements Priced {
  constructor(public price: number) {}
  label(): string { return "dish"; }
}
```

Delete `label` and the class refuses at its declaration, not at a use site. `implements` emits nothing, unlike `extends`, and the instance remains structurally a `Priced` for any other consumer. Prefer it when the relationship is a contract consumers need, not shared behaviour.

## Step 5: abstract members and overrides
<!-- bite: 3d9065d6-6df6-423d-bd29-8506b87072d5 -->

An abstract class states members subclasses must supply, and refuses direct instantiation:

```ts
abstract class MenuItem {
  abstract price(): number;
}
class Special extends MenuItem {
  price(): number { return 1800; }
}
```

A subclass omitting `price()` refuses at its declaration. Overriding a concrete method with an incompatible signature refuses at the override. The checker treats the class hierarchy as promises all the way down, while the emitted JavaScript keeps only the prototype chain from [[languages/13-javascript/11-prototypes-and-inheritance|the JavaScript course]].

## Worked example 1: the plain object at the nominal door
<!-- bite: 14b6c332-934e-4dda-b588-1fb9b8aa0b6b -->

**What we know.** `VaultDish` has a public `name` and a private `#secret`. A candidate value is `{ name: "Suya" }`.

One step at a time. The public shape matches: `name` is a string as required. The private requirement asks for a `#secret` of VaultDish origin. The plain object has no declaration history at all. Refuse, naming the missing private property.

**Answer: refused despite a perfect public match.** The probes printed exactly that error for both the class-shape and isolated cases.

## Worked example 2: parameter properties, before and after emit
<!-- bite: 2a60f850-3260-4819-aebd-d4179daf2847 -->

**What we know.** `constructor(public x: number, private y: number)` on a class `Pt`, compiled with tsc.

One step at a time. The declaration combines parameter and field for both. Inside the class, both read freely. Outside, `p.x` reads as a number and compiles. `p.y` refuses: private, accessible only within the class. The emitted JavaScript (same family as [[languages/14-typescript/01-installing-and-setting-up-typescript|lesson 01]]'s probe) carries plain fields for both, because modifiers are erased.

**Answer: one line buys field, type and assignment; privacy is a checker rule over a real field.**

## Worked example 3: `implements` catching a missing method
<!-- bite: 5456169d-1bc6-4ff8-8bbc-d252b57e584b -->

**What we know.** `Priced` requires `price` and `label()`. A class declares `implements Priced` with only the field.

One step at a time. The checker lists the class's members against the interface's. `price` matches. `label` is absent. The declaration itself refuses, naming the missing member, before any instance exists.

**Answer: the contract is verified where it is claimed, which is the entire value of `implements` over a hopeful annotation later.**

## Seeing the picture
<!-- bite: 3115439d-b72a-4dc4-bda0-ca6b10bda158 -->

Look at the third verdict, the private-field class. That refusal is this lesson's nominal island, pictured beside the structural rules it interrupts.

![Structural typing in action: a Point needing x and y accepts a variable holding x, y and z, refuses the same object as a fresh literal, and refuses a plain object for a class with a private field.](images/ts-structural-vs-nominal.svg)

## The TypeScript in this lesson
<!-- bite: a0cc902f-6a62-474e-87c8-4173816b35c3 -->

1. `class DishCard { name: string; price: number; ... }` — fields state the instance type.
2. `constructor(public name: string, public price: number)` — parameter properties: field, type and assignment in one line.
3. `#secret` in a class — the private origin no plain object can supply; assignments of lookalikes refuse.
4. `class DishCard implements Priced` — a checked contract with an interface, emitting nothing.
5. `abstract price(): number;` — a member subclasses must supply, verified at their declarations.
6. `private y: number` read from outside — refused at compile time, a plain field at run time.

## Common pitfalls and traps
<!-- bite: f98e4b05-e252-4f7c-b5db-2eeb9d2ef1d2 -->

1. **Expecting `private` to hide fields at run time.** TypeScript modifiers are erased. Only native `#field` syntax is enforced by the runtime, and even that is enforced by the JavaScript engine, not the checker.
2. **Assigning lookalike objects to private-field classes.** The nominal island refuses them by design. Construct real instances or widen the target to an interface without privates.
3. **Forgetting field initialisation under strict mode.** Unassigned fields without initialisers are refused. Give every field a value, an initialiser, or an honest optional marker.
4. **Using `implements` for shared behaviour.** It asserts a contract and inherits nothing. Shared behaviour belongs in a base class (with `extends` at run time).
5. **Annotating instances with interfaces and expecting the nominal refusal.** An interface without privates accepts structural lookalikes on purpose. Choose the constraint you mean.
6. **Assuming abstract classes exist at run time as guards.** `abstract` is erased. `new` on the base class from untyped code still constructs it.

## Check your understanding
<!-- bite: 207b2165-a6b6-42ed-a872-7bfedc4fa01d -->

Try each one before you open the answer.

1. <!-- q: mcq id="4beed5a2" -->
   A plain object with all public fields of `VaultDish` is assigned where `VaultDish` is expected. The verdict:

   - [x] Refused: the private `#secret` origin cannot be supplied by shape
   - [ ] Compiles: matching is purely structural everywhere
   - [ ] Compiles, and gains a secret field
   - [ ] Refused only under exactOptionalPropertyTypes

   <details><summary>Answer</summary>

   Private fields make the class a nominal island. The probe refused the lookalike object naming the missing private property.

   </details>

2. <!-- q: exact id="7f5585c5" answer="2" -->
   `constructor(public x: number, private y: number)`: how many class fields does this one line declare?

   <details><summary>Answer</summary>

   Both parameters double as fields: x public, y private. Two fields from one constructor line.

   </details>

3. <!-- q: gap id="e91e68f7" answers="nothing" -->
   `implements` checks a class against an interface and emits ___.

   <details><summary>Answer</summary>

   Nothing: implements is a compile-time assertion erased from the output, unlike extends which shapes the prototype chain.

   </details>

4. <!-- q: open id="117d85aa" -->
   Which modifiers survive into emitted JavaScript, and what does that imply for privacy?

   <details><summary>Answer</summary>

   Model answer: None of public, private, protected or abstract survive; they are checker rules over plain fields. Privacy in TypeScript is compile-time discipline only. Genuine run-time hiding needs the native #field syntax.

   </details>

5. <!-- q: mcq id="aabf4d55" -->
   A subclass omits an abstract method. The refusal happens:

   - [x] At the subclass declaration, naming the missing member
   - [ ] At the first call to the missing method
   - [ ] Never: abstract members are optional guidance
   - [ ] At run time, when the method is invoked

   <details><summary>Answer</summary>

   Abstract members are promises verified at the subclass declaration. The class cannot compile until each abstract member is supplied.

   </details>

6. <!-- q: exact id="45c3df7d" answer="refused" -->
   Reading a `private` field from outside its class in checked code: compiles or refused?

   <details><summary>Answer</summary>

   The probes refused it with the private-access error. The field exists at run time, but checked code may not touch it.

   </details>

## Check your understanding: worked problems
<!-- bite: 5a52d576-4582-4428-9e0b-a24c0c69956d -->

Work each one before you open the answer, one operation per line.

1. <!-- q: mcq id="233d48e5" -->
   `class P implements Priced` declares the field but no `label()` method. The verdict:

   - [x] Refused at the class declaration
   - [ ] Compiles; label is optional at run time
   - [ ] Compiles until label is called
   - [ ] Refused only when an instance is created

   <details><summary>Answer</summary>

   implements verifies the contract at the declaration. The missing method refuses there, before any instance exists.

   </details>

2. <!-- q: gap id="ffd8a57e" answers="nominal" -->
   A class with a private field is the ___ island in an otherwise structural language.

   <details><summary>Answer</summary>

   Nominal: private members require that exact class origin, so shape alone no longer suffices.

   </details>

3. <!-- q: exact id="b2052e7e" answer="1" -->
   Parameter properties: `constructor(public a: string, b: number)`. How many fields are declared?

   <details><summary>Answer</summary>

   Only the parameter marked public doubles as a field. b is a plain constructor parameter: 1 field.

   </details>

4. <!-- q: exact id="ed27565d" answer="compiles" -->
   `Pt` is `{x: number}` through a class with no privates, assigned `{ x: 1, y: 2 }` via a variable. Compiles or refused?

   <details><summary>Answer</summary>

   Without private members the class type is structural, so width subtyping accepts the wider variable. Private members are the only nominal exception.

   </details>

## Practice — independent task
<!-- bite: 1109c642-2857-4dc9-9e6d-13f64179bd9a -->

Build the class, then test its doors:

1. Write `DishCard` with parameter properties, a private `#note`, and `implements Priced`. Compile clean, then fiddle: remove `label()`, then try assigning a plain lookalike object. Record both refusals.
2. Read the emitted JavaScript and mark where the modifiers vanished and where the private hash field remained real.
3. In your notes, state in one sentence each what `private` promises in checked code and what `#note` promises at run time.

**Done when** both refusals are recorded from your own compiler, the emitted file's erasures are marked, and your two one-sentence promises distinguish checker privacy from runtime privacy.

## Tradeoffs, limits and extensions
<!-- bite: f51a217f-bfa2-4b19-ac6d-03f017a252d4 -->

Typed classes buy per-instance contracts with the same structural flexibility as interfaces everywhere except the nominal island. The island is worth its cost when privacy is a real invariant: it converts encapsulation from convention into a checked property, at the price of refusing convenient lookalikes.

Parameter properties and `implements` are pure ergonomics over the same contract, and both vanish at emit. The discipline they encourage, declaring the whole shape in one visible place, is the lasting value.

## Your project so far
<!-- bite: 1a161885-b172-46b4-989f-c1fbd2d172a3 -->

```text
menu-card/
├── package.json
├── tsconfig.json
├── src/
│   ├── menu.ts              ← DishCard class with privates and implements
│   ├── orders.ts
│   └── prices.ts
└── dist/
    └── menu.js
```

## Before moving on
<!-- bite: 46d73f09-0091-41b8-ac2f-ef1768a4eb0c -->

**Done when** you can declare a typed class with parameter properties and an implements contract, explain the nominal island with the refused lookalike, and say which parts emit erases.

**Next:** [[languages/14-typescript/11-utility-types-and-mapped-types|11 — Utility Types and Mapped Types]]. It builds Partial, Required, Readonly and Record by hand as mapped types, then uses the built-ins knowingly.

## Related
<!-- bite: b7cafbae-c167-4d6e-b630-604222152418 -->

- - [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] — the runtime hierarchy under the typed contract.
- - [[languages/13-javascript/10-this-and-arrow-functions|10 — This and Arrow Functions]] — method `this`, which typed classes inherit unchanged.
- - [[languages/14-typescript/05-objects-interfaces-and-type-aliases|05 — Objects, Interfaces and Type Aliases]] — the structural shapes classes mostly are.

## About this lesson
<!-- bite: 0203f0b8-a8bf-4196-a023-ba2453c3fc07 -->

- **Level:** Intermediate. **Covers:** typed fields and constructors, parameter properties, access modifiers and their erasure, the private-field nominal island, implements, and abstract members.
- **Verified with tsc:** every compiles/refused claim in this lesson comes from that run (probes: cases/class_structural.ts and cases/class_private_err.ts refused the plain object with TS2741 naming #secret, cases5/erasable_param_prop.ts refused the outside private read while the public read compiled). TypeScript 5.9.3 from a local `node_modules/typescript` copy, Node v26.13.1 (`tsc --version` printed `Version 5.9.3`), scratch files in `/tmp/opencode/tsprobe/` run with `--strict --target es2022 --module esnext --moduleResolution bundler --noEmit --skipLibCheck` unless the lesson names another flag.
- *Source: [reference] — the TypeScript Handbook pages on classes, accessibility modifiers and parameter properties.*
