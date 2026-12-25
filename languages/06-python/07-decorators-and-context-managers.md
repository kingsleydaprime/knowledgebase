---
id: b6404e4c-2da0-4459-8e8b-78ce49fd06b6
---

# Decorators and Context Managers

**A decorator takes a function and returns a replacement; a context manager guarantees setup and cleanup around a `with` block.**

## Before you start
<!-- bite: af73c9c4-066b-4ca5-acfd-98cb24b3d0d4 -->

You should be able to write a function that returns a closure from [[languages/06-python/04-functions-and-scope|04 — Functions and Scope]], treat functions as objects from [[languages/06-python/02-the-data-model|02 — The Data Model]], and write a class with dunder methods from [[languages/06-python/05-classes-and-the-object-model|05 — Classes and the Object Model]]. You have also already used a context manager every time you wrote `with open(...)`.

After this lesson you will be able to:

1. Write a decorator with `functools.wraps`, and say what breaks when `return` or `wraps` is missing.
2. Write a decorator with arguments, explaining why it needs one more layer of nesting.
3. Write both forms of context manager, and predict commit or rollback from what `__exit__` returns.
4. Choose `suppress`, several managers in one `with`, or an `ExitStack` for the job in front of you.

## What decorators and context managers are
<!-- bite: ff370c11-7a3e-4909-b959-ce024cebc6d0 -->

[[languages/06-python/04-functions-and-scope|Lesson 04]] ended with functions returning closures that remember captured variables. What happens when the closure a function returns *replaces* the function in its caller's hands? And what happens when the setup and cleanup around a block of code matter as much as the code itself? A decorator wraps a function so every caller gets extra behaviour — logging, timing, retrying, registering a route — without the function's own code changing. A context manager wraps a block so the setup runs on the way in and the cleanup runs on the way out, even when the block raises.

## Think of it like this
<!-- bite: 2dba0ead-8721-4ec2-93eb-52099fc48be6 -->

Think of decorator as shrink-wrapping a parcel and context manager as a cloakroom ticket. The parcel inside is unchanged, but every hand that receives it gets the wrapping too, with the label still facing out. For the cloakroom, you hand something over, somebody runs the setup desk while you are inside, and you are guaranteed to get your coat back on the way out — the ticket is the entering half, and handing it back is the exiting half.

**Where the analogy stops working.** Wrapping is code that runs on every single call, in order, and can return a different value, raise, or retry. And a cloakroom ticket cannot promise anything: the guarantee comes from the `with` statement itself, which calls the exiting method on every path out — clean, raising, or returning early.

## Where we stopped
<!-- bite: 253d9f97-80f0-4ca2-b7fc-69b922138bd1 -->

`python-course/` holds the [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/05-classes-and-the-object-model|lesson 05]] scripts, ending with `account.py`, `money.py`, `circle_point.py` and `mro_walk.py`, plus [[languages/06-python/06-iterators-generators-and-comprehensions|lesson 06]]'s `iterator_trace.py`, `log_pipeline.py` and `running_totals.py`. Nothing in the folder wraps a function or guarantees cleanup yet. This lesson adds four scripts: a wrapping decorator, a retry decorator with arguments, cached `fib`, and a transaction context manager.

## Terms used in this lesson
<!-- bite: e8ffa0c4-0081-46e3-90f2-7a8f13359c3b -->

1. **Decorator**: A function that takes a function and returns a replacement function. The `@` line is sugar for rebinding the name to that replacement.
2. **Wrapper**: The replacement function a decorator returns. Callers call the wrapper; the wrapper calls the original.
3. **`functools.wraps`**: A decorator for the wrapper itself. It copies `__name__`, `__doc__` and `__wrapped__` from the original onto the wrapper, so help, debuggers and tracebacks still see the real function.
4. **Decorator with arguments**: A decorator factory. `@retry(times=3)` calls `retry(3)` first, and the value it returns is the decorator that wraps the function.
## Terms used in this lesson: the managers
<!-- bite: 8e219974-dc1e-43e2-900c-72e023fe83c9 -->

5. **Context manager**: An object that sets something up when a `with` block is entered and guarantees its cleanup when the block is left, however it is left.
6. **`__enter__` and `__exit__`**: The two methods behind the `with` statement. `__enter__` returns the value bound after `as`; `__exit__` receives the exception information, or three `None` values on a clean exit.
7. **Generator-based context manager**: A function decorated with `@contextmanager` where everything before `yield` is setup, the yielded value is the `as` target, and everything after it is teardown.
8. **ExitStack**: A context manager that enters other context managers dynamically. Use it when the number of managers is not known until runtime.

## Decorators
<!-- bite: c4df1d14-8b27-4ec4-b256-17fa42dff9b7 -->

A decorator is **a function that takes a function and returns a replacement.** That's all. The `@` syntax is sugar — this fragment shows the shape, with `log_calls` and the body standing for yours:

```python
@log_calls
def process(x): ...

# is exactly
def process(x): ...
process = log_calls(process)
```

The second form is the one to keep in your head: define the function, then rebind its name to the decorator's return value. Everything after this section is that one rebinding, done carefully.

**Done when** you can rewrite any `@name` line as `function = name(function)` without pausing.

## Decorators: writing one that is correct rather than nearly correct
<!-- bite: 21432f50-7242-4ee5-833b-c0b695a0811c -->

```python
import functools

def log_calls(func):
    @functools.wraps(func)                      # ← don't skip this
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper
```

Three details make it correct rather than nearly correct:

- **`*args, **kwargs`** so the wrapper accepts any signature the original had.
- **`return result`** — forgetting this makes every decorated function return `None`, a maddening bug because the function itself is fine when called directly.
- **`@functools.wraps(func)`** copies `__name__`, `__doc__` and `__wrapped__` onto the wrapper. Without it, every decorated function is named `wrapper` in tracebacks, docs and debuggers.

**Done when** you can name all three details and say, for each one, the exact symptom its absence produces.

## Decorators: with arguments, one more layer
<!-- bite: 7c02ab8e-f879-43f0-8ce5-765c7cb72bbc -->

**A decorator with arguments needs one more layer**, because `@retry(times=3)` is called *first*, and its return value is the decorator:

```python
def retry(times=3):
    def decorator(func):
        @functools.wraps(func)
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

## Decorators: with arguments: reading the layers
<!-- bite: 0bce275e-1a13-4c2a-844c-eabad3c8c1fd -->

Read it outside-in, one call at a time. First `retry(times=3)` runs and returns `decorator`. Then `decorator(func)` runs and returns `wrapper`. Only then does any caller's call reach `wrapper`. That outside-in order — factory, decorator, wrapper — is the whole trick, and the part that doesn't stick from reading is exactly those three nestings.

**Done when** you can predict, for `@retry(times=2)` on a function that always raises, that callers see two attempts and then the original exception.

## Decorators: when they run, and the ones you will meet
<!-- bite: 47e8b3a0-463d-4bb7-8b12-5f24a45916ca -->

**Decorators run at import time**, not call time. `@app.route("/users")` registers the route when the module is imported — which is why import order matters in web frameworks and why a route in a module nobody imports simply doesn't exist. The wrapping line `process = log_calls(process)` executes while the module loads; only the wrapper's body waits for a call.

## Decorators: the ones you will meet
<!-- bite: aff0f33e-5813-4d53-8ca0-453a4717e765 -->

Fragment — names only, showing the decorations you will keep meeting. `@property`, `@staticmethod` and `@classmethod` are built in and belong to [[languages/06-python/05-classes-and-the-object-model|lesson 05]]'s classes; `@dataclass` is there too:

```python
@property                                   # built-in, → note 05
@staticmethod                                 # built-in, → note 05
@classmethod                                  # built-in, → note 05
@functools.cache                              # memoise (3.9+); lru_cache before that
@functools.singledispatch                     # dispatch on argument type
@dataclass                                    # → note 05
@pytest.fixture                              # → note 13
@pytest.mark.parametrize                     # → note 13
@app.get("/users")                            # FastAPI/Flask routing
```

**`@functools.cache` is the highest-value one-liner in the standard library.** It turns exponential recursion linear by remembering results — that's memoisation → [[programming-fundamentals/09-recursion-and-the-call-stack|recursion]]. Two cautions: arguments must be hashable, and an unbounded cache on a long-running process is a memory leak — use `@lru_cache(maxsize=1000)` when the input space is large.

**Done when** you can say which line of a decorated module runs at import and which waits for a call, for a route decorator and for `log_calls` alike.

## Context managers
<!-- bite: e957e98f-8ce5-40c8-8ac6-bab0b02c5124 -->

`with` guarantees that setup and teardown both happen, **even if the body raises**. Fragment — `process` stands for your own body:

```python
with open("data.txt") as f:
    process(f)
# f is closed here — exception or not
```

Without it you need `try/finally` every time, and one forgotten `finally` leaks a file handle, a lock, or a database connection.

**Why "the file gets closed anyway" is not good enough:** CPython closes it when the last reference goes away, which usually happens promptly — but that's refcounting, an implementation detail. On PyPy it happens whenever the garbage collector runs, which might be much later. Code that relies on it works locally and leaks in production.

**Done when** you can explain, in one sentence, why `with` is a guarantee while "it gets closed anyway" is only a habit of one implementation.

## Context managers: writing one with contextmanager
<!-- bite: 26767e8f-ac04-455c-bf93-2695cb400af4 -->

The easy way needs two imports, and this definition is a complete program on its own:

```python
import time
from contextlib import contextmanager

@contextmanager
def timer(label):
    start = time.perf_counter()
    try:
        yield                                  # the with-body runs here
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f}s")
```

**Everything before `yield` is setup; everything after is teardown.** The `try/finally` is what makes it exception-safe — without it, an exception in the body skips your cleanup entirely, because the generator is resumed with the exception thrown in at the `yield` point and a bare following line may never run.

**Done when** you can point at the three parts — setup, `yield`, teardown — and say which value the `as` name receives.

## Context managers: the class form
<!-- bite: ccdb13fc-d346-48d0-bcc0-1121375c5d8f -->

The class form, when you need state or to suppress exceptions. Fragment — `self.conn` stands for a connection your own class holds:

```python
class Transaction:
    def __enter__(self):
        self.conn.begin()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()
        return False        # False = re-raise; True = suppress the exception
```

## Context managers: returning True suppresses
<!-- bite: 58c83134-d91d-4840-b879-c66b79e36461 -->

**Returning `True` from `__exit__` swallows the exception.** Almost always wrong, and the mechanism behind `contextlib.suppress`. Return `False` — or nothing — unless swallowing is the documented purpose of the manager. Note what `__exit__` receives: on a clean exit all three arguments are `None`; on a raising exit they describe the exception, which is why the commit-or-rollback decision can be made there.

**Done when** you can predict commit versus rollback, and propagation versus suppression, for a body that returns normally and for a body that raises `ValueError`.

## Context managers: the useful ones
<!-- bite: 41cc175e-b361-4269-8052-37414284d2d4 -->

Fragment — the three shapes, with `os`, `path` and your own paths standing in:

```python
from contextlib import suppress, nullcontext, ExitStack

with suppress(FileNotFoundError):
    os.remove(path)                    # try/except/pass, honestly

with open("a") as a, open("b") as b:   # several at once
    ...

with ExitStack() as stack:             # a variable number, not known upfront
    files = [stack.enter_context(open(p)) for p in paths]
```

## Context managers: beyond files, the rule of thumb
<!-- bite: 13385bd0-2018-423b-a416-60b1426c6f96 -->

Beyond files: `threading.Lock`, database transactions and sessions, `tempfile.TemporaryDirectory`, `unittest.mock.patch`, `torch.no_grad()`, changing directory, and any "set something, guarantee it's put back" pattern. `nullcontext` is the do-nothing manager you use when the code path sometimes needs a manager and sometimes doesn't, so both branches share one shape.

**The rule of thumb: if a resource must be released, or a global must be restored, it wants a context manager.** It's the Python answer to what [[languages/05-cpp/04-classes-and-raii|C++ calls RAII]] — with the scope stated explicitly rather than tied to an object's lifetime. [[languages/06-python/09-errors-and-exceptions|Lesson 09]] picks up what `__exit__` receives when the body raises.

**Done when** you can choose between `suppress`, one `with` naming several managers, and an `ExitStack` for a list of paths whose length you don't know yet.

## Worked example 1: a logging decorator, and the bug it hides
<!-- bite: db205ba9-866d-4fdb-a145-8dd5711b67fb -->

Save as `decorator_wrap.py` in `python-course/` and run it. Predict each printed line before you run:

```python
import functools


def log_calls(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper


@log_calls
def process(x):
    """Add one."""
    return x + 1


print("name:", process.__name__)
print("doc:", process.__doc__)
print("result:", process(41))


def forgetful(func):
    def wrapper(*args, **kwargs):
        func(*args, **kwargs)          # calls it, then throws the answer away

    return wrapper


@forgetful
def add(a, b):
    return a + b


print("forgetful result:", add(1, 2))
```

The first three lines name `process`, quote its docstring, and return $42$ — evidence that `wraps` copied the metadata and `return result` carried the value back. The last line prints `forgetful result: None`: the same decorator without `return` computes $1 + 2$ and discards it.

## Worked example 1: a logging decorator, and the bug it hides: the trace
<!-- bite: 4e3f819f-6cac-475b-b810-b2ac0f6ab7d1 -->

One call at a time: `process = log_calls(process)` rebinds the name at import; `process(41)` reaches the wrapper, which prints `calling process`, runs the real function to get $42$, prints `process returned 42`, and returns $42$ to the caller. The `forgetful` wrapper does the first and third steps but lets the result fall off the end, so its caller receives `None`.

## Seeing the wrapping
<!-- bite: 441d1d9e-bf73-47d4-a30c-3e4f3bc8986a -->

The call path in one picture: caller, wrapper, real function, wrapper again — with the metadata still naming the real function.

![A decorator wrapping trace: the caller reaches the wrapper first, the wrapper logs calling process, the real process returns 42, the wrapper logs process returned 42 and returns it, and wraps keeps the name process while a wrapper that forgets to return hands back None](images/py-decorator-wrap.svg)

## Worked example 2: a decorator with arguments
<!-- bite: fe996cc4-c561-42f4-be9a-3dc33c3d8b35 -->

Save as `retry_with_args.py` and run it:

```python
import functools


def retry(times=3):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == times - 1:
                        raise
        return wrapper
    return decorator


attempts = [0]


@retry(times=3)
def flaky():
    attempts[0] += 1
    if attempts[0] < 3:
        raise ValueError("still warming up")
    return "ok"


print("flaky:", flaky())
print("attempts:", attempts[0])
print("name:", flaky.__name__)
```

Three calls happen at import and call time in this order: `retry(times=3)` returns the decorator, `decorator(flaky)` returns the wrapper, and `flaky()` runs the wrapper, which calls the real function until attempt $3$ succeeds — so the program prints `ok`, `3`, and `flaky`. Had the function always raised, the wrapper would re-raise after the third attempt instead of returning `None` quietly.

## Worked example 3: cache turns fib linear
<!-- bite: 1e320b7e-a729-4ed3-a01f-981de910f457 -->

Save as `fib_cache.py` and run it. The uncached version counts its own calls; the cached one reports through `cache_info()`:

```python
import functools

plain_calls = [0]


def fib_plain(n):
    plain_calls[0] += 1
    return n if n <= 1 else fib_plain(n - 1) + fib_plain(n - 2)


@functools.cache
def fib(n):
    return n if n <= 1 else fib(n - 1) + fib(n - 2)


print("fib(10):", fib_plain(10), "plain calls:", plain_calls[0])
print("fib(10):", fib(10), "cache info:", fib.cache_info())
```

The plain version makes $177$ calls to compute one number — each call spawning two more. The cached version computes each of the $11$ values from $0$ to $10$ once (`misses=11`) and answers the other $8$ requests from the cache (`hits=8`). Both print $55$; the difference is entirely in how many times the body ran. Remember the cautions from the step above: arguments must be hashable, and on a long-running process an unbounded cache is held memory — `@lru_cache(maxsize=1000)` when the input space is large.

**Done when** you can explain the $177$ against the $11$, and say which cache decorator you would pick for a server that runs all month.

## Worked example 4: commit, rollback, and teardown on the way out
<!-- bite: fbb601d0-6f21-4eb5-a25c-583fbb567c44 -->

Save as `context_transaction.py` and run it. The connection is a fake that only records what it was told; the manager behaviour around it is real:

```python
import contextlib
import os
import tempfile


@contextlib.contextmanager
def traced(label):
    print(f"{label}: setup")
    try:
        yield label
    finally:
        print(f"{label}: teardown")


class FakeConn:
    def __init__(self):
        self.log = []

    def begin(self):
        self.log.append("begin")

    def commit(self):
        self.log.append("commit")

    def rollback(self):
        self.log.append("rollback")


class Transaction:
    def __init__(self, conn):
        self.conn = conn

    def __enter__(self):
        self.conn.begin()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()
        return False


try:
    with traced("job"):
        print("job: body")
        raise ValueError("boom")
except ValueError:
    print("caller caught it")

clean = FakeConn()
with Transaction(clean):
    pass
print("clean log:", clean.log)

failed = FakeConn()
try:
    with Transaction(failed):
        raise ValueError("boom")
except ValueError:
    print("failed log:", failed.log)

with tempfile.TemporaryDirectory() as tmp:
    missing = os.path.join(tmp, "not-there.txt")
    with contextlib.suppress(FileNotFoundError):
        os.remove(missing)
    print("suppress: no exception escaped")
```

Trace it: `traced` prints setup, the body prints and raises, the `finally` prints teardown anyway, and only then does the caller catch. The clean transaction begins and commits; the failing one begins, rolls back, and — because `__exit__` returns `False` — the `ValueError` propagates to the caller. The last block removes a file that does not exist inside `suppress`, and nothing escapes.

## Seeing enter and exit
<!-- bite: 22b1e636-8a5f-49a4-b278-464ef223e14a -->

The transaction picture: enter begins, and the exit path is chosen by whether an exception was recorded.

![A context manager around a body: entering runs the setup and begins the transaction, a clean body commits on exit, and a raising body rolls back on exit with exit returning False so the exception propagates while the teardown still ran](images/py-context-manager.svg)

## The Python in this lesson
<!-- bite: 1d98b995-3e5f-4dc0-9142-5ada0be62854 -->

1. **`@decorator` sugar**: `def f` followed by `f = decorator(f)`, executed at import time. The wrapper's body is the only part that waits for a call.
2. **`functools.wraps(func)`**: Copies `__name__`, `__doc__`, `__module__`, `__qualname__`, `__dict__` and sets `__wrapped__`. Skip it and every wrapped function is called `wrapper` by tracebacks and debuggers.
3. **`functools.cache` and `lru_cache`**: Memoisation decorators. `cache` is unbounded; `lru_cache(maxsize=...)` bounds it. Arguments must be hashable.
4. **`contextlib.contextmanager`**: Turns a generator function into a context manager — before `yield` is setup, after it is teardown, and the `try/finally` around the `yield` is what makes teardown exception-safe.
5. **`__enter__` / `__exit__`**: `__enter__`'s return value binds after `as`. `__exit__` receives `(exc_type, exc_val, exc_tb)` — three `None` values on a clean exit — and its truthy return suppresses.
6. **`suppress`, `ExitStack`, `nullcontext`**: `suppress` swallows the named exceptions honestly; one `with` can enter several managers; `ExitStack.enter_context` enters a manager chosen at runtime.

## Common pitfalls and traps
<!-- bite: 42127ff0-4353-4e1e-97bc-0fe714241bda -->

1. **Forgetting `return result`.** The wrapper calls the real function and throws the answer away, so every decorated call returns `None` while the function looks perfect in isolation.
2. **Skipping `@functools.wraps`.** Tracebacks, `help()` and debuggers all say `wrapper`. The bug hides until something fails.
3. **Expecting decoration at call time.** The rebinding `f = decorator(f)` runs at import. A route in a module nobody imports does not exist, and import order decides registration order.
4. **Trusting refcounting to close files.** CPython usually closes promptly when the last reference goes; PyPy waits for the garbage collector. `with` is the guarantee, the habit is not.
5. **Dropping the `try/finally` around `yield`.** An exception in the body is thrown in at the `yield`; without the `finally`, teardown after it is skipped entirely.
6. **Returning `True` from `__exit__` by reflex.** That suppresses the body's exception. It is almost always wrong, and it is the mechanism `suppress` uses on purpose.

## Check your understanding
<!-- bite: d1cf3832-236c-4d31-b272-5ede07719f37 -->

Try each one before you open the answer.

1. <!-- q: mcq id="98639fb6" -->
   `@log_calls` sits above `def process(x)`. What does Python do with that line?

   - [ ] It calls `log_calls` every time `process` is called
   - [x] It rebinds `process` to `log_calls(process)` when the module is imported
   - [ ] It records `log_calls` as documentation on `process`

   <details><summary>Answer</summary>

   The second. `@log_calls` is sugar for `process = log_calls(process)` executed at import time; the wrapper's body is what runs later, per call.

   </details>

2. <!-- q: exact id="b7465f97" answer="wrapper" -->
   A decorator without `functools.wraps` gives its wrapper what `__name__` in tracebacks and debuggers?

   <details><summary>Answer</summary>

   `wrapper` — the literal name of the inner function. `functools.wraps` is what copies the original's `__name__` and `__doc__` across.

   </details>

3. <!-- q: gap id="3cb82cdd" answers="None" -->
   A wrapper calls the real function but has no `return` statement for its result. Every decorated call returns ___.

   <details><summary>Answer</summary>

   `None`. A function with no `return` of a value falls off the end and returns `None`, however good the computation inside was.

   </details>

4. <!-- q: mcq id="59a4df0d" -->
   For `@retry(times=3)`, which call happens first?

   - [ ] `wrapper(...)` with the caller's arguments
   - [ ] `decorator(func)`
   - [x] `retry(times=3)`, which returns the decorator

   <details><summary>Answer</summary>

   `retry(times=3)` runs first and returns `decorator`; then `decorator(func)` returns the wrapper. That extra first call is why a decorator with arguments needs another nesting level.

   </details>

5. <!-- q: mcq id="c933c2fd" -->
   A class-based context manager's `__exit__` returns `True` after a body raised `ValueError`. What does the caller see?

   - [ ] The `ValueError` propagates unchanged
   - [x] Nothing — the exception is suppressed
   - [ ] A `TypeError` about the return value

   <details><summary>Answer</summary>

   Nothing. A truthy return from `__exit__` suppresses the exception — the mechanism behind `contextlib.suppress`, and almost always wrong when it happens by accident.

   </details>

6. <!-- q: open id="9b867865" -->
   A web framework registers `@app.get("/users")` at import time. A colleague puts that route in a module that nothing imports. Predict what the running app serves at `/users`, and name the line that decides it.

   <details><summary>Answer</summary>

   Nothing — a $404$. Registration happens when the decorator line executes during import, `app.get("/users")(users)`. A module nobody imports never executes it, so the route never exists.

   </details>

## Check your understanding: worked problems
<!-- bite: 8c789dc2-ebd0-47a7-9520-25e858181994 -->

1. <!-- q: exact id="f2dee27f" answer="process returned 42" -->
   A `log_calls` decorator prints `calling process`, calls a function returning `x + 1`, and prints `process returned {result!r}`. The caller runs `process(41)`. Type the second printed line exactly.

   <details><summary>Answer</summary>

   `process returned 42`. The wrapper runs the real function on $41$, gets $42$, and the second print formats that result with `!r`.

   </details>

2. <!-- q: exact id="25bdf9c7" answer="3" -->
   `@retry(times=3)` wraps a function that raises on attempts $1$ and $2$ and returns on attempt $3$. How many times did the real function run?

   <details><summary>Answer</summary>

   $3$ times. The wrapper catches the first two failures and calls again; the third call returns, and the wrapper returns that value immediately.

   </details>

3. <!-- q: exact id="d918b839" answer="11" -->
   A fresh `@functools.cache` `fib` is called as `fib(10)`, where `fib` needs `fib(n-1)` and `fib(n-2)`. How many cache misses does `cache_info()` report?

   <details><summary>Answer</summary>

   $11$ misses — one each for the values $0$ through $10$. Every repeated request after that is a hit, which is why the cached version's body runs $11$ times while the plain version's runs $177$ times.

   </details>

4. <!-- q: open id="07b895ac" -->
   A `Transaction` manager begins on entry, commits when `__exit__` sees no exception, rolls back otherwise, and returns `False`. Its body raises `ValueError`. Predict the connection log and what the caller receives.

   <details><summary>Answer</summary>

   The log is `begin`, then `rollback`. `__exit__` received the `ValueError`, rolled back, and returned `False`, so the `ValueError` propagates to the caller — teardown ran, and the error was not swallowed.

   </details>

## Practice — independent task
<!-- bite: 1f34a0ba-3268-4c31-a2f6-4b56ea68b9d2 -->

In your own `python-course/` folder:

1. Write `timed_calls.py`: a decorator factory `@timed(label="job")` whose wrapper times the real call with `time.perf_counter()`, prints `{label}: {elapsed:.3f}s`, returns the real result, and preserves `__name__` with `functools.wraps`. Wrap a function that returns a value and assert both hold.
2. Add a generator-based context manager `note(label, events)` that appends `setup` before `yield label` and appends `teardown` in a `finally`. Use it around a body that raises `ValueError`, catch the error outside, and assert `events == ["setup", "teardown"]` — teardown ran on the raising path too.

**Done when** the timed wrapper returns the real value under the real name, and `note`'s teardown is recorded even though the body raised — with the `ValueError` still visible to the caller.

## Your project so far
<!-- bite: a29219eb-75b0-4bee-b3b0-c09ce96afebe -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges: the floor version and the packages accepted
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
├── decorator_wrap.py      ← worked example 1: log_calls, wraps, the missing return
├── retry_with_args.py     ← worked example 2: a decorator factory with times=3
├── fib_cache.py           ← worked example 3: 177 plain calls against 11 misses
└── context_transaction.py ← worked example 4: commit, rollback, teardown, suppress
```

## Tradeoffs, limits and extensions
<!-- bite: e3c08b47-79e7-48c7-8e18-08fce3de83ab -->

Wrapping buys behaviour at every call site for the price of one more frame and one more thing to read: a decorated function's real signature hides behind `*args, **kwargs`, which is why `wraps` and good annotations matter. Registration decorators make import order load-bearing — powerful for routing, treacherous when a module is simply never imported. Caches trade memory for time and demand hashable arguments; reach for `lru_cache(maxsize=...)` where the input space is large. Context managers keep cleanup exception-safe, but only within the `with` scope: a generator-based manager left unentered cleans nothing, and returning `True` from `__exit__` trades a visible failure for a silent one — the honest way to swallow is `suppress`, which says so in the code.

## Before moving on
<!-- bite: d2fcb638-2073-48bb-93fb-b655085cfd31 -->

A wrapper that returns its result under the real name, a factory that retries three times, a cache that turns $177$ calls into $11$, and a transaction that commits or rolls back on the way out: the two wrapping idioms now run on real code in your folder. The annotations those wrappers wear are the next question — what, exactly, do they check, and when?

**Next:** [[languages/06-python/08-typing-and-type-hints|08 — Typing and Type Hints]]. Hints the interpreter ignores — and the checker that reads them instead.

## Related
<!-- bite: 8bd875c1-3158-4984-a810-064e80741828 -->
- [[languages/06-python/04-functions-and-scope|functions and scope]] — the closures decorators are built from
- [[languages/06-python/09-errors-and-exceptions|errors and exceptions]] — what `__exit__` receives
- [[languages/06-python/05-classes-and-the-object-model|classes]] — `@property` and the dunder protocols
- [[languages/05-cpp/04-classes-and-raii|RAII in C++]] — the same problem, solved by scope

## About this lesson
<!-- bite: e855878e-7cad-493e-9a90-332086a8b7ba -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10) using only the standard library — `decorator_wrap.py`, `retry_with_args.py`, `fib_cache.py` (177 plain calls, cache misses 11, hits 8) and `context_transaction.py` (commit and rollback logs observed). Fragments are labelled where they stand: the `@log_calls` sugar shape, the names-only decoration list, the `open` sketch and the class-form `Transaction` sketch use your own names.
- **Level:** Intermediate. The two idioms that appear in every real Python codebase, and both are simpler than their reputation.

*Source: [reference] — from `functools`, `contextlib` and the language reference.*
