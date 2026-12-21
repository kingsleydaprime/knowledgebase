---
id: 2ee0ffe2-c21a-4b8e-ab37-55345a0991dd
---

# Why Discrete Math

**Discrete maths is the maths of separate, countable things, such as true-or-false statements, whole numbers, sets and networks, rather than smooth quantities.**

## What discrete maths is
<!-- bite: 0260273d-7a3f-4190-aa5a-87b9180ca9d9 -->

Why does a programmer need it? Computers work in separate steps on separate values, so the maths underneath them is about counting, logic and structure, not smooth curves.

## Continuous vs discrete
<!-- bite: 74170b43-78c9-4302-8b77-d56606a48cfd -->

**Continuous mathematics** — calculus, analysis, differential equations — studies things that vary smoothly. Between any two real numbers there's another. Rates of change, limits, areas under curves.

**Discrete mathematics** studies things that come in separate, countable pieces. Integers, graphs, sets, logical propositions, finite structures. **No limits, no infinitesimals, no smoothness.**

> **Computers are discrete machines.** Finite memory, integer arithmetic, a finite instruction set, a countable number of states. **So the maths that describes them is discrete maths** — which is why this is the mathematics requirement in a CS degree while engineering degrees get calculus.

## Seeing continuous against discrete
<!-- bite: 2aaf5043-5b9f-4e6e-a203-d1f1e61079e1 -->

![Continuous against discrete. Left: a smooth curve, where between any two points there is always another. Right: separate, countable points at 0, 1, 2, … 8 with nothing in between, the way a computer stores values](../images/sweep-discrete-vs-continuous.svg)

On the left, between any two points on the curve there is always another one: that is continuous. On the right there are only separate points, with nothing in between: that is discrete. A computer stores values like the right-hand picture, which is why its maths is discrete maths.

## Where it's already showing up
<!-- bite: 15859c87-6a9d-4e98-84bc-bea203e08105 -->

The honest pitch for this domain: **you have been using it for years without the vocabulary.**

| You already do | It's really |
|---|---|
| `if (a && !b \|\| c)` | propositional logic → [[mathematics/02-discrete-math/02-logic\|02]] |
| Reasoning about a loop invariant | induction → [[mathematics/02-discrete-math/05-induction-and-recursion\|05]] |
| A hash set, a SQL `JOIN`, a `UNIQUE` constraint | set theory → [[mathematics/02-discrete-math/04-sets-relations-and-functions\|04]] |
| Big-O analysis | asymptotics and recurrences → [[mathematics/02-discrete-math/05-induction-and-recursion\|05]] |
| A dependency graph, a router table, a social graph | graph theory → [[mathematics/02-discrete-math/07-graph-theory\|07]] |
| "How many combinations does this password have?" | combinatorics → [[mathematics/02-discrete-math/06-combinatorics-and-counting\|06]] |
| RSA, Diffie–Hellman, a hash function | number theory → [[mathematics/02-discrete-math/08-number-theory-and-modular-arithmetic\|08]] |
| A type checker rejecting your program | logic, again |
| Normalising a database schema | relations, literally — that's where "relational" comes from |

**None of that is a stretched analogy.** A SQL `JOIN` *is* a relational operation in the mathematical sense. A relational database is named after the mathematical object.

## What this actually buys you
<!-- bite: 774b3b5f-77a8-47e2-8cf5-daf06ef5ca4d -->

Being honest about the payoff, because "it's foundational" is not an argument.

**1. You can prove things instead of testing them.**

Tests sample the input space. **A proof covers all of it.** For most application code, tests are the right tool — but for a concurrency primitive, a consensus protocol, or a cryptographic construction, "we tested it a lot" is not good enough. [[architecture/04-distributed-systems/02-theoretical-limits|The distributed-systems impossibility results]] are proofs, and no amount of testing would have found them.

**2. You recognise the shape of a problem.**

"This is a graph reachability problem." "This is a bipartite matching." "This is the pigeonhole principle." **Recognising the shape lets you use a known solution instead of inventing a worse one**, and it's the difference between a hard problem and a solved one you didn't recognise.

**3. You can read the literature.**

Papers in algorithms, cryptography, databases, PL and distributed systems are written in this notation. Without it, the field's accumulated knowledge is behind a wall. → [[research/02-reading-papers|Reading Papers]]

**4. You know when something is impossible.**

**This is the most practically valuable one.** Knowing that a problem is NP-complete stops you looking for an efficient exact algorithm and starts you looking for an approximation. Knowing the halting problem is undecidable tells you why your linter can't catch everything. → [[theory-of-computation/index|Theory of Computation]]

> **The counter-argument, stated fairly:** most working programmers never explicitly use any of this and ship fine software. That's true. **The claim isn't that you can't work without it — it's that certain classes of problem are opaque without it**, and you won't know which ones you're missing.

## The pieces
<!-- bite: 213215ca-87ee-40eb-8982-3eb298cb4a52 -->

**Logic** — how to state things precisely and reason validly. The foundation everything else sits on. → [[mathematics/02-discrete-math/02-logic|02]]

**Proof** — how to establish that something is true for all cases. Direct, contradiction, contraposition, induction. → [[mathematics/02-discrete-math/03-proof-techniques|03]]

**Sets, relations, functions** — the vocabulary for describing structure. → [[mathematics/02-discrete-math/04-sets-relations-and-functions|04]]

**Induction and recursion** — the two faces of one idea, and the bridge between defining a structure and proving things about it. → [[mathematics/02-discrete-math/05-induction-and-recursion|05]]

**Combinatorics** — counting without enumerating. → [[mathematics/02-discrete-math/06-combinatorics-and-counting|06]]

**Graph theory** — the single most reusable modelling tool in the subject. → [[mathematics/02-discrete-math/07-graph-theory|07]]

**Number theory** — divisibility, primes, modular arithmetic. Pure mathematics until 1977, then the basis of all public-key cryptography. → [[mathematics/02-discrete-math/08-number-theory-and-modular-arithmetic|08]]

## A worked taste
<!-- bite: 94ed6ae5-9929-41e6-9436-3f22b3201ce3 -->

To show what "recognising the shape" means, three problems that look unrelated and aren't.

**"In any group of 367 people, two share a birthday."**

Obvious. 367 people, 366 possible birthdays, so two must collide. **That's the pigeonhole principle**, and stated generally it proves things that aren't obvious at all — that lossless compression cannot shrink every input, for instance. → [[mathematics/02-discrete-math/06-combinatorics-and-counting|06]]

**"Can this build succeed?"**

A build system has tasks with dependencies. **That's a directed graph**, and "can it succeed" means "is it acyclic". The build order is a topological sort. → [[01-topological-sort|Topological Sort]]

**"Is this program correct?"**

For a loop, you find a property true before it starts, preserved by each iteration, and implying what you want at the end. **That's induction**, dressed as a loop invariant — and it's how you'd argue that binary search is correct rather than testing it on a few arrays.

**Same three tools, over and over.** The subject is small; the applications aren't.

## Reading this track
<!-- bite: 84089dfa-01ee-4a33-b4a1-57468cc3e546 -->

**02–05 are the core and build in order.** Logic gives you the language, proof gives you the method, sets give you the objects, induction ties them together.

**06–08 are the applications.** Combinatorics, graphs, and number theory can be read in any order once you have 02–05.

**Prerequisites:** none beyond high-school algebra. **This is genuinely the ground floor** — which is why it's the first-year course, and why it's a reasonable entry point even if the rest of the vault's maths (linear algebra, calculus) is unfamiliar.

**What this track is not:** a problem set. Discrete maths is learned by *doing proofs*, and reading proofs is to writing them what reading code is to writing it. The honest note in [[mathematics/02-discrete-math/index|the README]] says more.

---

## Related
<!-- bite: 208ce2ce-d242-40c1-90ed-9e32e918f26a -->
- [[mathematics/02-discrete-math/02-logic|Logic]] — the next note, and the foundation
- [[theory-of-computation/index|Theory of Computation]] — where this leads directly
- [[dsa/index|Data Structures & Algorithms]] — where it's already being applied
- [[mathematics/02-discrete-math/index|Discrete maths map]]

## About this lesson
<!-- bite: 4b2b8272-1f86-42e2-b791-21fac9ace60a -->

**Level:** Beginner. **Covers:** The mathematics of things you can count, and why it's the one maths course that turns out to be load-bearing for programmers.
