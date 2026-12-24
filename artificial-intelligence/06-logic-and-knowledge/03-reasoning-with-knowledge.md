---
id: 4632e607-8973-4e38-94af-048897744481
---

# Reasoning with Knowledge

**Reasoning with knowledge means working out new facts from the ones you already have, one sure step at a time.**

## Before you start
<!-- bite: 2f4f6508-3415-43ad-bdd9-1a2042fa0f14 -->

Read [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]] and [[artificial-intelligence/06-logic-and-knowledge/01-representing-knowledge|Representing Knowledge]] first. You need predicates, quantifiers, models and truth values.

After this lesson you will be able to:

1. say what entailment means, and what a sound inference rule guarantees;
2. run modus ponens chains and forward chaining to a fixpoint, counting rounds;
3. prove a query by backward chaining, trees included;
4. refute a knowledge base by resolution, deriving the empty clause step by step.

## What reasoning with knowledge is
<!-- bite: d4bb0695-cdf4-40fd-8ca5-35c3419e28ab -->

Another name for this is **inference**. A knowledge base **entails** a sentence $\phi$, written $\text{KB} \models \phi$, when every model of the knowledge base is also a model of $\phi$ — there is no world where the knowledge base holds and $\phi$ fails. Entailment is about all worlds at once; it is stronger than "$\phi$ happened to be true in the one world we checked last lesson".

An **inference rule** is a step pattern, such as modus ponens: from $P$ and $P \to Q$, infer $Q$. A rule is **sound** when it never produces a sentence that is not entailed — true premises in, entailed conclusion out, every time. A **proof** is a chain of sound steps from the knowledge base to the goal. Soundness protects the steps; it cannot protect the knowledge base itself, which may simply be wrong about the world.

## Think of it like this
<!-- bite: ea20bced-9c5a-44ed-aab5-b3d3e4128392 -->

Think of dominoes on a table. The facts are dominoes already standing; each rule says "when these stand, that one falls too". Push the first domino — add a fact — and the falls propagate until nothing new topples. Forward chaining is watching the whole table; backward chaining is starting from the last domino and asking what must have been standing to knock it over.

**Where the analogy stops working.** Dominoes fall in the physical world, where a wrong setup is obviously wrong. Inference has no table to look at: every step must be justified by the rule used, because the only check is the chain of derivations itself.

## Modus ponens and chains
<!-- bite: 580d35e4-e469-4fbf-af2a-209288a24b01 -->

The workhorse rule is **modus ponens**:

$$\frac{P \qquad P \to Q}{Q}$$

Read it bottom-up: from the fact $P$ and the rule $P \to Q$, conclude $Q$. One step is rarely the whole job — conclusions become premises for the next rule, forming a **chain**. In a chain, keep the premises of each step visible: the proof tree shows exactly which facts and rules each conclusion rests on.

## Seeing modus ponens
<!-- bite: ccd2e11f-988d-4b02-88aa-51a4cfdbfeb7 -->

The rule itself, with its two premises above the conclusion:

![A diagram of modus ponens with the fact P and the rule P implies Q as premises above the conclusion Q, sound because Q holds in the only assignment where both premises are true.](../images/lg-mp-rule.svg)

## Forward chaining
<!-- bite: 640274fe-29de-4ece-8577-b80106d10263 -->

**Forward chaining** starts from the facts and applies rules until nothing new appears. The rules that chain cleanly are **Horn rules**: a single conclusion (the head) from a conjunction of conditions (the body), with variables matched against facts about named objects. Schematically, body facts that match give a substitution, and the head under that substitution becomes a new fact:

$$\text{Student}(x) \wedge \text{Enrolled}(x, \text{cs}) \to \text{Eligible}(x)$$

with $x$ = ana matches the facts $\text{Student}(\text{ana})$ and $\text{Enrolled}(\text{ana}, \text{cs})$, and derives $\text{Eligible}(\text{ana})$. Each pass over all rules is a **round**; the process stops at a fixpoint, when a whole round derives nothing new. Forward chaining derives everything derivable, relevant to any question or not — thorough, and sometimes wasteful.

## Seeing one forward match
<!-- bite: 6c0da579-ec7f-4662-9ecb-4a18213103f4 -->

One match of the eligibility rule, with the substitution it uses:

![A diagram matching the facts Student(ana) and Enrolled(ana, cs) against the eligibility rule with x bound to ana to derive Eligible(ana), while Cy enrolled in math is never derived.](../images/lg-fc-match.svg)

## Backward chaining
<!-- bite: f3d28153-ecf5-4105-87fc-b1934e57c57f -->

**Backward chaining** starts from a query and works backwards. To prove $\text{Scholarship}(\text{ana})$, find a rule whose head matches it, replace the goal by that rule's body, and prove each subgoal in turn — facts close a branch immediately. Subgoals that no rule and no fact can prove fail the branch, and only those branches. It derives only what the query needs, at the cost of possibly missing that other rules would have worked.

## Resolution
<!-- bite: ea834e40-ae9f-49c2-8c9f-6635046c6343 -->

Resolution takes a different route. Write every sentence as a **clause**: a disjunction of literals, where a literal is a proposition or its negation, such as $\{P, \neg P, Q\}$ or simply $\{\neg R\}$. Two clauses that contain complementary literals — $R$ in one, $\neg R$ in the other — **resolve** on that pair: the resolvent is their union with both complementary literals removed. So $\{P, Q\}$ and $\{\neg P\}$ resolve on $P$ to give $\{Q\}$.

To refute a knowledge base, add the negation of the goal as a clause and keep resolving. Deriving the **empty clause** $\{\}$ means the clauses cannot all be true at once: a contradiction, which is exactly what a successful refutation looks like. Resolution is sound step by step — every resolvent is entailed by its parents — so an empty clause proves the original set unsatisfiable.

## Worked example 1: a modus ponens chain
<!-- bite: f3cc40d0-a135-47ac-90d6-2784b337cc56 -->

**What we know:** $P$, $P \to Q$ and $Q \to R$. **What we want:** $R = ?$, with the steps shown.

1. From $P$ and $P \to Q$, modus ponens gives $Q$.
2. From $Q$ and $Q \to R$, modus ponens gives $R$.

**Answer: $R$, in two modus ponens steps.** The tree below reads bottom to top: leaves are the given facts and rules, each internal node is one rule application.

## Seeing example 1
<!-- bite: 86339b57-9621-4523-b6ff-e49b3667c374 -->

The chain as a proof tree:

![A proof tree deriving R: leaves P and P implies Q give Q by modus ponens, and Q with Q implies R gives the root R.](../images/lg-mp-chain.svg)

## Worked example 2: forward chaining to a fixpoint
<!-- bite: d577bd2c-5cae-4b8b-a367-f07d1794cd95 -->

**What we know:** facts $\text{Student}(\text{ana})$, $\text{Student}(\text{ben})$, $\text{Student}(\text{cy})$, $\text{Enrolled}(\text{ana}, \text{cs})$, $\text{Enrolled}(\text{ben}, \text{cs})$, $\text{Enrolled}(\text{cy}, \text{math})$ and $\text{GoodGrades}(\text{ana})$ — seven facts. Rules: $\text{Student}(x) \wedge \text{Enrolled}(x, \text{cs}) \to \text{Eligible}(x)$, and $\text{Eligible}(x) \wedge \text{GoodGrades}(x) \to \text{Scholarship}(x)$.

**What we want:** every fact derivable, round by round.

1. **Round 1.** The first rule matches for ana and ben (cy is in math, not cs): derive $\text{Eligible}(\text{ana})$ and $\text{Eligible}(\text{ben})$. The second rule gives nothing yet — ana's eligibility only exists after this round.
2. **Round 2.** Now $\text{Eligible}(\text{ana})$ and $\text{GoodGrades}(\text{ana})$ match the second rule: derive $\text{Scholarship}(\text{ana})$.
3. **Round 3.** No rule produces anything new. Stop.

**Answer: 10 facts in total, including $\text{Scholarship}(\text{ana})$ — and not $\text{Scholarship}(\text{ben})$, because ben has no $\text{GoodGrades}$ fact.**

## Seeing example 2
<!-- bite: 664de37e-b296-439d-ae04-248c94e5bfe3 -->

The rounds, with everything derived in each:

![Forward chaining in columns: seven starting facts about Student, Enrolled and GoodGrades for ana, ben and cy; round 1 derives Eligible(ana) and Eligible(ben); round 2 derives Scholarship(ana); round 3 derives nothing new, stopping at ten facts.](../images/lg-fc-rounds.svg)

## Worked example 3: backward chaining from a query
<!-- bite: 3b20697b-4b38-40bb-8610-e6365940bb42 -->

**What we know:** the same knowledge base. **What we want:** prove or refute $\text{Scholarship}(\text{ana})$ by working backwards.

1. Goal $\text{Scholarship}(\text{ana})$ matches the second rule's head with $x$ = ana. Replace it by its body: subgoals $\text{Eligible}(\text{ana})$ and $\text{GoodGrades}(\text{ana})$.
2. $\text{GoodGrades}(\text{ana})$ is a fact: closed.
3. $\text{Eligible}(\text{ana})$ matches the first rule with $x$ = ana: subgoals $\text{Student}(\text{ana})$ and $\text{Enrolled}(\text{ana}, \text{cs})$. Both are facts: closed.

**Answer: proved.** The same attempt for $\text{Scholarship}(\text{ben})$ reduces to $\text{GoodGrades}(\text{ben})$, which no fact and no rule head can supply — that branch fails, and the query is refused.

## Seeing example 3
<!-- bite: 794a73e9-285c-4301-98dc-da72ab907456 -->

The successful backward proof as a tree:

![A backward chaining proof tree for Scholarship(ana): the goal reduces to GoodGrades(ana), a fact, and Eligible(ana), which reduces to the facts Student(ana) and Enrolled(ana, cs).](../images/lg-backward-proof.svg)

## Worked example 4: resolution to the empty clause
<!-- bite: 83484114-c2bc-4c3e-bc12-4526b785c4bd -->

**What we know:** clauses $\{P, Q\}$, $\{\neg P, R\}$, $\{\neg Q, R\}$ and $\{\neg R\}$. **What we want:** settle whether they can all be true at once.

Resolve $\{\neg R\}$ against each clause containing $R$:

1. $\{\neg P, R\}$ with $\{\neg R\}$, on $R$: resolvent $\{\neg P\}$.
2. $\{\neg Q, R\}$ with $\{\neg R\}$, on $R$: resolvent $\{\neg Q\}$.

Now resolve those against $\{P, Q\}$:

3. $\{P, Q\}$ with $\{\neg P\}$, on $P$: resolvent $\{Q\}$.
4. $\{Q\}$ with $\{\neg Q\}$, on $Q$: resolvent $\{\}$ — the empty clause.

**Answer: the four clauses cannot all be true.** Equivalently, the first three clauses entail $R$: assuming $\neg R$ alongside them produced a contradiction.

## Seeing example 4
<!-- bite: 4c00e4bd-c14c-47ba-9081-25e31270d787 -->

The derivation, clause by clause:

![A resolution derivation: not R resolved with not P or R gives not P, and with not Q or R gives not Q; P or Q resolved with not P gives Q; Q resolved with not Q gives the empty clause.](../images/lg-resolution.svg)

## Forward chaining in Python
<!-- bite: 357f9c1d-4262-4277-98cc-45a812f1e16f -->

The forward chainer of example 2 is short enough to run. Facts are tuples, rule variables start with `?`, and each round collects every newly derived fact. Save this as `forward.py` and run `python3 forward.py` — no libraries needed, and nothing here needs a logic engine: the matching loop is the whole trick.

```python
FACTS = {("Student", "ana"), ("Student", "ben"), ("Student", "cy"),
         ("Enrolled", "ana", "cs"), ("Enrolled", "ben", "cs"), ("Enrolled", "cy", "math"),
         ("GoodGrades", "ana")}
RULES = [((("Student", "?x"), ("Enrolled", "?x", "cs")), ("Eligible", "?x")),
         ((("Eligible", "?x"), ("GoodGrades", "?x")), ("Scholarship", "?x"))]

def match(pat, fact, subst):
    if len(pat) != len(fact):
        return None
    out = dict(subst)
    for p, a in zip(pat, fact):
        if isinstance(p, str) and p.startswith("?"):
            if p in out and out[p] != a:
                return None
            out[p] = a
        elif p != a:
            return None
    return out

def ground(pat, subst):
    return tuple(subst.get(p, p) for p in pat)

def render(atom):
    return f"{atom[0]}({', '.join(atom[1:])})"

known = set(FACTS)
round_no = 0
while True:
    derived = set()
    for premises, head in RULES:
        substs = [{}]
        for prem in premises:
            nxt = []
            for s in substs:
                for fact in known:
                    m = match(prem, fact, s)
                    if m is not None:
                        nxt.append(m)
            substs = nxt
        for s in substs:
            derived.add(ground(head, s))
    new = derived - known
    if not new:
        break
    round_no += 1
    print(f"round {round_no}: " + ", ".join(sorted(render(f) for f in new)))
    known |= new

print(f"total facts: {len(known)}")
print("Scholarship(ana) known:", ("Scholarship", "ana") in known)
print("Scholarship(ben) known:", ("Scholarship", "ben") in known)
```

## Forward chaining in Python: what it prints
<!-- bite: bd3faa4a-2785-489f-992a-5b4e1aed8c16 -->

Run it, and it prints:

```
round 1: Eligible(ana), Eligible(ben)
round 2: Scholarship(ana)
total facts: 10
Scholarship(ana) known: True
Scholarship(ben) known: False
```

Exactly the rounds of worked example 2 — the code derives $\text{Scholarship}(\text{ben})$ no more than the hand trace did, because ben still has no $\text{GoodGrades}$ fact.

## Terms used in this lesson
<!-- bite: 1051f03a-93ad-4bb9-a26a-abbce4464cf0 -->

1. **Entailment**: This is $\text{KB} \models \phi$ holding when every model of the knowledge base is a model of $\phi$.
2. **Inference rule**: This is a step pattern, such as modus ponens, that produces a conclusion from premises.
3. **Sound inference**: This is inference by rules that never produce a sentence that is not entailed.
4. **Forward chaining**: This is deriving new facts from given facts by matching rule bodies, repeated to a fixpoint.
5. **Backward chaining**: This is proving a query by reducing it to subgoals and closing each goal with a fact or a rule.
6. **Horn rule**: This is a rule with one positive conclusion and a conjunction of conditions as its body.
7. **Clause**: This is a disjunction of literals. **Resolution** combines two clauses on a complementary pair, and the **empty clause** $\{\}$ signals a contradiction.
8. **Fixpoint**: This is the point where a further forward-chaining round derives nothing new.

## Common pitfalls and traps
<!-- bite: c0a9fe66-5e74-4f8e-8a9f-80f96102afec -->

- **Confusing entailment with truth in one world.** $\text{KB} \models \phi$ quantifies over all models of the knowledge base, not the world you happen to check.
- **Trusting a sound rule to fix a wrong knowledge base.** Sound steps from false premises derive false conclusions, correctly.
- **Forgetting that forward chaining needs rounds.** A fact derived in round 1 may only fire a second rule in round 2; checking once is not chaining.
- **Resolving on a non-complementary pair.** Resolution needs $R$ against $\neg R$; two positive or two negative copies of a literal do not resolve.
- **Backward chaining without a base case.** A goal that reduces only to itself loops forever; every branch must end at a fact.

## Check your understanding
<!-- bite: f903b9dd-625b-42ee-9611-a5cdb6df72a8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f46d04e" -->
   $\text{KB} \models \phi$ means:

   - [ ] $\phi$ is true in the actual world
   - [x] every model of the knowledge base is a model of $\phi$
   - [ ] some model of the knowledge base satisfies $\phi$
   - [ ] $\phi$ is a fact in the knowledge base

   <details><summary>Answer</summary>

   Every model of the knowledge base satisfies $\phi$. Entailment ranges over all such models, not one actual world.

   </details>

2. <!-- q: exact id="aaa45735" answer="2" -->
   Facts: $P$. Rules: $P \to Q$ and $Q \to R$. Forward chaining derives $Q$ in round 1 and $R$ in round 2, after which nothing new appears. After how many deriving rounds does it stop?

   <details><summary>Answer</summary>

   2 deriving rounds: round 1 gives $Q$, round 2 gives $R$, and then nothing new is derived.

   </details>

3. <!-- q: gap id="c649aa13" answers="complementary|opposite" -->
   Resolution combines two clauses on a pair of ___ literals, such as $R$ and $\neg R$.

   <details><summary>Answer</summary>

   Complementary (opposite) literals: one positive, one negative, of the same proposition.

   </details>

4. <!-- q: mcq id="5d428b36" -->
   Deriving the empty clause $\{\}$ by resolution shows:

   - [ ] the clauses are all true
   - [x] the clauses cannot all be true at once
   - [ ] the first clause is entailed
   - [ ] resolution has looped

   <details><summary>Answer</summary>

   The clause set is unsatisfiable: no assignment makes every clause true, which is what a refutation proves.

   </details>

5. <!-- q: open id="3e917030" -->
   A sound inference rule derives a false conclusion from a knowledge base. Does that contradict soundness? Explain.

   <details><summary>Answer</summary>

   No. Soundness says conclusions are entailed by the premises. If the knowledge base itself is false, entailed conclusions can still be false in the actual world — the steps are valid, the starting point is wrong.

   </details>

## Check your understanding: worked problems
<!-- bite: 413fd532-923c-4290-a582-e141c0dc332d -->

Each question carries its own data. Work it out before opening the answer.

1. <!-- q: exact id="12dfe083" answer="pat" -->
   Facts: $\text{HasTicket}(\text{sam})$, $\text{HasTicket}(\text{pat})$, $\text{Student}(\text{pat})$, $\text{Student}(\text{kim})$, $\text{Paid}(\text{pat})$. Rules: $\text{HasTicket}(x) \wedge \text{Student}(x) \to \text{Admitted}(x)$ and $\text{Admitted}(x) \wedge \text{Paid}(x) \to \text{Contestant}(x)$. Forward chaining derives $\text{Contestant}(x)$ for exactly one $x$. Which one?

   <details><summary>Answer</summary>

   Pat. Round 1 derives $\text{Admitted}(\text{pat})$ (sam has a ticket but is no student; kim is a student with no ticket); round 2 derives $\text{Contestant}(\text{pat})$.

   </details>

2. <!-- q: exact id="7290a440" answer="Q" accept="{Q}" -->
   Resolve the clauses $\{P\}$ and $\{\neg P, Q\}$ on $P$. What is the resolvent, written as a single literal?

   <details><summary>Answer</summary>

   $Q$. The union $\{P, \neg P, Q\}$ minus the complementary pair $\{P, \neg P\}$ leaves $\{Q\}$.

   </details>

3. <!-- q: exact id="ac3a4f73" answer="3" -->
   Facts: $P$. Rules: $P \to Q$, $Q \to R$, $R \to S$. How many modus ponens steps prove $S$?

   <details><summary>Answer</summary>

   3: $P$ with $P \to Q$ gives $Q$; $Q$ with $Q \to R$ gives $R$; $R$ with $R \to S$ gives $S$.

   </details>

4. <!-- q: mcq id="58022ca8" -->
   Backward chaining on $\text{Scholarship}(\text{ben})$ fails at which subgoal?

   - [ ] $\text{Eligible}(\text{ben})$
   - [x] $\text{GoodGrades}(\text{ben})$
   - [ ] $\text{Student}(\text{ben})$
   - [ ] $\text{Contestant}(\text{ben})$

   <details><summary>Answer</summary>

   $\text{GoodGrades}(\text{ben})$: eligibility for ben is provable, but no fact gives ben good grades, so that branch closes no goal.

   </details>

5. <!-- q: sketch id="260e5bbc" -->
   Draw the resolution derivation for the clauses $\{P\}$, $\{\neg P, Q\}$ and $\{\neg Q\}$ down to the empty clause. Show each resolvent and the literal each step resolves on.

   <details><summary>Answer</summary>

   ![Answer resolution derivation: P resolved with not P or Q gives Q, and Q resolved with not Q gives the empty clause.](../images/lg-resolution-sketch.svg)

   **What to check in your drawing**

   - First resolvent $\{Q\}$, from $\{P\}$ and $\{\neg P, Q\}$ resolved on $P$.
   - Final step $\{Q\}$ with $\{\neg Q\}$ resolved on $Q$.
   - The empty clause $\{\}$ at the bottom, marked as the contradiction.
   - Each resolution labelled with its pivot literal.

   </details>

## Practice — independent task
<!-- bite: 5ae6e9e5-0abf-4ac2-82b1-d2136a649d37 -->

On paper, build a tiny knowledge base of your own:

1. Write five facts and two Horn rules about a small domain (a club, a class, a game).
2. Run forward chaining by hand, numbering each round, until the fixpoint.
3. Pick one derived fact and prove it again by backward chaining, as a tree.
4. Run the Python forward chainer from this lesson on your facts and rules (change only the `FACTS` and `RULES` lines) and compare its rounds with yours.

**Done when** your hand rounds and the program's rounds agree fact for fact, your backward tree closes every leaf with a fact, and you can point to the round in which each derived fact first appeared.

## Tradeoffs, limits and extensions
<!-- bite: d246efa9-02c9-4817-a81b-7e9d99baa71f -->

Forward chaining is complete for Horn rules but indiscriminate: it derives everything, including facts nobody asked about, and with many objects the matchings themselves explode — the grounding problem from constraint satisfaction returns. Backward chaining asks only what it needs but can retry the same subgoal many times. Resolution needs no Horn restriction, but resolvents proliferate and clause sets blow up quickly. All three inherit the limits of the logic beneath them: no degrees of belief, and no protection against a knowledge base that is confidently wrong. The next lesson restricts the logic to a form where backward chaining *is* the program.

## Before moving on
<!-- bite: 99adcd3b-f9d6-4ded-b001-ee27c089ab0a -->

You're done when you can state entailment, chain modus ponens, run forward chaining to a fixpoint with rounds counted, prove a query backwards, and resolve clauses down to the empty clause.

Recap: reasoning derives entailed sentences by sound rules. Modus ponens chains conclusions into premises; forward chaining derives everything to a fixpoint; backward chaining proves one query goal by goal; resolution refutes by deriving $\{\}$ from complementary literals.

**Next:** [[artificial-intelligence/06-logic-and-knowledge/04-logic-programming|Logic Programming]] restricts knowledge to facts and Horn rules and lets backward chaining run the whole program: a query is a goal, and deriving its answers is the computation.

## Related
<!-- bite: 5d159b09-3e43-4567-ad65-1477accedb0e -->

- [[artificial-intelligence/06-logic-and-knowledge/02-the-case-for-logic|The Case for Logic]]: the previous lesson, sentences and models.
- [[artificial-intelligence/05-constraint-satisfaction/01-constraint-satisfaction-problems|Constraint Satisfaction Problems]]: backtracking search, the cousin of proof search.

## About this lesson
<!-- bite: fd8a1506-ee48-4068-8254-da5d8d09acf3 -->

**Level:** introductory to intermediate. Lesson 3 of section 06 (logic and knowledge). It covers entailment and sound inference, modus ponens chains, forward chaining to a fixpoint (by hand and in Python), backward chaining, and resolution refutation.

**Source:** planned from the SSG 524 (Automated Reasoning) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Every derived fact, round, resolvent and quiz answer is computed and asserted by `scripts/diagrams/ai_logic.py`; the Python forward chainer was extracted from this lesson and run, and its printed output matches the text.
