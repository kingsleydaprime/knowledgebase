---
id: 54f522df-c72a-45d1-b4fd-86ebced23d52
---

# Logic

**Logic is the study of statements that are either true or false, and of how to combine them with words like and, or, not and if-then.**

## What logic is
<!-- bite: 1e440f7d-6495-4271-bb65-e14ede786f3f -->

What does an if statement have to do with maths? Every if statement in a program and every search filter in an app is logic at work.

## Propositional logic
<!-- bite: 1e897122-2716-40bc-b693-71ff877d10b0 -->

A **proposition** is a statement that is either true or false. "It is raining." "$x > 5$" is not a proposition until you know $x$.

**The connectives**, and note that three of them behave exactly like operators you already use:

| Symbol | Name | Code | True when |
|---|---|---|---|
| $\neg p$ | negation | `!p` | $p$ is false |
| $p \wedge q$ | conjunction | `p && q` | both |
| $p \vee q$ | disjunction | `p \|\| q` | at least one (**inclusive**) |
| $p \to q$ | implication | — | **$p$ false, or $q$ true** |
| $p \leftrightarrow q$ | biconditional | `p == q` | same truth value |

**$\vee$ is inclusive or.** English "or" is often exclusive ("tea or coffee"); mathematical or is not. XOR is written $\oplus$.

## Implication is the strange one
<!-- bite: f1f98152-808b-4432-90df-a0b07d991b07 -->

$p \to q$ — "if $p$ then $q$" — is where everyone stumbles, and it's worth stopping on.

| $p$ | $q$ | $p \to q$ |
|---|---|---|
| T | T | **T** |
| T | F | **F** |
| F | T | **T** ← surprising |
| F | F | **T** ← surprising |

**When $p$ is false, $p \to q$ is true regardless of $q$.** This is *vacuous truth*.

> "If the moon is made of cheese, then I am the king of France" is **true**.

**Why it's defined this way:** an implication claims *only* that you can't have $p$ true and $q$ false. It makes no claim about what happens when $p$ is false, and a claim that says nothing is not violated.

**It's less strange in code than it looks.** Consider:

```text
for (x in emptyList) { assert(f(x)) }
```

This passes. **"All elements satisfy $f$" is true of an empty list** — vacuously, because there's no counterexample. Every `all()` on an empty collection returns `true`, in every language, for exactly this reason.

**And the key identity:**

$$p \to q \equiv \neg p \vee q$$

Which is how you'd implement it: `!p || q`. **Implication isn't a mysterious new operation — it's shorthand for a disjunction.**

### Converse, inverse, contrapositive

Given $p \to q$:

| | Form | Equivalent to original? |
|---|---|---|
| **Converse** | $q \to p$ | **No** |
| **Inverse** | $\neg p \to \neg q$ | **No** |
| **Contrapositive** | $\neg q \to \neg p$ | **Yes** |

$$\boxed{p \to q \equiv \neg q \to \neg p}$$

**"If it's raining, the ground is wet"** does *not* mean "if the ground is wet, it's raining" (the sprinkler). **It does mean "if the ground isn't wet, it isn't raining."**

**Two practical consequences:**

**Confusing a statement with its converse is the most common reasoning error there is** — in code review, in debugging, in medical statistics, everywhere. "All bugs of this type show symptom X" does not mean "symptom X means this bug type".

**The contrapositive is a proof technique.** If proving $p \to q$ directly is awkward, prove $\neg q \to \neg p$ instead — it's the same statement and is often much easier. → [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]]

## Seeing when an implication is false
<!-- bite: 986c7c65-e66e-4f85-aaf5-608ccb096674 -->

![Implication p → q drawn as a 2 × 2 grid of the four cases. Only the case p true, q false is false (red). The two cases with p false are true however q turns out: vacuous truth. The same grid is ¬p ∨ q, which is why p → q ≡ ¬p ∨ q](../images/sweep-logic-implication.svg)

Each square is one of the four cases. $p \to q$ is a promise: "if $p$ happens, $q$ happens". The only way to break it is $p$ true and $q$ false, the one red square. When $p$ is false the promise was never tested, so it counts as kept. Shade the same squares for $\neg p \vee q$ and you get the same picture, which is why $p \to q \equiv \neg p \vee q$.

## Equivalences worth knowing
<!-- bite: 865b74b2-79de-44f1-af7f-228c62416a69 -->

**De Morgan's laws** — the ones you'll use constantly:

$$\neg(p \wedge q) \equiv \neg p \vee \neg q$$
$$\neg(p \vee q) \equiv \neg p \wedge \neg q$$

**Negating an AND gives an OR, and vice versa.** This is why

```text
if (!(a && b))     is      if (!a || !b)
```

and getting it wrong is a classic bug. **When you invert a compound condition, the connective flips too.**

The rest, briefly:

$$\text{Distribution: } p \wedge (q \vee r) \equiv (p\wedge q)\vee(p \wedge r)$$
$$\text{Double negation: } \neg\neg p \equiv p$$
$$\text{Contradiction: } p \wedge \neg p \equiv \text{F} \qquad \text{Tautology: } p \vee \neg p \equiv \text{T}$$

**Tautology** — true under every assignment. **Contradiction** — false under every assignment. **Satisfiable** — true under at least one.

> **That last word is doing a lot of work in practice.** Determining whether a propositional formula is satisfiable is **SAT**, the original NP-complete problem — and modern SAT solvers, despite the worst case being exponential, routinely handle formulas with millions of variables. They're what verify hardware designs, solve package-dependency resolution, and drive symbolic execution engines. → [[theory-of-computation/07-complexity-classes|NP-completeness]]

## Seeing De Morgan's laws
<!-- bite: 21daa4ec-d48a-40d6-a944-608ac9b6a77c -->

![De Morgan's laws with two circles, p and q. Left: not (p and q) shades everything except the overlap, which is the same region as not p or not q. Right: not (p or q) shades only the outside of both circles, the same region as not p and not q. Negating flips and to or](../images/sweep-logic-de-morgan.svg)

The shaded part is where each statement is true. On the left, "not both" shades everything except the overlap, and that is exactly "not $p$, or not $q$". On the right, "not either" shades only the outside, and that is "not $p$, and not $q$". Negating swaps and for or.

## Predicate logic
<!-- bite: 08281adb-857a-488d-8faf-bd3281218c30 -->

Propositional logic can't express "every integer has a successor" — you'd need infinitely many propositions. **Predicate logic adds variables and quantifiers.**

A **predicate** is a proposition with a variable: $P(x) = $ "$x$ is prime". Not true or false until $x$ is fixed or quantified.

**Universal:** $\forall x\, P(x)$ — "for all $x$, $P(x)$"

**Existential:** $\exists x\, P(x)$ — "there exists an $x$ such that $P(x)$"

$$\forall x \in \mathbb{Z},\ \exists y \in \mathbb{Z},\ y > x$$

"For every integer there's a larger one." **True.**

### Order matters, enormously

$$\forall x\, \exists y\, \text{Loves}(x,y) \quad\text{— everyone loves someone (possibly different people)}$$
$$\exists y\, \forall x\, \text{Loves}(x,y) \quad\text{— someone is loved by everyone (one specific person)}$$

**Completely different claims.** The second implies the first; the first does not imply the second.

> **This distinction shows up constantly in computing.** "For every input there's an algorithm that solves it quickly" (trivially true — hardcode the answer) versus "there's an algorithm that solves every input quickly" (the actual question). **Getting the quantifier order wrong turns a hard claim into a vacuous one.**
>
> It's also exactly the difference between $\epsilon$-$\delta$ definitions in analysis, and between "eventually consistent" and "always consistent" in [[architecture/04-distributed-systems/04-consistency-models|distributed systems]].

### Negating quantifiers

**The rule you'll use most**, and it's De Morgan generalised:

$$\neg\forall x\, P(x) \equiv \exists x\, \neg P(x)$$
$$\neg\exists x\, P(x) \equiv \forall x\, \neg P(x)$$

**"Not everything is $P$" means "something is not $P$".** To disprove a universal claim, produce **one counterexample**. To disprove an existential claim, you must show *nothing* works — much harder.

**This asymmetry is why bugs are easy to demonstrate and correctness is hard to establish.** A test is a search for a counterexample to "the code is always right".

**Mechanically:** to negate, walk inward flipping every quantifier and negating the body.

$$\neg\left[\forall x\,\exists y\, (x < y)\right] \equiv \exists x\,\forall y\, (x \geq y)$$

## Seeing why quantifier order matters
<!-- bite: 4f0f727f-d1c6-460a-bcbb-b04839d4e5a6 -->

![Quantifier order matters. Left, for every x there is a y: Ada loves Bola, Bola loves Chi, Chi loves Ada, so everyone loves someone, but different people. Right, there is a y for every x: all three arrows point at one person, Chi, who is loved by everyone](../images/sweep-logic-quantifier-order.svg)

Both pictures have three arrows, one from each person. On the left each arrow can go to a different person, so everyone loves someone. On the right all arrows must go to the same person, so one person is loved by all. The right-hand picture is a special case of the left, which is why the second statement implies the first but not the other way round.

## Arguments and validity
<!-- bite: e235ff2a-6116-47ee-bbb1-106200ff0bd9 -->

An **argument** is premises plus a conclusion. It's **valid** if the conclusion follows necessarily — whenever the premises are all true, the conclusion must be.

> **Validity is about form, not truth.** A valid argument from false premises can reach a false conclusion. A **sound** argument is valid *and* has true premises — that's what you actually want.

**The rules of inference**, which are just named valid patterns:

| Name | From | Conclude |
|---|---|---|
| **Modus ponens** | $p \to q$, $p$ | $q$ |
| **Modus tollens** | $p \to q$, $\neg q$ | $\neg p$ |
| **Hypothetical syllogism** | $p\to q$, $q\to r$ | $p \to r$ |
| **Disjunctive syllogism** | $p \vee q$, $\neg p$ | $q$ |

**And the two invalid patterns that look valid** — worth being able to name, because they're the errors people actually make:

**Affirming the consequent:** from $p \to q$ and $q$, concluding $p$. *Invalid.* "The tests pass, therefore the code is correct" — tests passing is a consequence of correctness, not evidence sufficient for it.

**Denying the antecedent:** from $p \to q$ and $\neg p$, concluding $\neg q$. *Invalid.* "We didn't deploy, so it can't be our fault."

**Both are the converse/inverse confusion from earlier, in argument form.** Recognising them is one of the more directly useful things in this note.

## Where logic shows up in computing
<!-- bite: a6bc0cb4-eefa-4c20-8f16-1589b182fc6c -->

**Boolean expressions** — directly, and De Morgan is how you simplify them.

**Digital circuits** — AND/OR/NOT gates *are* the connectives in silicon. Circuit minimisation is logical simplification. → [[hardware/02-digital-and-analog|Digital and Analog]]

**Type systems** — the **Curry–Howard correspondence** says *propositions are types and proofs are programs*. A function of type `A → B` is a proof that $A$ implies $B$. This isn't an analogy; it's an isomorphism, and it's the foundation of proof assistants like Coq, Lean and Agda. → [[compilers/05-type-systems-and-checking|Type Systems]]

**SQL `WHERE` clauses** — predicate logic, and `NULL` introduces a genuine third truth value, which is why `NULL = NULL` is neither true nor false and catches people out. → [[databases/database-design-reference|Databases]]

**Formal verification** — TLA+, model checkers, SMT solvers. Specifying "this can never happen" precisely enough to check exhaustively. → [[architecture/04-distributed-systems/15-testing-distributed-systems|Testing Distributed Systems]]

**Preconditions, postconditions, invariants** — design by contract is applied predicate logic.

---

## Related
<!-- bite: 1a4eea06-da05-4cb2-97a7-168a7e062605 -->
- [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]] — using this to establish things
- [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]] — the objects logic talks about
- [[theory-of-computation/07-complexity-classes|Complexity Classes]] — where SAT becomes central
- [[mathematics/02-discrete-math/index|Discrete maths map]]

## About this lesson
<!-- bite: 8ca962c8-eefd-423e-b37d-7c62425b31ee -->

**Level:** Beginner. **Covers:** Propositions, predicates, quantifiers, and the difference between an argument that's valid and one that's merely persuasive.
