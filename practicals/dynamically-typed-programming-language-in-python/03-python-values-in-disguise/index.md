---
id: 5caf92e3-b3cb-445d-a303-e6bc97257bcd
---

# Python Values in Disguise

**A Suya value can simply be a Python value, as long as Python's own rules stay out of it.**

## Before you start
<!-- bite: 65b9b156-a5a3-4908-bcff-50db9703a9fd -->

You need the tree from [[practicals/dynamically-typed-programming-language-in-python/02-a-tree-of-dataclasses/index|A Tree of Dataclasses]], and dictionaries from [[languages/06-python/03-built-in-types-and-collections|Built-in Types and Collections]].

After this lesson you will be able to:

- run a program with names, choices and loops;
- find the places where Python's rules differ from your language's rules;
- say when a text is freed, though nobody frees it.

## What an evaluator in Python is
<!-- bite: 1fbc5e40-407a-4714-94a5-b08c4be2ffc9 -->

The tree says what to do. Now something must do it: work out `1500 * 2`, remember that `price` is 1500, print the answer.

> **A tree-walking interpreter is a program that runs source code by visiting the nodes of its syntax tree and doing what each node says.**

There's something funny here. Python is an interpreter too. So a program will run our program, which runs the user's program. Suya will borrow a lot from Python: its numbers, its texts, its dictionaries. We only have to be careful about what comes along with them.

## Think of it like this
<!-- bite: 4cbfe0fc-7da7-4710-ba30-570e66172564 -->

Your cousin lends you his generator for the weekend. Very kind! It gives light, it charges your phone, and you didn't have to buy anything.

But it's **his** generator. It takes his kind of fuel, and it starts his way. If you treat it like your own, it'll surprise you at 9 pm.

Where the picture stops working: your cousin will tell you about the fuel. Python's rules are written down too, but nobody reads them to you.

## Where we stopped
<!-- bite: 561d6a52-72bb-49c7-bbb3-76781b8618a0 -->

`parse` gives back a tree, and `suya.py` shows it.

## Step 1: values we get for free
<!-- bite: 8f107240-db5a-4b69-834f-1c6b4b4a6855 -->

| In Suya | In Python |
|---|---|
| `nil` | `None` |
| `true` | `True` |
| `1500` | `1500.0`, a `float` |
| `"rice"` | `"rice"`, a `str` |

In C, a value is a struct with a label and a union. In C++, it's a variant. Here there's nothing to build. Why?

> **In a dynamically typed language, types belong to values, not to variables, and are checked while the program runs.**

Python is such a language, and Suya is another. Every Python value already carries its type, so it can be a Suya value as it is.

## Step 1: three small functions
<!-- bite: d1bd147b-0c06-4af0-a40f-f9e7b0b7879b -->

Save this as `value.py`:

```python
from lexer import write_number

# Any value a Suya program can hold.
Value = None | bool | float | str


def truthy(value: Value) -> bool:
    """Only false and nil count as false."""
    return value is not None and value is not False


def same(left: Value, right: Value) -> bool:
    """Python says 1.0 == True. Suya doesn't."""
    return type(left) is type(right) and left == right


def to_text(value: Value) -> str:
    match value:
        case None:
            return "nil"
        case bool():
            return "true" if value else "false"
        case float():
            return write_number(value)
        case str():
            return value
        case _:
            raise TypeError(f"{value!r} is not a Suya value")
```

Python has its own idea of what counts as false: `0` and `""` do. In Suya, only `false` and `nil` do. So we never write `if value:`. We call `truthy`.

## Step 2: scopes
<!-- bite: 1528ae14-618a-41d6-aaa0-e6da9a4dead4 -->

A **scope** is a place where names live. Each `{ }` in Suya makes a new one, inside the one around it.

![An inner scope with its own name a points out to the outermost scope, so looking for a name starts inside and goes outwards](../../images/suya-scopes.svg)

Save this as `scope.py`:

```python
from typing import Any

from mistake import Mistake


class Scope:
    """The names made in one place, and an arrow to the scope outside."""

    __slots__ = ("names", "parent")

    def __init__(self, parent: "Scope | None"):
        self.names: dict[str, Any] = {}
        self.parent = parent

    def define(self, name: str, value: Any, line: int) -> None:
        """Makes a new name in this scope."""
        if name in self.names:
            raise Mistake(line, f"{name} already exists here")
        self.names[name] = value

    def find(self, name: str, line: int) -> dict[str, Any]:
        """Finds the names that hold this one, here or further out."""
        scope = self
        while scope is not None:
            if name in scope.names:
                return scope.names
            scope = scope.parent
        raise Mistake(line, f"I don't know the name {name}")
```

`find` gives back the dictionary that holds the name, not the value. So one function serves for reading `a` and for changing it:

```python
scope.find("a", line)["a"]          # read
scope.find("a", line)["a"] = 2      # change
```

`parent` is a plain arrow to the scope outside. Who owns that scope? When may it be freed? In C++ and Rust, those were the big questions. Here we just write `self.parent = parent`, and go on.

## Step 3: the evaluator
<!-- bite: 97816b33-1517-4a0d-9ada-178108d673b1 -->

Save this as `interp.py`:

```python
import math

from mistake import Mistake
from scope import Scope
from tree import (Assign, Binary, Block, Expr, If, Let, Literal, Name, Print, Stmt, Unary,
                  While)
from value import Value, same, to_text, truthy


def run(program: list[Stmt]) -> None:
    """Does a whole program."""
    exec_all(program, Scope(None))


def exec_all(stmts: list[Stmt], scope: Scope) -> None:
    """Does statements in order."""
    for stmt in stmts:
        execute(stmt, scope)


def execute(stmt: Stmt, scope: Scope) -> None:
    """Does one statement."""
    match stmt:
        case Let(name, value, line):
            scope.define(name, evaluate(value, scope), line)
        case Print(value):
            print(to_text(evaluate(value, scope)))
        case Block(body):
            exec_all(body, Scope(scope))
        case If(cond, then, otherwise):
            if truthy(evaluate(cond, scope)):
                execute(then, scope)
            elif otherwise is not None:
                execute(otherwise, scope)
        case While(cond, body):
            while truthy(evaluate(cond, scope)):
                execute(body, scope)
        case _:
            evaluate(stmt, scope)  # an expression on its own, such as a = 2


def evaluate(expr: Expr, scope: Scope) -> Value:
    """Works out the value of an expression."""
    match expr:
        case Literal(value):
            return value
        case Name(name, line):
            return scope.find(name, line)[name]
        case Binary(op, left, right, line):
            first = evaluate(left, scope)
            # "and" and "or" may finish without looking at the right side.
            if op == "and":
                return evaluate(right, scope) if truthy(first) else first
            if op == "or":
                return first if truthy(first) else evaluate(right, scope)
            return calculate(op, first, evaluate(right, scope), line)
        case Assign(name, value, line):
            result = evaluate(value, scope)
            scope.find(name, line)[name] = result
            return result
        case Unary("!", right):
            return not truthy(evaluate(right, scope))
        case Unary(op, right, line):
            return -need_number(op, evaluate(right, scope), line)
        case _:
            raise TypeError(f"evaluate doesn't know {expr!r}")


def need_number(op: str, value: Value, line: int) -> float:
    """Checks that a value is a number before we do maths with it."""
    if isinstance(value, float):
        return value
    raise Mistake(line, f"{op} needs numbers, but got {to_text(value)}")


def calculate(op: str, left: Value, right: Value, line: int) -> Value:
    """Every operator except "and" and "or"."""
    if op == "==":
        return same(left, right)
    if op == "!=":
        return not same(left, right)
    if op == "+" and (isinstance(left, str) or isinstance(right, str)):
        return to_text(left) + to_text(right)

    l = need_number(op, left, line)
    r = need_number(op, right, line)
    if op in "/%" and r == 0:
        raise Mistake(line, "can't divide by zero")
    match op:
        case "+":
            return l + r
        case "-":
            return l - r
        case "*":
            return l * r
        case "/":
            return l / r
        case "%":
            return math.fmod(l, r) if math.isfinite(l) else math.nan
        case "<":
            return l < r
        case "<=":
            return l <= r
        case ">":
            return l > r
        case ">=":
            return l >= r
        case _:
            raise TypeError(f"calculate doesn't know {op}")
```

## Step 3: reading it
<!-- bite: 0db94aa8-2252-4fd4-84d1-14b296672abc -->

There are two functions with a `match`. `execute` **does** a statement. `evaluate` **works out** an expression and gives back its value.

Look at the last case of each. In `evaluate`, `case _` raises, as we learned. In `execute`, it doesn't: a statement that's none of the others must be an expression, so it goes to `evaluate`. If that doesn't know it either, it shouts for both.

**Predict:** in the case for `Block`, `Scope(scope)` makes a new scope inside the old one. Which line removes it when the block ends?

<details><summary>Check</summary>

None. When `exec_all` is finished, nothing points to that scope any more, so Python frees it. Step 6 looks at how.

</details>

## Step 4: run it
<!-- bite: 6bcea557-7f16-4717-b6c7-c0e7c7f5c717 -->

In `suya.py`, change the imports of our own files to these:

```python
from interp import run
from mistake import Mistake
from parser import parse
```

And the line that shows the tree becomes `run(parse(source))`. Save this as `fizzbuzz.suya`:

```text
# FizzBuzz, with suya and pepper
let i = 1;
while i <= 15 {
    if i % 15 == 0 { print "suya pepper"; }
    else if i % 3 == 0 { print "suya"; }
    else if i % 5 == 0 { print "pepper"; }
    else { print i; }
    i = i + 1;
}
```

```bash
./suya.py fizzbuzz.suya
```

It counts to 15, with `suya` for 3, `pepper` for 5, and `suya pepper` at the end.

Then the tests. In `test.sh`, keep everything up to the first `check` line, and replace the checks:

```sh
check 'print 1 + 2 * 3;' '7'
check 'print "₦" + 1500 * 2;' '₦3000'
check 'let a = 1; { let a = 2; print a; } print a;' '2
1'
check 'let a = 1; { a = 2; } print a;' '2'
check 'print false and 1 / 0;' 'false'
check 'let a = 1;
print b;' "line 2: I don't know the name b"
check 'let a = 1; let a = 2;' 'line 1: a already exists here'
check 'print 1 / 0;' "line 1: can't divide by zero"
check 'print "rice" * 2;' 'line 1: * needs numbers, but got rice'
check 'let price = 5
print price;' 'line 2: expected ; but found print'
check 'let b = @;' "line 1: I don't know the character '@'"
```

```text
11 passed, 0 failed
```

**Lab:** these files are in [`labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-python/03-python-values-in-disguise/labs/python) beside this lesson.

## Step 5: true is 1
<!-- bite: 1820be80-86be-4df6-b5bb-a2e168b64dbb -->

Those tests pass. So is Suya right? Look at `same` again. It checks the types first, and that looks like too much work. In a copy we made it the short way, `return left == right`, and ran the tests: 11 passed. Then we tried one line more:

```text
print 1 == true;
```

```text
true
```

Python's `True` is a number. Really: `True + 1` is 2. That's from its early days, when it had no `bool`. So `1.0 == True` is true in Python, and it walked straight into Suya.

The same surprise waits in `need_number`. A `bool` counts as an `int` for `isinstance`, but not as a `float`. All our numbers are `float`, so `true + 1` is still a mistake, as it should be.

## Step 5: the remainder
<!-- bite: a093e733-d201-4f85-8b40-d55c17f6e259 -->

Here's the second one. What is −7 % 3? It depends on whom you ask:

```python
import math
print(-7 % 3, math.fmod(-7, 3))
```

```text
2 -1.0
```

Both are right. After dividing by 3, Python's `%` wants an answer with the sign of the 3. Go, Rust, C and C++ keep the sign of the −7. Suya already existed in those four, so we use `math.fmod`.

`fmod` refuses a number that has become infinite, by raising an error of its own. That's why there's an `if` on that line.

## Step 5: how to find such things
<!-- bite: da532285-eb33-4b95-af96-590b8ff8f444 -->

None of the 11 tests caught either surprise. So how do you find the ones you don't think of?

> **Differential testing is testing in which the same inputs are given to two implementations that should agree, and every difference is examined.**

We already have Suya in C++. So we wrote a small Python script that makes odd programs: `-7 % 3`, `nil == false`, `1 / 0 * "a"`, and many random ones. It ran more than 2,000 of them through both versions, and compared what they printed.

Two programs differed at the end. C++ writes "not a number" as `-nan` where Python writes `nan`. And a number with 330 zeros after its point is too small for C++, while Python calls it 0. We left both.

## Step 6: a million texts
<!-- bite: 646c60c5-951e-4c69-b154-7729ae79ecdf -->

Here's a program that makes rubbish. Each turn builds a new text, and the old one isn't needed any more. Save it as `busy.suya`:

```text
# Makes a new text a million times, and keeps only the last one.
let i = 0;
let plate = "";
while i < 1000000 {
    plate = "plate " + i;
    i = i + 1;
}
print plate;
```

```bash
/usr/bin/time -f '%M KB, %e s' ./suya.py busy.suya
```

```text
plate 999999
16936 KB, 7.35 s
```

17 MB. A Suya program that prints one number needs 17 MB too, because that's Python itself. So a million texts cost nothing that lasted.

And yes, you saw the other number. The C++ version needs 0.25 seconds. We'll talk about it in [[practicals/dynamically-typed-programming-language-in-python/05-who-finds-the-circle/index|lesson 5]].

## Step 6: who freed them
<!-- bite: 842acc10-de14-4e51-8087-16fae4c5da68 -->

In C, this program kept every text until we wrote a collector. Here we wrote nothing at all. So who cleaned up?

> **Reference counting is a technique in which each object keeps the number of references to it, and is destroyed when that number reaches zero.**

A **reference** is an arrow: a name, a field or a list that points to the object. The Python that most people use is called CPython, and it does this for every object.

![Before the change, the name plate points to the text plate 8, with a count of 1. After it, plate points to plate 9, and the count of plate 8 is 0, so it's freed](../../images/suya-python-count.svg)

The text `plate 8` is gone at the very moment `plate` gets its new value. In C++ you ask for this with `shared_ptr`, where you need it. In Python you can't say no.

## Your project so far
<!-- bite: aea63bf6-b5a7-4ec6-8e6e-037da4c8e57f -->

```text
suya/
├── busy.suya      ← makes a lot of rubbish
├── fizzbuzz.suya  ← choices and loops
├── interp.py      ← walks the tree and does it
├── lexer.py
├── mistake.py
├── parser.py
├── price.suya
├── scope.py       ← where names live
├── suya.py        ← now runs the program
├── test.sh        ← now checks what programs print
├── tree.py
└── value.py       ← what a Suya value can be
```

## Common pitfalls and traps
<!-- bite: a76e9439-5e0b-49a7-9408-f4c4ac73695c -->

1. **Writing `if value:` for the user's values.** `0` and `""` would count as false.
2. **Comparing with `==` alone.** `1 == true` would be true.
3. **Checking for a number with `isinstance(value, (int, float))`.** `True` passes that check, because `bool` is a kind of `int`.
4. **Believing the tests.** They only know the questions you thought of.

## Check your understanding
<!-- bite: 188c512c-679f-4da5-b889-eff875052ced -->

Try each one before you open the answer.

1. <!-- q: mcq id="ade29ede" -->
   What does Python say to `isinstance(True, int)`?

   - [x] `True`
   - [ ] `False`
   - [ ] It raises a `TypeError`

   <details><summary>Answer</summary>

   In Python, `bool` is a special kind of `int`. That's why `True + 1` is 2.

   </details>

2. <!-- q: exact id="3835c67d" answer="-1" -->
   What does Suya print for `print -7 % 3;`?

   <details><summary>Answer</summary>

   **−1**. We use `math.fmod`, which keeps the sign of the first number.

   </details>

3. <!-- q: exact id="16f606e1" answer="yes" -->
   What does this Suya program print?

   ```text
   if 0 { print "yes"; } else { print "no"; }
   ```

   <details><summary>Answer</summary>

   **yes**. Only `false` and `nil` count as false in Suya. Python would say no, and that's why we have `truthy`.

   </details>

4. <!-- q: open id="343c25ea" -->
   `find` gives back a dictionary, and not the value. What would go wrong with `a = 2` if it gave back the value?

   <details><summary>Answer</summary>

   Model answer: we would have the old value in our hand, but no way to say where the new one goes. The name may live in a scope further out, so we need the dictionary that holds it.

   </details>

## Practice — independent task
<!-- bite: 433bf04b-800c-41e0-b36c-659b9f44ec98 -->

Python has a class called `ChainMap`, in `collections`. It holds several dictionaries, and looks through them one by one. That sounds like our `Scope`!

1. In a copy, write `Scope` with a `ChainMap` inside, and keep `define` and `find`.
2. Before you run the tests, read what `ChainMap` does when you **change** a name. Predict which test will fail.
3. Run `test.sh`. Don't run `busy.suya` before you've understood the failure.

**Done when** you can name the one test that fails, and say why `busy.suya` would never stop.

<details><summary>Hint</summary>

Reading goes through all the dictionaries. Writing only touches the first one. So what does `i = i + 1` do inside a loop's own block?

</details>

## Before moving on
<!-- bite: d159897e-dade-468b-aba0-02f71caa3bf5 -->

You're ready when you can name two Python rules that Suya must not borrow, and the line of our code that stops each.

**Next:** [[practicals/dynamically-typed-programming-language-in-python/04-a-limit-on-the-calls/index|A Limit on the Calls]]. We add functions. The hard part of the C++ version turns out to be easy, and the easy part fails.

## Related
<!-- bite: 40cb1c10-3a40-4286-b533-ae6628c8d41c -->

- [[practicals/dynamically-typed-programming-language-in-cpp/03-cleaning-up-at-the-brace/index|Cleaning Up at the Brace]]: the same evaluator in C++, where things are freed at the brace.
- [[practicals/dynamically-typed-programming-language-in-c/03-asking-for-memory/index|Asking for Memory]]: the same in C, where nothing is freed yet.
- [[languages/06-python/02-the-data-model|The Data Model]]: names, objects and truthiness in Python.

## About this lesson
<!-- bite: fcfa7458-cca2-4419-bd71-7c2a6920d350 -->

**Level:** Intermediate. Part 3 of 5 on writing a language in Python. **Checked:** all the code ran with Python 3.12 and 3.14 on Linux, and the output is what it printed. The finished program of [[practicals/dynamically-typed-programming-language-in-python/05-who-finds-the-circle/index|lesson 5]] was compared with the C++ version on more than 2,000 programs. The practice task was solved and run. Memory and time were measured on one laptop on 2026-12-24, so yours will differ.
