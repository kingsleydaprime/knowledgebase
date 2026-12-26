---
id: a2205077-5e88-49b9-bb92-94c894b0c394
---

# Operator Overloading

**Operator overloading is giving symbols like `+`, `==` or `<<` a meaning for your own types.**

## Before you start
<!-- bite: 7836a3bd-f893-43b1-a63e-8d9d6dce338e -->

You need classes and `const` methods from [[languages/05-cpp/04-classes-and-raii|lessons 04]]–[[languages/05-cpp/03-references-and-const|03]], and the `operator=` story from [[languages/05-cpp/05-copy-move-and-the-rule-of-five|lesson 05]] — assignment is itself an operator, and it must be a member.

After this lesson you will be able to:

1. Write `op=` as a member and `op` as a non-member on top of it, symmetric in both operand orders.
2. Let the spaceship `<=>` and `==` generate your comparisons.
3. Overload `<<`, `[]`, `()` and conversion operators safely, with `const` overloads where they belong.
4. Name the operators that cannot be overloaded, and the meanings that must be preserved.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written. The file is `menu/vec.cpp`.

## What operator overloading is
<!-- bite: 960b856e-c64c-4a5a-b140-780062cea910 -->

Why can you add two strings with `+`? It is why you can add two strings with `+` in C++, or print a value with `<<`. An operator symbol in C++ is a function call in fancy dress: `a + b` calls a function named `operator+`. Giving that function your own body is overloading — and used with care, it makes code read naturally.

## Think of it like this
<!-- bite: ed0f48e6-d042-4940-ab76-55e799ef78eb -->

Think of `+` as a word everyone already knows, like "plus" in a market negotiation. For numbers it means add. For two strings it means join. For two vectors it means add component by component. The word stays, the meaning follows the things being joined — that is overloading.

**Where the analogy stops working.** A word cannot be redefined to mean "launch" without confusing everyone at the market. Operators have conventional meanings the reader brings for free; inventing a surprising one (`+` that subtracts, `<<` that stores) makes code lie in plain sight. The rules section below is mostly about not lying.

## Where we stopped
<!-- bite: ddb2f6a8-e898-47fc-a971-eb9c2f090b45 -->

[[languages/05-cpp/07-inheritance-and-virtual-dispatch|Lesson 07]] ended with types you can only reach through pointers and vtables. This lesson makes those types behave like built-ins: arithmetic, comparison and printing, written once for `Vec2` and reused everywhere. The scratch file is `menu/vec.cpp`; `menu/animals.cpp` stays as the dispatch demo.

## Terms used in this lesson
<!-- bite: e3062ad8-5e58-42b5-be6a-18dcf8995b85 -->

1. **Overload**: One name, several functions distinguished by their arguments. `operator+` for `Vec2` and `operator+` for `int` are two overloads of one name.
2. **Member operator**: An operator declared inside the class, like `operator+=`. Its left operand is `*this` — which is why member operators are asymmetric.
3. **Non-member operator**: A free function named `operator+` taking both operands as parameters. Both orders (`a + b`, `2.0 * a`) can work.
4. **Spaceship operator**: `<=>`, the three-way comparison from C++20. It returns an ordering — less, equal, or greater — from which `<`, `<=`, `>`, `>=` are generated.
5. **Functor**: An object that can be called like a function, because its class defines `operator()`. Lambdas are compiler-generated functors.
6. **Conversion operator**: A member like `explicit operator double()` that converts the object to another type when asked.

## Why it exists
<!-- bite: 247e754e-2fbe-409d-bee9-6e9be0da3f90 -->

The original motivation was numeric types. Without overloading:

```cpp
Matrix c = add(multiply(a, b), scale(d, 2.0));
Complex z = complex_add(complex_mul(x, y), w);
```

With it:

```cpp
Matrix c = a * b + d * 2.0;
Complex z = x * y + w;
```

For mathematical types the second is unarguably better. That's the case operator overloading is *for*: **types with an established, universally-understood notation.**

It's also what makes `std::string` concatenate with `+`, `std::vector` index with `[]`, iterators advance with `++`, and `std::cout` work with `<<`. The standard library is built on it.

## Member vs non-member
<!-- bite: e6d77377-82e5-433a-ae4d-6cdefac47136 -->

```cpp
class Vec2 {
    double x_, y_;
public:
    Vec2(double x, double y) : x_(x), y_(y) {}

    Vec2 &operator+=(const Vec2 &rhs) {        // MEMBER — modifies *this
        x_ += rhs.x_; y_ += rhs.y_;
        return *this;
    }

    double x() const { return x_; }
    double y() const { return y_; }
};

Vec2 operator+(Vec2 lhs, const Vec2 &rhs) {    // NON-MEMBER, lhs BY VALUE
    lhs += rhs;                                 // reuse the member
    return lhs;
}
```

Two conventions worth following:

**Implement `op=` as a member, then define `op` as a non-member in terms of it.** No duplicated logic, and the by-value `lhs` gives you a copy to modify and return — which the compiler often elides entirely.

**Binary arithmetic and comparison operators should be non-members.** A member operator requires the *left* operand to be your type, which breaks symmetry:

```cpp
class Money { Money operator*(double f) const; };   // member
m * 2.0;      // works
2.0 * m;      // DOESN'T — left operand is a double
```

As a free function taking both operands, both directions work.

Which must be members: `=`, `[]`, `()`, `->`, and conversion operators. Everything else can be free, and mostly should be.

## Worked example 1: Vec2, both ways round
<!-- bite: 5c9a925a-820c-415e-8bb8-c30d5dd1deed -->

Type this as `menu/vec.cpp` (the class above, plus the two scalar multiplies and the stream insertion), build it, and run it:

```cpp
#include <iostream>
class Vec2 {
    double x_, y_;
public:
    Vec2(double x, double y) : x_(x), y_(y) {}
    Vec2 &operator+=(const Vec2 &rhs) { x_ += rhs.x_; y_ += rhs.y_; return *this; }
    double x() const { return x_; }
    double y() const { return y_; }
};
Vec2 operator+(Vec2 lhs, const Vec2 &rhs) { lhs += rhs; return lhs; }
Vec2 operator*(const Vec2 &v, double f) { return Vec2(v.x() * f, v.y() * f); }
Vec2 operator*(double f, const Vec2 &v) { return v * f; }
std::ostream &operator<<(std::ostream &os, const Vec2 &v) {
    return os << '(' << v.x() << ", " << v.y() << ')';
}
int main() {
    Vec2 a(1, 2), b(3, 4);
    std::cout << (a + b) << "\n";
    std::cout << (a * 2.0) << " " << (2.0 * a) << "\n";
}
```

On the authoring machine (g++ 16.2.1) it printed exactly:

```text
(4, 6)
(2, 4) (2, 4)
```

Walk it: `a + b` calls the free `operator+`, which copies `a` into `lhs`, runs the member `+=` on the copy, and returns it — so `a` itself is untouched, and there is exactly one place where the adding logic lives. `a * 2.0` and `2.0 * a` print identically, because both are free functions; a member `operator*` could never have written the second line. And `(4, 6)` reached the screen through `operator<<`, a symbol doing a job no member could do, since its left operand is `std::ostream`.

![How a plus b is built: the non-member operator plus takes the left operand by value, delegates to the member operator+= on a copy, and returns it; the stream insertion operator is also a non-member so cout can be its left operand](images/cpp-operators.svg)

**Answer:** `(4, 6)`, then `(2, 4) (2, 4)` — one adding implementation, symmetric syntax, and printing included.

## Comparison — and the spaceship
<!-- bite: 36c4e106-3a13-4017-8fae-94e9a02c5d50 -->

Before C++20 you wrote six operators. Since C++20:

```cpp
class Version {
    int major_, minor_, patch_;
public:
    auto operator<=>(const Version &) const = default;   // generates < <= > >=
    bool operator==(const Version &) const = default;     // generates == and !=
};
```

`<=>` (three-way comparison, "spaceship") returns an ordering. Defaulted, it compares members lexicographically in declaration order — which is usually exactly right.

You still declare `==` separately, because equality is often cheaper than ordering (compare sizes first, then contents).

Custom:

```cpp
std::strong_ordering operator<=>(const Version &o) const {
    if (auto c = major_ <=> o.major_; c != 0) return c;
    if (auto c = minor_ <=> o.minor_; c != 0) return c;
    return patch_ <=> o.patch_;
}
```

The ordering types encode how strong the relation is:

- **`strong_ordering`** — equal values are interchangeable
- **`weak_ordering`** — equivalent but distinguishable (case-insensitive strings)
- **`partial_ordering`** — some pairs are unordered. **Floats are this**, because `NaN` compares unordered with everything

That last distinction is the same one [[languages/03-rust/09-traits|Rust encodes]] as `PartialOrd` vs `Ord`.

## Worked example 2: a version that compares itself
<!-- bite: dc3176b1-9cc3-48ef-a848-a845549720e6 -->

Type the `Version` class above into a scratch file with this `main`, build it, and run it:

```cpp
#include <compare>
#include <iostream>
class Version {
    int major_, minor_, patch_;
public:
    Version(int ma, int mi, int pa) : major_(ma), minor_(mi), patch_(pa) {}
    auto operator<=>(const Version &) const = default;
    bool operator==(const Version &) const = default;
};
int main() {
    Version a(1, 2, 0), b(1, 10, 0), c(1, 2, 0);
    std::cout << (a < b) << (a == c) << (a > b) << "\n";
}
```

On the authoring machine it printed `110`. Walk it: `a < b` is true ($1$): majors equal, then minor $2 < 10$ decides it — lexicographic, in declaration order, exactly as promised. `a == c` is true ($1$): every member equal. `a > b` is false ($0$): no hand-written comparison operators anywhere in the file, and none missed.

**Answer:** `110` — less-than, equal, not-greater — from two defaulted lines.

## Stream insertion
<!-- bite: d259cea1-ef14-4c07-bffd-26e0d9e17098 -->

```cpp
std::ostream &operator<<(std::ostream &os, const Vec2 &v) {
    return os << '(' << v.x() << ", " << v.y() << ')';
}
```

Must be a non-member — the left operand is `std::ostream`, not your type. Return the stream so calls chain.

If it needs private access, declare it a `friend`:

```cpp
class Vec2 {
    friend std::ostream &operator<<(std::ostream &, const Vec2 &);
};
```

This is the main legitimate use of `friend`.

## Subscript, call, and dereference
<!-- bite: 4fd0914f-3c16-4150-8310-5ac82ee034e5 -->

```cpp
class Grid {
    std::vector<double> data_;
    size_t cols_;
public:
    double &operator[](size_t i)             { return data_[i]; }
    const double &operator[](size_t i) const { return data_[i]; }   // const overload

    double &operator()(size_t r, size_t c)   { return data_[r * cols_ + c]; }
};
```

**Always provide both const and non-const `[]`.** Without the const version, you can't index a `const Grid&`, which breaks every `const T&` parameter downstream.

C++23 allows `operator[]` with multiple arguments; before that, `operator()` was the standard workaround for 2D indexing — which is why matrix libraries use `m(i, j)`. Verified while writing: `g[1] = 9.5` through the mutable overload, read back through a `const Grid&` parameter, and `g(1, 2)` reached the same storage through the call operator.

```cpp
class Callable {
public:
    int operator()(int x) const { return x * 2; }     // function call operator
};
Callable c;
c(5);                            // a "functor"
```

Lambdas are compiler-generated classes with an `operator()` — that's all they are:

```cpp
auto add = [](int a, int b) { return a + b; };     // a class with operator()(int,int)
int n = 10;
auto f = [n](int x) { return x + n; };              // capture by value
auto g = [&n](int x) { return x + n; };             // capture by reference
auto h = [=](int x) { return x + n; };              // capture all by value
auto i = [&](int x) { return x + n; };              // capture all by reference — beware lifetimes
auto j = [n = std::move(big)](int x) { };           // init capture / capture by move
auto k = [](auto x) { return x * 2; };              // generic lambda (C++14)
```

**Capturing by reference (`[&]`) in anything stored or deferred is a dangling-reference bug waiting to happen.** For a lambda that outlives the enclosing scope — a callback, a thread body — capture by value or by move.

```cpp
class SmartPtr {
public:
    T &operator*() const  { return *ptr_; }
    T *operator->() const { return ptr_; }        // "drill-down" — chains automatically
};
```

`operator->` is special: it repeatedly applies until it gets a raw pointer, which is what makes `smart->member` work.

## Conversion operators
<!-- bite: 5c6a529c-3b1f-4697-a0f6-a9971cebfd80 -->

```cpp
class Celsius {
    double t_;
public:
    explicit operator double() const { return t_; }
    explicit operator bool() const { return t_ > -273.15; }
};

double d = static_cast<double>(c);      // explicit required
if (c) { }                               // exception: explicit operator bool works
                                          // directly in conditions
```

Verified while writing: `static_cast<double>(c)` printed the stored temperature and `if (c)` took the branch, while the implicit `double d = c;` was refused with `cannot convert 'Celsius' to 'double' in initialization`.

**Mark conversion operators `explicit`.** Implicit conversions produce surprising overload resolution and accidental conversions — the same problem as non-`explicit` single-argument constructors from [[languages/05-cpp/04-classes-and-raii|Classes and RAII]].

The `explicit operator bool` idiom is how `std::optional`, `std::unique_ptr` and `std::ifstream` work in `if` conditions without being convertible to `int`.

## What you can't overload
<!-- bite: a3f83ae7-ef08-4ed3-93d7-dca7ed7826e2 -->

```text
.        ::        ?:        sizeof        typeid        .*
```

And you can't invent new operators or change precedence and associativity. `a + b * c` always groups as `a + (b * c)` regardless of what those types are — which is a design constraint worth remembering.

## The rules that stop it becoming a problem
<!-- bite: a5432810-6572-4a56-9b5e-c9b463842c07 -->

**1. Preserve the conventional meaning.** `+` adds, `<<` shifts or streams, `==` compares. Overloading `+` to mean "launch" is legal and indefensible.

The classic cautionary example is `operator+` on strings being O(n) — reasonable, and it makes accidental quadratic loops easy to write.

**2. Preserve expected relationships.**
- `a + b` shouldn't modify `a`
- `a += b` should be equivalent to `a = a + b`
- if `a == b` then `!(a != b)`
- `++x` returns a reference; `x++` returns a copy of the old value (and is therefore more expensive)

Verified while writing, with a tiny counter: postfix `c++` handed back $0$ (the old value) while `c` itself became $1$; prefix `++c` then returned a reference and `c` became $2$.

```cpp
Iterator &operator++()    { ++pos_; return *this; }              // pre: return ref
Iterator  operator++(int) { Iterator t = *this; ++pos_; return t; }  // post: dummy int param
```

**Prefer `++it` over `it++`** in loops — the postfix version constructs a copy you throw away.

**3. Don't overload `&&`, `||`, or `,`.** Overloading them **removes short-circuit evaluation** and the sequencing guarantee. `a && b` with overloaded `&&` evaluates both operands, always. This silently breaks the `if (p && p->x)` idiom.

**4. If it isn't obvious, use a named function.** `matrix.inverse()` beats `~matrix` every time.

## The other languages
<!-- bite: 9ede770a-df89-4031-b3f6-e10f8c9dd281 -->

| | |
|---|---|
| **C** | none — hence `complex_add(a, b)` |
| **Java** | none, except built-in `+` for `String` |
| **[[languages/02-go/index\|Go]]** | none, deliberately — part of "one obvious way" |
| **[[languages/03-rust/09-traits\|Rust]]** | via traits (`Add`, `Index`, `Deref`) — same power, must implement a named trait |
| **Python** | dunder methods — same idea, dynamically |

Go's omission is a considered position: operator overloading makes code shorter to write and harder to read, because `a + b` might do anything. Rust's compromise is instructive — you get it, but only by implementing a trait whose name says what you're doing.

## The C++ in this lesson
<!-- bite: dade563f-78e4-496a-afda-8572a409d4e3 -->

1. **Shape**: implement `op=` as a member, `op` as a non-member in terms of it (left operand by value). Binary arithmetic/comparison are non-members so both operand orders work. `=`, `[]`, `()`, `->` and conversions must be members.
2. **Comparison**: defaulted `<=>` (strong ordering unless your type says otherwise) plus defaulted `==` generate all six, lexicographically in declaration order.
3. **Streams and access**: `operator<<` is a non-member returning the stream (friend only for private access); `[]` comes in const and non-const pairs; `operator()` makes functors, lambdas included.
4. **Conversions**: `explicit` always — `static_cast` in, conditions for `operator bool`.
5. **Limits**: `.`, `::`, `?:`, `sizeof`, `typeid`, `.*` cannot be overloaded; precedence never changes; `&&`/`||`/`,` overloads kill short-circuiting.

## Common pitfalls and traps
<!-- bite: 02d15404-e7e6-44a9-ae4a-311ea0da2cd9 -->

1. **Member-only symmetry.** `m * 2.0` working while `2.0 * m` fails is the signature of a member binary operator. Free functions take both orders.
2. **`auto item` in a range-for, again.** It copies every element. `const auto&` to read (lesson 03's trap, wearing operator clothes).
3. **Missing const `[]`.** One `const&` consumer downstream and every call fails. Ship the pair.
4. **Surprising meanings.** Overloaded `+` that mutates, or `<<` that stores instead of streams, makes code lie. Conventional meaning or a named function.
5. **`std::move` on a range-for variable.** It moves from the container's own elements. Read with `const&`, move only from owned temporaries.
6. **Implicit conversions.** A non-`explicit` conversion operator joins every overload set in the program. Mark them `explicit` (Worked example: the refused assignment above).

## Check your understanding
<!-- bite: e74d59b2-1d4f-4ce5-b315-65fc75625c48 -->

Try each one before you open the answer.

1. <!-- q: exact id="d7b5009f" answer="(4, 6)" -->
   Worked example 1: `a` is $(1, 2)$ and `b` is $(3, 4)$. What does `std::cout << (a + b)` print?

   <details><summary>Answer</summary>

   `(4, 6)` — verified, through the stream operator.

   </details>

2. <!-- q: exact id="3d43570f" answer="110" -->
   Worked example 2 prints the three comparisons `(a < b)`, `(a == c)`, `(a > b)` for $a = c = 1.2.0$, $b = 1.10.0$. What are they, in order?

   <details><summary>Answer</summary>

   `110`: less-than true, equal true, greater-than false — all from two defaulted operators.

   </details>

3. <!-- q: mcq id="8a1100b3" -->
   `operator*` is a member of `Money`. Which call fails?

   - [ ] `m * 2.0`
   - [x] `2.0 * m` — the left operand is a `double`, not a `Money`
   - [ ] Both fail

   <details><summary>Answer</summary>

   The reversed one. A member operator's left operand is `*this`; a non-member taking `(double, const Money&)` fixes it.

   </details>

4. <!-- q: gap id="f489d627" answers="friend" -->
   A stream-insertion operator that needs private access is declared a ___ inside the class.

   <details><summary>Answer</summary>

   A `friend`. It stays a non-member (the left operand is the stream) but may touch privates — the main legitimate use of `friend`.

   </details>

5. <!-- q: open id="a6e2965c" -->
   In your own words: why does `std::move` inside a generic wrapper break forwarding, and what replaces it?

   <details><summary>Answer</summary>

   Model answer: in a deduced `T&&` parameter, `arg` may be an lvalue the caller still owns. `std::move(arg)` forces it to rvalue, so the target moves from the caller's object. `std::forward<T>(arg)` preserves the original value category — lvalue stays lvalue, rvalue moves.

   </details>

6. <!-- q: exact id="ea2cfc2d" answer="cannot convert" accept="error" -->
   `double d = c;` where `c` is the `explicit operator double` `Celsius` — what does g++ say?

   <details><summary>Answer</summary>

   `cannot convert 'Celsius' to 'double' in initialization` — verified. `static_cast<double>(c)` is the explicit way through.

   </details>

## Check your understanding: worked problems
<!-- bite: 64ad5c66-02aa-451a-a1fc-a1c956720848 -->

1. <!-- q: exact id="24cd4650" answer="(2, 4)" -->
   With `a = (1, 2)`: what do both `(a * 2.0)` and `(2.0 * a)` print?

   <details><summary>Answer</summary>

   `(2, 4)` — identical, because both multiplies are free functions; the reversed order is only available to non-members.

   </details>

2. <!-- q: exact id="08e3129e" answer="0" -->
   Postfix demo: `Counter c; Counter old = c++;` — what is `old.n`?

   <details><summary>Answer</summary>

   $0$: postfix returns a copy of the value before incrementing; `c.n` is the $1$.

   </details>

3. <!-- q: exact id="6f5ec089" answer="9.5" -->
   `g[1] = 9.5;` on a `Grid`, then `show(g)` takes `const Grid&` and prints `g[1]`. What prints?

   <details><summary>Answer</summary>

   $9.5$ — through the const `operator[]` overload; without it, this call would not compile.

   </details>

4. <!-- q: exact id="415d32d3" answer="move" accept="moves" -->
   Overloading `&&` removes short-circuit evaluation: with a custom `operator&&`, `a && b` always does this to both operands: ___ them.

   <details><summary>Answer</summary>

   Evaluates both — always. That is why `&&`, `||` and `,` are on the do-not-overload list.

   </details>

## Practice — independent task
<!-- bite: eabc5417-f955-4afb-9d46-d74fe31ad6d3 -->

In `menu/`, build each program yourself and predict before running:

1. `vec.cpp` from Worked example 1. Predict both output lines, then make `operator*` a member instead and watch `2.0 * a` refuse to compile. Read the error.
2. The `Version` program from Worked example 2. Change `b` to $1.2.1$ and predict the three digits before running.
3. The postfix counter: print old and new after `c++`, then after `++c`, and say which line copied.

**Done when** all three build and run, predictions matched — `(4, 6)`, `(2, 4) (2, 4)`, `110`-style digits for your new `b` — and you can name the member that broke symmetry.

## Tradeoffs, limits and extensions
<!-- bite: af2d2d14-fbc7-4f64-81cf-8efdd39bb5d5 -->

Operator overloading is notation borrowed from mathematics: where the notation is universal (arithmetic, comparison, indexing, streaming), it is the clearest code C++ has; where it is not, it is a riddle. The language keeps the dangerous symbols either unoverloadable or convention-bound for exactly that reason. Rust's trait route and Go's refusal are the same lesson from two sides — the power is real, and so is the readability bill.

## Before moving on
<!-- bite: e0ffbf90-07bf-41dc-838f-ae77ef891363 -->

You can give your types arithmetic, ordering, printing and indexing with correct symmetry and honest meanings. Generics are next: the same functions, for every type at once.

**Next:** [[languages/05-cpp/09-templates-and-concepts|09 — Templates and Concepts]]. Function and class templates, concepts, and `if constexpr`.

## Related
<!-- bite: afa592e2-6fc3-4e4d-9b7a-604c6bf69997 -->
- [[languages/05-cpp/10-the-stl-containers|The STL Containers]] — built on these operators
- [[languages/05-cpp/11-iterators-and-algorithms|Iterators and Algorithms]] — where `++` and `*` earn their keep
- [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]] — `operator=`
- [[languages/03-rust/09-traits|Rust: Traits]] — operators as named traits
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 92efebad-b53f-4977-b1be-b6bb9c2bccfc -->

- **Run:** `vec.cpp` printed `(4, 6)` and `(2, 4) (2, 4)`; `version.cpp` printed `110`; the grid demo wrote and read back `9.5` and `4.5`; `static_cast<double>` printed `21.5` with `valid`, while the implicit conversion was refused (`cannot convert 'Celsius' to 'double'`); the counter printed old $0$, new $1$, then $2$ after prefix increment. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic`, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** Making your types behave like built-in ones, which is the feature C++ was arguably built around — and the one most easily abused.
