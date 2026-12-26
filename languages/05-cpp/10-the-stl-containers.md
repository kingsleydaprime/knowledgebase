---
id: ae5adfa2-ebb6-4c5b-8d88-50d5d8b52702
---

# The STL Containers

**The STL containers are the ready-made types C++ gives you for holding groups of values, like lists, dictionaries and queues.**

## Before you start
<!-- bite: 86ab7612-51cc-4c53-b03e-0c51fe6fd42d -->

You need `std::vector` basics from [[languages/05-cpp/02-what-cpp-added|lessons 02]]–[[languages/05-cpp/03-references-and-const|03]] (the brace trap there returns below), and the container shapes from [[dsa/02-data-structures/03-hash-maps|DSA hash maps]] and [[dsa/02-data-structures/07-heaps|heaps]] — this lesson names their C++ spellings and their costs.

After this lesson you will be able to:

1. Choose a container from the need table and defend the choice in one sentence.
2. Predict `vector` growth, and stop the reallocations with `reserve`.
3. Use `map`/`unordered_map` without the silent-insert trap of `operator[]`.
4. State the invalidation rules and use the erase loop that cannot dangle.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written. Where behaviour is the library's choice rather than the standard's (growth factors, hash order), the lesson says so.

## What the STL containers are
<!-- bite: 01b297e3-d20e-4a21-9a0d-4b8d81ca72ae -->

Where do you keep a group of values in C++? Almost every C++ program uses at least one container, most often `std::vector`. Picking the right container, and knowing how each behaves, makes your code faster and safer — and picking the fashionable one (`list` for middle insertion, `map` everywhere) is how good programs become slow ones.

## Think of it like this
<!-- bite: c61e50d8-6a72-4931-9281-03a9c6926482 -->

Think of storage furniture. A `vector` is a row of hooks on one wall: everything in order, reachable at a glance, but a longer row means moving to a bigger wall. A `map` is a filing cabinet with labelled drawers in alphabetical order — find any name by jumping the alphabet. An `unordered_map` is a pigeonhole shelf: throw the letter in by its hash, grab the right pigeonhole directly, but the holes are in no order anyone chose. A `deque` is the same shelf with ends left open, so books slide in and out at either end.

**Where the analogy stops working.** Furniture is passive. Containers here enforce rules with teeth: overflow the hook row and every hook is re-hung elsewhere (your saved references point at empty wall — invalidation, below), and reaching for a missing folder in the cabinet quietly creates an empty folder with that label (`map::operator[]`).

## Where we stopped
<!-- bite: c8184874-d970-41f4-9a90-8e74bc659187 -->

[[languages/05-cpp/09-templates-and-concepts|Lesson 09]] ended with templates stamped per type. The containers in this lesson are exactly those stamps, from the standard library: `vector` was already weighing in at $24$ bytes in [[languages/05-cpp/02-what-cpp-added|lesson 02]]. The scratch files are `menu/vec.cpp`, `menu/maps.cpp`, `menu/heap.cpp`, `menu/inval.cpp` and `menu/strings.cpp` — one per section.

## Terms used in this lesson
<!-- bite: db58e62a-d8e6-4c2e-84de-79b3abc8d812 -->

1. **Container**: A type that holds a group of values and knows how to store, find and traverse them — `vector`, `map`, `set`, `deque` and their kin.
2. **Sequence container**: A container ordered by position, like `vector`, `deque`, `list`: the $i$-th element is a place, not a key.
3. **Associative container**: A container ordered by key, like `map` (key → value) and `set` (keys only). Lookup is by key, not position.
4. **Capacity**: How much storage a `vector` has allocated, as opposed to **size**, how many elements it currently holds. Growth happens when size would exceed capacity.
5. **Reallocation**: A `vector` outgrowing its buffer: allocate bigger, move everything, free the old. Every reference and iterator into the old buffer dangles from that moment.
6. **Invalidation**: A reference/iterator/pointer to a container element becoming dangling because the container changed underneath it — the rules are tabulated below.
7. **Adaptor**: A container with a restricted interface — `stack` (LIFO), `queue` (FIFO), `priority_queue` (largest first) — built on top of a sequence container.

## `std::vector` — the default
<!-- bite: b9fabd89-b3ca-4f2f-99ce-fec4e2194cb8 -->

```cpp
#include <vector>

std::vector<int> v;
std::vector<int> v(10);              // 10 elements, value-initialised to 0
std::vector<int> v(10, 5);           // 10 elements, all 5
std::vector<int> v{1, 2, 3};         // three elements — NOTE the brace trap below

v.push_back(4);
v.emplace_back(4);                   // constructs in place — prefer for non-trivial types
v.pop_back();
v[0];                                 // NO bounds check
v.at(0);                              // throws std::out_of_range
v.front(); v.back();
v.size(); v.empty(); v.capacity();
v.reserve(1000);                      // preallocate — the biggest easy win
v.shrink_to_fit();
v.clear();                            // size 0, capacity unchanged
v.insert(v.begin() + 2, 99);          // O(n)
v.erase(v.begin());                   // O(n)
v.data();                             // raw pointer, for C APIs
```

> **Use `std::vector` unless you have a specific reason not to.** Contiguous memory means it beats `std::list` and `std::deque` for almost every real workload — even for middle insertion at small sizes — because cache locality dominates asymptotic complexity until *n* is large.

Growth is amortised O(1): when capacity is exceeded, it allocates a larger buffer (typically 1.5× or 2× — the library's choice, measured in Worked example 1) and moves everything. `reserve()` when you know the size:

```cpp
std::vector<int> v;
v.reserve(n);                         // one allocation instead of log(n)
for (int i = 0; i < n; ++i) v.push_back(i);
```

**The brace trap**, from [[languages/05-cpp/04-classes-and-raii|Classes and RAII]]:

```cpp
std::vector<int> a(5, 0);            // 5 elements of 0
std::vector<int> b{5, 0};            // TWO elements: 5 and 0
```

**`std::vector<bool>` is not a vector.** It's a bit-packed specialisation whose `operator[]` returns a proxy, so `auto& b = v[0]` and `&v[0]` don't work. Use `std::vector<char>`, `std::deque<bool>`, or `std::bitset<N>`.

## Worked example 1: growth, measured
<!-- bite: ac22ad81-e0bb-4773-96c8-6b7cd271e17c -->

Type this as `menu/vec.cpp`, build it, and run it:

```cpp
#include <iostream>
#include <stdexcept>
#include <vector>
int main() {
    std::vector<int> v;
    for (int i = 1; i <= 9; ++i) { v.push_back(i); std::cout << v.capacity() << " "; }
    std::cout << "\n";
    std::vector<int> w;
    w.reserve(1000);
    std::cout << w.capacity() << " " << w.size() << "\n";
    try { (void)w.at(0); } catch (const std::out_of_range &e) { std::cout << "threw: " << e.what() << "\n"; }
    std::vector<int> a(5, 0);
    std::vector<int> b{5, 0};
    std::cout << a.size() << " " << b.size() << "\n";
}
```

On the authoring machine (g++ 16.2.1, libstdc++) it printed exactly:

```text
1 2 4 4 8 8 8 8 16 
1000 0
threw: vector::_M_range_check: __n (which is 0) >= this->size() (which is 0)
5 2
```

Walk it: the capacity line — $1, 2, 4, 4, 8, 8, 8, 8, 16$ — doubles at each wall (libstdc++'s factor is $2$; other libraries choose $1.5$; the standard promises only "at least size, more than before"). Four reallocations and seven moves-till-now, all avoided by the next line. `1000 0` — `reserve(1000)` bought the whole buffer up front: capacity $1000$, size still $0$. The `at()` line threw `std::out_of_range` on the empty vector where `w[0]` would have been undefined behaviour — the checked spelling costs a comparison. `5 2` — the brace trap one more time, sizes $5$ and $2$.

![Four container shapes: a vector as one contiguous row that reallocates whole when it grows, a deque as chunks joined at the ends, a map as a sorted tree, and an unordered_map as hash buckets](images/cpp-containers.svg)

**Answer:** growth by doubling (here), one allocation after `reserve`, a thrown exception from `at`, and the trap sizes $5$ and $2$ — all printed, none assumed.

## The sequence containers
<!-- bite: f838fbfb-7e0c-4298-b628-289f1b0440cf -->

```cpp
std::array<int, 5> a{1,2,3,4,5};     // fixed size, ON THE STACK, no allocation
std::deque<int> d;                    // fast push/pop at BOTH ends; not contiguous
std::list<int> l;                     // doubly linked; O(1) splice; terrible locality
std::forward_list<int> fl;            // singly linked; minimal overhead
```

**`std::array` over a C array**, always — it knows its size, doesn't decay ([[languages/04-c/07-arrays-strings-and-decay|unlike C arrays]]), and works with algorithms.

**`std::list` is almost never the answer.** Its selling point is O(1) insertion given an iterator, but every node is a separate allocation and traversal is a pointer chase. Benchmarks consistently show `vector` winning even for workloads that theoretically favour a list. Use it when you need iterators that stay valid across insertion, or `splice`.

## Associative containers
<!-- bite: ad8b4d3b-47b4-4b11-889e-3c1add3affe9 -->

```cpp
#include <map>
#include <unordered_map>

std::map<std::string, int> m;                 // red-black tree — SORTED, O(log n)
std::unordered_map<std::string, int> um;      // hash table — O(1) average

m["key"] = 1;                                  // INSERTS a default if absent
m.at("key");                                   // throws if absent
m.insert({"key", 1});                          // no-op if the key exists
m.insert_or_assign("key", 1);                  // C++17
m.try_emplace("key", 1);                        // C++17 — constructs only if inserting
m.contains("key");                              // C++20 — clearer than .count()
m.find("key");                                  // iterator, or end()
m.erase("key");

for (const auto &[key, value] : m) { }         // structured bindings — C++17
```

**`operator[]` inserts.** On a `const map` it doesn't compile, and on a non-const one, `if (m["missing"] == 0)` silently creates the entry. Use `find`, `contains`, or `at` to look up without inserting.

**`map` vs `unordered_map`:**

| | `map` | `unordered_map` |
|---|---|---|
| Structure | red-black tree | hash table |
| Lookup | O(log n) | O(1) average, O(n) worst |
| Ordered iteration | **yes** | no |
| Range queries | yes (`lower_bound`) | no |
| Requires | `operator<` | `std::hash` + `operator==` |
| Cache behaviour | poor (pointer chasing) | better |

**Default to `unordered_map`** unless you need sorted iteration or range queries. Note the constant factors are large enough that for small *n* (< ~30) a sorted `vector` of pairs beats both.

Also: `std::set`, `std::unordered_set`, `std::multimap`, `std::multiset`.

Custom types as keys:

```cpp
struct Point { int x, y; bool operator==(const Point&) const = default; };

template <>
struct std::hash<Point> {
    size_t operator()(const Point &p) const noexcept {
        return std::hash<int>{}(p.x) ^ (std::hash<int>{}(p.y) << 1);
    }
};
```

(That XOR-shift combine is the common example and it's mediocre; use `boost::hash_combine`'s formula for anything real.)

## Worked example 2: inserting by accident, ordering on purpose
<!-- bite: f0db250d-d9a4-4b33-b10c-26fe48096039 -->

Type this as `menu/maps.cpp` and `menu/heap.cpp` (two small programs), build both, and run them:

```cpp
// maps.cpp
#include <iostream>
#include <map>
#include <string>
#include <unordered_map>
int main() {
    std::map<std::string, int> m;
    std::cout << m["missing"] << " " << m.size() << "\n";
    m["ada"] = 3;
    for (const auto &[k, val] : m) std::cout << k << "=" << val << " ";
    std::cout << "\n";
    std::unordered_map<std::string, int> um;
    um["x"] = 1;
    std::cout << um.contains("x") << um.contains("y") << "\n";
}
```

```cpp
// heap.cpp
#include <functional>
#include <iostream>
#include <queue>
#include <vector>
int main() {
    std::priority_queue<int> pq;
    pq.push(5); pq.push(1); pq.push(9);
    while (!pq.empty()) { std::cout << pq.top() << " "; pq.pop(); }
    std::cout << "\n";
    std::priority_queue<int, std::vector<int>, std::greater<int>> mh;
    mh.push(5); mh.push(1); mh.push(9);
    while (!mh.empty()) { std::cout << mh.top() << " "; mh.pop(); }
    std::cout << "\n";
}
```

On the authoring machine the maps program printed `0 1`, then `ada=3 missing=0 `, then `10`; the heap program printed `9 5 1 ` and `1 5 9 `. Walk them: `m["missing"]` printed $0$ — the default-inserted int — and the size became $1$ before `ada` was ever mentioned: the lookup **created** the entry it reported. Iteration then came out alphabetical (`ada` before `missing`), because a `map` is a sorted tree. The heap lines are the `greater<int>` incantation doing exactly the one job it exists for: same three pushes, opposite order.

**Answer:** `0 1` (inserted by looking), sorted pairs, `10` for contains-yes/no; heap pops `9 5 1` by default and `1 5 9` as a min-heap.

## Container adaptors
<!-- bite: cee26dda-21d5-4cc5-aaff-ef76359ebb35 -->

```cpp
std::stack<int> s;                    // LIFO — wraps deque by default
std::queue<int> q;                    // FIFO
std::priority_queue<int> pq;          // MAX-heap by default

std::priority_queue<int, std::vector<int>, std::greater<int>> min_heap;   // MIN-heap
```

The `std::greater` incantation for a min-heap is worth memorising — it's needed constantly in [[dsa/02-data-structures/07-heaps|heap]] problems.

## Iterator and reference invalidation
<!-- bite: d863b45e-068f-490e-9bda-c42ba12d706a -->

The rules that turn a container into a dangling pointer. **This is the C++ equivalent of a use-after-free, and it compiles silently.**

| Container | Operation | Invalidates |
|---|---|---|
| `vector` | `push_back`, `insert`, `reserve` **causing reallocation** | **everything** |
| `vector` | `erase` | everything at/after the erase point |
| `deque` | insert/erase at ends | iterators yes, references **no** |
| `deque` | insert/erase in the middle | everything |
| `list` | insert | nothing |
| `list` | erase | only the erased element |
| `map`/`set` | insert | nothing |
| `map`/`set` | erase | only the erased element |
| `unordered_*` | insert **causing rehash** | iterators yes, references **no** |

```cpp
std::vector<int> v{1, 2, 3};
int &r = v[0];
v.push_back(4);                       // may reallocate
r = 10;                                // DANGLING — use-after-free
```

```cpp
for (auto it = v.begin(); it != v.end(); ++it) {
    if (*it == 2) v.erase(it);        // UB — it is now invalid
}
```

The correct erase loop:

```cpp
for (auto it = v.begin(); it != v.end(); ) {
    if (*it == 2) it = v.erase(it);   // erase RETURNS the next valid iterator
    else ++it;
}

std::erase(v, 2);                      // C++20 — just do this
std::erase_if(v, [](int x){ return x > 5; });
```

Pre-C++20, that last one was the erase-remove idiom, which you'll see everywhere:

```cpp
v.erase(std::remove(v.begin(), v.end(), 2), v.end());
```

`std::remove` doesn't remove — it shuffles unwanted elements to the end and returns the new logical end. `erase` then trims. It's unintuitive and it's why `std::erase` was added.

**Node-based containers are stable.** References into a `map` or `list` survive other insertions, which is genuinely useful when you need long-lived handles.

Verified while writing, without committing any undefined behaviour: saving `&v[0]`, then one `push_back` that forced reallocation, made the saved address differ from the new `&v[0]` — the old buffer was freed under the saved pointer. And `std::erase(w, 2)` on $\{1,2,3,2,4\}$ left `1 3 4 `, as its one-liner promises.

## Strings
<!-- bite: 75dc0025-2763-4266-9184-c671aa305357 -->

```cpp
#include <string>

std::string s = "hello";
s += " world";
s.substr(0, 5);
s.find("world");                       // std::string::npos if absent
s.c_str();                             // NUL-terminated, for C APIs
std::stoi("42"); std::to_string(42);

std::string_view sv = s;               // C++17 — non-owning view, no allocation
```

**`std::string_view` for read-only parameters:**

```cpp
void process(std::string_view s);      // accepts string, const char*, literal — no copy
```

But **it doesn't own**, so the same lifetime rules as a reference apply:

```cpp
std::string_view sv = get_string();    // DANGLING if that returns by value
std::string_view sv = "literal";       // fine — literals are static
```

Also: a `string_view` is not guaranteed NUL-terminated, so you can't pass `.data()` to a C API expecting a C string. Verified while writing: `find("world")` returned index $6$ in `"hello world"`, `find("mars")` compared equal to `std::string::npos`, and a `string_view` parameter took both a `std::string` and a literal with lengths $11$ and $7$ — no copy either time.

## Choosing
<!-- bite: 7c696eea-44fe-4954-8302-06300f0f4f92 -->

| Need | Use |
|---|---|
| Almost anything | `std::vector` |
| Fixed size, known at compile time | `std::array` |
| Push/pop at both ends | `std::deque` |
| Key → value, fast | `std::unordered_map` |
| Key → value, sorted or range queries | `std::map` |
| Membership test | `unordered_set` |
| Stable references across insertion | `list`, `map`, `deque` |
| Top-N / priority | `priority_queue` |
| Read-only string parameter | `std::string_view` |
| Read-only array parameter | `std::span` (C++20) |

## The C++ in this lesson
<!-- bite: 5b0aaeff-6c18-43f9-82bd-beeef7f2ea5d -->

1. **Default to `vector`**: contiguous, cache-friendly, amortised O(1) growth; `reserve()` when the size is known; index unchecked with `[]`, checked with `at()`. `vector<bool>` is the bit-packed exception — avoid it.
2. **Sequence flavours**: `array` for compile-time size on the stack, `deque` for both-ends work, `list`/`forward_list` only when iterator stability or splicing truly matters.
3. **Associative**: `map` is a sorted tree (O(log n), ordered, range queries); `unordered_map` is a hash table (O(1) average, no order). `operator[]` inserts a default — look up with `find`/`contains`/`at` when absence is possible. Custom keys need a `hash` specialisation.
4. **Invalidation**: reallocation kills every `vector` reference and iterator; erase kills from the erase point; node containers (`list`, `map`) keep everything else stable. Erase in loops with `it = v.erase(it)` — or just `std::erase`.
5. **Strings and views**: `std::string` owns; `std::string_view` views (read-only parameters, no copy, no NUL guarantee, dangles with its owner).

## Common pitfalls and traps
<!-- bite: 28156f50-5ec8-4632-a8b3-ac3291857dc0 -->

1. **`m["missing"]` for a lookup.** It inserts a default entry and grows the map (Worked example 2: size $1$ before any real key). Use `find`/`contains`/`at`.
2. **`v[0]` on an empty vector.** Unchecked means unchecked — `at()` throws instead, and the throw is the cheap option.
3. **Holding references across growth.** `int &r = v[0]; v.push_back(...)` dangles the moment the buffer moves (verified by address). Re-fetch after any insertion that may reallocate.
4. **Erasing in a `++it` loop.** The iterator you increment is the one you just invalidated. `it = v.erase(it)` or `std::erase`.
5. **`vector<bool>` surprises.** Proxy elements: no `bool&`, no `&v[0]`. `vector<char>` or `deque<bool>` instead.
6. **`list` by habit.** Pointer-chasing traversal loses to `vector` far past the point asymptotics promise — measured, repeatedly, by everyone who benchmarks it. Reach for `vector` first.

## Check your understanding
<!-- bite: 2263db8d-1892-4ece-9a8c-356065f70c03 -->

Try each one before you open the answer.

1. <!-- q: exact id="1f0fe29e" answer="16" -->
   Nine `push_back`s on an empty libstdc++ `vector`: what is the final capacity, and how many reallocations happened?

   <details><summary>Answer</summary>

   Capacity $16$ (the measured sequence was $1, 2, 4, 4, 8, 8, 8, 8, 16$), with reallocations at pushes $1, 2, 3, 5, 9$ — the growth factor is the library's choice, not the standard's.

   </details>

2. <!-- q: exact id="5f9968e9" answer="1000" -->
   `w.reserve(1000)` on an empty vector, then print `capacity` and `size` — what prints?

   <details><summary>Answer</summary>

   `1000 0`: reserve buys storage only; size stays $0$ until elements arrive.

   </details>

3. <!-- q: mcq id="605d3732" -->
   `m["missing"]` on a non-const `std::map` — what happens?

   - [ ] It throws `std::out_of_range`
   - [x] It inserts a default-constructed value and returns it
   - [ ] It returns an error iterator

   <details><summary>Answer</summary>

   It inserts (verified: the lookup printed $0$ and the size became $1$). Use `at()` to throw, or `contains`/`find` to look cleanly.

   </details>

4. <!-- q: gap id="c1ccf51e" answers="greater" -->
   A min-heap `priority_queue` takes `std::___<int>` as its third template argument.

   <details><summary>Answer</summary>

   `std::greater<int>` — verified: the same three pushes popped `1 5 9` instead of `9 5 1`.

   </details>

5. <!-- q: open id="553d2cb3" -->
   In your own words: why does `it = v.erase(it)` fix the erase-in-a-loop bug that `v.erase(it); ++it` has?

   <details><summary>Answer</summary>

   Model answer: `erase` invalidates the iterator it was handed, so incrementing it is undefined behaviour. But `erase` returns an iterator to the element that followed the erased one — still valid — so assigning it back makes the loop's next step safe. `std::erase(v, x)` hides the whole idiom.

   </details>

6. <!-- q: exact id="4be9a954" answer="6" -->
   `std::string s = "hello world"; s.find("world")` returns what index?

   <details><summary>Answer</summary>

   $6$ — verified; a miss would compare equal to `std::string::npos` instead.

   </details>

## Check your understanding: worked problems
<!-- bite: e382146d-340e-4870-9736-fed7c21ebffd -->

1. <!-- q: exact id="0a8f96df" answer="2" -->
   `std::vector<int> b{5, 0};` — what is `b.size()`?

   <details><summary>Answer</summary>

   $2$: braces prefer the initializer-list constructor, so the elements are $5$ and $0$ — lesson 04's trap, still biting.

   </details>

2. <!-- q: exact id="050e0f3e" answer="true" accept="1" -->
   A saved `&v[0]` either still equals the new `&v[0]` after a reallocating `push_back`, or it does not. The comparison prints…

   <details><summary>Answer</summary>

   `1` (true for "different") — verified: the address changed because the whole buffer moved. Any reference through the old address dangles.

   </details>

3. <!-- q: exact id="0c80ea20" answer="1 3 4" accept="134" -->
   `std::erase(w, 2)` on $\{1, 2, 3, 2, 4\}$ — what remains, in order?

   <details><summary>Answer</summary>

   `1 3 4` — verified. Both $2$s gone, order kept, one call.

   </details>

4. <!-- q: exact id="3af82880" answer="11" -->
   `show(s)` takes `std::string_view` and prints size then contents; `s` is `"hello world"`. What size prints?

   <details><summary>Answer</summary>

   $11$ — a view carries pointer and length, so the size is known with no copy and no scan.

   </details>

## Practice — independent task
<!-- bite: 0b7e8bde-b6ee-482d-8862-4bacb5e5d430 -->

In `menu/`, build each program yourself and predict before running:

1. `vec.cpp` from Worked example 1. Predict the capacity sequence and the `5 2` sizes before running; then `reserve(9)` first and predict the new capacity line.
2. `maps.cpp` + `heap.cpp` from Worked example 2. Predict the insert-by-lookup size, the sorted pair order, and both pop orders.
3. `inval.cpp`: print the saved address before/after a reallocating push; then `std::erase` a value that appears twice and print the survivors.

**Done when** all three build and run, predictions matched, and you can point at the growth doublings, the accidentally inserted key, and the moved buffer's new address.

## Tradeoffs, limits and extensions
<!-- bite: bd610273-7da4-476b-aabc-786d19547589 -->

The container choice is mostly settled science: contiguous `vector` until a specific need (both-ends, sorted keys, hash speed, stable references) says otherwise, because cache locality beats asymptotics at real sizes. The costs that remain are the invalidation rules — the price of raw storage control — and `unordered_map`'s hash-order unpredictability. `std::erase`, `contains`, and `string_view`/`span` parameters are the modern spellings that remove whole idiom families.

## Before moving on
<!-- bite: 3c9ba6a2-5e8f-414a-a59d-9feb6e4b1cb8 -->

You can pick a container from the need table, grow it without surprises, look keys up without inserting them, and erase without dangling. Algorithms that operate on all of them are next.

**Next:** [[languages/05-cpp/11-iterators-and-algorithms|11 — Iterators and Algorithms]]. Ranges, iterators, and the function objects that walk them.

## Related
<!-- bite: 283d101e-c558-4467-ba44-12e53c0da405 -->
- [[languages/05-cpp/11-iterators-and-algorithms|Iterators and Algorithms]] — what operates on these
- [[dsa/02-data-structures/03-hash-maps|Hash Maps]] and [[dsa/02-data-structures/07-heaps|Heaps]] — what these are underneath
- [[languages/03-rust/11-collections-and-iterators|Rust: Collections]] — the same set, with invalidation made impossible
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: e0c6a2ad-238a-4641-95a0-b600662844c1 -->

- **Run:** capacity printed `1 2 4 4 8 8 8 8 16` (libstdc++ doubling); `reserve(1000)` gave capacity $1000$ size $0$; `at()` on empty threw `std::out_of_range` (`vector::_M_range_check...`); brace sizes printed `5 2`; `m["missing"]` printed $0$ at size $1$ then sorted `ada=3 missing=0`; heap pops `9 5 1` and min-heap `1 5 9`; the saved address changed across reallocation; `std::erase` left `1 3 4`; `find` gave $6$ and `npos`, views printed sizes $11$ and $7$. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic`, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** What to reach for, what each costs, and the invalidation rules that turn a container into a dangling pointer.
