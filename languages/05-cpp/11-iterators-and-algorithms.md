---
id: 81d20a5c-ee3e-4d62-90dc-59f64add8267
---

# Iterators and Algorithms

**An iterator is a marker that points to one item in a container and can move to the next, and an algorithm is a ready-made function, like sort or find, that works through those items.**

## Before you start
<!-- bite: e56879d5-ff77-4333-8d33-24c14187b9cd -->

You need the containers from [[languages/05-cpp/10-the-stl-containers|lesson 10]] — `vector`, `list`, `map` and their iterators — and lambdas as callables from [[languages/05-cpp/08-operator-overloading|lesson 08]]. The DSA subjects ([[dsa/01-loops-and-what-they-cost|Algorithms]]) covered what these algorithms compute; this lesson is their C++ spelling.

After this lesson you will be able to:

1. Walk any container with a half-open `[begin, end)` pair, and say why `end()` must never be dereferenced.
2. Read the iterator category a container offers, and predict which algorithms it accepts.
3. Use search, modify, sort and numeric algorithms with predicates — comparators strict, always.
4. Write ranges pipelines and a minimal custom iterator.

Every program below was compiled and run with `g++` 16.2.1 while this lesson was written (the ranges materialisation needs `-std=c++23`; the rest is C++20). The scratch file is `menu/algos.cpp`.

## What iterators and algorithms are
<!-- bite: 1abe9182-a123-468b-8e7d-491094a606b8 -->

How does one `sort` work on every container? Sorting a list of scores or finding a name in a contact list are everyday jobs; writing them by hand for each container is not. C++ gives you over a hundred such algorithms in its standard library, and one sorting function serves them all — because algorithms never see containers, only iterators.

## Think of it like this
<!-- bite: 9043377b-7d2d-416d-8d94-f44d361ba71c -->

Think of a row of lockers and a person walking past them, marking each locker with chalk as they go. The walker (the algorithm) never opens the locker room's master plan; they only need to know where the row starts and where it ends. Any locker room that can be walked the same way works with the same walker. That walking marker is an iterator.

**Where the analogy stops working.** A walker can step backwards only if the lockers are arranged so — some rooms (a `list`) allow stepping back but not jumping ahead ten lockers, which is why some walkers (sorting by swaps) refuse to work there. The table of iterator categories below is exactly "what steps does this marker support".

## Where we stopped
<!-- bite: 512441fc-c97a-4026-beb2-a789db2e54f5 -->

[[languages/05-cpp/10-the-stl-containers|Lesson 10]] chose containers and measured their growth, lookups and invalidation. This lesson puts the *operations* on top: the same `vector` you grew and erased from, now sorted, searched, counted and folded — plus the ranges spelling that removes the `begin()/end()` noise. Scratch files: `menu/algos.cpp`, `menu/erase.cpp`, `menu/ranges.cpp`, `menu/rangeit.cpp`.

## Terms used in this lesson
<!-- bite: 9838e239-4ba9-49ce-aac7-68c1e47a7e9f -->

1. **Iterator**: A marker that points at one element and can move. Every container provides `begin()` (first element) and `end()` (one past the last).
2. **Algorithm**: A ready-made function in `<algorithm>` or `<numeric>` that works over an iterator pair: `sort`, `find`, `accumulate`, over a hundred more.
3. **Half-open range**: The convention `[begin, end)` — first element included, end excluded. Size is `end - begin`; empty means `begin == end`.
4. **Iterator category**: The set of operations an iterator supports, from single-pass input to random access. Algorithms require the category they need; the compiler enforces it.
5. **Predicate**: A callable returning true/false for an element, written as a lambda: `[](int x) { return x % 2 == 0; }`.
6. **Comparator**: A callable deciding order for `sort` and friends. It must be a **strict weak ordering**: irreflexive, asymmetric, transitive — `<`, never `<=`.

## The idea
<!-- bite: 04d739ad-1b57-4ba1-9ddd-802cc77b5c1d -->

Without a common interface, *m* containers and *n* algorithms need *m × n* implementations. The STL's insight was to put an abstraction between them:

![Containers on the left and algorithms on the right, connected only through a middle layer of iterators: m containers plus n algorithms instead of m times n combinations, because algorithms take iterator pairs and never mention a concrete container](images/cpp-iterators.svg)

An algorithm takes iterators, not containers. So `std::sort` works on a `vector`, an `array`, a raw C array, or anything else that provides the right iterators — and it never mentions any of them.

```cpp
std::sort(v.begin(), v.end());
std::sort(arr, arr + n);                     // raw C array
std::sort(std::begin(a), std::end(a));       // generic form
```

That's *m + n* implementations instead of *m × n*, and it's the reason the STL is considered a landmark design.

## Iterators
<!-- bite: 272e5a6f-de8b-4bbb-9133-48da9286b84e -->

An iterator generalises a pointer. The core operations are deliberately pointer-shaped:

```cpp
*it        // dereference
++it       // advance
it != end  // compare
```

```cpp
auto it = v.begin();
auto end = v.end();                  // ONE PAST the last element — never dereference it

while (it != end) { std::cout << *it; ++it; }

v.cbegin(); v.cend();                // const iterators
v.rbegin(); v.rend();                // reverse
```

Ranges are **half-open**: `[begin, end)`. That's why `end()` isn't a valid element, why `end - begin` is the size, and why an empty range is `begin == end`. Every off-by-one convention in the library follows from it.

### The categories

Which algorithms work depends on what an iterator supports:

| Category | Supports | Example |
|---|---|---|
| **Input** | read, `++`, single pass | `istream_iterator` |
| **Output** | write, `++` | `back_insert_iterator` |
| **Forward** | read/write, `++`, multi-pass | `forward_list` |
| **Bidirectional** | `--` too | `list`, `map`, `set` |
| **Random access** | `+n`, `-n`, `[]`, `<` | `vector`, `deque`, `array` |
| **Contiguous** (C++17) | elements are adjacent in memory | `vector`, `array`, `string` |

This is why `std::sort` doesn't work on `std::list` — sorting needs random access, and a list only offers bidirectional. `list` provides its own `.sort()` member instead. When "no matching function for call to `sort`" appears on a `list`, that's the reason — Worked example 2 reproduces it.

## `<algorithm>`
<!-- bite: 384e4033-85d4-4d8d-b465-6e6c65ee65a4 -->

```cpp
#include <algorithm>
#include <numeric>

// searching
std::find(b, e, value);
std::find_if(b, e, pred);
std::count(b, e, value);            std::count_if(b, e, pred);
std::any_of / all_of / none_of(b, e, pred);
std::binary_search(b, e, value);    // requires a SORTED range
std::lower_bound(b, e, value);      // first >= value
std::upper_bound(b, e, value);      // first > value

// modifying
std::copy(b, e, dest);              std::copy_if(b, e, dest, pred);
std::transform(b, e, dest, fn);     // map
std::fill(b, e, value);             std::generate(b, e, fn);
std::replace(b, e, old, new);
std::remove(b, e, value);           // shuffles; see the erase-remove note below
std::reverse(b, e);                 std::rotate(b, mid, e);
std::unique(b, e);                  // removes CONSECUTIVE duplicates — sort first

// sorting
std::sort(b, e);                    std::sort(b, e, cmp);
std::stable_sort(b, e);             // preserves relative order of equal elements
std::partial_sort(b, mid, e);       // only the first k, cheaper than a full sort
std::nth_element(b, nth, e);        // O(n) selection — nth is in its final position
std::is_sorted(b, e);

// numeric
std::accumulate(b, e, init);            // fold
std::accumulate(b, e, init, op);
std::reduce(b, e);                      // C++17 — parallelisable, unordered
std::inner_product(b, e, b2, init);
std::iota(b, e, start);                 // fill with start, start+1, ...
std::partial_sum(b, e, dest);

// min/max
std::min_element(b, e);             std::max_element(b, e);
std::minmax_element(b, e);
std::clamp(v, lo, hi);              // C++17
```

**`std::nth_element`** is under-used: it puts the *n*th element where it would be if sorted, in O(n), which is the right tool for medians and top-k. → [[dsa/04-patterns/07-top-k-elements|Top-K Elements]]

**`std::lower_bound`** is binary search that returns a position rather than a bool — the building block for sorted-vector lookups and insert-in-order.

## Worked example 1: sort, count, fold, bound, select
<!-- bite: e46bad34-d598-4435-8063-1142699271eb -->

Type this as `menu/algos.cpp`, build it, and run it:

```cpp
#include <algorithm>
#include <iostream>
#include <numeric>
#include <vector>
int main() {
    std::vector<int> v{5, 2, 9, 2, 7};
    std::sort(v.begin(), v.end());
    for (int x : v) std::cout << x << " ";
    std::cout << "\n";
    std::cout << std::count_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; }) << "\n";
    std::cout << std::accumulate(v.begin(), v.end(), 0) << "\n";
    auto lb = std::lower_bound(v.begin(), v.end(), 7);
    std::cout << (lb - v.begin()) << "\n";
    std::vector<int> w{5, 2, 9, 2, 7};
    std::nth_element(w.begin(), w.begin() + 2, w.end());
    std::cout << w[2] << "\n";
}
```

On the authoring machine (g++ 16.2.1) it printed exactly:

```text
2 2 5 7 9 
2
25
3
5
```

Walk it: `sort` ordered the vector in place ($2, 2, 5, 7, 9$). `count_if` with the even predicate found $2$. `accumulate` folded to $25$. `lower_bound` for $7$ returned the iterator at index $3$ — first element $\ge 7$ — and subtracting gives the index directly. `nth_element` on a fresh copy put the element that *would* sit at index $2$ in a sorted array there — $5$ — in linear time, without sorting the rest.

**Answer:** `2 2 5 7 9`, then `2`, `25`, `3`, `5` — five algorithms, one iterator pair each, no hand-written loops.

## Predicates and lambdas
<!-- bite: f121ac0b-0733-4a77-911f-ae2b227828c1 -->

```cpp
std::sort(v.begin(), v.end(), [](const auto &a, const auto &b) {
    return a.score > b.score;                     // descending
});

auto it = std::find_if(v.begin(), v.end(), [target](const auto &x) {
    return x.id == target;
});

int n = std::count_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; });
```

The comparator must be a **strict weak ordering**: irreflexive (`!cmp(a,a)`), asymmetric, and transitive. Using `<=` instead of `<` violates it and `std::sort` may read out of bounds — a genuine crash, not just a wrong order. Debug STL builds (`-D_GLIBCXX_DEBUG`) catch it.

## Worked example 2: sort refuses a list
<!-- bite: 8f03c038-e903-4c7a-a615-db2d03aff838 -->

The category table, enforced. Compiling `std::sort(l.begin(), l.end())` on a `std::list<int>` with g++ 16 failed inside the instantiation — trimmed:

```text
error: no matching function ... in instantiation of
'std::sort(_RAIter, _RAIter) [with _RAIter = _List_iterator<int>]'
```

The error names the requirement plainly in its source line: `__sort` is declared for **random-access** iterators, and a list's iterator is only bidirectional. The list's own member does the job instead — verified while writing:

```cpp
std::list<int> l{3, 1, 2};
l.sort();   // prints 1 2 3
```

**Answer:** free `std::sort` needs random access and refuses the list; `l.sort()` accepts it. The category table is not documentation colour — it is the compiler's admission checklist.

## The erase-remove idiom
<!-- bite: 298dd579-1377-43e9-b3ec-f268c2c3f2fe -->

```cpp
v.erase(std::remove(v.begin(), v.end(), value), v.end());
v.erase(std::remove_if(v.begin(), v.end(), pred), v.end());
```

Algorithms take iterators, so they **cannot resize a container** — they have no access to it. `std::remove` shuffles unwanted elements toward the end and returns the new logical end; `erase` does the actual removal.

```cpp
std::erase(v, value);                             // C++20 — do this instead
std::erase_if(v, pred);
```

Verified identical while writing: both forms turned $\{1, 2, 3, 2, 4\}$ into `1 3 4 `. Pre-C++20, the idiom above was the erase-remove pattern you'll see everywhere:

```cpp
v.erase(std::remove(v.begin(), v.end(), 2), v.end());
```

`std::remove` doesn't remove — it shuffles unwanted elements to the end and returns the new logical end. `erase` then trims. It's unintuitive and it's why `std::erase` was added.

## Ranges (C++20)
<!-- bite: ef56d34d-0bbf-4769-a66f-809897e08c09 -->

The biggest quality-of-life change since C++11:

```cpp
#include <ranges>
namespace rv = std::views;

std::ranges::sort(v);                             // no .begin()/.end()
auto it = std::ranges::find(v, 42);

auto result = v
    | rv::filter([](int n) { return n % 2 == 0; })
    | rv::transform([](int n) { return n * n; })
    | rv::take(5);

for (int x : result) { }                          // LAZY — nothing runs until iterated
```

Two real improvements: **algorithms take containers directly**, removing the `begin()/end()` noise, and **views compose lazily** so a chain does one pass with no intermediate containers. Verified while writing (built with `-std=c++23`, which `ranges::to` needs): filtering evens, squaring, taking $3$ from $1..10$ printed `4 16 36 `, and materialising that view gave a vector of size $3$ — the lazy chain, forced exactly once, at the end.

```cpp
rv::filter  rv::transform  rv::take  rv::drop  rv::reverse
rv::take_while  rv::drop_while  rv::join  rv::split
rv::iota  rv::keys  rv::values  rv::enumerate (C++23)
```

Same model as [[languages/03-rust/11-collections-and-iterators|Rust's iterator adapters]] and [[languages/02-go/index|far ahead of Go]], which has none. Caveats: ranges compile slowly, error messages are still rough, and `views::filter` has surprising requirements on its predicate (it must be pure and cheap — it's evaluated more than once).

To materialise:

```cpp
auto v2 = result | std::ranges::to<std::vector>();   // C++23
```

## Custom iterators
<!-- bite: 341cfeea-e658-4c1c-a77d-ccd74f7401f0 -->

For your own container to work with algorithms:

```cpp
class Range {
    int begin_, end_;
public:
    class iterator {
        int v_;
    public:
        using iterator_category = std::forward_iterator_tag;
        using value_type = int;
        using difference_type = std::ptrdiff_t;
        using pointer = const int *;
        using reference = const int &;

        explicit iterator(int v) : v_(v) {}
        int operator*() const { return v_; }
        iterator &operator++() { ++v_; return *this; }
        bool operator==(const iterator &o) const = default;
    };

    iterator begin() const { return iterator(begin_); }
    iterator end()   const { return iterator(end_); }
};
```

The five `using` declarations are what algorithms query to decide which implementation to use. Miss them and you get a template error from inside `<algorithm>` — one of the classic bad C++ error messages, and one that [[languages/05-cpp/09-templates-and-concepts|concepts]] now diagnose properly.

Defining `begin()`/`end()` is also all you need for range-based `for`. Verified while writing: `std::accumulate` over `Range(0, 10)` and a range-for over the same range both totalled $45$ — the custom type was indistinguishable, to the algorithms, from a built-in container.

```cpp
for (int x : Range(0, 10)) { }
```

## Are they as fast as a loop?
<!-- bite: 22a514a1-d335-4888-9f22-860ba216b5e8 -->

Yes, and often faster. They're templates, fully inlined, and the standard implementations use tricks you wouldn't bother with — `std::sort` is introsort (quicksort, switching to heapsort on bad pivots, insertion sort for small ranges), and `std::copy` on trivially-copyable types becomes `memmove`.

**Prefer the algorithm over a hand-written loop.** It says *what* rather than *how*, it's harder to get wrong, and it's at least as fast.

```cpp
// C++17 parallel execution
#include <execution>
std::sort(std::execution::par, v.begin(), v.end());
std::transform(std::execution::par_unseq, b, e, dest, fn);
```

One argument, and it's parallel — though `libstdc++` needs Intel TBB linked for it to actually parallelise.

## Practical rules
<!-- bite: b7206e21-0cf7-4bc7-bdab-2f50a04070b0 -->

1. **Algorithm over hand-written loop.**
2. **`std::erase`/`erase_if` (C++20)** over the erase-remove idiom.
3. **Ranges where available** — less noise, lazy composition.
4. **Comparators must be strict weak orderings** — `<`, never `<=`.
5. **`nth_element` for selection, `partial_sort` for top-k.**
6. **`const auto&` in range-for** unless modifying.
7. **`-D_GLIBCXX_DEBUG`** in debug builds — it catches invalidation and bad comparators.

---

## The C++ in this lesson
<!-- bite: 002caa1d-1b33-4974-95d6-48e07b707f5d -->

1. **The bridge**: algorithms take iterator pairs `[begin, end)`, never containers — $m + n$ implementations instead of $m \times n$. `end()` is one past the last; dereferencing it is undefined behaviour.
2. **Categories**: input/output/forward/bidirectional/random-access/contiguous — an algorithm compiles only if the iterator supports what it needs (`sort` needs random access, hence refuses `list`).
3. **The shelf**: search (`find`, `count_if`, `lower_bound`), modify (`transform`, `fill`, `remove`), sort (`sort`, `stable_sort`, `partial_sort`, `nth_element`), numeric (`accumulate`, `reduce`, `iota`) — predicates and comparators as lambdas, comparators strictly weak.
4. **Erase**: algorithms cannot resize; `remove` shuffles and `erase` trims — or `std::erase`/`erase_if` since C++20.
5. **Ranges**: containers directly, lazy view pipelines (`filter | transform | take`), materialised with `ranges::to` (C++23). Custom iterators need the five `using` types and `begin()`/`end()`.

## Common pitfalls and traps
<!-- bite: f912a269-981e-432c-b7a9-2efb27366822 -->

1. **Dereferencing `end()`.** It is one past the last element by design. The loop condition is `it != end`, always.
2. **`std::sort` on a `list`.** Random access required (Worked example 2). Use the member `sort()`, or a `vector`.
3. **A `<=` comparator.** Violates strict weak ordering; `sort` may read out of bounds. `<` only, and `_GLIBCXX_DEBUG` in debug builds.
4. **Forgetting `erase` after `remove`.** The elements are shuffled past the logical end, not gone. `std::erase` does both.
5. **`unique` on unsorted data.** It removes only *consecutive* duplicates. Sort first, or the duplicates you meant survive.
6. **Eager thinking in ranges.** Views run nothing until iterated; a pipeline you never consume computes nothing. Materialise deliberately with `ranges::to`.

## Check your understanding
<!-- bite: 2b314e2d-461f-499f-8fc1-1b4e0488dad6 -->

Try each one before you open the answer.

1. <!-- q: exact id="6df8ec82" answer="25" -->
   Worked example 1: after sorting $\{5, 2, 9, 2, 7\}$, what does `std::accumulate` over the range return?

   <details><summary>Answer</summary>

   $25$: $2 + 2 + 5 + 7 + 9$, folded left from the initial $0$.

   </details>

2. <!-- q: exact id="8cba265a" answer="3" -->
   `lower_bound` for $7$ on the sorted vector — what does `lb - v.begin()` give?

   <details><summary>Answer</summary>

   $3$: the index of the first element $\ge 7$ in $\{2, 2, 5, 7, 9\}$.

   </details>

3. <!-- q: mcq id="b6961c37" -->
   `std::sort(l.begin(), l.end())` on a `std::list<int>` — what happens?

   - [ ] It sorts, just slowly
   - [x] Fails to compile — `sort` needs random-access iterators, a list is bidirectional
   - [ ] It sorts by converting the list internally

   <details><summary>Answer</summary>

   It fails, verified: the instantiation error names the random-access requirement. The list's own member `l.sort()` is the way.

   </details>

4. <!-- q: gap id="7aa272dc" answers="half-open" accept="half open" -->
   Ranges in the STL are ___: `[begin, end)`, first included, end excluded.

   <details><summary>Answer</summary>

   Half-open. That one convention is why `end()` is never dereferenced and `end - begin` is the size.

   </details>

5. <!-- q: open id="05e67e63" -->
   In your own words: why must a `sort` comparator never be `<=`?

   <details><summary>Answer</summary>

   Model answer: the comparator must be a strict weak ordering — irreflexive, asymmetric, transitive. `a <= a` is true, violating irreflexivity, so the sort's internal assumptions break and it may read out of bounds. Use `<`: `cmp(a, a)` must be false.

   </details>

6. <!-- q: exact id="73536b3e" answer="45" -->
   The custom `Range(0, 10)` iterator, accumulated with `std::accumulate` — what total prints?

   <details><summary>Answer</summary>

   $45$: $0 + 1 + \cdots + 9$, over a hand-written iterator the algorithms treated like any other.

   </details>

## Check your understanding: worked problems
<!-- bite: bfc033a7-997e-4e2f-86de-04cb279bd025 -->

1. <!-- q: exact id="713af9e7" answer="5" -->
   `nth_element` at index $2$ on $\{5, 2, 9, 2, 7\}$ — what value lands at index $2$?

   <details><summary>Answer</summary>

   $5$: the element that would sit there in sorted order ($2, 2, 5, 7, 9$), placed in linear time without sorting the rest.

   </details>

2. <!-- q: exact id="0edd06b5" answer="unique" accept="consecutive" -->
   `std::unique` removes only ___ duplicates — which ones survive depends on adjacency, not equality alone.

   <details><summary>Answer</summary>

   Consecutive ones. Equal values separated by others survive — sort first if you want all duplicates gone.

   </details>

3. <!-- q: exact id="db70ca87" answer="4 16 36" accept="4 16 36 " -->
   The ranges pipeline (evens of $1..10$, squared, take $3$) prints what, in order?

   <details><summary>Answer</summary>

   `4 16 36` — verified: $2^2$, $4^2$, $6^2$, computed lazily in one pass when iterated.

   </details>

4. <!-- q: exact id="2f60a7d6" answer="1 3 4" accept="134" -->
   `std::erase(w, 2)` on $\{1, 2, 3, 2, 4\}$ — what remains?

   <details><summary>Answer</summary>

   `1 3 4` — verified, identical to the erase-remove idiom's result.

   </details>

## Practice — independent task
<!-- bite: 82330893-d244-45bf-91ff-85dad13ea7ee -->

In `menu/`, build each program yourself and predict before running:

1. `algos.cpp` from Worked example 1. Predict all five output lines first; then add `std::stable_sort` with a descending comparator and predict the new order.
2. Try `std::sort` on a `std::list` (read the error), then fix it with the member `sort()` and print the result.
3. `ranges.cpp` with `-std=c++23`: predict the pipeline output and the materialised size, then change `take(3)` to `take(2)` and re-predict.

**Done when** all three build and run, predictions matched — `2 2 5 7 9`, `2`, `25`, `3`, `5`; the refusal, then `1 2 3`; `4 16 36` and size $3$ — and you can name the category each failure came from.

## Tradeoffs, limits and extensions
<!-- bite: 112f74ec-fb79-4bb5-98ce-90510b643e12 -->

Iterators-plus-algorithms is the STL's landmark trade: $m + n$ implementations, each algorithm correct for every container that offers the right steps. The costs are compile time, the occasional four-digit error message (concepts help, lesson 09), and category restrictions that surprise (`sort` refusing `list`). Ranges remove the `begin()/end()` noise and add laziness, at further compile-time cost. Prefer the algorithm: it says what, it is tested, and it is at least as fast as the loop you would have written.

## Before moving on
<!-- bite: fb7ca6c4-d373-4a3b-af9a-043b24c449dc -->

You can walk any container by iterator, run the standard algorithms over it, erase correctly, compose lazy ranges, and write an iterator of your own. Errors are next: what happens when things go wrong mid-function.

**Next:** [[languages/05-cpp/12-exceptions-and-error-handling|12 — Exceptions and Error Handling]]. Throw, catch, and designing functions that stay correct when they fail.

## Related
<!-- bite: de9a18fb-c251-4be4-986b-2a26967e548b -->
- [[languages/05-cpp/10-the-stl-containers|The STL Containers]] — what iterators point into, and invalidation
- [[languages/05-cpp/09-templates-and-concepts|Templates and Concepts]] — how all of this is implemented
- [[dsa/01-loops-and-what-they-cost|Algorithms]] — what these implement
- [[languages/03-rust/11-collections-and-iterators|Rust: Iterators]] — the same design, memory-safe
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: e3fae442-8a80-4ed0-b9a3-0961850be8bf -->

- **Run:** `algos.cpp` printed `2 2 5 7 9`, `2`, `25`, `3`, `5`; `std::sort` on a `list` failed inside the instantiation (random access required) while `l.sort()` printed `1 2 3`; erase-remove and `std::erase` both left `1 3 4`; the ranges pipeline printed `4 16 36` with materialised size $3$ (built `-std=c++23`); the custom `Range` accumulated and range-for-totalled $45$ both ways. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic` unless noted, g++ 16.2.1, 2026-12-26.
- **Level:** Intermediate. **Covers:** The design that made the STL famous: containers and algorithms that know nothing about each other, connected by iterators.
