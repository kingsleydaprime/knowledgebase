---
id: c65ae6df-adb6-4843-a1aa-86b3e93aab04
kind: interview-bank
---

# Python Interview Questions: Concurrency and the Runtime

The runtime round: what the GIL actually locks, how to choose between threads, processes and `asyncio` from a measurement, and how the event loop fails. Every timing below labelled "this machine" was measured on the authoring machine (Python 3.14.10, 8 cores); ratios travel, decimals do not.

## The lock and the choice

### The GIL model
<!-- q: interview id="30b52bb7" level="intermediate" hot="2" -->

What is the GIL, why does CPython have it, and what releases it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The global interpreter lock is a single mutex that must be held to execute Python bytecode — one thread runs Python code at a time per process, however many cores the machine has.
- It exists because CPython manages memory by reference counting: making every count update atomic or individually locked would slow single-threaded code and make C extensions error-prone to write.
- The lock is handed between runnable threads on a timer — `sys.getswitchinterval()` reports $0.005$s here — and released early when a thread waits.
- Release points are the whole story: waiting on I/O (sockets, files, `time.sleep`) releases it, and well-behaved C extensions (NumPy's heavy kernels) release it around their work.
- So threads help *waiting* enormously and *computing* not at all; "Python can't parallelise" is false for pure-Python arithmetic only.

```python
import sys

print(sys._is_gil_enabled())      # True on this default build
print(sys.getswitchinterval())    # 0.005 — seconds between forced handovers
```

**Follow-up:** If reference counting is the reason, why not just make the counts atomic and drop the lock?

**Detail worth adding:** Because atomic increments on every reference change cost cache-coherence traffic on the hottest path in the interpreter — the single-threaded program pays for parallelism it may never use. That trade is exactly what the free-threaded build (PEP 703) re-opens, at a measured single-threaded cost, which is why it ships as a separate experimental build rather than a flag flip ([[languages/06-python/12-concurrency-and-the-gil|note 12]]).

**Revise:** [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]].

</details>

### Threads, processes or asyncio?
<!-- q: interview id="e27f4c9e" level="intermediate" hot="2" -->

You have four chunks of arithmetic and, separately, four network waits. Which concurrency model for each, and how do you know?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- CPU-bound arithmetic in pure Python: processes — separate interpreters, real parallelism. On this machine (Python 3.14.10, 8 cores) one measured snapshot ran the same four chunks in $1.022$s serially, $1.880$s with four threads, and $0.497$s with four processes — threads matched or beat serial by *losing*, processes won.
- Waiting-bound work (network, disk, sleep): threads or `asyncio` — the GIL is released while waiting, so overlap is nearly free; [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s four $0.25$s waits overlapped to about one wait's length.
- `asyncio` when there are *many* concurrent waits (tens of thousands of tasks at kilobytes each) and every library on the path is async; threads when the libraries are synchronous and the count is modest.
- Processes pay startup plus pickling both ways, so the work per task must dwarf the serialisation cost — tiny chunks ran *slower* in processes ($0.007$s serial against $0.040$s) in the same lesson's measurement.
- The choice is made from a measurement of *your* workload split into computing versus waiting, not from the model's reputation.

```python
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

with ProcessPoolExecutor() as ex:      # CPU-bound pure Python
    results = list(ex.map(heavy_chunk, chunks))

with ThreadPoolExecutor(max_workers=10) as ex:   # blocking I/O you already have
    pages = list(ex.map(fetch_url, urls))
```

**Follow-up:** NumPy code scales across threads. Does that break your rule?

**Detail worth adding:** No — it refines it. NumPy releases the GIL around its C loops, so the bytecode constraint never binds; the rule is about where the *time* is spent (interpreter versus released C code), not the logo on the library. Ask "who is holding the lock while this runs", and the model picks itself ([[languages/06-python/12-concurrency-and-the-gil|note 12]]).

**Revise:** [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]].

</details>

## asyncio discipline

### The sequential-await pitfall
<!-- q: interview id="25f86070" level="intermediate" hot="2" -->

This code is fully `async`. Why does it still run slowly?

```python
a = await fetch(u1)
b = await fetch(u2)
c = await fetch(u3)
```

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `await` means "wait here": each statement completes before the next begins, so the waits run end to end — async syntax, synchronous behaviour.
- Overlap comes from *tasks*: `gather`, `create_task`, or a `TaskGroup` start all the waits first, then collect them.
- Measured here with four simulated $0.25$s waits: $1.003$s awaited in sequence against $0.251$s under a `TaskGroup`, identical answers — the $4\times$ the four equal waits predict, overhead included.
- A bare `fetch(url)` call without `await` is worse than slow: it creates a coroutine object, runs nothing, and warns `coroutine was never awaited` at collection time, far from the guilty line.
- Keep a handle to every task you create (or let a `TaskGroup` own them): the loop holds only a weak reference, so an unreferenced task may be collected mid-flight.

```python
import asyncio, time

async def fetch(name, delay=0.25):
    await asyncio.sleep(delay)
    return name.upper()

async def main():
    start = time.perf_counter()
    seq = [await fetch(n) for n in "abcd"]
    print(f"sequential {time.perf_counter() - start:.3f}s")   # ~1.003s

    start = time.perf_counter()
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(fetch(n)) for n in "abcd"]
    print(f"taskgroup  {time.perf_counter() - start:.3f}s")   # ~0.251s
    print(seq == [t.result() for t in tasks])                # True
```

**Follow-up:** `asyncio.gather` overlaps too. Why reach for `TaskGroup` in new code?

**Detail worth adding:** Because of failure scope. Default `gather` propagates the first exception and abandons the siblings to finish unobserved; `return_exceptions=True` hands failures back as values you must inspect or they vanish. A `TaskGroup` scopes lifetimes like a `with` block: one failure cancels the rest and all failures arrive as one `ExceptionGroup` ([[languages/06-python/17-asyncio-in-depth|note 17]]).

**Revise:** [[languages/06-python/17-asyncio-in-depth|asyncio in Depth]].

</details>

### TaskGroup, cancellation and timeouts
<!-- q: interview id="eea8be0c" level="advanced" hot="1" -->

A task in your group fails fast and a sibling would have run for five seconds. Walk through what happens, and where timeouts fit.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- In a `TaskGroup`, the first failure cancels the siblings: cancellation is thrown into each at its next `await` as `CancelledError`, and the group exits with an `ExceptionGroup` carrying every failure — catch it with `except*`.
- Measured here: a task failing at $0.02$s against a five-second sibling resolved the group in $0.021$s with the sibling cancelled, not finished.
- `CancelledError` inherits from `BaseException`, not `Exception` — deliberately, so a broad `except Exception` cannot swallow it by accident; catching it to clean up is fine, catching it and carrying on leaves `cancelling()` at $1$ unbalanced.
- Every wait needs a deadline: `asyncio.timeout(...)` (or `wait_for`) cancels the inner operation at expiry and raises the built-in `TimeoutError`; without one, a hung server holds its task — and inside a group, the group's exit — forever.
- `asyncio.shield` protects work that must finish past its waiter's cancellation; it protects the work, not the outcome nobody is left to collect.

```python
import asyncio, time

async def fail():
    await asyncio.sleep(0.02)
    raise ValueError("bad fetch")

async def slow(events):
    try:
        await asyncio.sleep(5)
        events.append("slow finished")
    except asyncio.CancelledError:
        events.append("slow cancelled")
        raise

async def main():
    events = []
    start = time.perf_counter()
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(fail())
            tg.create_task(slow(events))
    except* ValueError as group:
        print(f"{time.perf_counter() - start:.3f}s",
              len(group.exceptions), events)
    # 0.021s 1 ['slow cancelled']

asyncio.run(main())
```

**Follow-up:** Your cleanup handler catches `CancelledError`, writes a fallback result, and returns it. What is wrong with the task's books afterwards?

**Detail worth adding:** Returning suppresses the cancellation, so the task completes *normally* with the fallback — but nothing settled the outstanding-cancellation count, which still reads $1$ and which the next timeout boundary then misreads as its own. Either re-raise after cleanup, or call `uncancel()` deliberately and know the count you settled ([[languages/06-python/17-asyncio-in-depth|note 17]]).

**Revise:** [[languages/06-python/17-asyncio-in-depth|asyncio in Depth]].

</details>

### Bounded fan-out
<!-- q: interview id="81471e63" level="intermediate" hot="1" -->

You need summaries for ten thousand URLs. What does the naive concurrent version do to your process and the remote server?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `gather` over ten thousand coroutines opens ten thousand simultaneous connections: file descriptors exhaust, the server rate-limits or blocks you, and retries stampede.
- A semaphore is the standard bound: at most $N$ holders run at once, the rest queue on it — measured here with twelve simulated fetches behind a semaphore of $3$: peak concurrency exactly $3$, total $0.203$s, four batches of $0.05$s.
- The arithmetic is checkable: batches $= 12 / 3 = 4$, total $= 4 \times 0.05 = 0.20$s ignoring overhead — measure the peak with a counter rather than trusting the design.
- A starting range of $20$–$100$ in flight is reported practice, not a derived optimum; the right bound comes from the server's limits and your descriptor budget, measured.
- The same shape exists in thread pools (`max_workers`) and process pools — bound the fan-out first, then overlap.

```python
import asyncio, time

async def main():
    sem = asyncio.Semaphore(3)
    current = peak = 0

    async def worker():
        nonlocal current, peak
        async with sem:
            current += 1
            peak = max(peak, current)
            await asyncio.sleep(0.05)
            current -= 1

    start = time.perf_counter()
    async with asyncio.TaskGroup() as tg:
        [tg.create_task(worker()) for _ in range(12)]
    print(f"peak={peak} elapsed={time.perf_counter() - start:.3f}s")
    # peak=3 elapsed=0.203s

asyncio.run(main())
```

**Follow-up:** The semaphore caps concurrency at $3$, but the run still takes four batches. How would you know whether $3$ or $30$ is right?

**Detail worth adding:** By measuring the resource that actually binds — server latency and error rate as the bound rises, local descriptor and memory use, and end-to-end time. If raising the bound only moves queueing from your semaphore to the server's, the bound was never yours to raise ([[languages/06-python/17-asyncio-in-depth|note 17]]).

**Revise:** [[languages/06-python/17-asyncio-in-depth|asyncio in Depth]].

</details>

### One blocking call freezes the loop
<!-- q: interview id="6a247e75" level="intermediate" hot="1" -->

One handler in your async service calls a synchronous library. The whole service stalls. Why, and what are your options?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The event loop is one thread switching only at `await` points: code between awaits runs to completion, however long it takes, so one blocking call stops every other task in the process.
- Measured in [[languages/06-python/17-asyncio-in-depth|lesson 17]] with timestamps: a $0.05$s tick recorded at $0.30$s behind one $0.30$s blocking call, and on time once the call moved off the loop.
- Options in order: use an async library end-to-end (`httpx`/`aiohttp`, not `requests`), or hand the blocking call to a thread with `await asyncio.to_thread(fn, arg)` so the loop stays free.
- The trap is invisible: no error, no warning — the service is simply slow in proportion to the block, and the stall belongs to tasks that never touched the guilty line.
- Async is all-or-nothing per call path ("function colour"): one sync call anywhere in the chain reintroduces the freeze, including a stray `time.sleep`.

```python
import asyncio, time

async def handler():
    # ✗ freezes every task on this loop for the full call
    # data = requests.get(url)

    # ✓ runs the blocking call in a worker thread
    result = await asyncio.to_thread(blocking_call, arg)
    return result

def blocking_call(arg):
    time.sleep(0.05)          # stands in for a sync library call
    return arg * 2

print(asyncio.run(handler()))
```

**Follow-up:** `asyncio.run()` inside a running coroutine — a teammate tries it to "just run this bit". What happens?

**Detail worth adding:** On Python 3.14 here it raises `RuntimeError` ("`asyncio.run()` cannot be called from a running event loop") and leaves the inner coroutine never awaited — a second warning stacked on the first failure. `asyncio.run` belongs exactly once, at the top of the program ([[languages/06-python/17-asyncio-in-depth|note 17]]).

**Revise:** [[languages/06-python/17-asyncio-in-depth|asyncio in Depth]].

</details>

## The runtime honestly

### Free-threading: reported, not run
<!-- q: interview id="7e159b0c" level="advanced" hot="0" -->

What does PEP 703 change about the GIL, and what would you check before adopting a free-threaded build?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- PEP 703 removes the GIL in a *separate* CPython build (experimental from 3.13): threads then run Python bytecode truly in parallel on multiple cores.
- It is not a switch in the standard build: this machine's default build reports `sys._is_gil_enabled()` as `True`, and no free-threaded timing is claimed from it — the numbers here are the standard build measured.
- Single-threaded code pays for the removal (per-object locking/biased reference counting machinery), so the build is a trade, not a free upgrade.
- Every race the GIL used to hide becomes real: shared mutable state, dict mutation during iteration, extension modules' thread-safety — all the classic concurrency bugs arrive at once.
- Adoption checklist: the build, every C extension's free-threaded readiness, and a re-run of your own race-prone paths under threads before any speedup claim.

```python
import sys

print(sys._is_gil_enabled())
# True  — standard build on this machine; PEP 703 builds report False.
# The method itself exists from 3.13, which is how code can ask.
```

**Follow-up:** A vendor library has no free-threaded build yet. What breaks if you run it anyway?

**Detail worth adding:** At best it runs under the GIL-emulation with the costs and none of the parallelism; at worst it corrupts under races it was never written to survive, because its C code long assumed the lock. Report the build state of *your* dependency tree before reporting any threading speedup — "reported, not run" is the honest label for the rest ([[languages/06-python/12-concurrency-and-the-gil|note 12]]).

**Revise:** [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]].

</details>

### The profiling method
<!-- q: interview id="5de96f86" level="intermediate" hot="2" -->

"Python is slow, make it faster." What is your method, in order, and how do you know each step worked?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Measure first, before changing anything: `cProfile` names the function that owns the time, `line_profiler` the line, `memray` the allocations — a guess about hot code is routinely wrong about which line eats the seconds.
- Fix the algorithm first: the $O(n^2)$ scan becomes a set lookup, the queue becomes a `deque`; this stage is language-independent and usually the biggest win.
- Fix the I/O second: most slow production Python is an N+1 query or serial network calls that should overlap — check before touching code.
- Then built-ins and caching (fewer interpreter operations, `@functools.cache` on bounded repeated work), then vectorise the hot loop out of Python with NumPy/Polars.
- Measure between *every* stage and keep the before/after pair: each fix changes what the next profile says, and an unmeasured "improvement" is a rumour.

```python
import cProfile, pstats, io

def summarise_slow(ips):
    seen = []
    for ip in ips:
        if ip not in seen:      # O(n) scan per item — the profile will say so
            seen.append(ip)
    return len(seen)

pr = cProfile.Profile()
pr.enable()
summarise_slow([f"10.0.0.{i % 250}" for i in range(20_000)])
pr.disable()
stats = pstats.Stats(pr).sort_stats("tottime")
stats.print_stats(3)            # summarise_slow tops the list before the fix
```

**Follow-up:** Profiling overhead itself distorts the numbers. How do you keep the method honest?

**Detail worth adding:** Two guards: corroborate with a plain `perf_counter` stopwatch around the real workload (which measures wall time with negligible overhead), and re-profile after each stage instead of defending the first profile's conclusion. Cheap speedups also exist outside the code — upgrading CPython (3.11 was about $25\%$ faster than 3.10, reported from release notes) — but they come after measurement, not instead of it ([[languages/06-python/14-performance-and-the-runtime|note 14]]).

**Revise:** [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]].

</details>

### Why Python is slow, and where the time goes
<!-- q: interview id="c10e8c21" level="advanced" hot="1" -->

Where does the time go in a tight Python loop? Name the mechanisms, not the folklore.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every value is a heap object behind a pointer: a Python `int` is $28$ bytes here (refcount, type pointer, arbitrary precision) against $4$ bytes in a register in C — a million-element list is a million objects, and cache locality dies.
- Every operation dispatches dynamically at runtime: `a + b` checks both types and finds an `__add__` on every execution; the compiler cannot specialise because the types could be anything.
- Attribute lookup is a dict search (instance, then class, then MRO), and each bytecode pays decode-dispatch-stack overhead in the interpreter loop — `.pyc` caching skips parsing, never execution.
- Together that is the reported $10$–$100\times$ gap on tight numeric loops (no C benchmark was run for this course — treat it as reported weather), and about $0\times$ on I/O-bound work, where everyone waits on the network anyway.
- The fixes follow the mechanisms: fewer Python-level operations (built-ins in C, vectorisation), fewer objects, or a released GIL via NumPy/Polars/C extensions.

```python
import dis, sys

print(sys.getsizeof(0))          # 28 bytes — one int, heap object and all
print(sys.getsizeof([]))         # 56 bytes — the empty list beside it

def add_one(x):
    return x + 1

dis.dis(add_one)                 # LOAD_FAST, LOAD_CONST, BINARY_OP, RETURN_VALUE
```

**Follow-up:** If bytecode is interpreted every run, why is `.pyc` caching worth anything?

**Detail worth adding:** It removes parse-and-compile from startup, which is real time for short-lived scripts and cold starts — but the interpreter still decodes and dispatches every instruction on every run. Confusing "compiled to bytecode" with "compiled like C" is the category error behind half the bad performance advice in the ecosystem ([[languages/06-python/14-performance-and-the-runtime|note 14]]).

**Revise:** [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]].

</details>

### Memory basics: `__slots__`
<!-- q: interview id="6166caab" level="intermediate" hot="1" -->

Your service holds millions of small objects. Where does the memory go, and what does `__slots__` buy?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A plain instance carries a per-instance `__dict__` beside the object: measured here, a two-attribute plain instance totals $344$ bytes (object plus dict) against $48$ for its slotted twin.
- `__slots__` declares the attributes at class level, so instances store them in fixed slots with no dict — and attribute access cannot create new attributes by typo.
- The costs: no `__dict__` means no ad-hoc attributes, no weak references unless declared, and slots do not inherit cleanly across every base-class shape — a deliberate constraint, not a free saving.
- The wider memory story is the same one as the speed story: objects everywhere ($28$-byte ints, $56$-byte empty lists here), generators and arrays instead of materialised lists when the data must not all exist at once.
- Measure before and after (`sys.getsizeof` on object *plus* its dict, or `tracemalloc` peaks): the dict is invisible in `getsizeof(instance)` alone, which is how the saving gets under-reported.

```python
import sys

class Plain:
    def __init__(self):
        self.name, self.value = "n", 1

class Slotted:
    __slots__ = ("name", "value")

    def __init__(self):
        self.name, self.value = "n", 1

plain, slotted = Plain(), Slotted()
print(sys.getsizeof(plain) + sys.getsizeof(plain.__dict__))  # 344 here
print(sys.getsizeof(slotted))                                # 48 here
```

**Follow-up:** `slots=True` on a dataclass — same saving, what other constraint appears?

**Detail worth adding:** Dataclass `slots=True` (3.10+) rebuilds the class with slots, which breaks any code holding the old class object or relying on `__dict__` round-trips (pickling shapes, `vars()`, dynamic attribute injection by frameworks). Worth it for many-instance value data; a liability for objects frameworks annotate at runtime ([[languages/06-python/14-performance-and-the-runtime|note 14]]).

**Revise:** [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]].

</details>

## Related
- [[languages/06-python/index|the Python course]]
- [[languages/06-python/interview/01-the-python-round|The Python Round]] — the language questions
- [[languages/06-python/18-practice-exercises|practice exercises]] — reproduce the GIL and the blocked loop yourself

*Source: [reference] — timings from the course's own measured lessons, relabelled per machine where they stand.*
