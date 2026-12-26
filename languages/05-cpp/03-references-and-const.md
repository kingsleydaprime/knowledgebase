---
id: 12c3f2fe-5d18-42fb-b191-e408bebaacbf
---

# References and `const`

**A reference is another name for an existing variable, and `const` is a promise that a value will not be changed.**

## Before you start
<!-- bite: 70bb4e6a-5be1-43e8-82f8-3d36074429d0 -->

You need `g++` working and `menu/main.cpp` running from [[languages/05-cpp/01-installing-and-setting-up-cpp|01 — Installing and Setting Up C++]], plus what [[languages/05-cpp/02-what-cpp-added|lesson 02]] added on top of C. Pointers from [[languages/04-c/06-pointers|C: Pointers]] help: a reference is the polite cousin of a pointer.

After this lesson you will be able to:

1. Bind a reference, write through it, and say why it cannot be reseated or left empty.
2. Choose how a function receives each argument: by value, by reference, or by `const` reference.
3. Read `const` in all its positions, including `const` member functions.
4. Use `auto` and `nullptr` without the two classic traps: the silent copy and the ambiguous `NULL`.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written. The two deliberate errors (Worked examples, and the `const` section) quote real compiler messages from that machine.

## What references and const are
<!-- bite: dccdc033-65b6-4c9a-885e-53009dd0b5a8 -->

How should a function receive its arguments? That one choice — copy, alias, or read-only alias — appears in almost every line of C++ you will read. Used well, a reference makes code both faster (nothing copied) and safer (the ones that cannot be empty, cannot be reseated, and cannot modify through a `const` alias). This lesson is those three choices, plus the two spelling helpers, `auto` and `nullptr`, that carry them.

## Think of it like this
<!-- bite: e8fd4248-911f-4cd3-913c-635309137b66 -->

Think of a variable as a house with a nameplate. A **copy** is photocopying the house's contents into a cardboard replica — the real house is untouched. A **reference** is a second nameplate on the same house: paint either plate, and the house itself changes. A **`const` reference** is a second nameplate with "look, don't touch" painted under it: you can read every room, change nothing.

**Where the analogy stops working.** A nameplate must name a house that exists — there is no empty nameplate (a reference cannot be null). And nameplates can outlive the house: if the house is demolished while a dangling nameplate still points at the plot, reading through it reads whatever gets built there next. That danger has its own section below.

## Where we stopped
<!-- bite: 8cce63ce-a03e-4225-ad46-41820ab51303 -->

[[languages/05-cpp/01-installing-and-setting-up-cpp|Lesson 01]] left `menu/main.cpp` printing a greeting. [[languages/05-cpp/02-what-cpp-added|Lesson 02]] added scratch programs beside it (`vec.cpp`, `mangling.cpp`) and left them there. This lesson adds one more scratch file, `menu/refs.cpp`, holding the demonstrations below. The menu program itself grows properly in [[languages/05-cpp/04-classes-and-raii|lesson 04]], when it gets its first class.

## Terms used in this lesson
<!-- bite: 99374cb0-cb1f-4dc8-9309-0b3352a3fa95 -->

1. **Reference**: A second name for an existing variable, written `int &ref = x;`. From then on `ref` and `x` are the same storage: writing one writes the other. It must be attached to something when it is created, and it can never switch to a different variable.
2. **Alias**: Another word for what a reference is — a second name for the same thing. "Alias" is also known as a nickname; the C++ spelling is `&`.
3. **Referent**: The variable a reference names. When `ref` is used, the referent is what actually gets read or written.
4. **Const**: A promise, checked by the compiler, that a value will not be changed through that name. `const int x = 5;` cannot be assigned to again.
5. **Dangling reference**: A reference whose referent has already been destroyed — a nameplate on a demolished house. Reading through it is undefined behaviour.
6. **Temporary**: A value with no name of its own, living only until the end of the full expression that created it — like the result of `make_string()` in a call. A `const` reference can bind to one and keeps it alive.
7. **Deduce**: Work out from context. `auto` deduces a variable's type from its first value, the way you would guess the type of a box from what was put in it.

## References
<!-- bite: 729c546d-f8f7-4940-8046-32bfe56b3be7 -->

Build this as `menu/refs.cpp` and run it:

```cpp
#include <iostream>
#include <string>
int main() {
    int x = 5;
    int &ref = x;
    ref = 10;
    std::cout << x << "\n";
}
```

It printed `10`. Line by line: `ref` was bound to `x` at birth, so `ref = 10` stored $10$ in `x` itself — that is the whole idea. A reference is another name for an existing object.

Compared to a pointer:

| | Pointer | Reference |
|---|---|---|
| Can be null | yes | **no** |
| Can be reseated | yes | **no** — bound at initialisation, forever |
| Must be initialised | no | **yes** |
| Syntax to use | `*p`, `p->x` | `r`, `r.x` |
| Arithmetic | yes | no |

```cpp
int &ref;            // ERROR — must be initialised
int &ref = x;
ref = y;             // does NOT rebind — this ASSIGNS y's value into x
```

That last line is the one to internalise: after binding, a reference *is* the object, so every operation on it operates on the referent. `ref = y` copies `y`'s value into `x`; it never makes `ref` mean `y`.

**Use a reference when the thing must exist. Use a pointer when it might not.** That is the whole rule, and it is why C++ signatures are mostly references while C's are all pointers.

```cpp
void modify(int &x)  { x = 42; }        // must have a value
void maybe(int *x)   { if (x) *x = 42; } // may be null
```

Under the hood a reference is usually a pointer the compiler dereferences for you. The difference is entirely in what the type system permits — and in the bugs each one allows.

## Seeing two names on one variable
<!-- bite: a866ecac-0dce-4809-b802-b66c871e8a49 -->

One cell, two nameplates, and how a pointer differs (drawn from the verified run above):

![A reference is another name for the same variable: x and ref label one cell holding 10, so writing through ref changes x; beside it a pointer can be reseated or null while a reference cannot](images/cpp-references.svg)

## Passing arguments
<!-- bite: 7abe04ea-6042-416a-8963-30ce24ceff42 -->

The three ways, and when each is right:

```cpp
void by_value(std::string s);          // COPIES — expensive for big objects
void by_ref(std::string &s);           // no copy, and CAN modify
void by_const_ref(const std::string &s); // no copy, CANNOT modify — the default
```

> **`const T&` is the default for anything larger than a pointer.** No copy, no null, and the signature documents that you won't modify it.

```cpp
void by_value(int n);                   // for small types, by value is FASTER
```

Small trivially-copyable types — `int`, `double`, a pointer, a two-field struct — should go by value. A reference is an indirection; copying 4 bytes is cheaper than following a pointer to them. The usual threshold is "bigger than a couple of pointers, or non-trivial to copy".

There's a fourth case once you know move semantics — taking by value to sink a parameter. → [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]]

## Worked example 1: count the copies
<!-- bite: be277901-16a1-4de3-a322-55f032bbf4ef -->

Claims about copying are checkable. This scratch program carries a counter inside a tiny struct: every copy of the struct bumps the counter by one.

```cpp
#include <iostream>
struct Counted {
    static int copies;
    Counted() = default;
    Counted(const Counted &) { ++copies; }
    Counted &operator=(const Counted &) { ++copies; return *this; }
};
int Counted::copies = 0;
void by_value(Counted) {}
void by_cref(const Counted &) {}
int main() {
    Counted c;
    by_value(c);
    std::cout << Counted::copies << "\n";
    by_cref(c);
    std::cout << Counted::copies << "\n";
}
```

Run with `g++ -std=c++20`, it printed `1`, then `1` again. Walk it:

1. `by_value(c)` — the argument $c$ is copied into the parameter. One copy. Counter: $1$.
2. Print: `1`. The copy happened, silently, exactly as the signature promised.
3. `by_cref(c)` — the parameter is a `const` reference: a second name, no copy. Counter still $1$.
4. Print: `1`. Nothing was copied, and the `const` stopped the callee modifying anything.

**Answer:** passing by value costs one copy per call; passing by `const` reference costs none. For an `int` the copy is cheaper than the indirection; for anything bigger, the reference wins — which is the default rule above, now measured instead of believed.

## The dangling reference
<!-- bite: 6149a420-a2f0-41bc-9c50-6ee93c6c452c -->

References don't protect you from lifetime bugs:

```cpp
const std::string &bad() {
    std::string local = "hello";
    return local;                     // DANGLING — local dies here
}                                      // UB when the caller reads it

const int &r = vec[0];
vec.push_back(x);                     // may reallocate
std::cout << r;                       // DANGLING — the buffer moved
```

Compiled alone with warnings on, g++ flags the first correctly — a real message from the authoring machine: `warning: reference to local variable 'local' returned [-Wreturn-local-addr]`. The second it cannot see. This is exactly the case [[languages/03-rust/05-lifetimes|Rust's lifetimes]] exist to prevent, and why "C++ is safer than C" is only partly true.

**Const references extend the lifetime of a temporary**, which is a genuine and useful exception:

```cpp
const std::string &r = make_string();   // the temporary lives as long as r
```

That's how `const T&` parameters can bind to temporaries — which is why `f("literal")` works for `void f(const std::string&)`.

## `const`
<!-- bite: 5c463eb7-201e-4592-8a43-a09cf204dbec -->

```cpp
const int x = 5;                  // can't modify x
const int *p;                     // pointer to const int  — can't write *p
int *const p = &x;                // const pointer         — can't reassign p
const int *const p = &x;          // neither
```

**Read right to left**, same as C. `const int *const p` is "p is a const pointer to a const int".

C++ adds `const` **member functions**, which is where it becomes structural:

```cpp
class Counter {
    int n = 0;
public:
    int get() const { return n; }   // promises not to modify the object
    void inc() { ++n; }
};

const Counter c;
c.get();            // fine
c.inc();            // ERROR — can't call a non-const method on a const object
```

Compiled alone, that error is real — g++ said `passing 'const Counter' as 'this' argument discards qualifiers`. The `const` after the parameter list means "this method doesn't modify `*this`". It is the mechanism that makes `const T&` parameters actually useful: through a `const` reference you can only call `const` methods.

## `const` correctness
<!-- bite: 2e665377-b123-414a-ad41-ac48defe0fd5 -->

The discipline: **mark everything `const` that can be.** Parameters, member functions, local variables, member data where possible.

```cpp
class Rect {
    double w_, h_;
public:
    double area() const { return w_ * h_; }        // const
    double width() const { return w_; }            // const
    void scale(double f) { w_ *= f; h_ *= f; }     // not const, obviously
};
void print(const Rect &r) { std::cout << r.area(); }  // works only because area() is const
```

Forget one `const` on a getter and every `const&` parameter downstream breaks. This propagates, which is why `const` correctness is something you do from the start rather than retrofit.

`mutable` is the escape hatch for members that don't affect logical state — a cache, a mutex:

```cpp
class Widget {
    mutable std::mutex mu_;
    mutable std::optional<int> cached_;
public:
    int value() const {            // logically const, but must lock
        std::lock_guard lock(mu_);
        if (!cached_) cached_ = compute();
        return *cached_;
    }
};
```

Use `mutable` for exactly that — caches and locks. On ordinary state it is a lie in the signature.

## `constexpr` vs `const`
<!-- bite: 42d012a8-e9f9-4861-91d5-593c4c2254e7 -->

```cpp
const int a = f();          // runtime constant — can't change after init
constexpr int b = 42;       // COMPILE-TIME constant
```

`constexpr` is a much stronger claim and can be used where a compile-time value is required (array sizes, template arguments). → [[languages/05-cpp/13-constexpr-and-compile-time|constexpr]]

## `auto`
<!-- bite: 717148e0-150d-4df7-a6b5-d6423f7bb68f -->

```cpp
auto x = 5;                        // int
auto s = std::string("hi");        // std::string
auto it = v.begin();               // std::vector<int>::iterator — saves real typing
const auto &r = get_thing();       // deduced, no copy
```

`auto` deduces the type from the initialiser. It's essential once templates and iterators arrive, where the real type is unwriteable.

**The trap:** `auto` strips references and `const` by default.

```cpp
auto x = obj.get_ref();            // COPIES, even if get_ref returns T&
auto &x = obj.get_ref();           // binds by reference
const auto &x = obj.get_ref();     // the safe default for reading
```

Writing `auto x = ...` in a range-for over big objects is a common accidental-copy bug:

```cpp
for (auto item : big_vector) { }        // copies every element
for (const auto &item : big_vector) { } // correct
for (auto &item : big_vector) { }       // to modify
```

> **`const auto&` in range-for unless you're modifying.** This single habit removes a whole class of silent performance loss.

`auto` as a function return type (C++14) is fine for short functions; on public APIs it hides the type from callers.

## `nullptr`
<!-- bite: d9c2a736-b417-40b1-8ebc-128176aafa79 -->

```cpp
void f(int);
void f(char *);

f(NULL);        // AMBIGUOUS — NULL is 0, which is an int
f(nullptr);     // unambiguous — nullptr has type std::nullptr_t
```

**Use `nullptr`, never `NULL` or `0`** for pointers. `NULL` in C++ is just `0`, which is an integer, which breaks overload resolution and template deduction.

## Worked example 2: the ambiguous call, for real
<!-- bite: 5c26749c-58ae-4ad3-b269-9ff924c7c093 -->

The claim above is checkable in ten seconds. Type this as `menu/nulltest.cpp`:

```cpp
#include <cstddef>
#include <iostream>
void f(int) { std::cout << "int\n"; }
void f(char *) { std::cout << "ptr\n"; }
int main() { f(NULL); }
```

Build it with the usual warnings on. On the authoring machine it did **not** build:

```text
error: call of overloaded 'f(NULL)' is ambiguous
    5 | int main() { f(NULL); }
      |              ~^~~~~~
```

`NULL` (from `<cstddef>`) is the integer $0$, which converts to `int` exactly and to `char*` just as well — two equally good matches, so the compiler stops. Change the call to `f(nullptr)` and the same program builds and prints `ptr`: `nullptr` has its own type, `std::nullptr_t`, which converts to any pointer type and to no integer type. One candidate, no argument.

**Answer:** `NULL` breaks the call; `nullptr` picks the pointer overload — which is why the standard library spells null this way and `NULL` survives only as a legacy habit.

## The C++ in this lesson
<!-- bite: fddb9053-a45a-42ad-9c87-0ef74852dce1 -->

1. **References**: `T &r = x;` binds a second name to an existing object. It must be initialised, can never be reseated, and can never be null. Writing through it writes the referent.
2. **Passing**: by value copies (right for small types); by `T&` aliases and may modify; by `const T&` aliases read-only — the default for anything larger than a pointer.
3. **Lifetime**: a reference to a destroyed object dangles. Returning a reference to a local is the textbook case; a `const` reference to a temporary extends the temporary's life to the reference's own.
4. **Const**: value, pointer-to, pointer-itself, and member functions (`int get() const`). Mark everything `const` that can be; `mutable` is only for caches and locks inside logically-const methods. `constexpr` promises compile-time constness.
5. **Spelling helpers**: `auto` deduces the type (and strips `const`/references unless you write them back); `nullptr` is the only safe spelling of a null pointer.

## Common pitfalls and traps
<!-- bite: b7816e17-acc2-4a94-a772-06236d0a637a -->

1. **Trying to reseat a reference.** `ref = y;` assigns `y`'s value into the original referent. It never rebinds. If you need switchable, use a pointer.
2. **Passing big objects by value.** `void f(std::string s)` copies on every call — Worked example 1 counts it. The signature is the cost centre; choose `const T&` by default.
3. **Forgetting `const` on a getter.** One missing `const` and every `const&` consumer of that class fails to compile. Mark getters `const` when you write them, not later.
4. **Returning a reference to a local.** It compiles (with a warning you must not ignore) and dangles on return. Return a copy, or a reference to something that outlives the call.
5. **`auto item` in a range-for.** It copies every element. `const auto&` to read, `auto&` to modify.
6. **`NULL` in an overloaded call.** Ambiguous, as Worked example 2 shows. `nullptr` everywhere a null pointer is meant.

## Check your understanding
<!-- bite: 0a8902c9-b786-4889-9e5b-badc7039bff9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="13672f45" -->
   `int x = 5; int &r = x; r = 10;` — what is `x` afterwards?

   - [ ] Still $5$ — `r` is a copy
   - [x] $10$ — `r` is another name for `x`
   - [ ] An error — references cannot be assigned to

   <details><summary>Answer</summary>

   $10$. Writing through the reference writes the referent itself.

   </details>

2. <!-- q: exact id="dfaba9ac" answer="1" -->
   In Worked example 1, after `by_value(c)` and then `by_cref(c)`, what does the copy counter print on the second line?

   <details><summary>Answer</summary>

   $1$: one copy for the by-value call, none for the `const&` call.

   </details>

3. <!-- q: gap id="acaa92b5" answers="const" -->
   The default way to receive a big argument you will not modify is by `___ T&`.

   <details><summary>Answer</summary>

   `const`. `const T&`: no copy, and the signature promises the callee cannot modify it.

   </details>

4. <!-- q: mcq id="0e4a9f26" -->
   `const Counter c; c.inc();` where `inc()` is not const — what happens?

   - [x] Compile error — a non-const method cannot be called on a const object
   - [ ] It runs, but `inc` silently does nothing
   - [ ] It runs and modifies `c`, because `c` is still in scope

   <details><summary>Answer</summary>

   Compile error. Only `const` member functions may be called through a `const` object or a `const` reference.

   </details>

5. <!-- q: open id="c53c6a2c" -->
   In your own words: why does `auto x = obj.get_ref()` copy, even when `get_ref()` returns a reference?

   <details><summary>Answer</summary>

   Model answer: plain `auto` deduces the type and strips references (and `const`) by default, so `x` is a fresh value initialised from the referent — a copy. Writing `auto&` or `const auto&` keeps the reference and binds to the original object.

   </details>

6. <!-- q: exact id="6444258b" answer="ptr" accept="pointer" -->
   With `f(int)` and `f(char*)` overloaded, which overload does `f(nullptr)` call?

   <details><summary>Answer</summary>

   The `char*` one — `nullptr` converts to any pointer type and to no integer type, so there is exactly one candidate.

   </details>

## Check your understanding: worked problems
<!-- bite: 5eed19c0-f657-447b-9991-f9031ae67a5d -->

1. <!-- q: exact id="12829b76" answer="10" -->
   `int x = 5; int &r = x; int y = 7; r = y;` — afterwards, what are `x` and `y`?

   <details><summary>Answer</summary>

   $x$ is $7$ and $y$ is still $7$: `r = y` assigned `y`'s value into `x`. It did not make `r` mean `y`.

   </details>

2. <!-- q: exact id="21ddb507" answer="0" -->
   A `Counted` counter starts at $0$. `by_cref(c)` is called three times and nothing else copies. What does the counter print?

   <details><summary>Answer</summary>

   $0$: a `const` reference parameter never copies, however many times it is called.

   </details>

3. <!-- q: exact id="88bfec8e" answer="42" -->
   `void modify(int &x) { x = 42; }` is called on a variable holding $5$. What does the caller see afterwards?

   <details><summary>Answer</summary>

   $42$: the parameter is another name for the caller's variable, so the assignment lands in the caller's storage.

   </details>

4. <!-- q: exact id="498a67a7" answer="ambiguous" accept="error" -->
   `f(NULL)` with `f(int)` and `f(char*)` overloaded (and `<cstddef>` included) — what does the compiler say?

   <details><summary>Answer</summary>

   Ambiguous call: `NULL` is the integer $0$, which matches both overloads equally well, so compilation stops.

   </details>

## Practice — independent task
<!-- bite: 4a12ac0e-66d8-4dda-8089-cd54f594f06a -->

In `menu/`, build each scratch program yourself and predict before running:

1. `refs.cpp` from the References section. Then change `ref = 10;` to bind `ref` to a second variable and assign — confirm in writing which variable changed.
2. The copy-counter program from Worked example 1. Add a third call, `by_cref(c)` again, and print the counter a third time. Predict first.
3. `nulltest.cpp` from Worked example 2. Make it fail with `f(NULL)`, read the ambiguity error, then fix it with `nullptr` and run it.

**Done when** all three build and run, your predictions matched ($10$; counter $1$, $1$, $1$; the error, then `ptr`), and you can say out loud why each result had to be that.

## Tradeoffs, limits and extensions
<!-- bite: c2eca73d-28b1-40e2-89d1-04692a8db7e4 -->

References buy C's speed with better manners: no copy where you don't want one, no null where the thing must exist — at the price of lifetime discipline the language does not enforce. `const` is the cheapest correctness tool in the language: it costs a keyword and pays back in compile errors caught early. The limits are real: dangling references still compile (one with a warning), and `const` promises are only as strong as the honesty of casts away from them. [[languages/03-rust/04-borrowing-and-references|Rust's borrowing]] is the same idea with the compiler refusing to let the promise break.

## Before moving on
<!-- bite: 8b9710b3-001c-4e30-bd26-23ae85137265 -->

You can bind a reference, pass arguments three ways, mark everything `const` that can be, and spell types with `auto` and null with `nullptr`. The next lesson turns these habits into objects with lifetimes of their own.

**Next:** [[languages/05-cpp/04-classes-and-raii|04 — Classes and RAII]]. Classes, constructors, destructors, and the copy you have been avoiding made visible.

## Related
<!-- bite: 8a867209-6462-4fef-9814-872441d34ecf -->
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] — where `const` methods matter
- [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]] — the fourth way to pass an argument
- [[languages/04-c/06-pointers|C: Pointers]] — what references replace
- [[languages/03-rust/04-borrowing-and-references|Rust: Borrowing]] — references with lifetimes attached
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 6cdcd437-07b0-406c-818d-3566beb532ef -->

- **Run:** `refs.cpp` printed `10`, `42`, `42`, `hi hi!`, `hi`; the copy-counter program printed `1` then `1`; `f(nullptr)` printed `ptr` while `f(NULL)` with `<cstddef>` failed with the ambiguity error quoted; the dangling-reference snippet drew `-Wreturn-local-addr` and the `const` call drew `passing 'const Counter' as 'this' argument discards qualifiers` — all compiled with `g++ -std=c++20 -Wall -Wextra -Wpedantic` (warnings shown for the two deliberate errors), g++ 16.2.1, 2026-12-26.
- **Level:** Beginner. **Covers:** References are the first thing C++ added that changes how you write every function signature. `const` is the first thing that changes how you think about them.
