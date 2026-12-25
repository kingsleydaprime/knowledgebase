---
id: facc2278-28ea-43ed-9d49-af3dc8b85608
---

# Typing and Type Hints

**Type hints are annotations a checker reads but the interpreter ignores, catching mistakes before the program runs.**

## Before you start
<!-- bite: 77246462-2860-4ecd-9048-92bc47296810 -->

You should be able to write functions with parameters, defaults and return values from [[languages/06-python/04-functions-and-scope|04 — Functions and Scope]], read the annotations that lesson introduced, and tell `None` apart from a missing value from [[languages/06-python/02-the-data-model|02 — The Data Model]]. Classes and the difference between deciding by structure and deciding by inheritance come from [[languages/06-python/05-classes-and-the-object-model|05 — Classes and the Object Model]].

After this lesson you will be able to:

1. Show, by running it, that the interpreter ignores annotations — a wrongly typed call reaches the body.
2. Write modern annotations: `list[str]`, `dict[str, int]`, `X | None`, `Callable`, and a generic `TypeVar`.
3. Use narrowing — `is None` early returns, `isinstance`, truthiness and `assert` — so a checker knows what a value is at each point.
4. Choose between `Protocol`, `Any` and `object`, and adopt a checker on an existing codebase without a revolt.

## What typing is
<!-- bite: 4ed5975b-1626-492f-809d-06569575428f -->

The wrappers in [[languages/06-python/07-decorators-and-context-managers|lesson 07]] wore `*args, **kwargs` and no annotations at all, and they worked. So why annotate anything? Python is dynamically typed, and past a certain size that stops being purely a benefit: a function can be called from anywhere, with anything, and the first time a mistake is found is in production. Type hints (PEP 484, Python 3.5+) let you annotate without giving up the dynamism — the program still runs exactly as before, and a separate checker reads the annotations before it ever runs.

## Think of it like this
<!-- bite: eff89352-90b1-47da-b570-f75e57a8a552 -->

Think of annotations as marginal notes for a proofreader, not locks on the kitchen door. You write "this paragraph is a string, this one may be empty" in the margin, and a proofreader checks that every later reference agrees with your notes. The kitchen still cooks whatever ingredient is actually handed to it — the notes never refuse a delivery. A checker like mypy or pyright is that proofreader; your editor's autocomplete is the same proofreader reading over your shoulder while you type.

**Where the analogy stops working.** The proofreader only checks your notes against each other, never against reality: data arriving from a file, a form or an API carries no notes at all. And the notes can simply be wrong — then the proofreader faithfully enforces a wrong claim.

## Where we stopped
<!-- bite: ade98fa7-a39e-48d5-914b-2c3ae08e34ff -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/07-decorators-and-context-managers|lesson 07]], ending with `decorator_wrap.py`, `retry_with_args.py`, `fib_cache.py` and `context_transaction.py`. Its functions run untyped and unchecked. This lesson adds four scripts: the runtime ignoring annotations, narrowing in action, a `Protocol` satisfied structurally, and generics with the small `typing` tools.

## Terms used in this lesson
<!-- bite: e82a2b61-bd23-4507-a3f5-2faedd6f2413 -->

1. **Static type checker**: A tool such as mypy or pyright that reads your annotations and code without running it, and reports disagreements. It never executes your program.
2. **Annotation**: The `: type` beside a parameter or variable, and the `-> type` after a parameter list. The interpreter stores them in `__annotations__` and otherwise ignores them.
3. **Gradual typing**: Annotating part of a codebase, or loosely, while the rest stays dynamic. Unannotated code is simply skipped by the checker.
4. **`Optional[X]`**: This is also written `X | None`. It means the value may be `None` — it does not mean the parameter has a default.
5. **`Callable[[int, str], bool]`**: The annotation for a function value. It reads: takes an `int` and a `str`, returns a `bool`.
## Terms used in this lesson: relating types
<!-- bite: 85b644b4-8867-43da-96a2-69d4c932f811 -->

6. **`TypeVar` and generics**: A type variable such as `T` relates types to each other. `first(items: list[T]) -> T` promises to return the same type the list contains.
7. **Protocol**: A structural typing tool. Any class with the right methods satisfies a `Protocol` — no inheritance and no registration needed. It is duck typing made checkable.
8. **Narrowing**: How a checker follows control flow. After `if value is None: return`, the checker knows the remaining `value` is not `None`; `isinstance`, truthiness and `assert` narrow the same way.
9. **`Any` and `object`**: `Any` disables checking for that value, and spreads silently. `object` means anything too, but forces you to narrow it before use — a checker will not let you call methods on it.

## The syntax
<!-- bite: b68cb357-f723-4a23-bb73-c524d98d9be2 -->

```python
from typing import Optional, Union, Any, Callable, TypeVar, Protocol


def f(n: int, s: str) -> bool:
    return n > len(s)


x: int = 5
names: list[str] = []                    # 3.9+: built-ins are generic
lookup: dict[str, int] = {}
pair: tuple[int, str] = (1, "a")
maybe: str | None = None                 # 3.10+: replaces Optional[str]
either: int | str = 5                    # 3.10+: replaces Union[int, str]
handler: Callable[[int, str], bool] = f  # takes (int, str), returns bool
```

Older code uses `List[str]`, `Dict[str, int]`, `Optional[X]` and `Union[A, B]` from `typing`. **Prefer the modern spellings** — `list[str]`, `X | None` — unless you support Python older than $3.10$.

**`Optional[X]` means `X | None`, not "optional argument".** A parameter with a default is optional; one annotated `Optional` may be `None`. They're independent, and conflating them is the most common misreading of a signature.

## The syntax: the runtime ignores every word of it
<!-- bite: 957a3459-6123-4bde-84d2-20a1049341f1 -->

```python
def calculate_tax(amount: float, rate: float = 0.2) -> float:
    return amount * rate
```

**The interpreter ignores these completely.** That is a genuine design choice rather than a half-measure: adoption is incremental, so you can annotate the parts that benefit and leave a script alone. Two run-verified consequences follow, and the second corrects a claim this lesson used to make:

- `calculate_tax("100", 2)` runs all the way through and produces `"100100"` — a string repeated twice, returned from a function annotated to return `float`. Nothing at the boundary stops it.
## The syntax: the runtime ignores it: the default-rate call
<!-- bite: b3432eaa-22d6-4d8e-a96e-1aab984ac978 -->

- `calculate_tax("100")` with the default rate does **not** produce a repeated string: `"100" * 0.2` raises `TypeError: can't multiply sequence by non-int of type 'float'` inside the body. The wrong type is not refused at the call — it travels in and fails, or silently succeeds, wherever the body happens to use it.

Annotations exist for **static checkers, editors and readers**. At runtime they also sit in `calculate_tax.__annotations__`, which is how the worked example below proves what was stored.

**Done when** you can predict both calls above — the nonsense result and the inside-the-body `TypeError` — and say why neither is a boundary check.

## Why it pays
<!-- bite: 700fe700-8136-4fdc-9c23-d7195cb56ce8 -->

**It catches a real class of bug before running.** The most valuable is `None`. Fragment — `User` stands for your own class, and the checker message in the comment is what a checker reports; it was not produced on the machine behind this lesson (see the checkers section):

```python
def find_user(id: int) -> User | None: ...

user = find_user(5)
print(user.name)          # a checker: Item "None" of "User | None" has no attribute "name"
```

That's the null-dereference bug, caught statically, in a dynamic language. In an untyped codebase it's found in production.

**Editor support transforms.** Autocomplete, go-to-definition and rename stop being guesses, because the editor reads the same annotations the checker does.

**They're documentation that can't rot** — where a checker actually runs, in CI included, a stale annotation is a failing build rather than a quiet lie.

**And they're how you read unfamiliar code fast.** A signature tells you what goes in and out without reading the body.

## The checkers
<!-- bite: 5165794a-81b4-429e-9ba5-eab93d6a7b08 -->

Commands for your terminal. They were not run on the authoring machine for this lesson — neither tool is installed there — so treat the messages in this lesson as reported, and run these yourself to see your own:

```bash
pip install mypy && mypy src/           # the reference implementation
pip install pyright                     # Microsoft's; powers VS Code's Pylance, faster
```

## The checkers: adopting without a revolt
<!-- bite: 9d7e5c35-43ca-4f34-a228-067bcd965a9c -->

**How to adopt on an existing codebase** — the strategy matters more than the tool:

1. Start with `mypy` on **one module**, not the repo
2. Run in **non-strict** mode; unannotated code is simply skipped
3. Annotate **new code and anything you touch**
4. Turn on `disallow_untyped_defs` per-module as each becomes clean
5. Add it to [[devops/05-ci-cd/index|CI]] once it passes

**Do not turn on strict mode across a large untyped codebase.** You get thousands of errors, nobody triages them, and the tool gets removed — the same alert-fatigue failure as everywhere else → [[devops/12-sre-and-platform-engineering/04-devsecops|DevSecOps]].

**Done when** you can give the five adoption steps in order, and say why step 1 is one module rather than the repo.

## The features worth knowing
<!-- bite: 5ee179e4-58fb-4333-b3c9-925408369ac2 -->

**`TypeVar` and generics** — relate types to each other. Fragment — the two spellings, with `T` standing for your type variable. The $3.12$+ spelling declares the variable inline; both forms run identically at runtime, as worked example 4 shows:

```python
def first(items: list[T]) -> T: ...      # returns the SAME type it contains

# 3.12+ has cleaner syntax:
def first[T](items: list[T]) -> T: ...
```

## The features worth knowing: Protocol
<!-- bite: 5b0bf55b-b185-408c-be3f-93863efb2681 -->

**`Protocol` — structural typing, and the one that fits Python best.** Fragment — `Protocol` imported, one method required:

```python
class Closeable(Protocol):
    def close(self) -> None: ...

def cleanup(resource: Closeable) -> None:
    resource.close()
```

**Anything with a `close()` method satisfies this** — no inheritance, no registration. It's duck typing made checkable, and it's the right tool when you'd otherwise force an abstract base class on classes you don't own.

## The features worth knowing: Literal, TypedDict, Final, NewType
<!-- bite: edd15f50-4df3-4b44-ae02-916f37022585 -->

```python
from typing import Final, Literal, NewType, TypedDict


def move(direction: Literal["up", "down"]) -> None: ...   # only these strings


class UserDict(TypedDict):        # a dict with known keys — great for JSON
    name: str
    age: int


MAX: Final = 100                  # reassignment is an error the checker reports
UserId = NewType("UserId", int)   # an int you can't accidentally pass a plain int to
```

Every one of these is a checker promise, not a runtime behaviour; worked example 4 shows it. `Literal` narrows a parameter to named values, `TypedDict` gives a dictionary known keys, `Final` marks one-assignment names, and `NewType` mints a distinct checker-level type.

**Done when** you can match each of the four tools to the promise it makes, and say which of them does anything at runtime.

## Narrowing
<!-- bite: 118a041d-cd24-4a10-8ee5-2556aa79ac48 -->

Checkers follow control flow, which is what makes `| None` ergonomic rather than annoying:

```python
def process(value: str | None) -> str:
    if value is None:
        return "default"
    return value.upper()          # here, the checker knows it's str
```

`isinstance()`, `is None`, truthiness checks and `assert` all narrow. **This is why `if x is None: return` early is better style than a big `else` block** — it narrows for the rest of the function. The runtime behaviour of this exact function is ordinary — worked example 2 runs it — and what narrowing adds is purely the checker's knowledge at the second `return`.

**Done when** you can explain what the checker knows about `value` at the `upper()` line, and which of the four narrowing tools your own code uses most.

## The honest limits
<!-- bite: 4d074922-1ab6-4e9b-bef1-1b0f4ba6eb6c -->

- **No runtime enforcement.** Data from an API, a file or a form is unchecked, whatever you annotated. Validate at the boundary — `pydantic` does this, and it's why FastAPI is built on it → [[backend/frameworks/fastapi/02-the-core-backend/002-fastapi|FastAPI]]
- **Dynamic idioms resist typing.** Heavy `getattr`, monkey-patching and metaclasses fight the checker
- **Third-party stubs vary.** Some libraries ship types; others need `types-requests`-style stub packages; some have nothing
- **Annotations can be wrong.** They're checked against each other, not against reality

**Where the value is:** libraries, shared modules, anything a team touches, anything long-lived. **Where it isn't:** a 40-line script.

## Worked example 1: the wrong type walks straight in
<!-- bite: 769c8611-2b1b-4093-858d-d6c921a97cc7 -->

Save as `tax_runtime.py` in `python-course/` and run it:

```python
def calculate_tax(amount: float, rate: float = 0.2) -> float:
    return amount * rate


print("annotations:", calculate_tax.__annotations__)
print("str times int rate:", calculate_tax("100", 2))
print("correct call:", calculate_tax(100.0))

try:
    calculate_tax("100")
except TypeError as e:
    print("str times default float rate:", type(e).__name__, "-", e)
```

The annotations sit in `__annotations__` for anyone who reads them, and the interpreter reads none of them: the string call with rate $2$ returns `"100100"`, the correct call returns $20.0$, and the string call with the default rate fails *inside* the body with a `TypeError` about multiplying a sequence by a float — repetition never happened, because the multiplier was $0.2$, not an integer.

**Done when** you can explain all three printed results from the one rule — annotations are stored, not enforced.

## Worked example 2: narrowing, run on values
<!-- bite: 12212ed7-ed58-4320-bcba-14abd7279707 -->

Save as `narrowing_check.py` and run it. The checker knowledge is in the comments; the behaviour is the runtime's:

```python
def process(value: str | None) -> str:
    if value is None:
        return "default"
    return value.upper()          # a checker knows value is str here


def label(value: object) -> str:
    if value is None:
        return "none"
    if isinstance(value, str):
        return value.upper()      # a checker knows value is str here
    return "other"


print(process(None))     # default
print(process("hi"))     # HI
print(label(None))       # none
print(label("hey"))      # HEY
print(label(7))          # other
```

Three narrowing tools appear between them: `is None` with an early return, and `isinstance` after starting from `object` — the honest "anything" type, which a checker refuses to let you call `.upper()` on until `isinstance` has narrowed it. At runtime all five calls are just ordinary branching.

## Seeing the narrowing
<!-- bite: 34bad983-54fa-4d1c-a5ba-3702576c7bc8 -->

The whole lesson in one picture: the runtime letting the wrong type in, the checker narrowing after the early return, and a `Protocol` satisfied by structure.

![Type hints checked elsewhere and narrowed in code: the interpreter ignores annotations so a wrongly typed call reaches the body and returns nonsense, a checker narrows a str or None value to str after an is None early return, and a Protocol is satisfied by any class that has a close method](images/py-typing-narrowing.svg)

## Worked example 3: a Protocol satisfied by a stranger
<!-- bite: 934ad144-267b-446e-8e02-f07ea3055af4 -->

Save as `protocol_closeable.py` and run it. `FakeFile` inherits from nothing; it satisfies `Closeable` because it has a `close()` method:

```python
from typing import Protocol, runtime_checkable


@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...


class FakeFile:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def cleanup(resource: Closeable) -> None:
    resource.close()


fake = FakeFile()
cleanup(fake)
print("closed by cleanup:", fake.closed)
print("isinstance fake:", isinstance(fake, Closeable))
print("isinstance object():", isinstance(object(), Closeable))
```

The program prints `True`, `True`, `False`. Two different mechanisms agree: at runtime, `runtime_checkable` lets `isinstance` ask structural questions, and only presence of `close` is tested; at check time, a checker accepts any class whose `close` matches, with no inheritance asked for. Without `@runtime_checkable`, calling `isinstance` against a `Protocol` raises `TypeError` — the decorator exists for exactly that runtime question, and checkers do not need it.

**Done when** you can say why `FakeFile` is accepted twice over, by two different mechanisms, and what would change if you removed inheritance from an abstract-base-class version instead.

## Worked example 4: generics and the small tools, at runtime
<!-- bite: 032071d9-9412-4fbd-8c93-ae87bc836019 -->

Save as `generic_and_friends.py` and run it — Python $3.12$ or newer for the inline `T` spelling:

```python
from typing import Final, Literal, NewType, TypedDict


def first[T](items: list[T]) -> T:
    return items[0]


def move(direction: Literal["up", "down"]) -> str:
    return f"moving {direction}"


class UserDict(TypedDict):
    name: str
    age: int


MAX: Final = 100
UserId = NewType("UserId", int)

sent = [10, 20]
print("first:", first(sent), "same object:", first(sent) is sent[0])
print("move up:", move("up"))
print("move left at runtime:", move("left"))
user: UserDict = {"name": "Ada", "age": 36}
print("user:", user["name"], user["age"])
uid = UserId(5)
print("UserId runtime:", uid, type(uid).__name__, uid == 5)
print("MAX:", MAX)
```

Read the outputs as the honest limits in miniature. `first` returns the very object from the list — generics relate types for the checker and change nothing at runtime. `move("left")` runs and formats its sentence, because `Literal` is not checked at runtime. The `TypedDict` is an ordinary dictionary. `UserId(5)` is a plain `int` that equals $5$.

**Done when** you can point at the `move("left")` line and explain which tool *would* object, and why it didn't get the chance.

## The Python in this lesson
<!-- bite: 2512d53e-227b-4871-a117-a51c872111f1 -->

1. **`__annotations__`**: The dictionary a function or module stores its annotations in. Reading it — as worked example 1 does — is the runtime footprint of a hint.
2. **`list[str]`, `dict[str, int]`, `tuple[int, str]`**: Built-in generics, $3.9$ and later. They replaced `List`, `Dict` and `Tuple` from `typing`.
3. **`X | None`**: The union spelling from $3.10$. `str | None` is `Optional[str]`; neither says anything about defaults.
4. **`def first[T](...)`**: Inline type-parameter syntax from $3.12$. At runtime it creates a `TypeVar` and behaves exactly like the older spelling.
5. **`@runtime_checkable`**: Permits `isinstance` and `issubclass` against a `Protocol`. It tests method presence only, never signatures.
6. **`NewType`**: A callable that returns its argument unchanged at runtime. The distinct type exists only for the checker.

## Common pitfalls and traps
<!-- bite: a6f4102b-ab60-4965-8b7a-231bf1bd10d0 -->

1. **Reading `Optional[X]` as "the argument may be omitted".** It means `X | None`. Optionality of the argument comes from a default value; the two are independent.
2. **Trusting annotations as validation.** Data from outside — a form, a file, an API reply — is unchecked whatever you annotated. Validate at the boundary, with `pydantic` or your own checks.
3. **Reaching for `Any` to silence the checker.** `Any` disables checking and spreads silently through everything it touches. `object` says "anything" honestly and forces a narrowing step.
4. **Strict mode everywhere on day one.** Thousands of errors, no triage, tool removed. One module, non-strict, annotate what you touch — then tighten.
5. **Calling `isinstance` on a `Protocol` without `@runtime_checkable`.** That raises `TypeError` at runtime. The decorator is only for runtime questions; the checker never needed it.
6. **Forgetting which Python your spellings need.** `X | None` is $3.10$+, built-in generics are $3.9$+, inline `first[T]` is $3.12$+. Old spellings in new code, new spellings on old interpreters — both are review comments waiting to happen.

## Check your understanding
<!-- bite: 1eeaed04-bcea-4943-8f34-29e28910990a -->

Try each one before you open the answer.

1. <!-- q: mcq id="d90e81be" -->
   A function is annotated `def f(amount: float) -> float`. A caller passes `"100"` and the rate inside is the int $2$, so the body computes `"100" * 2`. What happens?

   - [ ] The interpreter refuses the call before the body runs
   - [x] The body runs and returns `"100100"` — annotations are not enforced at runtime
   - [ ] The `float` annotation converts `"100"` to $100.0$ first

   <details><summary>Answer</summary>

   The body runs. Annotations are stored in `__annotations__` and ignored by the interpreter; only a static checker would have objected, before the program ran.

   </details>

2. <!-- q: exact id="2c5a186c" answer="None" -->
   `Optional[str]` means a `str`, or what single value?

   <details><summary>Answer</summary>

   `None`. `Optional[X]` is `X | None` — the value may be `None`. It says nothing about whether the argument has a default.

   </details>

3. <!-- q: gap id="1ca963c3" answers="str" -->
   In `def process(value: str | None) -> str:` after `if value is None: return "default"`, a checker knows the remaining `value` is a ___.

   <details><summary>Answer</summary>

   `str`. The early return narrows the union for the rest of the function — that is why this shape reads better than a large `else` block.

   </details>

4. <!-- q: mcq id="0ff45867" -->
   A class `FakeFile` inherits from nothing but defines `close(self)`. A parameter is annotated `Closeable`, a `Protocol` requiring `close`. Passing a `FakeFile` is:

   - [ ] Rejected — it does not inherit the protocol
   - [x] Accepted — structural typing needs the method, not inheritance
   - [ ] Accepted only if registered with the protocol first

   <details><summary>Answer</summary>

   Accepted. A `Protocol` is satisfied by shape: any class with a matching `close` qualifies, with no inheritance and no registration.

   </details>

5. <!-- q: exact id="1e7944e2" answer="object" -->
   You mean "anything at all", but you want the checker to force a narrowing step before any method is called. Which annotation do you write — `Any` or ___?

   <details><summary>Answer</summary>

   `object`. `Any` disables checking and spreads silently; `object` accepts everything but permits no method calls until narrowed, for example with `isinstance`.

   </details>

6. <!-- q: open id="6f40f55e" -->
   You inherit a large untyped codebase and want type checking adopted. Give the first steps, in order, and say why strict mode everywhere is not step one.

   <details><summary>Answer</summary>

   Run a checker on one module, in non-strict mode where unannotated code is skipped; annotate new code and anything you touch; tighten per module (`disallow_untyped_defs`) as each becomes clean; add it to CI once it passes. Strict everywhere produces thousands of untriaged errors, and tools in that state get removed — the adoption fails socially before it fails technically.

   </details>

## Check your understanding: worked problems
<!-- bite: 10666cf2-0e5f-4c18-9d36-5be3103f23f1 -->

1. <!-- q: exact id="9fbb0943" answer="100100" -->
   `def calculate_tax(amount: float, rate: float = 0.2) -> float: return amount * rate`. The caller runs `calculate_tax("100", 2)`. Type the exact return value.

   <details><summary>Answer</summary>

   `100100`. The annotations are ignored at runtime, so the string is multiplied by the int $2$ and repeated twice before being returned as if it were a `float`.

   </details>

2. <!-- q: exact id="1e93dd37" answer="default" -->
   `def process(value: str | None) -> str:` returns `"default"` when `value is None`, else `value.upper()`. What does `process(None)` return?

   <details><summary>Answer</summary>

   `default`. The `is None` branch returns immediately — which is also the branch after which a checker narrows `value` to `str` for the rest of the function.

   </details>

3. <!-- q: exact id="36ae2fb1" answer="a" -->
   `def first[T](items: list[T]) -> T: return items[0]`. What does `first(["a", "b"])` return?

   <details><summary>Answer</summary>

   `a`, the first element — the very object stored in the list. The generic promise, that the return type matches the element type, is the checker's; the runtime just returns `items[0]`.

   </details>

4. <!-- q: open id="1d52d21d" -->
   `def move(direction: Literal["up", "down"]) -> str: return f"moving {direction}"` is called as `move("left")`. Predict the runtime result, and name what objected — or would have.

   <details><summary>Answer</summary>

   At runtime it returns `moving left`: `Literal` is a checker promise, not a runtime check, so nothing objects while the program runs. A static checker run beforehand would report `"left"` as incompatible with `Literal["up", "down"]`.

   </details>

## Practice — independent task
<!-- bite: 22adc464-5344-43f3-8004-bdfe01927628 -->

In your own `python-course/` folder, write `typed_practice.py`:

1. `balance_after(amount: float, fee: float | None) -> float` — return `amount` when `fee is None`, else `amount - fee`, with the early-return narrowing shape from this lesson.
2. A `Closeable` protocol and a `cleanup(resource: Closeable)` that calls `resource.close()`, exercised on a fake class of your own that inherits from nothing.
3. A generic `first_item(items: list[T]) -> T` in the $3.12$ spelling if your Python allows it.

Assert the runtime results: `balance_after(100.0, None) == 100.0`, `balance_after(100.0, 2.5) == 97.5`, the fake ends closed, and `first_item` returns the identical first object.

**Done when** every assertion passes under plain `python3`, and you can list two findings a checker would report on this file that the runtime never raised — for instance a `Literal` violation or a plain `int` passed where a `NewType` was declared.

## Your project so far
<!-- bite: 710aa60a-4970-49ab-9694-0f02a0451b72 -->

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
├── tax_runtime.py         ← worked example 1: wrong types reach the body
├── narrowing_check.py     ← worked example 2: is None and isinstance narrowing
├── protocol_closeable.py  ← worked example 3: structural Closeable, no inheritance
└── generic_and_friends.py ← worked example 4: first[T], Literal, TypedDict, NewType
```

## Tradeoffs, limits and extensions
<!-- bite: 73c29449-e6b2-4078-a124-cbca91451b66 -->

Gradual typing buys checker and editor value at the price of a second, disagreeable reader for your code — one that knows nothing about data arriving at runtime. That is why the honest limits in this lesson are load-bearing: annotations are checked against each other, not against reality, heavy `getattr` and monkey-patching fight the checker, and third-party stubs vary in quality. `Protocol` is the structural answer where inheritance would be forced on classes you don't own; `Any` is a hole that widens as it spreads, where `object` keeps the hole fenced until a narrowing step. The value is real precisely where code is long-lived, shared, or library-shaped — and mostly decoration on a 40-line script.

## Before moving on
<!-- bite: 032c92d4-f1cf-4ee9-9218-a73d3d2b0f7e -->

A wrong type now demonstrably walks into a typed function and comes back as nonsense, a checker demonstrably would have said so first, and `None` is narrowed before use instead of discovered in production. What actually happens when the program meets the world anyway — a missing file, a vanished key, a keyboard interrupt — is the next mechanism.

**Next:** [[languages/06-python/09-errors-and-exceptions|09 — Errors and Exceptions]]. Ask forgiveness, chain the cause, and never bare-`except`.

## Related
<!-- bite: ebc51a16-e4e5-4268-8a01-7ccd8f5063ee -->
- [[languages/06-python/05-classes-and-the-object-model|classes]] — Protocol vs ABC
- [[languages/06-python/13-testing-and-tooling|testing and tooling]] — mypy in CI
- [[programming-language-theory/04-type-systems-formally|type systems]] — the theory
- [[languages/03-rust/index|Rust]] — the other end of the spectrum

## About this lesson
<!-- bite: f54c8c5f-4712-49f3-8f7c-9abc7802861c -->

- **Run-verified:** the runtime behaviour printed here was run with this machine's `python3` (Python 3.14.10) using only the standard library — `tax_runtime.py` (including `calculate_tax("100", 2)` returning `"100100"`), `narrowing_check.py`, `protocol_closeable.py` and `generic_and_friends.py`. Neither `mypy` nor `pyright` is installed on the authoring machine (checked with `which mypy pyright`), so every checker message quoted here is labelled as reported, not run. One original claim **failed when run**: `calculate_tax("100", 0.2)` does not produce a repeated string — `"100" * 0.2` raises `TypeError` inside the body. The lesson now states and runs both calls as they behave.
- **Level:** Intermediate. Gradual typing — optional, unenforced at runtime, and the single biggest quality change available to a Python codebase over about a thousand lines.

*Source: [reference] — from PEP 484 and successors, and the mypy documentation.*
