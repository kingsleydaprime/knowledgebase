---
id: cd24a204-81d3-4602-92a5-adcd2040a7ba
kind: interview-bank
---

# Python Interview Questions: The Language Round

Python interviews test the data model and the gotchas, not syntax. If you can explain *why* the mutable default bug happens, you've shown the model every other answer depends on. Each question links back to the note in [[languages/06-python/index|the Python course]] that teaches it.

## Objects and identity

### The mutable default argument
<!-- q: interview id="6e68d785" level="intermediate" hot="2" -->

What's wrong with `def f(x, items=[])`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The default is evaluated once, when the `def` statement runs, not on every call.
- So one list is created at definition time and shared by every call, and it keeps growing: `add(1)` gives `[1]`, then `add(2)` gives `[1, 2]`.
- You can see it on the function object: `add.__defaults__` is `([1, 2],)`.
- The fix: default to `items=None`, then `if items is None: items = []` inside the function.
- The same trap freezes `datetime.now()` as a default at import time.

```python
def add(x, items=[]):
    items.append(x); return items
add(1)   # [1]
add(2)   # [1, 2]   ← the same list
```

**Follow-up:** Is this a wart in Python, or does it follow from something deeper?

**Detail worth adding:** It follows from the model: `def` is an executable statement that builds a function *object*, everything in Python is an object, and defaults are just attributes of that object ([[languages/06-python/02-the-data-model|note 02]]). `@dataclass` refuses a mutable default outright and tells you to use `default_factory`, a rare case of Python protecting you ([[languages/06-python/05-classes-and-the-object-model|note 05]]).

**Revise:** [[languages/06-python/04-functions-and-scope|Functions and Scope]].

</details>

### is vs ==
<!-- q: interview id="8428054f" level="intermediate" hot="2" -->

What's the difference between `is` and `==`?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- `==` calls `__eq__` and asks whether two values are equal.
- `is` asks whether they are the same object (identity).
- Use `is` only for `None`, `True`, `False` and your own sentinel objects.
- `int("256") is int("256")` is `True` but `int("257") is int("257")` is `False`, because CPython caches the small integers −5 to 256.

```python
a = int("257"); b = int("257"); a is b     # False
a = int("256"); b = int("256"); a is b     # True  ← small-int cache (-5..256)
```

**Follow-up:** In a script, `a = 257; b = 257; a is b` is `True`, but not in the REPL. Why, and what does that tell you?

**Detail worth adding:** In a script the compiler folds equal constants within one code object into a single object; the REPL compiles each line separately. Both the cache and the folding are unspecified implementation details that differ between CPython versions and other interpreters, so code that depends on them is broken by definition. Naming *both* mechanisms is what lifts this above trivia ([[languages/06-python/19-practice-exercises-solutions|exercise 2]]).

**Revise:** [[languages/06-python/02-the-data-model|The Data Model]].

</details>

## Functions and iteration

### Generators
<!-- q: interview id="a1d757b7" level="intermediate" hot="2" -->

What is a generator, and why would you use one?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A function with `yield` returns an iterator; calling it runs nothing yet.
- Each `next()` runs to the next `yield`, then freezes the whole frame (local variables and position) until it's asked again.
- The win is memory: a list of 5 million squares takes 43,947,864 bytes; the generator expression takes 208 bytes, about 211,287 times less.
- That's the difference between a script that runs and one the out-of-memory killer stops.
- A generator can only be consumed once; looping over it a second time silently gives nothing, and the empty result shows up far from the cause.

```python
sys.getsizeof([x*x for x in range(5_000_000)])   # 43,947,864 bytes
sys.getsizeof((x*x for x in range(5_000_000)))   #        208 bytes
```

**Follow-up:** What are generators good for beyond saving memory, and what do they cost you?

**Detail worth adding:** They chain into pipelines with nothing buffered between stages, like Unix pipes built into the language. The costs: no `len()`, no indexing, only one pass, and an exception surfaces where the generator is *consumed*, not where it was defined.

**Revise:** [[languages/06-python/06-iterators-generators-and-comprehensions|Iterators, Generators and Comprehensions]].

</details>

### Write a decorator
<!-- q: interview id="1e097c93" level="intermediate" hot="1" -->

What is a decorator? Write one that retries a function a few times.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A decorator is a function that takes a function and returns a replacement; `@d` is shorthand for `f = d(f)`.
- The wrapper takes `*args, **kwargs`, so it can wrap any signature.
- It must `return` the wrapped function's result, or every decorated function returns `None`.
- `@functools.wraps(func)` keeps the original name and docstring; without it, every frame in your tracebacks is called `wrapper`.

```python
import functools

def retry(times=3):
    def decorator(func):
        @functools.wraps(func)          # ← don't skip
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorator
```

**Follow-up:** When does a decorator's code run?

**Detail worth adding:** At import time, when the `def` it decorates runs, not when the function is called. That's why `@app.route` registers a route as soon as the module is imported, and why import order matters in web frameworks.

**Revise:** [[languages/06-python/07-decorators-and-context-managers|Decorators and Context Managers]].

</details>

## Writing safe code

### EAFP vs LBYL
<!-- q: interview id="ccef84ae" level="intermediate" hot="1" -->

EAFP vs LBYL: which do you use, and why?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- EAFP ("easier to ask forgiveness than permission": just try it and catch the error) is the Pythonic default.
- The reason is correctness, not style: LBYL ("look before you leap") checks first, then acts.
- `if os.path.exists(path): open(path)` has a race: the file can vanish between the two lines (time-of-check to time-of-use, TOCTOU).
- `try: open(path)` with `except FileNotFoundError` has no race, and it's faster when the file is there.
- In security, TOCTOU is an exploitable class of bug ([[cybersecurity/06-attacks-and-threats/index|attacks]]).

**Follow-up:** What's wrong with `except: pass`?

**Detail worth adding:** A bare `except` also catches `KeyboardInterrupt` and `SystemExit`, which sit outside `Exception` on purpose, so Ctrl-C stops working. It swallows your own typos and throws away the evidence. If you must carry on, write `except Exception:` with `log.exception(...)`, which records the full traceback.

**Revise:** [[languages/06-python/09-errors-and-exceptions|Errors and Exceptions]].

</details>

### What type hints do
<!-- q: interview id="8f33d5ff" level="intermediate" hot="1" -->

What do type hints actually do?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Nothing at runtime: calling a function with `"100"` for an `int` parameter runs happily.
- They exist for static checkers, editors and human readers.
- So data crossing a boundary (an API response, a form, a file) is unchecked, whatever you annotated; validate it at the boundary with Pydantic, as [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]] does.
- Use the modern spellings (`list[str]`, `X | None`) and `Protocol` for structural typing, which fits duck-typed code better than an abstract base class.
- `Any` turns checking off and spreads; prefer `object` and narrow it.

**Follow-up:** You join a big untyped codebase. Do you turn on `mypy --strict`?

**Detail worth adding:** Not across the whole thing at once. That produces thousands of errors that nobody triages, and the tool gets removed: the same alert-fatigue failure as everywhere else. Adopt it gradually: check new and touched modules strictly, and tighten the rest module by module.

**Revise:** [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]].

</details>

## Performance and concurrency

### The GIL
<!-- q: interview id="6b7c040e" level="intermediate" hot="2" -->

Explain the GIL. Does it make threads useless?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The global interpreter lock must be held to run Python bytecode, so only one thread runs Python at a time in a process.
- It exists because CPython uses reference counting, and making every count update atomic would be slow and error-prone.
- The GIL is released during I/O, so threads give a near-linear speedup on I/O-bound work.
- On CPU-bound work threads give no speedup, often worse: 4 copies of a tight loop on 4 cores took 2.81 s serially, 5.76 s with 4 threads, and 0.98 s with 4 processes.
- NumPy and well-behaved C extensions release the GIL around heavy work, so "Python can't compute in parallel" is false; *pure* Python can't.

**Follow-up:** So how do you choose between threads, processes and asyncio?

**Detail worth adding:** Ask what the work is bound by. CPU-bound: processes (or NumPy). I/O-bound: threads, or `asyncio` (one thread, cooperative) when there are *many* concurrent I/O operations. And note PEP 703: free-threaded builds (experimental in 3.13) remove the GIL at some single-threaded cost, and every race threads always had becomes real.

**Revise:** [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]].

</details>

### Why Python is slow
<!-- q: interview id="bd809081" level="advanced" hot="1" -->

Why is Python slow, and what do you do about it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Every value is a heap object behind a pointer (a Python `int` is 28+ bytes), which destroys cache locality.
- Every operation is dispatched dynamically, attribute lookup is a dict lookup, and each bytecode pays interpreter overhead.
- The result is 10–100 times slower than C on tight numeric loops, and almost no difference on I/O-bound work.
- Fix in order: the algorithm first (an O(n²) loop isn't rescued by a faster language), then the I/O (most slow production Python is an N+1 query or serial network calls).
- Then use the built-ins (they run in C), cache (`@functools.cache`), and move the hot loop out of Python with NumPy or Polars, which also release the GIL.

**Follow-up:** How do you find what to fix, and what's the cheapest speed-up of all?

**Detail worth adding:** Measure first, and name the tools: `cProfile` to find the hot function, then `line_profiler` on it. The cheapest speed-up is upgrading CPython (3.11 was about 25% faster than 3.10); after that, trying PyPy.

**Revise:** [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]].

</details>

## Related
<!-- bite: cd61b12a-74f2-4cba-9ff8-cb6b890fd48d -->
- [[languages/06-python/index|the Python course]]
- [[languages/06-python/18-practice-exercises|practice exercises]] — reproduce every gotcha above
- [[backend/frameworks/index|Choosing a Python framework]] — the framework round
- [[languages/01-java/interview/index|Java interview prep]] — the contrast

*Source: [reference] — assembled Aug 2026; measurements from the course's own exercises.*
