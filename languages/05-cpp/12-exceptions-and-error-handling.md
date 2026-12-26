---
id: 748ec7c0-7f96-47d9-a641-6cb58681099c
---

# Exceptions and Error Handling

**An exception is a way of signalling that something went wrong by jumping out of the normal flow of the code until some part of the program catches it.**

## Before you start
<!-- bite: 3a8f3f2a-fcfd-482d-9d0f-733f42fee25a -->

You need RAII from [[languages/05-cpp/04-classes-and-raii|lesson 04]] (destructors running on every exit) and smart pointers from [[languages/05-cpp/06-smart-pointers-and-ownership|lesson 06]] — exceptions are only as safe as the cleanup they trigger. `std::optional` from lesson 06 returns at the end as one of the alternatives.

After this lesson you will be able to:

1. Throw standard exceptions and catch them by `const&`, derived handlers before base.
2. Watch stack unwinding destroy locals in reverse order, and say why RAII makes that safe.
3. State the no-throw, strong and basic guarantees, and mark moves and swaps `noexcept`.
4. Choose between exceptions, `optional`, `expected` and error codes per failure kind.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written — including the `noexcept` termination, whose message is quoted. The scratch file is `menu/exc.cpp`.

## What an exception is
<!-- bite: 27a9624e-e742-4a4c-b43f-0a459c7ef146 -->

What happens when a file can't be opened? The program has to deal with it somehow. An exception is the language's built-in "jump out now" signal: the throwing function abandons its normal flow, every function in between abandons its own, and control lands in the nearest `catch` that can handle that kind of failure — with everything in between cleaned up on the way out.

## Think of it like this
<!-- bite: 5d16f8ec-df87-41ba-a5a8-8b7a85d638ed -->

Think of a fire alarm in a hotel. Pulling it does not finish your evening politely — everyone stops what they are doing, the corridor lights come on, and people file out by the nearest safe route to the assembly point. The alarm is not a request; it is an interruption with a procedure attached.

**Where the analogy stops working.** The procedure is the point: on the way out, every room's door closes itself (destructors), in reverse order of entry. Nobody escapes mid-step with the corridor half-dark. And unlike an alarm, a *caught* exception lets the building carry on: one alarm, one floor evacuated, the hotel keeps running. An uncaught one ends the programme — no assembly point.

## Where we stopped
<!-- bite: c609466e-9254-4617-8e80-1e94deba0ed0 -->

[[languages/05-cpp/04-classes-and-raii|Lesson 04]] built `FileHandle` so a file closes itself, and [[languages/05-cpp/06-smart-pointers-and-ownership|lesson 06]] showed a `unique_ptr` surviving a throw with no leak. This lesson names the machinery that made both work: the throw, the unwind, and the catch — and the guarantees a function should offer while all three are in flight.

## Terms used in this lesson
<!-- bite: a4637f83-bf40-4337-b59f-ded54e3e58be -->

1. **Exception**: An object thrown to signal failure, unwinding the stack until a matching `catch` handles it. Thrown by value, caught by `const&`.
2. **Throw**: `throw std::invalid_argument("...");` — abandon the current function immediately and search outward for a handler.
3. **Catch**: A handler block `catch (const E &e) { ... }` that runs when a thrown exception matches `E` (or a base of it). Handlers are tried top to bottom; first match wins.
4. **Stack unwinding**: The destruction of every fully-constructed local object between throw and catch, in reverse order of construction, before the handler runs.
5. **No-throw guarantee**: The function never throws. Destructors, swaps and moves live here.
6. **Strong guarantee**: If it throws, the observable state is unchanged — commit or roll back, nothing in between.
7. **Basic guarantee**: If it throws, nothing leaked and every invariant still holds, but the state may have changed. The minimum honesty offers.
8. **`noexcept`**: A promise on a function that it will not throw. Breaking it calls `std::terminate` — no unwinding, no catch.

## Exceptions
<!-- bite: 8efe0581-8f8c-4024-a46e-6470141ff530 -->

```cpp
#include <stdexcept>

double divide(double a, double b) {
    if (b == 0) throw std::invalid_argument("division by zero");
    return a / b;
}

try {
    double r = divide(1, 0);
} catch (const std::invalid_argument &e) {      // catch by CONST REFERENCE
    std::cerr << e.what() << '\n';
} catch (const std::exception &e) {              // base class — catches most things
    std::cerr << "error: " << e.what() << '\n';
} catch (...) {                                   // everything, including non-std types
    std::cerr << "unknown\n";
}
```

**Catch by `const&`.** Catching by value slices ([[languages/05-cpp/07-inheritance-and-virtual-dispatch|object slicing]]) — you lose the derived type and the polymorphic `what()`.

Order matters: catch handlers are tried **top to bottom, first match wins**, so derived types must precede base types.

## Worked example 1: the right handler wins
<!-- bite: 07f9d840-6b08-46b9-978c-360861d24701 -->

Type the program above (with the `try` block printing what it caught, and a successful call after it), build it, and run it. On the authoring machine (g++ 16.2.1) it printed exactly:

```text
invalid: division by zero
2.5
```

Walk it: `divide(1, 0)` threw an `invalid_argument`. The first handler (`const std::invalid_argument&`) matched and printed — the generic `std::exception` handler below it, which would also have matched, never ran: first match wins, so derived goes first. Then `divide(10, 4)` returned $2.5$ on the happy path, which cost nothing extra to reach: the `if` check ran either way, and no handler machinery executes when nothing throws.

**Answer:** `invalid: division by zero`, then `2.5` — the specific handler, not the generic one, because of the order they are written in.

The standard hierarchy:

```text
std::exception
├── std::logic_error         — a bug: preconditions violated
│   ├── invalid_argument
│   ├── domain_error
│   ├── length_error
│   └── out_of_range         — thrown by .at()
└── std::runtime_error       — an environmental failure
    ├── range_error
    ├── overflow_error
    └── system_error         — wraps errno / OS errors
std::bad_alloc               — allocation failed
std::bad_cast                — a failed dynamic_cast to a reference
```

**Throw by value, catch by reference.** `throw new MyError()` is a Java habit and leaks in C++.

## RAII is what makes exceptions viable
<!-- bite: 72e2f825-6a86-4c61-9eaf-f72e30d1b75b -->

```cpp
void process() {
    auto conn = std::make_unique<Connection>();
    std::lock_guard lock(mu);
    auto data = load();               // if this throws...

    // ...the stack unwinds, and BOTH destructors run. Lock released, connection closed.
}
```

**Stack unwinding** destroys every fully-constructed local object between the throw and the catch, in reverse order.

This is the crucial coupling: [[languages/05-cpp/04-classes-and-raii|RAII]] and exceptions are the same design. Exceptions create invisible exit paths from every function; RAII makes those paths safe automatically. Without RAII, exception-safe C++ would require `try/catch` around every acquisition — which is exactly the position Java is in with `try/finally`, and why it needed `try-with-resources`.

Conversely: **any code holding a raw resource across a call that can throw is a leak.**

```cpp
void bad() {
    Widget *w = new Widget();
    do_something();                    // throws → w leaked
    delete w;
}
```

![Stack unwinding on a throw: outer and inner guards are constructed, the inner function throws, the inner guard is destroyed, the outer guard is destroyed in reverse order, and only then does the catch block run](images/cpp-exceptions.svg)

## Worked example 2: unwinding, watched
<!-- bite: 2d560483-be1c-49f3-a098-dab76bd0965c -->

Two RAII guards with printing destructors, one throw between them. Type this as `menu/unwind.cpp`, build it, and run it:

```cpp
#include <iostream>
#include <stdexcept>
struct Guard {
    const char *name;
    Guard(const char *n) : name(n) { std::cout << "make " << name << "\n"; }
    ~Guard() { std::cout << "gone " << name << "\n"; }
};
void inner() {
    Guard g2("inner");
    throw std::runtime_error("boom");
}
int main() {
    try {
        Guard g1("outer");
        inner();
    } catch (const std::exception &e) {
        std::cout << "caught: " << e.what() << "\n";
    }
}
```

On the authoring machine it printed exactly:

```text
make outer
make inner
gone inner
gone outer
caught: boom
```

Walk it: construction order is outer, then inner. The throw destroys `inner`'s guard first, then `outer`'s — exact reverse — and only after both are gone does the `catch` print. No cleanup code was written at the throw site, the return site, or the catch site: the scope exits themselves did it. Replace either guard with a raw `new` and a manual delete, and the exceptional path leaks it, as §06's leak checker showed.

**Answer:** `make outer`, `make inner`, `gone inner`, `gone outer`, `caught: boom` — unwinding is just scope exit, happening faster and on more paths than you wrote.

## The three exception safety guarantees
<!-- bite: 88f9f81e-37f1-4bff-abbb-25576cc40cbb -->

The vocabulary for documenting what a function promises if it throws:

**No-throw** — it never throws. Destructors, `swap`, and move operations should be here.

```cpp
void swap(Widget &a, Widget &b) noexcept;
```

**Strong** — if it throws, the program state is **unchanged**. Commit-or-rollback. This is what `vector::push_back` provides: if reallocation throws, the vector is exactly as before.

The usual technique is to do all the failable work into a temporary, then swap:

```cpp
void Widget::update(const Data &d) {
    auto tmp = expensive_parse(d);     // may throw — nothing changed yet
    data_ = std::move(tmp);            // noexcept move → cannot fail
}
```

**Basic** — if it throws, no leaks and all invariants hold, but the state may have changed. The minimum any function must offer.

> **Every function should provide at least the basic guarantee. Aim for strong where it's cheap. Destructors and moves must be no-throw.**

## `noexcept`
<!-- bite: 482da2a9-0098-4f8b-afa2-1282d37098cf -->

```cpp
void f() noexcept;                     // promises not to throw
```

If a `noexcept` function throws, `std::terminate` is called immediately — no unwinding, no catching. Verified while writing: a `noexcept` function that threw drew a compile-time `-Wterminate` warning (`'throw' will always call 'terminate'`) and then, at run time, `terminate called after throwing an instance of 'std::runtime_error'` with the exception's `what()` — and the program ended there.

It's a real optimisation hint: the compiler can omit unwinding tables. But its most important effect is on containers:

**`std::vector` only uses your move constructor during reallocation if it's `noexcept`** — otherwise it copies, to preserve its strong guarantee. A move constructor without `noexcept` silently costs you everything you wrote it for. → [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]]

```cpp
Widget(Widget&&) noexcept;
Widget& operator=(Widget&&) noexcept;
void swap(Widget&, Widget&) noexcept;
~Widget();                             // implicitly noexcept
```

**Destructors are implicitly `noexcept`.** Throwing from one during unwinding calls `std::terminate` — because two exceptions in flight is unresolvable. If cleanup can fail, offer an explicit `close()` that reports, and swallow in the destructor.

## Why exceptions are controversial
<!-- bite: c0e32caa-e638-4f38-87e9-c279a5f1925f -->

A large fraction of the C++ world compiles with `-fno-exceptions`: most game engines, much embedded and safety-critical code, LLVM, and parts of Google's codebase.

**The arguments against:**

- **Invisible control flow.** Any function without `noexcept` might throw, and nothing in the signature says so. You cannot see the exit paths by reading.
- **Binary size.** Unwinding tables cost — a real problem on embedded targets.
- **Unpredictable latency.** Throwing is slow and its cost isn't bounded, which is disqualifying for hard real-time.
- **`new` can throw `bad_alloc`**, so essentially everything can throw.

**The arguments for:**

- **Zero cost on the happy path.** The "table-based" implementation adds no instructions when nothing throws — unlike checking a return code at every call.
- **Errors can't be ignored.** An unhandled exception terminates; an ignored return code does nothing.
- **They work in constructors**, which have no return value. This is the strongest argument — without exceptions, a constructor cannot report failure, so you need two-phase init (`Widget w; if (!w.init()) ...`), which breaks RAII.
- **They don't clutter the happy path** with error propagation.

## The alternatives
<!-- bite: 00055714-2eef-4a01-816d-160ecefbd21d -->

**Error codes** — C style, still common:

```cpp
enum class Error { Ok, NotFound, Invalid };
Error find(int id, Widget &out);
```

**`std::optional`** for "might not be there" without a reason:

```cpp
std::optional<Widget> find(int id);
```

**`std::expected<T, E>`** (C++23) — a `Result` type, and the direction the language is moving:

```cpp
#include <expected>

std::expected<Config, ParseError> parse(std::string_view s) {
    if (bad) return std::unexpected(ParseError::Syntax);
    return Config{...};
}

auto cfg = parse(input);
if (!cfg) { log(cfg.error()); return; }
cfg->apply();

auto v = parse(input)
    .transform([](Config c) { return c.port; })     // map
    .value_or(8080);
```

This is [[languages/03-rust/07-option-and-result|Rust's `Result<T, E>`]], arriving in C++ in 2023. It gives you visible-in-the-signature errors with no exception machinery — and no `?` operator, so propagation is manual. Verified while writing (built `-std=c++23`): a parse returning $8080$ reported `has_value` true, an empty input reported the `Empty` error by enum, `value_or(42)` supplied the fallback, and `transform` on an error stayed an error, value-less.

`tl::expected` and `absl::StatusOr` are the pre-C++23 versions, and widely used.

## Picking one
<!-- bite: 9ae33308-ac89-4c81-92a8-e1593120781b -->

The pragmatic position most codebases land on:

| Use | For |
|---|---|
| **Exceptions** | genuinely exceptional failures; constructor failure; deep call stacks where every frame would otherwise propagate manually |
| **`std::optional`** | "not found", where there's nothing to explain |
| **`std::expected`** | expected failures the caller must handle — parsing, I/O, validation |
| **Error codes** | ABI boundaries, C interop, `-fno-exceptions` codebases |
| **`assert` / terminate** | programmer errors, not runtime conditions |

**The one rule everyone agrees on: pick one and be consistent.** Mixing exceptions and error codes in one codebase is worse than either alone, because callers can't tell which to check.

If you're on `-fno-exceptions`, know what you lose: `new` becomes a null return (`new (std::nothrow)`), `std::vector::at` can't work, `std::stoi` can't report failure, and constructors can't fail — so you need two-phase init and factory functions returning `optional`.

## Practical rules
<!-- bite: 8c49c27c-8a05-43ad-a2e3-689ff45b04f9 -->

1. **Throw by value, catch by `const&`.**
2. **RAII everywhere**, or exception safety is impossible.
3. **`noexcept` on moves, swaps, and destructors.**
4. **Never throw from a destructor.**
5. **Derive from `std::exception`** so generic handlers work.
6. **Don't use exceptions for control flow** — they're slow and they hide intent.
7. **`std::expected` for expected failures**, exceptions for exceptional ones.
8. **Be consistent.**

---

## The C++ in this lesson
<!-- bite: 968938b0-6fcb-45a9-bd31-45dcb89a38fe -->

1. **Throw/catch**: throw by value, catch by `const&`, derived handlers before base, first match wins. Catching by value slices the exception.
2. **Unwinding**: every fully-constructed local between throw and catch is destroyed in reverse order before the handler runs — safe exactly where RAII holds resources, leaky where raw pointers do.
3. **Guarantees**: no-throw (destructors, swaps, moves), strong (unchanged on failure — build in a temporary, then commit), basic (valid and leak-free, state may differ). Basic is the floor.
4. **`noexcept`**: breaking the promise terminates immediately (verified message above); keeping it is also what lets `vector` use your moves during reallocation.
5. **Alternatives**: error codes at boundaries, `optional` for absence, `expected<T, E>` (C++23) for expected failures with visible signatures. Pick one style per codebase.

## Common pitfalls and traps
<!-- bite: 98be040c-7c44-4db9-b3b6-8562355fbc00 -->

1. **Base handler first.** It catches everything, including the specific errors below it — first match wins (Worked example 1). Derived before base, always.
2. **Catching by value.** Slices the exception: `what()` and the derived type are gone. `const&`, always.
3. **`throw new MyError()`.** A Java habit; in C++ it throws a pointer that leaks. Throw the object.
4. **Raw resource across a throwing call.** The leak of lesson 06: unwind skips every manual cleanup. RAII or `unique_ptr`, no third option.
5. **Throwing from a destructor.** Implicitly `noexcept`: during unwinding it terminates the program. Report failures from an explicit `close()` called by hand.
6. **Moves without `noexcept`.** Containers copy instead during reallocation (lesson 05) — correct, strong, and silently twice the work.

## Check your understanding
<!-- bite: eeb36181-7cc3-4dcf-acac-e669e9d3541b -->

Try each one before you open the answer.

1. <!-- q: exact id="15368bb6" answer="division by zero" accept="invalid: division by zero" -->
   Worked example 1: `divide(1, 0)` throws. Which handler prints, and what does it say?

   <details><summary>Answer</summary>

   The `invalid_argument` handler: `invalid: division by zero` — derived before base, first match wins.

   </details>

2. <!-- q: exact id="d920192a" answer="gone inner" -->
   Worked example 2's output order — which guard prints `gone` first during unwinding?

   <details><summary>Answer</summary>

   The inner one: destruction is exact reverse order of construction (`gone inner`, then `gone outer`, then `caught`).

   </details>

3. <!-- q: mcq id="d25a4d56" -->
   A `noexcept` function throws anyway. What happens?

   - [ ] The exception propagates to the caller as usual
   - [x] `std::terminate` runs immediately — no unwinding, no catching
   - [ ] The throw is silently swallowed

   <details><summary>Answer</summary>

   Termination, verified: g++ warns at compile time (-Wterminate) and the run prints `terminate called after throwing...` before dying.

   </details>

4. <!-- q: gap id="28bfff62" answers="const" -->
   Exceptions are thrown by value and caught by ___ reference.

   <details><summary>Answer</summary>

   `const&` — by value would slice the exception and lose the derived `what()`.

   </details>

5. <!-- q: open id="1819c061" -->
   In your own words: why are RAII and exceptions "the same design" rather than two features?

   <details><summary>Answer</summary>

   Model answer: exceptions create exit paths the programmer did not write, from every call that can throw. RAII attaches cleanup to scope exit itself, so those paths — normal, early, exceptional — all run the same destructors automatically. Without RAII each acquisition would need its own try/catch cleanup; with raw resources, unwinding leaks (verified).

   </details>

6. <!-- q: exact id="006d1d57" answer="8080" -->
   The `expected` demo: `parse("")` is empty-input error; `parse("8080")` — what value does it hold?

   <details><summary>Answer</summary>

   $8080$, with `has_value()` true — the same program printed the error enum for the empty case and the fallback $42$ via `value_or`.

   </details>

## Check your understanding: worked problems
<!-- bite: 4b6009ff-efe6-4e5c-b8eb-b502acade139 -->

1. <!-- q: exact id="d64814ce" answer="2.5" -->
   After the caught throw, `divide(10, 4)` runs on the happy path. What does it return?

   <details><summary>Answer</summary>

   $2.5$ — and the happy path executed no handler machinery at all (zero-cost when nothing throws).

   </details>

2. <!-- q: exact id="358a1fc1" answer="strong" -->
   A function builds its result in a temporary, swaps it in only on success, and a throw midway leaves the object byte-identical. Which guarantee is that?

   <details><summary>Answer</summary>

   The strong guarantee: unchanged on failure, commit-or-rollback. Contrast basic, where valid-but-changed is acceptable.

   </details>

3. <!-- q: exact id="b0ddb5af" answer="42" -->
   `parse("").value_or(42)` in the verified demo — what does it yield?

   <details><summary>Answer</summary>

   $42$: the error branch substituted the fallback, no throw, no crash.

   </details>

4. <!-- q: exact id="e881e55c" answer="expected" accept="std::expected" -->
   Parsing input where failure is routine and the caller must handle it — the C++23 type that puts the error in the signature is `std::___`.

   <details><summary>Answer</summary>

   `std::expected<T, E>` — Rust's `Result` in C++ dress, propagation manual but visible.

   </details>

## Practice — independent task
<!-- bite: c24ec2b0-a9e4-4528-8f93-7e4a5875044c -->

In `menu/`, build each program yourself and predict before running:

1. `exc.cpp` from Worked example 1. Predict both lines; then move the generic handler above the specific one and predict what changes.
2. `unwind.cpp` from Worked example 2. Predict the five lines; then add a third guard in `main` and predict where its `gone` lands.
3. The `expected` demo (build `-std=c++23`). Predict all four output lines, then make `parse` return an error for `"8080"` too and re-predict the `transform` line.

**Done when** all three build and run, predictions matched — derived handler first, `gone inner` before `gone outer`, `1 8080` / `0 1` / `42` / `0` — and you can say which lines of cleanup your code did *not* write.

## Tradeoffs, limits and extensions
<!-- bite: 499737c2-3a3b-40d6-b1de-99e5a23d6341 -->

Exceptions buy invisible, mandatory error handling and constructor failure reporting, paid for in invisible control flow, unwinding tables, and a correctness discipline (RAII everywhere, guarantees documented) that most code only half-practices. Hence the industry split: enabled where deep stacks and constructors dominate, disabled (`-fno-exceptions`) where latency, size, or determinism rule. `expected` is the visible-signature middle path now arriving. Whichever your codebase picks, consistency is the rule everyone agrees on.

## Before moving on
<!-- bite: d02ffd37-838c-42fc-af63-cf7d915a7775 -->

You can throw and catch correctly, watch unwinding clean up in reverse order, document guarantees, and choose `expected`/`optional`/codes where exceptions do not belong. Compile-time evaluation is next.

**Next:** [[languages/05-cpp/13-constexpr-and-compile-time|13 — constexpr and Compile-Time]]. `constexpr`, `consteval`, and computation the compiler does for you.

## Related
<!-- bite: 60db0e26-c56f-4b96-83bb-7f5a178b2c88 -->
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] — what makes unwinding safe
- [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]] — `noexcept` moves
- [[languages/03-rust/07-option-and-result|Rust: Result]] — the model `std::expected` adopts
- [[languages/04-c/10-the-standard-library|C: errno]] — the alternative C++ inherited
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 2e5494de-271d-4259-b039-c1cbc4228e36 -->

- **Run:** worked example 1 printed `invalid: division by zero` then `2.5`; unwinding printed make/gone order exactly as walked; the `noexcept` thrower drew `-Wterminate` and `terminate called after throwing an instance of 'std::runtime_error'`; the `expected` demo (built `-std=c++23`) printed `1 8080`, `0 1`, `42`, `0`. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic` unless noted, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate → Advanced. **Covers:** Exceptions, the safety guarantees that make them workable, and why a large slice of the C++ industry disables them entirely.
