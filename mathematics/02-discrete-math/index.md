# Discrete Mathematics

## What discrete mathematics is

**Discrete mathematics is the mathematics of things you can count: logic, proof, sets, induction, counting, graphs and number theory.**

It is the one maths subject that programmers lean on every day, because computers are discrete machines.

> **The pitch:** you have been using all of this for years without the vocabulary. `a && !b` is propositional logic. A loop invariant is induction. A `HashSet` is a set, a database table is a *relation* in the literal mathematical sense, and a dependency graph is a graph. **This track gives names to things you already do**, and the names let you reuse fifty years of results instead of re-deriving them badly.

## Lessons

**02–05 are the core and build in order.** Logic gives the language, proof gives the method, sets give the objects, induction ties them together. **06–08 are applications** and can be read in any order after that.

1. [[mathematics/02-discrete-math/01-why-discrete-math|01 — Why Discrete Math]] — continuous vs discrete, where it's already showing up in your code, and the honest case for and against learning it
2. [[mathematics/02-discrete-math/02-logic|02 — Logic]] — propositions, De Morgan, quantifiers, and **why implication is true when the premise is false**
3. [[mathematics/02-discrete-math/03-proof-techniques|03 — Proof Techniques]] — direct, contrapositive, contradiction, cases, counterexample, and **loop invariants as induction in disguise**
4. [[mathematics/02-discrete-math/04-sets-relations-and-functions|04 — Sets, Relations and Functions]] — the vocabulary of structure, equivalence relations and partial orders, and **why there are more problems than programs**
5. [[mathematics/02-discrete-math/11-axiomatic-set-theory|11 — Axiomatic Set Theory]] — Russell's paradox, the axioms that sets are built from, and **the counting numbers made out of nothing**
6. [[mathematics/02-discrete-math/05-induction-and-recursion|05 — Induction and Recursion]] — weak, strong and structural induction; recurrences and the Master Theorem. **The most important note here**
7. [[mathematics/02-discrete-math/12-ordinals-and-transfinite-induction|12 — Ordinals and Transfinite Induction]] — $\omega$, successors and limits, why $1 + \omega \neq \omega + 1$, and induction with a third case
8. [[mathematics/02-discrete-math/06-combinatorics-and-counting|06 — Combinatorics and Counting]] — permutations, combinations, pigeonhole, and **the birthday bound that halves your hash's security**
9. [[mathematics/02-discrete-math/07-graph-theory|07 — Graph Theory]] — the most reusable modelling tool in the subject, and **why "shortest path" is easy while "longest path" is NP-hard**
10. [[mathematics/02-discrete-math/08-number-theory-and-modular-arithmetic|08 — Number Theory and Modular Arithmetic]] — GCD, primes, modular exponentiation, and **RSA stated completely in eight lines**

## The things worth carrying

1. **$p \to q$ is equivalent to its contrapositive, not its converse.** Confusing a statement with its converse is the most common reasoning error there is → [[mathematics/02-discrete-math/02-logic|02]]
2. **Quantifier order changes the claim.** "For every input there's a fast algorithm" and "there's an algorithm fast on every input" are different questions → [[mathematics/02-discrete-math/02-logic|02]]
3. **Disproving $\forall$ takes one counterexample; proving it takes an argument.** That asymmetry is why finding a bug is easy and proving correctness is hard → [[mathematics/02-discrete-math/03-proof-techniques|03]]
4. **A loop invariant is an inductive proof.** If you can't name the quantity that decreases, you may not have termination → [[mathematics/02-discrete-math/05-induction-and-recursion|05]]
5. **There are more problems than programs** — programs are countable, functions aren't. Undecidability stops being surprising → [[mathematics/02-discrete-math/04-sets-relations-and-functions|04]]
6. **Pigeonhole proves that lossless compression can't shrink every input** and that hash collisions are guaranteed. Both in one line → [[mathematics/02-discrete-math/06-combinatorics-and-counting|06]]
7. **An $n$-bit hash gives $n/2$ bits of collision resistance.** The birthday bound is why SHA-1 fell → [[mathematics/02-discrete-math/06-combinatorics-and-counting|06]]
8. **"Is this a graph problem?" is one of the highest-value questions in problem solving.** The answer is yes more often than expected → [[mathematics/02-discrete-math/07-graph-theory|07]]
9. **Primality testing is easy; factoring is hard.** That single gap is the foundation of RSA — and it's conjectured, not proved → [[mathematics/02-discrete-math/08-number-theory-and-modular-arithmetic|08]]

## Where this connects

| | |
|---|---|
| [[theory-of-computation/index\|theory of computation]] | **The direct sequel.** Countability, proof and logic are its prerequisites |
| [[dsa/index\|DSA]] | Recurrences give the complexities; graph theory gives the algorithms |
| [[cybersecurity/05-cryptography/index\|cryptography]] | Number theory, and the birthday bound on key sizes |
| [[compilers/05-type-systems-and-checking\|type systems]] | Curry–Howard: propositions are types, proofs are programs |
| [[databases/database-design-reference\|databases]] | The relational model is relations, literally |
| [[architecture/04-distributed-systems/03-time-and-ordering\|distributed systems]] | Happens-before is a partial order; quorums are a counting argument |

## Practise the proofs

**Discrete maths is learned by doing proofs.** Reading a proof is to writing one what reading code is to writing it — you follow along, it all seems reasonable, and then a blank page defeats you. **The lessons show worked proofs; the practice exercises (09) and the list below make you write your own.**

All of it needs only paper or a laptop:

- **Prove the things stated here without looking.** The sum formula, $\sqrt2$ irrational, the handshake lemma. An hour with paper
- **Verify a loop invariant** on real code you've written — binary search, or a partition step. Then check it actually holds by instrumenting it
- **[Project Euler](https://projecteuler.net)** for the number theory and combinatorics, since the answers are checkable
- **A proof assistant** — Lean's *Natural Number Game* is genuinely the best entry point available, and it will not let you skip a step
- **The books:** Rosen (standard, exhaustive), Lehman/Leighton/Meyer's *Mathematics for Computer Science* (MIT 6.042, free, better written), Velleman's *How to Prove It* (the one that actually teaches proof)

**Not covered here:** generating functions, deeper probability (it's in [[machine-learning/04-probability-and-statistics/index|the ML maths notes]]), lattices and order theory in depth, formal proof systems and natural deduction, and any treatment of Boolean algebra as circuit minimisation.

→ [[PRIMETECHIE|Reading is not a rank.]]

## Practice

- [[mathematics/02-discrete-math/09-practice-exercises|Practice Exercises]] — sixteen problems, mostly with paper — including the horses proof, a loop invariant on real code, and RSA by hand
- [[mathematics/02-discrete-math/10-practice-exercises-solutions|Solutions]] — worked answers, **after you've tried**

## About this subject

- **Level:** beginner to intermediate. Lessons 01–02 are for beginners; induction (05) onwards is intermediate.
- **Sources:** Rosen's *Discrete Mathematics and Its Applications*, Lehman, Leighton and Meyer's *Mathematics for Computer Science*, and Velleman's *How to Prove It*.

## Related
- [[theory-of-computation/index|Theory of Computation]] — the direct continuation
- [[dsa/index|Data Structures & Algorithms]] — where this is already applied
- [[computer-architecture/index|Computer Architecture]] — logic turned into circuits
