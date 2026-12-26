---
id: 4817264c-4da8-438e-adef-435022e42c29
---

# Smart Pointers and Ownership

**A smart pointer is an object that holds a pointer and frees the memory for you when it is no longer needed.**

## Before you start
<!-- bite: 8b1896a5-05e7-4785-896e-59bf7c0f7fb4 -->

You need [[languages/05-cpp/04-classes-and-raii|lesson 04]]'s RAII — constructors and destructors that run themselves — and [[languages/05-cpp/05-copy-move-and-the-rule-of-five|lesson 05]]'s move semantics, because `unique_ptr` is move-only for exactly the reasons lesson 05 teaches.

After this lesson you will be able to:

1. Create, move, reset and release a `unique_ptr`, and state its size.
2. Use `shared_ptr` counts honestly, and break a cycle with `weak_ptr`.
3. Read an ownership contract straight off a function signature.
4. Reach for `std::optional`, `std::span` and `std::string_view` where a pointer or a value is the wrong shape.

Everything below was compiled and run with `g++` 16.2.1 while this lesson was written — including the leak, which AddressSanitizer caught in the raw-pointer version and could not find in the smart one.

## What a smart pointer is
<!-- bite: 234c7d6d-ab18-4b27-bf75-4c22a5798c91 -->

Who frees this memory? Ownership is the question of which part of the program is responsible for freeing a piece of memory. Smart pointers make that answer clear in the code, which removes a whole family of memory bugs. A smart pointer is just RAII from [[languages/05-cpp/04-classes-and-raii|lesson 04]] aimed at memory: an object that holds a pointer, and whose destructor deletes what it points at.

## Think of it like this
<!-- bite: a10ccc3a-8b63-43fc-be40-4b76b280c961 -->

Think of a cloakroom ticket. A raw `new` is handing your coat to a stranger with no ticket: somebody must remember to ask for it back, every time, on every path out of the room. A `unique_ptr` is the ticket stub in your own pocket — the coat is yours, the stub proves it, and the coat is collected when you leave. A `shared_ptr` is a group booking: several tickets, one coat, and the cloakroom only gives it up when the last ticket holder leaves.

**Where the analogy stops working.** Tickets do not form cycles. Two `shared_ptr`s holding each other form a closed loop the counter can never reach zero on — Worked example material below, and the reason `weak_ptr` exists. And a ticket cannot be photocopied into a second owner: `unique_ptr` copying is a compile error, by design.

## Where we stopped
<!-- bite: ecc09b83-f811-4fc7-9be6-70ae1041c94a -->

[[languages/05-cpp/04-classes-and-raii|Lesson 04]] built `FileHandle`, a class owning a C file handle, and knew the copy/move story from [[languages/05-cpp/05-copy-move-and-the-rule-of-five|lesson 05]] would decide whether that class was safe to copy. This lesson stops hand-writing that story for memory: the standard library already wrote it, as `unique_ptr`. The scratch file is `menu/smart.cpp` — the `Widget` lifecycle, watched.

## Terms used in this lesson
<!-- bite: 02fc076e-bb4b-4e01-9cfb-98a5512ac606 -->

1. **Ownership**: The duty to free a resource exactly once. "Who owns this pointer?" is the question every signature in this lesson answers.
2. **Smart pointer**: An object that behaves like a pointer (`->`, `*`, indexing) but owns what it points at and frees it in the destructor. `std::unique_ptr` and `std::shared_ptr` are the two in this lesson.
3. **Reference count**: A counter, kept beside a shared object, saying how many `shared_ptr`s currently own it. At zero, the object is destroyed.
4. **Control block**: The bookkeeping block a `shared_ptr` carries beside the object — the count, and (for `weak_ptr`) a second count of mere observers.
5. **Cycle**: Two objects owning each other in a loop, so no count ever reaches zero. A real leak, demonstrated below.
6. **View**: A non-owning window onto data someone else owns — `std::span` (pointer plus length) and `std::string_view` (a read-only text window). Views never free anything, and dangle if the owner dies first.
7. **Vocabulary type**: A small standard type whose name says what it means in a signature: `optional` for "maybe a value", `span` for "a stretch of someone else's array", `unique_ptr` for "mine to free".

## Why
<!-- bite: d3e9ccab-1b74-4c7b-8a55-52a07f11b9e3 -->

```cpp
Widget *w = new Widget();
do_something();               // if this throws, w LEAKS
delete w;
```

Manual `new`/`delete` has every failure mode from [[languages/04-c/08-memory-management|C's memory management]], plus exceptions creating new paths out of a function that skip your `delete`.

Smart pointers apply [[languages/05-cpp/04-classes-and-raii|RAII]]: the pointer is an object, and its destructor frees. Worked example 2 runs both versions of this snippet under a leak checker.

> **Modern C++ rule: no raw `new`, no raw `delete`, ever.** If you type `delete`, you're writing 2005 C++ or implementing a container.

## `std::unique_ptr` — the default
<!-- bite: 393d1987-1fe0-4b1e-a39a-2a06721464d9 -->

```cpp
#include <memory>

auto w = std::make_unique<Widget>(arg1, arg2);   // ALWAYS prefer make_unique
std::unique_ptr<Widget> w(new Widget());          // works; don't

w->method();
(*w).method();
Widget *raw = w.get();          // borrow, without transferring ownership
w.reset();                       // delete now
w.reset(new Widget());           // delete and take a new one
Widget *r = w.release();         // give up ownership — YOU must delete it now
if (w) { }                       // null check
```

**Exactly one owner.** `unique_ptr` is move-only — it cannot be copied:

```cpp
auto a = std::make_unique<Widget>();
auto b = a;                       // ERROR — copy is deleted
auto b = std::move(a);            // ownership transfers; a is now null
```

This is [[languages/03-rust/03-ownership|Rust's ownership]] as a library type. The difference is that Rust makes using the moved-from `a` a compile error; C++ leaves you a null pointer to dereference — check it before you use it.

**Zero overhead.** A `unique_ptr` is the size of a raw pointer, and its operations inline away. There is no reason to use a raw owning pointer instead — Worked example 1 measures the size.

```cpp
auto arr = std::make_unique<int[]>(100);    // array form — calls delete[]
arr[0] = 1;
```

### Custom deleters

```cpp
auto closer = [](FILE *f) { if (f) std::fclose(f); };
std::unique_ptr<FILE, decltype(closer)> file(std::fopen("x.txt", "r"), closer);
```

This is how you wrap any C API's create/destroy pair without writing a class — and it's the answer to "should I write my own RAII wrapper?" most of the time. → [[languages/04-c/10-the-standard-library|C's stdlib]] is full of these pairs. Verified while writing: with a `std::cout` in the deleter, the custom close printed at scope exit, exactly like the destructor in lesson 04.

## Worked example 1: one owner, watched
<!-- bite: 7b39ccf4-4ba2-4272-a84c-eacfefd507c6 -->

Type this as `menu/smart.cpp`, build it, run it:

```cpp
#include <iostream>
#include <memory>
struct Widget {
    Widget() { std::cout << "made\n"; }
    ~Widget() { std::cout << "gone\n"; }
    void poke() { std::cout << "poke\n"; }
};
int main() {
    std::cout << sizeof(std::unique_ptr<Widget>) << " " << sizeof(Widget*) << "\n";
    auto w = std::make_unique<Widget>();
    w->poke();
    auto u = std::move(w);
    std::cout << (w == nullptr) << " " << (u != nullptr) << "\n";
    u.reset();
    std::cout << "after reset " << (u == nullptr) << "\n";
}
```

On the authoring machine (g++ 16.2.1) it printed exactly:

```text
8 8
made
poke
1 1
gone
after reset 1
```

Walk it: `8 8` — the smart pointer is one pointer wide, the zero-overhead promise measured. `made`, `poke` — created and used through the smart pointer exactly like a raw one. `1 1` — after the move, the source `w` is null and the destination `u` is not: ownership transferred. `gone`, then `after reset 1` — `reset()` destroyed the `Widget` immediately (not at scope end), and left `u` null.

And the copy that must not compile:

```cpp
auto a = std::make_unique<Widget>();
auto b = a;   // error: use of deleted function
```

Compiled alone, g++ said `use of deleted function 'std::unique_ptr<...>::unique_ptr(const std::unique_ptr<...>&)'` — the copy constructor is deleted, so the compiler forbids a second owner before the program ever runs.

**Answer:** one owner, pointer-sized, moves by transfer, frees on reset or at scope end — and the type system, not a comment, enforces every part of that sentence.

## Worked example 2: the leak, and its absence
<!-- bite: 2f83bc31-43ee-43df-8531-00ed2c096a7c -->

The Why section's snippet, run both ways under AddressSanitizer's leak checker. Raw version:

```cpp
#include <stdexcept>
struct Widget {};
void raw_path() {
    Widget *w = new Widget();
    (void)w;
    throw std::runtime_error("boom");
}
int main() { try { raw_path(); } catch (...) {} }
```

Built with `-fsanitize=address`, it reported `Direct leak of 1 byte(s) in 1 object(s)`, allocated at the `new` line in `raw_path` — the exception left through the side door, and the `delete` that was never written on that path leaked the allocation forever.

Change two lines — `auto w = std::make_unique<Widget>();` instead of the raw `new`, throw at the same place — and the same checker reported **nothing**: exit clean. The destructor ran during unwinding, exactly as in lesson 04's `FileHandle`, and freed the object before the `catch` block ran.

**Answer:** the raw version leaks one allocation per exceptional exit; the `unique_ptr` version leaks none, with no `delete` written anywhere. That difference is the whole lesson.

## `std::shared_ptr` — when ownership is genuinely shared
<!-- bite: f33d8c0b-8952-4e71-ba1e-7cabd8a670e3 -->

```cpp
auto a = std::make_shared<Widget>();
auto b = a;                        // both own it; refcount == 2
std::cout << a.use_count();        // 2
```

Reference counted. The object is destroyed when the last `shared_ptr` goes away. Verified while writing — this program printed `16`, `1`, `2`, `1`, `widget gone`, `after reset`, in that order: the destructor waited for the final `reset()` and ran before the next line printed.

**It is not free:**

- **Two allocations** with `new` (control block + object); **one** with `make_shared`, which is why you use it
- **Twice the size** of a raw pointer (object pointer + control block pointer) — the `16` above, against `unique_ptr`'s `8`
- **Atomic refcount updates** on every copy and destruction — a real cost in hot paths and across threads
- **Thread-safe count, NOT thread-safe object.** Two threads sharing a `shared_ptr<Widget>` still need a mutex around the `Widget` itself.

> **Use `unique_ptr` by default. Reach for `shared_ptr` only when ownership is genuinely shared and no single owner outlives the others.** `shared_ptr` everywhere is a common code smell — usually it means nobody worked out who owns what.

## `std::weak_ptr` — breaking cycles
<!-- bite: 922a2161-3e95-4ef1-906b-772d7b82c654 -->

```cpp
struct Node {
    std::shared_ptr<Node> next;
    std::weak_ptr<Node> parent;      // does NOT keep the parent alive
};

if (auto p = node->parent.lock()) {   // returns shared_ptr, or null if it's gone
    p->do_something();
}
```

Two `shared_ptr`s pointing at each other never reach zero and **never free**. Reference counting cannot collect cycles — this is a real leak, not a theoretical one, and it's the classic parent/child tree bug. Verified while writing, with a destructor that prints `node gone`: two nodes holding each other through `shared_ptr`, both locals reset — **no `node gone` line printed at all**. The objects leaked, silently, at program end. Replaced the back-pointer with `weak_ptr` and the same program printed both `node gone` lines, in parent-then-child order, the moment the last strong owner reset.

The convention, identical to [[languages/03-rust/12-smart-pointers-and-interior-mutability|Rust's `Rc`/`Weak`]]: **owners hold `shared_ptr` downward, back-references are `weak_ptr`.**

`weak_ptr` can't be dereferenced directly — you must `lock()` it, which is what makes checking for expiry unavoidable. The `if (auto p = ...)` form above is the idiomatic check: it atomically promotes to a `shared_ptr` while the object lives, and yields nothing when it has gone.

## Seeing ownership on the page
<!-- bite: 67d619cc-e73a-404e-9116-3dc330012901 -->

The three shapes from the verified runs above:

![Three ownership shapes: a unique_ptr with exactly one owner that dies with the object; two shared_ptrs holding a reference count of 2 that falls to 1 when one owner leaves, destroying the object at zero; and a weak_ptr back-reference drawn dashed that observes without keeping alive](images/cpp-smart.svg)

## Expressing ownership in signatures
<!-- bite: 3760b6a4-b682-4f24-9230-5f3060b7b683 -->

This is where smart pointers pay off most: **the parameter type documents the ownership contract**, and the compiler enforces it.

```cpp
void observe(const Widget &w);            // I look at it. I don't own it. It must exist.
void observe(const Widget *w);            // same, but may be null.

void consume(std::unique_ptr<Widget> w);  // I TAKE ownership. Caller must std::move.

void share(std::shared_ptr<Widget> w);    // I take part-ownership and may outlive you.

std::unique_ptr<Widget> create();         // I give you ownership.
Widget &get_ref();                        // I keep ownership; here's a view.
```

> **Take `const T&` or `T*` unless you're taking ownership.** Passing `const std::shared_ptr<T>&` to a function that just reads the object is a common mistake — it couples the callee to the ownership model for no reason. Take `const T&`.

That guidance turns a whole category of "who frees this?" questions into something readable from the signature — which is the same thing a doc comment does in [[languages/04-c/12-modular-c-and-project-structure|C]], except the compiler checks it.

### When a raw pointer is still correct

Raw pointers are fine, and idiomatic, for **non-owning observation**:

```cpp
class Widget {
    Parent *parent_;          // non-owning back-reference; parent outlives us
public:
    void set_parent(Parent *p) { parent_ = p; }
};
```

The rule: **a raw pointer never owns.** It's a nullable view. If it might be null, use `T*`; if it can't, use `T&`.

## `new` and `delete`, for completeness
<!-- bite: 2990f82b-0bbe-44ec-9ffb-05763eac2242 -->

```cpp
Widget *w = new Widget();      // allocate + construct
delete w;                       // destruct + deallocate

int *arr = new int[100];
delete[] arr;                   // MUST match — delete on new[] is UB
```

You need to recognise these in older code. Two classic bugs:

**Mismatched forms** — `delete` on a `new[]` allocation is UB.

**Deleting a derived object through a base pointer without a virtual destructor:**

```cpp
Base *p = new Derived();
delete p;                        // UB unless ~Base() is virtual → leaks the Derived part
```

→ [[languages/05-cpp/07-inheritance-and-virtual-dispatch|Inheritance and Virtual Dispatch]]

## `std::optional` — absence without a pointer
<!-- bite: 5db99a5d-fd55-4437-a71e-bbbb68decce2 -->

```cpp
#include <optional>

std::optional<Widget> find(int id) {
    if (!exists(id)) return std::nullopt;
    return Widget(id);
}

if (auto w = find(42)) {
    w->use();
}
int v = opt.value_or(0);
```

Since C++17, this is the right way to express "might not be there" for a **value** — no pointer, no allocation, no null. It's `Option<T>` from [[languages/03-rust/07-option-and-result|Rust]], with one important difference: **`*opt` on an empty optional is undefined behaviour**, not a compile error. `.value()` throws instead; `operator*` doesn't check. Verified while writing: `find(42)` held a value (`has_value()` printed truth, `*a` gave the stored int), `find(1)` held none (`value_or(-1)` supplied the fallback), and `.value()` on the empty one threw — caught, printed, no undefined behaviour taken. Use `value()`, `value_or`, or the `if` form; reach for `*` only behind a check you wrote yourself.

Related C++17 vocabulary types:

```cpp
std::variant<int, std::string>    // a type-safe union → tagged union, checked
std::any                          // holds anything; requires any_cast
std::span<T>                      // C++20: a non-owning pointer + length view
std::string_view                  // a non-owning view into a string
```

`std::span` and `std::string_view` are the fix for [[languages/04-c/07-arrays-strings-and-decay|C's array decay]] — a pointer that carries its length:

```cpp
void process(std::span<const int> data) {    // accepts vector, array, C array
    for (int x : data) { }                    // knows its size
}
```

**Views don't own.** A `string_view` into a temporary dangles exactly like a reference does:

```cpp
std::string_view sv = std::string("temp");   // DANGLING immediately
```

## Practical rules
<!-- bite: 656b2ba6-5dd9-453e-9090-1e3fdc5be757 -->

1. **`make_unique` by default.** No raw `new`.
2. **`shared_ptr` only for genuinely shared ownership**, and prefer `make_shared`.
3. **`weak_ptr` for back-references**, to break cycles.
4. **Raw pointers and references never own** — they observe.
5. **Take `const T&` unless you're taking ownership.**
6. **`std::optional` for maybe-a-value**, not a pointer.
7. **`std::span` / `std::string_view` for non-owning views**, and watch their lifetimes.

---

## The C++ in this lesson
<!-- bite: 22007fe0-9cc0-47c9-81aa-f3d438936b2d -->

1. **Owning by default**: `make_unique` for the one-owner case — pointer-sized, move-only, frees at scope exit or `reset()`. Copying a `unique_ptr` is a compile error by design.
2. **Sharing on purpose**: `make_shared` counts owners atomically beside the object (16 bytes where `unique_ptr` is 8); the last owner out destroys. The count is thread-safe; the object is not.
3. **Cycles**: two `shared_ptr`s holding each other leak forever. Back-references are `weak_ptr`, promoted with `lock()` when the object is still alive.
4. **Signatures**: `const T&`/`T*` to observe, `unique_ptr<T>` by value to take ownership, `shared_ptr<T>` only for genuine shared ownership, return `unique_ptr<T>` to give it away.
5. **Views and absence**: raw pointers and references never own; `optional<T>` holds maybe-a-value with no allocation (`value()` throws, `operator*` does not check); `span`/`string_view` view without owning and dangle with their owners.

## Common pitfalls and traps
<!-- bite: fd4cbab9-5536-44ce-8e60-e99299cd27ba -->

1. **Raw `new` on an exceptional path.** The leak is silent and per-exit (Worked example 2). `make_unique` removes the path entirely.
2. **`shared_ptr` everywhere.** It usually means ownership was never designed. Default to `unique_ptr` and make sharing earn its place.
3. **A `shared_ptr` cycle.** Parent and child holding each other never free — verified above, no destructor line at all. Back-references are `weak_ptr`.
4. **`const std::shared_ptr<T>&` parameters.** Passing a shared owner to a function that only reads couples it to the refcount for nothing. Take `const T&`.
5. **Dereferencing after a move.** The moved-from `unique_ptr` is null but still in scope; `w->poke()` on it is undefined behaviour. Check, or restructure.
6. **`*opt` on an empty `std::optional`.** No check, no throw — undefined behaviour. `value()` throws; `if (opt)` guards.
7. **Views into temporaries.** `string_view`/`span` into a temporary dangles at the end of the expression. Views borrow; owners must outlive them.

## Check your understanding
<!-- bite: d60a8a01-7d5e-4dff-90b1-ca3cee5627e2 -->

Try each one before you open the answer.

1. <!-- q: exact id="a2473cd0" answer="8" -->
   On the authoring machine, what is `sizeof(std::unique_ptr<Widget>)`, in bytes?

   <details><summary>Answer</summary>

   $8$ — exactly one raw pointer. That is the zero-overhead claim, measured.

   </details>

2. <!-- q: exact id="8dfd4661" answer="2" -->
   `auto a = std::make_shared<Widget>(); auto b = a;` — what does `a.use_count()` print?

   <details><summary>Answer</summary>

   $2$: both smart pointers own the one object, and the count tracks owners, not copies of the pointer variable.

   </details>

3. <!-- q: mcq id="00bb7591" -->
   `auto b = a;` where `a` is a `std::unique_ptr` — what happens?

   - [ ] `b` becomes a second owner of the same object
   - [x] Compile error — the copy constructor is deleted
   - [ ] `b` receives a deep copy of the object

   <details><summary>Answer</summary>

   Compile error, verified: `use of deleted function`. Exactly one owner is a type-system rule, not a guideline.

   </details>

4. <!-- q: gap id="b6659553" answers="weak_ptr" -->
   A parent/child pair holds each other with `shared_ptr` and never frees. The back-reference must be a ___.

   <details><summary>Answer</summary>

   `weak_ptr`. It observes without owning, so the count can reach zero when the real owners let go — verified: with `shared_ptr` both ways, no destructor ran at all.

   </details>

5. <!-- q: open id="5fb0ccd4" -->
   In your own words: a function only reads a `Widget`. What parameter type do you give it, and why not `const std::shared_ptr<Widget>&`?

   <details><summary>Answer</summary>

   Model answer: `const Widget&` (or `const Widget*` if it may be null). It states the read-only contract, needs no ownership, and does not couple the callee to the refcounting model. Passing a shared owner to a mere reader makes the signature lie about who owns what.

   </details>

6. <!-- q: exact id="86223f22" answer="threw" -->
   `find(1)` returns `std::nullopt`. Calling `.value()` on the result (inside a try) — what happens?

   <details><summary>Answer</summary>

   It throws (`std::bad_optional_access`), caught in the verified run. `operator*` in the same situation would be undefined behaviour instead.

   </details>

## Check your understanding: worked problems
<!-- bite: 78aa3380-f651-449e-9305-f08f3a6670f1 -->

1. <!-- q: exact id="546917d0" answer="1" -->
   After Worked example 1's move, `w` (the source) is compared to `nullptr` as `w == nullptr`. What does it print?

   <details><summary>Answer</summary>

   $1$ (true): the move emptied the source. Check before dereferencing a moved-from smart pointer.

   </details>

2. <!-- q: exact id="b072004e" answer="16" -->
   What is `sizeof(std::shared_ptr<Widget>)` on the authoring machine?

   <details><summary>Answer</summary>

   $16$ bytes — the object pointer plus the control-block pointer, twice `unique_ptr`'s $8$.

   </details>

3. <!-- q: exact id="dfb6cea2" answer="gone" accept="widget gone" -->
   Shared demo order: `a` and `b` own one `Widget`; `b` goes out of scope; then `a.reset()` runs. What prints at the reset?

   <details><summary>Answer</summary>

   `widget gone` — the count reached zero only at the reset, and the destructor ran then, before the next statement.

   </details>

4. <!-- q: exact id="2d2bf155" answer="-1" -->
   `find(1)` is empty. What does `.value_or(-1)` return?

   <details><summary>Answer</summary>

   $-1$: the fallback you supplied, with no throw and no undefined behaviour.

   </details>

## Practice — independent task
<!-- bite: 282a7b4b-77f2-414b-b65b-e54334e47f66 -->

In `menu/`, build each program yourself and predict before running:

1. `smart.cpp` from Worked example 1. Predict all six output lines, then run. Then call `w->poke()` after the move and read the crash — which line of the standard did you just break?
2. The shared demo: print the count at each step (`1`, `2`, `1`, gone-at-reset). Then hold the object only through a `weak_ptr` after the last reset and print `expired()`.
3. The cycle: two nodes owning each other. Confirm no destructor prints after both locals reset. Then change one direction to `weak_ptr`, re-run, and say which node died first.

**Done when** all three build and run, predictions matched, and you can point at the deleted-copy error, the leak checker's silence on the smart version, and the cycle's missing destructor lines.

## Tradeoffs, limits and extensions
<!-- bite: 4ca4ee03-6365-44a5-bca9-463154137c3c -->

`unique_ptr` is free in size and cost — there is no excuse for raw owning pointers. `shared_ptr` buys genuine sharing at 2× size, atomic counts, and a cycle hazard that only discipline (weak back-references) prevents. The signature conventions are the real prize: ownership readable from parameter types, enforced by the compiler, at zero runtime cost. Views (`span`, `string_view`) complete the picture and reintroduce lifetime care — they borrow from owners who must outlive them.

## Before moving on
<!-- bite: f8e453c7-e59e-4e42-9c50-c2f5a8de1e5e -->

You can own with `unique_ptr`, share with `shared_ptr`, break cycles with `weak_ptr`, and say the whole contract in a signature. Polymorphism is next: classes that are used through their bases.

**Next:** [[languages/05-cpp/07-inheritance-and-virtual-dispatch|07 — Inheritance and Virtual Dispatch]]. Base classes, virtual functions, and why the destructor is virtual.

## Related
<!-- bite: dc4a0f27-4cb2-419c-8ada-8228368d53c1 -->
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] — the mechanism these are built on
- [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]] — why `unique_ptr` is move-only
- [[languages/03-rust/12-smart-pointers-and-interior-mutability|Rust: Smart Pointers]] — `Box`/`Rc`/`Weak`, the same set
- [[languages/04-c/08-memory-management|C: Memory Management]] — what this replaces
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 3fa3df73-b424-41d4-87ff-74b8d10ca35d -->

- **Run:** `unique_ptr` demo printed `8 8`, `made`, `poke`, `1 1`, `gone`, `after reset 1`; the copy attempt drew `use of deleted function`; under `-fsanitize=address` the raw-new throwing path leaked 1 byte (LeakSanitizer, at the `new` line) while the `make_unique` path exited clean; shared demo printed `16`, counts `1 2 1`, `widget gone` at reset; the shared cycle printed no destructor lines, the weak version printed both; `optional` demo printed values as described with `value()` throwing on empty; the custom deleter printed `custom close` at scope exit. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic`, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** RAII for memory, off the shelf. The reason modern C++ contains almost no `new` and no `delete` at all.
