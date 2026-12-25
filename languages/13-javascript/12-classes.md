---
id: 820ff4a8-acf3-4766-ae07-94c1a0912a87
---

# Classes

**A class is named syntax over constructors, prototypes and new — adding private fields and a refusal to be called without new.**

## Before you start
<!-- bite: 016ba8b1-a3d8-479b-b136-90321cb50271 -->

You should be able to trace a prototype lookup and explain `new` from [[languages/13-javascript/11-prototypes-and-inheritance|11 — Prototypes and Inheritance]] and [[languages/13-javascript/10-this-and-arrow-functions|10 — this and Arrow Functions]]. This lesson measures class behaviour against that hand-built machinery.

After this lesson you will be able to:

1. Write a class with fields, a constructor, methods, accessors, statics and a `#private` field, and predict each piece's behaviour.
2. Extend a class with `super`, and predict the subclass chain by `Object.getPrototypeOf`.
3. State honestly what is sugar and what is new, and predict the extracted-method failure inside a class.

## What a class is
<!-- bite: 19e1083e-5efa-49c5-99a1-cdd4ac098695 -->

`class Rectangle { ... }` looks like a blueprint that stamps out copies. It is not: `typeof Rectangle` is `"function"`, instances chain to `Rectangle.prototype` exactly as [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]'s constructor instances did, and `Rectangle.prototype` is just the family box holding the methods. What the syntax adds on top of that machinery is real: fields declared in one place, private `#fields` the language itself hides, getters and setters as class members, static members on the constructor, `extends` writing the prototype hop for you, and a constructor that throws if called without `new`. Sugar with teeth, mostly in your favour.

## Think of it like this
<!-- bite: 263a389a-dbd3-4de4-964b-f16e04a4d1e5 -->

Think of a recipe card moved from the family fridge shelf ([[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]) into a printed booklet. The dishes are the same dishes, made the same way, served from the same shelf this time wearing a cover. The booklet also gains a locked drawer labelled with `#`: the cook keeps small tools there that no guest can even see, let alone borrow.

**Where the picture stops working.** A locked drawer in a booklet hides tools by convention. A `#private` field hides by engine enforcement: outside code cannot read it, guess it, or collide with it, and a method extracted from an instance still cannot open it. The booklet metaphor undersells the one genuinely new mechanism in this lesson.

## Where we stopped
<!-- bite: a6ba8b5c-1a73-481f-8deb-57470818cee4 -->

`js-lab` holds files through `11-prototypes.mjs`. This lesson adds `12-classes.mjs`.

## Terms used in this lesson
<!-- bite: 21e674d6-8850-45d6-8172-d99f98743ec0 -->

1. **Class**: This is a named constructor shape declared with `class Name { ... }`. It is a function value whose instances link to `Name.prototype`.
2. **Field**: This is a declared per-instance property, public by default, declared once in the class body and initialised per instance.
3. **Private field**: This is a `#name` field only accessible inside the class body that declares it. Outside code gets no property at all.
4. **Accessor**: This is a `get` or `set` member presenting a property-shaped interface over computed or guarded storage.
5. **Static member**: This is a method or field living on the constructor function itself, reached as `ClassName.member`, not through instances.
6. **super**: This is the call to the parent constructor (in a derived constructor) or the parent prototype's member (in a method), required before using `this` in a derived constructor.

## Step 1: a class, measured piece by piece
<!-- bite: 03266954-fdc1-4695-8051-9dfeff8def26 -->

```js
class Rectangle {
  #width;
  constructor(w, h) {
    this.#width = w;
    this.height = h;
  }
  area() { return this.#width * this.height; }
  get width() { return this.#width; }
  set width(v) {
    if (v < 0) throw new RangeError("width");
    this.#width = v;
  }
  static describe() { return "rectangle class"; }
}
const rect = new Rectangle(3, 4);
console.log(rect.area(), rect.width, rect.height);
```

```text
12 3 4
```

`#width` is declared, then written in the constructor through `this` — inside the class body, where private access is legal. `height` is a plain public field assigned the same way. Methods live on `Rectangle.prototype`; the getter and setter present `width` as a property over the private storage, and `rect.width` reads or writes through them.

**Done when** you can say which of the three printed values came from private storage, and which property syntax reached it.

## Step 2: privacy enforced, setters guarding
<!-- bite: f7605dc0-ae15-4801-be75-bf83bf510c0b -->

```js
try { rect.width = -1; } catch (e) { console.log(e.name, e.message); }
console.log(rect["#width"]);
console.log(typeof Rectangle, Rectangle.prototype.area === undefined);
console.log(rect instanceof Rectangle);
try { Rectangle(1, 2); } catch (e) { console.log(e.name); }
```

```text
RangeError width
undefined
function false
true
TypeError
```

The setter rejects negative widths with a `RangeError` before any write. Reading `rect["#width"]` outside gives `undefined`: there is no string-named property to find, because private fields are not properties under that name. `Rectangle` itself is a function (its prototype holds `area`, so the `=== undefined` check is false). Calling the class without `new` throws `TypeError` — the constructor guard [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]'s hand-built function lacked.

**Done when** you can explain why the bracket read gives `undefined` instead of the width, and why the bare call throws.

## Seeing the class chain
<!-- bite: 06c657e8-b7f7-42a7-9fc4-f549bb6dc37b -->

![A Square instance chain running instance then Square prototype then Rectangle prototype then Object prototype then null, showing classes build the same prototype chain by hand with named syntax](images/js-classes-sugar.svg)

## Step 3: extends writes the second hop
<!-- bite: a5ab05a3-9c9c-448d-9223-2039997f67f0 -->

```js
class Square extends Rectangle {
  constructor(s) { super(s, s); }
  describe() { return `square area ${this.area()}`; }
}
const sq = new Square(5);
console.log(sq.area(), sq.describe());
console.log(sq instanceof Square, sq instanceof Rectangle);
console.log(Object.getPrototypeOf(Square) === Rectangle);
```

```text
25 square area 25
true true
true
```

`super(s, s)` runs the parent constructor on the fresh `this` before the derived constructor may touch `this` itself. `Square.prototype`'s prototype is `Rectangle.prototype`, so `area` is found there by the same walk as [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]], and the constructor-level link (`Square` itself delegating to `Rectangle`) is what lets statics inherit too. The chain from an instance is: instance, `Square.prototype`, `Rectangle.prototype`, `Object.prototype`, `null`.

**Done when** you can walk `sq.area()` hop by hop and name the two links `extends` created.

## Worked example 1: the extracted class method loses its private this
<!-- bite: 7dbcce27-d5a2-41e6-8350-302095af25d6 -->

```js
const { area } = rect;
try { area(); } catch (e) { console.log(e.name); }
console.log(rect.area === Rectangle.prototype.area);
```

```text
TypeError
true
```

[[languages/13-javascript/10-this-and-arrow-functions|Lesson 10]]'s extraction trap, with a private-field edge: the plain call binds `this` to `undefined`, and the first private-field read fails. `rect.area` is identical to the function stored on the prototype — instances never owned a copy. Classes did not repeal any rule from [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]] and [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]; they inherit them.

**Answer:** extract class methods only with `bind` or an arrow wrapper, exactly as with plain objects.

## Worked example 2: sugar, itemised honestly
<!-- bite: e3eeeb09-31bf-4401-8064-8ff9dde2d342 -->

What the `class` syntax is, in the machinery of [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]:

1. A constructor function, callable only with `new` (the one behavioural addition).
2. A prototype object holding the methods and accessors, linked to the parent's when `extends` is used.
3. Field declarations initialised per instance, and `#private` fields enforced by the engine — the genuinely new mechanism.
4. Static members stored on the constructor function.
5. `super` as the named route to the parent constructor and prototype.

A hand-written constructor function with `Constructor.prototype.method = ...` and `Object.create(Parent.prototype)` produces the same chains and the same `instanceof` answers; what it cannot produce is a `#private` field or the without-`new` refusal. That is the honest split: notation and ergonomics, plus privacy, plus the guard.

**Answer:** write classes for the notation and the privacy; debug them with [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]'s chain, because that is what is running.

## Worked example 3: a tiny counter class end to end
<!-- bite: baeb3bb3-5a3b-4ab5-a046-46c051aeb508 -->

```js
class Counter {
  #n = 0;
  inc() { return ++this.#n; }
  static zero() { return new Counter(); }
}
const c = Counter.zero();
console.log(c.inc(), c.inc());
console.log(Counter.zero() instanceof Counter);
```

```text
1 2
true
```

A field with an initializer (`#n = 0`) runs per instance at construction. The static factory `zero()` lives on the constructor and returns a fresh counter; statics are reached through the class name, never through an instance (calling `c.zero()` would look up the prototype chain for `zero`, not find the static, and fail — instances delegate to the prototype, not to the constructor).

**Answer:** instance state in fields, family behaviour on the prototype, construction helpers on the class — three homes, three reachabilities.

## The JavaScript in this lesson
<!-- bite: 2f97ef00-a886-4fc4-9dd7-883c32a19fde -->

1. **`class Name { ... }`**: This declares a constructor function with its prototype, fields and statics in one place. It is a function value, and calling it without `new` throws `TypeError`.
2. **`#field`**: This declares engine-private storage. Only code inside the declaring class body may read or write it.
3. **`get` / `set` members**: These present property syntax over guarded or computed storage, running code on every access.
4. **`extends` and `super`**: `extends` links the subclass prototype (and constructor) to the parent's. In a derived constructor, `super(...)` must run before `this` is touched.
5. **`static` members**: These live on the constructor function and are reached via the class name, inherited by subclasses through the constructor link.
6. **Methods on `ClassName.prototype`**: Instance methods are stored once on the prototype and found by the chain walk, exactly as in [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]].

## Common pitfalls and traps
<!-- bite: 84aa6f09-6f8b-457c-8811-78400100ded2 -->

1. **Calling a class without `new`.** It throws `TypeError` by design. This is the guard hand-built constructors lacked; keep it.
2. **Expecting `#private` fields to be properties.** `obj["#width"]` is `undefined`. Privacy is enforced by the class body boundary, not by naming.
3. **Extracting a method that touches private fields.** Plain call, `this` is `undefined`, first private read throws. Bind or wrap, as in [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]].
4. **Touching `this` before `super` in a derived constructor.** It throws; the parent must initialise the instance first.
5. **Calling statics through an instance.** `instance.staticFn()` searches the prototype chain, where statics do not live. Use the class name.
6. **Believing classes replace prototypes.** They sit on them. Debugging a class means walking [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]]'s chain; `instanceof`, shadowing and shared-prototype mutation all behave as measured there.

## Check your understanding
<!-- bite: e13f5b36-bc69-4142-bf30-4b039a8d688c -->

Try each one before you open the answer.

1. <!-- q: mcq id="ac6687bd" -->
   What is `typeof Rectangle` for a declared class?

   - [ ] "object"
   - [x] "function"
   - [ ] "class"
   - [ ] undefined

   <details><summary>Answer</summary>

   `"function"`, measured in Step 2. A class is a constructor function with notation and guards; its methods live on its `prototype`.

   </details>

2. <!-- q: mcq id="f63181e9" -->
   Reading `rect["#width"]` from outside the class gives:

   - [ ] The width value
   - [x] undefined — private fields are not string-named properties
   - [ ] A TypeError
   - [ ] The setter function

   <details><summary>Answer</summary>

   `undefined`. The `#` name exists only inside the declaring class body; outside, no such property is reachable.

   </details>

3. <!-- q: exact id="d7a16961" answer="25" -->
   `new Square(5).area()` with `Area` inherited from `Rectangle`: what prints?

   <details><summary>Answer</summary>

   `25`. `super(s, s)` stored width and height 5, and `area` was found on `Rectangle.prototype` by the chain walk.

   </details>

4. <!-- q: gap id="4ccb587f" answers="super" -->
   In a derived constructor, ___ must be called before `this` is used.

   <details><summary>Answer</summary>

   `super(...)`. It runs the parent constructor on the fresh instance; touching `this` first throws.

   </details>

5. <!-- q: mcq id="a8b61475" -->
   Extracting `rect.area` and calling it plainly in strict code:

   - [ ] Works, because class methods carry their instance
   - [x] Throws TypeError reading the private field through an undefined `this`
   - [ ] Returns the width
   - [ ] Returns 12 anyway

   <details><summary>Answer</summary>

   It throws, measured in Worked example 1. Classes keep [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]]'s rules: extraction loses the object.

   </details>

6. <!-- q: open id="82840830" -->
   Name what classes add beyond hand-built constructors with prototypes, and what they do not change.

   <details><summary>Answer</summary>

   They add declared fields, engine-enforced `#private` fields, accessors and statics as members, `extends`/`super` notation, and the without-`new` refusal. They do not change the chain, `instanceof`, shadowing, or any `this` rule — all of which debug exactly as in [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]] and [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]].

   </details>

## Check your understanding: worked problems
<!-- bite: 886b3c65-6f94-4bd1-b830-2c29e02f6f64 -->

Work each one before you open the answer.

1. <!-- q: exact id="b1c9bf2d" answer="TypeError" -->
   Predict the caught error name: `Rectangle(1, 2)` with no `new`.

   <details><summary>Answer</summary>

   `TypeError`. Classes refuse to run as plain functions — measured in Step 2.

   </details>

2. <!-- q: mcq id="62766b77" -->
   Predict: `Object.getPrototypeOf(Square) === Rectangle` for `class Square extends Rectangle`.

   - [ ] false
   - [x] true
   - [ ] undefined

   <details><summary>Answer</summary>

   `true`, measured in Step 3. `extends` links the constructors themselves, which is how statics inherit.

   </details>

3. <!-- q: exact id="fa3959de" answer="true" -->
   Predict: `new Counter() instanceof Counter` where the counter came from a static factory returning `new Counter()`.

   <details><summary>Answer</summary>

   `true` — the factory's instance chains to `Counter.prototype` like any other. Printed `1 2` then `true` in Worked example 3.

   </details>

4. <!-- q: open id="756cddb9" -->
   A setter for `width` throws on negative values. A caller assigns `-1` through the property. Why does property syntax run the guard, and what is stored if the guard passes?

   <details><summary>Answer</summary>

   Accessor members intercept property access: the `set width` code runs on assignment, before any storage write, and throws `RangeError` here. If it passes, the value is stored in the private `#width` field the accessor guards.

   </details>

## Practice — independent task
<!-- bite: 45eb3ceb-77a1-45e4-b7ab-f820f9519baa -->

Write `12-menu.mjs`: a class `Dish` with a `#price` field guarded by a setter (reject below zero), a public `name`, a total method, and a static `describe()`. A subclass `SpecialDish` overrides the total label. Predict prints before running, including one rejected assignment caught.

**Done when** the guarded assignment throws as predicted, the subclass instance answers `instanceof` true for both classes, and the static is called through the class name only.

## Tradeoffs, limits and extensions
<!-- bite: 3cd97842-ff58-4188-85ae-11f0719ffa25 -->

Classes pay in one mechanism (enforced privacy) and buy a great deal of legibility: declaration, construction, extension and statics in one visible shape. The cost is believing the blueprint story — instances are not stamped copies, methods are shared prototype functions, and every trap from [[languages/13-javascript/10-this-and-arrow-functions|lesson 10]] and [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]] survives translation. Use classes where the family shape is the point; reach for plain objects with `Object.create` where delegation without a family is clearer.

## Before moving on
<!-- bite: be136751-77f8-4895-99b6-13a63eb19675 -->

**Done when** you can predict private-field access from outside, walk a subclass chain including the constructor link, and itemise sugar-versus-new from memory.

**Next:** [[languages/13-javascript/13-symbols-iterators-and-generators|13 — Symbols, Iterators and Generators]]. With inheritance named, the next lesson covers the values that hide keys and the protocol that powers `for...of`.

## Related
<!-- bite: bcfe821d-5f8f-46c9-8082-165c78992dd9 -->

- [[languages/13-javascript/11-prototypes-and-inheritance|Previous: Prototypes and Inheritance]]
- [[languages/13-javascript/10-this-and-arrow-functions|this and Arrow Functions]] — the rules class methods keep
- [[languages/13-javascript/13-symbols-iterators-and-generators|Symbols, Iterators and Generators]] — classes can carry iterator methods too

## About this lesson
<!-- bite: 69072e46-b85b-4b30-b74f-826e8467599d -->

- **Level:** Intermediate. Part of [[languages/13-javascript/index|JavaScript]]: class members, private fields, accessors, statics, `extends`/`super`, and the sugar verdict measured against [[languages/13-javascript/11-prototypes-and-inheritance|lesson 11]].
- Every output here was run on the authoring machine's recorded Node before printing. Run `node --version` where you work, record it, and run the same files against that record.
