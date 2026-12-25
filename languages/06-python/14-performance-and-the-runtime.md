---
id: c62720d1-af8e-44ca-8cf6-1df3388e1035
---

# Performance and the Runtime

**The runtime is the program that runs your Python — usually CPython, a bytecode virtual machine — and performance work means measuring where its time goes before changing anything.**

## Before you start
<!-- bite: f8563528-3a6c-4d46-ab77-790ec5199078 -->

You should be able to reach for a `set` and a `deque` and say what each costs from [[languages/06-python/03-built-in-types-and-collections|03 — Built-in Types and Collections]], stream a sequence lazily from [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]], overlap waits with a thread pool from [[languages/06-python/12-concurrency-and-the-gil|12 — Concurrency and the GIL]], and have a test suite worth refactoring against from [[languages/06-python/13-testing-and-tooling|13 — Testing and Tooling]].

After this lesson you will be able to:

1. Read what CPython does with a line of code — parse, compile to bytecode, interpret — and quote its actual 3.14 bytecode for `x + 1`.
2. Profile before touching anything, naming the function or line that owns the time from `cProfile` output you captured.
3. Apply the order — fix the algorithm, fix the I/O, then built-ins, cache, vectorise — measuring between stages, with each stage's numbers from a run.
4. Say which speed tools were measured here (set lookups, threaded waits, NumPy through uv) and which are reported only (PyPy, Cython, a free-threaded build).

## What performance and the runtime are
<!-- bite: e4661188-70cb-4615-b730-2f57db61e12f -->

[[languages/06-python/13-testing-and-tooling|Lesson 13]] made the code safe to change. What is the first change anyone reaches for once change feels safe? "Make it faster" — applied, usually, to whichever function the author remembers writing. The runtime is the machinery underneath that instinct: the program that actually executes your Python, for most people CPython. Python is known for being slower than languages like Go or C, and the first half of this lesson shows why, in costs you can inspect. The second half is the discipline that keeps the why useful: measure where a program is slow, fix in an order that respects where time usually hides, and measure again after every stage.

## Think of it like this
<!-- bite: f5a63793-d6ed-47c6-a831-050855dc4799 -->

Think of a busy restaurant kitchen on a Friday night. When tickets pile up, the bad move is buying a faster knife for whoever happens to be holding one. The useful questions come in order: is the menu itself forcing a hundred tiny orders through one pass (the algorithm)? Are the cooks standing idle waiting for deliveries (the I/O)? Only then: better knives (built-ins and caching), or a machine that chops a hundred kilos at once (vectorisation)?

**Where the analogy stops working.** A kitchen's queues are visible; a program's are not obvious at all — the function you remember writing is routinely innocent, and the innocent-looking line is the one eating the seconds. That invisibility is why the restaurant's order is run from measurements here, with `cProfile` as the pass printer, not from memory.

## Where we stopped
<!-- bite: 7ba706e1-0be1-415b-ae3b-04f5b2e1e79e -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/13-testing-and-tooling|lesson 13]], ending with `sign_words.py`, `inventory.py`, `email_sender.py`, `signup.py`, their four files under `tests/`, and a suite of $13$ tests passing. Nothing in the folder has ever been timed except [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s two experiments. This lesson adds five scripts: one that inspects the runtime itself, one per stage of the ordered list, and one that turns to NumPy for the last stage.

## Terms used in this lesson
<!-- bite: 77c79758-4adf-4fb7-8d6c-9ac102d98199 -->

1. **Runtime**: The program that runs your code. For most Python programs it is CPython: source is parsed to an AST (abstract syntax tree), compiled to bytecode, and the bytecode is executed on a stack-based virtual machine (VM).
2. **Bytecode and `.pyc`**: The compiled instruction stream. It is cached in `__pycache__/*.pyc` so the next run skips parsing and compiling — it does not skip execution.
3. **Heap object and refcount**: Every Python value is a heap-allocated object carrying a reference count and a type pointer. An `int` like $0$ occupies $28$ bytes here, where a C int is $4$ bytes in a register.
4. **Dispatch**: Finding, at runtime, which operation a symbol means — `a + b` must check both types and locate an `__add__` every single time it executes.
## Terms used in this lesson: the fixes
<!-- bite: 89d2bb98-8872-4874-98be-05ae79b97da1 -->

5. **Profile**: A measured breakdown of where time went — per function with `cProfile`, per line with `line_profiler`, per allocation with `memray`. A profile is evidence; a guess about hot code is not.
6. **Vectorise**: Replacing a Python-level loop over elements with one library call over a whole array — NumPy or Polars — so one C loop does the work the interpreter would otherwise do element by element.
7. **`functools.cache`**: A decorator that memoises a function's results by argument. Repeated calls with the same argument return the stored answer; the body runs once per distinct argument.
8. **`__slots__`**: A class declaration listing its attributes so instances carry no per-instance `__dict__`. Measured below at $48$ bytes against a dict-carrying twin's $139$ average.
9. **JIT and PyPy**: JIT means just-in-time compilation to machine code at runtime. PyPy is an alternative Python interpreter built around a JIT — reported faster on pure-Python work, not run in this lesson.

## What CPython does with your code
<!-- bite: 2aee2349-437c-49d6-8ec7-e1fc7482009e -->

1. **Parse** source into an AST
2. **Compile** to **bytecode** — cached in `__pycache__/*.pyc`
3. **Execute** the bytecode on a stack-based virtual machine

**The `.pyc` cache saves parsing, not execution.** Python is not "compiled" in the sense C is; the bytecode is still interpreted every run. The interpreter then spends its life decoding each instruction, dispatching it, and shuffling the stack — that per-instruction overhead is the tax every later section is about reducing, usually by arranging for fewer interpreter steps rather than faster ones.

## Why it's slow
<!-- bite: 56c25995-1626-4a7b-b8d2-4f94b298fbb2 -->

Four costs, and they're inherent to the design rather than fixable bugs:

**Everything is a heap object.** A C `int` is 4 bytes in a register. A Python `int` is a heap-allocated object with a refcount, a type pointer and arbitrary precision — **28+ bytes**, reached through a pointer. A list of a million ints is a million objects and a million pointer dereferences, which destroys cache locality → [[computer-architecture/10-caches-in-depth|caches]].

**Dynamic dispatch on every operation.** `a + b` must check both types at runtime and find the right `__add__`. The compiler cannot specialise it, because the types could be anything.

**Attribute lookup is a dict lookup.** `obj.method()` searches the instance dict, then the class, then the MRO (method resolution order).

**Interpreter overhead per bytecode** — decode, dispatch, manipulate the stack.

## Why it's slow: what the four costs add up to
<!-- bite: b9bbd536-6199-478e-96f8-1baa6e79165a -->

Together: **10–100× slower than C for tight numeric loops.** That range is the commonly reported figure for this shape of workload; no C benchmark was run for this lesson, so treat it as the reported weather, not a measurement. For I/O-bound work, ~0×, because you're waiting on the network either way — [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s waiting overlap is the same fact from the other side.

## Measure first
<!-- bite: f0c88b10-2496-4348-8983-64e85067169a -->

**The overwhelmingly common mistake is optimising the wrong thing.** Python's runtime characteristics are unintuitive enough that guessing is worse than useless. The manual stopwatch, complete as a shape — `start` and the timed body stand for yours:

```python
import time

start = time.perf_counter()          # ✓ monotonic; NOT time.time()
# ... the work being timed ...
print(f"{time.perf_counter() - start:.3f}s")
```

`perf_counter` is monotonic — it measures elapsed time and cannot jump backwards when the wall clock is corrected, which is all a benchmark ever asks of a clock.

## Measure first: the tools, in order
<!-- bite: 3250eb5f-bb35-4e89-894d-fcf0d2ba18f6 -->

```bash
python -m cProfile -s cumtime script.py | head -30    # where the time goes
pip install line_profiler && kernprof -l -v script.py # per-LINE, on a @profile function
pip install memray && memray run script.py            # memory
python -m timeit -s "setup" "statement"               # micro-benchmarks, done right
```

Of these, only `cProfile` and `timeit` forms were run for this lesson — `line_profiler` and `memray` are named here as the labelled next tools, not installed or run in the verification environment. A real `timeit` run, captured here for scale: `python3 -m timeit -s "items=list(range(1000))" "[x*x for x in items]"` reported `5000 loops, best of 5: 65.2 usec per loop` on this machine. Your number will differ; the loop count and best-of reporting are the shape to copy.

**Profile before changing anything, and measure after.** "It should be faster" is a hypothesis → [[computer-architecture/13-performance|performance method]].

**Done when** you can name which of the four commands answers "which function", which answers "which line", and which answers "how much memory" — and which two of the four this lesson has not run for you.

## The ordered list
<!-- bite: 2c200429-2232-437b-bf81-4e271201f4ee -->

Fix the algorithm, then the I/O, then reach for built-ins, caching and vectorisation — measuring between each stage, because each fix changes what the next profile will say. The stages below are worked in that order, and each one is measured where it claims a number.

## The ordered list: stage 1, fix the algorithm
<!-- bite: 511d7c34-8bf3-4cbd-8a2e-f8b663744bf9 -->

An $O(n^2)$ loop is not rescued by a faster language. `x in list` inside a loop → use a `set`. Repeated `list.pop(0)` → use `deque`. **This is where the big wins are and it's language-independent** → [[dsa/index|DSA]]. Worked example 2 measures the set swap on $5{,}000$ lookups whose hits all sit at the far end of the list — the placement that costs a scan the most and a set nothing.

**Done when** you can say, for a nested loop in your own code, what the outer structure is and what replaces it at stage 1.

## The ordered list: stage 2, fix the I/O
<!-- bite: b722d5be-5df6-4e13-adec-47311cb0216e -->

Most "slow Python" in real systems is N+1 queries, an unindexed column, or serial network calls that should be concurrent → [[databases/12-b-trees-and-indexes-1/index|indexes]], [[languages/06-python/12-concurrency-and-the-gil|concurrency]]. **Check this before touching the code.** Worked example 3 stages the serial-calls half with a simulated fetch — a sleep standing in for the wait, labelled as such — because the fix (overlap the waits) is the same shape [[languages/06-python/12-concurrency-and-the-gil|lesson 12]] measured, and here it takes its place in the order: after the algorithm, before any cleverness with the code itself.

## The ordered list: stage 3, use the right built-ins
<!-- bite: 485fae14-5208-42cc-81a8-3bcf3d2582af -->

Built-ins run in C. The interpreter loop is the expensive part, so **the goal is fewer Python-level operations**. Worked example 4 measures the three classic swaps on this machine, and one of them does not do what the folklore says — read its output before trusting any of the three:

```python
"".join(pieces)                       # not += in a loop
[x * x for x in items]                # not append in a loop
local_func = self.method              # hoist lookups out of hot loops
```

Fragments, `pieces` and `items` standing for yours — the complete, timed versions are worked example 4. The hoist line is the same idea in miniature: a bound method fetched once into a local variable turns a dict-and-class search per call into a local load.

## The ordered list: stage 4, cache
<!-- bite: 841ca955-5c2a-4493-9e43-15d6d6e2616c -->

```python
import functools


@functools.cache
def expensive(n):
    ...
```

Free, if the arguments are hashable and the input space is bounded. Worked example 4 ends by counting it: twenty identical calls, body run twenty times plain and once cached. The caution is the mirror of the win — an unbounded cache on a long-running process is held memory, and §7 of [[languages/06-python/07-decorators-and-context-managers|lesson 07]] picked `@lru_cache(maxsize=...)` for exactly that case.

## The ordered list: stage 5, move the hot loop out of Python
<!-- bite: b458bb22-5df6-4e13-adec-47311cb0216e -->

This is the real answer for numeric work, and it's the ecosystem's whole strategy:

- **NumPy / Polars** — vectorise. One array operation, one C loop, no interpreter overhead per element. It also releases the GIL. The size of the win is measured in worked example 5 — including the case where it nearly vanishes.
- **Cython** — annotate Python with C types, compile. Reported, not run here.
- **PyO3 / Rust** or a C extension — write the kernel in a fast language and call it → [[languages/03-rust/index|Rust]]. Reported, not run here.
- **Numba** — JIT-compile numeric functions with a decorator. Reported, not run here.

## The ordered list: stage 5, the conversion is part of the cost
<!-- bite: 585698c2-6c49-4e35-ae07-4d536c384d16 -->

**The vectorisation shift is the mental one:**

```python
result = [a[i] * b[i] for i in range(len(a))]     # 1M interpreter iterations
result = a * b                                     # NumPy: one C loop
```

Fragments — `a` and `b` are NumPy arrays in the second line, lists in the first, and that difference is the stage's hidden cost: if your data arrives as Python lists and is used once, converting it is charged to the same ledger. Worked example 5 times both the array-already-made case and the convert-every-run case, and the two numbers differ by a factor of about thirty. Measure at the boundary your real program has, not the convenient one.

## The ordered list: stage 6, change the interpreter
<!-- bite: dd132478-1aea-4e41-91cd-d1680ba6a968 -->

**PyPy** is a JIT and often several times faster on pure-Python workloads — but C-extension compatibility is imperfect, so it rarely suits the scientific stack. Reported, not run here: no PyPy was used to verify this lesson, and the "several times" is the literature's figure, not a measurement.

**CPython is getting faster on its own.** 3.11 was ~25% faster than 3.10 (specialising adaptive interpreter, PEP 659), 3.12 continued it, 3.13 added an experimental JIT. **Upgrading Python is the cheapest optimisation available** and people forget it exists. Those version figures are likewise reported from their release notes; the timings in this lesson are absolute seconds on 3.14.10 here, and comparing them against older versions is a run you can do yourself with worked example 2.

## Memory
<!-- bite: dfaaefde-c0c4-437f-930f-c327c9e90247 -->

```python
import sys

sys.getsizeof([])          # 56 bytes, empty
sys.getsizeof(0)           # 28 bytes for an int
```

Both lines verified on 3.14.10 here. Practical reductions start with the class shape:

```python
from dataclasses import dataclass


@dataclass(slots=True)     # no per-instance __dict__: less memory, faster attributes
class Point:
    x: float
    y: float
```

**`__slots__` is the biggest easy win** when you have many instances of a small class — it removes the per-instance dictionary. How big, measured, is worked example 1's second half — including the trap that a shallow `sys.getsizeof` on the instance alone reports both shapes as $48$ bytes because it does not count the dict.

## Memory: generators, arrays, and the cycle collector
<!-- bite: d383a526-69e7-44b2-8549-37c2847d4737 -->

Then: **generators** instead of lists for large sequences → [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]]; `array` or NumPy instead of a list of numbers; process in chunks.

**Reference cycles need the cycle collector**, which runs periodically and can cause latency spikes in large heaps. `gc.freeze()` after startup helps, and `gc.disable()` is occasionally correct in short-lived processes — but only with measurement. Both gc claims are reported practice, not measured in this lesson; if you reach for either, the profile that justifies it is your deliverable.

## Know when not to bother
<!-- bite: 443b8c09-7e04-46da-ac90-08aae9b6b4ff -->

**Python's slowness is irrelevant to most programs you'll write.** A script that runs for 2 seconds instead of 0.1 is fine. An API endpoint spending 200 ms in the database and 5 ms in Python is a database problem.

**Optimise when there's a number and a target** — a p99 latency, a batch window, a cost line. Otherwise you're trading readability, which is the thing you chose Python for, against a benefit nobody asked for. Note the units in that paragraph: milliseconds and seconds, measured — the whole lesson in one warning.

## Worked example 1: the runtime, inspected
<!-- bite: eed8aa70-55a7-4532-9ccc-c522632a12d9 -->

Save as `runtime_sizes.py` in `python-course/` and run it. Predict the empty-list and int sizes before you run:

```python
import dis
import sys


def total_size(obj):
    size = sys.getsizeof(obj)
    extra = getattr(obj, "__dict__", None)
    if extra is not None:
        size += sys.getsizeof(extra)
    return size


class SlottedPoint:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y


class DictPoint:
    def __init__(self, x, y):
        self.x, self.y = x, y


if __name__ == "__main__":
    print("lambda x: x + 1, disassembled:")
    dis.dis(lambda x: x + 1)
    print("empty list:", sys.getsizeof([]), "bytes")
    print("int 0:", sys.getsizeof(0), "bytes")
    slotted_total = sum(total_size(SlottedPoint(float(i), float(i))) for i in range(1000))
    dict_total = sum(total_size(DictPoint(float(i), float(i))) for i in range(1000))
    print(f"average slotted point, dict included: {slotted_total / 1000:.0f} bytes")
    print(f"average dict point, dict included:    {dict_total / 1000:.0f} bytes")
```

Verified on Python 3.14.10 here. **This corrects the bytecode quoted in earlier sketches of this lesson**: the lambda now disassembles to `RESUME`, `LOAD_FAST_BORROW x`, `LOAD_SMALL_INT 1`, `BINARY_OP +`, `RETURN_VALUE` — small integers are a dedicated instruction on 3.14, not a generic constant load — and the leading line number is simply where the lambda sits in the file. The sizes are exact: empty list $56$ bytes, int $0$ is $28$ bytes. The averages cost one division each: $48000 / 1000 = 48$ bytes slotted, and the dict total over $1000$ instances averages $139$ bytes with its dict counted — shallow `getsizeof` alone would have reported both classes at $48$ and hidden the entire difference inside the uncounted dicts. That is a measured $139 - 48 = 91$ bytes per instance saved by `__slots__` at this shape, roughly a third of the dict-carrying total.

**Done when** you can explain why the shallow size lied, and reproduce the $56$, $28$, $48$ and $139$ from your own run.

## Worked example 2: fix the algorithm first
<!-- bite: 11d856c9-b924-46ff-b86f-4e076605bf5b -->

Save as `algorithm_first.py` in `python-course/` and run it:

```python
import time


def check_with_list(catalogue, orders):
    found = 0
    for order in orders:
        if order in catalogue:      # scans the list from the front, every time
            found += 1
    return found


def check_with_set(catalogue, orders):
    stock = set(catalogue)
    found = 0
    for order in orders:
        if order in stock:          # one hash probe, not a scan
            found += 1
    return found


def timed(label, run):
    start = time.perf_counter()
    result = run()
    print(f"{label}: {time.perf_counter() - start:.4f}s -> {result} found")
    return result


if __name__ == "__main__":
    catalogue = list(range(5000))
    orders = list(range(4999, -1, -1))   # every hit is at the far end of the list
    list_result = timed("list scan ", lambda: check_with_list(catalogue, orders))
    set_result = timed("set probe ", lambda: check_with_set(catalogue, orders))
    print("same answer:", list_result == set_result)
```

One run here: list scan $0.2188$s, set probe $0.0012$s, both finding $5000$. The ratio is the lesson: $0.2188 / 0.0012 \approx 182$ times faster for the identical answer, because the set version pays one modelled hash probe per lookup where the list version pays a scan averaging $2{,}500$ comparisons (the hits were placed at the far end on purpose — that is the worst case a catalogue lookup actually meets).

## Worked example 2: what cProfile points at
<!-- bite: dc74e582-b5bf-408d-aeb9-2c0970f805ed -->

Before fixing anything, profile the slow version's script:

```bash
python3 -m cProfile -s cumtime algorithm_first.py | head -30
```

Captured here (times are the snapshot's; the call counts and ordering are the evidence):

```text
         16 function calls in 0.199 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.197    0.197    0.197    0.197 algorithm_first.py:4(check_with_list)
        1    0.001    0.001    0.001    0.001 algorithm_first.py:12(check_with_set)
```

`check_with_list` owns $0.197$s of the $0.199$s total — the profile names the stage-1 fix before you have theorised about it, and names its line number. That is the ordered list working as advertised: profile first, algorithm stage discovered, fix applied, timing printed by the program itself to confirm.

**Done when** your own `cProfile` run lists `check_with_list` above `check_with_set` by cumulative time, and you can say which column you read and why that column and not `ncalls`.

## Worked example 3: fix the waiting second
<!-- bite: 4ecebedf-2039-4f37-a5a6-7da530d5159f -->

Save as `fetch_waiting.py` in `python-course/` and run it. The sleep is a labelled simulation — it stands in for a network or database wait, exactly as in [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s worked example 2, and no socket is opened:

```python
import time
from concurrent.futures import ThreadPoolExecutor


def fetch(order_id):
    time.sleep(0.05)                 # simulated wait: stands in for a network/DB call
    return order_id * 2


def timed(label, run):
    start = time.perf_counter()
    result = run()
    print(f"{label}: {time.perf_counter() - start:.3f}s -> {result}")
    return result


if __name__ == "__main__":
    orders = [1, 2, 3, 4, 5, 6, 7, 8]
    sequential = timed("one at a time ", lambda: [fetch(x) for x in orders])
    threaded = timed("8 threads     ", lambda: list(ThreadPoolExecutor(8).map(fetch, orders)))
    print("same answers:", sequential == threaded)
```

One run here: $0.401$s one at a time against $0.056$s in eight threads, answers identical. Stage 2's claim is precisely this shape — the work was waiting, so overlapping the waits divides the time by the overlap, and no amount of stage-3 cleverness inside `fetch` could have done that.

**Done when** your sequential time is about $8 \times 0.05$s and your threaded time is about $0.05$s, and you can say why the fix belongs to stage 2 and not stage 1.

## Worked example 4: built-ins and the cache, timed honestly
<!-- bite: 9ac5bdb2-9c09-4a1e-b5a8-1ed1b5ba28b6 -->

Save as `builtin_speed.py` in `python-course/` and run it. Each contender is timed best-of-five by the same `best` helper, so the comparisons are like for like:

```python
import functools
import time


class Price:
    def __init__(self, price):
        self.price = price


def best(label, run, reps=5):
    fastest = None
    result = None
    for _ in range(reps):
        start = time.perf_counter()
        result = run()
        elapsed = time.perf_counter() - start
        fastest = elapsed if fastest is None else min(fastest, elapsed)
    print(f"{label}: {fastest:.4f}s")
    return result


def join_pieces(pieces):
    return "".join(pieces)


def plus_pieces(pieces):
    text = ""
    for piece in pieces:
        text += piece
    return text


def append_squares(numbers):
    out = []
    for x in numbers:
        out.append(x * x)
    return out


def comprehend_squares(numbers):
    return [x * x for x in numbers]


def explicit_sum(prices):
    total = 0.0
    for item in prices:
        total += item.price
    return total


def genexp_sum(prices):
    return sum(item.price for item in prices)


def plain_square_sum(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


if __name__ == "__main__":
    pieces = ["abc"] * 50_000
    joined = best("join              ", lambda: join_pieces(pieces))
    plus = best("+= in a loop      ", lambda: plus_pieces(pieces))
    print("join and += agree:", joined == plus, "length:", len(joined))

    numbers = list(range(100_000))
    appended = best("append in a loop  ", lambda: append_squares(numbers))
    comprehended = best("list comprehension", lambda: comprehend_squares(numbers))
    print("append and comprehension agree:", appended == comprehended)

    prices = [Price(float(i % 97)) for i in range(100_000)]
    explicit = best("explicit sum loop ", lambda: explicit_sum(prices))
    genexp = best("sum of a genexp   ", lambda: genexp_sum(prices))
    print("the two sums agree:", explicit == genexp)

    calls = [0]


    def counted(n):
        calls[0] += 1
        return plain_square_sum(n)


    cached = functools.cache(counted)
    for _ in range(20):
        counted(100_000)
    plain_calls = calls[0]
    calls[0] = 0
    for _ in range(20):
        cached(100_000)
    print(f"20 repeated calls: plain body runs {plain_calls} times, cached body runs {calls[0]} times")
    print("cached info:", cached.cache_info())
```

One run here (best of five each): join $0.0014$s against `+=` at $0.0093$s; comprehension $0.0051$s against append-in-a-loop $0.0072$s; and then the correction this worked example exists to make — **explicit sum loop $0.0045$s against `sum(...)` of a generator expression $0.0052$s**. The folklore line "`sum(x.price for x in items)` runs as a C-level loop" is wrong in the way that matters: `sum` itself is a C loop, but a generator expression is Python code that runs once per element to *produce* each value, so for attribute access the genexp version measured slightly *slower* than the explicit loop, here and on reruns. The cache counts are exact: $20$ plain body runs, $1$ cached, `hits=19, misses=1`.

**Done when** your run shows join under $+=$ and comprehension under append, and you can state the genexp result either way it lands on your machine — with the reason, not just the winner.

## Worked example 5: vectorise, and pay for the conversion
<!-- bite: ce8a9d82-f829-41ab-911b-3689e680da73 -->

Save as `vectorise_scores.py` in `python-course/`. NumPy is not in the standard library, so run it the way the course's labs are run — ephemerally, with the package supplied for this one command (equivalently, add it to your project's environment first):

```bash
uv run --no-project --with numpy python3 vectorise_scores.py
```

```python
import time

import numpy as np


def best(label, run, reps=5):
    fastest = None
    result = None
    for _ in range(reps):
        start = time.perf_counter()
        result = run()
        elapsed = time.perf_counter() - start
        fastest = elapsed if fastest is None else min(fastest, elapsed)
    print(f"{label}: {fastest:.4f}s")
    return result


if __name__ == "__main__":
    scores = list(range(1_000_000))

    python_result = best("python sum of squares        ", lambda: sum(x * x for x in scores))

    array = np.array(scores, dtype=np.int64)
    numpy_result = best("numpy, array already made    ", lambda: int(np.sum(array * array)))
    incl_result = best("numpy, convert every run   ", lambda: int(np.sum(np.square(np.array(scores, dtype=np.int64)))))

    print("all three agree:", python_result == numpy_result == incl_result)
    print("python result:", python_result)
```

Verified here with NumPy 2.5.5 on Python 3.14.10: Python $0.0985$s, NumPy with the array already made $0.0018$s, NumPy converting the list fresh every run $0.0605$s — all three agreeing on $333332833333500000$. Two ratios, one worked division each: pre-made, $0.0985 / 0.0018 \approx 55$ times faster; converting every run, $0.0985 / 0.0605 \approx 1.6$ times. The unqualified "vectorising is often 10–100×" survives only in the first of those numbers. The second is the one a one-shot script over list-shaped data actually lives in, and it is still a win — just not the headline. If your data is already arrays, or the same array is operated on repeatedly, the conversion is paid once and the large ratio is the honest one.

**Done when** your run shows both NumPy lines under the Python line, the pre-made line under the converting line, and you can say which line describes your own data's shape.

## Seeing the stages measured
<!-- bite: 3c8f1b50-c2ce-43cc-ad31-a6fb43a1e9f4 -->

Stages 1 and 2, drawn from a fresh measurement: the diagram script re-times the list-against-set lookups and the sequential-against-threaded fetches, asserts both orderings, then draws each pair scaled to its own slower bar with the seconds labelled. Stage 3's neighbours in the order — built-ins, cache and the NumPy conversion pair — are measured in their worked examples above, not re-drawn here, because the drawing script runs on the standard library alone.

![Stage bars measured on this machine: stage 1 list bar long against a set bar too small to see with seconds labelled, stage 2 one-at-a-time bar long against an eight threads bar about a seventh of it, each pair scaled to its own slower bar](images/py-stage-bars.svg)

## The Python in this lesson
<!-- bite: 6e7fed98-8e6a-432e-bdf4-240d19962f3a -->

1. **Parse, compile, interpret**: Source to AST to bytecode (cached in `__pycache__/*.pyc`, saving the parse only), then a stack VM executes the bytecode. On 3.14, `x + 1` disassembles through `LOAD_FAST_BORROW` and `LOAD_SMALL_INT`.
2. **`time.perf_counter()`**: The monotonic stopwatch for every timing printed here. `time.time()` is wall-clock and can jump; never benchmark with it.
3. **`python -m cProfile -s cumtime script.py`**: Per-function cumulative time, sorted descending. The worked example 2 capture put `check_with_list` at $0.197$s of $0.199$s.
## The Python in this lesson: the measured swaps
<!-- bite: 9d945db3-963b-4dda-8164-76cdd3a270a8 -->

4. **Stage swaps, measured**: `in list` to `in set` ($0.2188$s to $0.0012$s here), serial waits to a thread pool ($0.401$s to $0.056$s), `+=` to `"".join` ($0.0093$s to $0.0014$s), append loop to comprehension ($0.0072$s to $0.0051$s) — and `sum(genexp)` *not* beating an explicit loop ($0.0052$s against $0.0045$s), the folklore corrected by its own measurement.
5. **`functools.cache`**: Memoisation by argument; here $20$ calls became $1$ body run and $19$ hits. Hashable arguments and a bounded input space, or the cache is a memory leak.
6. **`__slots__` and `sys.getsizeof`**: Slots remove the per-instance dict — $48$ bytes average against $139$ counting dicts, where shallow `getsizeof` alone reports both at $48$. NumPy vectorisation is the same shape of win at array scale: pre-made arrays $\approx 55\times$ here, conversion included $\approx 1.6\times$.

## Common pitfalls and traps
<!-- bite: 1b5344e5-3a59-47c0-8d40-b6986a966b02 -->

1. **Optimising the guessed function.** The profile routinely acquits the function you remember writing. `cProfile` first, change second — worked example 2's capture had one function owning $0.197$s of $0.199$s and it was not a close call.
2. **Faster language, same $O(n^2)$.** `x in list` inside a loop stays quadratic in any language that scans. Stage 1 fixes the shape; stages 3–5 only polish what the shape leaves behind.
3. **`+=` building a long string in a loop.** `"".join(pieces)` measured about six times faster here, and it is linear by construction where repeated concatenation can degrade. The CPython shortcut for a local string variable softens, but does not repeal, that.
4. **Trusting `sum(genexp)` as a free C loop.** Measured slightly slower than an explicit loop for attribute access, because the generator expression is Python per element. If a built-in swap matters, time it in your shape — worked example 4 is the template.
## Common pitfalls and traps: the scale ones
<!-- bite: f47d6330-e3cc-4fea-acc6-dce24c2cbd69 -->

5. **Shallow `getsizeof` on instances.** It reports the instance shell and not its `__dict__`, so a slotted and a dict-carrying point both read $48$ bytes while their true averages here are $48$ and $139$.
6. **Vectorising a one-shot conversion.** Converting a fresh list on every run cut the NumPy win from $\approx 55\times$ to $\approx 1.6\times$ on identical arithmetic. Count the conversion in the stage you are actually in.
7. **Unbounded cache on a server.** `functools.cache` never evicts. Long-running process, large argument space: `@lru_cache(maxsize=...)`.
8. **Optimising without a target.** Beating $0.0985$s down to $0.0018$s on a script nobody waits for trades readability for nothing. Number, target, then stages.

## Check your understanding
<!-- bite: aa00c0d0-e09d-4f66-86d9-9336adb417aa -->

Try each one before you open the answer.

1. <!-- q: exact id="fcc822ed" answer="56" -->
   On Python 3.14.10 here, `sys.getsizeof([])` returns how many bytes?

   <details><summary>Answer</summary>

   $56$ bytes for the empty list — measured in worked example 1, beside $28$ bytes for the int $0$. The `.pyc` cache would save re-parsing the file that asks; it saves none of the execution.

   </details>

2. <!-- q: mcq id="1d7c705c" -->
   A profile shows nested list-membership scans owning almost all the time, and serial network calls waiting behind them. What is the ordered list's move?

   - [ ] Switch to PyPy first, it is several times faster
   - [x] Fix the algorithm (set in place of the list scan), measure, then overlap the waits
   - [ ] Vectorise with NumPy first, and profile afterwards if time allows

   <details><summary>Answer</summary>

   Stage 1, then measure, then stage 2. The profile names the algorithm as the owner; the waits are next in line. Switching interpreters is stage 6, after the shape and the waiting are fixed.

   </details>

3. <!-- q: exact id="c4abe984" answer="set" -->
   `order in catalogue` runs inside a loop over thousands of orders, with `catalogue` a list. Name the built-in collection that replaces the scan.

   <details><summary>Answer</summary>

   A `set`. One modelled hash probe per lookup against a scan averaging thousands of comparisons — worked example 2 measured the swap at about $182$ times faster on $5{,}000$ far-end hits.

   </details>

4. <!-- q: gap id="acdd824b" answers="cache" -->
   Adding `@functools.___` to a function memoises its results by argument, so twenty identical calls ran its body once in worked example 4.

   <details><summary>Answer</summary>

   `cache`. The body ran $1$ time and the other $19$ calls were hits — provided the arguments are hashable and the input space is bounded enough that holding every answer is a trade you meant to make.

   </details>

5. <!-- q: open id="e051289a" -->
   Worked example 4 timed `sum(item.price for item in prices)` against an explicit accumulation loop, and the genexp version lost. Explain why the "C-level loop" description misled, in terms of who runs per element.

   <details><summary>Answer</summary>

   `sum` is a C loop over its iterator, but a generator expression is Python bytecode that executes once per element to produce the next value — attribute lookup included. The interpreter therefore still runs per element, and here that cost measured slightly above the explicit loop's ($0.0052$s against $0.0045$s best-of-five). A built-in only removes the Python per element when its input production is also out of Python, as with `map` over a built-in or a NumPy array operation.

   </details>

6. <!-- q: mcq id="838aa9db" -->
   Which performance tools' results are measured, in numbers, somewhere in this lesson?

   - [x] Set lookups, threaded simulated fetches, join/comprehension/cache counts, and NumPy via uv
   - [ ] PyPy, Cython and a free-threaded build, timed on this machine
   - [ ] `memray` memory profiles and `kernprof` line profiles

   <details><summary>Answer</summary>

   The first list only. PyPy, Cython, PyO3, Numba and the free-threaded build are reported from their documents, and `line_profiler`/`memray` are named as next tools — none of them was installed or run in this lesson's verification, so none of their numbers appears as a measurement.

   </details>

## Check your understanding: worked problems
<!-- bite: 43142722-09dd-4857-b8d7-08406c6025dc -->

1. <!-- q: exact id="86b2812d" answer="55" sigfigs="2" -->
   Worked example 5 measured the Python sum of squares at $0.0985$s and NumPy on a pre-made array at $0.0018$s. The pre-made NumPy version is how many times faster, to two significant figures?

   <details><summary>Answer</summary>

   $\text{speedup} = \dfrac{0.0985}{0.0018}$ (put the values in)

   $\text{speedup} \approx 55$ (divide)

   About $55\times$ — with the conversion already paid. Converting the list every run measured $0.0605$s instead, a speedup of only about $1.6\times$ on the same arithmetic.

   </details>

2. <!-- q: exact id="e0d4ff8b" answer="91" -->
   Worked example 1 measured average instance-plus-dict sizes of $48$ bytes slotted and $139$ bytes dict-carrying. How many bytes does `__slots__` save per instance, at that shape?

   <details><summary>Answer</summary>

   $\text{saving} = 139 - 48$ (put the values in)

   $\text{saving} = 91$ (subtract)

   $91$ bytes per instance — $91{,}000$ bytes across $1{,}000$ instances, which is why the win belongs to many-small-instances workloads.

   </details>

3. <!-- q: exact id="36ec9381" answer="182" sigfigs="2" -->
   Worked example 2's snapshot: list scan $0.2188$s, set probe $0.0012$s, identical answers. The set version is how many times faster, to two significant figures?

   <details><summary>Answer</summary>

   $\text{ratio} = \dfrac{0.2188}{0.0012}$ (put the values in)

   $\text{ratio} \approx 182$ (divide)

   About $182\times$ at two significant figures — the stage-1 shape measured at the far-end placement, where the scan is at its worst and the probe does not care.

   </details>

4. <!-- q: open id="f675183d" -->
   A cached function is called $20$ times with the same argument in worked example 4 (`CacheInfo(hits=19, misses=1)`). A colleague calls it $20$ times with $20$ *different* arguments instead and asks why the cache "did nothing". Explain, naming what `functools.cache` keys on.

   <details><summary>Answer</summary>

   The cache keys on the argument tuple: same argument, stored answer; new argument, a miss and a fresh body run. Twenty distinct arguments are twenty misses and twenty body runs, with the cache holding $20$ answers it will never be asked for again — the hits only exist when the workload repeats arguments, which is the bounded, repeating input space the stage-4 step stipulates.

   </details>

## Practice — independent task
<!-- bite: aceae9f0-c0a4-4ca4-ba06-4b5ab472ac39 -->

In your own `python-course/` folder, take the profiling order through one job of your own making, measuring between stages:

1. Write `profile_job.py` containing a function with a deliberate stage-1 flaw (a list-membership scan inside a loop) and a stage-2 flaw (a simulated fetch with `time.sleep`, labelled simulated). Time the whole job and print it.
2. Run `python3 -m cProfile -s cumtime profile_job.py` and copy the top function line into a comment near the top of the file, with the seconds it showed.
## Practice — independent task: fix, measure, vectorise
<!-- bite: 9cc0d04f-d723-4141-a0dd-18159ba11799 -->

3. Fix stage 1 only (set for list). Time again. Fix stage 2 only (thread pool over the fetches). Time again. Print all three times from the finished script, best-of-three if you can, so they sit side by side.
4. If NumPy is available to you (add it to your environment, or run the one script through `uv run --with numpy`), vectorise one numeric loop from the job and time it both ways — with the array already made, and converting from a list every run.

**Done when** the script prints its stage times in order, the `cProfile` line in the comment matches the stage-1 fix you actually made, each stage's time is lower than the one before it *for the reason that stage predicts*, and any stage you could not run is labelled in the script as not run — with the reason — instead of quietly missing.

## Your project so far
<!-- bite: 46c67672-fad6-4298-aa85-1fd2a834d445 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges, plus pytest/ruff/mypy tool sections from lesson 13
├── hello.py               ← lesson 01: reports the interpreter it ran on
├── enumerate_check.py     ← lesson 01: range-with-index against enumerate
├── aliasing.py            ← lesson 02: one list, two names; rebinds on ints
├── identity_check.py      ← lesson 02: equal is not identical
├── basket_default.py      ← lesson 02: the default that remembers, and its fix
├── copying_check.py       ← lesson 02: shallow shares, deep separates
├── string_cost.py         ← lesson 03: modelled copy count, += against join
├── scan_cost.py           ← lesson 03: counted list scan against a set probe
├── grouping.py            ← lesson 03: defaultdict grouping, Counter top two
├── dedupe_order.py        ← lesson 03: dedupe that keeps first-seen order
├── args_packing.py        ← lesson 04: every parameter kind, direct and unpacked
├── passing_trace.py       ← lesson 04: mutation seen, rebinding unseen
├── legb_trace.py          ← lesson 04: enclosing found, global and nonlocal fixes
├── closure_binding.py     ← lesson 04: captured variables, the late-binding fix
├── account.py             ← lesson 05: Account, plus the basket trap and its fix
├── money.py               ← lesson 05: repr, str, eq, hash, lt, add on Money
├── circle_point.py        ← lesson 05: property validation, frozen slotted Point
├── mro_walk.py            ← lesson 05: computed MRO, cooperative super() chain
├── iterator_trace.py      ← lesson 06: cursor, suspension and exhaustion trace
├── log_pipeline.py        ← lesson 06: streamed log pipeline over a temp file
├── running_totals.py      ← lesson 06 practice: lazy running totals
├── decorator_wrap.py      ← lesson 07: log_calls, wraps, the missing return
├── retry_with_args.py     ← lesson 07: a decorator factory with times=3
├── fib_cache.py           ← lesson 07: 177 plain calls against 11 misses
├── context_transaction.py ← lesson 07: commit, rollback, teardown, suppress
├── tax_runtime.py         ← lesson 08: wrong types reach the body
├── narrowing_check.py     ← lesson 08: is None and isinstance narrowing
├── protocol_closeable.py  ← lesson 08: structural Closeable, no inheritance
├── generic_and_friends.py ← lesson 08: first[T], Literal, TypedDict, NewType
├── eafp_race.py           ← lesson 09: modelled steps, real file behaviour
├── hierarchy_catch.py     ← lesson 09: subclass tests and sibling else
├── chained_error.py       ← lesson 09: from e against implicit context
├── custom_app_error.py    ← lesson 09: AppError base, field attribute
├── import_cache_check.py  ← lesson 10: search order, cache, guard
├── shadow_check.py        ← lesson 10: a local json.py wins, then goes
├── circular_demo.py       ← lesson 10: half-executed, then module import
├── relative_and_package.py ← lesson 10: src/, -m, the public face
├── pathlib_check.py       ← lesson 11: joins, mkdir, read, glob
├── datetime_utc.py        ← lesson 11: offsets exact, naive refused
├── json_roundtrip.py      ← lesson 11: round trip, refusal, default=str
├── secrets_vs_random.py   ← lesson 11: seed 42 repeats, tokens differ
├── gil_cpu_timing.py      ← lesson 12: arithmetic three ways, small chunks flip
├── waiting_overlap.py     ← lesson 12: four waits, overlapped two ways
├── async_blocking.py      ← lesson 12: blocked loop, then to_thread frees it
├── sign_words.py          ← lesson 13: describe, require_positive, announce
├── inventory.py           ← lesson 13: Stock with save and load
├── email_sender.py        ← lesson 13: the real sender that records
├── signup.py              ← lesson 13: imports send_email by value
├── tests/test_sign_words.py ← lesson 13: plain, parametrised, raises
├── tests/test_inventory.py  ← lesson 13: fixture, isolation, tmp_path
├── tests/test_signup.py     ← lesson 13: patch where used, after failing
├── tests/test_kit.py        ← lesson 13: capsys and the slow marker
├── runtime_sizes.py       ← worked example 1: 3.14 bytecode, 56/28, slots 48 vs 139
├── algorithm_first.py     ← worked example 2: list scan against set probe
├── fetch_waiting.py       ← worked example 3: serial simulated fetches, threaded
├── builtin_speed.py       ← worked example 4: join, comprehension, genexp correction, cache
└── vectorise_scores.py    ← worked example 5: NumPy pre-made against convert-every-run
```

## Tradeoffs, limits and extensions
<!-- bite: 4f6755fa-caa1-4523-b1ea-5bca78ec2966 -->

Every stage trades readability for time, and the ordered list exists to spend that trade only where the profile says time is actually being spent. Algorithm fixes are nearly free in readability and enormous in effect, which is why they go first; vectorisation and interpreter switches are the expensive ends, paid in new dependencies, conversion costs and compatibility risk. The measurements here carry their own limits in plain view: one machine, Python 3.14.10, synthetic waits standing in for real I/O, best-of-five timings whose last digits will move on your hardware, and a NumPy stage run ephemerally rather than from an installed project. The reported-only shelf is labelled as such throughout — PyPy's JIT, Cython and PyO3 kernels, Numba, `memray`, `line_profiler`, the gc `freeze`/`disable` practice, and the version-over-version CPython speedups — each a run available to you, none of them a number this lesson measured. What would close the remaining gap is the practice task done on a real workload: profile it, fix stage by stage, and keep the before-and-after pair for each stage, because a second measurement is what turns this lesson's order from advice into evidence.

## Before moving on
<!-- bite: 32b2e883-0d98-46d7-8407-1a7c1ed735d0 -->

The runtime is inspected, the profile points before anyone guesses, and five stages now carry before-and-after numbers from your folder — including one piece of folklore (`sum` of a genexp as a free C loop) that its own measurement corrected. Speed has a way of hiding in the bytes themselves next: every file read, every write, every encoding decision is stage-2 territory at scale.

**Next:** [[languages/06-python/15-files-and-io|15 — Files and I/O]]. Modes, encodings, large files, and the atomic-write pattern — the waiting half of performance, done safely.

## Related
<!-- bite: ba65fb45-bc57-4c04-8a06-72b701a4831f -->

- [[languages/06-python/12-concurrency-and-the-gil|concurrency and the GIL]] — the parallelism half
- [[computer-architecture/13-performance|performance method]] — how to measure anything
- [[gpu-and-parallel-computing/index|GPU and parallel computing]] — where the numeric work actually goes
- [[compilers/12-jit-compilation|JIT compilation]] — what PyPy and 3.13 are doing
- [[machine-learning/02-python-and-data-tools/02-numpy-1/index|NumPy]] — vectorisation, hands-on

_Source: [reference] — from CPython internals documentation, PEP 659, and the profiling tools' own docs._

## About this lesson
<!-- bite: 2dadb716-fb06-4809-9758-824dfa1b01e0 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10) — `runtime_sizes.py` (3.14 disassembly `LOAD_FAST_BORROW`/`LOAD_SMALL_INT`, $56$ and $28$ bytes, slotted average $48$ against dict average $139$ counting dicts), `algorithm_first.py` ($0.2188$s against $0.0012$s) under a captured `cProfile` run naming `check_with_list` at $0.197$s of $0.199$s, `fetch_waiting.py` ($0.401$s against $0.056$s; sleeps are labelled simulations, no network touched), `builtin_speed.py` (join $0.0014$s, $+=$ $0.0093$s, comprehension $0.0051$s, append $0.0072$s, explicit sum $0.0045$s, genexp sum $0.0052$s, cache $20$ calls to $1$ body run — timings best-of-five snapshots on this machine, counts exact) and `vectorise_scores.py` run as printed through `uv run --no-project --with numpy` with NumPy 2.5.5 ($0.0985$s Python, $0.0018$s pre-made, $0.0605$s converting every run). A captured `timeit` line ($65.2$ µs per loop) is quoted as a snapshot. Fragments are labelled where they stand: the stopwatch shape, the tool command lines, the built-in swap lines, the pickle-free bytecode sketch lines and the `perf_counter` shape use your own names and bodies.
- **Failed claims corrected in-text:** (1) the bytecode for `lambda x: x + 1` printed in earlier sketches (`LOAD_FAST`/`LOAD_CONST`) is not what 3.14 emits — corrected to `LOAD_FAST_BORROW`/`LOAD_SMALL_INT` from the actual `dis` run; (2) "`sum(x.price for x in items)` # C-level loop" does not survive timing — the genexp version measured slower than an explicit loop here, and the lesson now says why; (3) the unqualified vectorisation win ("often 10–100×") measured $\approx 55\times$ with arrays pre-made but only $\approx 1.6\times$ when converting a list on every run, and the lesson now carries both numbers.
- **Reported, not run:** PyPy, Cython/PyO3, Numba, `line_profiler`, `memray`, `gc.freeze()`/`gc.disable()` practice, the 3.11-vs-3.10 $\approx 25\%$ figure and the 3.13 experimental JIT. Free-threaded therefore also not run — see [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]. Shallow-`getsizeof` averages were printed as rounded per-instance averages because the dict-carrying total varied in its last digits between runs ($138{,}600$–$138{,}808$ over $1{,}000$); the rounded $139$ was stable.
- **Level:** Advanced. What CPython is actually doing, why it's slow, and the ordered list of things to try — measurement first.

*Source: [reference] — from CPython internals documentation, PEP 659, and the profiling tools' own docs.*
