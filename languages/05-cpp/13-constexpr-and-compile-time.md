---
id: 94c12076-9806-428d-b94b-d4ca6af80ae3
---

# `constexpr` and Compile-Time Computation

**Compile-time computation is getting the compiler to work out a value while it builds your program, instead of the program working it out every time it runs. `constexpr` is the C++ keyword that marks code as allowed to run this way.**

## Before you start
<!-- bite: 3c557dc3-eae4-4e5b-9684-932a1e0c2bb7 -->

You need functions and templates from [[languages/05-cpp/09-templates-and-concepts|lesson 09]] (the old compile-time mechanism, below) and `std::array` from [[languages/05-cpp/10-the-stl-containers|lesson 10]]. `static_assert` appears here for the first time as a checking tool.

After this lesson you will be able to:

1. Write a `constexpr` function usable at compile time and run time from one body.
2. Force compile-time evaluation with `constexpr` variables and `consteval`, and read the refusal.
3. Build lookup tables (squares, CRC) with an immediately-invoked `constexpr` lambda.
4. Use `static_assert` and type traits to turn silent bugs into compile errors.

Every claim below was compiled and run with `g++` 16.2.1 while this lesson was written (`-std=c++20`, and `-std=c++23` where noted) — the CRC table's first entry matching its known constant included.

## What compile-time computation is
<!-- bite: 26671c8c-b267-425b-a262-98680cb45771 -->

Can the compiler do the work before the program runs? It can make programs faster and catch mistakes before the program ever runs. A `constexpr` factorial evaluated while building is checked by `static_assert` before your program exists; the same function called with a runtime value simply runs. This lesson is that split — and the accidental discovery that preceded it by twenty years.

### The accident

C++ templates turned out to be Turing-complete — discovered, not designed, in 1994. That gave rise to **template metaprogramming**: computation expressed as recursive template instantiation.

```cpp
template <int N>
struct Factorial { static constexpr int value = N * Factorial<N-1>::value; };

template <>
struct Factorial<0> { static constexpr int value = 1; };

int x = Factorial<5>::value;      // 120, computed by the COMPILER
```

It works, and it's a functional language with terrible syntax, no debugger, and error messages measured in screenfuls. For twenty years this was the only way to compute at compile time.

## Think of it like this
<!-- bite: 5e1102b8-3d1e-4eaf-8b2f-c8751722a052 -->

Think of a bakery that offers two counters. At the first, you order a cake shape and the baker stamps it out of a mould while you watch — the cake exists before the shop opens. At the second, the same recipe is read aloud and baked to order while you wait. Same recipe, two moments of work. `constexpr` is the recipe written so the first counter *can* do it; a `constexpr` variable is insisting it does.

**Where the analogy stops working.** A baker cannot refuse your order at closing time with a compiler error. `consteval` can: ask it to bake at run time with a value that only exists then, and the build itself fails (Worked example 2). And the mould-counter (template metaprogramming above) had no recipe readable by humans at all — recursion in type syntax, debugged by squinting.

## Where we stopped
<!-- bite: 85df4ded-0f8b-4fcb-bba7-19c9529e91b2 -->

[[languages/05-cpp/09-templates-and-concepts|Lesson 09]] stamped templates per type and previewed `if constexpr`. This lesson is the deliberate version of that accident: ordinary functions, marked `constexpr`, evaluated while building. Scratch file: `menu/fact.cpp`.

## Terms used in this lesson
<!-- bite: d3607e92-914c-4847-97b0-f17f0d5e7bf2 -->

1. **Constant evaluation**: The compiler running your function during compilation, producing a value that is baked into the program.
2. **`constexpr`**: The keyword marking a variable, function or constructor as *usable* in constant evaluation. On a function it is permission, not a demand.
3. **`consteval`**: The stricter keyword (C++20): every call must be a constant evaluation. A runtime argument is a compile error.
4. **`constinit`**: A promise that a static variable is initialised at compile time (no dynamic-order hazards), though its value may change later. Met in passing; `constexpr` objects are also `constinit`.
5. **Template metaprogramming**: The pre-`constexpr` technique of computing with recursive template instantiations — powerful, unreadable, mostly replaced.
6. **Type trait**: A compile-time predicate or transformation in `<type_traits>`, like `std::is_pointer_v<T>` — patterns `if constexpr` and concepts branch on.

## `constexpr`
<!-- bite: 14d22b8a-c725-48b1-9afc-d6f86787ac8c -->

C++11 introduced a far better answer: **write ordinary functions and mark them `constexpr`.**

```cpp
constexpr int factorial(int n) {
    return n <= 1 ? 1 : n * factorial(n - 1);      // C++11: single return only
}

constexpr int x = factorial(5);        // computed at COMPILE time
int y = factorial(runtime_value);       // same function, computed at RUNTIME
```

`constexpr` means **"can be evaluated at compile time"**, not "must be". The same function serves both, which is the whole point — one implementation, no duplication.

C++14 lifted the single-expression restriction, and now it's just normal code:

```cpp
constexpr int factorial(int n) {
    int result = 1;
    for (int i = 2; i <= n; ++i) result *= i;      // loops, locals, branches — all fine
    return result;
}
```

Compare that with the template version. Same computation, readable, debuggable, and it works at runtime too.

![One constexpr function evaluated in two lanes: a constexpr variable forces compile-time evaluation checked by static_assert, while the same function called with a runtime value runs at run time instead](images/cpp-constexpr.svg)

## Worked example 1: factorial, both eras, run
<!-- bite: 0c88b442-fd1d-4e23-8cf1-ba570bc351df -->

Type this as `menu/fact.cpp` (the loop `factorial`, the recursive `Factorial` struct, two asserts, and a `main` that uses the result as an array size), build it, and run it:

```cpp
#include <iostream>
constexpr int factorial(int n) {
    int result = 1;
    for (int i = 2; i <= n; ++i) result *= i;
    return result;
}
template <int N>
struct Factorial { static constexpr int value = N * Factorial<N-1>::value; };
template <>
struct Factorial<0> { static constexpr int value = 1; };
static_assert(factorial(5) == 120);
static_assert(Factorial<5>::value == 120);
int main() {
    constexpr int x = factorial(5);
    int runtime = 4;
    std::cout << x << " " << factorial(runtime) << " " << Factorial<5>::value << "\n";
    int arr[factorial(3)];
    std::cout << sizeof(arr) / sizeof(arr[0]) << "\n";
}
```

On the authoring machine (g++ 16.2.1) it built — both `static_assert`s passed at compile time, which is the checking half of the lesson — and printed exactly:

```text
120 24 120
6
```

Walk it: `static_assert(factorial(5) == 120)` ran the loop version during compilation; `Factorial<5>::value` is the 1994 recursive version arriving at the same $120$ through five nested instantiations. In `main`, `x` was forced compile-time by its `constexpr`, `factorial(runtime)` ran the identical function at run time and got $24$ for $4!$, and the array bound `factorial(3)` sized `arr` at $6$ elements before the program started.

**Answer:** `120 24 120`, then `6` — one readable function serving both lanes, checked before the program existed.

## Forcing compile-time evaluation
<!-- bite: e28981fe-344b-4e15-9590-8441534636e8 -->

```cpp
constexpr int a = factorial(5);        // ERROR if it can't be done at compile time
int b = factorial(5);                   // MAY be computed at compile time, or not
```

`constexpr` on the *variable* is what requires it. C++20 added `consteval` to force it at the function level:

```cpp
consteval int must_be_compile_time(int n) { return n * 2; }

int a = must_be_compile_time(5);        // fine
int b = must_be_compile_time(runtime);  // COMPILE ERROR
```

Use `consteval` for things that are meaningless at runtime — compile-time validation, code generation.

```cpp
constexpr int f(int n) {
    if consteval { return compile_time_impl(n); }   // C++23: different implementations
    else         { return runtime_impl(n); }
}
```

## Worked example 2: refused, then branched
<!-- bite: b864ff46-0eb0-4601-b97a-94f15252d4cb -->

Two refusals and one branch, all verified while writing. First, the `consteval` call with a runtime argument:

```text
error: call to consteval function 'must_be_compile_time(runtime)' is not a constant expression
note: the value of 'runtime' is not usable in a constant expression
```

The constant call in the same program (`must_be_compile_time(5)`) compiled fine — the error names the exact argument that could not be known at build time. Second, the C++23 `if consteval` branch (built `-std=c++23`): a `constexpr int a = f(5)` took the compile-time implementation ($5 \times 10 = 50$ printed), while `f(runtime)` on the same function took the runtime one (printed $6$). One function, two bodies chosen by the evaluation lane — possible only because the lane is known when the branch is taken.

**Answer:** the refusal quotes the runtime variable by name; the branch prints `50 6` — compile-time and run-time implementations of one function, selected by context.

## What's allowed
<!-- bite: af2f431f-5dbb-4697-8845-fd3685dd36c5 -->

The restrictions have shrunk dramatically:

| Version | Allows |
|---|---|
| C++11 | a single return statement, basically |
| C++14 | loops, locals, multiple statements, mutation |
| C++17 | `if constexpr`, lambdas |
| C++20 | **allocation** (if freed within the same evaluation), `try/catch`, virtual calls, `std::vector` and `std::string` |
| C++23 | `static_assert` in more places, relaxed further |

Still not allowed: I/O, `reinterpret_cast`, `goto`, uninitialised variables, and any allocation that escapes the constant evaluation.

That C++20 allocation rule is the subtle one — you *can* use a `std::vector` inside a `constexpr` function, but it must be destroyed before the evaluation ends. Verified while writing: a `constexpr` function building a local `std::vector<int>{1, 2, 3, 4}` and summing it passed `static_assert(sum == 10)` and printed $10$ at run time — the vector lived and died inside the evaluation. You can compute with it; you can't return one as a compile-time constant.

## `if constexpr`
<!-- bite: 27015c2c-66be-4b91-8133-98a3c8864469 -->

```cpp
template <typename T>
auto get_value(T t) {
    if constexpr (std::is_pointer_v<T>) {
        return *t;               // this branch is only COMPILED when T is a pointer
    } else {
        return t;
    }
}
```

The discarded branch isn't compiled, so it can contain code that would be invalid for the other type. Before C++17 this required tag dispatch or template specialisation — several times the code for the same effect. → [[languages/05-cpp/13-constexpr-and-compile-time|constexpr]]

Not to be confused with a plain runtime `if` on a `constexpr` condition, which compiles both branches.

## `static_assert`
<!-- bite: 73c1bf07-896b-4576-b17f-e6037be30b25 -->

```cpp
static_assert(sizeof(void *) == 8, "64-bit only");
static_assert(factorial(5) == 120);
static_assert(std::is_trivially_copyable_v<Widget>,
              "Widget must be trivially copyable for memcpy serialisation");
```

Compile-time assertions, with your message in the error. Excellent for enforcing invariants a comment would otherwise carry — struct sizes for a wire format, type properties an algorithm depends on.

## Type traits
<!-- bite: f6ae279e-2fb0-424f-981d-95b3405e1112 -->

The compile-time reflection library:

```cpp
#include <type_traits>

std::is_integral_v<T>              std::is_pointer_v<T>
std::is_same_v<T, U>               std::is_base_of_v<Base, Derived>
std::is_trivially_copyable_v<T>    std::is_move_constructible_v<T>
std::remove_const_t<T>             std::remove_reference_t<T>
std::decay_t<T>                    std::conditional_t<B, T, F>
std::underlying_type_t<Enum>
```

```cpp
template <typename T>
void serialise(const T &v, std::byte *out) {
    static_assert(std::is_trivially_copyable_v<T>, "cannot memcpy this type");
    std::memcpy(out, &v, sizeof v);
}
```

That `static_assert` turns a silent, catastrophic bug — `memcpy`ing a type with a pointer or a vtable — into a clear compile error. This is the most practically valuable thing in `<type_traits>`.

Since C++20, [[languages/05-cpp/09-templates-and-concepts|concepts]] are the better interface for constraining templates, but traits remain the underlying vocabulary.

## `constexpr` containers and `std::array`
<!-- bite: 6e117b32-07d0-4a78-ac7f-13f0dae6c3a9 -->

```cpp
constexpr std::array<int, 5> squares = [] {
    std::array<int, 5> a{};
    for (int i = 0; i < 5; ++i) a[i] = i * i;
    return a;
}();                                    // immediately-invoked constexpr lambda
```

That IIFE pattern is how you build a compile-time lookup table with ordinary imperative code. Before C++14 you'd have needed template recursion or a macro.

```cpp
constexpr auto build_crc_table() {
    std::array<uint32_t, 256> t{};
    for (uint32_t i = 0; i < 256; ++i) {
        uint32_t c = i;
        for (int k = 0; k < 8; ++k) c = (c & 1) ? (0xEDB88320u ^ (c >> 1)) : (c >> 1);
        t[i] = c;
    }
    return t;
}
constexpr auto crc_table = build_crc_table();     // zero runtime cost
```

A CRC table computed by the compiler, from readable code. That's what this feature is for. Verified while writing: `crc_table[1]` held `0x77073096` — the published CRC-32 table's second entry — checked by `static_assert` before the program ran, and `squares[3]` printed $9$.

## What it's actually good for
<!-- bite: 0bc35758-84ca-400f-a968-2226ea9be04d -->

**Lookup tables** — computed at build time instead of shipped as a literal or built at startup.

**Compile-time validation:**

```cpp
consteval bool valid_ip(std::string_view s) { /* parse */ }
static_assert(valid_ip("192.168.1.1"));
```

**Removing startup work** — configuration parsing, table generation, string hashing:

```cpp
constexpr uint64_t hash(std::string_view s) {
    uint64_t h = 14695981039346656037ULL;
    for (char c : s) { h ^= static_cast<uint64_t>(c); h *= 1099511628211ULL; }
    return h;
}

switch (hash(input)) {                    // switch on strings, via compile-time hashing
    case hash("start"): ...; break;
    case hash("stop"):  ...; break;
}
```

Verified while writing: switching on the FNV hash of a runtime string `"stop"` selected the `halt` branch — the case labels were evaluated at compile time, the dispatch at run time.

**Units and dimensional analysis** — encoding physical units in types so a compile error catches adding metres to seconds. (`std::chrono` is the standard library's own example: adding a `seconds` to a `milliseconds` converts correctly, and adding a `seconds` to an `int` doesn't compile.)

## Templates vs inheritance
<!-- bite: 42ab94f0-ecfe-4885-ba20-f84f57f52b26 -->

Computational polymorphism's other half, with the table from [[languages/05-cpp/09-templates-and-concepts|lesson 09]]: templates resolve at compile time (zero cost, closed by use; the compiler is the consumer), virtuals at run time (open set, one copy). `constexpr` sits with the templates: everything it computes is known before the program exists — which is why its errors are build errors, and its costs are build costs (below).

### Costs

**Compile time.** You've moved work from run time to build time, and build time is a cost you pay on every build. Heavy `constexpr` computation makes builds slow.

**Debuggability.** You cannot step through compile-time evaluation. `static_assert` and printing from a `constexpr` function forced to run at runtime are the debugging tools, and they're thin.

**Error messages.** Better than template metaprogramming, still not good — "expression did not evaluate to a constant" with a long note trail.

**Don't `constexpr` everything.** It's for values genuinely needed at compile time or that measurably help startup. Marking every small function `constexpr` inflates build times for nothing.

## The C++ in this lesson
<!-- bite: 3f789a7f-c757-40bd-a193-3ba0fa995b38 -->

1. **The keyword**: `constexpr` permits compile-time evaluation of ordinary code (loops, locals, branches since C++14; transient allocation since C++20). The same function still runs at run time.
2. **Forcing**: a `constexpr` variable demands it; `consteval` demands it per call (runtime argument = compile error, quoted above); `if consteval` (C++23) picks different bodies per lane.
3. **Checking**: `static_assert` with your message, over values and over type traits (`is_trivially_copyable_v` guarding a `memcpy` is the canonical use).
4. **Building tables**: immediately-invoked `constexpr` lambdas and functions stamp out `std::array` tables (squares, CRC) with zero run-time cost.
5. **Uses**: lookup tables, compile-time validation (`consteval` parsers), startup-work removal (string-hash switches), units in types. Costs: build time, thin debugging, long error notes. Mark only what genuinely belongs at compile time.

## Common pitfalls and traps
<!-- bite: bd5f7a84-72f4-43b9-968b-4e8b94a389c9 -->

1. **Expecting `constexpr` to mean "always compile-time".** On a function it means *can*. Demand it with a `constexpr` variable, or force it with `consteval`.
2. **Returning an allocation from constant evaluation.** A `vector` built inside may live and die there (verified); one that escapes the evaluation is refused.
3. **`const` mistaken for compile-time.** `const int x = f(runtime);` is run-time const. Only `constexpr`/`consteval` contexts guarantee build-time evaluation.
4. **Marking everything `constexpr`.** Build time is the bill; optimisation flags and debuggers see less. Reserve it for tables, validation, and proven startup wins.
5. **Plain `if` where `if constexpr` was meant.** A runtime `if` compiles both branches — the invalid one included. In templates, `if constexpr` is the discard switch.

## Check your understanding
<!-- bite: a82290a7-d59c-41ee-a835-27ecf0132072 -->

Try each one before you open the answer.

1. <!-- q: exact id="90917cdc" answer="120" -->
   `static_assert(factorial(5) == 120)` and the template `Factorial<5>::value` — what value do both produce, and when?

   <details><summary>Answer</summary>

   $120$, both at compile time (verified: the asserts passed before `main` ran, and the printed line repeated it).

   </details>

2. <!-- q: exact id="04a1c984" answer="24" -->
   `factorial(runtime)` with the runtime value $4$ in Worked example 1 — what prints?

   <details><summary>Answer</summary>

   $24$: the same `constexpr` function ran at run time. Permission, not demand.

   </details>

3. <!-- q: mcq id="cea02b3d" -->
   `must_be_compile_time(runtime)` where the function is `consteval` — what happens?

   - [ ] It computes at run time as a fallback
   - [x] Compile error — not a constant expression (verified message)
   - [ ] It silently uses $0$

   <details><summary>Answer</summary>

   Compile error naming the runtime variable. `consteval` is the demand; `constexpr` on the function alone would have allowed the run-time call.

   </details>

4. <!-- q: gap id="9cf2cf23" answers="constinit" -->
   A static variable guaranteed initialised at compile time (though it may change later) is marked ___.

   <details><summary>Answer</summary>

   `constinit`. `constexpr` objects are `constinit` too; the keyword stops there — no constness promise.

   </details>

5. <!-- q: open id="4cafea42" -->
   In your own words: why can a `std::vector` exist inside a C++20 `constexpr` function but not be returned as a compile-time constant?

   <details><summary>Answer</summary>

   Model answer: constant evaluation may allocate if the allocation is destroyed within the same evaluation — the vector in Worked discussion lived and died inside the function (sum $10$ verified). A returned/outliving vector would need storage owned by the finished program, which compile-time evaluation cannot hand over.

   </details>

6. <!-- q: exact id="cadc886f" answer="0x77073096" accept="77073096" -->
   `crc_table[1]` from the lesson's table builder — what value did `static_assert` check?

   <details><summary>Answer</summary>

   `0x77073096` — the published CRC-32 table's second entry, produced by the compiler from the loop code and printed by the verified run.

   </details>

## Check your understanding: worked problems
<!-- bite: e3d5fdfa-1e60-4d09-bc86-42580583d569 -->

1. <!-- q: exact id="5fe517b0" answer="6" -->
   `int arr[factorial(3)];` — how many elements does `arr` have?

   <details><summary>Answer</summary>

   $6$ ($3! = 6$, printed by the verified run) — the size was settled at compile time.

   </details>

2. <!-- q: exact id="6f087ad6" answer="50" -->
   `if consteval` demo (built `-std=c++23`): `constexpr int a = f(5)` where the compile-time impl multiplies by $10$ — what is `a`?

   <details><summary>Answer</summary>

   $50$, verified — while the runtime call printed $6$ ($5 + 1$) from the other branch.

   </details>

3. <!-- q: exact id="26971b4a" answer="halt" -->
   The FNV hash switch receives the runtime string `"stop"` — which branch prints?

   <details><summary>Answer</summary>

   `halt` — the case labels were compile-time computations; the choice between them happened at run time.

   </details>

4. <!-- q: exact id="9a607145" answer="9" -->
   `squares[3]` from the immediately-invoked `constexpr` lambda — what value?

   <details><summary>Answer</summary>

   $9$ ($3 \times 3$), built at compile time with ordinary loop code.

   </details>

## Practice — independent task
<!-- bite: b1b46bb0-1294-4332-b9c9-407f508fe568 -->

In `menu/`, build each program yourself and predict before running:

1. `fact.cpp` from Worked example 1. Predict both output lines; then break the assert (`factorial(5) == 121`) and read the compile-time failure. Fix it back.
2. The `consteval` refusal: call it once with a literal, once with a runtime variable, and read the second error carefully.
3. The CRC table: print entries $0$ and $2$ as hex (predict $0$ and $0xEE0E612C$), and `squares[4]` (predict $16$).

**Done when** all three build (or refuse) as predicted, predictions matched — `120 24 120`, `6`, `77073096` and $9$ — and you can name which failures happened before the program existed.

## Tradeoffs, limits and extensions
<!-- bite: 13db2ff3-aff8-48e5-bece-6f2eec31e6e8 -->

Compile-time computation trades build minutes for run-time certainty: tables precomputed, invariants asserted, dispatch on strings — paid for in slower builds, undebuggable evaluation, and error trails that lengthen with every template layer. The mature rule is surgical: `constexpr` what must be known at compile time or measurably costs startup, `consteval` what is meaningless otherwise, and leave the rest ordinary. Rust's `const fn` and Zig's `comptime` are the same trade with different edges.

### Costs, restated

Compile time is the bill that arrives on every build; debuggability is thin (`static_assert` probing and forced runtime runs are the tools); marking everything `constexpr` inflates both for nothing.

## Before moving on
<!-- bite: 450b9a77-f3d8-4dcb-a72d-1f05d4c5c365 -->

You can compute at compile time with ordinary functions, force it with `consteval`, check it with `static_assert`, and stamp out tables and switches from it. Concurrency is next: what happens when the threads themselves need guarantees.

**Next:** [[languages/05-cpp/14-concurrency|14 — Concurrency]]. Threads, mutexes, atomics, and the memory model underneath them.

## Related
<!-- bite: e3a5b744-bcc5-4c4d-89a5-fc968c645de4 -->
- [[languages/05-cpp/09-templates-and-concepts|Templates and Concepts]] — the older compile-time mechanism
- [[languages/05-cpp/15-modern-cpp-and-modules|Modern C++ and Modules]] — where `constexpr` fits in the timeline
- [[languages/04-c/04-the-preprocessor|C: The Preprocessor]] — what this replaces
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 8df913ed-6c65-42d1-a403-caa263d034d9 -->

- **Run:** `fact.cpp` printed `120 24 120` and `6` with both asserts passing; the `consteval` runtime call was refused (`not a constant expression`); transient-allocation `sum_vec` asserted $10$ and printed $10$; the CRC builder's entry $1$ checked `0x77073096` and `squares[3]` printed $9$; the hash switch printed `halt`; `if consteval` printed `50 6` (built `-std=c++23`). All with `g++ -std=c++20 -Wall -Wextra -Wpedantic` unless noted, g++ 16.2.1, 2026-12-26.
- **Level:** Advanced. **Covers:** Running your code during compilation. The feature that turned C++'s accidental compile-time language into a deliberate one.
