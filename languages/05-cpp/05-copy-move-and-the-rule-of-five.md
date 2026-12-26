---
id: aea69c1e-11d1-449c-b948-dc62700644d1
---

# Copy, Move and the Rule of Five

**Copying an object makes a second, separate version of it, while moving an object hands its contents over to a new owner without making a copy.**

## Before you start
<!-- bite: 998814fe-bf08-4ed9-ae2e-5adfe0a36afb -->

You need the class-and-RAII habits from [[languages/05-cpp/04-classes-and-raii|lesson 04]] — constructors, destructors, initialiser lists — and references from [[languages/05-cpp/03-references-and-const|lesson 03]]. This lesson extends the scratch programs: `menu/buffer.cpp` is the worked example, built beside `rect.cpp` and `raii.cpp`.

After this lesson you will be able to:

1. Say why the compiler's generated copy double-frees a owning class, and fix it with deep copy operations.
2. Write move constructor and move assignment that steal the pointer and leave the source valid but empty.
3. Predict copy-versus-move from lvalue/rvalue and `std::move`, and name what `std::move` actually does.
4. Apply the rule of zero, and recognise when one declared member silently suppresses the moves.

Every claim below was compiled and run with `g++` 16.2.1 while this lesson was written — including the double free, which AddressSanitizer caught naming the destructor. Commands are quoted so you can repeat them.

## What copying and moving are
<!-- bite: 3f49d21c-364a-4503-a2e4-bdb476f155f8 -->

What happens when you assign one object to another? Think of photocopying a document compared with just passing the original to someone else. The photocopy is a second, separate version; the handover leaves you holding nothing. Copying and moving are those two acts for objects, and the rule of five tells you which special functions a class needs so both behave correctly.

## Think of it like this
<!-- bite: 7fb86b7b-ae96-4379-9c8f-4661660ecca9 -->

Think of a house key. **Copying** the key means going to a locksmith: a second key, cut fresh, works the same locks, and either key can be lost or returned without affecting the other. **Moving** is handing your only key to the next person and keeping an empty key ring: they open the door at once, you hold nothing, and you had better not need that house again tonight.

**Where the analogy stops working.** A handed-over key is gone for good. A moved-from C++ object still exists — it has a valid, destructible husk you may assign to again, just not read meaningfully. And a *shallow* copy, copying the key's shape without cutting a new key, is the disaster of the next section: two "owners", one key, both returning it to the hook.

## Where we stopped
<!-- bite: 71051bbb-45e4-41d4-ae9b-7e4f3181cccf -->

[[languages/05-cpp/04-classes-and-raii|Lesson 04]] ended with objects that clean themselves up (`FileHandle`) but never asked what happens when such an object is copied. This lesson asks exactly that, with a `Buffer` class that owns raw memory — ugly on purpose, because owning raw memory is where the rules earn their keep. The comfortable version, owning a `std::vector` instead, is the rule of zero at the end.

## Terms used in this lesson
<!-- bite: a50b8be8-e7dc-462d-8ab5-e872baeb5dc1 -->

1. **Shallow copy**: Copying the members as-is, so both objects share the same pointed-to resource. Fine for numbers, fatal for owners.
2. **Deep copy**: Copying so the new object gets its own resource with the same contents — a freshly cut key.
3. **Move**: Transferring ownership without copying the contents: the new object takes the old object's pointer (or file, or lock), and the old one is left empty.
4. **Lvalue**: A named, addressable object — something with a name you could take its address from, like `a` in `Buffer a(100);`.
5. **Rvalue**: A temporary about to expire, like the return value of `make_buffer()` — no name, dying at the end of the expression.
6. **Moved-from**: The state of an object after its contents were moved out. Valid to destroy and to assign to; its old contents are gone.
7. **Special member functions**: The six functions the compiler may generate for you — default constructor, destructor, copy constructor, copy assignment, move constructor, move assignment. Lesson 04 listed them; this lesson is about the last four.

## The problem
<!-- bite: c1bc68a8-593e-4a63-826e-75f9511849ed -->

```cpp
class Buffer {
    char *data_;
    size_t size_;
public:
    explicit Buffer(size_t n) : data_(new char[n]), size_(n) {}
    ~Buffer() { delete[] data_; }
};

Buffer a(100);
Buffer b = a;        // the compiler-generated copy constructor copies the POINTER
```

Now `a.data_` and `b.data_` are the same address, and both destructors run `delete[]` on it. **Double free.** This is the C bug from [[languages/04-c/08-memory-management|Memory Management]], arrived at by writing nothing at all.

Compiled plainly, this program can even exit silently — the second free sometimes goes unnoticed. Compiled with AddressSanitizer on the authoring machine, it named itself precisely:

```text
ERROR: AddressSanitizer: attempting double-free
    #1 Buffer::~Buffer()  .../shallow.cpp:8
```

The compiler's generated copy is a **shallow, member-by-member copy**. That is correct for an `int` and wrong for anything that owns a resource.

## Copy semantics
<!-- bite: 877cc8ad-3642-4c7e-8399-15d09f28ae94 -->

```cpp
Buffer(const Buffer &other)                       // copy constructor
    : data_(new char[other.size_]), size_(other.size_) {
    std::memcpy(data_, other.data_, size_);
}

Buffer& operator=(const Buffer &other) {          // copy assignment
    if (this == &other) return *this;             // self-assignment check
    char *tmp = new char[other.size_];            // allocate BEFORE freeing
    std::memcpy(tmp, other.data_, other.size_);
    delete[] data_;
    data_ = tmp;
    size_ = other.size_;
    return *this;
}
```

Two details that matter: **check for self-assignment**, and **allocate before you free** so a throwing `new` leaves the object intact. That second point is basic exception safety. → [[languages/05-cpp/12-exceptions-and-error-handling|Exceptions]]

The **copy-and-swap idiom** gets both properties for free:

```cpp
Buffer& operator=(Buffer other) {       // note: BY VALUE — the copy happens here
    swap(*this, other);
    return *this;
}                                        // `other` (holding the old data) dies here
```

Strong exception safety, self-assignment-safe, and it handles move assignment too. It costs one extra move in some cases. Worth knowing; not always worth using.

## Move semantics — the C++11 change
<!-- bite: f53497ba-ff5d-43f3-8ea3-475a75d72b20 -->

Copying is often wasteful. Returning a `std::vector` from a function, or pushing a `std::string` into a container, historically copied the whole buffer, then destroyed the original.

**A move transfers ownership** instead: steal the pointer, null the source, no allocation.

```cpp
Buffer(Buffer &&other) noexcept                   // move constructor
    : data_(other.data_), size_(other.size_) {
    other.data_ = nullptr;                        // leave the source VALID but empty
    other.size_ = 0;
}

Buffer& operator=(Buffer &&other) noexcept {      // move assignment
    if (this == &other) return *this;
    delete[] data_;
    data_ = other.data_;
    size_ = other.size_;
    other.data_ = nullptr;
    other.size_ = 0;
    return *this;
}
```

`Buffer&&` is an **rvalue reference** — it binds to temporaries and to things you've explicitly said you're done with.

> **The moved-from object must be left in a valid but unspecified state.** Its destructor will still run. Nulling the pointer is what makes `delete[] nullptr` a harmless no-op.

### `noexcept` on moves is not optional

`std::vector` will only use your move constructor when reallocating if it's `noexcept`. Otherwise it copies, because it can't provide its strong exception guarantee if a move might throw halfway through.

A move constructor that isn't marked `noexcept` silently costs you every performance benefit you wrote it for. Mark them.

## lvalues, rvalues, and `std::move`
<!-- bite: 93a814f5-22f6-461d-a369-a57b0e185707 -->

```cpp
int x = 5;
int &lref = x;          // lvalue reference — binds to named objects
int &&rref = 5;         // rvalue reference — binds to temporaries
```

Roughly: an **lvalue** has a name and an address you could take. An **rvalue** is a temporary about to expire.

```cpp
Buffer a(100);
Buffer b = a;                  // a is an lvalue → COPY
Buffer c = make_buffer();      // the return is an rvalue → move
Buffer d = std::move(a);       // explicitly say "treat a as expiring" → move
```

**`std::move` doesn't move anything.** It's a cast to `T&&` — it changes overload resolution so the move constructor is selected. The move happens in the constructor you wrote.

```cpp
Buffer a(100);
Buffer b = std::move(a);
a.size();                      // a is valid but EMPTY — don't rely on its contents
```

Using a moved-from object is legal but its value is unspecified. For standard types the guarantee is that it's valid to destroy and assign to; a moved-from `std::string` is usually empty but you shouldn't depend on it.

## The rule of zero / three / five
<!-- bite: 1a84ae94-6697-4414-9281-f10892389624 -->

**Rule of Three (pre-C++11):** if you need any of destructor, copy constructor, copy assignment, you almost certainly need all three — because needing one means you're managing a resource.

**Rule of Five (C++11):** add move constructor and move assignment.

**Rule of Zero — the one to actually follow:**

> **Design your classes so you need none of them.** Use RAII members that manage themselves, and let the compiler generate everything.

```cpp
class Buffer {
    std::vector<char> data_;          // manages itself
public:
    explicit Buffer(size_t n) : data_(n) {}
    // no destructor, no copy, no move — all correct, all generated
};
```

That class is correct, exception-safe, movable and copyable, and you wrote none of it. **The vast majority of classes should look like this.** Write the five only when you're implementing a resource wrapper — and even then, prefer `std::unique_ptr` with a custom deleter. → [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers]]

## The suppression rules, which bite silently
<!-- bite: d425402f-1d3b-4fdb-a266-92eca966391a -->

The generation rules are genuinely tricky, and getting caught by them is common:

- **Declaring a destructor, copy constructor, or copy assignment suppresses the implicit move operations.** Your class silently falls back to copying.
- **Declaring a move operation deletes the copy operations.**
- A user-declared constructor of any kind suppresses the default constructor.

```cpp
class Widget {
    std::vector<int> data_;
public:
    ~Widget() { log("destroyed"); }    // just a log line...
};
// ...and now Widget has NO move constructor. Every "move" copies the vector.
```

That's a real and invisible performance bug. If you declare any of the five, declare all of them (`= default` is fine):

```cpp
class Widget {
public:
    ~Widget() { log("destroyed"); }
    Widget(const Widget&) = default;
    Widget& operator=(const Widget&) = default;
    Widget(Widget&&) = default;
    Widget& operator=(Widget&&) = default;
};
```

## Worked example 1: the full Buffer, running
<!-- bite: e17b1842-a9ee-41fd-bd53-33e7b6ee92eb -->

Here is the whole lesson in one class — the problem's `Buffer` with deep copy and stealing move added. Type it as `menu/buffer.cpp`, build it, run it:

```cpp
#include <cstddef>
#include <cstring>
#include <iostream>
class Buffer {
    char *data_;
    size_t size_;
public:
    explicit Buffer(size_t n) : data_(new char[n]()), size_(n) {}
    Buffer(const Buffer &other) : data_(new char[other.size_]), size_(other.size_) {
        std::memcpy(data_, other.data_, size_);
        std::cout << "copy ctor\n";
    }
    Buffer(Buffer &&other) noexcept : data_(other.data_), size_(other.size_) {
        other.data_ = nullptr; other.size_ = 0;
        std::cout << "move ctor\n";
    }
    Buffer &operator=(const Buffer &other) {
        if (this == &other) return *this;
        char *tmp = new char[other.size_];
        std::memcpy(tmp, other.data_, other.size_);
        delete[] data_;
        data_ = tmp; size_ = other.size_;
        return *this;
    }
    Buffer &operator=(Buffer &&other) noexcept {
        if (this == &other) return *this;
        delete[] data_;
        data_ = other.data_; size_ = other.size_;
        other.data_ = nullptr; other.size_ = 0;
        return *this;
    }
    ~Buffer() { delete[] data_; }
    size_t size() const { return size_; }
    const char *data() const { return data_; }
};
Buffer make_buffer() { return Buffer(64); }
int main() {
    Buffer a(100);
    Buffer b = a;
    std::cout << (a.data() != b.data()) << "\n";
    Buffer c = std::move(a);
    std::cout << a.size() << " " << c.size() << "\n";
    Buffer d = make_buffer();
    std::cout << d.size() << "\n";
    b = b;
    std::cout << b.size() << "\n";
}
```

Run on the authoring machine (g++ 16.2.1), it printed exactly:

```text
copy ctor
1
move ctor
0 100
64
100
```

Walk it: `copy ctor` — `b = a` deep-copied $100$ bytes into a fresh allocation. Then `1`: the two `data()` pointers differ, so both destructors can run safely now. `move ctor` — `std::move(a)` stole the pointer; no allocation, no byte copy. Then `0 100`: the source `a` is empty, the destination `c` owns all $100$. `64` with no copy or move line before it: `make_buffer()`'s return was constructed directly in `d` (elision, below). Finally `100`: self-assignment `b = b` recognised the trap and kept the buffer.

![Copying a Buffer makes a second allocation and copies the bytes, so both objects own separate buffers; moving a Buffer transfers the same pointer to the new owner and nulls the source, leaving it valid but empty](images/cpp-copy-move.svg)

**Answer:** deep copy, stealing move, elided return, safe self-assignment — the five operations earning their keep, each visible in the output.

## Worked example 2: the move that silently copied
<!-- bite: a3c560dd-5241-4d18-b7dd-667951b105ab -->

The suppression rules, made visible. Two classes, each holding a `std::vector<int>` of three elements. `Silent` declares only a destructor (the harmless kind with a log line). `Fixed` declares all five, defaulted. `std::move` is applied to each, and the source's element count is printed:

```cpp
#include <iostream>
#include <utility>
#include <vector>
class Silent {
    std::vector<int> data_{1, 2, 3};
public:
    ~Silent() {}
    size_t size() const { return data_.size(); }
};
class Fixed {
    std::vector<int> data_{1, 2, 3};
public:
    Fixed() = default;
    ~Fixed() {}
    Fixed(const Fixed &) = default;
    Fixed &operator=(const Fixed &) = default;
    Fixed(Fixed &&) = default;
    Fixed &operator=(Fixed &&) = default;
    size_t size() const { return data_.size(); }
};
int main() {
    Silent s;
    Silent t = std::move(s);
    std::cout << "silent source size " << s.size() << "\n";
    Fixed f;
    Fixed g = std::move(f);
    std::cout << "fixed source size " << g.size() << " " << f.size() << "\n";
}
```

Run on the authoring machine, it printed `silent source size 3` and `fixed source size 3 0`. Walk it: declaring `~Silent()` suppressed the move constructor, so `std::move(s)` quietly used the copy constructor instead — the source still holds all $3$ elements, because a copy was made. `Fixed` declared its moves (defaulted), so `std::move(f)` really moved: source $0$, destination $3$. The `Fixed() = default;` line is also load-bearing: declaring any constructor suppresses the default one, so without it `Fixed f;` would not compile at all.

**Answer:** `std::move` requests a move; whether one exists is the class's generation rules. Declare a destructor alone and every "move" of that class copies — silently, correctly, and at full cost.

## Copy elision and RVO
<!-- bite: 932dbe69-dbee-400c-8d1f-4b5eb3b9c9a3 -->

```cpp
std::vector<int> make() {
    std::vector<int> v{1, 2, 3};
    return v;                        // NOT a copy, and not even a move
}
auto x = make();
```

**Return Value Optimisation** constructs the object directly in the caller's storage. Since C++17 this is *mandatory* for temporaries, not just permitted.

```cpp
return std::move(v);       // WORSE — this DEFEATS RVO by making it an rvalue expression
```

**Don't `std::move` a return value.** It's a pessimisation, and `-Wpessimizing-move` warns about it. Just `return v;`.

## Perfect forwarding, briefly
<!-- bite: 1391bd3b-d4c7-4b64-b3b7-2fafbdc0e065 -->

```cpp
template <typename T>
void wrapper(T &&arg) {                    // a FORWARDING reference, not an rvalue ref
    target(std::forward<T>(arg));          // preserves lvalue-ness / rvalue-ness
}
```

`T&&` in a **deduced template context** is a forwarding reference: it binds to both lvalues and rvalues, and `std::forward` passes the value category through unchanged. Using `std::move` here would wrongly move an lvalue the caller still owns.

This is what `std::make_unique` and `emplace_back` are built on. You need it when writing generic wrappers, and rarely otherwise.

```cpp
v.push_back(Widget(1, 2));      // constructs a temporary, then moves it
v.emplace_back(1, 2);           // constructs IN PLACE from the arguments
```

## Practical rules
<!-- bite: a84bf185-06d2-4ac5-93fc-4e0ecadf1209 -->

1. **Rule of Zero.** Use RAII members; write none of the five.
2. **If you write one, write all five** (or `= default` them).
3. **`noexcept` on move operations**, or containers won't use them.
4. **Leave moved-from objects valid.**
5. **Don't `std::move` a return value.**
6. **`const T&` for reading, `T&&` + `std::move` for sinking, `T` by value for small types.**
7. **`emplace_back` over `push_back(T(...))`.**

## The C++ in this lesson
<!-- bite: 9d9a146f-a59e-4b6e-9d31-baff2f52053c -->

1. **The problem**: a compiler-generated copy is shallow and memberwise — for an owning class, two owners of one resource and a double free.
2. **Copy correctly**: deep-copy in the copy constructor; copy assignment checks self-assignment and allocates before freeing (or uses copy-and-swap).
3. **Move correctly**: steal the pointer, null the source, mark both moves `noexcept` — or containers will copy instead of moving when they reallocate.
4. **Choose by value category**: named objects copy, temporaries move, `std::move` casts to `T&&` so the move constructor is picked. It moves nothing itself.
5. **The rules**: zero (RAII members, generate everything) by preference; three, then five, when you must write some — and declaring one suppresses others silently. Returns elide since C++17: never `std::move` a return value. Universal references with `std::forward` belong to template wrappers.

## Common pitfalls and traps
<!-- bite: 664f06d2-7f14-4c70-9f9b-41e2c42fa608 -->

1. **Trusting the generated copy.** Any class owning a raw pointer copies shallow by default. The double free arrives at scope exit, far from the line that caused it — sanitizers name it; plain runs may not.
2. **Declaring a destructor alone.** It suppresses the implicit moves, so every `std::move` of the class copies instead. Worked example 2 shows the source keeping its contents.
3. **Forgetting `noexcept` on moves.** `std::vector` then refuses your move constructor during reallocation and copies — the performance you wrote the move for, silently gone.
4. **`return std::move(v);`.** It defeats mandatory elision and can cost a move. Write `return v;` and let `-Wpessimizing-move` stay silent.
5. **Reading a moved-from object.** Legal, valid, and unspecified. Assign to it or destroy it; do not expect its old contents.
6. **Skipping the self-assignment check** in hand-written assignment. `b = b` freeing the buffer first is the classic self-inflicted wound — copy-and-swap or an identity check prevents it.

## Check your understanding
<!-- bite: 93fd94ae-19a5-45ff-85fa-f47bf7c8ff1d -->

Try each one before you open the answer.

1. <!-- q: mcq id="9d8176b0" -->
   `Buffer b = a;` with only the compiler-generated copy constructor — what goes wrong at scope exit?

   - [ ] Nothing — the copy is deep by default
   - [x] Both destructors `delete[]` the same allocation — double free
   - [ ] The compiler refuses to generate a copy constructor

   <details><summary>Answer</summary>

   Double free. The generated copy is shallow and memberwise: both objects own the same pointer, and both destructors free it.

   </details>

2. <!-- q: exact id="580632a8" answer="0" -->
   After `Buffer c = std::move(a);` in Worked example 1, what is `a.size()`?

   <details><summary>Answer</summary>

   $0$: the move constructor nulled the source pointer and zeroed its size, leaving it valid but empty.

   </details>

3. <!-- q: gap id="795aaf4f" answers="cast" -->
   `std::move(x)` does not move anything itself; it is a ___ to `T&&` that changes which constructor overload resolution picks.

   <details><summary>Answer</summary>

   A cast. The moving happens inside your move constructor; `std::move` only changes the type the expression appears to have.

   </details>

4. <!-- q: mcq id="da23aee7" -->
   A class declares only a destructor (plus a `std::vector` member). What does `std::move(obj)` do?

   - [x] Copies — the declared destructor suppressed the move constructor
   - [ ] Moves — `std::move` forces a move regardless
   - [ ] Fails to compile

   <details><summary>Answer</summary>

   It copies. Declaring the destructor suppresses implicit move operations, so overload resolution falls back to the copy constructor — Worked example 2's source keeping its $3$ elements.

   </details>

5. <!-- q: open id="bf293047" -->
   In your own words: what is the rule of zero, and why does it beat writing all five by hand?

   <details><summary>Answer</summary>

   Model answer: design the class so no special member is needed — hold resources in RAII members like `std::vector` or `std::unique_ptr` that manage themselves, and let the compiler generate correct copy and move operations. Hand-written fives are where double-frees, suppression surprises and exception-unsafety live; the members already solved those problems once, correctly.

   </details>

6. <!-- q: exact id="47fc2028" answer="0" -->
   In the elision check (`Tracked x = make();` returning a local by value), how many copies and moves does the counter pair print?

   <details><summary>Answer</summary>

   `0 0` — since C++17 the return value is constructed directly in the caller's storage. Neither a copy nor a move happens.

   </details>

## Check your understanding: worked problems
<!-- bite: 0976e79d-ade1-4890-9884-d651d37f6953 -->

1. <!-- q: exact id="687c6cb6" answer="64" -->
   `Buffer d = make_buffer();` where `make_buffer` returns `Buffer(64)` — what is `d.size()`, and did any copy or move constructor print?

   <details><summary>Answer</summary>

   $64$, and neither printed: the temporary was constructed directly in `d` (mandatory elision), as Worked example 1's silent third section shows.

   </details>

2. <!-- q: exact id="db8f316e" answer="3" -->
   In Worked example 2, after `Silent t = std::move(s);`, what is `s.size()`?

   <details><summary>Answer</summary>

   $3$: the move was suppressed, so a copy was made and the source kept all three elements.

   </details>

3. <!-- q: exact id="144d7b20" answer="lvalue" accept="lvalue reference" -->
   `wrapper(x)` forwards `x`, a named `int`, through `T&&`/`std::forward<T>` to `target`. Which overload of `target` runs?

   <details><summary>Answer</summary>

   The `target(int&)` lvalue overload: forwarding preserves the value category, so a named variable arrives as an lvalue. (Verified: it printed `lvalue`, then `rvalue` for the literal.)

   </details>

4. <!-- q: exact id="f4f3bcc9" answer="noexcept" -->
   A move constructor without this keyword is ignored by `std::vector` during reallocation, which copies instead. The keyword is ___.

   <details><summary>Answer</summary>

   `noexcept`. Only a non-throwing move lets the vector keep its strong exception guarantee while it grows.

   </details>

## Practice — independent task
<!-- bite: e6de14a1-733a-4915-aaed-95843331b33d -->

In `menu/`, build each program yourself and predict before running:

1. `buffer.cpp` from Worked example 1. Predict every line (`copy ctor`, `1`, `move ctor`, `0 100`, `64`, `100`) before running; then delete the move constructor and re-run — which lines change, and why?
2. The suppression program from Worked example 2. Add the five defaulted declarations to `Silent` one at a time and re-run after each: at which declaration does the source size flip from $3$ to $0$?
3. The shallow-copy `Buffer` from The problem section. Build it plain (it may exit silently), then with `-fsanitize=address`, and read the double-free trace: which two lines does it name?

**Done when** all three build and run, predictions matched, and you can point at the suppression flip and at the sanitizer's two destructor frames.

## Tradeoffs, limits and extensions
<!-- bite: 8a1f69b7-a666-4d80-975e-8d1cad717740 -->

Move semantics are the largest performance change in C++'s history and the easiest to misuse silently: suppression makes moves vanish, missing `noexcept` makes reallocation copy, and `std::move` at a return site defeats elision. The rule of zero is the defence — most classes should own nothing raw, hold RAII members, and write none of the five. Hand-written fives remain necessary exactly where a resource wrapper is the product, and there the full set, tested under sanitizers, is the price.

### The Rust comparison

Move semantics in C++ are **opt-in and non-destructive** — you say `std::move`, and the source remains a valid object you can still (unwisely) use. In [[languages/03-rust/03-ownership|Rust]] moves are the **default and destructive** — the source is statically unusable, enforced by the compiler. C++ gave you the performance benefit; Rust made it impossible to use the husk afterwards.

## Before moving on
<!-- bite: cd5077c0-572b-4ade-92a1-d9476619aa3f -->

You can deep-copy, steal-and-null, predict copy-versus-move from value category, and spot the suppression that turns moves into copies. Ownership itself gets its standard-library form next.

**Next:** [[languages/05-cpp/06-smart-pointers-and-ownership|06 — Smart Pointers and Ownership]]. `unique_ptr`, `shared_ptr`, and RAII for memory off the shelf.

## Related
<!-- bite: 9170ff0d-356e-4c61-8afb-84505ab0affd -->
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] — the destructors involved
- [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers and Ownership]] — the Rule of Zero, in practice
- [[languages/05-cpp/12-exceptions-and-error-handling|Exceptions]] — why copy assignment allocates first
- [[languages/03-rust/03-ownership|Rust: Ownership]] — moves by default
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 0bfc88e6-33da-4810-953d-f0cf5edb5cdc -->

- **Run:** the shallow `Buffer` exited silently plain (-O2) but AddressSanitizer named the double free in `~Buffer`; `buffer.cpp` printed `copy ctor`, `1`, `move ctor`, `0 100`, `64`, `100` exactly as walked; the suppression program printed `silent source size 3` / `fixed source size 3 0`; the elision counter printed `0 0`; the forwarding demo printed `lvalue`, `rvalue`, `rvalue`. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic`, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** What happens when your class owns a resource, why C++11's move semantics were the biggest change in the language's history, and the rule that keeps you out of trouble.
