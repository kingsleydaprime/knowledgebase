---
id: 222a68c0-5618-4db0-88aa-a34ec9fa369c
---

# Who Finds the Circle

**Python counts references like a `shared_ptr`, and then it also goes looking for the circles that counting misses.**

## Before you start
<!-- bite: ced4d88d-b616-4591-b7a6-020b47d87d45 -->

You need Suya with functions, from [[practicals/dynamically-typed-programming-language-in-python/04-a-limit-on-the-calls/index|A Limit on the Calls]].

After this lesson you will be able to:

- show that Python frees circles, by switching that part off;
- explain how it finds them without knowing where to start;
- say what Python's comfort costs, in seconds.

## What a garbage collector is
<!-- bite: eaf56dfb-8cc2-4762-9998-e7ed33dfef38 -->

> **Garbage collection is the automatic finding and freeing of memory that a program can no longer use.**

You could say that counting references is already that, and many books do. But in Python, "the garbage collector" usually means a second helper, in a module called `gc`. It exists for one job only: circles.

> **A reference cycle is a group of objects that refer to one another, so that their reference counts never reach zero.**

Every `fn` in Suya makes one. The function points to its home, and its home has a name that points to the function. In C++ and Rust, 100,000 of them were a leak of 40 MB. So does Python really do better, or does it only hide it well?

## Think of it like this
<!-- bite: 4ca7428f-f825-4eef-9df8-6404fbe6fd8d -->

Two people stand at a door. "After you," says the first. "No, after you," says the second. If everybody follows the rule, nobody ever goes through.

Counting is that rule. But this building has a guard. Now and then, the guard walks past and asks one question: "Is anybody **else** waiting for you two?" If not, both are sent home.

Where the picture stops working: the guard doesn't know who came first and doesn't care. Both go at the same moment.

## Where we stopped
<!-- bite: a9b3d92c-8cb6-48a2-8511-ada4e6fca366 -->

All 18 tests pass, and we've never thought about memory.

## Step 1: ask Python what's there
<!-- bite: 7be0f58d-2012-44f2-96e1-7f4eb2c79beb -->

In C++, we wrote a list of living scopes to see what was stuck. Python already keeps such a list. Replace `suya.py` with this:

```python
#!/usr/bin/env python3
import argparse
import gc
import sys
from pathlib import Path

from interp import run
from mistake import Mistake
from parser import parse
from scope import Scope


def fail(message: object) -> int:
    """Prints what went wrong, after everything the program printed before it."""
    sys.stdout.flush()
    print(message, file=sys.stderr)
    return 1


def report() -> None:
    """Asks Python's own collector which scopes are still in memory."""
    before = sum(isinstance(thing, Scope) for thing in gc.get_objects())
    gc.collect()
    after = sum(isinstance(thing, Scope) for thing in gc.get_objects())
    print(f"scopes left at the end: {before}, after one more look: {after}", file=sys.stderr)


def main() -> int:
    options = argparse.ArgumentParser(prog="suya")
    options.add_argument("program")
    options.add_argument("--memory", action="store_true", help="count the scopes left at the end")
    options.add_argument("--no-gc", action="store_true", help="never look for circles")
    chosen = options.parse_args()

    if chosen.no_gc:
        gc.disable()
    sys.setrecursionlimit(100_000)  # our own limit, of 1,000 Suya calls, comes first
    try:
        run(parse(Path(chosen.program).read_bytes().decode()))
    except (Mistake, OSError, UnicodeDecodeError) as problem:
        return fail(problem)
    except RecursionError:
        return fail("this program goes too deep")
    if chosen.memory:
        report()
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

`gc.get_objects()` gives every object that the collector watches, and we count the scopes among them. `gc.collect()` says "look for circles now, everywhere".

`--no-gc` calls `gc.disable()`. That switches off the second helper. The counting goes on, because nobody can switch that off.

## Step 1: the smallest circle
<!-- bite: 536a54c9-e1ed-49cb-bd20-e9989ee7734a -->

Save this as `leak.suya`:

```text
{ let a = 1; }
{ let a = 1; fn f() {} }
```

```bash
./suya.py --memory leak.suya
```

```text
scopes left at the end: 2, after one more look: 0
```

Two blocks. The scope of the first was freed at its brace, by counting. The second has a function in it, so it was stuck, and it holds the outermost scope. Those are the 2, the same 2 as in C++.

Then the collector looked once, and they were gone.

## Step 2: a hundred thousand circles
<!-- bite: 25cb24cb-8209-41b9-9edc-e08e28da36dd -->

One look at the end could also be done by hand. What matters is what happens **while** the program runs. Save this as `cycle.suya`:

```text
let i = 0; while i < 100000 { let a = 1; fn f() {} i = i + 1; }
```

```bash
/usr/bin/time -f '%M KB' ./suya.py --memory cycle.suya
/usr/bin/time -f '%M KB' ./suya.py --memory --no-gc cycle.suya
```

```text
scopes left at the end: 584, after one more look: 0
17200 KB
scopes left at the end: 100001, after one more look: 0
47728 KB
```

![Memory used by cycle.suya: 17,132 KB without the function, 17,200 KB with 100,000 circles, and 47,728 KB with the collector off](../../images/suya-python-memory.svg)

There it is. With the collector off, Python leaks like the others: 30 MB of circles. With it on, the program needs no more memory than one that makes no circles at all.

## Step 3: how it finds them
<!-- bite: b2f412e9-6266-4aa0-96af-736b64ee1d0f -->

Our collector in C started from the names in use, and marked everything it could reach. Python does it the other way round. It takes a group of objects and asks each one: "Does anybody **outside** this group point to you?"

It can work that out from the counts:

1. Copy the count of each object.
2. Go through the group. For every arrow from one of them to another, take 1 off the copy of the one it points to.
3. What's left is the number of arrows from outside. If it's more than 0, that object is in use, and so is everything it can reach.
4. The rest only have each other. Free them.

![The scope points to its names, the names point to f, and f points to the scope. Each has a count of 1, and that 1 comes from inside, so 0 are left](../../images/suya-python-circle.svg)

All three have a count of 1, and all three lose it in step 2. Nobody outside needs them.

## Step 3: when it looks
<!-- bite: 7cb8fde9-516f-436c-a04d-2b447a49042f -->

Looking takes time, so it doesn't happen after every line. Python counts how many objects were made, minus how many were freed. When that passes a limit, it looks at the new ones. You can ask for the limit:

```bash
python3 -c "import gc; print(gc.get_threshold())"
```

```text
(2000, 10, 10)
```

The first number is that limit, in our Python 3.14. In 3.12 it's 700.

**Predict:** at the end of `cycle.suya`, 584 scopes were left. Each circle has 3 objects: the scope, its names and the function. Does that fit with the limit?

<details><summary>Check</summary>

584 × 3 = 1,752, a bit under 2,000. So those are the circles made since the last look. We counted the looks as well: 144 of them in this one program.

</details>

## Step 4: the chain that crashed C++
<!-- bite: 1a918fbf-108b-4206-95dc-ccdad5adfdd7 -->

The C++ version ended with a practice task, `drop.suya`. Each function remembers the one before it, 200,000 in a row, and then the last one is let go:

```text
let last = nil;
fn link(old) {
    fn f() { return old; }
    last = f;
    f = nil;
}
let i = 0;
while i < 200000 {
    link(last);
    i = i + 1;
}
last = nil;
print "done";
```

In C++, each destructor called the next, until the stack was full and the program crashed. The Python version prints `done`.

It isn't luck. CPython has the same problem inside, and its authors solved it: when freeing goes too deep, the rest is put on a waiting list and freed in a loop. That's exactly what the task asked **you** to write.

## Step 5: now the price
<!-- bite: 473dcd6b-9512-4cd3-ad09-47766f659bfc -->

We've had it easy for five lessons. Here's the bill. `fib(27)` makes about 636,000 calls in Suya. Save this as `fib.suya`:

```text
fn fib(n) { if n < 2 { return n; } return fib(n-1) + fib(n-2); }
print fib(27);
```

![Time for fib(27): C 0.12 seconds, C++ 0.19, Rust 0.20, Go 0.31 and Python 4.4](../../images/suya-python-speed.svg)

Python needs 4.4 seconds. That's about 14 times as long as Go, and 37 times as long as C.

Is it the collector's fault? We ran it with `--no-gc` too: 4.4 seconds. So no.

## Step 5: where the time goes
<!-- bite: 1a5acc4f-9906-4ad0-8b0d-05df57690a72 -->

Don't guess. Ask:

```bash
python3 -m cProfile -s ncalls suya.py fib.suya
```

A **profiler** counts every call and measures its time. It makes the program slower while it looks, so read the counts and not the seconds. These are three of ours:

```text
   ncalls
  5720587  evaluate
  4452945  isinstance
  3178102  need_number
```

5.7 million times `evaluate`, for 636,000 calls of `fib`: 9 pieces of tree for each. And each time, `match` tries `Literal`, then `Name`, then `Binary`, and so on, until one fits.

Now the thing to see. Python doesn't run on the computer directly either. **It** walks through our `evaluate` step by step, in a program written in C. So for one `+` in Suya, C runs Python, and Python runs Suya.

How much is that second floor? The same `fib(27)` written straight in Python takes 0.031 seconds. Through Suya, it's about 140 times as long.

## Five languages, side by side
<!-- bite: 81052db7-35bb-471d-96b8-d974a48426d6 -->

| | Go | Rust | C | C++ | Python |
|---|---|---|---|---|---|
| A piece of the tree | any type, with a type switch | an enum | a tagged union | a variant | a dataclass, with `match` |
| Forgetting a case | found when it runs | the compiler refuses | GCC refuses, if you ask | the compiler refuses, unless another type fits | nothing happens, unless you write `case _` |
| Sharing a scope | a plain pointer | `Rc` and `RefCell` | a plain pointer | `shared_ptr` | a plain name |
| Circles in memory | collected | they leak | collected, by you | they leak, until we break them | collected, by a second helper |
| Using freed memory | can't happen | the compiler refuses | happens, and may stay silent | happens, and may stay silent | can't happen |
| `fib(27)` on our laptop | 0.31 s | 0.20 s | 0.12 s | 0.19 s | 4.4 s |
| Lines of code, without tests | 757 | 836 | 1,243 | 837 | 661 |

The programs aren't built the same way inside, so the first four times don't rank the languages. The fifth is another matter.

## What Python really gave us
<!-- bite: ff7aecaf-97c2-47ea-b6fc-69e4e4aa3cdc -->

In this project, we never freed anything, never chose a pointer, and never waited for a compiler. The lexer became one pattern. The closures worked at the first try.

What did we pay?

1. **Speed.** Every step goes through one more interpreter.
2. **Surprises at run time.** A forgotten case, or `1 == true`, waits quietly until a program meets it.
3. **Somebody else's rules.** Its numbers, its `%`, its limit on calls. We had to know them to keep them out.

So a good way to work is this: try a language in Python first, while you're still changing your mind about it every day. When the rules are settled and people need speed, write it again in another language. And keep the tests, because they don't care what it's written in.

**Lab:** these files are in [`labs/python/`](https://github.com/kingsleydaprime/knowledgebase/tree/main/practicals/dynamically-typed-programming-language-in-python/05-who-finds-the-circle/labs/python) beside this lesson.

## Your project so far
<!-- bite: 1ad298f3-2b36-4fc9-aca9-91bba43dba84 -->

```text
suya/
├── busy.suya, fizzbuzz.suya
├── cycle.suya     ← 100,000 circles
├── interp.py
├── leak.suya      ← the smallest circle
├── lexer.py
├── mistake.py
├── orders.suya, price.suya
├── parser.py
├── scope.py
├── suya.py        ← now has --memory and --no-gc
├── test.sh
├── tree.py
└── value.py
```

## Common pitfalls and traps
<!-- bite: 00962a89-139e-4c61-8228-232a7df145c7 -->

1. **Switching the collector off "for speed" and forgetting it.** Here it gained nothing, and every circle stays until the end.
2. **Thinking that `gc.disable()` stops all freeing.** Counting goes on. Only circles stay.
3. **Calling `gc.collect()` everywhere.** Each call looks at everything. Python already picks its moments.
4. **Reading the seconds of a profiler as real time.** It slows the program down. Ours went from 4.4 to 13 seconds.

## Check your understanding
<!-- bite: 4372d76d-0d22-49bf-8e78-978fce4bd6ae -->

Try each one before you open the answer.

1. <!-- q: exact id="8af03a30" answer="0" -->
   Two objects point to each other. Nobody else points to them, so each has a count of 1. The collector takes off the arrows from inside the group. What's left for each?

   <details><summary>Answer</summary>

   1 − 1 = **0**. So nobody outside uses them, and both can be freed.

   </details>

2. <!-- q: exact id="eefa3ed6" answer="2" -->
   Three objects make a circle: A points to B, B to C, and C to A. A name in the running program also points to A. What is A's count?

   <details><summary>Answer</summary>

   One arrow from C and one from the name make **2**. After taking off the inside arrow, 1 is left. So A is in use, and so are B and C, because A leads to them.

   </details>

3. <!-- q: mcq id="f126c95f" -->
   After `gc.disable()`, a program builds a new text a million times and keeps only the last one. What happens to its memory?

   - [x] It stays small
   - [ ] It grows with every text
   - [ ] It grows, but only for long texts

   <details><summary>Answer</summary>

   There are no circles here. Each old text reaches a count of 0 and is freed at once, by counting.

   </details>

4. <!-- q: open id="63e91010" -->
   Our Suya in Python is slow. A friend says, "Turn off the garbage collector." What would you answer, and how would you show it?

   <details><summary>Answer</summary>

   Model answer: measure first. With the collector off, `fib(27)` took the same time. The profiler shows where the time goes: millions of calls to `evaluate`. To be faster, do less work for each piece of the tree.

   </details>

## Practice — independent task
<!-- bite: c8e45396-1b07-46ee-9aa0-5b4a4460f7d2 -->

Make Suya faster, without leaving Python.

Our `evaluate` asks the same question again and again: "What kind of piece is this?" The answer never changes. So ask it **once**, before the program runs.

1. Write a function `prepare(expr)` that gives back a Python function. That function takes a scope and gives the value. For a `Literal`, it's `lambda scope: value`.
2. For a `Binary`, prepare the left and the right side first. The function you give back only calls those two and does the sum.
3. Do the same for statements. A `Fn` should hold the prepared body.
4. Compare old and new with `fib(27)`, three runs each.

**Done when** the 18 tests pass with the new version, and it's at least twice as fast. Ours went from 4.4 to 1.5 seconds.

<details><summary>Hint</summary>

Start with expressions only, and test after each kind. Python's own closures do the remembering for you: the inner function keeps `left`, `right` and `line`.

</details>

## Before moving on
<!-- bite: 5a4ff206-c900-443f-a95b-627878c0b929 -->

You're ready when you can draw the circle, take off the inside arrows, and say why the collector may free it.

**Next:** [[build-your-own-shit/18-your-own-compiler|Your Own Compiler]]. We've paid for walking the tree. A compiler turns the tree into real machine code, once.

## Related
<!-- bite: 0bd30042-d325-44fa-ad05-c326bd104748 -->

- [[practicals/dynamically-typed-programming-language-in-c/05-finding-what-is-still-used/index|Finding What Is Still Used]]: a collector you write yourself, which starts from the other end.
- [[practicals/dynamically-typed-programming-language-in-cpp/05-the-circle-nobody-frees/index|The Circle Nobody Frees]]: the same circle, where nobody comes looking.
- [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]]: why Python is slow, and what to try.
- [[compilers/11-garbage-collection|Garbage Collection]]: the theory behind both ways.

## About this lesson
<!-- bite: d987bd43-1c79-4349-a12c-32bb897bea2e -->

**Level:** Advanced. Part 5 of 5 on writing a language in Python. **Checked:** all the code ran with Python 3.12 and 3.14 on Linux. The output, memory and limits shown are from CPython 3.14.11, and 3.12 gave the same picture, with other numbers. Times and memory were measured on one laptop on 2026-12-24, so yours will differ. The practice task was solved and run. **Not checked:** other Pythons, such as PyPy, which look after memory in another way.
