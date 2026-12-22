---
id: 0a75b192-5f2c-4c4b-afa0-7188a00a3c40
---

# The Data Model

**Names bind to objects: a variable is a label attached to an object that lives somewhere else, and assignment adds a label without copying.**

## Before you start
<!-- bite: 1aedb254-6e9d-4da8-922b-dff85550603d -->

You should have the `python-course/` folder from [[languages/06-python/01-installing-and-setting-up-python|01 — Installing and Setting Up Python]]: environment active-able, `hello.py` runnable, and lists and strings from [[programming-fundamentals/05-variables-and-types|variables and types]] familiar enough to write `[1, 2, 3]` and `"hello"` without help.

After this lesson you will be able to:

1. Predict what changes when two names label one mutable object, and when rebinding leaves the original alone.
2. Choose between `is` and `==` correctly, and say which three comparisons `is` is for.
3. Explain why a mutable default argument accumulates across calls, and write the fix.
4. Choose a shallow or deep copy on purpose, and read truthiness and `None` without guessing.

## What the data model is
<!-- bite: 5300660e-28b3-493f-b3ea-edb0c398087d -->

Almost every Python surprise traces back to one sentence: **everything is an object, and a variable is a name bound to one.** Not a box holding a value — a **label attached to an object that lives somewhere else.** If you carry the box metaphor from [[programming-fundamentals/05-variables-and-types|programming fundamentals]], then two names changing together is inexplicable. With labels it is obvious: there is one object and two names for it, and the rest of this lesson is that one picture worked through copying, defaults, identity and truth.

## Think of it like this
<!-- bite: 6e674357-d954-4f58-8ed6-5a91b19fbe40 -->

Think of sticky labels on boxes in a storeroom. Sticking a second label on a box does not clone the box: open the box under either label and both labels see the same contents move. Writing a fresh note and sticking it on a *different* box leaves the first box exactly as it was.

**Where the analogy stops working.** Some contents cannot be changed inside the box at all. For those, "changing the contents" makes a brand-new box and moves your label to it — the label under the other name stays on the old box. Strings and numbers behave that way; lists do not.

## Where we stopped
<!-- bite: 9a14d5e5-9e10-452a-bce4-3fb12677f175 -->

`python-course/` holds `.venv/`, `pyproject.toml`, `hello.py` and `enumerate_check.py`, and nothing in it shares mutable state on purpose yet. This lesson adds four small experiment scripts — aliasing, identity, the accumulating default, and copying — each run first as a prediction, then as a program.

## Terms used in this lesson
<!-- bite: 38dd568b-45d7-4b24-9478-f3b1b8e35ba6 -->

1. **Object**: Anything a name can label — a number, a string, a list, a function. Every value in Python is an object living somewhere in memory.
2. **Mutable and immutable**: A mutable object (a list) can be changed in place. An immutable object (a string, an int) cannot; attempts create a new object instead.
3. **Binding and aliasing**: Binding attaches a name to an object. Two names bound to one object are aliases — changes through one name are visible through the other.
4. **Identity and equality**: `is` asks whether two names label the *same object*; `==` asks whether two objects are *equal* in value. The questions are different and can disagree.
5. **Copying**: A shallow copy makes a new outer container holding the same inner objects. A deep copy recurses and copies the inner objects too.
6. **Truthiness**: Every object answers a yes/no in a boolean context. The falsy ones include `False`, `None`, zero numbers, and empty containers.
7. **None**: Python's null, a singleton — exactly one such object exists, which is why `is None` is the correct test.
8. **Sentinel**: A unique marker object, such as `object()` stored in a name like `MISSING`, used to tell "no argument given" apart from any real value.

## Step 1: Mutable and immutable objects
<!-- bite: 8cc0d133-3cc5-4ad3-9f1e-434c19ee2a75 -->

Every object is one or the other, and this single property determines the behaviour above:

| Immutable | Mutable |
|---|---|
| `int`, `float`, `bool`, `str`, `bytes` | `list`, `dict`, `set` |
| `tuple`, `frozenset` | `bytearray`, most of your own classes |
| `None` | |

## Step 1: Mutable and immutable objects: rebinding
<!-- bite: e140de99-44db-480a-8cce-15d3bde460d5 -->

**Immutable doesn't mean the name can't be rebound** — it means the *object* can't be changed. Save this as part of your experiments and run it:

```python
s = "hello"
s += " world"       # does NOT modify the string; creates a new one and rebinds s
print(s)

x = 5
y = x
y += 1              # rebinds y to a NEW int; x is untouched
print(x, y)
```

**Done when** you can explain, before running it, why `x` still prints `5` while the list in step 2 will not stay put.

## Step 2: Assignment binds a name and never copies
<!-- bite: 41d275b1-999b-4df1-b02b-a1b92eb67a03 -->

```python
a = [1, 2, 3]
b = a              # a second label on the SAME list
b.append(4)
print(a)           # [1, 2, 3, 4]
print(a is b)      # True — one object, two names
```

**One rule covers both cases from step 1:** assignment never copies. It binds a name. Whether you notice depends entirely on whether the object can be mutated in place. Immutable types appear to behave like values; mutable ones expose the sharing. Keep this rule — step 4 is where it bites hardest.

**Done when** you can point at the one list in the snippet above and say which lines do not create a second list.

## Step 3: Identity with is, equality with ==
<!-- bite: 6eb7ff1f-2435-4862-8448-809d5240ee1d -->

- **`==`** asks *are these equal?* (calls `__eq__`)
- **`is`** asks *are these the same object?* (compares identity — effectively the memory address)

```python
a = [1, 2]
b = [1, 2]
print(a == b)      # True  — equal contents
print(a is b)      # False — two distinct lists
```

**Use `is` for exactly three things:** `None`, `True`, `False`. Everywhere else, use `==`. `if value is None:` is correct and idiomatic; `if value == None:` works, but is wrong — and breaks on classes with a custom `__eq__`.

**Done when** you can say, for any two names, which of the two questions you mean to ask before choosing the operator.

## Step 4: The mutable default argument
<!-- bite: 908515bf-5318-47f6-afaf-48a607ca3559 -->

**The single most famous Python gotcha**, and it follows directly from the model:

```python
def add_item(item, basket=[]):        # ✗ BROKEN
    basket.append(item)
    return basket

print(add_item("apple"))              # ['apple']
print(add_item("bread"))              # ['apple', 'bread']   ← the same list, again
```

## Step 4: The mutable default argument: evaluated once
<!-- bite: f58eb6d8-c87d-43ef-b05b-2fbc261bd462 -->

**Default values are evaluated once, when the function is defined** — not on each call. So that one list is created at definition time and reused forever, accumulating across calls. It's a property of the function object itself, visible in `add_item.__defaults__`. ## Step 4: The mutable default argument: the fix
<!-- bite: 9498aa73-c862-4115-a246-276e65cea14b -->

The fix, and it is the only correct one:

```python
def add_item(item, basket=None):      # ✓
    if basket is None:
        basket = []
    basket.append(item)
    return basket
```

**Never use a mutable object as a default argument.** Linters flag it; it is worth knowing *why* rather than just obeying.

**Done when** you can predict the second call's return value before running the broken version, and name the line that creates a fresh list in the fixed one.

## Step 5: Copying, shallow and deep
<!-- bite: 37202a2f-fcd0-41b9-a61d-7eb28f002f3b -->

Since assignment shares, copying must be explicit — and there are two depths:

```python
import copy

original = [[1, 2], [3, 4]]
shallow = list(original)            # or original.copy(), original[:], {**d} for dicts
deep = copy.deepcopy(original)
print(shallow[0] is original[0])    # True — inner lists are shared
print(deep[0] is original[0])       # False — inner lists were copied too
```

**Shallow copies one level.** A new outer list, containing *the same inner objects*:

```python
grid = [[1, 2], [3, 4]]
copy_ = grid.copy()
copy_[0].append(99)
print(grid)              # [[1, 2, 99], [3, 4]]  ← the inner list is shared
```

**Deep copy recurses** and gives a fully independent structure. It's slower and can't handle everything (open files, sockets), so reach for it deliberately rather than by default.

**Done when** you can show a nested structure where a shallow copy leaks a change and a deep copy does not.

## Step 6: Truthiness and None
<!-- bite: c154648b-acef-40b3-a3af-f19f29d8cc1c -->

Any object can be used in a boolean context. The falsy ones are `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `()`, and any object whose `__bool__` returns `False` or whose `__len__` returns `0`.

```python
values = [False, None, 0, 0.0, "", [], {}, set(), (), [0], "x", 1]
print([bool(v) for v in values])
```

`if items:` is Pythonic — "if there are any items" — where `if len(items) > 0:` is correct but noisy. **The trap:** `if items:` and `if items is not None:` differ exactly when `items` is an empty list. If "empty" and "absent" mean different things in your code — and they usually do — say which you mean: `if items is not None:` cares whether it exists; `if items:` cares whether it has content.

## Step 6: Truthiness and None: the singleton
<!-- bite: 4d2c6f68-614d-4fd4-a7bb-7cceb818bb32 -->

`None` is Python's null: a singleton, exactly one `None` object, which is why `is None` is the correct test. It carries the same ambiguity every null does: *not set*, *not found*, *not applicable* are three different things wearing one face. When it matters, prefer a sentinel:

```python
MISSING = object()                              # a unique sentinel


def get(store, key, default=MISSING):
    return store.get(key, default)


print(get({}, "milk") is MISSING)               # True — absent, told apart from any value
```

→ [[languages/06-python/08-typing-and-type-hints|typing]] for `Optional[T]` and how a type checker turns "might be `None`" into an error you see before running.

**Done when** you can classify a given value as falsy or truthy, and say whether `is None` or bare truthiness is the test your code means.

## Step 7: Functions, classes and modules are objects
<!-- bite: 559630b2-3afb-48f4-9530-f80ca6810009 -->

Functions, classes, modules and types are all objects with attributes, assignable to names and passable as arguments:

```python
def greet():
    print("hi")


f = greet                # no parentheses — the function object itself
f()                      # call it
greet.author = "Kingsley"  # functions take attributes, because they're objects
print(greet.author)
```

**This uniformity is what makes decorators, first-class functions and most of Python's metaprogramming possible** — they're not special features, just consequences of the model. → [[languages/06-python/07-decorators-and-context-managers|note 07]].

**Done when** you can explain why `f = greet` needs no parentheses, and what `f()` calls that `f` alone does not.

## Worked example 1: one list, two names
<!-- bite: 30733bf5-9412-4084-aa5c-b2df65b1df68 -->

Save as `aliasing.py` in `python-course/` and run it. Predict each printed line before you run:

```python
a = [1, 2, 3]
b = a
assert a is b
b.append(4)
print("a after b.append(4):", a)
print("a is b:", a is b)

x = 5
y = x
y += 1
print("x after y += 1:", x)
print("y after y += 1:", y)

s = "hello"
t = s
s += " world"
print("s:", s)
print("t still labels the old string:", t)
```

## Worked example 1: one list, two names: the trace
<!-- bite: 362ccbe3-c1e5-4546-bdfa-4a8be802e31d -->

Trace it one change at a time: `b = a` adds a label and copies nothing; `b.append(4)` mutates the one list, so `a` shows `[1, 2, 3, 4]`; `y += 1` cannot mutate the int `5`, so it builds `6` and moves only `y`; `s += " world"` likewise builds a new string and moves only `s`, leaving `t` on `"hello"`.

## Seeing one list with two names
<!-- bite: df390205-f981-4ef5-ad22-bd25e612c2db -->

The two behaviours in one picture: sharing you can see for the list, rebinding you cannot avoid for the int.

![Two names a and b bound to the one list 1 2 3 4 so appending 4 through b shows through a, while x and y start both labelling the int 5 and y plus-equals 1 rebinds y alone to a new int 6 leaving x at 5](images/py-name-binding.svg)

## Worked example 2: equal is not identical
<!-- bite: d30e1ce1-4496-4bf5-b3e3-93e4a4febcc9 -->

Save as `identity_check.py` and run it:

```python
a = [1, 2]
b = [1, 2]
print("lists equal:", a == b)
print("lists identical:", a is b)

small_a = int("100")
small_b = int("100")
print("100 identical:", small_a is small_b)

big_a = int("1000")
big_b = int("1000")
print("1000 equal:", big_a == big_b)
print("1000 identical:", big_a is big_b)
```

**The trap that teaches this badly:** CPython caches small integers (−5 to 256) and interns some strings, so the `100` pair comes out identical while the separately built `1000` pair does not — even though both pairs are equal. Typed as literals side by side in one file, the `1000` pair can even come out identical, because the compiler may reuse the constant. Every version of that is an implementation detail of one interpreter, not a language rule. Never write code that depends on it: `==` for values, `is` only for `None`, `True`, `False`.

## Worked example 3: the default that remembers
<!-- bite: 8665cb9b-981a-46ee-8be8-46fb6d6b1c52 -->

Save as `basket_default.py` and run it, predicting each line first:

```python
def add_item(item, basket=[]):        # ✗ BROKEN — saved only to watch it fail
    basket.append(item)
    return basket


print(add_item("apple"))              # first call
print(add_item("bread"))              # second call — the same list, again
print("the culprit:", add_item.__defaults__)


def add_item_fixed(item, basket=None):  # ✓ the only correct form
    if basket is None:
        basket = []
    basket.append(item)
    return basket


print(add_item_fixed("apple"))
print(add_item_fixed("bread"))
```

## Worked example 3: the default that remembers: the trace
<!-- bite: 1bfd6693-fd2e-4ec9-9695-06e149e324df -->

Trace it one call at a time: definition creates one list; call 1 appends `"apple"` into it and returns it; call 2 appends `"bread"` into that same list, so both names now show `["apple", "bread"]`, and `__defaults__` shows the shared list itself. The fixed version binds the default `None`, then creates a fresh list inside each call that passes no basket, so the two calls stay independent.

## Seeing the default that remembers
<!-- bite: c4a527ea-07a2-4136-b2c5-9aa0eef8946c -->

The trace as a picture: one list created at definition time, appended by every call that forgets its basket.

![A mutable default argument traced: the empty list is created once when the function is defined, the first call appends apple into it, the second call appends bread into the same list returning apple and bread together, while the fixed version with a None default creates a fresh list on each call](images/py-mutable-default.svg)

## Worked example 4: shallow copies share the inside
<!-- bite: a949644c-8fea-45af-8dd6-739a4cdb34b5 -->

Save as `copying_check.py` and run it:

```python
import copy

grid = [[1, 2], [3, 4]]
shallow = grid.copy()
shallow[0].append(99)
print("after shallow inner append:", grid)

deep = copy.deepcopy(grid)
deep[0].append(100)
print("after deep inner append:", grid)
print("deep[0] is grid[0]:", deep[0] is grid[0])
```

One operation at a time: `grid.copy()` builds a new outer list holding the *same* two inner lists; appending `99` to `shallow[0]` therefore changes `grid[0]` too. `copy.deepcopy(grid)` copies the inner lists as well, so appending `100` to `deep[0]` leaves `grid` at `[[1, 2, 99], [3, 4]]`.

## The Python in this lesson
<!-- bite: e63b7996-40a1-4fc0-874a-af966f0b64da -->

1. **Assignment**: Binds a name to an existing object. It never copies — every aliasing surprise in this lesson is that sentence applied.
2. **`is` / `is not`**: Identity tests, reserved for `None`, `True` and `False`. The `is None` check in the fixed default is the idiomatic form.
3. **`__defaults__`**: The tuple of default values stored on the function object. Reading it is how worked example 3 proves the list is created once.
4. **`copy.deepcopy`**: The standard library's recursive copy. Slower than a shallow copy and unable to copy open files or sockets, so it is reached for deliberately.
5. **`object()` as a sentinel**: A fresh object compares identical to nothing but itself, which is exactly the property `MISSING` uses to mean "no argument was given".

## Common pitfalls and traps
<!-- bite: c45e2244-e456-41fa-8ae7-db3e01d272b4 -->

1. **The box metaphor.** Carrying "a variable is a box holding a value" into Python makes aliasing inexplicable. It is a label on an object that lives elsewhere.
2. **Depending on the small-int cache or string interning.** `100 is 100` and `1000 is 1000` (as literals in one file) both come out `True` in CPython; separately built `1000`s do not. None of it is a language rule.
3. **`value == None`.** It works until a class with a custom `__eq__` answers something unexpected. `value is None` is the test, because `None` is a singleton.
4. **A mutable default argument.** Defaults are evaluated once at definition; a list default accumulates forever. Use `None` and build inside.
5. **Expecting shallow to mean independent.** A shallow copy shares every inner object; use deep copy when the inside must be separate, not by reflex.
6. **`if items:` when absence matters.** Empty and absent differ exactly there. Say `is not None` when you mean existence, bare truthiness when you mean content.

## Check your understanding
<!-- bite: e3c63235-009d-4dea-8a9d-77fd0da1c13f -->

Try each one before you open the answer.

1. <!-- q: mcq id="b76a84f1" -->
   `a = [1, 2]`, then `b = a`, then `b.append(3)`. What does `a` hold now?

   - [ ] `[1, 2]` — the copy is unchanged
   - [x] `[1, 2, 3]` — one list, two names
   - [ ] `[3]` — b replaced a

   <details><summary>Answer</summary>

   `[1, 2, 3]`. Assignment bound a second name to the same list; appending through `b` mutates the object `a` labels.

   </details>

2. <!-- q: exact id="ad17d5b3" answer="identity" accept="same object|object identity" -->
   `is` compares the ___ of two values (the same object?), while `==` compares their values.

   <details><summary>Answer</summary>

   Identity. `a is b` asks whether both names label one object — effectively one memory address — which is why it is reserved for `None`, `True` and `False`.

   </details>

3. <!-- q: mcq id="3bf00815" -->
   `x = 5`, `y = x`, `y += 1`. What are `x` and `y` afterwards?

   - [x] `x` is $5$, `y` is a new int object holding $6$
   - [ ] Both are $6$ — the int was mutated in place
   - [ ] Both are $5$ — `+=` copies first

   <details><summary>Answer</summary>

   $x$ stays $5$. Ints are immutable, so `y += 1` builds a new int and rebinds `y`; the object `x` labels was never touched.

   </details>

4. <!-- q: open id="73b2299b" -->
   Why does the broken `add_item` return `["apple", "bread"]` on its second call, and where is the shared list visible?

   <details><summary>Answer</summary>

   Default values are evaluated once, when the function is defined — not per call. The one list created then is stored on the function object and reused, which is why `add_item.__defaults__` shows it holding both items. The fix defaults to `None` and builds a fresh list inside the call.

   </details>

5. <!-- q: exact id="6ba7d899" answer="True" -->
   `value` holds the singleton `None`. What does the expression `value is None` evaluate to, and which of the two forms — `is None` or `== None` — is the idiomatic test?

   <details><summary>Answer</summary>

   `True`, and the `is` form is idiomatic: there is exactly one `None` object, so identity is the right test. The `==` form works but breaks on classes with a custom `__eq__`.

   </details>

6. <!-- q: gap id="c6c58aa9" answers="shallow" -->
   A copy that builds a new outer list around the same inner objects is a ___ copy.

   <details><summary>Answer</summary>

   Shallow. `grid.copy()` copies the outer list only, so `copy_[0].append(99)` shows through in `grid`. Deep copy recurses instead.

   </details>

## Check your understanding: worked problems
<!-- bite: b7c001bd-646e-4c76-96bb-49102f6a790e -->

1. <!-- q: exact id="fdbd1a08" answer="3, 1, 2, 9" accept="3,1,2,9" -->
   A student writes: `xs = [1, 2]`; `ys = xs`; `ys.append(9)`; `xs.insert(0, 3)`. Type the final contents of `xs`, comma-separated.

   <details><summary>Answer</summary>

   $3, 1, 2, 9$. Trace one operation at a time: both names start on $[1, 2]$; the append makes the shared list $[1, 2, 9]$; the insert puts $3$ at position $0$, giving $[3, 1, 2, 9]$.

   </details>

2. <!-- q: exact id="7f48f7a3" answer="2" -->
   Of these values — `0`, `""`, `[]`, `[0]`, `"0"`, `None`, `()` — how many are falsy?

   <details><summary>Answer</summary>

   $5$: $0$, `""`, `[]`, `None` and `()` are falsy. `[0]` is a non-empty list and `"0"` a non-empty string, so both are truthy whatever they contain.

   </details>

3. <!-- q: open id="591e1bf5" -->
   `grid = [[1], [2]]`; `c = grid.copy()`; `c[1].append(7)`; `d = copy.deepcopy(grid)`; `d[1].append(8)`. Predict `grid` after each append and explain the difference in one sentence.

   <details><summary>Answer</summary>

   After the shallow append, `grid` is $[[1], [2, 7]]$: the copy shares the inner lists. After the deep append it is unchanged, because `deepcopy` built independent inner lists — `d[1]` is not `grid[1]`.

   </details>

4. <!-- q: exact id="d7321d4b" answer="x, y" accept="x,y" -->
   A broken basket function `def put(item, basket=[])` that appends and returns the basket is called `put("x")` then `put("y")`. Afterwards `put.__defaults__` shows a tuple holding one list. Type that list's contents, comma-separated.

   <details><summary>Answer</summary>

   `x, y`. The default list was created once at definition and stored in `__defaults__`; both calls appended into it, so it holds both items in call order.

   </details>

## Practice — independent task
<!-- bite: 45150fbf-a332-4c14-8ece-47412d6794da -->

1. In `python-course/`, write `predict_first.py` containing the four experiments from steps 1, 2, 3 and 6 — but with your predicted output written as a comment above each `print` *before* you run it. Run it, then fix every prediction that disagreed and note which rule (binding, immutability, identity, truthiness) explains the miss.
2. Then write the independent piece: a function `collect(first, basket=None)` that returns a fresh one-item list when no basket is given, appends into a caller's basket when one is, and never shares state between two no-basket calls. Check it with `assert`: two bare calls must give `["a"]` and `["b"]`, and a call passing `mine = []` must leave `mine == ["c"]`.

**Done when** every prediction comment matches what the program printed (with misses repaired and explained), and `collect` passes all three assertions — including that a caller's own list really was appended to, which is the one place sharing is the point.

## Your project so far
<!-- bite: 69928298-e0ce-4dc7-85a6-a028e464f384 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges: the floor version and the packages accepted
├── hello.py               ← lesson 01: reports the interpreter it ran on
├── enumerate_check.py     ← lesson 01: range-with-index against enumerate
├── aliasing.py            ← worked example 1: one list, two names; rebinds on ints
├── identity_check.py      ← worked example 2: equal is not identical
├── basket_default.py      ← worked example 3: the default that remembers, and its fix
└── copying_check.py       ← worked example 4: shallow shares, deep separates
```

## Tradeoffs, limits and extensions
<!-- bite: e3f35c40-34f9-4add-a069-c18ae46cde72 -->

Assignment sharing is a feature with sharp edges: it makes passing and returning large structures cheap, and it makes aliasing bugs possible wherever mutable objects travel. Shallow copy is the honest default because most containers are one level deep; deep copy costs time, can fail on uncopyable objects like open files and sockets, and is worth its price only when the inside truly must be independent. The int and string caches behind worked example 2 are CPython implementation details — dependable code treats `is` outside the three singletons as a bug, and reaches for a sentinel whenever "absent" must be told apart from every real value.

## Before moving on
<!-- bite: e9005df5-c056-4a42-8c9a-b781ea68fda7 -->

Two names on one list, an int that rebuilds instead of mutating, a default that remembers, copies at two depths, and `None` told apart from empty: the model now predicts every surprise in this lesson before it runs. The objects themselves are next — the specific containers Python hands you, and what each operation on them costs.

**Next:** [[languages/06-python/03-built-in-types-and-collections|03 — Built-in Types and Collections]]. The same objects, with their prices attached.

## Related
<!-- bite: 4e19717f-c70d-4e41-a506-6f77797af9d7 -->
- [[languages/06-python/03-built-in-types-and-collections|built-in types]] — the objects you'll use most
- [[languages/06-python/05-classes-and-the-object-model|classes]] — dunder methods and the protocols
- [[languages/06-python/08-typing-and-type-hints|typing]] — catching what dynamism lets through
- [[programming-fundamentals/05-variables-and-types|variables and types]] — the language-agnostic version
- [[os/05-memory-allocation|memory allocation]] — what "somewhere else" actually means

## About this lesson
<!-- bite: 29a1b114-45fd-4cd4-be11-9bba1110bb35 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` using only the standard library — the step snippets and worked examples 1–4, including the small-int cache pair (separately built `1000`s come out non-identical, literal `1000`s in one file identical, exactly as the lesson now states) and the mutable-default accumulation visible in `__defaults__`. The `copy.deepcopy` behaviour on open files/sockets is stated, not exercised.
- **Level:** Beginner → Intermediate. Names, objects and references — the model that explains mutable defaults, surprise aliasing, and why `is` is not `==`.

*Sources: the Python language reference, and the surprises Python programmers most often report.*
