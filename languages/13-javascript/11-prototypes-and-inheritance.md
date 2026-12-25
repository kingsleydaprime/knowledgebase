---
id: 911718e0-926a-44ab-bc1d-80d8b7b82fa0
---

# Prototypes and Inheritance

**Lookup walks a chain — object, prototype, prototype's prototype, to null — so JavaScript inheritance delegates instead of copying.**

## Before you start
<!-- bite: f8054cd6-17a3-46a9-9735-0981a3b8aa49 -->

You should be able to explain method-call `this` from [[languages/13-javascript/10-this-and-arrow-functions|10 — this and Arrow Functions]] and own-versus-inherited questions from [[languages/13-javascript/07-objects-and-references|07 — Objects and References]]. This lesson traces one lookup hop by hop, with `Object.getPrototypeOf` as the measuring tool.

After this lesson you will be able to:

1. Trace any property lookup through the chain, hop by hop, including where it ends.
2. Explain `instanceof` as a chain question, and name its two failure modes.
3. Build inheritance deliberately with `Object.create`, and mutate a prototype knowing every instance will see it.

## What the prototype chain is
<!-- bite: bbe31318-1003-4bd7-8b81-375c21941896 -->

How does an object answer for a method it does not own — `dog.speak()` when `dog` was only ever given a name? JavaScript objects carry a hidden link to another object, their prototype. A property read checks the object first; if the property is not there, the lookup follows the link and checks the prototype; then that object's prototype; until the chain ends at `null` and the answer is `undefined`. Inheritance is this walk. There is no copied class template inside each instance: there is one shared prototype object per family, and every instance walks to it.

## Think of it like this
<!-- bite: 3f74bdf2-8242-4d78-886e-156e1dcc8ab5 -->

Think of families sharing one big fridge. Your own shelf is checked first — the `name` on your bottle. Not there? You check the shared family shelf above, where the household's `speak` recipe lives. Not there either? The landlord's top shelf, `Object.prototype`, holds the oldest utensils. And if it is on none of them, the answer is the empty shelf: `undefined`, not an error.

**Where the picture stops working.** A fridge shelf does not change when a cousin visits. A prototype is a live object: editing `Animal.prototype.speak` tonight changes what every animal cooked tomorrow already said. Shared inheritance means shared mutation, which is the power and the hazard in one.

## Where we stopped
<!-- bite: 34b57100-f884-4ef9-9b8e-8b92bbfa11de -->

`js-lab` holds files through `10-this.mjs`. This lesson adds `11-prototypes.mjs`.

## Terms used in this lesson
<!-- bite: 9211d032-6767-4adb-a37d-7f34aed9140f -->

1. **Prototype**: This is the object an object's lookup delegates to. Every ordinary object has one, or `null` at the end of the chain.
2. **Prototype chain**: This is the sequence followed by lookup: object, its prototype, that prototype's prototype, up to `null`.
3. **Own property**: This is a property stored in the box itself. `Object.hasOwn` tests for these; inherited ones are not own.
4. **Constructor function**: This is a function meant to be called with `new`, whose `prototype` property becomes the fresh instance's prototype. [[languages/13-javascript/12-classes|Lesson 12]]'s `class` builds on it.
5. **instanceof**: This is the operator asking whether a constructor's `prototype` appears anywhere in the object's chain.
6. **Shadowing**: This is creating an own property with the same name as an inherited one. Lookup finds the own one first and never reaches the prototype's.

## Step 1: the lookup, traced hop by hop
<!-- bite: 179381a2-db9e-4d46-bbc5-1f110061d7c6 -->

```js
function Animal(name) { this.name = name; }
Animal.prototype.speak = function () { return `${this.name} speaks`; };
const dog = new Animal("Doggo");

console.log(dog.speak());
console.log("own speak?", Object.hasOwn(dog, "speak"));
console.log("proto speak?", Object.hasOwn(Animal.prototype, "speak"));
console.log(Object.getPrototypeOf(dog) === Animal.prototype);
```

```text
Doggo speaks
own speak? false
proto speak? true
true
```

The trace these four lines belong to:

1. `dog.speak` — check `dog` itself: own property `name` only. No `speak`.
2. Follow the link: `Animal.prototype` **does** own `speak`. Found. The call runs with `this` bound to `dog` ([[languages/13-javascript/10-this-and-arrow-functions|lesson 10]]'s method rule), so it reads `Doggo`.

(`dog.__proto__` also reads the same link in Node while writing, but it is a legacy accessor; `Object.getPrototypeOf` is the tool this course prints.)

**Done when** you can narrate hops 1 and 2 for `speak`, naming who owns what.

## Step 2: the whole chain to null
<!-- bite: de4a4bc2-be09-49b5-af2c-97b194952ea1 -->

```js
const chain = [];
let cur = dog;
while (cur !== null) {
  chain.push(cur === dog ? "dog" : cur === Animal.prototype ? "Animal.prototype" : "Object.prototype");
  cur = Object.getPrototypeOf(cur);
}
console.log(chain);
console.log(Object.getPrototypeOf(Object.prototype));
```

```text
[ 'dog', 'Animal.prototype', 'Object.prototype' ]
null
```

Three hops end the walk: instance, family prototype, `Object.prototype`, then `null`. A property found nowhere returns `undefined` after the last hop. Arrays walk the same shape with `Array.prototype` inserted: measured in writing — `Object.getPrototypeOf([]) === Array.prototype` true, and `Array.prototype`'s prototype is `Object.prototype`.

**Done when** you can write the chain for a fresh array and say where its `push` is found (on `Array.prototype`, hop 1).

## Seeing the chain
<!-- bite: afb0f112-0070-4b91-9268-99088446107b -->

![The prototype chain walked hop by hop: the dog object owns only a name, Animal prototype holds the speak method, then Object prototype, then null ends the lookup](images/js-prototype-chain.svg)

## Step 3: shadowing, deleting, and shared mutation
<!-- bite: f45c1005-dc74-47ae-824c-65812f17f243 -->

```js
dog.speak = () => "own speak";
console.log(dog.speak());
delete dog.speak;
console.log(dog.speak());

Animal.prototype.speak = function () { return `${this.name} speaks louder`; };
console.log(dog.speak());
```

```text
own speak
Doggo speaks
Doggo speaks louder
```

Assigning `dog.speak` creates an own property that shadows the prototype's for this instance only. Deleting the own property unshades the prototype's, which is found again. Then editing the prototype itself changes the answer for `dog` — and for every other `Animal` instance — because there was only ever one `speak` to edit, stored once, shared by all.

**Done when** you can distinguish the two edits (own shadow versus prototype edit) by who else observes each.

## Worked example 1: Object.create builds the link directly
<!-- bite: 80e6ba52-5fda-4c87-be34-016a73de3288 -->

```js
const base = {
  kind: "being",
  greet() { return `hi ${this.name}`; },
};
const child = Object.create(base);
child.name = "Child";
console.log(child.greet(), child.kind);
console.log(Object.getPrototypeOf(child) === base);
```

```text
hi Child being
true
```

`Object.create(base)` makes a fresh empty object whose prototype is `base`, skipping constructors entirely. `child` owns only `name`; `greet` and `kind` are found one hop up, and `greet` still binds `this` to `child` because the call was `child.greet()`. Delegation without ceremony — this is also how null-prototype dictionaries from [[languages/13-javascript/07-objects-and-references|lesson 07]] are built, with `Object.create(null)` ending the chain immediately.

**Answer:** the link is the inheritance. Constructors are one way to manufacture it; `Object.create` states it plainly.

## Worked example 2: instanceof is a chain question with two failure modes
<!-- bite: 69fcf8d5-41e9-4a41-aae1-2e9d2b1803f3 -->

```js
console.log(dog instanceof Animal);
console.log(dog instanceof Object);

const fake = Object.create(Animal.prototype);
console.log(fake instanceof Animal, Object.hasOwn(fake, "name"));

function Foo() {}
const f1 = new Foo();
Foo.prototype = {};
console.log(f1 instanceof Foo);
console.log(new Foo() instanceof Foo);
```

```text
true
true
true false
false
true
```

## Worked example 2: instanceof: the two failure modes
<!-- bite: a8a73c1e-a5cb-432a-9ae2-aa58b03ebcf2 -->

`instanceof X` asks one question: does `X.prototype` appear in this object's chain? `dog` passes for both `Animal` and `Object`. The forged `fake` passes `instanceof Animal` while owning no `name` at all — the operator checks the chain, not whether the constructor ever ran. Failure mode one: replace `Foo.prototype` with a new object, and older instances (chained to the old prototype box) stop being `instanceof Foo`, while new ones pass. Failure mode two, measured with the `vm` module in writing: an array created in another realm of the same Node process is not `instanceof` this realm's `Array`, though `Array.isArray` correctly says true. Cross-realm data — iframes in browsers, `vm` contexts in Node — breaks `instanceof` while the dedicated `isArray` check survives.

**Answer:** use `instanceof` for same-realm family questions; use `Array.isArray` and kind checks across realms; and never reassign a constructor's `prototype` expecting old instances to follow.

## Worked example 3: mutation through the prototype is shared, assignment is not
<!-- bite: 7411c47e-ef46-404b-b654-54f4196ee454 -->

```js
const shared = { count: 0 };
const a1 = Object.create(shared);
const a2 = Object.create(shared);
a1.count++;
console.log(a1.count, a2.count, shared.count);
console.log(Object.hasOwn(a1, "count"));
```

```text
1 0 0
true
```

`a1.count++` reads the inherited `0`, adds one, and **assigns an own property** on `a1` holding `1`. `a2` and the prototype still read `0`. Compound assignment shadows; it does not write through. Contrast Step 3: editing `Animal.prototype.speak` itself (a write to the prototype box) is seen by every instance. The rule for predicting: writes land on the object named on the left of the dot when a property is assigned; reads climb the chain.

**Answer:** `obj.prop = v` always writes on `obj`. Only writing on the prototype object itself shares.

## Step 4: classes are this machinery with names
<!-- bite: 7611a3e1-25e4-474a-8c96-0e58785513d1 -->

[[languages/13-javascript/12-classes|Lesson 12]]'s `class` syntax manufactures exactly the links traced here, with `extends` writing the prototype-to-prototype hop. The honest summary, proved there by measuring both shapes: classes are a named notation over constructors, prototypes and `new`, adding private fields and a compulsory `new`. Nothing in the chain changes.

**Done when** you can predict `Object.getPrototypeOf(new Square())` in [[languages/13-javascript/12-classes|lesson 12]]'s terms before that lesson: instance, then the class's prototype.

## The JavaScript in this lesson
<!-- bite: 0472a39a-1ed0-43bd-99ab-8d0d1fd3542e -->

1. **`Object.getPrototypeOf(obj)`**: This returns the object's prototype link, or `null` at the chain's end. It is the measuring tool for every trace in this lesson.
2. **`Constructor.prototype`**: This is the object fresh instances link to. Methods stored here are shared by all instances and found at hop 1.
3. **`obj instanceof Constructor`**: This tests whether `Constructor.prototype` appears in `obj`'s chain. It proves nothing about the constructor having run.
4. **`Object.create(proto)`**: This makes a fresh object with the given prototype directly — `null` for a dictionary with no chain at all.
5. **`Object.hasOwn(obj, key)`**: This separates own properties from inherited ones, the distinction the `in` operator hides.
6. **`delete obj.prop`**: This removes an own property only, unshadowing any inherited one beneath it. It never edits the prototype.

## Common pitfalls and traps
<!-- bite: f80ebce7-0cfe-4a2f-8cc0-4744a402737d -->

1. **Believing instances copy methods.** They do not; one prototype box holds each method, shared by the family. Editing it edits everyone's behaviour at once.
2. **Confusing shadowing with editing.** `dog.speak = ...` affects one instance. `Animal.prototype.speak = ...` affects all. The left-hand object decides.
3. **Trusting `instanceof` across realms or after prototype replacement.** Both failure modes were measured above. `Array.isArray` does not have the realm problem.
4. **Reading `in` as ownership.** `"toString" in {}` is true through the chain. Use `Object.hasOwn` for ownness.
5. **Mutating a prototype's primitive by compound assignment on an instance.** `a1.count++` creates an own shadow; the prototype's `count` is untouched. Shared mutable state on a prototype needs an object value mutated in place, knowingly.
6. **Polluting the shared top shelf.** Adding properties to `Object.prototype` changes every object's lookup — including objects made by other code. Never write there; [[languages/13-javascript/19-json-and-data-caveats|lesson 19]] returns to the merge version of this trap.

## Check your understanding
<!-- bite: f5d1b56f-ae7d-4484-9d17-466aa9b068fb -->

Try each one before you open the answer.

1. <!-- q: mcq id="a3cf8302" -->
   `dog.speak()` finds `speak` where, the first time?

   - [ ] On `dog` itself
   - [x] On `Animal.prototype`, one hop up
   - [ ] On `Object.prototype`
   - [ ] It is copied into `dog` at construction

   <details><summary>Answer</summary>

   On `Animal.prototype`. `dog` owns only `name`; the first hop finds `speak`, measured in Step 1.

   </details>

2. <!-- q: mcq id="dc44f925" -->
   What does `Object.getPrototypeOf(Object.prototype)` return?

   - [ ] undefined
   - [x] null
   - [ ] Object.prototype itself
   - [ ] It throws

   <details><summary>Answer</summary>

   `null`. The chain ends there, which is why a missing property anywhere ends as `undefined` after the last hop.

   </details>

3. <!-- q: exact id="ac020075" answer="true" -->
   Predict: `Object.create(Animal.prototype) instanceof Animal`.

   <details><summary>Answer</summary>

   `true`. `instanceof` only asks whether `Animal.prototype` is in the chain — the constructor never ran (Worked example 2).

   </details>

4. <!-- q: gap id="daae9c5c" answers="own" -->
   Assigning `dog.speak = ...` creates an ___ property that shadows the prototype's for that instance.

   <details><summary>Answer</summary>

   Own. The write lands on the object left of the dot; deleting it unshadows the prototype's method.

   </details>

5. <!-- q: mcq id="9010492c" -->
   After `Foo.prototype = {}`, an instance made before the reassignment reports `instanceof Foo` as:

   - [ ] true, following its constructor
   - [x] false, because its chain holds the old prototype box
   - [ ] It throws
   - [ ] true, because instanceof checks the name

   <details><summary>Answer</summary>

   `false`, measured in Worked example 2. New instances chain to the new box and pass; old ones keep the old box forever.

   </details>

6. <!-- q: open id="2b96014e" -->
   Editing `Animal.prototype.speak` changes every animal's call, while `a1.count++` leaves the prototype's count at 0. State the one rule that predicts both.

   <details><summary>Answer</summary>

   Assignment writes on the object named left of the dot, always. Writing on the prototype box itself is therefore shared by every instance reading through it; writing on an instance makes (or updates) only that instance's own property, which then shadows the inherited value for it alone.

   </details>

## Check your understanding: worked problems
<!-- bite: 6c54c374-6cf3-41af-8aeb-b64ccf0f5edc -->

Work each one before you open the answer.

1. <!-- q: exact id="ad109c59" answer="3" -->
   Predict the hop count: from `dog` to `null` in `dog`'s chain, how many `Object.getPrototypeOf` steps reach `null`?

   <details><summary>Answer</summary>

   `3` steps: to `Animal.prototype`, to `Object.prototype`, to `null` — the picture counts 4 boxes and 3 hops.

   </details>

2. <!-- q: mcq id="10df1b4a" -->
   Predict: `const child = Object.create({ kind: "being" }); child.kind` gives:

   - [ ] undefined
   - [x] "being", found one hop up
   - [ ] It throws, kind was never set on child

   <details><summary>Answer</summary>

   `"being"`. Reads climb; only writes stay home. Measured in Worked example 1.

   </details>

3. <!-- q: exact id="cac295a8" answer="false" -->
   Predict: `Object.hasOwn(Object.create(null), "toString")`.

   <details><summary>Answer</summary>

   `false`. A null-prototype object's chain is empty; even `toString` is not inherited.

   </details>

4. <!-- q: open id="7c748c4f" -->
   An array from another `vm` realm fails `instanceof Array` while `Array.isArray` passes. Which check should production code prefer for arrays, and why does the other fail?

   <details><summary>Answer</summary>

   Prefer `Array.isArray`, which tests the array object's internal kind and is realm-proof. `instanceof` compares chains against this realm's `Array.prototype`, which a foreign realm's array never contains.

   </details>

## Practice — independent task
<!-- bite: ed1c2667-ff34-4c21-b0bd-e545c3ed2cc7 -->

Write `11-chain.mjs`: build the `Animal` family, print `dog`'s chain by repeated `Object.getPrototypeOf`, shadow `speak` on one instance, restore it with `delete`, then edit the prototype's `speak` and print again. Predict every line first.

**Done when** the printed chain is dog, Animal.prototype, Object.prototype, the shadow and restore behave as predicted, and the final louder answer comes from the prototype edit.

## Tradeoffs, limits and extensions
<!-- bite: 72f82d3b-cd11-4318-8de3-7e0629419c64 -->

Delegation by chain is flexible — behaviour can be added, borrowed and forged with `Object.create` — and cheap: methods live once per family. The costs are the ones measured here: lookups end in silence (`undefined`), shared prototypes mutate globally, and `instanceof` answers chain questions that are easy to over-trust. Modern code reaches for `class` syntax for the common family shape (next lesson) and reserves raw prototype work for deliberate delegation and null-prototype dictionaries.

## Before moving on
<!-- bite: 90dbec86-74b0-4587-8e0e-2d3080911ff1 -->

**Done when** you can trace a lookup hop by hop to `null`, separate shadowing from prototype editing, and state both `instanceof` failure modes with their measured examples.

**Next:** [[languages/13-javascript/12-classes|12 — Classes]]. The chain you just walked by hand gets constructor syntax, private fields, and one honest verdict on how much is sugar.

## Related
<!-- bite: 4fd58cb2-7a4e-4e9d-98bc-ecca1cb09e3b -->

- [[languages/13-javascript/10-this-and-arrow-functions|Previous: this and Arrow Functions]]
- [[languages/13-javascript/07-objects-and-references|Objects and References]] — the `__proto__` setter behind the key trap
- [[languages/13-javascript/12-classes|Classes]] — this same chain, named

## About this lesson
<!-- bite: 9418716b-5a84-4b37-b617-fc9c0b93b768 -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: chain lookup traced, `Object.create`, `instanceof` and its failure modes, shadowing versus shared mutation.
- Every output here was run on the authoring machine's recorded Node before printing, including the cross-realm check with the `vm` module. Run `node --version` where you work, record it, and run the same files against that record.
