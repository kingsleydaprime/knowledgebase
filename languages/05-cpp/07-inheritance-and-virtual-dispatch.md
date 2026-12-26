---
id: 9320f58f-0968-488b-9b10-a17385d4db22
---

# Inheritance and Virtual Dispatch

**Inheritance is building a new class on top of an existing one, and virtual dispatch is how C++ picks the right version of a function at run time.**

## Before you start
<!-- bite: 0060d81f-be87-47ac-a16b-8cfe694d445a -->

You need classes, constructors and destructors from [[languages/05-cpp/04-classes-and-raii|lesson 04]], and `unique_ptr` from [[languages/05-cpp/06-smart-pointers-and-ownership|lesson 06]] — the dispatch demo calls functions through one. `protected` access also returns here.

After this lesson you will be able to:

1. Write a base class with pure virtual functions, and a derived class that overrides them.
2. Explain the vtable and vptr, and state what a virtual call costs.
3. Give every polymorphic base a virtual destructor, and say what deleting without one does.
4. Spot slicing, the diamond, and the non-overriding "override" — before your users do.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written, including both destructor orders and both compile errors.

## What inheritance and virtual dispatch are
<!-- bite: ff937b0a-2236-4193-9d3c-19c65026b837 -->

How does "make sound" know which animal it's talking to? In a game, a dog and a cat might both be animals, and calling "make sound" on any animal should give the right noise. Inheritance lets the classes share a common part; virtual dispatch is the run-time choice of which version of a shared function answers.

## Think of it like this
<!-- bite: d073ec9e-e8ab-4430-8801-751882141c4c -->

Think of a family business with house rules. The founder's handbook (the base class) says every branch must open by saying its name and making its sound — but the exact sound is left to each branch to write. A customer asking any branch "make your sound" gets that branch's own noise, not the founder's template. That is dispatch: the question is asked of the base, the answer comes from the actual object.

**Where the analogy stops working.** A branch knows who it is. A `Dog` object asked through an `Animal` pointer does not "know" in that sense — the call goes through a table of function pointers stored beside the object (the vtable, below), and the table, not the object, carries the choice. And if you photocopy a branch into a head-office binder sized for the founder only, everything branch-specific is sliced off the page: that is object slicing, later in this lesson.

## Where we stopped
<!-- bite: 818d8a51-871c-4403-982b-253335380d10 -->

[[languages/05-cpp/06-smart-pointers-and-ownership|Lesson 06]] ended with ownership readable from signatures — including `std::unique_ptr<Widget>` parameters that take ownership. This lesson is the reason those signatures matter most: a `unique_ptr<Animal>` may hold a `Dog`, and calling `speak()` through it must reach the dog. The scratch file is `menu/animals.cpp`.

## Terms used in this lesson
<!-- bite: 9fca5b82-bac4-400e-8fb7-f1bb964ed5be -->

1. **Base class**: The existing class a new class is built on. `Animal` is the base of `Dog`.
2. **Derived class**: The new class built on a base, inheriting its members and adding or replacing some. `Dog` is derived from `Animal`.
3. **Virtual function**: A member function marked `virtual`, whose call is chosen by the object's real type at run time, not by the type of the pointer or reference used to call it.
4. **Pure virtual function**: A virtual function declared with `= 0` and no body. A class containing one is **abstract**: it can be pointed at, never constructed.
5. **Override**: A derived-class function that replaces a base virtual function with the same signature. Marked `override` so the compiler checks that promise.
6. **Vtable**: The per-class table of function pointers for its virtual functions. Every object of a polymorphic class carries a hidden pointer to it — the **vptr**.
7. **Slicing**: Copying a derived object into a base-sized slot, discarding everything derived-only. The copy compiles; the derived behaviour is gone.

## Inheritance
<!-- bite: ea2637ee-0d9b-4826-98c8-45641d8645a9 -->

```cpp
class Animal {
protected:
    std::string name_;
public:
    explicit Animal(std::string n) : name_(std::move(n)) {}
    virtual ~Animal() = default;                 // ESSENTIAL — see below

    virtual void speak() const = 0;              // pure virtual → abstract class
    virtual std::string describe() const {       // virtual with a default
        return name_ + " is an animal";
    }
    const std::string &name() const { return name_; }   // non-virtual
};

class Dog : public Animal {
public:
    explicit Dog(std::string n) : Animal(std::move(n)) {}

    void speak() const override { std::cout << name_ << " says woof\n"; }
    std::string describe() const override { return name_ + " is a dog"; }
};
```

- **`virtual`** — this function can be overridden, and calls dispatch on the *runtime* type
- **`= 0`** — pure virtual. The class is abstract and can't be instantiated
- **`override`** — always write it; see below
- **`public` inheritance** means "is-a". `private` inheritance means "implemented-in-terms-of" and is rare — prefer composition

The `protected:` section is the middle access level: `name_` is hidden from the world but visible to `Dog`. Trying `Animal a("x");` was compiled during writing and refused: `error: cannot declare variable 'a' to be of abstract type 'Animal'` — the pure virtual `speak()` sees to that, and it is also what makes slicing (below) impossible for this hierarchy.

## Virtual dispatch and the vtable
<!-- bite: 5f25ddd7-1ceb-4942-ad77-c76d8a2aaaeb -->

```cpp
std::unique_ptr<Animal> a = std::make_unique<Dog>("Rex");
a->speak();          // calls Dog::speak — resolved at RUNTIME
```

How: each polymorphic class gets a **vtable** — a static array of function pointers — and each object gets a hidden **vptr** pointing at its class's vtable.

![A Dog object begins with a hidden vptr pointing at the Dog vtable listing its destructor, speak and describe; a virtual call loads the vptr, indexes the table, and calls through it](images/cpp-vtable.svg)

A virtual call is: load the vptr, index the vtable, call through the pointer. **Two indirections and no inlining** — the last part usually costs more than the loads.

This is **exactly** the struct-of-function-pointers you'd write by hand in [[languages/04-c/06-pointers|C]], and exactly what [[languages/03-rust/09-traits|Rust's `dyn Trait`]] does. C++ just generates it. Having written one manually in C, the cost model is obvious rather than mysterious.

The costs, concretely, measured on the authoring machine below: a `Dog` (a `std::string` plus the hidden pointer) took $40$ bytes where a plain struct holding just the string took $32$:

- **+8 bytes per object** for the vptr — significant for small, numerous objects
- **No inlining** through a virtual call unless the compiler can devirtualise
- **A cache miss** for the vtable lookup, in cold code

`final` lets the compiler devirtualise when it can prove the type:

```cpp
class Dog final : public Animal { };        // nobody can derive from Dog
void speak() const final;                    // nobody can override this
```

## Worked example 1: dispatch, measured
<!-- bite: e0333a35-baa0-4500-84b1-c2ca227cc05a -->

Type this as `menu/animals.cpp` (the `Animal`/`Dog` pair from the Inheritance section, unchanged, plus a plain struct for comparison), build it, and run it:

```cpp
#include <iostream>
#include <memory>
#include <string>
class Animal {
protected:
    std::string name_;
public:
    explicit Animal(std::string n) : name_(std::move(n)) {}
    virtual ~Animal() = default;
    virtual void speak() const = 0;
    virtual std::string describe() const { return name_ + " is an animal"; }
    const std::string &name() const { return name_; }
};
class Dog : public Animal {
public:
    explicit Dog(std::string n) : Animal(std::move(n)) {}
    void speak() const override { std::cout << name_ << " says woof\n"; }
    std::string describe() const override { return name_ + " is a dog"; }
};
struct Plain { std::string s; };
int main() {
    std::cout << sizeof(Dog) << " " << sizeof(Plain) << "\n";
    std::unique_ptr<Animal> a = std::make_unique<Dog>("Rex");
    a->speak();
    std::cout << a->describe() << "\n";
}
```

On the authoring machine (g++ 16.2.1) it printed exactly:

```text
40 32
Rex says woof
Rex is a dog
```

Walk it: `40 32` — the `Dog` is $8$ bytes larger than the plain struct holding the same string: the vptr, first member, invisible in your code. `Rex says woof` — the call went through a `unique_ptr<Animal>`, whose `speak()` is `Dog`'s override: dispatch chose by the real type. `Rex is a dog` — same story for `describe()`, whose base version would have said "is an animal". Note `name()` is *not* virtual in the class above: it always runs `Animal::name()` — virtual is per-function, not per-class.

**Answer:** $40$ against $32$ is the vptr's rent; the two printed lines are dispatch doing its one job — the right function for the object actually there.

## The virtual destructor rule
<!-- bite: d36254cf-a1e8-4fd2-8954-1ecbc53569e6 -->

```cpp
class Base { public: ~Base() {} };           // NOT virtual
class Derived : public Base { std::vector<int> data_; };

Base *p = new Derived();
delete p;                                     // UB — only ~Base runs. data_ leaks.
```

> **If a class has any virtual function, it needs a virtual destructor.** If it's meant to be a base class, it needs a virtual destructor.

```cpp
virtual ~Base() = default;
```

The alternative, for a base class not meant to be deleted polymorphically, is a `protected` non-virtual destructor — which makes `delete p` through a `Base*` a compile error instead of UB.

## Worked example 2: deleting through the base
<!-- bite: c70dcb5e-1fae-4c18-8742-b7c567aea95d -->

Two programs, identical except one keyword. Each base and derived destructor prints its name, and `main` deletes a `Derived` through a `Base*`. First version, destructor **not** virtual:

```text
base gone
done
```

Second version, with `virtual` added to `~Base()` only:

```text
derived gone
base gone
done
```

Walk the difference: with no virtual destructor, `delete p` runs only `~Base()` — the derived part, including its `std::vector` member, is never destroyed: leaked, and formally undefined behaviour. With `virtual ~Base()`, the vtable routes the delete to `~Derived()` first, which destroys the vector, then chains to `~Base()`. Both outputs were produced by compiling and running exactly those two programs (g++ 16.2.1); the only difference in the source is the one keyword.

**Answer:** one word decides whether the derived destructor exists. Any class with a virtual function — which is to say, any class meant to be deleted through a base pointer — carries `virtual ~Base() = default;` as a matter of routine.

## `override` and `final`
<!-- bite: 487ba2ee-fe05-4d7a-b5d9-b7b18019326b -->

```cpp
class Dog : public Animal {
    void speak() override;              // compiler CHECKS this overrides something
};
```

Without `override`, a signature mismatch silently creates a *new* function instead of overriding. Verified while writing — `Dog::speak()` missing the base's `const`:

```cpp
class Animal { virtual void speak() const; };
class Dog : public Animal {
    void speak();                       // missing const → NEW function, not an override
                                         // Animal::speak still called through a base ptr
};
```

Calling it directly on a `Dog` printed the derived line; calling through an `Animal` pointer printed the **base** line — and `-Woverloaded-virtual` warned that `Animal::speak() const` "was hidden" by the new function. With `override` written on the mismatched signature instead, compilation stopped: `error: 'void Dog::speak()' marked 'override', but does not override`.

That bug is silent, common, and produces "my override isn't being called". **Always write `override`.** Turn on `-Wsuggest-override`.

## Object slicing
<!-- bite: ad3ad6b5-a6b9-4969-9666-c47a6c8cf931 -->

The trap that has no equivalent in reference-based languages:

```cpp
void process(Animal a);            // BY VALUE — takes an Animal
Dog d("Rex");
process(d);                        // SLICED — only the Animal part is copied
                                   // virtual dispatch is lost; a.speak() calls Animal::speak
```

Copying a `Dog` into an `Animal`-sized slot literally discards everything the derived class added. It compiles without a warning. Verified while writing, with a non-abstract base whose `describe()` has a default body: `d.describe()` printed `Rex is a dog` on the `Dog`, and inside `process(Animal a)` the same call printed `Rex is an animal` — the parameter really was an `Animal` by then, vptr and all.

> **Polymorphism requires a pointer or a reference.** `Animal&`, `Animal*`, `unique_ptr<Animal>` — never `Animal` by value.

Making the base class abstract (any pure virtual) prevents slicing, because you then can't have an `Animal` by value at all. That's a good reason to have at least one pure virtual in an interface.

## Multiple inheritance and the diamond
<!-- bite: f395c8a9-f10e-4a41-8817-250403b64783 -->

C++ allows multiple inheritance, which produces the diamond problem:

```cpp
class A { public: int x; };
class B : public A {};
class C : public A {};
class D : public B, public C {};      // D has TWO copies of A::x

D d;
d.x;                                   // ambiguous — B::x or C::x?
d.B::x;                                // must qualify
```

Compiled alone, `d.x` was refused: `error: request for member 'x' is ambiguous` with two candidates listed. The diamond's other copy is still there, waiting.

```cpp
class B : virtual public A {};        // virtual inheritance — ONE shared A
class C : virtual public A {};
class D : public B, public C {};      // d.x is now unambiguous
```

Verified: with virtual inheritance, `d.x` read $7$ through either path, and writing `d.B::x = 1` made `d.C::x` read $1$ — genuinely one shared `A`. Virtual inheritance adds runtime cost and complicates construction (the most-derived class initialises the virtual base). Later languages banned this entirely — Java allows multiple *interface* inheritance only, Rust has traits with no data.

**The practical rule: inherit from at most one class with data, and any number of pure-interface classes.**

```cpp
class Drawable { public: virtual ~Drawable() = default; virtual void draw() const = 0; };
class Serialisable { public: virtual ~Serialisable() = default; virtual std::string to_json() const = 0; };

class Widget : public Drawable, public Serialisable { };    // fine — no data, no diamond
```

## Why modern C++ uses less inheritance
<!-- bite: e5fce2c7-7993-43bd-834e-53fa9ad589b1 -->

1990s C++ taught deep hierarchies. Current practice doesn't, for reasons that hold across languages:

- **Fragile base class** — changing a base breaks derived classes in ways you can't see from the base
- **Tight coupling** — inheritance is the strongest coupling available
- **It forces runtime dispatch** where compile-time would do
- **Slicing** — a whole bug class that composition doesn't have

The alternatives, in rough order of preference:

**Composition** — hold the thing rather than being it:

```cpp
class Car {
    Engine engine_;              // has-a, not is-a
    std::vector<Wheel> wheels_;
};
```

**Templates for static polymorphism** — no vtable, fully inlinable:

```cpp
template <typename Shape>
double total_area(const std::vector<Shape> &shapes) {
    double t = 0;
    for (const auto &s : shapes) t += s.area();     // resolved at COMPILE time
    return t;
}
```

**Type erasure** — `std::function` is the everyday example, letting you store any callable without a hierarchy:

```cpp
std::vector<std::function<void()>> callbacks;
```

**`std::variant` + `std::visit`** — a closed set of types, checked exhaustively:

```cpp
using Shape = std::variant<Circle, Square, Triangle>;

double area(const Shape &s) {
    return std::visit([](const auto &x) { return x.area(); }, s);
}
```

Verified while writing: a `std::variant<Circle, Square>` holding a unit circle and a $2\times2$ square totalled $7.14159$ (π + 4) through `std::visit`, with no base class anywhere. This is the [[languages/03-rust/06-structs-enums-and-pattern-matching|sum type]] approach, and it's better than inheritance when the set of types is **closed and known**. Inheritance is better when it's **open** — plugins, user-extensible types.

> **The rule of thumb: use inheritance for open sets of types that share behaviour and need runtime dispatch. Use `variant` for closed sets. Use templates when the type is known at compile time. Use composition for everything else.**

## RTTI
<!-- bite: 08a71515-af65-45fc-9b57-aa5eb4d2daa0 -->

```cpp
Animal *a = get_animal();
if (Dog *d = dynamic_cast<Dog *>(a)) { }        // null if it isn't a Dog
Dog &d = dynamic_cast<Dog &>(*a);                // THROWS std::bad_cast if not

std::cout << typeid(*a).name();                  // implementation-defined string
```

`dynamic_cast` is checked at runtime and requires RTTI to be enabled. It's relatively slow, and **frequent `dynamic_cast` is a design smell** — it usually means a virtual function is missing, or `variant` was the right model.

Verified while writing, on a `Dog` held through `Animal*`: `typeid(*a).name()` printed `3Dog` (length-prefixed, implementation-defined — yours may read differently), the cast to `Dog*` succeeded, and the cast to `Cat*` yielded null, exactly the `if` guard above.

Many projects (games, embedded) compile with `-fno-rtti` to save binary size, which disables `dynamic_cast` and `typeid` entirely.

## Practical rules
<!-- bite: 7e22ef95-5d61-4537-b9a0-b964a7a0e95e -->

1. **`virtual ~Base() = default`** on any polymorphic base.
2. **`override` on every override.** `final` where it helps.
3. **Never pass polymorphic types by value** — slicing.
4. **At most one data-carrying base**, any number of pure interfaces.
5. **Prefer composition.** Inheritance is the strongest coupling you can create.
6. **`variant` for closed sets**, inheritance for open ones.
7. **Frequent `dynamic_cast` means the design is wrong.**

---

## The C++ in this lesson
<!-- bite: e7e7ee9b-e5ef-47d7-af2b-5e41343b405f -->

1. **Inheritance**: `class Dog : public Animal` reuses the base's members (`protected` data included); `virtual` makes a function dispatch on the runtime type; `= 0` makes it pure virtual and the class abstract.
2. **Dispatch cost**: one vptr per object (+8 bytes on this build), two indirections per virtual call, no inlining unless the compiler can devirtualise (`final` helps it prove it).
3. **Destruction**: deleting a derived object through a base pointer runs the derived destructor only if the base destructor is `virtual` — otherwise undefined behaviour and a leak.
4. **Honesty markers**: `override` turns signature mismatches into compile errors; without it they silently hide the base function instead.
5. **Traps**: slicing (by-value parameters discard the derived part), the diamond (two copies of a shared base; `virtual` inheritance shares one), and `dynamic_cast` as a design smell.

## Common pitfalls and traps
<!-- bite: 5a575882-86e7-4c32-bbf1-18283dfc0728 -->

1. **No virtual destructor.** The derived destructor silently never runs (Worked example 2): members leak, and the behaviour is undefined besides.
2. **Missing `override`.** A signature drift (a missing `const` suffices) creates a new hiding function; the base version answers through base pointers — verified above.
3. **Passing polymorphic objects by value.** Slicing, silently. Pointers/references/smart pointers only; an abstract base makes the mistake uncompilable.
4. **Inheriting data twice.** Two data-carrying bases invite the diamond and ambiguous names. One data base, many pure interfaces.
5. **`dynamic_cast` in hot paths or everywhere.** It is the compiler telling you a virtual function or a `variant` was the right design.
6. **Deep hierarchies as the default.** Fragile bases, tight coupling, forced runtime dispatch — composition first, inheritance for open sets.

## Check your understanding
<!-- bite: 09ad047d-f1d9-4488-abb2-77dc74708c2b -->

Try each one before you open the answer.

1. <!-- q: mcq id="a8db9c8f" -->
   `std::unique_ptr<Animal> a` holds a `Dog`. `a->speak()` runs…

   - [ ] `Animal::speak`, because the pointer's type decides
   - [x] `Dog::speak`, because the object's runtime type (its vtable) decides
   - [ ] Whichever function was declared first

   <details><summary>Answer</summary>

   `Dog::speak`. Virtual calls load the vptr and index the real class's vtable; the pointer's static type only decides that a virtual call is being made.

   </details>

2. <!-- q: exact id="866e6052" answer="40" -->
   On the authoring machine, `sizeof(Dog)` printed what, against $32$ for the plain struct?

   <details><summary>Answer</summary>

   $40$: the extra $8$ bytes are the hidden vptr every polymorphic object carries.

   </details>

3. <!-- q: gap id="d8a721ff" answers="virtual" -->
   A base class with any virtual function needs a ___ destructor, or deleting a derived object through the base runs only the base part.

   <details><summary>Answer</summary>

   `virtual`. Verified: without it only `base gone` printed; with it, `derived gone` then `base gone`.

   </details>

4. <!-- q: mcq id="c34f5ff1" -->
   `Dog::speak()` (non-const) hides `Animal::speak() const`. Calling `speak()` on a `Dog` directly and through an `Animal*` gives…

   - [ ] The dog version both times
   - [x] Dog version directly; the base version (`animal sound`) through the pointer
   - [ ] A compile error both times

   <details><summary>Answer</summary>

   The second: without `const` the derived function is a different function, not an override — verified, with `-Woverloaded-virtual` warning that the base was hidden.

   </details>

5. <!-- q: open id="6fb8a7f8" -->
   In your own words: why does passing a `Dog` by value to `process(Animal)` lose the dog behaviour, and what parameter types prevent it?

   <details><summary>Answer</summary>

   Model answer: the parameter is an `Animal`-sized object, so only the base sub-object is copied — the derived part and its vtable are discarded (slicing), verified: the same object described itself as a dog directly and as an animal inside `process`. Pass `Animal&`, `Animal*`, or `unique_ptr<Animal>` instead; an abstract base makes by-value impossible altogether.

   </details>

6. <!-- q: exact id="bb730612" answer="3Dog" -->
   `typeid(*a).name()` for a `Dog` held through `Animal*` printed what on the authoring machine?

   <details><summary>Answer</summary>

   `3Dog` — length-prefixed and implementation-defined; do not parse it in real code, and expect other compilers to spell it differently.

   </details>

## Check your understanding: worked problems
<!-- bite: a173b460-a0c4-412f-ad8f-7f6c1244fe59 -->

1. <!-- q: exact id="24c0dad0" answer="ambiguous" accept="error" -->
   `D d;` with `B` and `C` both plainly inheriting `A::x`, then `d.x` — what does the compiler say?

   <details><summary>Answer</summary>

   Ambiguous request for member `x`, with two candidates — verified. Qualify (`d.B::x`) or share one `A` with virtual inheritance.

   </details>

2. <!-- q: exact id="3829bc3f" answer="1" -->
   With virtual inheritance, `x` starts at $7$; then `d.B::x = 1;`. What does `d.C::x` now read?

   <details><summary>Answer</summary>

   $1$: there is only one shared `A`, so both paths name the same member — verified in the diamond demo.

   </details>

3. <!-- q: exact id="4055edb5" answer="7.14" tolerance="0.01" -->
   `std::visit` totals a `variant<Circle, Square>` holding `Circle{1.0}` and `Square{2.0}` (π ≈ 3.14159). What total does it print?

   <details><summary>Answer</summary>

   About $7.14$: π × 1² + 2² = 3.14159 + 4 = 7.14159 (verified), no base class involved.

   </details>

4. <!-- q: exact id="8b621913" answer="nullptr" accept="null" -->
   `dynamic_cast<Cat*>(dog_ptr)` where `dog_ptr` really holds a `Dog` — what does it return?

   <details><summary>Answer</summary>

   `nullptr`: the pointer cast nulls on failure (the reference cast would throw `std::bad_cast` instead).

   </details>

## Practice — independent task
<!-- bite: e63184e5-d99e-4ee8-8c3e-a82d047ccb88 -->

In `menu/`, build each program yourself and predict before running:

1. `animals.cpp` from Worked example 1. Predict `sizeof(Dog)`, the `woof` line and the describe line. Then try to construct a plain `Animal` and read the abstract-class error.
2. The two destructor programs from Worked example 2. Predict both outputs; then add `virtual` to the first and confirm it now matches the second.
3. The slicing demo: print `describe()` directly and inside a by-value `process`. Then change `process` to take `const Animal&` and re-predict before running.

**Done when** all three build and run, predictions matched, and you can point at the vptr's $8$ bytes, the missing destructor line, and the sliced describe line.

## Tradeoffs, limits and extensions
<!-- bite: e10cdc97-f2a8-4264-8daa-00ef8db0a236 -->

Inheritance buys open-ended dispatch at the price of the strongest coupling in the language: fragile bases, slicing traps, diamond data, and a vtable tax on every object. Modern practice reaches for it last — composition for has-a, templates for compile-time shapes, `variant` for closed sets, inheritance only for genuinely open families that must dispatch at run time. The costs measured here ($+8$ bytes, no inlining, deletion rules) are small; the design costs are the ones that compound.

## Before moving on
<!-- bite: 4811e560-ed63-4ac8-a5bf-75e3c7a0a8eb -->

You can build hierarchies, dispatch through vtables, destroy through bases safely, and recognise slicing and the diamond on sight. Operators are next: making your types obey the symbols built into the language.

**Next:** [[languages/05-cpp/08-operator-overloading|08 — Operator Overloading]]. Arithmetic, comparison and stream syntax for your own types.

## Related
<!-- bite: 13f661f5-f4ca-4aea-96ce-0fd97cd5b72c -->
- [[languages/05-cpp/09-templates-and-concepts|Templates and Concepts]] — static polymorphism
- [[languages/05-cpp/10-the-stl-containers|The STL Containers]] — `std::variant` and friends
- [[languages/03-rust/09-traits|Rust: Traits]] — no inheritance at all
- [[languages/04-c/06-pointers|C: Function Pointers]] — the vtable, by hand
- [[concepts/02-design-patterns/index|Design Patterns]] — most of which are about avoiding this
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 5817c3e3-083c-470f-9226-61a6c6a9cd4d -->

- **Run:** `animals.cpp` printed `40 32`, `Rex says woof`, `Rex is a dog`; abstract construction refused (`cannot declare variable ... abstract type`); non-virtual delete printed only `base gone`, virtual printed `derived gone`, `base gone`; the const-mismatched override printed the dog line directly and `animal sound` through the base (with `-Woverloaded-virtual`), while `override` on it refused to compile; slicing printed `Rex is a dog` then `Rex is an animal`; the plain diamond refused `d.x` as ambiguous and the virtual one printed `7` then shared `1`; `typeid` printed `3Dog` with the cast checks as described; the variant total printed `7.14159`. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic`, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** How polymorphism actually works, what a vtable costs, and why modern C++ uses far less inheritance than 1990s C++ did.
