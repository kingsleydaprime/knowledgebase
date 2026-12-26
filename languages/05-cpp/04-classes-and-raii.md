---
id: f7788065-a33f-4bf0-8eea-a246c99465bc
---

# Classes and RAII

**A class is a type that bundles data together with the functions that work on it, and RAII is the C++ habit of tying a resource, like a file or memory, to an object so it is released when the object goes away.**

## Before you start
<!-- bite: 38392560-fe04-4bb9-bab6-cd8e9cbf4890 -->

You need `g++` working, `menu/main.cpp` running, and the scratch programs from [[languages/05-cpp/02-what-cpp-added|lessons 02]]–[[languages/05-cpp/03-references-and-const|03]] beside it: references, `const`, `auto` and `nullptr` from lesson 03 are used all through this one.

After this lesson you will be able to:

1. Write a class with private data, a constructor, and `const` member functions.
2. Explain RAII and show a destructor running on an exception path.
3. Use member initialiser lists in declaration order, and single-argument constructors with `explicit`.
4. Say which six special member functions the compiler may generate for your class.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written. The reorder warning in the Classes section is a real message from that machine.

## What a class and RAII are
<!-- bite: 11fc90c6-59d0-478a-993a-65e54e9f4f10 -->

Who closes the file when you're done with it? In C, you do — on every path out of the function, including the ones that throw. It is like a hotel key card that stops working the moment you check out: the leaving itself turns the card off, so nobody has to remember. RAII is the idea most good C++ code is built on, and this lesson is it.

## Think of it like this
<!-- bite: 33da3359-3f99-4197-90f2-a793683a9064 -->

Think of a borrowed library book with a self-returning book drop. The moment the book is back inside its cover... no — simpler: think of a hired hall. You collect the key at the door (the constructor grabs the resource), you use the hall (the object lives), and the key goes back into the wall box the moment your booking ends (the destructor releases it). You cannot forget, because forgetting is not one of the things the room lets you do: walk out, and the key is collected either way.

**Where the analogy stops working.** A hall key is collected by a person. In C++ the *language* collects it: the destructor runs at the end of the scope, in reverse order of creation, on normal returns, early returns, and exceptions alike — no person, no checklist. And the resource need not be memory: files, locks, sockets and database connections all fit the same shape.

## Where we stopped
<!-- bite: 96756b3b-2655-46fa-8744-ab8b0bbe7bbf -->

[[languages/05-cpp/01-installing-and-setting-up-cpp|Lesson 01]] left `menu/main.cpp` printing a greeting. [[languages/05-cpp/02-what-cpp-added|Lessons 02]] and [[languages/05-cpp/03-references-and-const|03]] added scratch programs beside it (`vec.cpp`, `refs.cpp`, and friends). This lesson adds two more — `menu/rect.cpp` and `menu/raii.cpp` — and, for the first time, the scratch programs start looking like the real thing: a class with rules, and a resource that cleans itself up.

## Terms used in this lesson
<!-- bite: ab8b1406-36d5-4e80-8adb-bb6c6b8270ea -->

1. **Class**: A type you define that bundles data together with the functions that work on that data. A `Rectangle` class holds a width and height, and knows its own area.
2. **Member**: A piece of data or a function declared inside a class. Data members hold the state; member functions do the work.
3. **Access level**: Who may touch a member. `private` means this class only, `public` means everyone, and `protected` means this class and its derived classes (lesson 07).
4. **Constructor**: The special member function that runs when an object is created, setting it up. `Rectangle(double w, double h)` is one.
5. **Destructor**: The special member function that runs automatically when an object goes away. Written `~Rectangle()`. It is where cleanup lives.
6. **Scope**: The region of code where a name exists — usually a block `{ }`. When execution leaves a scope, its objects are destroyed, last created, first destroyed.
7. **Invariant**: A promise the class keeps true, like "width and height are never negative here because only `scale` with a positive factor is offered" — the reason data members are `private` in the first place.

## Classes
<!-- bite: 849a69a2-9e7c-449c-a8fc-69a78c3adb2c -->

```cpp
class Rectangle {
private:                          // default for `class`
    double width_, height_;

public:
    Rectangle(double w, double h) : width_(w), height_(h) {}   // constructor

    double area() const { return width_ * height_; }
    void scale(double f) { width_ *= f; height_ *= f; }
};
```

```cpp
struct Point { double x, y; };    // `struct` = class with default PUBLIC access
```

`class` and `struct` differ **only** in default access. Convention: `struct` for passive data with public members, `class` when there are invariants to protect.

Access levels: `private` (this class only), `protected` (this class and derived), `public` (everyone). C++ has no package/module-level access, so `friend` exists as the escape hatch — use it sparingly, usually for operator overloads.

Running this class (Worked example 1 has the full program) printed `12` for a $3 \times 4$ rectangle, then $48$ after `scale(2.0)` — both dimensions doubled, area quadrupled.

### Member initialiser lists

```cpp
Rectangle(double w, double h) : width_(w), height_(h) {}      // initialise
Rectangle(double w, double h) { width_ = w; height_ = h; }    // default-construct, then ASSIGN
```

The first **initialises**; the second default-constructs the members and then assigns over them. For a plain number that is identical; for a `std::string` it is a wasted construction, and for a `const` member or a reference member the second form **does not compile at all**.

**Always use the initialiser list.** Members are initialised in **declaration order**, not the order you write in the list — `-Wreorder` warns when they differ, and you should listen:

```cpp
class Widget {
    int a_, b_;
public:
    Widget(int x) : b_(x), a_(b_) {}   // BUG: a_ is initialised FIRST, from garbage b_
};
```

Compiled with `-Wreorder` on the authoring machine, g++ said exactly that: `'Widget::b_' will be initialized after 'Widget::a_'`. The member written second in the list is built first in real life. (This one we only compile — reading the uninitialised `b_` in the run would be undefined behaviour.)

## RAII
<!-- bite: 5b1b501b-9d0b-4c78-8e77-6708475bffda -->

**Resource Acquisition Is Initialisation.** The name is bad and the idea is the best one in the language:

> **Acquire a resource in a constructor. Release it in the destructor. The object's lifetime _is_ the resource's lifetime.**

```cpp
class FileHandle {
    FILE *f_;
public:
    explicit FileHandle(const char *path) : f_(std::fopen(path, "r")) {
        if (!f_) throw std::runtime_error("cannot open file");
    }
    ~FileHandle() { if (f_) std::fclose(f_); }      // ALWAYS runs on scope exit

    FILE *get() const { return f_; }
};

void process() {
    FileHandle f("data.txt");
    do_work(f.get());
    // fclose happens here. On a normal return, an early return, OR an exception.
}
```

Compare the [[languages/04-c/08-memory-management|C version]]:

```c
int process(void) {
    FILE *f = fopen("data.txt", "r");
    if (!f) return -1;
    if (do_work(f) != 0) { fclose(f); return -1; }
    fclose(f);                                        // remember again
    return 0;
}
```

Every exit path has to remember. RAII makes forgetting **impossible**, because the destructor is called by the language.

## Why RAII beats the alternatives here
<!-- bite: b466a461-c3f1-4f22-a167-57021bfe6343 -->

| Mechanism            | Problem                                                          |
| -------------------- | ---------------------------------------------------------------- |
| `goto cleanup` (C)   | you must write it, every time, in every function                 |
| `try/finally` (Java) | you must write it, at every call site                            |
| `defer` (Go)         | you must write it, at every acquisition                          |
| `with` (Python)      | you must write it, and only in that block                        |
| **destructor (C++)** | **written once, in the class. Every user gets it automatically** |

That's the distinction: RAII puts the cleanup in the **type**, so no caller can forget. Every other mechanism puts it at the _call site_, where it's one omission away from a leak.

The other mechanisms also don't compose. An object holding three RAII members releases all three, in reverse order, automatically — no nesting required.

### It's not just memory

The pattern applies to every resource with an acquire/release pair:

```cpp
std::lock_guard<std::mutex> lock(mu);   // unlocks on scope exit, even on exception
std::unique_ptr<Widget> w = ...;         // deletes
std::fstream file("x.txt");              // closes
```

Locks are the strongest case. A `mutex.lock()` / `mutex.unlock()` pair with an exception or an early return between them is a deadlock; `lock_guard` makes that unrepresentable.

## Seeing RAII on the page
<!-- bite: 62834611-2940-437b-be31-ea9e92d2491b -->

The `FileHandle` from Worked example 2, drawn as a timeline (verified against the real run there):

![RAII lifetime: a FileHandle object is constructed and opens the file, work happens inside its scope, and on every exit path - normal return, early return, or exception unwinding - the destructor runs and closes the file before anything else continues](images/cpp-raii.svg)

## Destructors
<!-- bite: d5cf0efe-1d60-4b23-b693-26fe6d418b9a -->

```cpp
~Rectangle() { }                    // called automatically at end of scope
```

Destruction is **deterministic** — at end of scope, in **reverse construction order**. Not "eventually", not "when the GC runs". That determinism is what makes RAII work for scarce resources like file descriptors and locks, where a finaliser in a GC'd language is useless.

Two rules:

**Never let a destructor throw.** Destructors are implicitly `noexcept`; throwing from one during stack unwinding calls `std::terminate`. If cleanup can fail, provide an explicit `close()` that reports it, and have the destructor swallow.

**Any class meant for inheritance needs a `virtual` destructor:**

```cpp
class Base {
public:
    virtual ~Base() = default;      // WITHOUT virtual, deleting via Base* is UB
};

Base *p = new Derived();
delete p;                            // only calls ~Base() unless it's virtual → leak
```

→ [[languages/05-cpp/07-inheritance-and-virtual-dispatch|Inheritance and Virtual Dispatch]]

## Constructors in detail
<!-- bite: 3dfa556f-a71c-42ee-8145-566d0e6001db -->

```cpp
class Widget {
public:
    Widget() = default;                          // default constructor
    explicit Widget(int n);                      // one argument — mark it explicit
    Widget(int n, std::string s);
    Widget(std::initializer_list<int> vals);     // for Widget{1, 2, 3}
};
```

**`explicit` on any single-argument constructor.** Without it, C++ will implicitly convert:

```cpp
class Buffer { public: Buffer(int size); };      // not explicit

void f(Buffer b);
f(42);                                            // compiles — creates a 42-byte Buffer
```

That implicit conversion is almost never what you want and produces genuinely confusing bugs. Mark it `explicit` and `f(42)` becomes a compile error.

### Delegating and defaulted

```cpp
class Widget {
    int a_, b_;
public:
    Widget(int a, int b) : a_(a), b_(b) {}
    Widget(int a) : Widget(a, 0) {}      // delegates to the other constructor

    Widget() = default;                   // ask for the compiler's version
    Widget(const Widget&) = delete;       // explicitly FORBID copying
};
```

`= delete` is how you make a type non-copyable, and it produces a clear error rather than a link failure.

### The brace-initialisation trap

```cpp
std::vector<int> a(5, 0);     // 5 elements, all 0
std::vector<int> b{5, 0};     // TWO elements: 5 and 0
```

Braces prefer `std::initializer_list` constructors when one exists. This is C++'s most common modern gotcha. Braces are otherwise better — they prevent narrowing conversions — but for containers with size arguments, use parentheses.

The _actual_ most vexing parse:

```cpp
Widget w();        // declares a FUNCTION named w returning Widget — not a variable
Widget w;          // what you meant
Widget w{};        // also what you meant, unambiguously
```

## Worked example 1: a rectangle, run
<!-- bite: 6fb8f322-6c70-4bd3-9030-980fd553a1c0 -->

Type this as `menu/rect.cpp` (the `Rectangle` class from the Classes section, plus a `main`), build it the [[languages/05-cpp/01-installing-and-setting-up-cpp|lesson 01]] way, and run it:

```cpp
#include <iostream>
class Rectangle {
    double width_, height_;
public:
    Rectangle(double w, double h) : width_(w), height_(h) {}
    double area() const { return width_ * height_; }
    void scale(double f) { width_ *= f; height_ *= f; }
};
int main() {
    Rectangle r(3.0, 4.0);
    std::cout << r.area() << "\n";
    r.scale(2.0);
    std::cout << r.area() << "\n";
}
```

On the authoring machine (g++ 16.2.1) it printed `12`, then `48`. Walk it:

1. `Rectangle r(3.0, 4.0)` runs the constructor: the initialiser list sets `width_` to $3$ and `height_` to $4$ directly, in declaration order.
2. `r.area()` is a `const` method, so it may be called here; it returns $3 \times 4 = 12$.
3. `r.scale(2.0)` multiplies both members in place: width $3 \to 6$, height $4 \to 8$.
4. Second `r.area()`: $6 \times 8 = 48$.

**Answer:** $12$, then $48$ — doubling both sides quadruples the area, and the class kept its own numbers consistent the whole time. Nobody outside the class can set a negative width by accident, because nobody outside can touch `width_` at all.

## Worked example 2: the file that closed itself
<!-- bite: fb0ca94a-b3e3-4808-953f-108b22df230d -->

This is the RAII section's `FileHandle`, with two prints added so you can watch the destructor work. Type it as `menu/raii.cpp`, put any text file beside it named `data.txt`, build and run:

```cpp
#include <cstdio>
#include <iostream>
#include <stdexcept>
class FileHandle {
    FILE *f_;
public:
    explicit FileHandle(const char *path) : f_(std::fopen(path, "r")) {
        if (!f_) throw std::runtime_error("cannot open file");
    }
    ~FileHandle() { if (f_) { std::fclose(f_); std::cout << "closed\n"; } }
    FILE *get() const { return f_; }
};
void process() {
    FileHandle f("data.txt");
    std::cout << (f.get() != nullptr) << "\n";
    throw std::runtime_error("boom");
}
int main() {
    try { process(); } catch (const std::exception &e) { std::cout << "caught: " << e.what() << "\n"; }
}
```

On the authoring machine it printed, in order:

```text
1
closed
caught: boom
```

Walk it: the constructor opened the file (the `1` says `get()` is not null). Then `process` threw — there was **no** `fclose` on this path, no early return written by hand, nothing. The language destroyed `f` while unwinding the stack toward the `catch`, and the destructor printed `closed` **before** `caught: boom` appeared. The cleanup happened on the exceptional road, in the right order, without the programmer writing it at the exit.

**Answer:** `1`, `closed`, `caught: boom` — and the middle line is the whole lesson: the destructor ran because the scope ended, however it ended.

## Static and special member functions
<!-- bite: 1b205d59-e836-4c54-be01-03b8316b1257 -->

```cpp
class Counter {
    static inline int count_ = 0;        // C++17: define inline, in the header
public:
    Counter() { ++count_; }
    static int count() { return count_; }   // no `this`
};

Counter::count();
```

Before C++17, a static data member needed a separate definition in exactly one `.cpp` — a classic source of linker errors. `static inline` fixes that.

The compiler will also generate six special member functions if you don't write them yourself:

```cpp
Widget();                            // default constructor
~Widget();                           // destructor
Widget(const Widget&);               // copy constructor
Widget& operator=(const Widget&);    // copy assignment
Widget(Widget&&);                    // move constructor
Widget& operator=(Widget&&);         // move assignment
```

Which ones it generates, and when writing one suppresses another, is the **rule of zero/three/five** — the next note, and the thing that most often silently breaks a class that manages a resource.

## Practical rules
<!-- bite: 420d6747-98f5-44f8-8448-59800c82fb12 -->

1. **RAII for every resource.** Memory, files, locks, sockets, connections.
2. **Member initialiser lists**, in declaration order.
3. **`explicit` on single-argument constructors.**
4. **`virtual ~Base()`** on anything with virtual functions.
5. **Destructors never throw.**
6. **`const` on every method that doesn't modify.**
7. **Prefer the standard library's RAII types** — `std::unique_ptr`, `std::lock_guard`, `std::fstream` — over writing your own. → [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers]]

## The C++ in this lesson
<!-- bite: 854e408f-8429-4212-9033-2e41fd261301 -->

1. **Classes**: data + functions as one type; `private` members protect the invariant, `public` is the interface. `struct` differs only in default access.
2. **Initialisation**: member initialiser lists build members directly, in declaration order (`-Wreorder` guards you); writing them in the body default-constructs then assigns — wasted work, and impossible for `const`/reference members.
3. **RAII**: acquire in the constructor, release in the destructor. Destruction is deterministic, reverse-order, and runs on every exit path including exceptions. Destructors never throw; bases intended for inheritance get `virtual` destructors.
4. **Constructors**: delegate instead of duplicating; `= default` asks for the compiler's version; `= delete` forbids one outright; `explicit` on one-argument constructors stops silent conversions. Braces prefer `initializer_list` — `vector<int>(5, 0)` is five zeros, `vector<int>{5, 0}` is the two numbers 5 and 0.
5. **Statics and specials**: `static inline` defines a class-wide member in the header (C++17); six special member functions may be compiler-generated, governed next lesson by the rule of zero/three/five.

## Common pitfalls and traps
<!-- bite: e5c1e99c-43d8-4fa3-947a-c148839cf4c4 -->

1. **Listing members out of order.** The initialiser list order does not decide build order — declaration order does. `Widget(int x) : b_(x), a_(b_)` reads the still-empty `b_`. Listen to `-Wreorder`.
2. **`Widget w();` declares a function.** The most vexing parse: parentheses with nothing inside are a function declaration, not an object. Write `Widget w;` or `Widget w{};`.
3. **Braces where you meant sizes.** `std::vector<int>{5, 0}` holds two elements ($5$ and $0$), not five zeros. Parentheses for sizes, braces for contents.
4. **Cleaning up by hand "just in case".** A manual `fclose` beside an RAII owner double-closes. The destructor owns the cleanup; let it.
5. **A missing `explicit`.** `f(42)` silently builds a `Buffer` nobody asked for. One-argument constructors are `explicit` unless conversion is the point.
6. **A throwing destructor.** During unwinding it calls `std::terminate` and takes the program down. Report cleanup failures from an explicit `close()` instead.

## Check your understanding
<!-- bite: e141641f-8c4f-4352-9f84-787085484e8c -->

Try each one before you open the answer.

1. <!-- q: mcq id="21f3add7" -->
   A `Rectangle` is built with width $3$ and height $4$, then `scale(2.0)` runs. What does `area()` return afterwards?

   - [ ] $24$ — doubling one side doubles the area
   - [x] $48$ — both sides doubled: $6 \times 8$
   - [ ] $12$ — `area()` is `const`, so nothing changed

   <details><summary>Answer</summary>

   $48$. `scale` is not `const`, so it rewrites both members: $3 \to 6$ and $4 \to 8$, and $6 \times 8 = 48$.

   </details>

2. <!-- q: exact id="b636a1c9" answer="closed" -->
   In Worked example 2, `process()` throws after opening the file. What prints between the `1` and `caught: boom`?

   <details><summary>Answer</summary>

   `closed` — the destructor ran during stack unwinding, before the `catch` block executed.

   </details>

3. <!-- q: gap id="7069b0bb" answers="declaration" -->
   Members are initialised in ___ order in the list, whatever order the initialiser list writes them.

   <details><summary>Answer</summary>

   Declaration order. That is why `Widget(int x) : b_(x), a_(b_)` reads `b_` before it is set — `-Wreorder` warns.

   </details>

4. <!-- q: mcq id="7a85ebcd" -->
   `std::vector<int> b{5, 0};` — what is `b.size()`?

   - [ ] $5$ — five elements, all zero
   - [x] $2$ — the elements $5$ and $0$, via the initializer_list constructor
   - [ ] An error — braces cannot initialise a vector

   <details><summary>Answer</summary>

   $2$. Braces prefer an `initializer_list` constructor when one exists, so `{5, 0}` is the contents, not a size and a fill.

   </details>

5. <!-- q: open id="72f29e1b" -->
   In your own words: why is RAII stronger than writing `fclose` at every exit, or a `finally`/`defer` at every call site?

   <details><summary>Answer</summary>

   Model answer: the cleanup lives in the type, written once in the destructor, so every user of the class gets it automatically on every exit path — normal, early, and exceptional. Call-site mechanisms must be remembered at every acquisition; one omission leaks. RAII makes forgetting impossible because the language, not the programmer, triggers the cleanup.

   </details>

6. <!-- q: exact id="54f4c724" answer="2" -->
   With `Counter` from the Static members section: `Counter::count()` prints $0$, then two default-constructed counters are made. What does it print next?

   <details><summary>Answer</summary>

   $2$: each construction bumped the one shared `count_`, and the static member function reads it with no object at all.

   </details>

## Check your understanding: worked problems
<!-- bite: 3d3dfcbd-c8d6-409f-a18f-ce2a720fae2a -->

1. <!-- q: exact id="3c982106" answer="5" -->
   `std::vector<int> a(5, 0);` — what is `a.size()`, and what is `a[4]`?

   <details><summary>Answer</summary>

   Size $5$, and `a[4]` is $0$: parentheses mean "size 5, filled with 0" — the opposite trap to braces.

   </details>

2. <!-- q: exact id="1c534163" answer="function" accept="a function" -->
   `Widget w();` inside `main` — what has just been declared?

   <details><summary>Answer</summary>

   A function named `w` returning a `Widget` — the most vexing parse. No object exists until you write `Widget w;` or `Widget w{}`.

   </details>

3. <!-- q: exact id="0d773694" answer="explicit" -->
   A one-argument constructor that must not silently convert an `int` into an object is marked ___.

   <details><summary>Answer</summary>

   `explicit`. With it, `f(42)` is a compile error; without it, it quietly builds the object.

   </details>

4. <!-- q: open id="f6c41b8d" -->
   Two objects, `first` then `second`, are both declared in one scope, with destructors that print their names. In what order do they die, and why?

   <details><summary>Answer</summary>

   Model answer: `second`, then `first`. Destruction is in exact reverse order of construction, always — which is why the inner of two nested RAII objects releases its resource first.

   </details>

## Practice — independent task
<!-- bite: cbd9b002-ae3b-4530-964c-f9ea7beab5a4 -->

In `menu/`, build both programs yourself and predict before running:

1. `rect.cpp` from Worked example 1. Then add a `perimeter()` const method and print it for the scaled rectangle (predict: $28$).
2. `raii.cpp` from Worked example 2. Remove the `throw`, run it again (predict: `1`, `closed`, and no catch line), then point it at a missing file and predict the constructor's message.

**Done when** both build and run, your predictions matched — $12$ then $48$; `closed` before `caught: boom` on the throw path — and you can say which line of your code, if any, closed the file on the exceptional path. (None: that is the point.)

## Tradeoffs, limits and extensions
<!-- bite: 6867ef69-e579-43d4-bb18-2d978158c982 -->

RAII's strength is determinism: cleanup at a known moment, on every path, with no collector to schedule it. Its cost is paid up front — every resource-owning type must be designed with its destructor (and, next lesson, its copy and move story) in mind, and a class that gets that story wrong breaks in ways a compiler error would have been kinder about. `struct` versus `class` is only default access, but the convention carries meaning for readers. The comparisons table (goto, finally, defer, with) is the honest frame: RAII is the one mechanism stored in the type instead of repeated at every call site.

## Before moving on
<!-- bite: eda4e801-b33c-499d-9acc-0326f0ad222f -->

You can write a class with private data and a `const` interface, initialise members in declaration order, and tie a resource's life to an object's life so cleanup runs itself. Next lesson: what happens when your class owns something and gets copied.

**Next:** [[languages/05-cpp/05-copy-move-and-the-rule-of-five|05 — Copy, Move and the Rule of Five]]. Copying, moving, and the six special members that decide both.

## Related
<!-- bite: 03e0a0e5-748a-4567-80e8-ee510d6d1a77 -->

- [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]] — what happens when your class owns something
- [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers and Ownership]] — RAII for memory, off the shelf
- [[languages/03-rust/03-ownership|Rust: Ownership]] — RAII promoted from convention to rule
- [[languages/04-c/08-memory-management|C: Memory Management]] — what you'd write without it
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 8a6ac577-da3c-4fdf-90f7-3f6f627e6415 -->

- **Run:** `rect.cpp` printed `12` then `48`; `raii.cpp` (with a one-line `data.txt`) printed `1`, `closed`, `caught: boom` in that order — the destructor ran during unwinding, before the catch; `braces.cpp` printed sizes `5 2` with elements `5 0`; `counter.cpp` printed `0` then `2`; the reorder snippet drew `-Wreorder` (`'Widget::b_' will be initialized after 'Widget::a_'`) and was compiled only, never run (reading the uninitialised member would be undefined behaviour). All with `g++ -std=c++20 -Wall -Wextra -Wpedantic` (plus `-Wreorder` for that snippet), g++ 16.2.1, 2026-12-26.
- **Level:** Beginner → Intermediate. **Covers:** The single most important idea in C++, and the one worth stealing into every other language you write.
