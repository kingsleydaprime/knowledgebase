---
id: 6eefbe18-295c-4ff5-8925-0d0b2cafa796
---

# Prolog

**In Prolog, a program is a list of facts and rules, and you run it by asking a question.**

## Before you start
<!-- bite: f4c2a97c-a587-47fb-aa8e-0e55b2a3499b -->

Read [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|Logic Programming]] first. You need facts and rules, unification, today's goal-directed search, and the family program.

After this lesson you will be able to:

1. write facts, rules and queries in Prolog syntax;
2. trace a Prolog query by hand, substitutions and backtracking included;
3. trace the recursion of `append` and predict `member` answers, duplicates included;
4. say honestly where the printed answers in this lesson come from.

## What Prolog is
<!-- bite: a1ca40cb-cef2-4213-81f8-eb86cf9799a2 -->

Prolog is the language built for logic programming. A program is clauses ending in a full stop: a **fact** such as `parent(ann, ben).`, or a **rule** using `:-` ("if") such as `ancestor(X, Y) :- parent(X, Y).` Variables start with a capital letter; constants and predicates are lowercase. A **query** starts with `?-`, and the system searches for a proof, printing `true` with the variable bindings, or `false` when no proof exists. Pressing `;` asks for the next answer by backtracking.

One honesty point before anything is traced: no Prolog engine is installed or required for this lesson. The traces below are written in Prolog's shapes, but every answer was produced by the Python goal-directed simulator from [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]], run on the same clauses. Where the lesson shows code you can run, it is that simulator — Prolog-shaped syntax, Python underneath.

## Think of it like this
<!-- bite: 671c5813-33fe-4a48-a0dc-e8963b41ea36 -->

Think of the family program as a very literal-minded clerk with a card index. Ask “is ann an ancestor of dee?” and the clerk tries each card rule in order, filling in names as cards specify, filing a failed card and returning to the last choice point — exactly your hand traces from [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]], only tireless and fast.

**Where the analogy stops working.** A clerk can be told “just give me the first answer”. Prolog's `;` can too, but only by *stopping* the search — later answers exist logically whether or not anyone prints them. Confusing “the search stopped” with “no more answers” is the classic Prolog misreading.

## Syntax: facts, rules, queries
<!-- bite: d32bef2a-8ab6-423d-9977-7d4975d28efe -->

The family program of [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]], in Prolog:

```prolog
parent(ann, ben).
parent(ann, cy).
parent(ben, dee).
parent(ben, eli).
parent(cy, fay).

ancestor(X, Y) :- parent(X, Y).
ancestor(X, Y) :- parent(X, Z), ancestor(Z, Y).
```

Read `:-` as “if”: the second rule says $Y$ is an ancestor of $X$ if some $Z$ has $X$ as parent and $Y$ as ancestor further down. Lists use brackets and the bar for head and tail: `[1, 2, 3]` is sugar for `[1 | [2 | [3 | []]]]`, and a variable tail like `[X | Xs]` means “$X$ first, the rest called $Xs$”. Queries such as `?- ancestor(ann, dee).` ask Prolog to prove the goal; `?- ancestor(ann, Who).` asks for bindings too.

## Worked example 1: a ground query traced
<!-- bite: 4f3ff839-9f40-4bc6-bbfd-d93283f6775d -->

**What we know:** the program above. **What we want:** the answer to `?- ancestor(ann, dee).`

1. Try the first rule: it reduces the goal to `parent(ann, dee)`. No such fact. Fail, backtrack.
2. Try the second rule: goals `parent(ann, Z)` then `ancestor(Z, dee)`. Matching facts in order binds $Z$ = ben first.
3. New goal `ancestor(ben, dee)`: first rule gives `parent(ben, dee)`, a fact. Goal list empty.

**Answer: `true`** — Prolog prints `true` and stops (with `;` available for more). The Python simulator run in this lesson finds the same proof through ben.

## Seeing example 1
<!-- bite: 6112f21d-72d0-47b5-afc0-bb957cf9636a -->

The Prolog-shaped trace of that query:

![A Prolog trace for the query ancestor(ann, dee): the direct parent rule fails, then the transitive rule binds Z to ben and parent(ben, dee) succeeds, so the query answers true.](../images/lg-prolog-trace.svg)

## Worked example 2: a variable query and `;`
<!-- bite: 023c7092-e7f8-4714-972f-d71d3fce6c99 -->

**What we want:** every answer to `?- ancestor(ann, Who).`, in print order.

Follow the search. Rule 1 answers from the facts first: Who = ben, then Who = cy. Press `;` (backtrack): rule 2 with $Z$ = ben gives dee, then eli; with $Z$ = cy gives fay; then the search is exhausted.

**Answer: ben, cy, dee, eli, fay — in that order.** The clauses define the set; the order of clauses and the depth-first search define the sequence. The simulator of [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]] prints the identical list, because it runs the identical search.

## Seeing example 2
<!-- bite: 8ff63bb5-55c2-4d2c-a22e-30ef11ed6349 -->

The same five answers in found order, as the simulator prints them:

![Five answer boxes in order for ancestor(ann, Who): ben and cy by the direct parent rule, then dee and eli via Ben, then fay via Cy, showing depth-first clause order.](../images/lg-answers-order.svg)

## Worked example 3: `append` by recursion
<!-- bite: 3c7eb979-3d30-43ea-94aa-574c3e420696 -->

Lists are where Prolog earns its keep. The two defining clauses of `append` are:

```prolog
append([], Ys, Ys).
append([X | Xs], Ys, [X | Zs]) :- append(Xs, Ys, Zs).
```

**What we want:** `?- append([1, 2], [3], R).`

1. The recursive clause matches with $X$ = 1, $Xs$ = [2]. $R$ becomes $[1 | R1]$ and the goal becomes `append([2], [3], R1)`.
2. Again: $R1 = [2 | R2]$, goal `append([], [3], R2)`.
3. The base clause matches the empty first list: $R2 = [3]$. Goal list empty.
4. Unwinding the bindings: $R1 = [2, 3]$, then $R = [1, 2, 3]$.

**Answer: R = [1, 2, 3].** The same clauses run backwards, too: `?- append(X, Y, [1, 2]).` enumerates every split — a free bonus of writing relations instead of functions.

## Seeing example 3
<!-- bite: 25135bb9-bc52-4c60-b472-3f54c7c7bed4 -->

The peeling recursion and the unwind:

![A vertical trace of append([1, 2], [3], R): two recursive steps peel off 1 then 2, the base clause sets the tail to [3], and unwinding builds [2, 3] then [1, 2, 3].](../images/lg-prolog-append.svg)

The twin predicate `member` shows backtracking as enumeration:

```prolog
member(X, [X | _]).
member(X, [_ | Xs]) :- member(X, Xs).
```

`?- member(X, [a, b, c, b]).` answers X = a, then b, then c, then **b again**: the search finds the second b on a later branch, and happily reports the duplicate. A test that only checks membership would stop at the first b — enumeration does not.

## Prolog-shaped traces, Python underneath
<!-- bite: 0a8a24c8-962e-4f60-b88f-e9b8cd2a1103 -->

Here is the runnable stand-in: the goal-directed simulator of [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]], unchanged in method. It knows nothing of Prolog syntax; it runs the same clauses and the same depth-first search, which is why its answers can be compared line by line with the traces above. Save it as `sld.py` and run `python3 sld.py`.

```python
CLAUSES = [
    (("ancestor", "X", "Y"), (("parent", "X", "Y"),)),
    (("ancestor", "X", "Y"), (("parent", "X", "Z"), ("ancestor", "Z", "Y"))),
    (("parent", "ann", "ben"), ()),
    (("parent", "ann", "cy"), ()),
    (("parent", "ben", "dee"), ()),
    (("parent", "ben", "eli"), ()),
    (("parent", "cy", "fay"), ()),
]

def is_var(t):
    return isinstance(t, str) and t[:1].isupper()

def walk(t, subst):
    while is_var(t) and t in subst:
        t = subst[t]
    return t

def occurs(v, t, subst):
    t = walk(t, subst)
    if t == v:
        return True
    return isinstance(t, tuple) and any(occurs(v, a, subst) for a in t[1:])

def unify(a, b, subst=None):
    subst = {} if subst is None else dict(subst)
    a, b = walk(a, subst), walk(b, subst)
    if a == b:
        return subst
    if is_var(a):
        return None if occurs(a, b, subst) else {**subst, a: b}
    if is_var(b):
        return None if occurs(b, a, subst) else {**subst, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and a[0] == b[0]:
        for x, y in zip(a[1:], b[1:]):
            subst = unify(x, y, subst)
            if subst is None:
                return None
        return subst
    return None

def render(t, subst=None):
    t = walk(t, subst or {})
    if isinstance(t, tuple):
        return f"{t[0]}({', '.join(render(a, subst) for a in t[1:])})"
    return str(t)

counter = [0]
def rename(clause):
    counter[0] += 1
    sfx = str(counter[0])
    def ren(t):
        if is_var(t):
            return t + "_" + sfx
        if isinstance(t, tuple):
            return (t[0],) + tuple(ren(a) for a in t[1:])
        return t
    head, body = clause
    return ren(head), tuple(ren(g) for g in body)

def solve(goals, subst=None):
    subst = {} if subst is None else subst
    if not goals:
        yield subst
        return
    goal, rest = goals[0], goals[1:]
    for clause in CLAUSES:
        head, body = rename(clause)
        s = unify(goal, head, subst)
        if s is not None:
            yield from solve(list(body) + list(rest), s)

print("ancestor(ann, Who):", [render("Who", s) for s in solve([("ancestor", "ann", "Who")])])
print("ancestor(Who, dee):", [render("Who", s) for s in solve([("ancestor", "Who", "dee")])])
```

## Prolog-shaped traces, Python underneath: what it prints
<!-- bite: 09d13125-2255-4fa4-b580-19245dd61cb4 -->

Run it, and it prints:

```
ancestor(ann, Who): ['ben', 'cy', 'dee', 'eli', 'fay']
ancestor(Who, dee): ['ben', 'ann']
```

Read these as the answers a Prolog session would print for the same clauses and queries (`?- ancestor(ann, Who).` with `;` between answers). The honesty line stands: the *syntax* in the traces is Prolog's, the *execution* that produced every list here was this Python simulator — no Prolog engine was installed, needed, or consulted.

## Terms used in this lesson
<!-- bite: f7a5dac5-be26-48a4-966f-50730d233e16 -->

1. **Fact**: This is a clause with no body, ending the search in one step: `parent(ann, ben).`
2. **Rule**: This is a clause with `:-`, read “head if body”: `ancestor(X, Y) :- parent(X, Y).`
3. **Query**: This is a goal started with `?-`, asking for a proof and any variable bindings it forces.
4. **Backtracking**: This is returning to the last choice point to try the next clause or fact after a failure or a `;`.
5. **List pattern**: This is `[X | Xs]`, matching a non-empty list: head $X$, tail $Xs$.
6. **Relational use**: This is running a predicate with arguments missing, enumerating every way to fill them, as `append` can split a list.

## Common pitfalls and traps
<!-- bite: 4f00df80-7cf5-4be5-b6a5-8de7b537e1a3 -->

- **Expecting sorted answers.** Depth-first clause order prints ben and cy before grandchildren; nothing sorts them.
- **Confusing “stopped” with “false”.** Pressing enter after `true` ends the search by choice; `false` means the search exhausted every branch.
- **Forgetting the full stop.** `parent(ann ben).` is not a near-miss, it is a syntax error — punctuation is syntax here.
- **Claiming these answers came from Prolog.** They came from the Python simulator in this lesson running the same search; Prolog would agree, but it was not run.
- **Assuming a cut or negation is part of the core meaning.** This lesson used neither: `!` (cut) prunes choice points procedurally and “not provable” is not logical negation. Both are Prolog extensions beyond the goal-directed core taught here, deliberately left unworked.

## Check your understanding
<!-- bite: 044900e9-ed78-4187-9d1e-d074ccb7be69 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cea95aa9" -->
   `ancestor(X, Y) :- parent(X, Y).` is a:

   - [ ] fact
   - [x] rule
   - [ ] query
   - [ ] substitution

   <details><summary>Answer</summary>

   A rule: it has a body after `:-`. Facts have no body; queries start with `?-`.

   </details>

2. <!-- q: exact id="1d2c97f6" answer="true" accept="yes" -->
   In a Prolog session, `?- ancestor(ann, dee).` gets which one-word reply after the successful search?

   <details><summary>Answer</summary>

   True. The direct rule fails, the transitive rule through ben succeeds, and Prolog reports `true`.

   </details>

3. <!-- q: gap id="5d5a81bd" answers="next answer|another answer" -->
   After a successful query, pressing `;` asks Prolog for the ___ by backtracking.

   <details><summary>Answer</summary>

   The next answer (another answer). Backtracking resumes the search at the last choice point.

   </details>

4. <!-- q: mcq id="fc283a3f" -->
   The answer lists printed in this lesson were produced by:

   - [ ] a Prolog engine installed on the machine
   - [x] the Python goal-directed simulator shown in the lesson
   - [ ] hand calculation only
   - [ ] the family facts alone, with no search

   <details><summary>Answer</summary>

   The Python simulator in this lesson. No Prolog engine is installed or required; the traces are Prolog-shaped, the execution is the simulator's.

   </details>

5. <!-- q: open id="ffb200de" -->
   Reordering the clauses of a program cannot change the set of answers, yet it can change what you see first. Why?

   <details><summary>Answer</summary>

   The set is fixed by the logic; depth-first search reports answers in clause order and may even loop for one ordering. Declarative meaning ignores order, the search does not.

   </details>

## Check your understanding: worked problems
<!-- bite: a63aed28-84bb-436d-941d-9396b64b7992 -->

The family program is in force, and `append`/`member` are as defined. Work each one before opening the answer.

1. <!-- q: exact id="4bac471b" answer="dee" -->
   `?- ancestor(ben, Who).` — what is the first answer?

   <details><summary>Answer</summary>

   Dee, by the direct parent rule. The full sequence is dee, then eli.

   </details>

2. <!-- q: exact id="ade6ca62" answer="[1,2,3]" accept="1,2,3" -->
   `?- append([1, 2], [3], R).` — what is R?

   <details><summary>Answer</summary>

   [1, 2, 3], built by two recursive peelings and the base clause, unwound in that order.

   </details>

3. <!-- q: exact id="6307ffe0" answer="b" -->
   `?- member(X, [a, b, c, b]).` with `;` pressed twice more after the first two answers — the fourth answer printed is which value?

   <details><summary>Answer</summary>

   B again. Enumeration gives a, b, c, b: the duplicate is found on its own branch and reported like any other answer.

   </details>

4. <!-- q: mcq id="74e12ed0" -->
   `?- ancestor(dee, ann).` prints:

   - [x] false
   - [ ] true
   - [ ] Who = ann
   - [ ] an error

   <details><summary>Answer</summary>

   False. Dee is a parent (and ancestor) of nobody in the facts, so every branch fails and the search exhausts.

   </details>

5. <!-- q: sketch id="3e7a96a7" -->
   Draw the trace of `?- append([1], [2], R).`: each goal, the clause used, and the binding that results.

   <details><summary>Answer</summary>

   ![Answer trace for append([1], [2], R): R becomes [1 | R1], the base clause sets R1 to [2], so R is [1, 2].](../images/lg-append-sketch.svg)

   **What to check in your drawing**

   - First step binding R = [1 | R1] and the new goal `append([], [2], R1)`.
   - Base clause step setting R1 = [2].
   - Final answer R = [1, 2] at the bottom.

   </details>

## Practice — independent task
<!-- bite: 0cb02da4-d63b-43fb-89ea-39f32316f2e4 -->

On paper, then against the simulator:

1. Write `descendant` rules (the mirror of `ancestor`) and trace `?- descendant(dee, Who).` by hand.
2. Trace `?- append([a], [b, c], R).` and `?- member(X, [x, y, x]).` (all answers, in order).
3. Change the last lines of `sld.py` to ask your descending query and compare its output with your trace.

**Done when** your hand traces name the clause used at every step, the simulator's answers match them exactly (duplicates included), and you can say which Prolog query each printed line stands for.

## Tradeoffs, limits and extensions
<!-- bite: 22248007-2613-47d6-b757-cb5ecc20c806 -->

Prolog's power is the backtracking search itself — and its limit. Order matters more than logic suggests: a left-recursive rule loops before any fact can close the goal, and deep searches repeat subgoals exponentially often. Two famous extensions sit outside this lesson's core on purpose: the **cut** (`!`), which prunes choice points for procedural effect and can silently discard answers, and **negation as failure**, which succeeds when a goal *cannot be proved* — useful, but not logical negation, and unsafe to read as $\neg$. Arithmetic, equality beyond unification, and attributed variables likewise belong to real Prolog systems, not to the goal-directed core above. The simulator here is the honest subset: clauses, unification, depth-first search, answers.

## Before moving on
<!-- bite: 74b6cf94-e20f-4457-a162-98afc7d46816 -->

You're done when you can read and write Prolog facts, rules and queries, trace ground and variable queries with backtracking, trace `append` recursion, and state plainly what executed the answers in this lesson.

Recap: Prolog programs are Horn clauses ending in full stops; queries search depth-first in clause order, `;` backtracks for more answers, and list patterns `[X | Xs]` drive recursions like `append` and `member`. The traces here are Prolog-shaped; the runs were the Python simulator's.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/06-ai-applications-of-logic-programming|AI Applications of Logic Programming]] spends this machinery: parsing language with grammars, and databases queried by rules.

## Related
<!-- bite: 7b1f1f49-939c-4b3a-bb7c-39f2a62c12ee -->

- [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|Logic Programming]]: the previous lesson, the search underneath Prolog.
- [[artificial-intelligence/02-uninformed-search/04-depth-first-search|Depth-First Search]]: the traversal Prolog inherits.

## About this lesson
<!-- bite: 6eb95f00-93dc-463a-b388-2e4d5affd11c -->

**Level:** introductory to intermediate. Lesson 5 of section 06 (logic and knowledge). It covers Prolog facts, rules and queries, hand traces of the family program, variable queries and backtracking answer order, `append` and `member` recursion, and an honest runnable stand-in: no Prolog engine is installed or required, and the Python goal-directed simulator from [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|lesson 04]] produces every printed answer.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every trace answer, answer list and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the simulator was extracted from this lesson and run, and its printed output matches the text.
