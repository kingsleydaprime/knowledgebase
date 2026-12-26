---
id: 6d81f961-8d30-44fc-a4d4-35400332ab7b
kind: interview-bank
---
# C++ Interview Questions: Errors, Threads and the Capstone

The end of the course: failure handled honestly at every layer — exceptions, threads, build — and the stocktake capstone whose every number was printed by the compiled programme. (ThreadSanitizer's runtime was absent on the authoring machine; where it appears, the lesson says so.)

## Errors

### Derived before base
<!-- q: interview id="1962cb2b" level="intermediate" hot="2" -->

`divide` throws `std::invalid_argument`. Handlers are written generic-first: `catch (const std::exception&)`, then `catch (const std::invalid_argument&)`. What prints for `divide(1, 0)` — and what must the order be?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The generic handler prints: handlers are tried top to bottom, first match wins, and `invalid_argument` *is* an `std::exception` — the specific handler below is unreachable.
- Correct order (verified): derived first — `invalid: division by zero` from the specific handler, then the happy path `2.5` with no handler machinery run at all.
- Catch by `const&` always: by value slices the exception and loses the derived `what()`.

**Follow-up:** Where does `catch (...)` go?

**Detail worth adding:** Last, always — it matches everything, including non-`std` throwables. And throw by value: `throw new MyError()` throws a *pointer* that leaks; the Java habit does not survive contact with RAII.

**Revise:** [[languages/05-cpp/12-exceptions-and-error-handling|12 — Exceptions and Error Handling]].

</details>

### Unwinding, watched
<!-- q: interview id="20176431" level="intermediate" hot="2" -->

Two RAII guards (outer, inner) print on construction and destruction; the inner function throws. What prints, in order?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `make outer`, `make inner`, `gone inner`, `gone outer`, `caught: boom` (verified) — destruction in exact reverse construction order, all before the handler runs.
- No cleanup code was written at the throw, the return, or the catch: scope exit itself released both guards. That is the RAII/exceptions coupling — invisible exit paths, automatic cleanup.
- The raw-pointer twin leaks on exactly this path (lesson 06's LeakSanitizer run): unwinding skips every manual `delete` that only the happy path reaches.

**Follow-up:** What if a destructor itself throws during this unwinding?

**Detail worth adding:** `std::terminate` — destructors are implicitly `noexcept`, and two exceptions in flight is unresolvable. Report cleanup failures from an explicit `close()`; swallow inside the destructor.

**Revise:** [[languages/05-cpp/12-exceptions-and-error-handling|12 — Exceptions and Error Handling]].

</details>

### The promise that terminates
<!-- q: interview id="cf43ae00" level="intermediate" hot="1" -->

A `noexcept` function throws anyway. Compile-time and run-time behaviour (observed)? And the second, quieter reason `noexcept` matters?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Compile time: `-Wterminate` warns `'throw' will always call 'terminate'`.
- Run time: `terminate called after throwing an instance of 'std::runtime_error'` with the `what()` text, then the programme ends — no unwinding, no catching (verified).
- The quieter effect: containers. `std::vector` uses your move constructor during reallocation only when it is `noexcept`; otherwise it copies to keep its strong guarantee — a silent performance loss (lesson 05).

**Follow-up:** Which functions must be no-throw regardless?

**Detail worth adding:** Destructors (implicitly), swaps, and moves. The three guarantees vocabulary: no-throw, strong (unchanged on failure — build in a temporary, then commit), basic (valid and leak-free, state may differ) as the floor.

**Revise:** [[languages/05-cpp/12-exceptions-and-error-handling|12 — Exceptions and Error Handling]].

</details>

### Expected, optional, exception
<!-- q: interview id="d8bcb023" level="intermediate" hot="1" -->

Assign each failure a mechanism: a config file missing a key; a search that finds nothing; refusing to open a network connection in a deep call stack; dividing by zero from a user-supplied divisor.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Missing key / routine parse failure: `std::expected<T, E>` — visible in the signature, caller must handle (verified demo: error enum for empty input, `value_or` fallback, `transform` staying error).
- Search finding nothing, nothing to explain: `std::optional` — absence as a value.
- Deep-stack environmental failure (connection refused): exceptions — the alternative is manual propagation through every frame, and unhandled exceptions terminate where ignored error codes do nothing.
- User-supplied zero divisor: an exception (`invalid_argument`) or an `expected` — but consistent. The one rule: pick one style per codebase; mixing makes callers unable to tell what to check. Constructors are the decisive case for exceptions: no return value exists to report through.

**Follow-up:** What does `-fno-exceptions` cost you?

**Detail worth adding:** `new` becomes null-returning (`nothrow`), `at()` and `stoi` lose their reporting channel, constructors cannot fail — hence two-phase init and factory functions returning `optional` in that world (games, embedded, LLVM).

**Revise:** [[languages/05-cpp/12-exceptions-and-error-handling|12 — Exceptions and Error Handling]].

</details>

## Threads

### The race, counted — and fixed twice
<!-- q: interview id="db2543a8" level="advanced" hot="2" -->

Four threads each do `for (i in 250000) ++shared;` on a plain `int`. What total arrives (built `-O0`)? Then the same count with a `lock_guard`, and with `std::atomic<int>::fetch_add`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Unsynchronised: roughly a third lands — verified runs printed $360411$, $318411$, $370906$ of $1{,}000{,}000$ promised. Each `++` is read-modify-write; colliding threads read the same value and both write it back incremented once.
- With `lock_guard` per increment: exactly $1{,}000{,}000$ every run (the 2-thread $100{,}000$ version printed $200000$) — serialised, correct, slow.
- With `fetch_add`: exactly $200000$ too — one indivisible instruction, no window to collide in, and `is_lock_free()` printed true for `int`.
- The `-O2` twist worth naming: the racy -O2 build printed exactly $1{,}000{,}000$ by optimising the loop into a register sum — the compiler exploiting the no-data-race assumption. A data race is undefined behaviour, not a stale read.

**Follow-up:** Why is the atomic not simply always right?

**Detail worth adding:** Atomics cover single values; multi-field invariants still need a lock (or a `Guarded<T>` bundling mutex with data). And the mutex-data link in C++ is convention only — Rust puts the data inside `Mutex<T>` so the compiler enforces it.

**Revise:** [[languages/05-cpp/14-concurrency|14 — Concurrency]].

</details>

### Joined by destruction
<!-- q: interview id="37d3be66" level="intermediate" hot="1" -->

A `std::thread` goes out of scope unjoined and undetached. Then: what does `std::jthread` with a `stop_token` change?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `std::terminate` in the destructor — immediate crash by design; both implicit alternatives (join, detach) were judged worse.
- `jthread` requests stop and joins on destruction — verified: the loop reported itself stopped, and `joined by destruction` printed after the scope, with no manual join written.
- Detach is the deliberate forget: verified printing its thread line independently during a sleep in `main`. Plain threads are OS threads (~8MB of stack each): tens fine, tens of thousands not.

**Follow-up:** What does `hardware_concurrency()` guarantee?

**Detail worth adding:** Nothing — it is a hint and may return $0$ (the verified demo only asserted $> 0$). Size thread pools by measurement, not by that number.

**Revise:** [[languages/05-cpp/14-concurrency|14 — Concurrency]].

</details>

### Predicate waits and published data
<!-- q: interview id="80231eea" level="advanced" hot="1" -->

A consumer waits on a condition variable for a queued task. Why the predicate form? And in the flag handshake, what makes a plain `int data = 42` visible to the other thread?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Spurious wakeups: `wait` may return with no notification and no condition true. The predicate form `wait(lock, pred)` rechecks after every wakeup — verified delivering the queued $42$ exactly once.
- The handshake: release-store on `ready` makes everything before it visible; acquire-load on the spinning side keeps the `data` read after it — printed $42$ every verified run. Default `seq_cst` needs no proof; `relaxed` publishes nothing and is for unsynchronised counters only.
- `unique_lock`, not `lock_guard`, because `wait` must unlock and relock.

**Follow-up:** How do you *find* races like these in CI?

**Detail worth adding:** ThreadSanitizer (`-fsanitize=thread`) — dynamic detection with both stacks, separate job (incompatible with ASan). Honest caveat from the course: the authoring machine lacked `libtsan.so`, so the race was demonstrated by its lost increments instead; install the runtime and let it name the stacks.

**Revise:** [[languages/05-cpp/14-concurrency|14 — Concurrency]].

</details>

## The capstone

### Defend the stocktake report
<!-- q: interview id="baed242b" level="intermediate" hot="2" -->

The finished programme prints: items `apples 74`, `bread 37`; days `15 16 16 20 21 23`; `fit: intercept 12.6000 slope 1.6857`; `day 7 prediction 24.4000 (extrapolation)`. Defend every number in sixty seconds.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Items: apples $10+12+9+14+13+16 = 74$; bread $5+4+7+6+8+7 = 37$; grand total $111$.
- Days by adding each day's two lines: $15, 16, 16, 20, 21, 23$ — same $111$: two routes, one total, the cross-check.
- Fit from the four sums ($\sum x = 21$, $\sum y = 111$, $\sum x^2 = 91$, $\sum xy = 418$): slope $\frac{177}{105} = \frac{59}{35} \approx 1.6857$, intercept $\frac{63}{5} = 12.6$ — computed independently in exact fractions before the code ran, printed `12.6000`/`1.6857`.
- Day $7$: $\frac{122}{5} = 24.4$, flagged `(extrapolation)` in the same line because days $1$–$6$ are all the data there is.

**Follow-up:** What breaks first if a fixture line is edited?

**Detail worth adding:** The Capstone 2 test asserts (`totals.at("apples") == 22` on the small input, totals on the fixture) fail before the report's numbers are quoted anywhere — the asserts are the alarm, the fractions are the explanation, residuals summing to zero ($\frac{25+1-58+23-1+10}{35}$) are the free check that the fit itself is wired right.

**Revise:** [[languages/05-cpp/19-capstone-3-trend-fit-and-report|19 — Capstone 3: Trend Fit and Report]].

</details>

### The shape that pays off
<!-- q: interview id="2777321c" level="intermediate" hot="1" -->

Why is the capstone split header / library / thin `main` / tests, instead of one growing file? What does each layer buy in Capstones 2 and 3 specifically?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The header contract (`Sale`, `Fit`, four functions) lets Capstone 2's aggregations and Capstone 3's fit be added without touching `main`'s shape — the payoff the shape was bought for.
- The library target is what the tests link: parser refusal (bad line throws by number), aggregation asserts via `.at(...)` (throwing on a missing key instead of defaulting), and the two-point fit assert within $10^{-9}$ all run without the app.
- `main` stays a reader/printer: open failure and parse failure both exit $1$ with named messages; everything quotable lives below it.

**Follow-up:** Where does the CMake `PUBLIC` include path earn its keep here?

**Detail worth adding:** `core`'s `PUBLIC` include directory and `cxx_std_20` propagate to both `stocktake` and `core_tests` — neither repeats a word, and changing the standard is a one-line edit. That is lesson 16's target-based point, cashed in a real project.

**Revise:** [[languages/05-cpp/17-capstone-1-the-tool-and-its-shape|17 — Capstone 1: The Tool and Its Shape]].

</details>

### The lookup that must not insert
<!-- q: interview id="d5ae2bd6" level="beginner" hot="1" -->

In Capstone 2's aggregation, `totals[s.item] += s.count` is deliberate, but a later `totals["toiletries"]` read would be a bug. Distinguish the two uses, and name the lookup trio.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Accumulation *wants* creation: first sight of an item needs a $0$ entry to add into — `operator[]`'s insert is the job there.
- A read wants no mutation: `find` (iterator or `end()`), `contains` (bool), `at` (throws) — verified printing `0` for a missing key with the size unchanged, where `operator[]` grew it.
- The tests use `.at(...)` for the same reason: a dropped key fails loudly instead of comparing against a phantom $0$.

**Follow-up:** What prints for the fixture's items iteration order, and why?

**Detail worth adding:** `apples` before `bread` — `std::map` is a sorted tree, so reports come out alphabetical for free; `unordered_map` iteration order is the hash's opinion, unsuitable for a report a human reads.

**Revise:** [[languages/05-cpp/18-capstone-2-aggregation-and-lookup|18 — Capstone 2: Aggregation and Lookup]].

</details>

### Standards, stamps and the subset
<!-- q: interview id="c3107b82" level="beginner" hot="1" -->

A snippet online uses structured bindings and fails on your build. First diagnostic? Then recite the subset rules that matter most, with their lesson numbers.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The stamp: `__cplusplus` under `-std=c++17/20/23` printed `201703L`/`202002L`/`202302L` (verified) — structured bindings are C++17, so a C++14 default build refuses them before any code question arises.
- The subset: RAII for every resource (04); `make_unique` default, `shared_ptr` only for genuine sharing (06); containers over raw arrays (10); `const&` observance with `const` methods (03); `override` always (07); `enum class`, `nullptr`, `[[nodiscard]]` (15); rule of zero (05); algorithm over loop (11); `exceptions` for the exceptional, `expected` for the expected (12).
- Enforcement is tooling, not vigilance: warnings as errors, sanitizers per fault class, `clang-tidy` modernize checks (16 — tidy itself not installed on the authoring machine, labelled there).

**Follow-up:** One formatting tool that ends style arguments?

**Detail worth adding:** `clang-format` with a committed config — the `gofmt` role, decided later and less completely. Modules (15) are the unfinished item: the two-file build verified printing $25$, `import std` refused for a missing artefact on g++ 16.

**Revise:** [[languages/05-cpp/15-modern-cpp-and-modules|15 — Modern C++ and Modules]].

</details>
