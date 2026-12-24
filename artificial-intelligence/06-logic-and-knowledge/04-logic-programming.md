---
id: 58200c2c-f5e3-475a-aa24-8055fd9c7bed
---

# Logic Programming

**In logic programming, you write down facts and rules, and the computer works out the answers.**

## Before you start
<!-- bite: 0493cc0a-6a65-4a12-a610-3e5dcb941b40 -->

Read [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]] first. You need backward chaining, Horn rules and goal trees — this lesson runs exactly that machinery.

After this lesson you will be able to:

1. write a program as facts and Horn rules, and a query as a goal;
2. unify two atoms, including nested terms, and spot unification failures;
3. trace a goal-directed derivation step by step, with substitutions;
4. predict the order in which answers are found, and run the simulator in this lesson.

## What logic programming is
<!-- bite: 5aaf06de-95fb-4845-865c-610ab336f648 -->

A **logic program** is a set of Horn clauses read as a program: **facts** (a head with an empty body, such as $\text{parent}(\text{ann}, \text{ben})$) and **rules** (a head with a body, written here as $\text{ancestor}(X, Y) \leftarrow \text{parent}(X, Y)$ — “ancestor if parent”). A **query** is a goal, such as $\text{ancestor}(\text{ann}, \text{Who})$, with a variable asking *who*.

Running the program means searching for proofs: try to reduce the goal to the empty goal by resolution steps, collecting the variable bindings that made it work. Each binding that reaches the empty goal is an **answer**. There is no separate “run” machinery and no built-in control flow beyond the search order — the clauses are the algorithm. No Prolog engine is needed or assumed in this lesson: the search is shown by hand, then by a small Python simulator you can run.

## Think of it like this
<!-- bite: 40a32a97-e86f-45ec-a5b2-1f6cfd4cd7b9 -->

Think of asking for train connections. The timetable is the program: direct trains are facts, and “you can reach $Y$ from $X$ if some station $Z$ connects them in stages” is a rule. Ask “where can I get to from here?” and the timetable answers with every reachable station, in its own listing order — direct trains first, then one-change journeys, then two-change ones, if the rules are listed that way.

**Where the analogy stops working.** A timetable lists answers in a sensible order by design. A logic program's answer order is an accident of clause order and search strategy: logically, all answers are equal, but the ones printed first are simply found first. Order also decides whether the search finishes at all — the next section's left-recursion trap has no timetable equivalent.

## Unification: matching with variables
<!-- bite: 65a89ad6-64ca-4711-acf9-a275dcc961d1 -->

A goal-directed step needs to match a goal against a clause head. Matching with variables is **unification**: find a **substitution** (assignments $X = \text{term}$) that makes the two atoms identical, or report failure. The rules:

1. A variable unifies with any term not already bound to something different — and not containing itself: $X$ against $\text{father}(X)$ fails the **occurs check**, since no finite term equals its own subterm.
2. Two compound terms unify when their functors match and their arguments unify pairwise, threading one substitution through all of them.
3. Constants must match exactly.

The result, when it exists, is the most general substitution that works: every other unifier is an instance of it. Applying that substitution to both atoms makes them equal — that is the check that unification succeeded.

## Goal-directed resolution: search over goals
<!-- bite: 04665e9f-c1cf-4c39-923d-ed0f74f8ccee -->

One goal-directed step: take the first goal, pick a clause, rename its variables fresh (so two uses of a rule never share variables), unify the goal with the clause head, then replace the goal by the clause body under that substitution. Repeat until the goal list is empty (success: the accumulated substitution, restricted to the query variables, is an answer) or every clause fails (this branch is dead; backtrack to the last choice point and try the next clause).

Two consequences follow. First, the search is depth-first, clauses in program order — so answers arrive in *that* order, not sorted. Second, rule shape matters for termination: a rule that recurses on its *first* body goal, such as $\text{ancestor}(X, Y) \leftarrow \text{ancestor}(Z, Y) \wedge \text{parent}(Z, X)$ tried before the base rule, can chase unbound variables forever. Writing the direct rule first is not a style choice; it is what lets the search finish.

## The family program
<!-- bite: 1b42c229-320d-48af-8f4e-226690b715b6 -->

All the examples use one program. Facts:

- $\text{parent}(\text{ann}, \text{ben})$, $\text{parent}(\text{ann}, \text{cy})$, $\text{parent}(\text{ben}, \text{dee})$, $\text{parent}(\text{ben}, \text{eli})$, $\text{parent}(\text{cy}, \text{fay})$.

Rules, in this order:

1. $\text{ancestor}(X, Y) \leftarrow \text{parent}(X, Y)$ — a parent is an ancestor.
2. $\text{ancestor}(X, Y) \leftarrow \text{parent}(X, Z) \wedge \text{ancestor}(Z, Y)$ — a parent of an ancestor is an ancestor.

## Worked example 1: unification
<!-- bite: 5d8903ae-2b18-4d99-90e6-e9d01e82086d -->

**What we want:** unify $\text{parent}(X, \text{parent}(Y, Z))$ with $\text{parent}(\text{father}(\text{ann}), \text{parent}(\text{bob}, \text{cy}))$.

**What we know:** functors match ($\text{parent}$ against $\text{parent}$), so unify arguments pairwise, threading one substitution:

1. $X$ against $\text{father}(\text{ann})$: bind $X = \text{father}(\text{ann})$.
2. $\text{parent}(Y, Z)$ against $\text{parent}(\text{bob}, \text{cy})$: bind $Y = \text{bob}$, then $Z = \text{cy}$.

**Answer: $\{X = \text{father}(\text{ann}),\ Y = \text{bob},\ Z = \text{cy}\}$.** Applying it to the first atom gives the second atom exactly.

Two smaller cases worth memorising: $\text{parent}(X, Y)$ against $\text{parent}(\text{ann}, \text{ben})$ gives $X = \text{ann}$, $Y = \text{ben}$; and $\text{loves}(X, X)$ against $\text{loves}(\text{ann}, \text{bob})$ **fails**, because the second argument would force $X = \text{bob}$ after the first forced $X = \text{ann}$.

## Seeing example 1
<!-- bite: fc410099-1d72-46f5-8f7d-ffebe61b65ab -->

The two atoms and the substitution that joins them:

![Unifying parent(X, parent(Y, Z)) with parent(father(ann), parent(bob, cy)) by the substitution X is father(ann), Y is bob and Z is cy, after which both atoms are identical.](../images/lg-unify.svg)

## Worked example 2: one goal-directed derivation
<!-- bite: 6fc24b50-9b00-405f-9d16-1a09d65cc656 -->

**What we know:** the family program. **What we want:** settle the query $\text{ancestor}(\text{ann}, \text{dee})$.

1. Goal $\text{ancestor}(\text{ann}, \text{dee})$. Try rule 1: unify with $\text{ancestor}(X, Y)$, giving subgoals $\text{parent}(\text{ann}, \text{dee})$. No such fact — dead end. Backtrack.
2. Try rule 2 (renamed): $\text{parent}(\text{ann}, Z)$ and $\text{ancestor}(Z, \text{dee})$. Matching $\text{parent}(\text{ann}, Z)$ against the facts binds $Z = \text{ben}$ first.
3. Goal $\text{ancestor}(\text{ben}, \text{dee})$. Rule 1: $\text{parent}(\text{ben}, \text{dee})$ is a fact. Goal list empty.

**Answer: the query succeeds**, through ben. (The $Z = \text{cy}$ choice is tried next by backtracking and fails: nobody under cy is a parent of dee.)

## Seeing example 2
<!-- bite: 92fa51cc-ea06-4600-abd5-8fbcece264a7 -->

The search tree for that query, dead branches marked:

![A goal-directed search tree for ancestor(ann, dee): the direct parent rule fails, the transitive rule with Z bound to ben reaches parent(ben, dee) and succeeds, and the branch through Cy fails because no route to Dee exists under Cy.](../images/lg-sld-tree.svg)

## Worked example 3: all the answers, in order
<!-- bite: 1ed5a516-65be-463c-866e-3258b9868e5f -->

**What we want:** every answer to $\text{ancestor}(\text{ann}, \text{Who})$, in the order the search finds them.

Rule 1 first: $\text{parent}(\text{ann}, \text{Who})$ matches ben, then cy — two answers immediately. Backtracking into rule 2: $\text{parent}(\text{ann}, Z)$ with $Z = \text{ben}$, then $\text{ancestor}(\text{ben}, \text{Who})$ gives dee, then eli; then $Z = \text{cy}$, giving fay.

**Answer: $\text{Who} = \text{ben}, \text{cy}, \text{dee}, \text{eli}, \text{fay}$, in that order.** Logically the set is unordered; procedurally, direct answers precede grandchildren because rule 1 is listed first and the search is depth-first.

## Seeing example 3
<!-- bite: b844dfba-444d-4687-9419-d504fa4031b0 -->

The five answers in the order found, each tagged with how it was reached:

![Five answer boxes in order for ancestor(ann, Who): ben and cy by the direct parent rule, then dee and eli via Ben, then fay via Cy, showing depth-first clause order.](../images/lg-answers-order.svg)

## Logic programming in Python
<!-- bite: 432a61de-7538-4927-8b31-9b67935e0d90 -->

The simulator below is the derivation procedure of this lesson, written out. Terms are strings (variables start uppercase) or tuples; clauses are (head, body) pairs with facts having an empty body. No Prolog engine is required or installed — this file *is* the engine, small enough to read. Save it as `sld.py` and run `python3 sld.py`.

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

## Logic programming in Python: what it prints
<!-- bite: e94250cf-385c-447e-8c7a-56b8b18033b6 -->

Run it, and it prints:

```
ancestor(ann, Who): ['ben', 'cy', 'dee', 'eli', 'fay']
ancestor(Who, dee): ['ben', 'ann']
```

The first line is worked example 3, mechanically: direct answers first, then through ben, then through cy. The second line shows the search running “backwards” from the goal: ben is dee's parent, and ann is ben's parent, so ann is found second. No Prolog was involved — unification and depth-first search, written above, did all of it.

## Terms used in this lesson
<!-- bite: e51f0ec5-bb3a-45f2-8076-62134819cb5d -->

1. **Logic program**: This is a set of facts and Horn rules; running it means searching for proofs of a query.
2. **Fact**: This is a clause with an empty body, such as $\text{parent}(\text{ann}, \text{ben})$.
3. **Query**: This is a goal, possibly with variables whose bindings are the answers.
4. **Unification**: This is finding a substitution making two atoms identical, or failing.
5. **Substitution**: This is a set of variable-to-term bindings, such as $\{X = \text{ann}, Y = \text{ben}\}$.
6. **Occurs check**: This is the test that a variable does not unify with a term containing itself.
7. **Goal-directed step**: This is one resolution step against the first goal, with the clause's variables renamed fresh.
8. **Answer**: This is a substitution, restricted to the query variables, from a derivation reaching the empty goal.

## Common pitfalls and traps
<!-- bite: c3fbf8fa-a592-40f7-87fe-4f7592f9576d -->

- **Forgetting fresh renaming.** Reusing a rule without renaming its variables lets bindings from one use leak into the next.
- **Skipping the occurs check.** Without it, $X$ unifies with $\text{father}(X)$ and the “answer” is an infinite term.
- **Assuming answers arrive sorted or logically grouped.** They arrive in depth-first, clause order — direct answers here precede grandchildren only because rule 1 is listed first.
- **Writing left-recursive rules first.** A recursive goal before the base case can loop instead of failing.
- **Reading “:-” backwards.** The head is the conclusion: $\text{ancestor}(X, Y) \leftarrow \text{parent}(X, Y)$ reads “ancestor if parent”, and the search works from goal to body.

## Check your understanding
<!-- bite: 2dc9d607-0415-43ac-afdb-08238878d916 -->

Try each one before you open the answer. The family program from this lesson is the one in the questions.

1. <!-- q: mcq id="6e411952" -->
   In the clause $\text{ancestor}(X, Y) \leftarrow \text{parent}(X, Y)$, the clause is a:

   - [ ] fact
   - [x] rule (a clause with a body)
   - [ ] query
   - [ ] substitution

   <details><summary>Answer</summary>

   A rule: it has a non-empty body. Facts are the clauses with empty bodies, such as $\text{parent}(\text{ann}, \text{ben})$.

   </details>

2. <!-- q: exact id="265439c6" answer="bob" -->
   Unifying $\text{parent}(X, \text{ann})$ with $\text{parent}(\text{bob}, Y)$ binds $X$ to what?

   <details><summary>Answer</summary>

   Bob, and $Y$ to ann: $X = \text{bob}$, $Y = \text{ann}$.

   </details>

3. <!-- q: gap id="48f5d078" answers="occurs" -->
   Unification of $X$ with $\text{father}(X)$ is rejected by the ___ check.

   <details><summary>Answer</summary>

   The occurs check: $X$ occurs inside $\text{father}(X)$, so no finite term can be its value.

   </details>

4. <!-- q: mcq id="841acd35" -->
   Goal-directed search tries clauses for a goal:

   - [ ] in alphabetical order of predicate
   - [x] in program order, depth-first
   - [ ] in reverse program order
   - [ ] all at once, in parallel

   <details><summary>Answer</summary>

   In program order, depth-first: the first clause is explored fully before the second is tried, which fixes the answer order.

   </details>

5. <!-- q: open id="ead21ab7" -->
   Logically the clause set cannot change answers, yet reordering its clauses can. Explain the difference.

   <details><summary>Answer</summary>

   The set of answers is fixed by the logic, but depth-first search reports them in clause order and may loop or finish depending on rule shape. Declarative meaning ignores order; procedural behaviour does not.

   </details>

## Check your understanding: worked problems
<!-- bite: f9b2a6c8-19b7-4a2b-8e23-820c555bf53c -->

The family program is in force throughout. Work each one before opening the answer.

1. <!-- q: exact id="e4c542d0" answer="dee" -->
   For the query $\text{ancestor}(\text{ann}, \text{Who})$, the answers in order are ben, cy, dee, eli, fay. What is the third answer found?

   <details><summary>Answer</summary>

   Dee: the first two come from the direct parent rule, the third is the first found through the transitive rule via ben.

   </details>

2. <!-- q: exact id="1ab37a48" answer="ben" -->
   For the query $\text{ancestor}(\text{Who}, \text{dee})$, what is the first answer found?

   <details><summary>Answer</summary>

   Ben, by the direct parent rule. The second answer, found by backtracking through the transitive rule, is ann.

   </details>

3. <!-- q: exact id="45deb96a" answer="false" accept="fail|no" -->
   Does $\text{loves}(X, X)$ unify with $\text{loves}(\text{ann}, \text{bob})$?

   <details><summary>Answer</summary>

   No — unification fails. The first argument binds $X$ to ann, the second would then need ann to equal bob.

   </details>

4. <!-- q: mcq id="f4461a1a" -->
   The query $\text{ancestor}(\text{dee}, \text{ann})$ has:

   - [x] no answers
   - [ ] one answer, Who = eli
   - [ ] two answers
   - [ ] infinitely many answers

   <details><summary>Answer</summary>

   No answers: dee is a parent of nobody in the facts, so both rules fail immediately.

   </details>

5. <!-- q: sketch id="5daa5c12" -->
   Draw the goal-directed search tree for the query $\text{ancestor}(\text{cy}, \text{Who})$: the goal at the top, each rule tried labelled, failures and the successful answer marked.

   <details><summary>Answer</summary>

   ![Answer goal-directed search tree for ancestor(cy, Who): the direct rule gives Who is fay, and the transitive rule through fay dead-ends because fay is a parent of nobody.](../images/lg-sld-sketch.svg)

   **What to check in your drawing**

   - Root goal $\text{ancestor}(\text{cy}, \text{Who})$.
   - Direct rule branch reaching $\text{parent}(\text{cy}, \text{fay})$ and binding Who = fay.
   - Transitive branch binding $Z$ = fay, then failing under $\text{ancestor}(\text{fay}, \text{Who})$.
   - Exactly one answer: fay.

   </details>

## Practice — independent task
<!-- bite: 3ae47cfb-0550-4024-b1ed-c68aa71c2c99 -->

On paper, then in the simulator:

1. Trace $\text{ancestor}(\text{ben}, \text{Who})$ by hand: goals, rules tried, bindings, in order.
2. Change the last line of `sld.py` to your query and run it.
3. Add one fact to the program (a new parent pair of your choosing) and predict, before running, where its answers will appear in the order for $\text{ancestor}(\text{ann}, \text{Who})$.

**Done when** your hand trace and the simulator agree on the answers and their order for $\text{ancestor}(\text{ben}, \text{Who})$, your prediction in step 3 matches the run, and you can say which clause produced each answer.

## Tradeoffs, limits and extensions
<!-- bite: bba8c662-56f2-4bde-9958-327feb4fa371 -->

Logic programming buys declarative programs at the cost of control: the search order is part of the behaviour, left recursion loops, and big searches repeat subgoals exponentially often. Negation is the sharpest limit — “not provable” is not logical negation, and real Prolog systems handle it with a special construct this lesson deliberately omits. Equality and arithmetic are likewise extensions, not part of the core calculus. The subject's next lesson takes the same machinery into the language built for it.

## Before moving on
<!-- bite: 8d1c8ebc-3a07-475b-ba18-07adb45f86b7 -->

You're done when you can unify atoms including nested terms, trace a goal-directed derivation with substitutions, predict answer order from clause order, and run the simulator from this lesson on a query of your own.

Recap: a logic program is facts and Horn rules; a query is a goal; unification matches goals to clause heads (with the occurs check); Goal-directed resolution searches depth-first for derivations to the empty goal, and each successful binding is an answer in search order.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/05-prolog|Prolog]] writes and runs these programs in the language built for them, with its own syntax and search controls.

## Related
<!-- bite: a3bac280-5576-4128-9611-42b6f46124d7 -->

- [[artificial-intelligence/06-logic-and-knowledge/03-reasoning-with-knowledge|Reasoning with Knowledge]]: the previous lesson, backward chaining and resolution by hand.
- [[artificial-intelligence/02-uninformed-search/04-depth-first-search|Depth-First Search]]: the search order goal-directed resolution inherits.

## About this lesson
<!-- bite: c00d5c11-5e2b-48bd-893d-2647749ce3e8 -->

**Level:** introductory to intermediate. Lesson 4 of section 06 (logic and knowledge). It covers Horn-clause programs, unification with the occurs check, goal-directed resolution with backtracking and answer order, and a runnable Python goal-directed simulator (no Prolog engine required or installed).

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every substitution, derivation step, answer list and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the Python simulator was extracted from this lesson and run, and its printed output matches the text.
