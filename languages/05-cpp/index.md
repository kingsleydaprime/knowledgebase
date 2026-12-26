# C++

## What C++ is

**C++ is C with extra tools for organising big programs, while staying just as fast.** Games, web browsers and trading systems are written in it.

A language that added abstraction to C without giving up a single cycle, then kept every feature it ever shipped for forty-five years. The result is the most powerful and the most difficult mainstream language in use.

> **Read [[languages/04-c/index|the C course]] first.** C++ only makes sense as a reaction to C: RAII is the answer to `goto cleanup`, `std::vector` is the answer to array decay, references are the answer to pointers that can't be null, and smart pointers are the answer to `malloc`/`free`. Every one of these lessons assumes you know what it's fixing.

## The one idea worth taking away

**RAII.** Acquire a resource in a constructor, release it in the destructor, and the object's lifetime *is* the resource's lifetime.

It's stronger than every alternative — `goto cleanup`, `try/finally`, `defer`, `with` — for one reason: those put the cleanup at the **call site**, where any caller can forget it. RAII puts it in the **type**, so nobody can. Written once, correct for every user, and it composes automatically.

If you take one idea from C++ into other languages, take that one. [[languages/03-rust/03-ownership|Rust took it and made it a rule]] rather than a convention.

## By the end you'll be able to

- manage every resource with RAII, smart pointers and the Rule of Zero or Five;
- use references, `const`, copy and move correctly;
- write classes, virtual dispatch, operator overloads, and templates with concepts;
- pick STL containers and algorithms instead of raw arrays and hand-written loops;
- handle errors, compute at compile time with `constexpr`, and write safe threaded code;
- build a project with modern tooling and keep it to the safe modern subset with `clang-tidy`.

## Lessons

**Getting oriented**

0. [[languages/05-cpp/00-introduction|00 — Introduction to C++]] — what C++ is, what it is for, and the route through this subject
1. [[languages/05-cpp/01-installing-and-setting-up-cpp|01 — Installing and Setting Up C++]] — install a C++ compiler on any system, record your version, set up VS Code, build the `menu/` greeting with `g++`, and see why `gcc` can't link it
2. [[languages/05-cpp/02-what-cpp-added|02 — What C++ Added]] — the zero-overhead principle, what it added to C, what it kept, and the "several languages in one" problem
3. [[languages/05-cpp/03-references-and-const|03 — References and `const`]] — references vs pointers, `const` correctness, `auto`, and the argument-passing rules

**The core**

4. [[languages/05-cpp/04-classes-and-raii|04 — Classes and RAII]] — **the central note.** Constructors, destructors, and why RAII beats every other cleanup mechanism
5. [[languages/05-cpp/05-copy-move-and-the-rule-of-five|05 — Copy, Move and the Rule of Five]] — what happens when your class owns something; move semantics; the Rule of Zero you should actually follow
6. [[languages/05-cpp/06-smart-pointers-and-ownership|06 — Smart Pointers and Ownership]] — `unique_ptr`, `shared_ptr`, `weak_ptr`, and expressing ownership in a signature

**Polymorphism**

7. [[languages/05-cpp/07-inheritance-and-virtual-dispatch|07 — Inheritance and Virtual Dispatch]] — vtables, slicing, the diamond, and why modern C++ uses far less inheritance
8. [[languages/05-cpp/08-operator-overloading|08 — Operator Overloading]] — making your types behave like built-ins, and the rules that stop it becoming a problem
9. [[languages/05-cpp/09-templates-and-concepts|09 — Templates and Concepts]] — monomorphisation, the notorious error messages, and the C++20 feature that fixed them

**The standard library**

10. [[languages/05-cpp/10-the-stl-containers|10 — The STL Containers]] — what to reach for, what each costs, and the invalidation rules
11. [[languages/05-cpp/11-iterators-and-algorithms|11 — Iterators and Algorithms]] — the design that made the STL famous, plus C++20 ranges

**The hard parts**

12. [[languages/05-cpp/12-exceptions-and-error-handling|12 — Exceptions and Error Handling]] — safety guarantees, `noexcept`, and why a large slice of the industry disables exceptions
13. [[languages/05-cpp/13-constexpr-and-compile-time|13 — `constexpr` and Compile-Time Computation]] — running your code during compilation
14. [[languages/05-cpp/14-concurrency|14 — Concurrency]] — threads, the memory model, and the fact that none of it is checked

**Practice**

15. [[languages/05-cpp/15-modern-cpp-and-modules|15 — Modern C++ and Modules]] — what each standard changed, **the subset to write**, and why headers persist despite modules
16. [[languages/05-cpp/16-build-tooling-and-ecosystem|16 — Build Tooling and Ecosystem]] — CMake, the package-manager situation, and the tools that catch what the compiler won't
17. [[languages/05-cpp/17-capstone-1-the-tool-and-its-shape|17 — Capstone 1: The Tool and Its Shape]] — the `stocktake` project skeleton: CMake layout, header contract, and a parser that refuses bad lines by number
18. [[languages/05-cpp/18-capstone-2-aggregation-and-lookup|18 — Capstone 2: Aggregation and Lookup]] — totals per item and per day, with the map-insert trap disarmed
19. [[languages/05-cpp/19-capstone-3-trend-fit-and-report|19 — Capstone 3: Trend Fit and Report]] — least squares over the daily totals, residuals checked, day 7 flagged extrapolation

Interview prep: [[languages/05-cpp/interview/index|C++ Interview Prep]] — questions on ownership, templates, exceptions, concurrency and the capstone itself.

## The subset to write

C++ will happily let you write 1998 C++, and a real codebase usually contains three decades at once. Learning C++ is mostly learning **which subset to write**:

**Do:** RAII for every resource · `unique_ptr` for owning pointers · containers, never raw arrays · `const` and references by default · algorithms over hand-written loops · `enum class`, `nullptr`, `override`, `[[nodiscard]]` · Rule of Zero · `std::optional` / `std::expected`

**Don't:** `new`/`delete` · raw owning pointers · C arrays and `char*` · `using namespace std;` · `#define` constants · deep inheritance hierarchies · C-style casts

`clang-tidy` with `modernize-*` and `cppcoreguidelines-*` enforces most of that automatically — which is the practical answer to a language too large to hold in your head. → lesson 16.

## How safe C++ is

C++ is **safer than C if you use it well, and it is not safe.** Use-after-free, dangling references, iterator invalidation, object slicing and data races are all reachable in ordinary-looking modern code, and nothing checks you.

The ~70% memory-safety-bug figure from Microsoft and Google covers C **and** C++. Smart pointers and containers remove most of the easy mistakes; they don't remove the category. That's the entire argument for [[languages/03-rust/index|Rust]] in new systems work, and it's why the four-language comparison is worth keeping in view:

| | [[languages/04-c/index\|C]] | C++ | [[languages/03-rust/index\|Rust]] | [[languages/02-go/index\|Go]] |
|---|---|---|---|---|
| Resources | manual | **RAII** | RAII + ownership | GC |
| Memory safety | none | by discipline | **guaranteed** | guaranteed |
| Data races | possible | possible | **impossible** | possible |
| Abstraction cost | n/a | zero | zero | small |
| Language size | tiny | **enormous** | large | small |
| Compile speed | fast | **slow** | slow | fast |
| Dependencies | none | vcpkg/Conan | cargo | modules |

C++'s remaining unassailable ground: existing codebases (which are vast), game engines and their tooling, and domains where the library ecosystem simply isn't in Rust yet.

## Where the frameworks are

`languages/` teaches the language; `backend/frameworks/` teaches the frameworks:

### → **[[backend/frameworks/drogon/index|backend/frameworks/drogon/]]** — Drogon, Crow, Pistache, oat++, Boost.Beast

## About this subject

- **Level:** intermediate to advanced. Read the [[languages/04-c/index|C course]] first.
- **Sources:** cross-referenced against [roadmap.sh C++](https://roadmap.sh/cpp). A full project after these lessons: [[practicals/dynamically-typed-programming-language-in-cpp/index|A Dynamically Typed Programming Language in C++]], in five lessons.
- **Not covered yet:** coroutines in depth (only a section so far); Boost beyond a mention; embedded C++ (`-fno-exceptions`, `-fno-rtti`, freestanding; next to [[hardware/index|hardware/]]); the ABI and linkage details (`inline`, ODR violations, vague linkage); C++-specific performance costs (virtual calls, allocation, template bloat).

## Related
- [[languages/04-c/index|C]] — read this first
- [[languages/03-rust/index|Rust]] — the same niche, with the guarantees checked
- [[languages/index|Languages]] — the language/framework split rule
- [[practicals/dynamically-typed-programming-language-in-cpp/index|A Dynamically Typed Programming Language in C++]] — use C++ to build a small programming language, in five lessons
- [[backend/frameworks/drogon/index|C++ Backends]] — Drogon and the other C++ web frameworks
