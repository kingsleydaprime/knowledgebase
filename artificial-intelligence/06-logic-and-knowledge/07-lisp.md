---
id: 59ee2f9e-ffc6-4dd3-821f-5dc404616039
---

# Lisp

**Lisp programs work by taking lists apart and putting them back together.**

## Before you start
<!-- bite: 55bc3f6b-02ce-42d9-a82c-655be557d37e -->

Read [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]] first. No Lisp background is assumed beyond this lesson itself.

After this lesson you will be able to:

1. read lists, quoted forms and nested calls;
2. build and take apart lists with `cons`, `car` and `cdr`;
3. trace a recursive list function call by call, base case included;
4. use `lambda`, `progn` and `defun`, and run the evaluator in this lesson.

## What Lisp is
<!-- bite: 97c3e20e-cf18-41b9-9631-1603848a957d -->

Lisp is the list-processing language of classical AI: programs and data have the same shape, a tree of lists and atoms, and programs mostly walk those trees. An expression is a list whose first element names what to do: `(car '(a b c))` means “take the first part of the list a, b, c”. A leading quote `'` stops evaluation and returns the form itself as data, which is how literal lists are written. There is no separate syntax for data and code — code *is* data, which is why list manipulation and program manipulation look identical.

Honesty, as in the Prolog lessons: no Lisp interpreter is installed or required here. The runnable stand-in is the small Python tree-walking evaluator at the end of this lesson, which evaluates exactly the subset taught below. Every printed result in this lesson was produced by that evaluator (the same code, in the diagram script), not by a Lisp system.

## Think of it like this
<!-- bite: 3929ec45-1a70-41a0-b3af-51029f172614 -->

Think of a strip of paper cells taped in a row, each cell holding one item and pointing at the next. `car` reads the item in a cell, `cdr` follows the pointer to the rest of the strip, and `cons` tapes a new cell onto the front. Almost every Lisp program is: look at the first cell, do something, then process the rest of the strip.

**Where the analogy stops working.** Real Lisp lists are not arrays: there is no “cell number 5” to jump to, only repeated `cdr` steps from the front. And programs are themselves such strips — a metaphor that is literally true here, which is both Lisp's power and its strangeness.

## Lists, quote, cons, car and cdr
<!-- bite: 4c0eb507-1fd5-45ad-a29b-5bb31199c59f -->

The building operations, on proper lists (ending in the empty list `()`):

1. `'(1 2 3)` — quoting: the list itself, unevaluated.
2. `(cons 0 '(1 2 3))` — prepend: a new list `(0 1 2 3)`. `cons` adds one element to the front; it never appends at the end, and never merges lists (that is `my-append` later).
3. `(car '(a b c))` — first element: `a`.
4. `(cdr '(a b c))` — rest of the list: `(b c)`.
5. `(list 1 2 3)` — build by listing the elements: `(1 2 3)`.

`(null xs)` tests for the empty list and `t` is the true value (false is `()`), matching the `if` in the recursion below. Taking `car` or `cdr` of `()` is an error in real Lisp too — the base case exists precisely so programs never ask.

## Worked example 1: building and taking apart
<!-- bite: ebc49988-c558-443a-96f5-ca261e8d07e3 -->

**What we know:** the expression `(cons 1 (cons 2 (cons 3 ())))` and the list `'(a b c)`. **What we want:** the built list, plus `(car (cdr '(a b c)))`.

Build from the inside out. Innermost: `(cons 3 ())` is the one-element list `(3)`. Then `(cons 2 '(3))` is `(2 3)`, then `(cons 1 '(2 3))` is **`(1 2 3)`** — three cells, each holding a first part and pointing at the rest.

For the second: `(cdr '(a b c))` drops the first cell, giving `(b c)`; `car` of that is **b**.

## Seeing example 1
<!-- bite: 5b5a670e-81fa-46aa-9d17-fc5f2589127d -->

The three cells of the built list, with the last rest pointing at empty:

![Cons cells for (1 2 3) built by nested cons calls: three cells holding 1, 2 and 3 in a chain, the last rest pointing at the empty list, with car of each cell labelled.](../images/lg-lisp-cons.svg)

## Recursion over lists
<!-- bite: 344eee4d-87c0-45f8-8229-daf1a23f837e -->

List programs recurse on the `cdr`: handle the `car`, then solve the same problem on the rest. Every such function has two parts:

1. a **base case** on the empty list, which returns without recursing;
2. a **recursive step** that combines `car` with the result on `cdr`.

Here is the pattern as `my-length`, using `if`, `null` and `+`:

```lisp
(defun my-length (xs)
  (if (null xs)
      0
      (+ 1 (my-length (cdr xs)))))
```

`defun` names a function. Each recursive call strips one cell, so the calls must end — the list is finite and shorter every time.

## Worked example 2: tracing `my-length`
<!-- bite: 05f523ad-0a73-48db-ad0f-6ca8ceee5324 -->

**What we want:** `(my-length '(a b c))`.

1. `(my-length '(a b c))`: not null, so $1 +$ `(my-length '(b c))`.
2. `(my-length '(b c))`: $1 +$ `(my-length '(c))`.
3. `(my-length '(c))`: $1 +$ `(my-length '())`.
4. `(my-length '())`: null, so the base case returns 0.
5. Unwinding: $1+0=1$, then $1+1=2$, then $1+2=3$.

**Answer: 3.** The evaluator in this lesson produces the same value, call for call.

## Seeing example 2
<!-- bite: cc2b8a5c-063c-4199-9952-12297817e069 -->

The descent to the base case and the unwind:

![A vertical trace of my-length on (a b c): three recursive calls strip one element each until the empty list returns 0, then the additions unwind 1, 2 and 3.](../images/lg-lisp-length.svg)

## Lambda, progn and named functions
<!-- bite: f3fb3458-6f9f-41e6-b8bf-3189ca06d8af -->

A **lambda** creates an anonymous function: `(lambda (x) (+ x 1))` is a function waiting for an argument, and `((lambda (x) (+ x 1)) 41)` applies it at once, binding `x` to 41 in a fresh environment and evaluating the body. A **progn** evaluates its forms in order and returns the last one's value — how a named function gets defined and then used in one breath:

```lisp
(progn
  (defun inc (n) (+ n 1))
  (inc (inc 40)))
```

## Worked example 3: applying a lambda
<!-- bite: d026166b-d975-4810-be38-51fdaceded15 -->

**What we want:** `((lambda (x) (+ x 1)) 41)`, and the value of the `progn` above.

For the lambda call: bind `x` to 41, evaluate the body `(+ x 1)`: $41 + 1 = 42$. For the `progn`: define `inc`, then compute `(inc (inc 40))` — the inner call gives 41, the outer gives **42** again.

## Seeing example 3
<!-- bite: f496cc5e-e816-4eea-a0f6-a06cc5baf068 -->

The lambda application, binding then body:

![Applying the lambda (x) (+ x 1) to 41 binds x to 41 and evaluates the body to 42, beside a note that the progn defining inc and calling it twice also gives 42.](../images/lg-lisp-lambda.svg)

## A Lisp evaluator in Python
<!-- bite: eca3ac5e-4104-4634-8769-376ec2c73520 -->

The runnable stand-in: a tree-walking evaluator for exactly the subset taught above — `quote`, `cons`, `car`, `cdr`, `list`, `null`, `eq`, `+`, `if`, `progn`, `lambda`, `defun`, and calls. No Lisp interpreter is required or installed; this file *is* the interpreter for the lesson's subset. Save it as `lisp.py` and run `python3 lisp.py`.

```python
import re

def tokenize(src):
    return re.findall(r"\(|\)|'|[^\s()']+", src)

def parse(tokens):
    pos = [0]
    def one():
        tok = tokens[pos[0]]; pos[0] += 1
        if tok == '(':
            out = []
            while tokens[pos[0]] != ')':
                out.append(one())
            pos[0] += 1
            return out
        if tok == "'":
            return ['quote', one()]
        return int(tok) if re.fullmatch(r'-?\d+', tok) else tok
    return one()

def ev(expr, env):
    if isinstance(expr, int):
        return expr
    if isinstance(expr, str):
        return True if expr == 't' else env[expr]
    if not expr:
        return []
    head = expr[0]
    if head == 'quote':
        return expr[1]
    if head == 'if':
        cond = ev(expr[1], env)
        truthy = cond is not False and cond != []
        return ev(expr[2], env) if truthy else (ev(expr[3], env) if len(expr) > 3 else [])
    if head == 'progn':
        val = []
        for e in expr[1:]:
            val = ev(e, env)
        return val
    if head == 'lambda':
        return ['closure', expr[1], expr[2], dict(env)]
    if head == 'defun':
        env[expr[1]] = ['closure', expr[2], expr[3], env]
        return expr[1]
    if head == 'cons':
        return [ev(expr[1], env)] + list(ev(expr[2], env))
    if head == 'car':
        return ev(expr[1], env)[0]
    if head == 'cdr':
        return ev(expr[1], env)[1:]
    if head == 'list':
        return [ev(e, env) for e in expr[1:]]
    if head == 'null':
        return ev(expr[1], env) == []
    if head == 'eq':
        return ev(expr[1], env) == ev(expr[2], env)
    if head == '+':
        return sum(ev(e, env) for e in expr[1:])
    fn = ev(head, env) if isinstance(head, list) else env[head]
    params, body, captured = fn[1], fn[2], fn[3]
    call_env = dict(captured)
    for p, a in zip(params, expr[1:]):
        call_env[p] = ev(a, env)
    return ev(body, call_env)

def render(v):
    if v is True:
        return 't'
    if v is False or v == []:
        return '()'
    if isinstance(v, list):
        return '(' + ' '.join(render(x) for x in v) + ')'
    return str(v)

def run(src, env):
    return ev(parse(tokenize(src)), env)

env = {}
run("(defun my-length (xs) (if (null xs) 0 (+ 1 (my-length (cdr xs)))))", env)
run("(defun my-append (a b) (if (null a) b (cons (car a) (my-append (cdr a) b))))", env)
def show(src):
    print(src, "=>", render(run(src, env)))
show("(cons 0 '(1 2 3))")
show("(car (cdr '(a b c)))")
show("(my-length '(a b c))")
show("(my-append '(1 2) '(3))")
show("((lambda (x) (+ x 1)) 41)")
```

## A Lisp evaluator in Python: what it prints
<!-- bite: f9e8a939-a2ad-488a-80ab-eed8c39397f4 -->

Run it, and it prints:

```
(cons 0 '(1 2 3)) => (0 1 2 3)
(car (cdr '(a b c))) => b
(my-length '(a b c)) => 3
(my-append '(1 2) '(3)) => (1 2 3)
((lambda (x) (+ x 1)) 41) => 42
```

`my-append` was not traced by hand above, but it is the same `car`/`cdr` recursion one level up: take the first cell of the first list, append the rests, and the empty-list base case returns the second list whole. The honesty line stands as before: the *language* in the traces is Lisp's, the *execution* was this Python evaluator — no Lisp interpreter was installed or consulted.

## Terms used in this lesson
<!-- bite: f93b944c-8dab-4e65-9bf4-cf8e0032a5f3 -->

1. **Atom**: This is a non-list piece of data: a number, a symbol such as `ana`, or the empty list `()`.
2. **List**: This is a sequence of atoms and lists in parentheses, built cell by cell with `cons`.
3. **Quote**: This is the leading `'`, stopping evaluation so a form is read as data: `'(1 2 3)` is the list itself.
4. **cons / car / cdr**: These build a list on the front, take its first element, and take its rest, respectively.
5. **Lambda**: This is an anonymous function `(lambda (params) body)`, applied by `(f args)` or named with `defun`.
6. **progn**: This is a sequence of forms evaluated in order, returning the last value.
7. **Base case**: This is the empty-list branch that ends a recursion without calling again.

## Common pitfalls and traps
<!-- bite: 45a3a22b-8889-4980-b21b-73bc1b919a12 -->

- **Expecting `cons` to append.** It prepends one element; joining two lists is `my-append`'s recursion, not `cons`.
- **Forgetting the quote.** `(1 2 3)` as code tries to call `1` as a function. Data needs `'(1 2 3)`.
- **Dropping the base case.** Without the `null` branch, recursion never stops at `()` — and `car` of `()` is an error, not a value.
- **Reading `cdr` as “second element”.** It is the whole rest list, `(b c)`, not `b`.
- **Claiming a real Lisp ran these results.** They came from the Python evaluator in this lesson, on exactly the subset taught.

## Check your understanding
<!-- bite: e3721f93-c350-45ba-a16f-2d34f2e1540a -->

Try each one before you open the answer.

1. <!-- q: mcq id="66c311c5" -->
   `'(1 2 3)` means:

   - [ ] call the function 1 with arguments 2 and 3
   - [x] the list 1, 2, 3 itself, unevaluated
   - [ ] the number 123
   - [ ] three separate lists

   <details><summary>Answer</summary>

   The quoted list itself. Without the quote, `(1 2 3)` would be read as a call.

   </details>

2. <!-- q: exact id="0ae8a7af" answer="b" -->
   What is `(car (cdr '(a b c)))`?

   <details><summary>Answer</summary>

   B. The `cdr` is `(b c)`, whose `car` is b.

   </details>

3. <!-- q: gap id="b4b3e55a" answers="front|head|beginning" -->
   `cons` adds its first argument to the ___ of a list.

   <details><summary>Answer</summary>

   The front (head). Building at the end takes the recursive `my-append`, not one `cons`.

   </details>

4. <!-- q: mcq id="d3c8f27e" -->
   `(lambda (x) (+ x 1))` on its own is:

   - [ ] the number 1 added to x
   - [x] a function waiting for an argument
   - [ ] a list containing x
   - [ ] a variable named lambda

   <details><summary>Answer</summary>

   A function: it binds its parameters only when applied, as in `((lambda (x) (+ x 1)) 41)`.

   </details>

5. <!-- q: open id="5548cdf8" -->
   Why does every recursive list function in this lesson test `(null xs)` first?

   <details><summary>Answer</summary>

   The empty list is the base case: recursion strips one cell per step, and only the null test stops it there instead of recursing past the end (where `car`/`cdr` would error).

   </details>

## Check your understanding: worked problems
<!-- bite: db6f8865-0d1d-4b6e-9c68-b59310e92e55 -->

The evaluator subset of this lesson is in force. Compute each before opening the answer.

1. <!-- q: exact id="5d3b95f4" answer="4" -->
   `(my-length '(a b c d))` — what does it return?

   <details><summary>Answer</summary>

   4, by four recursive steps down to the empty list and back up.

   </details>

2. <!-- q: exact id="553ff24d" answer="(1 2 3 4)" accept="1 2 3 4" -->
   `(my-append '(1 2) '(3 4))` — what does it return?

   <details><summary>Answer</summary>

   (1 2 3 4): cons 1 onto the append of (2) and (3 4), cons 2 onto the append of () and (3 4), which is the second list whole.

   </details>

3. <!-- q: exact id="ab7d2fdc" answer="42" -->
   `((lambda (n) (+ n n)) 21)` — what does it return?

   <details><summary>Answer</summary>

   42: bind n to 21, then compute 21 + 21.

   </details>

4. <!-- q: mcq id="2c4d413b" -->
   `(progn (defun inc (n) (+ n 1)) (inc (inc 40)))` returns:

   - [ ] a list of both results
   - [x] 42, the last form's value
   - [ ] the symbol inc
   - [ ] () because progn is empty

   <details><summary>Answer</summary>

   42. `progn` evaluates in order and returns the last value: define `inc`, then 40 → 41 → 42.

   </details>

5. <!-- q: sketch id="b54733d4" -->
   Draw the cons cells for `(cons 'a (cons 'b ()))`: cell boxes, first parts, rest pointers, and where the chain ends.

   <details><summary>Answer</summary>

   ![Answer cons cells for (cons a (cons b ())): two cells holding a and b, the second rest pointing at the empty list.](../images/lg-lisp-sketch.svg)

   **What to check in your drawing**

   - Two data cells, first parts a then b, in that left-to-right order.
   - A rest pointer from the a-cell to the b-cell.
   - The b-cell's rest pointing at `()` — the chain ends there.
   - No third data cell: `( )` is the terminator, not an element.

   </details>

## Practice — independent task
<!-- bite: 10c23138-cd0c-4000-bb91-e37999c6c44d -->

Work on paper, then in the evaluator from this lesson:

1. Write `my-member` in the lesson's subset (test `eq` on the `car`, else recurse on the `cdr`, base case `()`) and trace `(my-member 'b '(a b c))` by hand.
2. Add your `defun` to the evaluator's demo lines and run both `(my-member 'b '(a b c))` and `(my-member 'z '(a b))`.
3. Predict `(my-length (my-append '(x y) '(z)))` before running it.

**Done when** your hand trace and the evaluator agree on both member results (`t` and `()`), and the length prediction matches the run.

## Tradeoffs, limits and extensions
<!-- bite: 8a0681ad-0a8c-4397-941e-fb28490c4dcb -->

The evaluator in this lesson is a teaching subset, and the gaps are the lesson: no improper pairs (`(cons 1 2)` builds a dotted pair in real Lisp — cell diagrams like this lesson's are how that looks), no mutation, no macros, and no dialect guarantee — Common Lisp and Scheme differ in names and details this lesson deliberately avoids. Recursion here is unbounded by explicit loops: deep lists mean deep call chains. Above all, the honesty point of the section stands: these results were computed by the Python evaluator shown, on the subset taught; a real Lisp system agrees on this subset but was not used.

## Before moving on
<!-- bite: 9a89c28c-0ac6-4888-a019-12d21d80b858 -->

You're done when you can read quoted lists and nested calls, build and strip lists with `cons`/`car`/`cdr`, trace a recursive list function to its base case and back, and run the evaluator from this lesson on a form of your own.

Recap: Lisp data is lists and atoms; `quote` makes data literal, `cons` prepends, `car` and `cdr` take a list apart, and recursion on `cdr` with a `null` base case processes whole lists. `lambda` makes functions, `defun` names them, `progn` sequences them. Every result here came from the Python evaluator in the lesson, stated plainly.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/08-implementing-expert-systems|Implementing Expert Systems]] builds a working expert system on the forward chainer of [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|lesson 03]]: knowledge elicited into rules, an inference engine, and explanations for its conclusions.

## Related
<!-- bite: c249a10b-d878-4d47-afc6-98e0f79763da -->

- [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]]: the previous lesson, logic programs at work.
- [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]]: the other classical language, clauses instead of lists.

## About this lesson
<!-- bite: f2316758-d067-4170-b73e-3c3ce3aa1290 -->

**Level:** introductory. Lesson 7 of section 06 (logic and knowledge). It covers Lisp lists, quote, `cons`/`car`/`cdr`, recursion with a `null` base case, `lambda`, `progn` and `defun`, and a runnable tree-walking evaluator for exactly that subset (no Lisp interpreter is installed or required; the Python evaluator in the lesson is the runnable).

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every list value, trace step, count and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the evaluator was extracted from this lesson and run, and its printed output matches the text.
