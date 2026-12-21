---
id: fa752414-87d2-456a-8577-33e87e1d72b7
---

# Recursion and the Call Stack

**Recursion is a function calling itself.**

## What recursion is
<!-- bite: c6382e61-431b-4eef-b01e-975af68e02b8 -->

How can a function call itself without running forever?

**Recursion is a function calling itself.** It sounds circular and useless. It's one of the most powerful ideas in programming, and it's the natural way to handle anything with a nested or self-similar shape.

```python
def countdown(n):
    if n <= 0:              # base case — stop
        print("Liftoff!")
        return
    print(n)
    countdown(n - 1)        # recursive case — call itself, smaller
```

`countdown(3)` prints 3, 2, 1, Liftoff.

## The two parts, and both are mandatory
<!-- bite: 24cb98e3-8fbc-4701-9042-34ce03e7bb2d -->

**The base case** — the condition where it stops calling itself and just returns.
**The recursive case** — where it calls itself with an input that has moved _closer to the base case_.

**Omit the base case and it never stops.** But unlike an infinite loop, which merely hangs, this one crashes — and understanding why requires the call stack.

## The call stack
<!-- bite: 16813998-fb60-4a5e-a663-e8507553686b -->

When any function is called, the machine has to remember where to come back to. It does this on **the stack**: a region of memory where each active call gets a **stack frame** holding its arguments, its local variables, and the return address.

Call a function → a frame is **pushed**. It returns → the frame is **popped**. **Last in, first out**, always.

```text
main()
  └─ processOrder()
       └─ calculateTax()      ← currently running, on top

stack:  [ main | processOrder | calculateTax ]
                                    ↑ pops first
```

This is not an abstraction invented for teaching — it's how the CPU actually works, with a register pointing at the top of the stack. → [[computer-architecture/04-assembly|assembly]] and [[os/02-processes-and-threads|processes and threads]].

Now recursion is unmysterious. `countdown(3)` produces:

```text
countdown(3)  → prints 3, calls
  countdown(2)  → prints 2, calls
    countdown(1)  → prints 1, calls
      countdown(0)  → base case, prints Liftoff, returns
    returns
  returns
returns
```

Four frames at the deepest point, then they unwind.

**And the missing base case becomes obvious: frames are pushed and never popped until the stack runs out of memory.** That's a **stack overflow** — an actual, physical limit, typically a few thousand frames deep. The error is telling you precisely what happened.

## Working through one that returns a value
<!-- bite: 207b4d00-bde7-4097-9f32-9aba8bbaa75f -->

```python
def factorial(n):
    if n <= 1:
        return 1              # base case
    return n * factorial(n - 1)
```

`factorial(4)`:

```text
factorial(4) → 4 * factorial(3)      ← waits
factorial(3) → 3 * factorial(2)      ← waits
factorial(2) → 2 * factorial(1)      ← waits
factorial(1) → 1                     ← base case, returns
```

then unwinding: `2 * 1 = 2` → `3 * 2 = 6` → `4 * 6 = 24`.

**The thing to notice: each call is suspended mid-expression, waiting for the one below it.** That's the frame doing its job — holding `n` and the fact that a multiplication is still pending.

**Trace one on paper.** This is genuinely the moment recursion stops being confusing, and it doesn't happen from reading.

## When recursion is the right tool
<!-- bite: 2cd6367d-31da-43fe-a63c-ad13bc83a74a -->

Not for counting down — a loop is clearer. Recursion earns its place when **the problem contains smaller versions of itself.**

**Trees and hierarchies.** A folder contains files and folders; each of those contains files and folders. Iterating that is fiddly; recursing it is four lines. The same applies to a DOM tree, a JSON document, an org chart, a comment thread.

```python
def total_size(folder):
    total = 0
    for item in folder:
        if is_file(item):
            total += size(item)
        else:
            total += total_size(item)      # a folder is just a smaller problem
    return total
```

**Divide and conquer.** Split in half, solve each half, combine. [[dsa/03-algorithms/05-sorting/index|Binary search, merge sort, quicksort]] are all this shape — and the reason binary search is O(log n) is that each call discards half the remaining data.

**Anything defined recursively.** Parsing nested expressions, walking a graph, generating permutations.

**The rule of thumb:** if you're reaching for a stack, or nesting loops to an unknown depth, recursion is probably the honest shape. If a `for` loop expresses it clearly, use the loop.

## The costs
<!-- bite: e4ca8daa-1295-4b74-a0ad-5b09bd77ca4d -->

**Every call has overhead** — pushing a frame, jumping, returning. A recursive solution is usually slower than the equivalent loop.

**Depth is bounded.** Python defaults to about 1,000 frames. Recursing over a million-item list will crash where a loop wouldn't.

**Naive recursion can be catastrophically wasteful.** The famous case:

```python
def fib(n):
    if n <= 1: return n
    return fib(n - 1) + fib(n - 2)
```

`fib(5)` computes `fib(3)` twice, `fib(2)` three times. The work grows **exponentially** — `fib(50)` is billions of calls and will not finish. The fix is **memoisation**: cache each result the first time, and the same function runs in linear time. That single change is the entry point to [[dsa/index|dynamic programming]].

**Some languages optimise a special case.** If the recursive call is the _last_ thing a function does (**tail recursion**), the current frame isn't needed any more and can be reused, making it as cheap as a loop. Scheme, Haskell and Scala guarantee this; **Python and Java deliberately don't**, so don't rely on it unless you know your language does it.

## The other things the stack explains
<!-- bite: ecc67704-2e01-4905-8c6f-011c78238c2e -->

Understanding the stack pays off well beyond recursion:

**Stack traces.** The list of frames printed when something crashes, innermost first. It's a literal snapshot of the stack at the moment of failure — read from the top for _where_, and downward for _how you got there_. Learning to read these properly is one of the highest-return debugging skills → [[programming-fundamentals/10-errors-and-debugging|note 10]].

**Stack vs heap.** Local variables and frames live on the **stack** — fast, automatically freed on return, limited in size. Larger and longer-lived data lives on the **heap** — flexible, and either garbage-collected or freed by you. This is why returning a pointer to a local variable is a classic C bug: the frame is gone → [[languages/04-c/index|C]] and [[os/05-memory-allocation|memory allocation]].

**Each thread gets its own stack**, which is part of why threads are cheaper than processes and why deep recursion in many threads exhausts memory quickly → [[os/02-processes-and-threads|threads]].

## Check your understanding
<!-- bite: d3980abb-3855-4182-9751-9fe2b66a047d -->

Try each one before you open the answer.

1. <!-- q: gap id="b8540a23" answers="base;recursive" -->
   Every recursive function needs two parts: the ___ case, where it stops and returns, and the ___ case, where it calls itself with a smaller input.

   <details><summary>Answer</summary>

   Base, then recursive. Without a base case the calls never stop.

   </details>

2. <!-- q: exact id="672720be" answer="120" -->
   What does `factorial(5)` return?

   ```python
   def factorial(n):
       if n <= 1:
           return 1
       return n * factorial(n - 1)
   ```

   <details><summary>Answer</summary>

   120. Unwinding: `factorial(1)` is 1, then 2 × 1 = 2, 3 × 2 = 6, 4 × 6 = 24, 5 × 24 = 120.

   </details>

3. <!-- q: exact id="8c43dd72" answer="10" -->
   What does `total(4)` return?

   ```python
   def total(n):
       if n == 0:
           return 0
       return n + total(n - 1)
   ```

   <details><summary>Answer</summary>

   10. It adds 4 + 3 + 2 + 1 + 0. Each call waits for the one below it, then adds its own `n` on the way back up.

   </details>

4. <!-- q: exact id="ca5b2ebe" answer="4" -->
   `countdown(3)` calls `countdown(2)`, which calls `countdown(1)`, which calls `countdown(0)`, the base case. How many stack frames for `countdown` are on the stack at the deepest point?

   <details><summary>Answer</summary>

   4: one each for 3, 2, 1 and 0. Each call stays on the stack until the call it made returns.

   </details>

5. <!-- q: mcq id="bf34fa69" -->
   A recursive function has no base case. What happens when you run it?

   - [ ] It hangs forever, like an infinite loop
   - [x] It crashes with a stack overflow
   - [ ] It returns `None`
   - [ ] The compiler always refuses it

   <details><summary>Answer</summary>

   A stack overflow. Each call pushes a new frame and none are ever popped, so the stack runs out of memory, usually after a few thousand frames (about 1,000 in Python).

   </details>

6. <!-- q: open id="7a7fe171" -->
   The naive `fib(n)` that returns `fib(n - 1) + fib(n - 2)` will not finish for `fib(50)`. Explain why, and name the fix.

   <details><summary>Answer</summary>

   It works out the same values again and again: `fib(5)` computes `fib(3)` twice and `fib(2)` three times, and the number of calls grows exponentially with `n`. The fix is memoisation: store each result the first time and look it up after that, which makes it run in linear time.

   </details>

## Related
<!-- bite: 731dd346-4843-49e5-9d90-f49fb0b1ea9d -->

- [[programming-fundamentals/08-functions|functions]] — the prerequisite
- [[01-growth-and-asymptotic-notation|algorithms]] — where recursion becomes the default tool
- [[os/05-memory-allocation|memory allocation]] — stack and heap properly
- [[computer-architecture/04-assembly|assembly]] — the stack as the hardware sees it
- [[mathematics/02-discrete-math/05-induction-and-recursion|induction and recursion]] — the maths of why base cases work

_Source: [reference] — from the freeCodeCamp Introduction to Programming course, extended with the frame-level model, tail calls and the memoisation case._

## About this lesson
<!-- bite: 42447240-b946-4749-b1c7-1c397aa04bf5 -->

**Level:** Beginner → Intermediate. **Covers:** A function that calls itself, why it doesn't run forever, and the piece of machinery that makes it work — which also explains a lot of error messages.
