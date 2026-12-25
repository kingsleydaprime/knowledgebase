# Python

## What Python is

**Python is a programming language that reads almost like English, which makes it one of the easiest to start with.** People use it for scripts, websites, data and AI.

The language and its core ecosystem. **Not the data stack** — that lives in [[machine-learning/02-python-and-data-tools/index|Python and Data Tools]] — and **not the web frameworks**, which live in [[backend/frameworks/index|backend/frameworks/]].

> **The one idea:** Python trades machine time for programmer time, and **every quirk in this course is that trade showing through.** Names bind to objects (so assignment aliases), types are checked at runtime (so errors reach production), and one lock protects the interpreter (so threads don't parallelise). Knowing _why_ turns a list of gotchas into one model.

## By the end you'll be able to

- explain Python's data model: names, objects, mutability, and the traps that follow from them;
- use the built-in types, `collections`, functions, closures, classes, generators, decorators and context managers well;
- add type hints, handle errors, structure packages, and test with pytest and ruff;
- choose between threads, processes and asyncio, and profile slow code before fixing it;
- handle files, encodings and regular expressions safely;
- build `logwatch`, a log analyser with concurrent fetching, atomic reports, tests and a profiled, shipped release.

## Lessons

**01–04 are the model and are worth reading in order.** 05–11 are the language's features and can be dipped into. 12–14 are the runtime, and assume the rest.

Follow the prerequisites in each lesson's Before you start, and do each lesson's practice before moving on; you do not need to wait for lesson 18 to start practising.

0. [[languages/06-python/00-introduction|00 — Introduction to Python]] — what Python is, what it is for, and the route through this subject
1. [[languages/06-python/01-installing-and-setting-up-python|01 — Installing and Setting Up Python]] — installing Python on Windows, macOS or Linux, versions, VS Code, and **virtual environments, which is where beginners lose days**
2. [[languages/06-python/02-the-data-model|02 — The Data Model]] — names bind to objects; `is` vs `==`, copying, truthiness, and **the mutable default argument**
3. [[languages/06-python/03-built-in-types-and-collections|03 — Built-in Types and Collections]] — str/list/dict/set costs, comprehensions, and **the `collections` types that are usually the better answer**
4. [[languages/06-python/04-functions-and-scope|04 — Functions and Scope]] — `*args`/`**kwargs`, LEGB, closures, and **the late-binding trap**
5. [[languages/06-python/05-classes-and-the-object-model|05 — Classes and the Object Model]] — dunder methods as protocols, properties, dataclasses, the MRO
6. [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Laziness]] — the protocol behind every `for`, and **processing a file bigger than RAM**
7. [[languages/06-python/07-decorators-and-context-managers|07 — Decorators and Context Managers]] — the two idioms every real codebase uses
8. [[languages/06-python/08-typing-and-type-hints|08 — Typing and Type Hints]] — gradual typing, `Protocol`, narrowing, **and how to adopt it without a revolt**
9. [[languages/06-python/09-errors-and-exceptions|09 — Errors and Exceptions]] — EAFP, the hierarchy, chaining, **and why `except: pass` is the worst line in Python**
10. [[languages/06-python/10-modules-packages-and-imports|10 — Modules, Packages and Imports]] — how resolution works, circular imports, and **why `src/` layout**
11. [[languages/06-python/11-the-standard-library|11 — The Standard Library]] — what's already there, and what's been superseded
12. [[languages/06-python/12-concurrency-and-the-gil|12 — Concurrency and the GIL]] — why threads don't speed up computation, choosing between the three models, **and PEP 703**
13. [[languages/06-python/13-testing-and-tooling|13 — Testing and Tooling]] — pytest, fixtures, `parametrize`, ruff, and the pre-commit/CI split
14. [[languages/06-python/14-performance-and-the-runtime|14 — Performance and the Runtime]] — why it's slow, and **the ordered list of what to try**

**Files, regular expressions and asyncio in depth.**

15. [[languages/06-python/15-files-and-io|15 — Files and I/O]] — modes, encodings, large files, **the atomic-write pattern**, and path traversal
16. [[languages/06-python/16-regular-expressions|16 — Regular Expressions]] — the syntax worth memorising, `fullmatch` vs `match`, and **catastrophic backtracking as a DoS class**
17. [[languages/06-python/17-asyncio-in-depth|17 — asyncio in Depth]] — TaskGroups, cancellation, timeouts, bounding fan-out, **and why sequential `await`s aren't concurrent**

**Then the reps.**

18. [[languages/06-python/18-practice-exercises|18 — Practice Exercises]] — eighteen exercises that **reproduce** the gotchas rather than describing them: the small-int cache, the mutable default, `UnboundLocalError`, late binding, generator exhaustion, ReDoS, the GIL, the blocked event loop
19. [[languages/06-python/19-practice-exercises-solutions|19 — Solutions]] — **every number measured on Python 3.14**, not estimated

**Then the capstone — one programme across three lessons.** Logwatch is built for real: spec and parser, then bounded concurrent fetching with an atomic report and a test suite, then profiling, polish and shipping. It closes the cumulative `python-course/` thread the lessons have carried since lesson 01.

20. [[languages/06-python/20-capstone-1-the-spec-and-the-parser|20 — Capstone 1: The Spec and the Parser]] — write the spec, parse CLF lines with `fullmatch`, and aggregate in one streaming pass
21. [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|21 — Capstone 2: Concurrency, Tests and Atomic Reports]] — bounded concurrent fetching, atomic reports, and a $13$-test suite against a local stub
22. [[languages/06-python/22-capstone-3-profiling-polish-and-shipping|22 — Capstone 3: Profiling, Polish and Shipping]] — profile the aggregate, fix what the profile names, measure again, and ship it

## The things worth carrying

1. **Assignment binds a name; it never copies.** Whether you notice depends only on whether the object is mutable → [[languages/06-python/02-the-data-model|02]]
2. **Default arguments are evaluated once, at definition.** Hence `def f(x, acc=[])` is broken → [[languages/06-python/02-the-data-model|02]]
3. **`is` is for `None`, `True`, `False` and nothing else** → [[languages/06-python/02-the-data-model|02]]
4. **`x in list` is O(n); `x in set` is O(1).** Inside a loop that's the whole performance story → [[languages/06-python/03-built-in-types-and-collections|03]]
5. **`Counter`, `defaultdict` and `deque` remove most hand-written dictionary and queue code** → [[languages/06-python/03-built-in-types-and-collections|03]]
6. **Assigning to a name anywhere in a function makes it local everywhere in that function** → [[languages/06-python/04-functions-and-scope|04]]
7. **Closures capture the variable, not its value** → [[languages/06-python/04-functions-and-scope|04]]
8. **Behaviour is opted into by implementing dunder methods, not by declaring an interface.** Always define `__repr__` → [[languages/06-python/05-classes-and-the-object-model|05]]
9. **Properties are why Python has no getters and setters** — you can convert an attribute later without breaking callers → [[languages/06-python/05-classes-and-the-object-model|05]]
10. **A generator is consumed once.** The commonest generator bug, and it shows up as an empty result far from the cause → [[languages/06-python/06-iterators-generators-and-comprehensions|06]]
11. **`@functools.wraps` or your tracebacks all say `wrapper`** → [[languages/06-python/07-decorators-and-context-managers|07]]
12. **Type hints are ignored at runtime.** Validate at the boundary anyway → [[languages/06-python/08-typing-and-type-hints|08]]
13. **EAFP beats LBYL because the check-then-act version has a race** → [[languages/06-python/09-errors-and-exceptions|09]]
14. **`raise ... from e`**, and **`log.exception()`** inside a handler → [[languages/06-python/09-errors-and-exceptions|09]]
15. **A circular import is a design signal**, not a syntax problem → [[languages/06-python/10-modules-packages-and-imports|10]]
16. **`secrets`, never `random`, for anything an attacker would like to guess** → [[languages/06-python/11-the-standard-library|11]]
17. **The GIL is released during I/O.** Threads are useless for computation and excellent for waiting → [[languages/06-python/12-concurrency-and-the-gil|12]]
18. **One blocking call freezes the entire event loop** → [[languages/06-python/12-concurrency-and-the-gil|12]]
19. **`parametrize` is the highest-return pytest feature** — it makes edge cases cheap enough to actually write → [[languages/06-python/13-testing-and-tooling|13]]
20. **Coverage measures what ran, not what was checked** → [[languages/06-python/13-testing-and-tooling|13]]
21. **Fix the algorithm, then the I/O, then vectorise. Measure between each** → [[languages/06-python/14-performance-and-the-runtime|14]]
22. **`open(path, "w")` truncates before you write anything.** Atomic write = temp file, fsync, `os.replace` → [[languages/06-python/15-files-and-io|15]]
23. **Always pass `encoding="utf-8"`** — the default is platform-dependent, so it works locally and breaks in production → [[languages/06-python/15-files-and-io|15]]
24. **`re.match` anchors at position 0; it does not mean "does this match".** Use `fullmatch` → [[languages/06-python/16-regular-expressions|16]]
25. **Nested quantifiers are a denial-of-service vector**, and have taken down Cloudflare and Stack Overflow → [[languages/06-python/16-regular-expressions|16]]
26. **Sequential `await`s are not concurrent.** `TaskGroup` or `gather` is what overlaps them → [[languages/06-python/17-asyncio-in-depth|17]]
27. **Every network call needs a timeout; every fan-out needs a semaphore** → [[languages/06-python/17-asyncio-in-depth|17]]

## Where this connects

|                                                                           |                                                                      |
| ------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| [[backend/frameworks/index\|backend/frameworks/]]          | FastAPI, Django, Flask — **the frameworks**                       |
| [[machine-learning/02-python-and-data-tools/index\|Python for data]] | NumPy, pandas, matplotlib — the numeric stack                        |
| [[programming-fundamentals/index\|programming fundamentals]] | **If this is your first language, start there**                      |
| [[devops/01-linux/12-bash-scripting\|bash scripting]]                     | When a shell script should have been Python                          |
| [[languages/02-go/index\|Go]] · [[languages/03-rust/index\|Rust]]       | The other end of the trade — types and concurrency enforced          |
| [[compilers/index\|compilers]]                               | What "bytecode on a VM" means                                        |

## Against the roadmap

Checked against the [roadmap.sh Python track](https://roadmap.sh/python). Its topic list maps onto these lessons in three ways:

**Covered here** — basics and syntax, variables and types, conditionals, loops, functions, lambdas, scope, lists/tuples/sets/dictionaries, comprehensions, generator expressions, iterators, decorators, context managers, classes, inheritance, encapsulation, OOP, paradigms, exceptions, modules, package managers (pip/uv/poetry/pipenv/pdm/conda/pyenv/virtualenv), `pyproject.toml`, PyPI, static typing, type annotations, mypy/pyright, testing, pytest, unittest, ruff, black, code formatting, the GIL, threading, multiprocessing, concurrency, asynchrony, file handling, glob, regular expressions, string handling, type casting.

**Taught in other subjects:**

| Roadmap topic                                                                                               | Where it lives                                                                                                                                            |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Data structures & algorithms, sorting, arrays, linked lists, hashmaps, heaps/stacks/queues, BSTs, recursion | [[dsa/index\|foundations/dsa/]]                                                                                                              |
| Django, Flask, FastAPI, Pydantic                                                                            | [[backend/frameworks/index\|backend/frameworks/]] |
| NumPy, pandas, plotting                                                                                     | [[machine-learning/02-python-and-data-tools/index\|Python and Data Tools]]                                                                            |
| Git, clean code, paradigms                                                                                  | [[git/index\|git/]], [[concepts/01-best-practices/index\|best practices]], [[programming-fundamentals/14-programming-paradigms\|paradigms]] |

**Deliberately skipped** — the alternative-framework long tail (Tornado, Sanic, Pyramid, aiohttp, gevent, Plotly Dash), the formatter/doc long tail (yapf, sphinx, doctest, tox, pyre). **These are lookups, not understanding**; their own documentation covers them.

## Try it yourself

1. **Reproduce the mutable-default and late-binding traps in a REPL.** Two minutes, and lessons 02 and 04 stop being warnings and become memories.
2. **Profile something real** with `cProfile`, then `line_profiler` on the hot function. **Then fix it and measure again.** Lesson 14 means nothing without the second measurement.
3. **Take one loop and vectorise it** with NumPy. Time both. The claim is 10–100× faster; check it.
4. **Add `mypy` to one existing module** and count what it finds. That number is the argument for lesson 08.
5. **Write a decorator with arguments** from scratch, without copying. The three levels of nesting are the part that doesn't stick from reading.
6. **Benchmark `threading` against `multiprocessing`** on one CPU-bound and one I/O-bound task. Lesson 12's table, checked in ten minutes.

## About this subject

- **Level:** beginner to advanced. If Python is your first language, start with [[programming-fundamentals/index|programming fundamentals]].
- **Sources:** checked against the [roadmap.sh Python track](https://roadmap.sh/python). Python is the language used across the [[machine-learning/index|ML subject]] and everyday automation, so most of this has been used for real.
- **Checked:** every complete example and every exercise solution was run on Python 3.14; timings were measured on one machine and are labelled that way. The capstone programme was built and run.
- **Not covered yet:** the free-threaded build, PyPy, Cython and PyO3, `multiprocessing` at real scale, packaging as a publisher (building and uploading to PyPI), and writing C extensions. Metaclasses and descriptors are left out on purpose: rarely needed, often misused.

## Related

- [[languages/index|languages/]] — all the language subjects
- [[practicals/dynamically-typed-programming-language-in-python/index|A Dynamically Typed Programming Language in Python]]: use Python to build a small programming language, in five lessons
- [[backend/frameworks/index|Choosing a Python framework]]
- [[languages/06-python/interview/index|Python interview prep]]: what interviewers ask about all this.
