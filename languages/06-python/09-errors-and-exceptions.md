---
id: 1a964a6c-9604-490e-9899-098d5980eac8
---

# Errors and Exceptions

**Python raises exceptions as objects that unwind the call stack to a matching handler, and its idiom is to try the work and handle the failure rather than check first.**

## Before you start
<!-- bite: 774ddf34-8822-4324-90c0-f5652ce26551 -->

You should be able to trace a generator ending in `StopIteration` from [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]], use `finally` through `with` from [[languages/06-python/07-decorators-and-context-managers|07 — Decorators and Context Managers]], and index a dictionary from [[programming-fundamentals/07-collections|collections]].

After this lesson you will be able to:

1. Explain why checking first races with other processes, and why trying first does not.
2. Read the exception hierarchy and predict what a given `except` clause catches.
3. Use `try`, `except`, `else` and `finally` each for its own job, and chain exceptions with `raise ... from`.
4. Write a custom exception carrying structured data, and log a failure with its traceback instead of swallowing it.

## What errors and exceptions are
<!-- bite: 22a8bc9d-d582-467b-8084-c1c9008e6418 -->

[[languages/06-python/08-typing-and-type-hints|Lesson 08]] ended with a wrongly typed value walking into a function and failing, or worse, succeeding, in the body. Failures like that need a channel: something has to stop the computation, say what went wrong, and hand the decision to code that knows what to do about it. Python uses exceptions for that channel, far more readily than most languages — this is a deliberate cultural difference rather than an accident. An exception is an object; `raise` stops the current function and unwinds through its callers until a handler whose type matches is found, or the program ends with a traceback.

## Think of it like this
<!-- bite: c01961dd-ddcf-4ed1-a9b1-ad1285868786 -->

Think of an exception as a fire alarm connected to a lift. When the alarm rings on one floor, the lift stops the current ride and rises floor by floor. On each floor, someone who recognises that exact alarm can stop it and take charge; floors that don't recognise it let the lift rise past. The top floor — the end of the program — is where an unrecognised alarm becomes the loud traceback everyone reads.

**Where the analogy stops working.** Floors in Python do nothing by default: an unwinding exception passes through a function silently unless that function has a matching handler, and a handler that catches too broadly — the bare `except` — stops every alarm including the ones it should never touch.

## Where we stopped
<!-- bite: e54d2b7c-305e-4c66-9b28-d18bb85de0fc -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/08-typing-and-type-hints|lesson 08]], ending with `tax_runtime.py`, `narrowing_check.py`, `protocol_closeable.py` and `generic_and_friends.py`. Its programs already meet exceptions — `StopIteration` in [[languages/06-python/06-iterators-generators-and-comprehensions|lesson 06]], a runtime `TypeError` in [[languages/06-python/08-typing-and-type-hints|lesson 08]] — but meet them incidentally. This lesson adds four scripts: the check-then-use race, the hierarchy in action, chained causes, and a custom application error.

## Terms used in this lesson
<!-- bite: 81ba0b0a-6a6e-4819-b045-43aba191eb7a -->

1. **Exception**: An object carrying a type and a message, created by `raise` or by the interpreter when an operation fails. Raising it unwinds the stack to a handler.
2. **Handler**: An `except` clause. It catches exceptions of the named type and its subclasses, binds the object after `as` if named, and runs instead of the rest of the `try` block.
3. **Traceback**: The report printed when an exception reaches the top unhandled: each frame as "most recent call last", ending with the exception type and message.
4. **LBYL (Look Before You Leap)**: Checking first, then acting — `if os.path.exists(path): open(path)`. The check and the use are two moments, and the world can change between them.
5. **EAFP (Easier to Ask Forgiveness than Permission)**: Trying first and handling failure — open the file inside `try`, catch `FileNotFoundError` if it isn't there. One moment, so no gap for the world to change in.
## Terms used in this lesson: races and causes
<!-- bite: 6bb67381-176b-4ff1-a1e9-bd40c40eaf8b -->

6. **TOCTOU**: Time-of-check to time-of-use. The race window between a check and the act that depends on it, where another process can change the answer.
7. **Chaining**: Raising a new exception from the caught one, `raise ConfigError(...) from e`. The new exception's `__cause__` is `e`, and the traceback names `e` as the direct cause.
8. **Custom exception**: Your own subclass of `Exception`, usually under one application base class, carrying structured attributes for the code that must decide what to do.

## LBYL and EAFP
<!-- bite: a626edc1-0f79-4fe1-b54a-af96307a351b -->

**Look Before You Leap** — check first. Fragment — `process` stands for your own work:

```python
if os.path.exists(path):
    with open(path) as f: ...       # the file can vanish between the two lines
```

**Easier to Ask Forgiveness than Permission** — try it and handle failure (fragment, `path` standing for yours):

```python
try:
    with open(path) as f: ...
except FileNotFoundError:
    ...
```

## LBYL and EAFP: why trying first wins
<!-- bite: 6309a5de-2c9d-4977-9f40-f03ba1d76e0b -->

**EAFP is the Pythonic default**, for two solid reasons rather than taste. **It has no race condition.** The LBYL version above is a TOCTOU bug — time-of-check to time-of-use. Between `exists()` and `open()`, another process can delete the file. In a security context this class of bug is exploitable → [[cybersecurity/06-attacks-and-threats/index|attacks]]. **It's faster in the common case.** No check on the success path; you pay only when it fails.

**Done when** you can point at the gap between the check line and the use line, and say whose deletion fits inside it.

## LBYL and EAFP: the race, slowed down
<!-- bite: 8cde682f-ebff-4a71-a2eb-fe791addaee3 -->

Slow the LBYL version to three modelled steps and the window is visible step by step:

1. `exists()` runs and answers `True` — the file is there *now*.
2. **The window.** Another process runs here: it deletes the file, replaces it with a link to somewhere else, or swaps its permissions.
3. `open()` runs on the strength of step 1's answer — and finds nothing, or the wrong thing, and fails in code that believed it had checked.

EAFP collapses steps 1 and 3 into one attempt. The open either succeeds or raises at the moment of use, and the handler deals with reality as it is, not as it was a moment ago. Worked example 1 simulates step 2 deterministically — deleting the file itself between the check and the use — because a real concurrent race cannot be scheduled on demand. The simulation is labelled as one; the failure it produces is real.

**Done when** you can narrate the three steps for a file, a network connection, and a dictionary key — `if key in d: d[key]` has the same window in multi-threaded code — and say why the try version has no window to narrate.

## The hierarchy
<!-- bite: 728b19f0-4136-47ce-ba18-5d153cf74b7c -->

- `BaseException`
  - `SystemExit`, `KeyboardInterrupt`, `GeneratorExit` — **not** subclasses of `Exception`
  - `Exception`
    - `ArithmeticError` → `ZeroDivisionError`
    - `LookupError` → `IndexError`, `KeyError`
    - `OSError` → `FileNotFoundError`, `PermissionError`, `TimeoutError`
    - `ValueError`, `TypeError`, `AttributeError`, `NameError`
    - `RuntimeError`, `StopIteration`, and the rest

## The hierarchy: why two sit outside Exception
<!-- bite: 57751890-4abf-4d32-9893-3119b9255e12 -->

**`KeyboardInterrupt` and `SystemExit` deliberately sit outside `Exception`** so that `except Exception:` doesn't catch them — otherwise Ctrl+C wouldn't work and `sys.exit()` could be swallowed. This is exactly why you catch `Exception`, never `BaseException`, in ordinary code.

Catching a base class catches its children, so `except OSError` covers `FileNotFoundError` and `PermissionError` both — worked example 2 runs that claim and asks the classes themselves.

**Done when** you can place any exception from this lesson in the hierarchy, and say which `except` clause would catch it.

## Handling
<!-- bite: 8f6976c3-6d9a-47d4-8b09-433d87b237cc -->

Schematic fragment — `risky`, `log`, `commit` and `cleanup` stand for your own functions. Every clause is in its place:

```python
try:
    result = risky()
except (ValueError, TypeError) as e:     # several, one handler
    log.warning("bad input: %s", e)
    raise                                 # re-raise, preserving the traceback
except KeyError as e:
    raise ConfigError(f"missing key {e}") from e     # chain: preserves the cause
else:
    commit(result)                        # runs only if NO exception
finally:
    cleanup()                             # runs always
```

Four clauses, and two are underused — the next bite takes them one at a time.

**Done when** you can name the job of each of the four clauses before reading on.

## Handling: else and finally
<!-- bite: ec546ede-0cab-4dcb-ba8a-49914d816411 -->

**`else` holds the code that should run on success.** Keeping it out of `try` means you don't accidentally catch an exception raised by *that* code rather than by `risky()` — a real and hard-to-spot bug: an exception raised in `else` is **not** caught by the sibling `except` clauses, and propagates to your caller, which is correct. Worked example 3's neighbour below runs exactly that case.

**`finally` always runs** — including on `return` and on an exception propagating. It's what `with` is built on → [[languages/06-python/07-decorators-and-context-managers|note 07]]. Code that must release something belongs there or in a context manager, never only on the happy path.

**Done when** you can predict the order of `else` and `finally` on the success path, and on a path where `try` raises and a handler runs.

## Handling: chaining the cause
<!-- bite: c29d7233-26ea-4f89-8d88-feec101284a1 -->

**`raise ... from e` chains exceptions**, so the traceback shows *"The above exception was the direct cause of the following"*. Raising a bare new exception inside a handler also preserves the original — as `__context__`, shown as "During handling of the above exception..." — but the explicit `from` is what marks a *cause*: it sets `__cause__` to the caught exception and `__suppress_context__` to `True`, so the reader sees one clear chain instead of an accident of timing. Without either form — raising after the handler has finished, or catching and replacing silently — you lose the original cause, which is usually the useful half.

The bare `raise` inside a handler, in the schematic above, is the third move: it re-raises the *same* exception with its traceback intact.

**Done when** you can predict `__cause__`, `__context__` and `__suppress_context__` for both the `from e` and the bare-raise-in-handler versions.

## What not to do
<!-- bite: b77da8c4-7092-4e01-8c99-bf7edbbf8669 -->

Fragment — the anti-pattern itself, with `do_something()` standing for any real work:

```python
try:
    do_something()
except:                          # bare except — catches KeyboardInterrupt too
    pass                         # and silently discards everything
```

**This is the worst line in Python.** It catches every error including your own typos (`NameError`, `AttributeError`), discards the evidence, and continues in an unknown state. The bug then surfaces somewhere unrelated with no trace of where it came from. Note also what a bare `except` catches that `except Exception` does not: `KeyboardInterrupt` and `SystemExit` — the user's own stop signals.

## What not to do: continuing honestly
<!-- bite: 86cd361f-95cb-4799-ab25-90bdbc56d9ff -->

If you genuinely must continue:

```python
try:
    do_something()
except Exception:
    log.exception("do_something failed")     # logs the FULL traceback
```

**`log.exception()` inside a handler records the traceback automatically.** It is the difference between a debuggable incident and a mystery.

**Catch narrowly.** `except Exception` at the top of a request handler or a worker loop is legitimate — it stops one bad request killing the process. Anywhere else it's usually hiding something.

## Custom exceptions
<!-- bite: 3048f24d-2f2e-448a-9e64-552053ec2ba3 -->

```python
class AppError(Exception):
    """Base for everything this application raises."""

class ValidationError(AppError):
    def __init__(self, field: str, message: str):
        self.field = field
        super().__init__(f"{field}: {message}")
```

**A single base class per application is worth doing on day one.** It lets callers write `except AppError` to mean "something *we* raised" as distinct from "something broke", and it costs one line.

Carry structured data as attributes (`self.field`), not just a formatted string — the string is for humans, the attributes are for the code that has to decide what to do.

## Reading a traceback
<!-- bite: a8466d1d-75fe-4a69-98e6-24d21cf93405 -->

```text
Traceback (most recent call last):
  File "app.py", line 42, in main
    process(data)
  File "processor.py", line 17, in process
    return items[key]
KeyError: 'user_id'
```

**"Most recent call last" means read from the bottom.** The last frame is where it broke; the ones above are how you got there.

In a long traceback, most frames are library code — **find the deepest frame that is yours.** That's nearly always where the actual mistake is → [[programming-fundamentals/10-errors-and-debugging|debugging]].

## Exceptions and control flow
<!-- bite: 3ae60f7f-db0c-4e8e-b7f1-afd6d70be09d -->

`StopIteration` ends every `for` loop → [[languages/06-python/06-iterators-generators-and-comprehensions|note 06]]. `KeyError` drives `dict.get`. This is normal here in a way it isn't in Go or Rust, where errors are values → [[languages/02-go/05-errors|Go errors]] and [[languages/03-rust/index|Rust's `Result`]].

**The trade:** exceptions keep the happy path clean and make it easy to *forget* a failure mode, since nothing forces you to handle it. Returned errors are noisier and impossible to ignore silently. Neither is right; know which one you're in.

**Exception groups** ($3.11$+) let one operation raise several at once — mostly relevant to concurrent code, where several tasks fail together. Fragment — the clause shape only:

```python
except* ValueError as eg: ...
```

## Worked example 1: the race, simulated honestly
<!-- bite: 00ed23c5-8b98-4d49-8c33-2a520a5deb17 -->

Save as `eafp_race.py` in `python-course/` and run it. It creates and removes its own temporary file, and labels its simulation as one:

```python
import tempfile
from pathlib import Path


def read_eafp(path):
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return "missing"


with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "config.txt"
    p.write_text("ready", encoding="utf-8")
    print("EAFP present:", read_eafp(p))

    p.unlink()
    print("EAFP after delete:", read_eafp(p))

    # The simulated race: the LBYL check passes, the file goes, the use fails.
    p.write_text("ready", encoding="utf-8")
    print("LBYL check says present:", p.exists())
    p.unlink()                       # the other process, played by this line
    try:
        p.read_text(encoding="utf-8")
    except FileNotFoundError:
        print("LBYL use after the window: FileNotFoundError, unhandled there")
```

The EAFP reads give `ready`, then `missing` — one attempt, one handler, no window. The simulated race gives the honest LBYL failure: the check answered `True`, one line later the file was gone, and the use raised. In real code that middle line is another process, and you do not get to choose when it runs.

**Done when** you can say which line of the simulation stands in for the other process, and why the real version is worse than the simulation.

## Seeing the race
<!-- bite: 841e395e-e948-4551-b094-f847d9c0f085 -->

The three modelled steps against the two EAFP steps: the window exists only where the check and the use are separate moments.

![Look Before You Leap against Easier to Ask Forgiveness than Permission: the check then use version leaves a window where another process can delete the file between the check and the open, while the try version opens directly and handles FileNotFoundError with no window at all](images/py-eafp-race.svg)

## Worked example 2: the hierarchy, asked directly
<!-- bite: 89a02624-ee78-43fd-80f9-b697ae6099ca -->

Save as `hierarchy_catch.py` and run it:

```python
import tempfile
from pathlib import Path


print("FileNotFoundError under OSError:", issubclass(FileNotFoundError, OSError))
print("KeyboardInterrupt under Exception:", issubclass(KeyboardInterrupt, Exception))
print("KeyboardInterrupt under BaseException:", issubclass(KeyboardInterrupt, BaseException))

with tempfile.TemporaryDirectory() as tmp:
    missing = Path(tmp) / "not-there.txt"
    try:
        missing.read_text(encoding="utf-8")
    except OSError as e:
        print("caught by except OSError:", type(e).__name__)

    try:
        raise KeyboardInterrupt
    except Exception:
        print("caught by except Exception — should not print")
    except BaseException as e:
        print("except Exception skipped it; BaseException caught:", type(e).__name__)

try:
    try:
        pass
    except ValueError:
        print("sibling handler — should not print")
    else:
        raise ValueError("from else")
except ValueError as e:
    print("else-branch error propagated:", e)
```

Four claims, all observed: subclass tests answer `True`, `False`, `True`; a missing-file read is caught by the `OSError` handler because `FileNotFoundError` sits under it; `KeyboardInterrupt` passes straight through `except Exception` to the `BaseException` handler that exists in this program only to prove the point; and the error raised in `else` is not caught by its sibling handler, but propagates to the outer one.

**Done when** you can explain each printed line from the hierarchy alone, without running it again.

## Worked example 3: chaining, explicit and implicit
<!-- bite: 3658fbf3-effe-42c5-ba60-305a3087713b -->

Save as `chained_error.py` and run it. The `log.exception` lines go to stderr with their traceback — that noise is the point:

```python
import logging


class ConfigError(Exception):
    pass


def load(key):
    store = {}
    try:
        return store[key]
    except KeyError as e:
        raise ConfigError(f"missing key {key!r}") from e


def load_implicit(key):
    store = {}
    try:
        return store[key]
    except KeyError as e:
        raise ConfigError(f"missing key {key!r}")


try:
    load("user_id")
except ConfigError as e:
    print("explicit cause:", type(e.__cause__).__name__, e.__cause__.args)
    print("explicit context:", type(e.__context__).__name__)
    print("explicit suppress_context:", e.__suppress_context__)

try:
    load_implicit("user_id")
except ConfigError as e:
    print("implicit cause:", e.__cause__)
    print("implicit context:", type(e.__context__).__name__)
    print("implicit suppress_context:", e.__suppress_context__)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("demo")
try:
    1 / 0
except ZeroDivisionError:
    log.exception("divide failed")
```

Trace it: the explicit version prints cause `KeyError` with args `('user_id',)`, context `KeyError`, suppress `True` — the traceback will say the `KeyError` was the direct cause. The implicit version prints cause `None`, context `KeyError`, suppress `False`. The final lines write an `ERROR` record carrying the full `ZeroDivisionError` traceback, because `log.exception` was called inside the handler.

## Seeing the chaining
<!-- bite: a8b67016-cfc7-45cc-b8cc-50b19a6d5baf -->

The two versions side by side: `from e` brands the `KeyError` as the cause; the bare raise leaves it as context.

![Exception chaining traced: a KeyError is caught and a ConfigError is raised from it so the cause is the KeyError and the traceback names it as the direct cause, while a bare raise inside the handler keeps the KeyError only as implicit context](images/py-exception-chaining.svg)

## Worked example 4: a custom error with its field attached
<!-- bite: c568f7a5-7e99-4b90-b361-c66367f30398 -->

Save as `custom_app_error.py` and run it:

```python
class AppError(Exception):
    """Base for everything this application raises."""


class ValidationError(AppError):
    def __init__(self, field, message):
        self.field = field
        super().__init__(f"{field}: {message}")


def validate_user(name, age):
    if not name:
        raise ValidationError("name", "must not be empty")
    if age < 0:
        raise ValidationError("age", "must not be negative")
    return {"name": name, "age": age}


def lookup(store, key):
    return store[key]


try:
    validate_user("", -1)
except AppError as e:
    print("caught as AppError:", type(e).__name__)
    print("field attribute:", e.field)
    print("message:", e)

try:
    lookup({}, "user_id")
except KeyError as e:
    print("lookup failed:", type(e).__name__, e.args)

print("valid:", validate_user("Ada", 36))
```

One handler catches both custom errors because both sit under `AppError`; the deciding code reads `e.field` — `"name"` here, because validation stops at the first failure — rather than parsing the message string. And the `lookup` failure shows the traceback-reading skill in miniature: the deepest own frame is `return store[key]`, and the exception type names the missing key.

**Done when** you can say what `except AppError` catches that `except ValidationError` would miss, and which attribute carries the machine-readable part.

## The Python in this lesson
<!-- bite: 7e911655-7c86-4dbb-8312-6c64c728185b -->

1. **`try` / `except` / `else` / `finally`**: `except` matches by type and subclass; `else` runs only on success and its errors escape sibling handlers; `finally` runs on every exit path, including `return`.
2. **`raise` and bare `raise`**: Bare `raise` inside a handler re-raises the caught exception with its traceback intact.
3. **`raise ... from e`**: Sets `__cause__` to `e` and `__suppress_context__` to `True`. A bare new raise inside a handler sets only `__context__`.
4. **`BaseException` versus `Exception`**: `SystemExit`, `KeyboardInterrupt` and `GeneratorExit` sit outside `Exception` on purpose. Catch `Exception`; a bare `except` catches all three groups.
5. **`log.exception(...)`**: Inside a handler, logs at error level with the current traceback attached. Outside a handler it has no traceback to attach.
6. **`except*`**: Exception-group handling from $3.11$, for operations that raise several failures at once, mostly in concurrent code.

## Common pitfalls and traps
<!-- bite: 950c5f63-786b-4a8a-904c-2f3a236129a5 -->

1. **`except:` with `pass`.** The worst line in Python: it catches your typos and `KeyboardInterrupt` too, discards the evidence, and continues in an unknown state.
2. **Catching `BaseException` to be safe.** You have just made Ctrl+C unreliable and `sys.exit()` swallowable. Ordinary code catches `Exception` or narrower.
3. **Checking, then using.** `if key in d: d[key]`, `if os.path.exists(p): open(p)` — the TOCTOU window is the same shape in both, and in a security context it is exploitable.
4. **Raising a replacement without `from`.** The original survives only as context, and the traceback hedges. `raise ... from e` is one clause and says "this was caused by that".
5. **Putting success-only code inside `try`.** Its exceptions then get caught by handlers meant for the risky operation, and surface as the wrong failure.
6. **A custom exception that is only a string.** Put the deciding facts in attributes — `field`, `key`, `path` — and let the message be for humans.

## Check your understanding
<!-- bite: 197679a1-3da3-4fe4-a5b2-4c5b512bbf39 -->

Try each one before you open the answer.

1. <!-- q: gap id="24f1860f" answers="time-of-check to time-of-use" accept="TOCTOU" -->
   The window between `exists()` and `open()`, where another process can delete the file, is the ___ gap.

   <details><summary>Answer</summary>

   Time-of-check to time-of-use — TOCTOU. EAFP removes the gap by making the attempt and the handling one moment.

   </details>

2. <!-- q: mcq id="c187607c" -->
   A handler reads `except Exception:`. Which of these does it catch?

   - [x] `FileNotFoundError`, raised by a missing read
   - [ ] `KeyboardInterrupt`, from Ctrl+C
   - [ ] `SystemExit`, raised by `sys.exit()`

   <details><summary>Answer</summary>

   `FileNotFoundError` — it sits under `OSError`, under `Exception`. `KeyboardInterrupt` and `SystemExit` sit under `BaseException` deliberately, so `except Exception` cannot swallow them.

   </details>

3. <!-- q: exact id="dc895de9" answer="True" -->
   Is `FileNotFoundError` a subclass of `OSError` — so that `except OSError` catches a missing-file read? Answer `True` or `False`.

   <details><summary>Answer</summary>

   `True`. `FileNotFoundError` → `OSError` → `Exception`, which is why one `OSError` handler covers missing files, permission errors and timeouts together.

   </details>

4. <!-- q: mcq id="247399f0" -->
   A `try` block succeeds, so its `else` and `finally` clauses both run, in which order?

   - [ ] `finally`, then `else`
   - [x] `else`, then `finally`
   - [ ] Neither — they are alternatives to `except`

   <details><summary>Answer</summary>

   `else` first, then `finally`. `else` is success-only code kept out of the `try`; `finally` runs last on every path out.

   </details>

5. <!-- q: exact id="ca837fcf" answer="KeyError" -->
   Inside `except KeyError as e:`, code runs `raise ConfigError("missing") from e`. What type is the new exception's `__cause__`?

   <details><summary>Answer</summary>

   `KeyError`. The `from e` marks the caught exception as the direct cause, sets `__suppress_context__` to `True`, and the traceback says so in words.

   </details>

6. <!-- q: open id="f22d20f7" -->
   Why is `except:` followed by `pass` called the worst line in Python? Name three distinct harms, and give the replacement for a failure that genuinely must be continued past.

   <details><summary>Answer</summary>

   It catches everything, including `KeyboardInterrupt` and `SystemExit`; it catches your own mistakes such as `NameError` and `AttributeError` and treats them as the expected failure; and it discards the traceback, so the real bug surfaces later, unrelated and untraceable. The replacement: catch the specific exception you expect, or `except Exception:` with `log.exception(...)` inside the handler, which records the full traceback.

   </details>

## Check your understanding: worked problems
<!-- bite: 27cd4fe1-a71e-4da7-97a5-d5b5c96cb310 -->

1. <!-- q: exact id="13e9118e" answer="missing" -->
   `def read_eafp(path)` tries `path.read_text(encoding="utf-8")` and returns `"missing"` on `FileNotFoundError`. The path does not exist. What does the call return?

   <details><summary>Answer</summary>

   `missing`. The attempt raises `FileNotFoundError` at the moment of use, and the handler converts it — no prior check, and no window for the file to vanish in.

   </details>

2. <!-- q: exact id="b04db046" answer="else, finally" accept="else,finally" -->
   A `try` block completes without raising. Its `else` prints `else` and its `finally` prints `finally`. Type the two printed words in order, comma-separated.

   <details><summary>Answer</summary>

   `else, finally`. Success runs the `else` clause, and `finally` runs afterwards on every exit path — raise, return, or clean completion alike.

   </details>

3. <!-- q: exact id="f0f93835" answer="name" -->
   `validate_user("", -1)` checks the name first and raises `ValidationError("name", ...)` carrying `.field`. What is `e.field` in the `except AppError` handler?

   <details><summary>Answer</summary>

   `name`. Validation stops at the first failure, and the structured attribute — not the message string — is what deciding code reads.

   </details>

4. <!-- q: open id="a75c88bc" -->
   A handler catches `KeyError as e` and runs `raise ConfigError("missing")` with no `from`. Predict `__cause__`, `__context__` and `__suppress_context__` on the `ConfigError`.

   <details><summary>Answer</summary>

   `__cause__` is `None`, `__context__` is the `KeyError`, and `__suppress_context__` is `False`. The chain survives implicitly, and the traceback phrases it as "During handling of the above exception..." rather than naming a direct cause — which is what `from e` would have made it.

   </details>

## Practice — independent task
<!-- bite: 5d6e176e-0a89-4219-8def-50cf6ac6e323 -->

In your own `python-course/` folder, write `safe_config.py`:

1. Define `AppError(Exception)` and `ConfigError(AppError)` whose `__init__` takes a `field` and a message, storing `self.field` and formatting `"{field}: {message}"`.
2. Define `load_config(path)` in the EAFP shape: try to read the text with `encoding="utf-8"`; on `FileNotFoundError as e`, raise `ConfigError("path", ...)` **from** `e`. Then parse the first line after `port=` as an `int`; on `ValueError as e`, raise `ConfigError("port", ...)` from `e`.
3. In a `TemporaryDirectory`, assert: a present file returns its text; a missing file raises `ConfigError` with `field == "path"` and a `FileNotFoundError` `__cause__`; a file with `port=abc` raises with `field == "port"`. Catch through `except AppError` in your asserts to prove the base class works.

**Done when** all three assertions pass, both chained causes are the original exception types, and no bare `except` appears anywhere in the file.

## Your project so far
<!-- bite: 6d2ab9f3-1110-4c60-a38c-2ea020ce9c5a -->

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
├── decorator_wrap.py      ← lesson 07: log_calls, wraps, the missing return
├── retry_with_args.py     ← lesson 07: a decorator factory with times=3
├── fib_cache.py           ← lesson 07: 177 plain calls against 11 misses
├── context_transaction.py ← lesson 07: commit, rollback, teardown, suppress
├── tax_runtime.py         ← lesson 08: wrong types reach the body
├── narrowing_check.py     ← lesson 08: is None and isinstance narrowing
├── protocol_closeable.py  ← lesson 08: structural Closeable, no inheritance
├── generic_and_friends.py ← lesson 08: first[T], Literal, TypedDict, NewType
├── eafp_race.py           ← worked example 1: modelled steps, real file behaviour
├── hierarchy_catch.py     ← worked example 2: subclass tests and sibling else
├── chained_error.py       ← worked example 3: from e against implicit context
└── custom_app_error.py    ← worked example 4: AppError base, field attribute
```

## Tradeoffs, limits and extensions
<!-- bite: d7637c67-0291-4f99-94d3-e9e919cd8b8f -->

**The trade:** exceptions keep the happy path clean and make it easy to *forget* a failure mode, since nothing forces you to handle it. Returned errors are noisier and impossible to ignore silently. Neither is right; know which one you're in. Within Python's choice, the disciplines this lesson ran are the safety rails: catch narrowly, chain with `from`, carry deciding facts as attributes, log with the traceback when you must continue, and keep `else` and `finally` for the jobs only they do. Exception groups extend the same model to concurrent code that fails in several places at once.

## Before moving on
<!-- bite: af67964d-82b2-4edb-9470-f67a84c91707 -->

The race window is closed by trying first, the hierarchy predicts every handler, causes survive translation into your own error types, and a bare `except` will never look harmless again. One piece of every program is still magic: how the name after `import` becomes a module in the first place.

**Next:** [[languages/06-python/10-modules-packages-and-imports|10 — Modules, Packages and Imports]]. The search order, the cache, and why a circular import is a design signal.

## Related
<!-- bite: b5499da2-6a1b-4b45-9ddb-286ae086538e -->
- [[languages/06-python/07-decorators-and-context-managers|context managers]] — `finally`, packaged
- [[programming-fundamentals/10-errors-and-debugging|errors and debugging]] — the language-agnostic version
- [[languages/02-go/05-errors|errors in Go]] — the errors-as-values contrast
- [[backend/08-cross-cutting/index|cross-cutting concerns]] — error handling at an API boundary

## About this lesson
<!-- bite: c0cc0f6c-60d3-40aa-ab1a-394cc0f6cf83 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10) using only the standard library — `eafp_race.py`, `hierarchy_catch.py` (subclass answers, `OSError` catching a missing file, `KeyboardInterrupt` passing through `except Exception`, the `else`-branch propagation), `chained_error.py` (`__cause__`, `__context__` and `__suppress_context__` observed for both forms, `log.exception` traceback written) and `custom_app_error.py`. The TOCTOU window itself is a modelled step list; worked example 1 simulates the competing deletion deterministically and says so. Fragments are labelled: the LBYL/EAFP sketches, the four-clause schematic, the bare-`except` anti-pattern and the `except*` shape.
- **Level:** Intermediate. EAFP, the exception hierarchy, and why `except Exception: pass` is the worst line you can write.

*Source: [reference] — from the Python tutorial and language reference.*
