---
id: 07b3f02f-44a2-447c-9609-76a93c81ae80
---

# A Limit on the Calls

**Every call in Suya costs several calls in Python, and Python only allows so many.**

## Before you start
<!-- bite: b57eb70f-0b67-4f11-955c-a7933ddbc7fc -->

You need the running interpreter from [[practicals/dynamically-typed-programming-language-in-python/03-python-values-in-disguise/index|Python Values in Disguise]], and closures from [[languages/06-python/04-functions-and-scope|Functions and Scope]].

After this lesson you will be able to:

- add functions and closures to a language;
- say why `None` can't mean two things at once;
- explain Python's recursion limit, and change it safely.

## What a Suya function is made of
<!-- bite: f16e77eb-feac-422c-af33-e5496b328c4b -->

A function is two things together: its code, and the scope it was made in.

> **A closure is a function together with the environment in which it was defined, so that it can use variables from that environment even after the surrounding code has finished.**

The **environment** is the scope: the place where the names live.

"Even after the surrounding code has finished." In the C and C++ versions, this sentence broke the program. A scope was freed, and a function still needed it. What will it do to us?

## Think of it like this
<!-- bite: 960b9839-5cf2-4aa3-b143-381657f36451 -->

You call customer care. They put you on hold and call the bank. The bank puts them on hold and calls the head office. Nobody can hang up, because each one is waiting for an answer.

Each waiting call needs a line. If the phone company has 1,000 lines, then one long chain of "please hold" can use them all.

Where the picture stops working: people get tired and hang up. A program waits politely until the last line is gone, and then everything falls at once.

## Where we stopped
<!-- bite: 6529d2c1-a91f-42cc-8b85-c1e8091655ec -->

Suya has names, choices and loops. This is the program we want next, `orders.suya`, where each table keeps its own count:

```text
# One counter for each table. Each one remembers its own number.
fn make_counter(table) {
    let orders = 0;
    fn add() {
        orders = orders + 1;
        return table + ": " + orders;
    }
    return add;
}

let table_one = make_counter("Table 1");
let table_two = make_counter("Table 2");
print table_one();
print table_one();
print table_two();

fn fib(n) {
    if n < 2 { return n; }
    return fib(n - 1) + fib(n - 2);
}
print fib(20);
```

![table_one and table_two are two functions with the same code, and each one points to its own scope: Table 1 has orders = 2 and Table 2 has orders = 1](../../images/suya-closures.svg)

## Step 1: new pieces
<!-- bite: 6a5a08fe-f591-4138-925a-c6176ff6dad5 -->

In `tree.py`, add this above `Expr`, and add `| Call` at the end of `Expr`:

```python
@dataclass(slots=True)
class Call:
    callee: "Expr"
    args: list["Expr"]
    line: int
```

Then add these two above `Stmt`, and put `Fn | Return` before `Expr` in it:

```python
@dataclass(slots=True)
class Fn:
    name: str
    params: list[str]
    body: Block
    line: int


@dataclass(slots=True)
class Return:
    value: Expr
```

And teach `show` about them, above its `case _`:

```python
        case Call(callee, args):
            return f"({' '.join(['call', show(callee), *map(show, args)])})"
        case Fn(name, params, body):
            return f"({' '.join(['fn', name, *params, show(body)])})"
        case Return(value):
            return f"(return {show(value)})"
```

In C++ and Rust, the compiler now gives you a list of what else to change. Python gives you nothing. You must remember that `execute` and `evaluate` need new cases too.

## Step 2: reading functions and calls
<!-- bite: bbfa8aa5-2536-49bc-8b5d-a59b94469f49 -->

In `parser.py`, add `Call`, `Fn` and `Return` to the import. Add this above `choice`:

```python
    def function(self, line: int) -> Fn:
        name = self.name()
        params = []
        self.expect("(")
        while not self.sees(")"):
            if params:
                self.expect(",")
            params.append(self.name())
        self.expect(")")
        return Fn(name, params, self.block(), line)
```

In `statement`, add this after the lines for `{`:

```python
        if self.match("fn"):
            return self.function(line)
```

In `simple`, add this after the lines for `print`:

```python
        if self.match("return"):
            return Return(Literal(None, line) if self.sees(";") else self.expression())
```

Then calls. Add this above `unary`, and in the last line of `unary`, change `self.primary()` to `self.call()`:

```python
    def call(self) -> Expr:
        """A value, then any calls after it: make("Table 1")()"""
        left = self.primary()
        while self.sees("("):
            line = self.next().line
            args = []
            while not self.sees(")"):
                if args:
                    self.expect(",")
                args.append(self.expression())
            self.expect(")")
            left = Call(left, args, line)
        return left
```

The `while` is there because a call can give back a function, which you can call too: `make("Table 1")()`.

## Step 3: a function is a value
<!-- bite: 06c1dc01-30a1-4ddd-afad-8072d577062d -->

In `value.py`, change everything above `truthy` to this:

```python
from dataclasses import dataclass

from lexer import write_number
from scope import Scope
from tree import Fn


@dataclass(slots=True, eq=False)  # two functions are equal only if they are the same one
class Function:
    """A function's code, and the scope it was made in."""

    code: Fn
    home: Scope


# Any value a Suya program can hold.
Value = None | bool | float | str | Function
```

And add this to `to_text`, above its `case _`:

```python
        case Function(code):
            return f"<fn {code.name}>"
```

`home` is a plain arrow to a scope. No counting to write, no choice between three kinds of pointer. As long as the function exists, its arrow does, and Python keeps the scope.

`eq=False` turns off the free comparison of dataclasses. Two functions are equal only when they are the very same one.

## Step 4: leaving a function
<!-- bite: f47ddb2e-a374-48e9-9a55-97562cc4c909 -->

`return` may sit inside a loop inside an `if`. All of them must stop, and the value must travel out. So `execute` must now give something back: "carry on", or "we're leaving, with this value".

The quick way is to give back `None` for "carry on", and the value itself for "leaving". But what about this function?

```text
fn find() { return nil; print "still here"; }
```

`nil` is `None` in our disguise. So "leaving with `nil`" would look exactly like "carry on", and the `print` would run. One `None` can't mean two things.

So we wrap the value in a small box. In `interp.py`, bring in `dataclass` from `dataclasses`, add `Call`, `Fn` and `Return` to the import from `tree`, and `Function` to the import from `value`. Then add this above `run`:

```python
MAX_DEPTH = 1000

depth = 0  # how many Suya calls we are inside


@dataclass(slots=True)
class Leaving:
    """We are leaving a function with this value. None means "carry on"."""

    value: Value
```

## Step 4: the statements
<!-- bite: 6defc5a3-2628-4fe0-b412-1955e6377e02 -->

Replace `exec_all` and `execute` with these:

```python
def exec_all(stmts: list[Stmt], scope: Scope) -> Leaving | None:
    """Does statements in order, and stops early at a return."""
    for stmt in stmts:
        leaving = execute(stmt, scope)
        if leaving is not None:
            return leaving
    return None


def execute(stmt: Stmt, scope: Scope) -> Leaving | None:
    """Does one statement."""
    match stmt:
        case Let(name, value, line):
            scope.define(name, evaluate(value, scope), line)
        case Print(value):
            print(to_text(evaluate(value, scope)))
        case Block(body):
            return exec_all(body, Scope(scope))
        case If(cond, then, otherwise):
            if truthy(evaluate(cond, scope)):
                return execute(then, scope)
            if otherwise is not None:
                return execute(otherwise, scope)
        case While(cond, body):
            while truthy(evaluate(cond, scope)):
                leaving = execute(body, scope)
                if leaving is not None:
                    return leaving
        case Fn(name, _, _, line):
            scope.define(name, Function(stmt, scope), line)
        case Return(value):
            return Leaving(evaluate(value, scope))
        case _:
            evaluate(stmt, scope)  # an expression on its own, such as a call
    return None
```

`While` now looks at what its body gave back, and stops at once if we're leaving.

## Step 4: the call
<!-- bite: 747c0dca-53b7-4ab8-8e0c-90b3ac82dafd -->

In `evaluate`, add this case:

```python
        case Call(callee, args, line):
            return call(evaluate(callee, scope), args, scope, line)
```

And this function below `evaluate`:

```python
def call(function: Value, args: list[Expr], scope: Scope, line: int) -> Value:
    """Calls a Suya function, in a new scope inside the function's home."""
    global depth
    if not isinstance(function, Function):
        raise Mistake(line, "only functions can be called")
    code = function.code
    if len(args) != len(code.params):
        raise Mistake(line, f"{code.name} needs {len(code.params)} values, but got {len(args)}")

    inner = Scope(function.home)
    for param, arg in zip(code.params, args):
        inner.define(param, evaluate(arg, scope), line)

    if depth == MAX_DEPTH:
        raise Mistake(line, f"{code.name} called itself too many times")
    depth += 1
    leaving = exec_all(code.body.body, inner)
    depth -= 1
    return leaving.value if leaving is not None else None
```

Look at `Scope(function.home)`. The new scope sits inside the function's **home**, not inside the place where it was called. That's how `add` finds `orders`.

## Step 5: run it
<!-- bite: 9dd3c8f0-52d6-43bd-abf8-c0af75444439 -->

```bash
./suya.py orders.suya
```

```text
Table 1: 1
Table 1: 2
Table 2: 1
6765
```

Look at that. The first try, and each table keeps its own count. In C++, this very step gave us a pointer to a dead scope and a program that never stopped. In C, it was a `free` too early.

Here it can't happen. `add` points to its home, so the home has a count of at least 1, so it stays. Nobody has to decide when a scope dies.

So Python wins? Let's run the tests first.

## Step 6: the test that fails
<!-- bite: 1bcf446a-7063-4739-a607-866f16f2930b -->

In `test.sh`, add these after the check for `false and 1 / 0`:

```sh
check 'fn f() {} print f(); print f;' 'nil
<fn f>'
check 'fn f() { let i = 0; while true { i = i + 1; if i == 3 { return i; } } } print f();' '3'
check 'fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); } print fib(20);' '6765'
check 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; }
let a = make(); let b = make(); a(); a(); print a(); print b();' '3
1'
check 'let x = "outside"; fn show() { print x; }
fn go() { let x = "inside"; show(); } go();' 'outside'
```

And these at the end of the checks:

```sh
check 'fn f(a) {}
f();' 'line 2: f needs 1 values, but got 0'
check 'fn f() { return f(); } f();' 'line 1: f called itself too many times'
```

`sh test.sh ./suya.py` printed about a thousand lines. The end was:

```text
RecursionError: maximum recursion depth exceeded
17 passed, 1 failed
```

The one that failed is `fn f() { return f(); } f();`. It calls itself for ever, so it **should** fail, but with our message, after 1,000 calls. Python stopped it before we could.

> **Recursion is the calling of a function by itself, directly or through other functions.**

## Step 6: five for one
<!-- bite: 5808d790-fb82-47b1-8342-d267aebd6b05 -->

Is it only a matter of the message? Try a program with nothing wrong in it:

```text
fn sum(n) { if n == 0 { return 0; } return n + sum(n - 1); }
print sum(200);
```

That failed as well. The highest that worked was `sum(197)`. Python allows 1,000 calls inside one another. So why do we get fewer than 200?

![One Suya call of sum takes five Python calls: call, exec_all, execute for the return, evaluate for the plus, and evaluate for the next call](../../images/suya-python-frames.svg)

> **A stack frame is the record of one active function call: its local variables and the place to return to.**

One call in Suya makes five frames in Python, and 1,000 ÷ 5 = 200. The few that are missing were used before `sum` began.

## Step 7: move the limit
<!-- bite: 8bfda1f8-6fbb-490d-8c18-f2e25108a3d6 -->

In `main`, add this above the `try`:

```python
    sys.setrecursionlimit(100_000)  # our own limit, of 1,000 Suya calls, comes first
```

Isn't that dangerous? The limit used to protect Python itself: too many calls filled the C stack, and the program crashed. Since Python 3.11, a Python function that calls a Python function doesn't use the C stack. Its frames live in ordinary memory, which can grow.

Now our own limit of 1,000 Suya calls comes first. 100,000 ÷ 1,000 leaves 100 frames for each Suya call, and ours normally needs about five.

## Step 7: a last net
<!-- bite: 83e03a22-0238-400e-8754-1da297f2be77 -->

Can a program still go past 100,000? Yes, with a silly number of brackets inside each other. In C or C++ that ends in a crash, and there's nothing to catch. In Python it's an exception like any other. So add this after the other `except` in `main`:

```python
    except RecursionError:
        return fail("this program goes too deep")
```

And the tests:

```text
18 passed, 0 failed
```

**Lab:** these files are in [`labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-python/04-a-limit-on-the-calls/labs/python) beside this lesson.

## Your project so far
<!-- bite: 1d9d4674-3ecb-40c1-84c0-afdba0682db2 -->

```text
suya/
├── busy.suya, fizzbuzz.suya
├── interp.py      ← now calls functions
├── lexer.py
├── mistake.py
├── orders.suya    ← functions that remember
├── parser.py      ← now reads fn, return and calls
├── price.suya
├── scope.py
├── suya.py        ← moves Python's limit
├── test.sh
├── tree.py        ← three new pieces
└── value.py       ← a function is a value too
```

## Common pitfalls and traps
<!-- bite: a6e035c8-cd0d-4294-95c9-51f4ca82bda0 -->

1. **Using `None` for "nothing happened" when `None` is also a real answer.** Wrap the real answer.
2. **Raising the limit without having your own.** Then a function that calls itself for ever eats memory until the limit, or until the memory is gone.
3. **Raising it in an old Python.** Before 3.11, a very high limit could crash Python itself.
4. **Using the caller's scope as the parent.** Then a function would change its meaning depending on who calls it.

## Check your understanding
<!-- bite: 494b2e95-4ac1-4fd9-858f-9ad2da0304fe -->

Try each one before you open the answer.

1. <!-- q: exact id="d2796b6d" answer="125" -->
   In another interpreter, one call of the user's language takes 8 Python calls. Python's limit is 1,000. About how many of the user's calls can be inside one another?

   <details><summary>Answer</summary>

   1,000 ÷ 8 = **125**, or a few less, since some calls are already running at the start.

   </details>

2. <!-- q: mcq id="d0bc2f2a" -->
   `make` has returned `up`, and `up` still uses `n` from the scope of `make`. Why is that scope still there in our Python version?

   - [ ] Because `make` might be called again
   - [x] Because `up` has an arrow to it, so its count isn't 0
   - [ ] Because Python never frees anything before the end

   <details><summary>Answer</summary>

   The `home` of `up` is a reference. An object with a reference to it isn't freed.

   </details>

3. <!-- q: gap id="4aad3f51" answers="Leaving;None" -->
   When a function runs `return nil;`, `execute` gives back a ___ with `None` inside. When a statement is simply finished, it gives back ___.

   <details><summary>Answer</summary>

   `Leaving` and `None`. The box makes the two cases different.

   </details>

4. <!-- q: open id="9238d1ca" -->
   A friend's program stops with a `RecursionError` on a list of 5,000 things inside each other. They want to set the limit to 1,000,000. What would you ask them first?

   <details><summary>Answer</summary>

   Model answer: is it really that deep, or does it call itself for ever? If it's for ever, a higher limit only makes it fail later, with more memory used. If it's really deep, how deep can it get, and how many Python calls does each level take? Then choose a limit a bit above that, or use a loop.

   </details>

## Practice — independent task
<!-- bite: 2d74acf2-4367-4006-9b04-442c8f643101 -->

Give Suya a function that's written in Python: `length("rice")` should give 4.

1. A Python function can be a Suya value too. Put it into the outermost scope, in `run`, before the program starts.
2. Teach `call` about it. Python's `callable(value)` tells you if something can be called.
3. Suya numbers are all `float`. What does Python's `len` give back?
4. Decide what `print length;` and `length(5)` should do, and make them do it. The user must never see a Python error.

**Done when** `print length("₦rice") + 1;` prints 6, `length(5)` gives a message with a line number, and the 18 tests still pass.

## Before moving on
<!-- bite: 7509edf0-1529-49d2-8b93-9283792e1ee4 -->

You're ready when you can name the five Python calls behind one Suya call.

**Next:** [[practicals/dynamically-typed-programming-language-in-python/05-who-finds-the-circle/index|Who Finds the Circle]]. A function points to its scope, and the scope points to the function. In C++ and Rust, that was a leak.

## Related
<!-- bite: 0deb5734-99db-4987-8464-14c632b2065e -->

- [[practicals/dynamically-typed-programming-language-in-cpp/04-when-the-brace-is-too-early/index|When the Brace Is Too Early]]: the same step in C++, where the scope dies too soon.
- [[practicals/dynamically-typed-programming-language-in-rust/05-a-full-stack-and-a-leak/index|A Full Stack and a Leak]]: deep calls in Rust, which end in a crash.
- [[practicals/dynamically-typed-programming-language-in-go/04-functions-that-remember/index|Functions That Remember]]: the same functions in Go.

## About this lesson
<!-- bite: bf058ee0-e404-4421-9df2-173357789c51 -->

**Level:** Advanced. Part 4 of 5 on writing a language in Python. **Checked:** all the code ran with Python 3.12 and 3.14 on Linux, and the output is what it printed, including the version without a higher limit. `sum(197)` was the highest that worked in both. The practice task was solved and run.
