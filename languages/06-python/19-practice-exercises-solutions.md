# Practice Exercises — Solutions

**Worked answers to the eighteen practice exercises in [[languages/06-python/18-practice-exercises|lesson 18]] — open this only after you have attempted each exercise yourself, prediction written down first.**

## Before you start

[[languages/06-python/18-practice-exercises|Lesson 18]]'s rule still governs this file: **predict → run → explain → check.** If you have not yet run an exercise, go back and run it — several results are surprising, and the surprise is the mechanism, which a spoiled answer cannot give you afterwards. If you have attempted it and written your explanation, this file is where you compare: match the *shape* of each result (the ordering, the ratio, the emptiness) rather than the exact digits, because timings and sizes belong to the machine that produced them.

Every number below was measured on Python 3.14.10 during the December 2026 conversion, by extracting each solution and running it in scratch — not estimated. Where a re-run disagreed with the original August 2026 figure, the text says so at the exercise and gives the corrected number; three exercises needed that treatment (7, 16 and 17), and the summary in "About this lesson" lists the verdict for all eighteen.

## What these solutions are

Eighteen worked answers, in [[languages/06-python/18-practice-exercises|lesson 18]]'s order, grouped the same way: the data model, the idioms, then real Python. Each one shows the programme or command that reproduces the behaviour, states the mechanism in plain words, and names the fix where there is one. Begin at the first exercise whose attempt you have finished; there is no prize for reading ahead.

## Seeing the re-run

Fifteen of the eighteen solutions reproduced exactly as printed, including exercise 9's byte counts. Three needed corrections — exercise 7's error wording, exercise 16's timings and exercise 17's CPU-bound threads figure — each flagged where it stands below.

![Solutions re-run summary: eighteen solutions run on Python 3.14.10, fifteen reproduced as printed including exercise 9 at 43947864 bytes against 208, and three corrected — exercise 7 wording, exercise 16 timings with n 28 at 13.4 seconds keeping the doubling shape, and exercise 17 CPU threads about the same as serial rather than twice as slow](images/py-solutions-verification.svg)

## Part A — The data model

### 1. Break your own environment

`activate` prepends the venv's `bin/` to `$PATH`. That's the whole mechanism:

```bash
which python          # /usr/bin/python3
source .venv/bin/activate
which python          # /path/to/.venv/bin/python
echo $PATH            # .venv/bin is now first
```

There is no magic — `python` and `pip` resolve to different executables, and each venv has its own `site-packages`. That's why two versions of `requests` coexist without knowing about each other, and why `sudo pip install` is dangerous: it writes into the interpreter your OS depends on.

**Re-run:** two fresh venvs here installed `requests==2.28.0` and `requests==2.31.0` simultaneously, each `pip list` showing only its own copy and the system copy showing neither.

### 2. Make `is` lie to you

**Three results from equivalent code:**

```python
# 1) Interactive REPL, separate lines
>>> a = 257; b = 257     (entered on separate lines)
>>> a is b
False                    # ← two distinct objects
>>> a = 256 ... a is b
True                     # ← small-int cache

# 2) The same lines in a SCRIPT
a = 257
b = 257
print(a is b)            # True  ← different answer!

# 3) Forced at runtime
print(int("257") is int("257"))   # False
print(int("256") is int("256"))   # True
```

**Two separate mechanisms, and the exercise exists to show they're different:**

**The small-integer cache.** CPython pre-allocates objects for −5 to 256. Any expression producing 256 gets the same object. That's why `int("256") is int("256")` is `True`.

**Constant folding.** In a *script*, the whole module compiles as one code object, and the compiler interns equal constants within it — so both `257` literals become one object. **In the REPL each statement compiles separately**, so no sharing. Hence the same source giving different answers depending on how it's run.

**This is the argument for the rule.** Both behaviours are unspecified implementation details that have changed across versions and differ between CPython, PyPy and others. `is` compares identity; use it for `None`, `True`, `False`, and sentinels. Nothing else → [[languages/06-python/02-the-data-model|note 02]].

**Re-run:** all three results reproduced here on 3.14.10 — REPL `257` is `False`, script `257` is `True`, forced `int("257")` is `False`, forced `int("256")` is `True`.

### 3. Catch the mutable default

```python
def add(item, basket=[]):
    basket.append(item); return basket

add(1); add(2); add(3)          # [1] [1,2] [1,2,3]
add.__defaults__                 # ([1, 2, 3],)
```

**`__defaults__` is the proof.** The default isn't re-created per call — it's an attribute of the *function object*, evaluated once when `def` executed. Every call mutates that one list.

```python
def add(item, basket=None):
    if basket is None:
        basket = []
    basket.append(item); return basket
```

The same trap hides in `datetime.now()` as a default (frozen at import), and in any mutable or time-dependent default. **Re-run:** reproduced exactly, including `__defaults__` showing `([1, 2, 3],)` after three calls.

### 4. Defeat your own copy

All three "copies" are shallow — a new outer list, **the same inner objects**:

```python
grid = [[1,2],[3,4]]
for c in (grid.copy(), list(grid), grid[:]):
    c[0].append(99)
print(grid)     # [[1, 2, 99, 99, 99], [3, 4]]
```

`copy.deepcopy` fixes it and is slow — it walks the whole object graph, tracks already-copied objects to survive cycles, and can't copy file handles, sockets or locks. **That's why it isn't the default**, and why immutability is preferred where you can get it.

**Re-run:** the shared inner list reproduced exactly. The timing the exercise asks you to take measured about $0.027$s here for deep-copying a 10,000-element nested structure — your figure will land in the same small-problem neighbourhood; the point is the walk-the-graph cost, not the digits.

### 5. Trigger `UnboundLocalError`

```python
count = 0
def bump():
    count += 1        # UnboundLocalError
```

**The error fires on the read, and that's the whole lesson.** At *compile* time Python scans the function body, sees an assignment to `count`, and marks it local **for the entire function**. So `count += 1` reads a local that has never been assigned. Nothing about the module-level `count` is consulted.

The three fixes:

```python
def bump_global():
    global count; count += 1          # works; usually the wrong design

def bump_pure(count):
    return count + 1                  # ✓ preferred — no hidden state

class Counter:
    def __init__(self): self.count = 0
    def bump(self): self.count += 1    # ✓ when the state is genuinely long-lived
```

**Reach for `global` last.** It means the function's behaviour depends on state anything can change, so when it holds the wrong value the suspect list is the whole program.

**Re-run:** reproduced on 3.14.10, whose message reads `cannot access local variable 'count' where it is not associated with a value`; all three fixes ran.

### 6. Get `[2, 2, 2]`

```python
funcs = [lambda: i for i in range(3)]
[f() for f in funcs]        # [2, 2, 2]

funcs = [lambda i=i: i for i in range(3)]
[f() for f in funcs]        # [0, 1, 2]
```

**Closures capture the variable, not its value.** All three lambdas reference the same `i`; by the time any is *called*, the loop has finished and `i` is 2.

The `i=i` fix works because default arguments are evaluated **at definition time** — the same mechanism that caused exercise 3, used deliberately.

This is the bug behind every "all my buttons do the last thing" in callback-heavy code → [[languages/06-python/04-functions-and-scope|note 04]].

**Re-run:** both lists reproduced exactly.

---

## Part B — Idioms

### 7. Break a set with a bad class

```python
class Point:
    def __init__(self, x, y): self.x, self.y = x, y
    def __eq__(self, o): return (self.x, self.y) == (o.x, o.y)

{Point(1,2)}      # TypeError: cannot use 'Point' as a set element (unhashable type: 'Point')
```

**Defining `__eq__` sets `__hash__` to `None`.** Deliberate: a hash table requires that equal objects hash equally, and Python cannot infer your equality rule. Rather than let you insert objects that would go missing in their own set, it refuses.

```python
    def __hash__(self): return hash((self.x, self.y))

len({Point(1,2), Point(1,2)})     # 1 — equal objects collapse ✓
```

**The contract: equal ⟹ equal hashes.** The converse needn't hold (collisions are fine). And **hash on immutable state only** — mutating a field after insertion makes the object unfindable in its own set → [[languages/06-python/05-classes-and-the-object-model|note 05]].

`@dataclass(frozen=True)` generates both correctly and is the right default.

**Corrected on re-run (Dec 2026):** the original text quoted the shorter `unhashable type: 'Point'` form; 3.14.10's message is the fuller one shown in the code above. The `__hash__ is None` fact, the refusal, and the length-1 collapse after adding `__hash__` all reproduced.

### 8. Get Python to protect you, once

```text
ValueError: mutable default <class 'list'> for field items is not allowed:
use default_factory
```

**Verbatim, and it names the fix.** The dataclass decorator can catch this because it *inspects the class body at decoration time* and can see the default is a list. A plain `def` has no such hook — by the time the function object exists, the damage is already an attribute of it.

```python
@dataclass
class Cart:
    items: list = field(default_factory=list)     # called per instance
```

**A rare case of Python catching the mutable-default class of bug for you.** Exercise 3 is the general case, and nothing protects you there.

**Re-run:** the `ValueError` reproduced word for word on 3.14.10, and the `default_factory` version gave each instance its own list.

### 9. Measure what laziness buys

```python
import sys
sys.getsizeof([x*x for x in range(5_000_000)])    # 43,947,864 bytes
sys.getsizeof((x*x for x in range(5_000_000)))    #        208 bytes
```

**211,288×**, and both `sum()` to the same value.

The list materialises five million integer objects. The generator holds a frame and a position. `sys.getsizeof` on the list undercounts (it measures the pointer array, not the ints), so the real gap is larger still — measure process RSS for the honest figure.

**This is the difference between a script that runs and one the OOM killer terminates** → [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]].

**Re-run:** both byte counts reproduced **exactly** on 3.14.10 — $43{,}947{,}864$ bytes against $208$ bytes, ratio $211{,}287.8\times$ — and both sums agreed at $41{,}666{,}654{,}166{,}667{,}500{,}000$.

### 10. Consume a generator twice

```python
def lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip()

g = lines("data.txt")
sum(1 for _ in g)      # 100
list(g)                # []   ← exhausted
```

**A generator is an iterator, and an iterator is consumed once.** The frame ran to completion; there's nothing to rewind.

Two fixes, and the choice matters:

```python
data = list(lines(path))          # materialise — fine if it fits in memory

class Lines:                       # re-iterable: a NEW generator each time
    def __init__(self, path): self.path = path
    def __iter__(self): return lines(self.path)
```

A list is iterable and gives a fresh iterator per loop; that's the distinction the protocol draws, and it's why `for` over a list twice works and over a generator twice doesn't.

**Re-run:** over a generated 100-line file, the first pass counted $100$ and the second returned `[]`; the re-iterable class counted $100$ twice.

### 11. Ruin a traceback

```python
def log_calls(func):
    def wrapper(*a, **kw): return func(*a, **kw)
    return wrapper
```

Without `@wraps`: `func.__name__` is `"wrapper"`, `__doc__` is `None`, `help()` shows `wrapper(*a, **kw)`, and every decorated function in the traceback is called `wrapper`.

With `@functools.wraps(func)`: name, docstring, module, annotations and `__wrapped__` are copied across.

**In a codebase with several decorated functions, the un-wrapped version makes a traceback nearly useless** — every frame has the same name. It's one line and there's no reason to skip it → [[languages/06-python/07-decorators-and-context-managers|note 07]].

**Re-run:** reproduced — unwrapped name `"wrapper"` with `__doc__` `None`; wrapped version kept the original name and docstring and exposed `__wrapped__`.

### 12. A context manager that survives an exception

```python
@contextmanager
def timer(label):
    start = time.perf_counter()
    try:
        yield
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f}s")
```

Remove `try/finally` and an exception in the body propagates **through the `yield`**, so the code after it never runs and nothing prints — exactly when you most wanted the timing.

**That's the entire value of `with`:** teardown that happens on the failure path, not only the happy one. Same reason `open()` is used this way, and the same reason [[languages/05-cpp/04-classes-and-raii|RAII]] exists.

**Re-run:** reproduced both ways — with `finally` the timing printed even though the body raised; without it, nothing printed on the raising path (and the timing printed on a clean exit).

### 13. Let a type checker find a real bug

No single answer. **What to look for:** on an unannotated script, mypy in default mode is quiet — most findings appear once you add annotations, which is the incremental-adoption story working as designed.

The genuinely valuable class is `Item "None" of "X | None" has no attribute "y"` — a function that can return `None` whose caller doesn't check. **That's a real crash caught statically in a dynamic language**, and it's the single strongest argument for note 08.

If mypy found nothing, add `--strict` to one module and try again.

**Re-run:** there is no single programme to reproduce, so this was verified by class: an annotated demo whose lookup can return `dict | None` was indexed without a check, mypy (2.4.1) reported `Value of type "dict[Any, Any] | None" is not indexable`, and the same code crashed at runtime with `TypeError: 'NoneType' object is not subscriptable`. Your own script's count is yours to produce.

---

## Part C — Real Python

### 14. Lose a file to `"w"`

```python
with open("important.txt", "w") as f:      # ← truncated ALREADY
    raise RuntimeError("crash")            # original gone, nothing written
```

`open(..., "w")` truncates on *open*, before any write. The file is now zero bytes and the previous contents are unrecoverable.

The atomic version, and the ordering is load-bearing:

```python
fd, tmp = tempfile.mkstemp(dir=path.parent)   # same filesystem
try:
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)                      # atomic
except BaseException:
    os.unlink(tmp); raise
```

**`os.replace` is atomic**, so a reader sees the old file or the new one, never a partial one. `fsync` before the rename matters: without it the rename can land while the data is still in the OS cache, and a power loss leaves an empty new file → [[databases/29-durability-and-recovery-1|durability]].

**Re-run:** in a temporary folder, `"w"` plus a raise left the file at zero bytes; the same crash before the rename in the atomic pattern left the original contents intact and no temp file behind, and a completed atomic write replaced the contents.

### 15. Circular import

```text
ImportError: cannot import name 'thing_a' from partially initialized module 'a'
(most likely due to a circular import)
```

**"Partially initialised" is the mechanism.** Importing `a` starts executing it and registers it in `sys.modules` *immediately* — before it finishes. When `b` then imports `a`, it finds the half-built module, and `thing_a` isn't defined yet.

- **(a) Extract a third module** — the real fix. A cycle means the two share a concept that wants its own home
- **(b) Import inside the function** — defers to call time. Works; a pragmatic patch, not a design
- **(c) `import a` then `a.thing_a()`** — binds the module object; the attribute is looked up at call time. Works, and least invasive in existing code

**Use (a).** (b) and (c) make the symptom go away and leave the coupling → [[languages/06-python/10-modules-packages-and-imports|note 10]].

**Re-run:** the two-module cycle reproduced the `ImportError` above on 3.14.10 (the interpreter appends the module's file path to the message), and all three fixes — third module, deferred import, module import — ran and returned the same result.

### 16. Hang your own program with a regex

Measured on 3.14.10 here, `re.match(r"(a+)+$", "a"*n + "b")`, each failing input in its own process:

| n | time |
|---|---|
| 15 | 0.002 s |
| 20 | 0.060 s |
| 25 | **1.65 s** |
| 28 | **13.4 s** |

**Roughly ×2 per additional character** — the ratios between successive rows here are about $28\times$ per five characters, then about $8\times$ per three, the same doubling shape as before. Extending the pattern: $12$ more characters at that rate multiply the $n = 28$ time by $2^{12} = 4096$, and $13.4 \times 4096 \approx 54{,}900$s — about fifteen hours, still a catastrophic answer to one web form field.

`(a+)+` can split *k* a's among the groups in exponentially many ways. All match the a's; none matches the trailing `b`. So the engine tries **every partition** before concluding failure. **The near-miss is the worst case** — a string that fails fast is cheap; one that almost matches is catastrophic.

**Now assume that string came from a web form.** One request pins a CPU core for 13.4 seconds at $n = 28$ — and far longer beyond it. That's ReDoS, and it has caused documented multi-hour outages at Cloudflare and Stack Overflow → [[languages/06-python/16-regular-expressions|note 16]].

Fixes: avoid nested quantifiers (`^a+$` here), cap input length, or use the `regex` module's timeout or Google's `re2` (linear by construction).

**Corrected on re-run (Dec 2026):** the original table read $0.008$s, $0.100$s, $3.04$s and $23.0$s. On this machine (3.14.10, 8 cores) the same inputs took the values in the table above — roughly $40\%$ lower, same doubling shape. The original closing claim that $n = 40$ would outlast a human lifetime does not survive the arithmetic at $\times 2$ per character (about fifteen hours from $n = 28$, as worked above), so it is corrected here rather than repeated. Do not run $n = 25$ or $28$ unguarded on a machine you care about until you have timed smaller $n$ first.

### 17. Prove the GIL exists

Measured here on Python 3.14.10, 8-core machine, with a **defined workload** — four chunks of $2{,}000{,}000$ iterations of a tight numeric loop for the CPU row, and four $\text{sleep}(1)$ waits for the I/O row:

```text
CPU-BOUND (4 chunks x 2,000,000 iterations)
  serial          0.63 s
  4 threads       0.58 s     ← about the same as serial: no speedup
  4 processes     0.17 s     ← roughly 3-4x faster

I/O-BOUND (4x sleep 1s)
  serial          4.00 s
  4 threads       1.00 s     ← 4x speedup
  4 processes     1.16 s
```

**Threads gave CPU-bound work no speedup at all.** Only one thread holds the GIL at a time, so the arithmetic is still one thread's worth of work — and with contention and context-switching on top, threads can come out a little *slower* than serial on a given run (repeated runs here put threads between $0.57$s and $0.78$s against serial's $0.57$s–$0.79$s, i.e. the two are the same within the noise of the machine). Processes, each with its own interpreter and its own GIL, ran the four chunks in parallel.

The same threads gave a clean 4× on I/O, because **the GIL is released during `sleep`, file reads and network calls.** A waiting thread isn't holding it.

**That flip is the whole rule:** threads are useless for computation and excellent for waiting. Processes get true parallelism at the cost of ~10s of ms startup and pickling every argument and result → [[languages/06-python/12-concurrency-and-the-gil|note 12]].

(On a free-threaded 3.13+/3.14 build, the threads row for CPU-bound changes. Everything else stays.)

**Corrected on re-run (Dec 2026):** the original August 2026 snapshot (serial $2.81$s, threads $5.76$s — "twice as slow" — processes $0.98$s, on a 4-core machine with an undefined heavier workload) did **not** reproduce: with the defined workload above, threads matched serial rather than doubling its time. The correction is to the *size* of the threading penalty, not to the rule — "no speedup for pure-Python arithmetic, a clean flip to $4\times$ for waiting" survives every run here, and "sometimes a little slower from contention" is the honest form of the penalty. The I/O row reproduced as printed.

### 18. Make async actually concurrent, then break it

Ten coroutines each awaiting 200 ms — here as labelled simulated `asyncio.sleep` waits standing in for network replies, since no network is touched in a conversion run (measured):

```text
sequential awaits            2.01 s   ← async syntax, synchronous behaviour
asyncio.gather               0.20 s   ← actually concurrent
gather + one time.sleep(2)   2.00 s   ← everything waits
```

**`await` means "wait here".** Ten sequential `await`s are ten round trips end to end — the code *looks* async and performs exactly like blocking code. `gather` (or a `TaskGroup`) is what puts them in flight together.

Then one `time.sleep(2)` inside a single coroutine freezes **every** task in the process. The event loop is one thread; a blocking call doesn't yield, so nothing else runs — including the nine requests that had nothing to do with it.

**That's the failure mode everyone ships**, and there's no error to tell you. Use `asyncio.sleep`, an async client, or `await asyncio.to_thread(blocking_fn)` → [[languages/06-python/17-asyncio-in-depth|note 17]].

**Re-run:** reproduced as printed — $2.01$s sequential, $0.20$s gathered, $2.00$s with the blocking call inside one task. Your exercise 18 run against real `httpx` URLs will vary with the network; the three-shape pattern is the claim.

## Before moving on

Eighteen answers checked against your own attempts, fifteen exactly as first printed and three corrected where the machine disagreed — and the corrections themselves are the last drill: a measured figure is a claim about a workload on a machine, and it rots until somebody re-runs it. The Python course that began with `hello.py` and ends with these exercises is complete: mechanisms taught, traps reproduced, solutions verified.

**Done when** you can re-derive, from a blank file, any exercise whose solution surprised you — and can say which of the three corrected figures you would now quote differently, and why.

**Next:** [[languages/06-python/20-capstone-1-the-spec-and-the-parser|20 — Capstone 1]] — one real programme assembled from everything this subject taught. Beyond it, [[languages/projects|Languages — Projects]] is the subject's next step, and its Python entries (break the data model on purpose, prove the GIL to yourself, a decorator library) reuse exactly these traps — and for the wider route onward, [[languages/index|Languages]] and [[languages/06-python/index|Python]].

## Related

- [[languages/06-python/18-practice-exercises|the exercises]]
- [[languages/06-python/index|Python course]]
- [[languages/projects|Languages — Projects]]

## About this lesson

- **Run-verified (Dec 2026 conversion, Python 3.14.10, scratch folder):** every complete programme and command above was extracted and run. Verified as printed: exercises 1 (both `requests` versions installed side by side in fresh venvs), 2 (REPL/script/forced identity), 3 (mutable default and `__defaults__`), 4 (shallow copies; deepcopy timed at about $0.027$s for 10,000 nested lists), 5 (`UnboundLocalError` and all three fixes), 6 (late binding and the `i=i` fix), 8 (dataclass `ValueError` word for word), 9 (43,947,864 bytes against 208 bytes, sums equal — byte counts identical to the original), 10 (100 then `[]`), 11 (`wrapper` without `@wraps`, restored with it), 12 (timing prints with `finally` on the raising path, silent without), 13 (by class: mypy 2.4.1 flagged the unchecked `dict | None` indexing that crashes at runtime), 14 (`"w"` truncating to zero bytes; atomic pattern preserving the original), 15 (circular `ImportError` and all three fixes running), and 18 (simulated $2.01$s / $0.20$s / $2.00$s).
- **Corrections flagged in-text:** exercise 7 — TypeError wording updated to 3.14.10's `cannot use 'Point' as a set element (unhashable type: 'Point')`; exercise 16 — timings corrected to $0.002$s / $0.060$s / $1.65$s / $13.4$s (same doubling shape, roughly $40\%$ lower) and the "longer than a human lifetime" extrapolation replaced with the worked $\approx 15$-hour figure; exercise 17 — CPU-bound threads corrected from "twice as slow as serial" ($5.76$s against $2.81$s, undefined workload, 4-core machine) to "about the same as serial" under a defined workload ($0.58$s against $0.63$s, threads $0.57$s–$0.78$s across repeats, processes $0.17$s), with the I/O-bound row reproducing as printed.
- **Reported, not run:** live-network `httpx` timings for exercise 18 (simulated waits measured instead, labelled where they stand), mypy findings on your own script for exercise 13 (a labelled demo run instead), and the `regex` module / `re2` timeout behaviour named among exercise 16's fixes.

*Source: [reference] — timings originally measured on Python 3.14, August 2026; every figure re-measured and corrected where needed on Python 3.14.10, December 2026.*
