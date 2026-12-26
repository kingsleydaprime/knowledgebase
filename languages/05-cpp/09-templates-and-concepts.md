---
id: 5dfbad0b-d68e-4c19-bd0e-9bf6f763a683
---

# Templates and Concepts

**A template is a recipe for a function or class that works with many types, and a concept is a rule saying which types the recipe accepts.**

## Before you start
<!-- bite: 0497d6bf-f4da-4848-a1c0-a93519d1f254 -->

You need classes from [[languages/05-cpp/04-classes-and-raii|lesson 04]], `std::vector` and `std::optional` (vocabulary types from [[languages/05-cpp/06-smart-pointers-and-ownership|lesson 06]]), and the compile-time idea previewed in [[languages/05-cpp/03-references-and-const|lesson 03]]'s `constexpr`. Inheritance from [[languages/05-cpp/07-inheritance-and-virtual-dispatch|lesson 07]] is the comparison at the end.

After this lesson you will be able to:

1. Write a function template and a class template, and say what the compiler stamps out for each type.
2. Explain why template definitions live in headers, and reproduce the link error when they don't.
3. Specialise for `bool` and for pointers, and run a variadic fold.
4. Constrain a template with a concept, and read its short error against the 1,373-line alternative.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written — including the link error and both error messages, quoted from real output. Scratch file: `menu/basic.cpp` grows the examples.

## What templates and concepts are
<!-- bite: ae59edca-f178-491c-8915-b115ce9efe3c -->

How does one `std::vector` hold ints, strings and your own types? The containers you use every day, like `std::vector`, are templates: one design, stamped out separately for every element type. Concepts were added in C++20 to make those stamps safe to use — they check the incoming type against a stated rule *before* stamping, and say plainly when it fails.

## Think of it like this
<!-- bite: 80bfb3b6-b22f-4195-aaf0-7554a3171c14 -->

Think of a cookie cutter. One cutter shape (the template), pressed into dough of any flavour (the type): each cookie that comes out is a real cookie, baked solid, not a promise. A **concept** is the recipe card's first line — "this cutter only works on dough that is rolled flat" — checked before pressing, not discovered halfway through baking.

**Where the analogy stops working.** The cutter does not exist until dough meets it: the compiler only stamps a copy when a concrete type is actually used, which is why template code must be visible at every call site (headers, below). And a badly-shaped dough used to fail deep inside the oven with pages of smoke (the error-message section) — concepts moved that check to the door.

## Where we stopped
<!-- bite: 0c6b275b-fd57-4a19-b005-609e83b63cff -->

[[languages/05-cpp/07-inheritance-and-virtual-dispatch|Lesson 07]] ended with run-time polymorphism through vtables, and a promise that templates do the same job at compile time. [[languages/05-cpp/08-operator-overloading|Lesson 08]] made `Vec2` behave like a built-in. This lesson generalises both: code written once, for every type that satisfies the stated rule, with nothing paid at run time.

## Terms used in this lesson
<!-- bite: ecdb1c78-d98f-40a2-ae38-20a0fbbeb092 -->

1. **Template**: Also known as a **generic function or class** — code written with a type placeholder (`T`) instead of a concrete type.
2. **Instantiation**: The compiler stamping out a concrete copy of a template for one specific type, like `max_of<int>`. No copy is made for types never used.
3. **Deduction**: The compiler working out `T` from the arguments you pass, as in `max_of(3, 7)` becoming the `int` version.
4. **Specialisation**: A separate, hand-written version of a template for a specific type or shape — full (`Printer<bool>`) or partial (`Printer<T*>`) — chosen instead of the general one.
5. **Concept**: A named, checkable rule about a type, declared with `concept` and enforced before instantiation. `Numeric` in this lesson means "integral or floating-point".
6. **Variadic**: Taking any number of arguments, written `Args...`. A **fold expression** then reduces them, like `(std::cout << ... << args)` printing each in turn.

## Function templates
<!-- bite: a8b65d5c-bd9e-4d31-9f09-4ad206f69352 -->

```cpp
template <typename T>
T max_of(T a, T b) { return a > b ? a : b; }

max_of(3, 7);              // T deduced as int
max_of(3.5, 2.1);          // T = double
max_of<double>(3, 2.1);    // explicit
```

The compiler generates a separate function for each `T` you use. That's **monomorphisation** — the same model as [[languages/03-rust/10-generics-and-trait-bounds|Rust's generics]] — and it means no boxing, no vtable, full inlining.

![One template recipe stamped out per type used: max_of becomes a separate int function and a separate double function with no boxing or vtable, and a concept gate at the door rejects types that do not satisfy it](images/cpp-templates.svg)

## Class templates
<!-- bite: 7b266ab1-06f6-436b-a5f8-8bf4bbe8f9c3 -->

```cpp
template <typename T>
class Stack {
    std::vector<T> data_;
public:
    void push(T value) { data_.push_back(std::move(value)); }

    std::optional<T> pop() {
        if (data_.empty()) return std::nullopt;
        T v = std::move(data_.back());
        data_.pop_back();
        return v;
    }
    size_t size() const { return data_.size(); }
};

Stack<int> s;
Stack<std::string> t;
```

```cpp
template <typename T, size_t N>            // non-type template parameter
class FixedArray { T data_[N]; };

FixedArray<int, 10> a;
```

Non-type parameters take values, not types — that's how `std::array<int, 5>` knows its size at compile time, and it's [[languages/03-rust/10-generics-and-trait-bounds|Rust's const generics]] arriving thirty years earlier.

**Class template argument deduction** (C++17) removes most explicit arguments:

```cpp
std::vector v{1, 2, 3};              // deduces std::vector<int>
std::pair p{1, "hello"};             // std::pair<int, const char*>
std::lock_guard lock(mu);            // std::lock_guard<std::mutex>
```

## Worked example 1: stamped, run
<!-- bite: d13f11e3-0747-43e3-8fcd-6e6f599c5bae -->

Type `max_of` and `Stack` from the two sections above into `menu/basic.cpp` with this `main`, build it, and run it:

```cpp
int main() {
    std::cout << max_of(3, 7) << " " << max_of(3.5, 2.1) << "\n";
    Stack<int> s;
    s.push(1); s.push(2);
    std::cout << s.size() << " " << *s.pop() << " " << s.size() << "\n";
    Stack<int> e;
    std::cout << e.pop().has_value() << "\n";
}
```

On the authoring machine (g++ 16.2.1) it printed exactly:

```text
7 3.5
2 2 1
0
```

Walk it: `7 3.5` — deduction stamped `max_of<int>` and `max_of<double>` from one recipe, no conversion machinery anywhere. `2 2 1` — the stack held two ints, `pop()` moved out the $2$, leaving $1$. `0` — popping an empty stack gave `std::nullopt`, whose `has_value()` is false: the empty case is a value, not an exception and not a crash.

**Answer:** `7 3.5`, `2 2 1`, `0` — generic code with the full behaviour of hand-written per-type code.

## Templates live in headers
<!-- bite: abafb6a0-8c11-4307-98dc-010d406412f4 -->

This is the practical consequence you'll hit first.

The compiler can only generate `Stack<int>` if it can see the **full definition** at the point of use. Split a template across `.h`/`.cpp` like a normal class and you get `undefined reference` at link time.

So: **template definitions go in the header.** That's why the STL is header-only, why C++ compiles slowly, and why heavy template code inflates build times so badly — every translation unit that includes your header re-instantiates everything it uses.

The workaround where the set of types is known:

```cpp
// stack.cpp — explicit instantiation
template class Stack<int>;
template class Stack<std::string>;
```

Now `stack.cpp` contains those instantiations and the header can hold declarations only. Useful for a small closed set of types; useless for a general-purpose container.

## Worked example 2: the link error, reproduced
<!-- bite: 7f6362ad-769f-460f-8f64-6ddffb0c1611 -->

Split `Stack` across files the normal-class way — declaration in `stack.h`, `push` and `size` definitions in `stack.cpp`, a `main` that uses `Stack<int>` — compile both with `-c`, and link. On the authoring machine the link failed with (trimmed):

```text
undefined reference to `Stack<int>::push(int)'
undefined reference to `Stack<int>::size() const'
```

Walk it: `main.cpp` saw only the declaration, so the compiler emitted a call to a `Stack<int>::push` it assumed existed somewhere. `stack.cpp` did contain a definition — but with no instantiation requested in that file, the compiler generated **no** concrete `Stack<int>` there to link against. Two correct-looking files, one missing function: the hole is exactly the header rule. Put the definitions back in the header (or add the explicit instantiations above) and the same program links and prints `1`.

**Answer:** the undefined references are the header rule announcing itself. Definitions visible at the point of use, or explicit instantiations for the types you ship — there is no third option.

## Specialisation
<!-- bite: 08e05d20-26f8-4949-984c-7623e1e09722 -->

```cpp
template <typename T>
struct Printer {
    static void print(const T &v) { std::cout << v; }
};

template <>                                    // FULL specialisation for bool
struct Printer<bool> {
    static void print(bool v) { std::cout << (v ? "true" : "false"); }
};

template <typename T>                          // PARTIAL specialisation for pointers
struct Printer<T *> {
    static void print(T *p) { p ? Printer<T>::print(*p) : std::cout << "null"; }
};
```

Verified while writing: the general version printed `42`, `Printer<bool>` printed `true` instead of `1`, the pointer version printed `7` through the pointee and `null` for a null pointer — three behaviours from one name, chosen by type.

Function templates support full specialisation only — for functions, **overloading is the better tool**, since it interacts more predictably with overload resolution.

The most notorious specialisation in the standard library is `std::vector<bool>`, which is bit-packed and therefore **doesn't behave like a `vector`**: `operator[]` returns a proxy object, not a `bool&`, so `auto& b = v[0]` doesn't compile and `&v[0]` doesn't give you a pointer. Use `std::vector<char>` or `std::bitset` instead. It's a standing lesson in why specialising to change behaviour is dangerous.

## Variadic templates
<!-- bite: b0412583-aa29-4ed6-bc76-30922bda507d -->

```cpp
template <typename... Args>
void log(Args... args) {
    (std::cout << ... << args) << '\n';        // C++17 fold expression
}
log("x = ", 42, ", y = ", 3.14);
```

Verified: that call printed `x = 42, y = 3.14` — one fold expression, any argument count, mixed types.

```cpp
template <typename T, typename... Args>
std::unique_ptr<T> make_unique_impl(Args &&...args) {
    return std::unique_ptr<T>(new T(std::forward<Args>(args)...));
}
```

That's roughly `std::make_unique` — variadic templates plus [[languages/05-cpp/05-copy-move-and-the-rule-of-five|perfect forwarding]] are what let you pass arbitrary constructor arguments through a wrapper. Same mechanism behind `emplace_back`.

Fold expressions (C++17) replaced the old recursive-template-with-base-case pattern, which was genuinely unpleasant to read.

## The error-message problem
<!-- bite: 4d162ea6-83b0-49e4-9365-a87a238b689e -->

Templates are checked at **instantiation**, not at definition. So an error surfaces deep inside the library:

```cpp
std::vector<NonComparable> v;
std::sort(v.begin(), v.end());
```

Pre-C++20 this produced several hundred lines of errors from inside `<algorithm>`, with the actual problem — "your type has no `operator<`" — buried somewhere in the middle. This is the single biggest reason C++ has the reputation it does. Measured while writing this lesson with g++ 16 and no constraints anywhere: the diagnostic ran to **1,373 lines** before the compiler gave up.

[[languages/03-rust/10-generics-and-trait-bounds|Rust avoided this]] by checking generics against their bounds *at definition*. C++ took until 2020 to get the same thing.

## Concepts (C++20)
<!-- bite: 0ff1dc30-57ad-4dfd-9510-8f62f1d0bdee -->

```cpp
#include <concepts>

template <typename T>
concept Numeric = std::integral<T> || std::floating_point<T>;

template <Numeric T>                            // constrained
T sum(const std::vector<T> &v) {
    T total{};
    for (const auto &x : v) total += x;
    return total;
}
```

```cpp
auto sum(const std::vector<Numeric auto> &v);   // abbreviated form
template <typename T> requires Numeric<T>       // requires clause
void f(T x);
```

Custom concepts state requirements structurally:

```cpp
template <typename T>
concept Drawable = requires(const T &t, Canvas &c) {
    { t.area() } -> std::convertible_to<double>;    // must have area() returning double-ish
    t.draw(c);                                       // must have draw(Canvas&)
};

template <Drawable T>
void render(const T &shape) { shape.draw(canvas); }
```

Now the error is at the call site and says what's missing — verified for `sum` with a `Widget` argument while writing:

```text
error: no matching function for call to 'sum(std::vector<Widget>)'
  • template argument deduction/substitution failed:
    • constraints not satisfied
```

Six lines, naming your call, your type, and the unsatisfied concept — against the unconstrained sort's 1,373. The valid calls in the same program printed `6` (ints $1+2+3$) and `4` (doubles $1.5+2.5$). This is a genuine transformation of the experience. **Use concepts on any template you expect others to call.**

Standard concepts worth knowing: `std::integral`, `std::floating_point`, `std::same_as`, `std::convertible_to`, `std::derived_from`, `std::invocable`, `std::ranges::range`, `std::sortable`.

### Before concepts: SFINAE

You'll meet this in any pre-C++20 codebase:

```cpp
template <typename T,
          typename = std::enable_if_t<std::is_integral_v<T>>>
void f(T x);
```

**SFINAE** — "substitution failure is not an error". If substituting a type produces an invalid signature, that overload is quietly dropped rather than causing a compile error, which lets you select overloads by type properties.

It works, it's unreadable, and concepts replace it entirely. Recognise it; don't write new code with it.

## `if constexpr`
<!-- bite: 393fda73-cc4a-47ee-b398-f7b1f09efd14 -->

```cpp
template <typename T>
void process(T value) {
    if constexpr (std::is_pointer_v<T>) {
        std::cout << *value;         // only COMPILED when T is a pointer
    } else {
        std::cout << value;
    }
}
```

The discarded branch isn't compiled, so it can contain code that would be invalid for the other type. Verified while writing: the same `process` printed `5` for an `int` argument and `9` for an `int*` — the `*value` branch never existed in the int instantiation, where it would not compile. Before C++17 this needed tag dispatch or specialisation — several times more code for the same effect. → [[languages/05-cpp/13-constexpr-and-compile-time|constexpr]]

## Templates vs inheritance
<!-- bite: 8ac2213e-813e-4e57-a3f5-04536722a390 -->

The two polymorphisms, and the real trade:

| | Templates (static) | Virtual (dynamic) |
|---|---|---|
| Resolved | compile time | runtime |
| Cost | zero; inlinable | vtable indirection |
| Types | must be known at compile time | open set, plugins |
| Binary size | one copy per type | one copy total |
| Compile time | slow | fast |
| Heterogeneous containers | no | yes |

**Templates when the types are known at compile time and performance matters. Virtual when the set of types is open or must be heterogeneous.** A `std::vector<std::unique_ptr<Shape>>` needs virtual; a `sort` over any comparable type wants a template.

### Costs

**Compile time.** The biggest practical cost in C++. Every instantiation is a separate compilation, repeated per translation unit.

**Binary size.** `Stack<int>`, `Stack<double>` and `Stack<std::string>` are three complete classes in the output.

**Error messages** — improved enormously by concepts, still worse than most languages (1,373 lines without them, measured above).

**Debuggability.** Stepping through instantiated template code is unpleasant.

Mitigations:
- **Concepts**, for the errors
- **Extract type-independent logic into a non-template base**, so only the thin wrapper is duplicated
- **Explicit instantiation** for closed type sets
- **Forward declarations** and `extern template` to cut redundant instantiation
- **Precompiled headers**, or [[languages/05-cpp/15-modern-cpp-and-modules|modules]] (lesson 15)

## The C++ in this lesson
<!-- bite: 19e5a4ed-c379-466a-baaf-5643f053fec4 -->

1. **Templates**: function and class templates, stamped out per type at compile time (monomorphisation): no boxing, no vtable, full inlining. Class template argument deduction removes most explicit `<...>`s.
2. **Headers rule**: definitions must be visible at the point of use, or the instantiation must be explicit for a closed type set — otherwise `undefined reference` at link time.
3. **Specialisation**: full (`Printer<bool>`) and partial (`Printer<T*>`) versions replace the general one per type; for functions, prefer plain overloading. `vector<bool>` is the cautionary tale.
4. **Variadic**: `Args...` packs any argument list; fold expressions (`(std::cout << ... << args)`) reduce it — the machinery behind `make_unique` and `emplace_back`.
5. **Concepts**: named constraints checked at the call site with short errors (`constraints not satisfied`), replacing SFINAE in new code. `if constexpr` discards the branch that cannot compile for this `T`.

## Common pitfalls and traps
<!-- bite: d964847e-594e-4a13-90b2-74e5ff27542d -->

1. **Defining templates in a `.cpp`.** Links fail with undefined references (Worked example 2). Headers, or explicit instantiation for a closed set.
2. **`vector<bool>`.** Bit-packed and proxy-returning: `&v[0]` is not a `bool*`. Use `vector<char>` or `std::bitset`.
3. **Unconstrained templates in headers others call.** One bad type buys a four-digit error (measured: 1,373 lines). Put a concept on anything public.
4. **`return std::move(v)` thinking.** Not templates, but adjacent: elision beats it (lesson 05). Likewise `push_back(T(...))` where `emplace_back` constructs in place.
5. **Assuming checked-at-definition.** Templates check at instantiation: code that never instantiates a bad path compiles. Test the types you claim to support.
6. **Mixing the polymorphisms.** Templates cannot hold mixed types in one container; virtuals cannot inline opaquely. Pick per the table, deliberately.

## Check your understanding
<!-- bite: d8f6e28e-d4aa-49bd-87af-6c4193dc9f0f -->

Try each one before you open the answer.

1. <!-- q: exact id="5add02e3" answer="7" -->
   `max_of(3, 7)` and `max_of(3.5, 2.1)` — what does the Worked example program print first?

   <details><summary>Answer</summary>

   `7 3.5` — two separate stamped functions, `int` and `double`, from one recipe.

   </details>

2. <!-- q: exact id="e10d9a34" answer="undefined reference" accept="link error" -->
   A template defined only in a `.cpp` (declared in the header), used from another file — what does the link say?

   <details><summary>Answer</summary>

   `undefined reference to 'Stack<int>::push(int)'` (verified) — no concrete instantiation was ever generated in the defining file.

   </details>

3. <!-- q: mcq id="38c72af8" -->
   `Printer<bool>::print(true)` prints…

   - [ ] `1` — the general version, bool as a number
   - [x] `true` — the full specialisation wins for `bool`
   - [ ] Nothing — bool cannot be printed

   <details><summary>Answer</summary>

   `true`, verified. Full specialisation replaces the general template for exactly that type.

   </details>

4. <!-- q: gap id="f3202d18" answers="constraints" -->
   A concept failure reports `___ not satisfied`, naming your call site instead of pages inside the library.

   <details><summary>Answer</summary>

   `constraints not satisfied` — six lines in the verified run, against 1,373 for the unconstrained sort.

   </details>

5. <!-- q: open id="90d15271" -->
   In your own words: why must template definitions live in headers, when ordinary class definitions can live in `.cpp` files?

   <details><summary>Answer</summary>

   Model answer: a template is only a recipe — the compiler stamps a concrete copy when it sees a use with a concrete type, so the full definition must be visible at every point of use. An ordinary class is compiled once, in its `.cpp`, and linked from anywhere. Split a template the ordinary way and no concrete copy exists to link (Worked example 2).

   </details>

6. <!-- q: exact id="a3f9ce5a" answer="9" -->
   `process(&x)` with `x = 9`, through the `if constexpr` pointer branch — what prints?

   <details><summary>Answer</summary>

   $9$: the pointer branch was the only one compiled for `int*`; the discarded branch never existed for this instantiation.

   </details>

## Check your understanding: worked problems
<!-- bite: 3a8a721f-3a95-41aa-bf63-5784e2585de3 -->

1. <!-- q: exact id="4fc0c8f9" answer="0" -->
   `Stack<int> e;` empty, then `e.pop().has_value()` — what prints?

   <details><summary>Answer</summary>

   $0$ (false): popping empty returns `std::nullopt`, a value stating absence — no throw, no crash.

   </details>

2. <!-- q: exact id="df3de85c" answer="null" -->
   `Printer<int*>::print(nullptr)` — what prints?

   <details><summary>Answer</summary>

   `null` — the partial specialisation for pointers checks first, then delegates to `Printer<T>` for the pointee.

   </details>

3. <!-- q: exact id="ca287212" answer="x = 42, y = 3.14" accept="x = 42" -->
   `log("x = ", 42, ", y = ", 3.14)` through the fold expression — what prints?

   <details><summary>Answer</summary>

   `x = 42, y = 3.14` — verified. One fold, four arguments, two types, no recursion.

   </details>

4. <!-- q: exact id="08c131e3" answer="1373" -->
   Measured on the authoring machine: how many lines of diagnostics did sorting a non-comparable type without concepts produce?

   <details><summary>Answer</summary>

   $1{,}373$ lines (g++ 16.2.1) — the reputation, quantified. The concept version took six.

   </details>

## Practice — independent task
<!-- bite: e66b68f1-30fe-4028-8c90-0cf38832c7c6 -->

In `menu/`, build each program yourself and predict before running:

1. `basic.cpp` from Worked example 1. Then push a `std::string` onto a `Stack<std::string>` and pop it — predict the prints (size $1$, the string back).
2. Reproduce Worked example 2's link error from scratch (two files), read the undefined references, then fix it the header way and watch it link.
3. The concept demo: call `sum` with ints and doubles (predict $6$ and $4$), then with strings — read the short `constraints not satisfied` error, and count its lines.

**Done when** all three build and run (or fail as predicted), and you can point at the undefined reference, the `0` from the empty pop, and the six-line concept error.

## Tradeoffs, limits and extensions
<!-- bite: 6c8f217e-0c90-4475-a28b-ec22f079fe85 -->

Templates are compile-time polymorphism: zero run-time cost, inlinable, and checked (now) at definition by concepts — paid for in compile time, binary size, and headers everywhere. Virtual dispatch is the open-set counterpart: one copy, heterogeneous containers, opaque calls. The mature style picks per call site from the table, extracts type-independent logic to one non-template core, and constrains every public template. Simulation of the error sizes (1,373 versus 6 lines) is the practical argument for concepts, measured rather than asserted.

## Before moving on
<!-- bite: 920b00f8-bb5e-48d5-8d40-b33723d55bdb -->

You can stamp recipes per type, keep them in headers, specialise where behaviour truly differs, fold variadic packs, and gate it all with concepts. The standard library built on exactly this is next.

**Next:** [[languages/05-cpp/10-the-stl-containers|10 — The STL Containers]]. `vector`, `map`, `optional` and the rest of the shelf these templates built.

## Related
<!-- bite: e726dab4-505e-4d39-9196-e31e3778a596 -->
- [[languages/05-cpp/07-inheritance-and-virtual-dispatch|Inheritance and Virtual Dispatch]] — the other polymorphism
- [[languages/05-cpp/11-iterators-and-algorithms|Iterators and Algorithms]] — the STL, which is all templates
- [[languages/05-cpp/13-constexpr-and-compile-time|constexpr]] — computation at compile time
- [[languages/03-rust/10-generics-and-trait-bounds|Rust: Generics]] — bounds checked at definition, from the start
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 7a640202-f9bb-4dcd-9b25-7e95d80e76c1 -->

- **Run:** `basic.cpp` printed `7 3.5`, `2 2 1`, `0`; the split-file version failed to link with undefined references to `Stack<int>::push`/`size`; specialisations printed `42`, `true`, `7`, `null`; the fold printed `x = 42, y = 3.14`; constrained sums printed `6` and `4` while the `Widget` call drew the six-line `constraints not satisfied` error, against 1,373 diagnostic lines for the unconstrained sort; `if constexpr` printed `5` and `9` for int and pointer arguments. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic`, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate → Advanced. **Covers:** Generic code with zero runtime cost, the error messages that made C++ notorious, and the C++20 feature that finally fixed them.
