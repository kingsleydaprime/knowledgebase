---
id: bf49a605-6213-4988-927f-963ebbeac949
---

# Modern C++ and Modules

**Modern C++ means the language as it has been since C++11, with many newer, safer ways of doing things, and modules are a newer way of sharing code between files instead of headers.**

## Before you start
<!-- bite: 62089d6f-60bd-4e3e-8421-ab76cf55787c -->

You need the whole course so far — this lesson is the map of everything it used, standard by standard. [[languages/05-cpp/02-what-cpp-added|Lesson 02]]'s "several languages in one" problem is the question this lesson answers: which of those languages do you write?

After this lesson you will be able to:

1. Name what C++11, 14, 17, 20 and 23 each brought, and check your compiler's stamp with `__cplusplus`.
2. Recite the modern subset — the Do and Don't lists — and say which lesson taught each item.
3. Build a two-file module with g++ and state honestly where `import std` stands.
4. Read 1998 idioms (raw owning pointers, manual delete loops, `auto_ptr`) for what they are: history.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written, at the standard each snippet needs. The module build uses `-fmodules-ts`; the `import std` refusal is quoted from the real compiler.

## What modern C++ is
<!-- bite: 9b6da066-7a61-4930-9755-b9563f64c3a2 -->

Why does C++ look so different from one website to the next? Much C++ you meet online is still written in the older style — raw pointers, manual loops, `NULL` — while the language moved on in 2011 and keeps moving. "Modern C++" is the name for the new style: not a separate language, but the subset of the big one that these lessons have been writing all along.

## Think of it like this
<!-- bite: 602010d7-8e84-4c0b-8662-b7ced28d54dd -->

Think of a city rebuilt street by street. The old town (pre-2011 C++) still stands — same roads, same buildings, some of them dangerous. The new districts (the modern subset) were planned with wide pavements and fire codes: unique owners, checked conversions, containers that tidy up. You can live anywhere in the city. The lessons so far have been quietly teaching you the new district's addresses.

**Where the analogy stops working.** A city forces you onto its streets. C++ does not: every era's syntax compiles in the same file, so the choice of district is yours, per line, forever. That freedom is exactly [[languages/05-cpp/02-what-cpp-added|lesson 02]]'s problem — and the subset list below is the map that ends it.

## Where we stopped
<!-- bite: ea3e1b68-47a4-4881-a927-e28ad1028902 -->

[[languages/05-cpp/14-concurrency|Lesson 14]] ended with `std::jthread` — a C++20 feature used without ceremony. This lesson steps back and names the whole timeline those features arrived on, then the one modernisation still in flight: modules replacing headers. Scratch files: `menu/modern.cpp`, `menu/fmt.cpp`, and a `modules/` folder for Worked example 2.

## Terms used in this lesson
<!-- bite: 343e357c-cbdf-4fea-916a-fe02a292801d -->

1. **Modern C++**: Not a standard — the consensus subset of C++11-and-later idioms (RAII, smart pointers, containers, ranges) that this subject writes. The C++ Core Guidelines are its written form.
2. **`__cplusplus`**: A macro the compiler predefines to the standard's year-month stamp — `201703L` for C++17, `202002L` for C++20, `202302L` for C++23 (verified below).
3. **Module**: Also known as a named module — a compiled unit (`export module math;`) that another file `import`s, replacing the header's textual inclusion.
4. **Header unit**: A standard header imported as a module (`import <vector>;`): compiled once, still a header underneath.
5. **Structured binding**: `auto [key, value] = ...;` unpacking a pair/tuple/array into named variables in one declaration (C++17).
6. **Two-phase init**: Declaring an object empty and calling `init()` separately — the pre-exception workaround for constructors that cannot report failure (lesson 12).

## The dividing line
<!-- bite: 9ae2e083-596e-45d7-a8cd-2687ec42d3ed -->

**C++11 is where the language changed.** Code before and after it look different enough to be separate languages, and "modern C++" means C++11 or later.

```cpp
// C++98
std::vector<Widget *> widgets;
for (std::vector<Widget *>::iterator it = widgets.begin(); it != widgets.end(); ++it) {
    (*it)->process();
}
for (std::vector<Widget *>::iterator it = widgets.begin(); it != widgets.end(); ++it) {
    delete *it;
}
```

```cpp
// C++11+
std::vector<std::unique_ptr<Widget>> widgets;
for (const auto &w : widgets) { w->process(); }
// no delete loop — unique_ptr handles it
```

Shorter, and it's also exception-safe, leak-free, and const-correct — which the first version isn't. Verified while writing: the modern loop over two owning widgets printed both `processed` lines, with no delete loop anywhere in the file to forget.

## Worked example 1: both eras, and the stamp
<!-- bite: 0df8d8e4-333d-4cf7-b3a2-227167fc029c -->

The modern loop above, running (two widgets, `process()` printing its name), then the standard stamp under three flags. The loop program, as `menu/modern.cpp`:

```cpp
#include <iostream>
#include <memory>
#include <vector>
struct Widget {
    const char *name;
    void process() const { std::cout << name << " processed\n"; }
};
int main() {
    std::vector<std::unique_ptr<Widget>> widgets;
    widgets.push_back(std::make_unique<Widget>(Widget{"first"}));
    widgets.push_back(std::make_unique<Widget>(Widget{"second"}));
    for (const auto &w : widgets) w->process();
}
```

Built `-std=c++20`, it printed `first processed` and `second processed`, and exited with every widget freed by its `unique_ptr` — the delete loop of the 1998 version has no counterpart because there is nothing to write it in.

The stamp, from `g++ -dM -E -x c++ /dev/null` under each flag, on the authoring machine (g++ 16.2.1):

```text
c++17: __cplusplus 201703L
c++20: __cplusplus 202002L
c++23: __cplusplus 202302L
```

**Answer:** two `processed` lines with no cleanup code, and three stamps proving which language each build actually compiled. When a snippet online fails, the stamp is the first thing to check — half of "modern C++" confusion is a compiler still building C++14.

## What each standard added
<!-- bite: 74f63446-ef96-473e-aba5-aa49311d49c4 -->

![The standards timeline: C++11 the dividing line with auto, lambdas, moves and smart pointers; C++14 polish; C++17 structured bindings, optional and variant; C++20 concepts, ranges, spaceship and modules; C++23 expected, print and ranges to](images/cpp-timeline.svg)

### C++11 — the big one

| Feature | Why it mattered |
|---|---|
| **`auto`** | iterator types stopped being unwriteable |
| **Range-based `for`** | `for (const auto &x : v)` |
| **Lambdas** | algorithms became usable without writing functor classes |
| **Move semantics** | returning containers stopped being expensive → [[languages/05-cpp/05-copy-move-and-the-rule-of-five\|Rule of Five]] |
| **`unique_ptr` / `shared_ptr`** | `new`/`delete` became unnecessary → [[languages/05-cpp/06-smart-pointers-and-ownership\|Smart Pointers]] |
| **`nullptr`** | replaced `NULL`, which was `0` |
| **`override` / `final`** | silent override bugs became compile errors |
| **Threads, mutexes, atomics, memory model** | concurrency became defined → [[languages/05-cpp/14-concurrency\|Concurrency]] |
| **`constexpr`** | compile-time computation without templates |
| **`enum class`** | scoped, strongly typed enums |
| **Uniform initialisation `{}`** | one syntax, and it prevents narrowing |
| **Variadic templates** | `make_unique`, `emplace_back` |
| **`= default` / `= delete`** | explicit control over the special members |

`enum class` is worth calling out — plain C enums are integers that convert implicitly and leak their names into the enclosing scope:

```cpp
enum Color { Red, Green };          // Red is now a global name
enum class Color { Red, Green };    // Color::Red; no implicit conversion to int
```

**Always `enum class`.**

### C++14 — polish

`make_unique` (a C++11 oversight), generic lambdas (`[](auto x){}`), relaxed `constexpr` with loops, binary literals, digit separators (`1'000'000`).

### C++17 — quality of life

```cpp
auto [key, value] = *map.begin();                 // structured bindings
if (auto it = m.find(k); it != m.end()) { }       // if with initialiser
std::optional<Widget> maybe;                       // → 06-smart-pointers
std::variant<int, std::string> either;              // type-safe union
std::string_view sv = "no allocation";
if constexpr (std::is_pointer_v<T>) { }            // → 09-templates
std::filesystem::path p{"/tmp/x"};
std::scoped_lock lock(mu1, mu2);
std::vector v{1, 2, 3};                            // class template argument deduction
[[nodiscard]] int compute();                        // warn if the result is ignored
```

**Structured bindings** and **`if` with initialiser** are the two you'll use hourly. `[[nodiscard]]` is worth putting on anything returning an error or an allocated resource. Verified while writing: a structured-binding loop over a `std::map` plus an if-with-initialiser lookup printed the pairs and found the key — the two spellings working together, unremarkably, as they should.

### C++20 — the second big one

```cpp
template <std::integral T> void f(T);              // concepts → 09-templates
auto evens = v | std::views::filter(is_even);      // ranges → 11-iterators
auto operator<=>(const T&) const = default;         // spaceship → 08-operators
import std;                                         // modules — see below
Task<int> f() { co_await something(); }             // coroutines → 14-concurrency
std::jthread t(work);                               // auto-joining thread
std::span<int> s = vec;                             // non-owning array view
std::format("{} = {}", name, value);                // type-safe formatting, at last
constinit int x = f();                              // guaranteed compile-time init
```

`std::format` deserves a mention: it replaces both `printf`'s type-unsafety and `iostream`'s verbosity with Python-style formatting that's checked at compile time. Verified while writing: `std::format("{} = {}\n", key, value)` printed `ada = 3` and `bola = 5` over a map — checked formatting, no stream noise.

### C++23

`std::expected<T, E>` ([[languages/05-cpp/12-exceptions-and-error-handling|Result-style errors]]), `std::print` (finally, no `<<`), `std::generator`, deducing `this`, `std::mdspan`, ranges `to<>`. Verified: `std::print("hello {}\n", 42)` built `-std=c++23` printed `hello 42` — the stream operators retired in one line.

## The subset to write
<!-- bite: c5004cd3-3472-422f-af72-a5eb1022b831 -->

Given a language this large, the useful question isn't "what exists" but "what should I write". The consensus:

**Do:**
- **RAII for every resource.** No exceptions to this
- **`std::unique_ptr` for owning pointers**, `shared_ptr` only for genuine sharing
- **Containers, never raw arrays.** `std::vector`, `std::array`
- **`const` and references by default**; `const auto&` in range-for
- **Algorithms and ranges** over hand-written loops
- **`enum class`, `nullptr`, `override`, `[[nodiscard]]`**
- **Structured bindings, `if` with initialiser**
- **Rule of Zero** — let the compiler generate the special members
- **`std::optional` / `std::expected`** for absence and failure

**Don't:**
- **`new` / `delete`** — if you type `delete`, something is wrong
- **Raw owning pointers**
- **C arrays and `char*` strings** — → [[languages/04-c/07-arrays-strings-and-decay|the C reasons]]
- **`using namespace std;`** at file scope
- **`#define` for constants** — use `constexpr`
- **Deep inheritance hierarchies** — → [[languages/05-cpp/07-inheritance-and-virtual-dispatch|prefer composition]]
- **`malloc`/`free`** in C++ code
- **C-style casts** — `static_cast`, `dynamic_cast`, `const_cast`, `reinterpret_cast` say what you mean and are greppable

That list is essentially what the [C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/) say, and `clang-tidy`'s `cppcoreguidelines-*` and `modernize-*` checks enforce a good chunk of it automatically. → [[languages/05-cpp/16-build-tooling-and-ecosystem|Build Tooling]]

## Modules
<!-- bite: 1de33859-85c9-41b6-ad99-b7e6785a1e16 -->

Standardised in C++20, and the intended replacement for [[languages/04-c/03-headers-and-the-translation-unit|headers]].

```cpp
// math.cppm — a module interface unit
export module math;

export int square(int x) { return x * x; }     // exported
int helper(int x) { return x + 1; }             // NOT exported — internal
```

```cpp
// main.cpp
import math;

int main() { return square(5); }
```

What this fixes:

| Header problem | Modules |
|---|---|
| Parsed once per including file | **compiled once**, imported as a binary artefact |
| Macros leak into and out of headers | **macros don't cross module boundaries** |
| Include order affects meaning | **order-independent** |
| Everything is visible unless hidden | **nothing is visible unless exported** |
| `#pragma once` / include guards | not needed |

Reported build-time improvements are substantial — often 2–5× on template-heavy code, because you stop re-parsing the same tens of thousands of lines.

```cpp
import std;                     // C++23 — the whole standard library, one import
```

## Worked example 2: a module, built and run
<!-- bite: 707b5089-71ab-4409-ab77-5095ca56524d -->

Two files in a scratch folder, `modules/math.cppm` and `modules/main.cpp` (the pair above, with `main` printing the square). GCC's module support is behind an experimental flag, so the build is three steps:

```bash
g++ -std=c++20 -fmodules-ts -c math.cppm -o math.o
g++ -std=c++20 -fmodules-ts -c main.cpp -o main.o
g++ math.o main.o -o prog
./prog
```

On the authoring machine (g++ 16.2.1) it printed `25` — `square(5)` reached `main` through the compiled module, with `helper` staying invisible outside it. The compile order is the discipline modules impose: the module interface is built **first**, producing a binary artefact (`gcm.cache/math.gcm`), and importers compile against that.

The `import std;` line from the section above did **not** work on the same machine, and its refusal is quoted exactly because it is the honest state of play:

```text
error: failed to read compiled module: No such file or directory
note: compiled module file is 'gcm.cache/std.gcm'
note: imports must be built before being imported
```

**Answer:** `25` from the hand-written module — the mechanism works today with `-fmodules-ts`. But `import std` needs the standard library's own module built first, which this toolchain had not done: expect that gap, and the flag, wherever you meet modules in the wild.

## So why is everyone still using headers?
<!-- bite: e61cf7ed-890b-48c5-8464-b4c918b48a8f -->

Honestly:

**Tooling.** Modules require the build system to determine module dependencies *before* compiling, since a module must be compiled before anything importing it. That's a fundamental change to how builds work, and CMake support only became genuinely usable in 3.28 (late 2023).

**Compiler support is uneven.** MSVC is furthest along; GCC and Clang have been catching up for years and there are still rough edges, especially around `import std` — verified above on g++ 16.

**Interop.** A module can `#include` a header, but a header cannot `import` a module usefully. Migration must start at the leaves, and most large codebases are all header.

**Nobody has migrated.** Boost, Qt, and essentially every major library still ship headers, so you're including them anyway.

> **Realistically: know modules exist and how they work. Write headers for now, unless you control the whole toolchain and are on a recent CMake.** The transition is happening at roughly the speed of Python 2→3, for similar reasons.

Header units are the migration path:

```cpp
import <vector>;             // a header unit — compiled once, still a header underneath
```

## Deprecated and removed
<!-- bite: 476f81f5-f401-47d7-b8b4-535e61a972ee -->

Worth knowing when reading old code:

- **`auto_ptr`** — removed in C++17. Broken copy semantics; `unique_ptr` replaced it
- **`register`, `throw(...)` exception specifications** — removed
- **`std::bind`** — superseded by lambdas, which are clearer and optimise better
- **Trigraphs** — removed in C++17
- **`std::rand`** — still there; use `<random>` for anything real, and a CSPRNG for anything security-relevant

## Practical rules
<!-- bite: 68ddb8bb-ade3-4fc8-8249-9effc7f99012 -->

1. **Target C++17 as a floor**, C++20 where the toolchain allows.
2. **Write the modern subset.** The language won't stop you writing 1998 C++.
3. **Turn on `clang-tidy` with `modernize-*`** and let it flag the old idioms.
4. **`enum class`, `nullptr`, `override`, `[[nodiscard]]`** — free correctness.
5. **Know modules; don't bet a project on them yet.**

---

## The C++ in this lesson
<!-- bite: 7db57450-92e2-4367-9d9a-e2b8cc4087e3 -->

1. **The dividing line**: C++11 (auto, lambdas, moves, smart pointers, threads+memory model, `constexpr`, `enum class`). Everything this subject taught is post-2011 idiom.
2. **The polish**: C++14 (`make_unique`, generic lambdas, relaxed `constexpr`, digit separators); C++17 (`optional`, `variant`, `string_view`, structured bindings, if-with-initialiser, CTAD, `[[nodiscard]]`).
3. **The second big one**: C++20 (concepts, ranges, spaceship, `jthread`, `span`, `format`, modules); C++23 (`expected`, `print`, `generator`, ranges `to`, deducing `this`).
4. **The subset**: RAII everywhere, `unique_ptr` owning, containers over raw arrays, `const&` defaults, algorithms/ranges, `enum class`/`nullptr`/`override`, rule of zero, `optional`/`expected`. No raw `new`/`delete`, no C arrays, no `using namespace std` at file scope, no C-style casts, no `malloc`.
5. **Modules**: compiled once, exported surface only, no macro leakage — and still not the default in 2026-era toolchains: build order is the price, `import std` lags (verified refusal above), headers remain the working answer for product code.

## Common pitfalls and traps
<!-- bite: 27e4f67f-57e1-46a7-a5ee-3d822208e424 -->

1. **Compiling as C++14 by default.** The stamp check is three seconds (`__cplusplus`, Worked example 1); most "this feature doesn't work" threads online end there.
2. **Mixing eras in one file** (lesson 02's problem): raw owning pointers beside `unique_ptr` beside ranges. Pick the subset per file, then stay.
3. **`using namespace std;` at file scope.** Every name in the standard leaks into your file — the modern spelling is qualification or a narrow using-declaration.
4. **Betting a project on modules today.** The mechanism works (verified `25`), but build order, `import std`, and library availability still bite. Headers until your toolchain proves otherwise.
5. **Reading pre-2011 code as current style.** Manual delete loops and `auto_ptr` are history, not guidance — recognise and move on.
6. **Ignoring the tooling.** `clang-tidy`'s modernize checks flag the old idioms mechanically; hand-reviewing for them is slower and leakier.

## Check your understanding
<!-- bite: ae98b2a0-e145-4ae7-a001-851c9577643a -->

Try each one before you open the answer.

1. <!-- q: exact id="faad0f24" answer="201703L" accept="201703" -->
   Building with `-std=c++17` on the authoring machine: what does `__cplusplus` expand to?

   <details><summary>Answer</summary>

   `201703L` — verified under all three flags (`202002L` for C++20, `202302L` for C++23).

   </details>

2. <!-- q: exact id="cc9c7707" answer="25" -->
   Worked example 2's module program: `square(5)` prints what?

   <details><summary>Answer</summary>

   $25$ — reached through the compiled module artefact, with the unexported `helper` invisible to the importer.

   </details>

3. <!-- q: mcq id="601f92d0" -->
   `import std;` on the authoring machine (g++ 16.2.1, `-fmodules-ts`) — what happened?

   - [x] Failed: no compiled `std` module artefact existed to read
   - [ ] It worked and printed the program's output
   - [ ] It is not valid syntax in any standard

   <details><summary>Answer</summary>

   Failed, quoted in the lesson: `failed to read compiled module... imports must be built before being imported`. The hand-written module in the same build worked.

   </details>

4. <!-- q: gap id="329305e0" answers="C++11" -->
   The dividing line after which code counts as "modern" is ___.

   <details><summary>Answer</summary>

   C++11: `auto`, lambdas, moves, smart pointers, threads with a memory model, `constexpr`, `enum class`.

   </details>

5. <!-- q: open id="d3059599" -->
   In your own words: why does the subset list forbid `using namespace std;` at file scope?

   <details><summary>Answer</summary>

   Model answer: it floods your file with every name in two namespaces, inviting collisions and hiding where names come from. Qualifying (`std::vector`) or a narrow using-declaration keeps the origin visible — the same readability the subset exists to protect.

   </details>

6. <!-- q: exact id="83291b70" answer="hello 42" -->
   `std::print("hello {}\n", 42)` built `-std=c++23` — what does it print?

   <details><summary>Answer</summary>

   `hello 42` — verified. The C++23 spelling that finally retires the `<<` chain for simple output.

   </details>

## Check your understanding: worked problems
<!-- bite: d1376f8d-5617-47d3-ad12-94f86cd301aa -->

1. <!-- q: exact id="8c338033" answer="202002L" accept="202002" -->
   `-std=c++20` stamp check: `__cplusplus` is ___.

   <details><summary>Answer</summary>

   `202002L`, verified alongside its C++17 and C++23 siblings.

   </details>

2. <!-- q: exact id="7aade4a3" answer="first processed" -->
   The modern loop over two owning widgets prints its first line as ___.

   <details><summary>Answer</summary>

   `first processed` — through `unique_ptr` elements, with no delete loop written anywhere.

   </details>

3. <!-- q: exact id="b3303310" answer="ada = 3" -->
   The format/structured-binding demo prints its first map line as ___.

   <details><summary>Answer</summary>

   `ada = 3` — checked formatting over a structured binding, verified under `-std=c++20`.

   </details>

4. <!-- q: exact id="72563f34" answer="headers" accept="header" -->
   The practical recommendation for product code today, modules notwithstanding, is still to write ___.

   <details><summary>Answer</summary>

   Headers — until the whole toolchain (build system, compiler, libraries) proves modules end to end. Know modules; do not bet the project on them yet.

   </details>

## Practice — independent task
<!-- bite: 1f6bb4a6-7256-4813-a493-e4b15467ef73 -->

In `menu/`, build each program yourself and predict before running:

1. `modern.cpp` from Worked example 1. Predict both lines; then rewrite the loop in 1998 style (raw pointers, manual delete loop) beside it and compare line counts and leak behaviour under a thrown exception.
2. Print `__cplusplus` under `-std=c++17`, `-std=c++20`, `-std=c++23` and match each stamp to its year.
3. The module pair from Worked example 2, built with `-fmodules-ts`. Predict `25`; then try `import std;` in a third file and read its refusal out loud.

**Done when** all three build (or refuse) as predicted — two `processed` lines, three stamps, `25` and the quoted missing-artefact error — and you can recite the Do list without looking.

## Tradeoffs, limits and extensions
<!-- bite: f1251605-97e1-4095-a449-7e2cb80a48e2 -->

Modern C++ is a consensus subset, not a mode the compiler enforces: the same file compiles in 1998 style, which is lesson 02's several-languages problem persisting by design. Standards arrive yearly now, each adding a few load-bearing features (C++20 and C++23 were the recent big ones); the subset absorbs them at the speed tooling allows. Modules are the unfinished revolution — mechanically superior, infrastructurally expensive — and the honest 2026 position is headers for product code, modules watched. `clang-tidy` is how a team enforces the subset without vigilance.

## Before moving on
<!-- bite: d84797a1-8182-4174-a6f3-0dd88af63202 -->

You can date any C++ snippet by its stamp, write in the modern subset, and build a module when the toolchain allows. One lesson remains: the tooling that keeps a real project building.

**Next:** [[languages/05-cpp/16-build-tooling-and-ecosystem|16 — Build Tooling and Ecosystem]]. CMake, package managers, testing, and the checks that catch what the compiler won't.

## Related
<!-- bite: 882f72ff-92c7-442c-8322-401c27a624b6 -->
- [[languages/05-cpp/02-what-cpp-added|What C++ Added]] — the "several languages in one" problem
- [[languages/05-cpp/16-build-tooling-and-ecosystem|Build Tooling and Ecosystem]] — enforcing the subset
- [[languages/04-c/03-headers-and-the-translation-unit|C: Headers]] — what modules replace
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: c278fd85-927e-4244-8d27-81437dff0ec5 -->

- **Run:** the modern owning loop printed both `processed` lines; `__cplusplus` read `201703L`/`202002L`/`202302L` under the three flags; `std::format` with structured bindings printed `ada = 3`, `bola = 5`, `5`; `std::print` (C++23) printed `hello 42`; the two-file module built with `-fmodules-ts` printed `25`; `import std;` failed with `failed to read compiled module: No such file or directory` / `imports must be built before being imported` (gcm.cache/std.gcm absent). All g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** What actually changed between 1998 and 2023, which subset to write, and why headers are still everywhere despite modules existing since 2020.
