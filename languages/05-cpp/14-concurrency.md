---
id: c82ea893-8108-4b1c-84a2-1565681a0880
---

# Concurrency

**Concurrency is a program doing several things at once, often on several CPU cores.**

## Before you start
<!-- bite: 5eb7b5a5-8519-4a9b-a897-5f384a983eed -->

You need RAII from [[languages/05-cpp/04-classes-and-raii|lesson 04]] (`lock_guard` is RAII aimed at a mutex), smart pointers from [[languages/05-cpp/06-smart-pointers-and-ownership|lesson 06]], and the OS thread underneath from [[os/fundamentals|OS Fundamentals]]. Build commands gain one flag this lesson: `-pthread`.

After this lesson you will be able to:

1. Start, join and detach threads, and say why an unjoined `std::thread` terminates the program.
2. Protect shared state with `lock_guard`/`scoped_lock`, and break the race in Worked example 1 two ways.
3. Use a condition variable with the predicate form of `wait`, and atomics with the default ordering.
4. State the acquire/release handshake, and name ThreadSanitizer as the race-finding tool.

Every program below was compiled and run with `g++` 16.2.1 (`-std=c++20 -pthread`) while this lesson was written. The race in Worked example 1 is undefined behaviour by the standard — its totals vary run to run, which is itself the lesson.

## What concurrency is
<!-- bite: 79569efa-543f-4c93-8e81-860b9966dbc4 -->

Can a program do two things at once? A game loading the next level while you keep playing is a familiar example. On several CPU cores the "at once" is literal; on one core it is fast alternation. Either way the same hazards apply: two threads, one piece of shared data, and no agreement about who touches it when.

## Think of it like this
<!-- bite: 3a8dab88-8666-4dd1-8283-f3a307652101 -->

Think of two cooks sharing one chopping board and one knife. If both reach for the knife at once, dinner — and fingers — suffer. A cook who says "the board is mine until I put the knife back" (a lock) makes each cut safe, at the cost of the other cook waiting. An atomic counter is the tally sheet by the door that either cook can tick — the ticket is indivisible, so no tick is ever lost.

**Where the analogy stops working.** Cooks can see each other reach. Threads cannot: a data race is two threads touching the same memory with at least one writing, unsynchronised — and the language calls the whole program's behaviour undefined, not merely the result wrong. The compiler may assume races never happen and optimise on that basis (Worked example 1's `-O2` surprise).

## Where we stopped
<!-- bite: 158a6bf8-55dc-4b67-bb54-366ad4241f06 -->

[[languages/05-cpp/13-constexpr-and-compile-time|Lesson 13]] ended at compile time. This lesson is run time's opposite problem: several threads, one program, shared state. The scratch files are `menu/race2.cpp`, `menu/mutex.cpp`, `menu/atomic.cpp`, `menu/condvar.cpp` and `menu/jthread.cpp`, all built with `-pthread`.

## Terms used in this lesson
<!-- bite: 6fcbe1e3-c739-4f6d-81e9-db2a4e8940bc -->

1. **Thread**: Also known as a thread of execution — one independent flow of control through your code, with its own stack, sharing the process's memory. `std::thread` and `std::jthread` are the two spellings here.
2. **Join / detach**: `join()` waits for a thread to finish; `detach()` lets it run on independently. A `std::thread` destroyed in neither state calls `std::terminate`.
3. **Mutex**: A lock ensuring only one thread holds it at a time. `std::lock_guard` holds it by RAII: locked at construction, unlocked at destruction.
4. **Data race**: Two unsynchronised accesses to the same memory location with at least one write. Undefined behaviour, full stop.
5. **Condition variable**: A signalling object paired with a mutex: `wait` sleeps until notified (possibly spuriously — hence the predicate form).
6. **Atomic**: An operation guaranteed indivisible, like `fetch_add`. `std::atomic<int>` wraps a value so increments cannot collide.
7. **Memory order**: How much reordering the compiler/CPU may do around an atomic operation, from `relaxed` (none promised) to `seq_cst` (total order, the default).
8. **Unwinding**: The destruction of locals on the way out of a throwing function (lesson 12) — with threads, the cleanup that must also be thread-safe.

## Before C++11 there was nothing
<!-- bite: f6ed9ad1-bbc6-455a-9fc5-c582c3591478 -->

Until 2011 the C++ standard had **no concept of a thread**. Multithreaded C++ was pthreads or Win32 plus a set of assumptions about what the compiler wouldn't reorder — assumptions with no basis in the standard.

C++11 added threads, mutexes, atomics, and — most importantly — a **memory model** that defines what concurrent execution actually means. That model was then adopted almost verbatim by C11, Rust and others, so it's the shared vocabulary now.

## Threads
<!-- bite: c16e3050-5fd4-4055-a77a-2342b7eedfc7 -->

```cpp
#include <thread>

void work(int id) { std::cout << "thread " << id << '\n'; }

std::thread t(work, 1);
t.join();                     // wait for it
// or
t.detach();                   // let it run independently
```

Verified while writing: the joined thread printed `thread 1` before `main` continued, and the detached one printed `thread 2` during the wait that followed — join means "mine to wait for", detach means "yours to forget, carefully".

> **A `std::thread` that is neither joined nor detached calls `std::terminate` in its destructor.** Not a leak — an immediate crash. This is deliberate: the alternatives (implicit join, implicit detach) are both worse.

`std::jthread` (C++20) fixes this properly and is what you should use:

```cpp
#include <stop_token>

std::jthread t([](std::stop_token st) {
    while (!st.stop_requested()) { do_work(); }
});
// joins automatically on destruction, and requests stop first
```

Verified while writing: a `jthread` looped until `request_stop()`, reported itself stopped, and the enclosing scope's end joined it — `joined by destruction` printed after, with no manual join written. `jthread` is RAII for threads plus a built-in cooperative cancellation token. There's little reason to use plain `std::thread` in new code.

```cpp
std::thread t([&data] { process(data); });     // lambda — beware capture lifetimes
std::this_thread::sleep_for(std::chrono::milliseconds(100));
unsigned n = std::thread::hardware_concurrency();   // a HINT; may return 0
```

These are **OS threads**, 1:1 — roughly 8MB of virtual stack each. Fine for tens, wrong for tens of thousands. C++ has no green threads; coroutines (C++20) are the async story and are still low-level.

![Two threads incrementing one shared counter: without a lock the increments collide and the total falls short of 1000000, while a lock_guard serialises each increment and an atomic fetch_add makes it indivisible, both landing exactly](images/cpp-concurrency.svg)

## Mutexes
<!-- bite: 2378af33-f54a-4ea8-8b2a-c95a00870110 -->

```cpp
#include <mutex>

std::mutex mu;
int shared = 0;

void increment() {
    std::lock_guard<std::mutex> lock(mu);      // RAII — unlocks on scope exit
    ++shared;
}
```

**Never call `.lock()`/`.unlock()` directly.** An early return, a `break`, or an exception between them leaves the mutex held forever. [[languages/05-cpp/04-classes-and-raii|RAII]] is what makes this safe, and it's the clearest everyday demonstration of why RAII matters.

```cpp
std::lock_guard lock(mu);                       // simplest; CTAD since C++17
std::unique_lock lock(mu);                      // movable, can unlock/relock; needed for condvars
std::scoped_lock lock(mu1, mu2);                // C++17 — multiple mutexes, DEADLOCK-FREE ordering
std::shared_lock lock(shared_mu);               // reader lock for std::shared_mutex
```

**`std::scoped_lock` for multiple mutexes.** It uses a deadlock-avoidance algorithm rather than locking in the order you wrote — which removes the classic "thread A locks 1 then 2, thread B locks 2 then 1" deadlock.

```cpp
std::shared_mutex mu;                            // C++17 readers-writer lock
{ std::shared_lock r(mu); read(); }              // many readers
{ std::unique_lock w(mu); write(); }             // one writer
```

Worth it only when reads genuinely dominate — it's slower than a plain mutex under contention.

## Worked example 1: the race, counted
<!-- bite: dce872fa-c3e8-4a09-a2ee-ca695fd6bfa7 -->

Type this as `menu/race2.cpp`, build it at `-O0` with `-pthread`, and run it more than once:

```cpp
#include <iostream>
#include <thread>
#include <vector>
int shared = 0;
void increment() { for (int i = 0; i < 250000; ++i) ++shared; }
int main() {
    std::vector<std::thread> ts;
    for (int i = 0; i < 4; ++i) ts.emplace_back(increment);
    for (auto &t : ts) t.join();
    std::cout << shared << "\n";
}
```

Four threads each promise $250{,}000$ increments of the same plain `int`: the total should be $1{,}000{,}000$. On the authoring machine, three runs at `-O0` printed $360411$, $318411$ and $370906$ — roughly a third of the increments landed. Each `++shared` is a read-modify-write: thread A reads $100$, thread B reads $100$, both write $101$ — one increment evaporates. With the same code at `-O2` the loop was optimised into a register sum plus a single addition per thread, and the total came out exactly $1{,}000{,}000$ — the compiler exploiting the no-data-race assumption the standard grants it. Both results are "correct" behaviour for a program with undefined behaviour: that is the point.

**Answer:** $1{,}000{,}000$ promised; $360411$-ish delivered at `-O0`, exactly $1{,}000{,}000$ at `-O2` by optimisation luck. A race's output is evidence of nothing except the race.

## Worked example 2: lock it, or atomise it
<!-- bite: a7b39e93-43ce-4cd9-8a46-88e55e8f02a1 -->

Two fixes for the same counter, each exact on every run while writing. The mutex version (one thread pair, $100{,}000$ locked increments each):

```cpp
std::mutex mu;
int shared = 0;
void increment() {
    for (int i = 0; i < 100000; ++i) {
        std::lock_guard lock(mu);
        ++shared;
    }
}
```

Printed `200000` — the lock serialises every read-modify-write, so no increment can collide. Slow (a lock per increment) and obviously correct; both halves matter.

The atomic version:

```cpp
std::atomic<int> counter{0};
void bump() { for (int i = 0; i < 100000; ++i) counter.fetch_add(1); }
```

Also printed `200000`, from the same two threads — `fetch_add` is a single indivisible instruction, so there is no read-modify-write window to collide in. The same program printed `1` for `std::atomic<int>{}.is_lock_free()` — a real instruction here, not a hidden lock (types larger than a machine word usually are locked).

**Answer:** `200000` from the lock, `200000` from the atomic, `1` lock-free. Serialise, or make the operation indivisible: those are the two honest fixes, and both are exact every run.

## The critical difference from Rust
<!-- bite: fcf59532-55a4-4369-a3f0-7f4bbe9168b6 -->

```cpp
std::mutex mu;
int shared = 0;         // nothing connects these two
```

The mutex and the data it protects are related **only by convention and a comment**. Nothing stops you touching `shared` without the lock, and the compiler will never mention it.

[[languages/03-rust/13-concurrency|Rust puts the data inside the mutex]] — `Mutex<T>` owns `T`, so there is no way to reach the data without locking. That's the single clearest example of the difference between "safe if you're careful" and "safe".

The C++ approximation, worth doing:

```cpp
template <typename T>
class Guarded {
    T data_;
    mutable std::mutex mu_;
public:
    template <typename F>
    auto with(F &&f) { std::lock_guard lock(mu_); return f(data_); }
};

Guarded<std::vector<int>> v;
v.with([](auto &vec) { vec.push_back(1); });
```

Not enforced — you can still leak a reference out of the lambda — but it makes the correct thing the easy thing.

## Condition variables
<!-- bite: 44cde762-b493-4ac6-8541-3435b1556363 -->

```cpp
#include <condition_variable>

std::mutex mu;
std::condition_variable cv;
std::queue<Task> queue;
bool done = false;

void producer(Task t) {
    { std::lock_guard lock(mu); queue.push(std::move(t)); }
    cv.notify_one();
}

void consumer() {
    std::unique_lock lock(mu);
    cv.wait(lock, [] { return !queue.empty() || done; });   // predicate form — USE THIS
    if (!queue.empty()) { auto t = std::move(queue.front()); queue.pop(); }
}
```

**Always use the predicate form of `wait`.** Without it you must loop manually, because of **spurious wakeups** — a condition variable may wake for no reason at all, and code that assumes a wakeup means the condition holds is broken.

`unique_lock` rather than `lock_guard`, because `wait` needs to unlock and relock. Verified while writing: a producer pushing $42$ and notifying let a predicate-waiting consumer print `42` and pop it — the wait slept until the push, then proceeded, exactly as designed.

## Atomics
<!-- bite: c5817be4-8d33-43ed-baf9-8ada2987285c -->

```cpp
#include <atomic>

std::atomic<int> counter{0};
counter.fetch_add(1);                  // atomic increment
counter++;                              // same
int v = counter.load();
counter.store(5);
counter.compare_exchange_strong(expected, desired);   // CAS

std::atomic<bool> ready{false};
std::atomic<Node *> head{nullptr};
```

Atomics avoid a mutex for single values. `std::atomic<T>::is_lock_free()` tells you whether it's a real instruction or a hidden lock — types larger than a machine word usually aren't. (Verified `true` for `int`, Worked example 2.)

## The memory model
<!-- bite: bdf2124c-8409-4517-98cc-861d357e00ba -->

The hard part. Modern CPUs and compilers **reorder** memory operations for performance, so without synchronisation, thread B may observe thread A's writes in a different order than they were written.

```cpp
std::memory_order_relaxed    // atomic, no ordering guarantees at all
std::memory_order_acquire    // no reads/writes after this can move before it
std::memory_order_release    // no reads/writes before this can move after it
std::memory_order_acq_rel
std::memory_order_seq_cst    // total global order — the DEFAULT
```

```cpp
// The acquire/release handshake — the canonical pattern
std::atomic<bool> ready{false};
int data = 0;

// thread A
data = 42;
ready.store(true, std::memory_order_release);   // everything before is visible...

// thread B
while (!ready.load(std::memory_order_acquire)) {}   // ...to anything after this
assert(data == 42);                                  // guaranteed
```

Verified while writing: the consumer thread printed $42$ every run — the release store made the plain write visible before the flag, and the acquire load kept the read of `data` after it.

> **Use the default `seq_cst` unless you can prove you need weaker.** The orderings are genuinely hard, the performance difference is usually irrelevant, and a mistake produces bugs that appear only on ARM, only under load, only in production. `relaxed` is safe for a statistics counter nobody synchronises on.

**A data race is undefined behaviour**, not "a stale read". Two unsynchronised accesses with one write, and the standard says your entire program is meaningless — the compiler may have optimised on the assumption it couldn't happen. Worked example 1's `-O2` exact total is that clause in action.

## `std::async` and futures
<!-- bite: 253d6f0d-3f1a-4841-bf42-1bb5aca39186 -->

```cpp
#include <future>

std::future<int> f = std::async(std::launch::async, [] { return expensive(); });
int result = f.get();                        // blocks until ready

auto f = std::async(compute);                // launch policy unspecified — MAY run lazily
```

**Always pass `std::launch::async` explicitly.** Without it the implementation may choose deferred execution, meaning your "concurrent" work runs synchronously inside `get()`.

The other trap: **the destructor of a future from `std::async` blocks** until the task completes. `std::async(...)` as a statement, discarding the future, is therefore synchronous — a genuinely surprising piece of design.

```cpp
std::promise<int> p;
std::future<int> f = p.get_future();
std::thread t([&p] { p.set_value(42); });
f.get();
```

Verified while writing: `std::async(std::launch::async, [] { return 6 * 7; })` returned exactly $42$ from `get()` — work launched, value collected, no thread written by hand.

C++ has no thread pool in the standard library, which is a real gap. In practice: a hand-rolled pool, Intel TBB, or the parallel algorithms from [[languages/05-cpp/11-iterators-and-algorithms|Iterators and Algorithms]]:

```cpp
std::sort(std::execution::par, v.begin(), v.end());
```

## Practical rules
<!-- bite: e9e2dfa8-c82e-4b1e-a6b7-c300f665edbe -->

1. **`std::jthread` over `std::thread`.**
2. **`lock_guard`/`scoped_lock` — never manual lock/unlock.**
3. **`scoped_lock` for multiple mutexes**, to avoid deadlock.
4. **Predicate form of `cv.wait`**, always.
5. **`seq_cst` unless you've proven otherwise.**
6. **Explicit `std::launch::async`.**
7. **Group the mutex with its data**, structurally if you can.
8. **Run TSan in CI.**
9. **Prefer message passing and immutability** over shared mutable state, as everywhere.

### Finding the bugs

```bash
g++ -fsanitize=thread -g prog.cpp        # ThreadSanitizer — data race detection
valgrind --tool=helgrind ./prog
```

**ThreadSanitizer is the tool.** It finds races on paths that execute, with both stack traces. It's ~10× slower and incompatible with ASan, so it's a separate CI job. Honest note from writing this lesson: the authoring machine lacked the TSan runtime (`ld: cannot find /usr/lib64/libtsan.so.2.0.0`), so the race above was demonstrated by its lost increments instead — install the sanitizer runtime on your machine and let it name both stacks.

Note that this is *dynamic* detection — the same position [[languages/02-go/07-concurrency-patterns|Go]] is in. Rust's is static and total.

### Coroutines (C++20)

```cpp
Task<int> fetch() {
    auto data = co_await http_get(url);
    co_return parse(data);
}
```

C++20 coroutines are **a language mechanism, not a library**. The standard provides `co_await`, `co_yield`, `co_return` and the machinery to build coroutine types — but no ready-made `Task`, no executor, no scheduler.

So using them means adopting a library (cppcoro, libunifex, asio, folly) or writing several hundred lines of promise-type boilerplate. This is the same "no runtime in the standard" position as [[languages/03-rust/14-async-and-tokio|Rust's async]], except Rust at least standardised `Future`. C++23's `std::generator` is the first concrete coroutine type to ship.

Powerful and genuinely not beginner material.

## The C++ in this lesson
<!-- bite: c4180bb9-c605-461a-aed0-c8176e8a846a -->

1. **Threads**: `std::thread` join-or-terminate; `std::jthread` joins on destruction and carries a `stop_token`. OS threads, ~8MB of stack each — tens, not tens of thousands.
2. **Locks**: `lock_guard` (RAII, CTAD), `unique_lock` (movable, for condition variables), `scoped_lock` (deadlock-free multi-lock), `shared_lock` (readers). Never manual lock/unlock.
3. **Races**: unsynchronised shared writes are undefined behaviour — totals lost at `-O0`, optimised away at `-O2` (Worked example 1); the mutex and the data are linked by convention only (the `Guarded` shape is the approximation).
4. **Waiting and atomics**: predicate-form `cv.wait` (spurious wakeups); atomics for single values (`fetch_add` exact in Worked example 2, `is_lock_free` to check the spelling is real).
5. **Memory model**: default `seq_cst`; the acquire/release handshake publishes a plain write safely (verified $42$); `async` needs explicit `launch::async`, and its futures block on destruction.

## Common pitfalls and traps
<!-- bite: 328d4385-f4c1-4095-a2a4-6a5956cadbf9 -->

1. **Destroying an unjoined `std::thread`.** Immediate `std::terminate`. Join, detach deliberately, or use `std::jthread`.
2. **Locking by hand.** One early return or throw between `lock()` and `unlock()` deadlocks the program. `lock_guard`, always (lesson 04's RAII, again).
3. **Touching guarded data without the lock.** Nothing connects mutex to data but convention — the race in Worked example 1 is exactly that omission. Group them (`Guarded`) or atomise.
4. **Predicate-less `wait`.** Spurious wakeups make "woke up" ≠ "condition true". `cv.wait(lock, pred)`, always.
5. **`std::async` without a launch policy.** May defer to `get()` and run synchronously; mutual-recursion deadlocks included. Write `std::launch::async`.
6. **Weaker memory orders by default enthusiasm.** `relaxed` publishes nothing; the handshake needs release/acquire, and the default `seq_cst` needs no proof. Earn relaxation, don't assume it.

## Check your understanding
<!-- bite: 1bc2aa47-5700-45d8-aaf4-013783c63c42 -->

Try each one before you open the answer.

1. <!-- q: exact id="7529ebb4" answer="42" -->
   The condition-variable demo: consumer waits, producer pushes $42$ and notifies. What does the consumer print?

   <details><summary>Answer</summary>

   $42$ — verified: the predicate wait slept until the push, then popped the value.

   </details>

2. <!-- q: exact id="785469ce" answer="200000" -->
   Worked example 2, either version (mutex or atomic): two threads × $100{,}000$ increments. What total prints every run?

   <details><summary>Answer</summary>

   $200000$, exactly — serialised by the lock, or indivisible by `fetch_add`. Contrast the race's missing third.

   </details>

3. <!-- q: mcq id="d8550f69" -->
   A `std::thread` goes out of scope neither joined nor detached. What happens?

   - [ ] It is joined automatically
   - [x] `std::terminate` — immediate crash by design
   - [ ] It detaches and keeps running quietly

   <details><summary>Answer</summary>

   Terminate. Both implicit alternatives were judged worse; `std::jthread` is the RAII fix that requests stop and joins on destruction.

   </details>

4. <!-- q: gap id="c63fe28f" answers="spurious" -->
   A condition variable may wake with no notification at all — these are ___ wakeups, and the predicate form of `wait` exists because of them.

   <details><summary>Answer</summary>

   Spurious wakeups. `wait(lock, pred)` rechecks the predicate after every wakeup, so a spurious one just loops back to sleep.

   </details>

5. <!-- q: open id="7590d294" -->
   In your own words: why is a data race worse than "thread B might read a stale value"?

   <details><summary>Answer</summary>

   Model answer: the standard makes the whole program's behaviour undefined — the compiler may optimise on the assumption races never happen, as Worked example 1 showed (exact total at -O2 by transformation, lost increments at -O0). It is not a value-level bug you can test for; it is a licence for the optimiser to rewrite your program.

   </details>

6. <!-- q: exact id="6409f30c" answer="42" -->
   `std::async(std::launch::async, [] { return 6 * 7; })` — what does `get()` return?

   <details><summary>Answer</summary>

   $42$ — verified, work launched explicitly asynchronous and collected by value.

   </details>

## Check your understanding: worked problems
<!-- bite: 0de163a2-9c00-4e82-aec0-b96f66441be1 -->

1. <!-- q: exact id="9e2231d8" answer="1000000" accept="1,000,000" -->
   Four threads × $250{,}000$ locked increments — what total must print, every run?

   <details><summary>Answer</summary>

   $1{,}000{,}000$ — the lock makes every read-modify-write serial, so the promise is kept. (Unsynchronised, the verified runs printed $\approx 360{,}000$.)

   </details>

2. <!-- q: exact id="71b6c55f" answer="42" -->
   The acquire/release handshake: thread A writes `data = 42` then release-stores `ready`; thread B acquire-loads and reads `data`. What must B see?

   <details><summary>Answer</summary>

   $42$, guaranteed by the release/acquire pairing — printed every verified run.

   </details>

3. <!-- q: exact id="958ccf30" answer="thread 2" -->
   Detach demo order: joined thread $1$ prints, then the detached thread $2$ prints during the sleep. What is the second line?

   <details><summary>Answer</summary>

   `thread 2` — detach let it run independently while `main` slept, exactly as verified.

   </details>

4. <!-- q: exact id="d5828e5f" answer="terminate" -->
   A `noexcept` function's body throws. The runtime calls ___.

   <details><summary>Answer</summary>

   `std::terminate` — no unwinding, no catch (also lesson 12's verified message).

   </details>

## Practice — independent task
<!-- bite: 80754353-08d3-4bee-8868-c38d36adda86 -->

In `menu/`, build each program yourself with `-pthread` and predict before running:

1. `race2.cpp` from Worked example 1 (build `-O0`). Run it three times; predict each total will be *below* $1{,}000{,}000$ and different. Then rebuild at `-O2` and explain whatever it prints.
2. `mutex.cpp` and `atomic.cpp` from Worked example 2. Predict `200000` from both before running; print `is_lock_free()` for `int` and for a big struct.
3. `condvar.cpp`: predict the consumer's $42$; then remove the predicate (bare `wait`) — run several times and say whether the answer can change.

**Done when** all three build and run, predictions matched in kind (racy totals vary, fixed totals exact), and you can point at the lost increments and at TSan's missing runtime on a machine without it.

## Tradeoffs, limits and extensions
<!-- bite: 8dd539c1-0ea5-4f20-8341-754507777221 -->

C++ concurrency is powerful and unguarded: the primitives are complete (threads, locks, atomics, a real memory model), and almost nothing connects the lock to its data or stops the race at compile time — Rust's ownership checks are the standing contrast. The practical defences are structural (`Guarded`, `jthread`, predicate waits), sanitizers in CI (TSan first), and message passing over shared mutation. Coroutines are a mechanism awaiting libraries, not yet a tool.

## Before moving on
<!-- bite: a048b250-f9b2-45ce-8902-080ad043f0dd -->

You can start threads safely, lock and atomise shared state, wait on predicates, publish with acquire/release, and find races with a sanitizer. The standards timeline and modules are next.

**Next:** [[languages/05-cpp/15-modern-cpp-and-modules|15 — Modern C++ and Modules]]. What each standard changed, the subset to write, and why headers persist.

## Related
<!-- bite: 33278389-cfcf-415f-afba-c7e432c9121a -->
- [[languages/05-cpp/04-classes-and-raii|Classes and RAII]] — what makes `lock_guard` work
- [[languages/03-rust/13-concurrency|Rust: Concurrency]] — the same primitives, statically checked
- [[languages/02-go/07-concurrency-patterns|Go: Concurrency Patterns]] — the dynamic-checking alternative
- [[os/fundamentals|OS Fundamentals]] — threads and scheduling underneath
- [[languages/05-cpp/index|C++ course map]]

## About this lesson
<!-- bite: 2b84c779-4ce6-439b-9a55-f744684174f0 -->

- **Run:** race at `-O0` printed $360411$, $318411$, $370906$ of $1{,}000{,}000$ promised (and exactly $1{,}000{,}000$ at `-O2` by optimisation); mutex and atomic versions printed $200000$ exactly (`is_lock_free` true for `int`); `jthread` stopped and joined by destruction; condition variable delivered $42$; `async` returned $42$; the handshake printed $42$. ThreadSanitizer could not run on the authoring machine (`ld: cannot find /usr/lib64/libtsan.so.2.0.0`) — the race was demonstrated by its lost increments instead. All with `g++ -std=c++20 -Wall -Wextra -Wpedantic -pthread`, g++ 16.2.1, 2026-12-26.
- **Level:** Advanced. **Covers:** Threads, the memory model that made them well-defined, and the fact that nothing here is checked.
