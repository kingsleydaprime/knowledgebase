---
id: 6549f7fe-73ec-4340-926a-3b15b6026b67
---

# Functions and Scope

**A Python function is an object: its parameters are names bound to the caller's objects and resolved outward through four scopes.**

## Before you start
<!-- bite: 808b12b5-5bcc-4da6-bbfa-074322c21097 -->

You should have [[languages/06-python/02-the-data-model|02 — The Data Model]] solid — functions are objects there, and everything here follows from that — plus tuples and dictionaries from [[languages/06-python/03-built-in-types-and-collections|03 — Built-in Types and Collections]], because `*args` collects into a tuple and `**kwargs` into a dict.

After this lesson you will be able to:

1. Read any signature: positional-or-keyword, defaults, `*args`, keyword-only, `**kwargs`, and the `/` marker.
2. Predict what a function can change (the object it was handed) and what it cannot (the caller's name).
3. Trace a name lookup through Local, Enclosing, Global, Built-in scope, and explain every `UnboundLocalError`.
4. Explain closures capturing variables, fix the late-binding trap, and judge lambda, docstring and annotation uses.

## What functions and scope are
<!-- bite: 95a90aa0-8a55-4541-b26d-0eb283a50841 -->

Functions in Python are objects → [[languages/06-python/02-the-data-model|note 02]]. Everything below follows from that: a call binds parameter names to the caller's objects exactly like assignment binds names ([[languages/06-python/02-the-data-model|lesson 02]]), and a name inside a body is found by searching outward through the scopes that hold it. Two consequences carry the whole lesson — you can mutate what you are handed but never rebind a caller's name, and assigning to a name anywhere in a function makes it local to that whole function.

## Think of it like this
<!-- bite: 4061b379-a510-420e-b582-b089af8d6411 -->

Think of nested notebooks. Your desk notebook is local to you; the teacher's desk notebook encloses it; the school office file is global; the library reference shelf holds the built-ins everyone may consult. To find a name, look on your desk first, then the teacher's, then the office, then the library.

**Where the analogy stops working.** Writing a name anywhere on your desk page claims that name for the whole page — even above the line where you wrote it — so reading it earlier on the page finds your empty slot, not the office file. Notebooks do not behave that way; Python's compile-time scope decision does.

## Where we stopped
<!-- bite: 4e2c9af7-41d9-4562-be85-a670b2c61cec -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/03-built-in-types-and-collections|lesson 03]]: environment, aliasing and copying experiments, and the collections scripts. Nothing yet defines a reusable function someone else could call. This lesson's scripts — argument packing, passing, scope, closures — are the first real building blocks.

## Terms used in this lesson
<!-- bite: 8be523f3-63ce-4bfb-8936-c512d99a7c98 -->

1. **Parameter and argument**: A parameter is a name in the definition (`def f(x)`). An argument is the value supplied at the call (`f(3)` passes $3$ to `x`).
2. **Default argument**: A parameter with a value in the definition, used when the caller supplies none. Defaults are evaluated once, at definition time.
3. **`*args` and `**kwargs`**: Extra positional arguments collect into a tuple under `*args`; extra keyword arguments collect into a dict under `**kwargs`.
4. **Positional-only and keyword-only**: Parameters before a `/` marker must be passed by position. Parameters after a bare `*` must be passed by name.
5. **Pass-by-assignment**: A parameter name is bound to the same object the caller passed. The function can mutate that object; it cannot rebind the caller's name.
6. **Scope (LEGB)**: The outward search order for a name — Local, then Enclosing functions, then Global module, then Built-ins.
7. **Closure**: A function that captures names from its enclosing scope and keeps them alive after that scope has returned.
8. **Late binding**: A closure captures the variable, not its value, so it reads whatever the variable holds when the function finally runs.

## Step 1: Arguments — every kind, in one signature
<!-- bite: 156c2311-7e3f-4780-b032-250f35bbea37 -->

Python has unusually rich argument handling, and it's worth knowing all of it because library APIs use all of it. Fragment — the signature is the lesson; `...` stands for a body of your choosing:

```python
def create(name, email, age=None, *tags, admin=False, **extra):
    ...
```

- `name`, `email` — **positional-or-keyword**
- `age=None` — **default**; makes the parameter optional
- `*tags` — collects extra positionals into a **tuple**
- `admin=False` — **keyword-only** (it follows `*args`), so it must be named at the call site
- `**extra` — collects extra keywords into a **dict**

## Step 1: Arguments: unpacking at the call site
<!-- bite: dd25125c-5fb0-4cb2-8dd8-04d1acbca219 -->

At the call site, `*` and `**` unpack rather than collect. Fragment — `create` is the signature above:

```python
args = ["Ada", "ada@example.com"]
opts = {"age": 36, "admin": True}
create(*args, **opts)
```

## Step 1: Arguments: the / and * markers
<!-- bite: 6e53d1d2-3f0f-40ea-a2d2-2316cc192069 -->

**Two markers worth recognising in signatures you read:**

```python
def f(a, b, /, c, d, *, e, f):
    return a, b, c, d, e, f
```

Everything before `/` is **positional-only** (3.8+); everything after `*` is **keyword-only**. Positional-only lets a library rename parameters without breaking callers; keyword-only forces clarity at the call site — which is why `sorted(items, key=..., reverse=...)` won't accept bare positionals.

**Use keyword-only for boolean flags.** `place_order(items, True, False)` is unreadable at the call site; `place_order(items, express=True, gift=False)` is not.

**Done when** you can label every parameter in the `create` signature, and say which calls `f(a=1, ...)` would refuse.

## Step 2: Passing is pass-by-assignment
<!-- bite: 83bad021-cf52-4d58-8d4a-b0afa787f90c -->

The perennial "is Python pass-by-value or pass-by-reference?" question has an answer that's neither: **pass-by-assignment.** The parameter name is bound to the same object the caller passed.

```python
def modify(lst, num):
    lst.append(4)      # mutates the caller's list — same object
    num += 1           # rebinds the LOCAL name; caller's int untouched
    return num


mine = [1, 2, 3]
answer = modify(mine, 10)
print(mine, answer)
```

Same rule as everywhere else in the language: **you can mutate what you're given; you cannot rebind the caller's name.** Which is why mutating an argument is a design decision, not an accident. A function that quietly modifies what it was handed is a function whose call sites all need reading. Prefer returning a new value → [[programming-fundamentals/08-functions|functions]].

**Done when** you can predict both printed values before running, and name the one line that could not have affected the caller.

## Step 3: Scope, and the LEGB rule
<!-- bite: de108484-c999-4275-a975-551e880e390a -->

Python resolves a name by searching four scopes in order: **L**ocal → **E**nclosing (containing functions) → **G**lobal (module) → **B**uilt-in.

```python
def outer():
    x = "enclosing"

    def inner():
        print(x)        # finds "enclosing" — E before G

    inner()


outer()
```

## Step 3: Scope, and the LEGB rule: local everywhere in the body
<!-- bite: 758adebd-9a97-4160-b1eb-855ce4131243 -->

**The rule that causes the confusion: assigning to a name anywhere in a function makes it local for the whole function.** Python decides this when the function is compiled, before any line runs — so in:

## Step 3: Scope, and the LEGB rule: the error, run
<!-- bite: d5e4205a-4092-4ab7-b014-50c78940d380 -->

Run this complete snippet and read the error it prints:

```python
count = 0


def increment():
    count += 1          # UnboundLocalError when called


try:
    increment()
except UnboundLocalError as err:
    print("UnboundLocalError:", err)
```

`count += 1` is an assignment, so `count` is local throughout `increment` — including on the right-hand side, where it hasn't been assigned yet. The module-level `count` is never reached, and the error is raised the moment that line executes.

## Step 3: Scope, and the LEGB rule: nonlocal, global and loop names
<!-- bite: 43f149eb-3346-49b5-a7a2-8f9e28af6fa7 -->

The explicit fixes:

```python
def make_counter():
    count = 0

    def inc():
        nonlocal count  # rebind the ENCLOSING function's name
        count += 1
        return count

    return inc
```

`global count` inside a function rebinds the module-level name the same way, one scope further out. **Reaching for `global` is nearly always the wrong fix.** It says a function's behaviour depends on state anything can change. Pass it in and return it out, or use a class.

## Step 3: Scope, and the LEGB rule: loop names outlive loops
<!-- bite: 99fdec13-dc50-4166-8bf2-5bf06a58909a -->

Note that **`if`, `for` and `while` do not create scope** — only functions, classes, modules and comprehensions do. A name bound inside a loop outlives it, which surprises people coming from C-family languages.

**Done when** you can trace `x` in `inner` to the enclosing scope, and explain `UnboundLocalError` in one sentence citing compile-time locality.

## Step 4: Closures, and the late-binding trap
<!-- bite: 990e5bd5-762b-40fe-9bc3-a5659a305119 -->

A closure is a function that captures names from its enclosing scope, and keeps them alive after that scope has returned:

```python
def multiplier(n):
    def multiply(x):
        return x * n        # n is captured

    return multiply


double = multiplier(2)
print(double(5))            # 10 — n is still 2, long after multiplier returned
```

## Step 4: Closures: why they matter
<!-- bite: 46dcd4cf-eced-4de0-9707-9c1960881876 -->

This is what makes decorators work → [[languages/06-python/07-decorators-and-context-managers|note 07]]. ## Step 4: Closures: the late-binding trap
<!-- bite: 13b566e2-c670-4c2a-9afe-7b688c714a3c -->

**The late-binding trap**, which will catch you at least once:

```python
funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])        # [2, 2, 2] — NOT [0, 1, 2]
```

Closures capture the **variable**, not its value at creation. By the time any lambda runs, `i` is $2$. The fix binds the value at definition time via a default argument:

```python
funcs = [lambda i=i: i for i in range(3)]
print([f() for f in funcs])        # [0, 1, 2]
```

**Done when** you can say which variable each lambda captured, and what it holds at call time in both versions.

## Step 5: Lambdas — throwaways only
<!-- bite: a04b819b-58ef-4fe1-a46f-56ef9a19f4b9 -->

A lambda is an anonymous single-expression function. Its legitimate use is a throwaway passed to something else:

```python
users = ["Ada", "Bola", "Chidi"]
print(sorted(users, key=lambda u: len(u)))
```

**That's the legitimate use** — passing it straight to `sorted(..., key=...)` or a cousin. Assigning a lambda to a name (`f = lambda x: x * 2`) is worse than `def` in every way: no name in tracebacks, no docstring, no annotations, and linters flag it.

**Done when** you can state the one situation lambda earns its keep, and the habit that loses it.

## Step 6: Docstrings and annotations
<!-- bite: 1bb190f9-1315-4be9-b929-6c0119fa1958 -->

```python
def calculate_tax(amount: float, rate: float = 0.2) -> float:
    """Return the tax due on `amount` at `rate`.

    Raises:
        ValueError: if amount is negative.
    """
    if amount < 0:
        raise ValueError("amount is negative")
    return amount * rate


print(calculate_tax(100.0))                  # 20.0
print(sorted(calculate_tax.__annotations__))  # the annotations Python recorded
```

Annotations are **not enforced at runtime** — Python ignores them. They exist for readers, editors and type checkers → [[languages/06-python/08-typing-and-type-hints|note 08]]. Passing a string to `amount` above will happily run until something fails downstream: the `amount < 0` comparison raises `TypeError` there, not at the annotation, which never gets a vote.

**Done when** you can say who reads annotations if the interpreter ignores them, and what a docstring owes the next reader.

## Worked example 1: argument packing, traced
<!-- bite: 6cb888b4-a728-451d-a597-83cf07235296 -->

Save as `args_packing.py` and run it. Predict the tuple and the dict before you run:

```python
def create(name, email, age=None, *tags, admin=False, **extra):
    return {
        "name": name,
        "email": email,
        "age": age,
        "tags": tags,
        "admin": admin,
        "extra": extra,
    }


direct = create("Ada", "ada@example.com", 36, "staff", "vip", admin=True, note="hi")
print(direct)

args = ["Ada", "ada@example.com"]
opts = {"age": 36, "admin": True}
unpacked = create(*args, **opts)
print(unpacked)
assert unpacked["tags"] == () and unpacked["extra"] == {}
assert unpacked["age"] == 36 and unpacked["admin"] is True
```

## Worked example 1: argument packing, traced: the trace
<!-- bite: 955e7987-90e2-452c-85d5-07f4b8374616 -->

Trace the first call one binding at a time: `"Ada"` binds `name`; `"ada@example.com"` binds `email`; $36$ binds `age`; `"staff"` and `"vip"` collect into the `tags` tuple; `admin=True` binds the keyword-only flag; `note="hi"` collects into `extra`. The unpacked call supplies the same `name`, `email`, `age` and `admin` by spreading the list and dict — with empty `tags` and `extra`, because nothing was left over to collect.

## Worked example 2: mutation seen, rebinding unseen
<!-- bite: 931f6c8b-2e11-4795-a085-5b66bd92bfc3 -->

Save as `passing_trace.py` and run it:

```python
def modify(lst, num):
    lst.append(4)
    num += 1
    return num


mine = [1, 2, 3]
n = 10
returned = modify(mine, n)
print("caller's list:", mine)
print("caller's int:", n)
print("returned int:", returned)
assert mine == [1, 2, 3, 4] and n == 10 and returned == 11
```

One operation per line: `lst.append(4)` mutates the object both names label, so the caller sees `[1, 2, 3, 4]`; `num += 1` rebinds the local name to a new int $11$, so `n` still holds $10$ and only the returned value shows the change. Prefer this shape — return the new value — unless mutating the argument is the documented contract.

## Worked example 3: LEGB, the error, and the nonlocal fix
<!-- bite: a06a63f8-b510-41c2-8df9-e708d2148a51 -->

Save as `legb_trace.py` and run it:

```python
x = "global"


def outer():
    x = "enclosing"

    def inner():
        return x

    return inner()


print("inner finds:", outer())     # enclosing — E is searched before G

count = 0


def increment():
    global count
    count += 1
    return count


print("global fix:", increment(), increment(), "module count:", count)


def make_counter():
    count = 0

    def inc():
        nonlocal count
        count += 1
        return count

    return inc


first, second = make_counter(), make_counter()
print("first counter:", first(), first())
print("second counter, untouched:", second())
```

## Worked example 3: LEGB, the error, and the nonlocal fix: the trace
<!-- bite: 223896d1-bc43-4cd1-b1e8-067ad920b3e0 -->

Trace each lookup in order: `inner` has no local `x`, so the search moves to the enclosing `outer`, where `x` is `"enclosing"` — the global survives unconsulted. `increment` with `global` rebinds the module name, counting $1$, then $2$. Each `make_counter` call builds a fresh enclosing `count`, so `first` counts $1$, $2$ while `second` still starts at $1$ — locality is per returned closure, not per function text.

## Seeing the scope search
<!-- bite: 36093a71-054a-46a3-aefb-04e51f681b60 -->

The inward-to-outward search, with `inner`'s `x` found in the second scope it checks.

![The LEGB scope search order local then enclosing then global then built-in, with the name x inside an inner function found holding enclosing in the outer function before the global x is ever reached](images/py-legb-scope.svg)

## Worked example 4: closures capture variables
<!-- bite: 619137bf-b9f3-4b51-afe2-87ef344a0246 -->

Save as `closure_binding.py` and run it:

```python
def multiplier(n):
    def multiply(x):
        return x * n

    return multiply


double = multiplier(2)
triple = multiplier(3)
print(double(5), triple(5))
assert double(5) == 10 and triple(5) == 15


funcs = [lambda: i for i in range(3)]
print([f() for f in funcs])
assert [f() for f in funcs] == [2, 2, 2]


fixed = [lambda i=i: i for i in range(3)]
print([f() for f in fixed])
assert [f() for f in fixed] == [0, 1, 2]
```

## Worked example 4: closures capture variables: the trace
<!-- bite: 3916d071-b7fc-4840-a742-303c159771ea -->

Trace the trap one variable at a time: the comprehension leaves `i` bound to $2$; every lambda captured that one variable, so all three read $2$ at call time. The default `i=i` binds each value into a parameter at definition time instead, so the three lambdas read $0$, $1$, $2$. `double` and `triple` show the healthy version: each call to `multiplier` built its own captured `n`.

## The Python in this lesson
<!-- bite: a2305cd2-f1c7-4ffe-8c54-e6139f6f4bae -->

1. **`*args` / `**kwargs`**: Collection at definition, unpacking at the call site. The collected kinds are always a tuple and a dict, whatever the caller sent.
2. **Pass-by-assignment**: Parameters are names bound like any assignment. Mutation propagates to the caller; rebinding never does.
3. **`global` / `nonlocal`**: Declarations that a name belongs to an outer scope despite an assignment in this body. `nonlocal` is the counter-shaped fix; `global` is nearly always the wrong one.
4. **Closure cells**: The captured variable itself, kept alive after the enclosing function returns — why `double(5)` still knows its $n$.
5. **`lambda`**: A one-expression anonymous function for throwaway arguments, such as a `sorted(..., key=...)` key.

## Common pitfalls and traps
<!-- bite: f84a2525-e780-4de2-8267-7007a11852c1 -->

1. **`UnboundLocalError` from `count += 1`.** Assignment anywhere in the body makes the name local everywhere in it, including the right-hand side read before any binding. Declare `global`/`nonlocal`, or pass and return.
2. **Reaching for `global` by reflex.** It ties the function's behaviour to state anything can change. Pass it in and return it out, or use a class.
3. **Expecting loops to scope.** `if`, `for` and `while` create no scope; a name bound in a loop outlives it. Only functions, classes, modules and comprehensions scope.
4. **The late-binding trap.** Closures capture the variable at $2$, not the values $0$, $1$, $2$. Bind early with a default argument, `lambda i=i: i`.
5. **Positional boolean flags.** `place_order(items, True, False)` hides both meanings. Keyword-only parameters force the call site to say `express=True, gift=False`.
6. **Assigning lambdas to names.** No traceback name, no docstring, no annotations — linters flag it. Use `def`; keep lambda for the throwaway argument seat.
7. **Believing annotations enforce anything.** Python ignores them; a string `amount` flows on until a comparison or arithmetic fails downstream.

## Check your understanding
<!-- bite: e039e16d-928c-4771-a357-203a5d2d5ae0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ffd29a56" -->
   A function appends to its list parameter and does `num += 1` to its int parameter. After the call, the caller sees:

   - [x] The list changed, the int unchanged — mutation seen, rebinding unseen
   - [ ] Both changed — parameters are references
   - [ ] Neither changed — parameters are copies

   <details><summary>Answer</summary>

   The list changed and the int did not. Parameters are names bound to the caller's objects (pass-by-assignment): mutating the shared object shows, rebinding the local name does not.

   </details>

2. <!-- q: exact id="75179f75" answer="Built-in" accept="built-in|builtin|Builtins" -->
   A name is in no local, enclosing or global scope. Which scope, named in LEGB, answers last?

   <details><summary>Answer</summary>

   Built-in — the ready-made names (`len`, `print`, `ValueError`) every module starts with. The search order is Local, Enclosing, Global, Built-in.

   </details>

3. <!-- q: gap id="503f3bb4" answers="tuple" -->
   Extra positional arguments at a call collect, under a `*args` parameter, into a ___.

   <details><summary>Answer</summary>

   A tuple. Extra keywords collect into a dict under `**kwargs`; at the call site both unpack (`create(*args, **opts)`).

   </details>

4. <!-- q: open id="03a83c8b" -->
   Inside `increment`, the line `count += 1` raises `UnboundLocalError` even though a module-level `count` exists. Explain in two sentences.

   <details><summary>Answer</summary>

   Assigning to `count` anywhere in the body makes it local for the whole body, decided at compile time. The right-hand read therefore looks for a local that has not been bound yet, and the module-level `count` is never consulted.

   </details>

5. <!-- q: mcq id="c5c629da" -->
   Which call is readable in the way this lesson recommends for boolean flags?

   - [ ] `place_order(items, True, False)`
   - [x] `place_order(items, express=True, gift=False)`
   - [ ] `place_order(items, 1, 0)`

   <details><summary>Answer</summary>

   The keyword-only call. Bare positionals hide which flag is which; naming them at the call site forces the meaning into the open.

   </details>

6. <!-- q: exact id="a7f56098" answer="2, 2, 2" accept="2,2,2" -->
   `[f() for f in [lambda: i for i in range(3)]]` — type the three results comma-separated.

   <details><summary>Answer</summary>

   $2, 2, 2$: the lambdas captured the variable `i` itself, which the comprehension left at $2$. Binding the value early — `lambda i=i: i` — gives $0, 1, 2$.

   </details>

## Check your understanding: worked problems
<!-- bite: 9a936a06-11b1-4be9-b929-6c0119fa1958 -->

1. <!-- q: exact id="be35ee84" answer="1, 2, 3, 4" accept="1,2,3,4" -->
   `def f(lst): lst.append(4)`. A caller passes `mine = [1, 2, 3]`. Type `mine` after the call, comma-separated inside brackets the same way: type just the contents.

   <details><summary>Answer</summary>

   $1, 2, 3, 4$. The parameter name labels the caller's list, so the append mutates the shared object; no rebinding is involved.

   </details>

2. <!-- q: exact id="a7cf979b" answer="3" -->
   A `nonlocal` counter starting at $0$ is called three times, with a second independent counter called once in between. What does the first counter return on its third call?

   <details><summary>Answer</summary>

   $3$: per-closure state — call one returns $0 + 1 = 1$, call two $2$, call three $3$. The second counter's call touches only its own captured variable.

   </details>

3. <!-- q: exact id="45c512f8" answer="2" -->
   `create("Ada", "ada@example.com", 36, "staff", "vip", admin=True)` uses the step 1 signature. How many items land in the `tags` tuple?

   <details><summary>Answer</summary>

   $2$: `"staff"` and `"vip"` — the positionals left after `name`, `email` and `age` are bound. `age` took the $36$, and `admin=True` bound the keyword-only flag instead of joining `tags`.

   </details>

4. <!-- q: open id="528aa011" -->
   A name is read inside a doubly nested function: not local to the inner body, assigned in the middle function, also defined at module level with a different value. Which value is read, from which scope, and what one declaration in the inner body would change the answer?

   <details><summary>Answer</summary>

   The middle function's value, from the enclosing scope — E is searched before G. Declaring the name `global` in the inner body would skip enclosing and read (and rebind) the module-level one instead.

   </details>

## Practice — independent task
<!-- bite: 7957aee8-4751-4561-bbb5-179b258f0a22 -->

In `python-course/`, write `scope_lab.py` from these contracts, without reusing worked example code:

1. `make_adder(n)` — returns a closure adding its captured `n`: `make_adder(10)(5)` must give $15$, and two adders built from $10$ and $100$ must not interfere.
2. `make_counters()` — returns a list of three independent counters, each starting at $0$ and returning $1$, $2$, $3$, … on successive calls, built so the late-binding trap cannot merge them into one shared variable.
3. One function using `nonlocal` whose counter is demonstrably separate from a second one, in the style of worked example 3 but with step $2$ instead of $1$.

**Done when** your checks print `make_adder(10)(5) == 15`, `[c() for c in make_counters()]` gives $[1, 1, 1]$ before any second rounds, the three counters then give $[2, 2, 2]$ on their next calls, and the `nonlocal` counter advances by twos while its twin stays at $0$ — with a one-line comment in the file saying why the counters did not late-bind together.

## Your project so far
<!-- bite: c30e6ec3-05a0-4a1f-8955-ece1525a6e5f -->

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
├── args_packing.py        ← worked example 1: every parameter kind, direct and unpacked
├── passing_trace.py       ← worked example 2: mutation seen, rebinding unseen
├── legb_trace.py          ← worked example 3: enclosing found, global and nonlocal fixes
└── closure_binding.py     ← worked example 4: captured variables, the late-binding fix
```

## Tradeoffs, limits and extensions
<!-- bite: 2c794440-7040-4041-a030-35c3d0d6d34a -->

Rich signatures buy call-site clarity at the price of a signature nobody should call positionally past the first few parameters — keyword-only flags and `/` markers are the language asking you to name your intentions. Pass-by-assignment makes handing over large structures free and makes silent mutation of arguments the standing hazard, which is why returning new values is the preferred shape unless mutation is the documented contract. `global` states are nearly always the wrong fix beside pass-and-return or a class; `nonlocal` earns its place for small closure counters. Annotations buy reader and checker value only — the interpreter ignores them, so boundary validation still has to happen in code.

## Before moving on
<!-- bite: e2741a65-5b4f-40ca-8eec-7e818e3c748f -->

Parameters bind like assignment, scopes search outward in LEGB order, closures keep captured variables alive — and late binding waits for anyone who loops over lambdas. With functions settled, the objects they return get their full power next: classes that opt into the language's syntax by name.

**Next:** [[languages/06-python/05-classes-and-the-object-model|05 — Classes and the Object Model]]. Dunder protocols, properties, dataclasses, and the method resolution order.

## Related
<!-- bite: 8b4a2dac-2c13-46df-85b6-4fc32fc336a5 -->
- [[languages/06-python/07-decorators-and-context-managers|decorators]] — closures, applied
- [[languages/06-python/08-typing-and-type-hints|typing]] — making the annotations mean something
- [[languages/06-python/02-the-data-model|the data model]] — why passing behaves as it does
- [[programming-fundamentals/08-functions|functions]] — the language-agnostic version

## About this lesson
<!-- bite: b9099805-cd0b-4758-b946-45d8cac5a5e9 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` using only the standard library — the step snippets, the `UnboundLocalError` raised by the bare `count += 1` form, both closures-and-late-binding traces, and worked examples 1–4. Two step fences are labelled fragments (the bare signature and the unpacking call against it) because they show a definition's shape rather than a standalone program; the signature is exercised complete in worked example 1. The `global` fix's behaviour is run in worked example 3, not merely recommended against.
- **Level:** Beginner → Intermediate. Argument passing, `*args`/`**kwargs`, closures, and the LEGB rule that explains every `UnboundLocalError` you'll meet.

*Source: [reference] — from the Python language reference.*
