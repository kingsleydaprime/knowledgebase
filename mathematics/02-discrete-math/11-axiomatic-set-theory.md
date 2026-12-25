---
id: cb4731f2-8832-430b-9942-98954ae849a9
---

# Axiomatic Set Theory

**Axiomatic set theory builds all sets from a short list of rules, because "any collection you can describe" turned out to be too free.**

## Before you start
<!-- bite: 2e676da4-b6f6-4588-912e-da4c2fbd9afe -->

- You know sets, elements, subsets, unions and intersections: [[mathematics/01-core/01-numbers/04-sets/01-sets|Sets]].
- You know the power set and pairs: [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]].

**What you will be able to do after this lesson:**

1. Explain Russell's paradox.
2. Say what an axiom is, and what the main axioms of set theory say.
3. Build new sets from old ones, naming the axiom for each step.
4. Prove small facts from the axioms.

## The barber who can't exist
<!-- bite: 1c602f3b-2a1f-44be-a978-b4f46247f2c0 -->

In a village, the barber shaves exactly those men who don't shave themselves. The barber is a man of the village. Does he shave himself?

- If he does, then he is a man who shaves himself, so the barber doesn't shave him.
- If he doesn't, then he is a man who doesn't shave himself, so the barber shaves him.

Each answer proves the other. So there is no such barber. The description sounds fine, but nothing can fit it.

![Two boxes, "he shaves himself" and "he doesn't", with arrows that send each to the other.](../images/axs-barber.svg)

## Russell's paradox
<!-- bite: 063945fa-73c3-44ba-8f58-50c101c10e03 -->

At first people thought: describe any property, and there is a set of all things that have it. In 1901 Bertrand Russell tried this one:

$$R = \{x \mid x \notin x\}$$

$\notin$ means "is not an element of". So $R$ would be the set of all sets that don't contain themselves.

> **Russell's paradox: if $R$ is the set of all sets that are not elements of themselves, then $R \in R$ exactly when $R \notin R$, which is impossible.**

A **paradox** is a statement that defeats itself. It is the barber again. So we can't let every description make a set. We need rules.

## What an axiom is
<!-- bite: 9852ea2f-a3d1-43cb-9d70-1e7d95c476e1 -->

> **An axiom is a statement that we agree to accept without proof, and from which we prove everything else.**

It is like the rules of a game of Ayo. You don't prove the rules. You agree on them, and then you find out what can happen.

> **Axiomatic set theory is the study of sets built only from a fixed list of axioms.**

The usual list is called **ZFC**, after Ernst Zermelo and Abraham Fraenkel, with C for the axiom of choice. It has nine or ten axioms, depending on the book. In this theory everything is a set, even the numbers.

## When are two sets the same?
<!-- bite: c152dd87-803b-44d4-bd1c-04bff9af95c1 -->

> **Axiom of extensionality: two sets are equal if they have exactly the same elements.**

So only the members matter. The order doesn't, and repeats don't: $\{1, 2, 3\} = \{3, 1, 2, 2\}$.

To prove $A = B$, show two things: every element of $A$ is in $B$, and every element of $B$ is in $A$.

## The axioms that build
<!-- bite: 717909ed-43ae-4ead-a28a-e5fd4a551ccb -->

| Axiom | What it lets you make |
| :--- | :--- |
| **Empty set** | a set with no elements, $\emptyset$ |
| **Pairing** | from $a$ and $b$, the set $\{a, b\}$ |
| **Union** | from a set of sets, one set with all their elements |
| **Power set** | from $A$, the set $\mathcal P(A)$ of all its subsets |
| **Infinity** | a set that never ends, which holds all the counting numbers |

They are like the first bricks. (Some books leave out the empty set, because it follows from the other axioms.)

![The first few sets, built one from another: the empty set, then the set that holds it, then the set that holds both.](../images/axs-build.svg)

## The axioms that guard
<!-- bite: ce9654f3-c029-4733-8e80-19bb4e321ddd -->

| Axiom | What it says |
| :--- | :--- |
| **Separation** | from a set that you **already have**, you may pick out the elements with a property: $\{x \in A \mid x \text{ has the property}\}$ |
| **Replacement** | if you swap each element of a set for something, the results are a set |
| **Foundation** | every set that isn't empty has an element that shares nothing with it. So no set contains itself |
| **Choice** | from many sets, none empty, you may pick one element each, even with no rule for picking |

**Separation** is the one that stops Russell. You can't write $\{x \mid \ldots\}$ from nowhere. You must start inside a set $A$.

![A big set A with a sieve under it. Only the elements with the property fall into the new set.](../images/axs-sieve.svg)

## Worked example 1: is it the same set?
<!-- bite: c1862ee7-f695-4746-8f82-4a59874bd742 -->

Which of these are equal: $A = \{1, 2\}$, $B = \{2, 1, 1\}$, $C = \{\{1\}, 2\}$, and $D = \{1, 2, \emptyset\}$?

Use extensionality: compare the elements.

- $A$ has 1 and 2. $B$ has 2 and 1. The same elements, so $\mathbf{A = B}$.
- $C$ has 2 and the **set** $\{1\}$. A box with a 1 inside is not a 1. So $C \neq A$.
- $D$ has a third element, the empty set. So $D \neq A$.

![Four bags. A and B hold the same things. C holds a small bag, and D holds an extra empty bag.](../images/axs-ex1.svg)

## Worked example 2: numbers made of nothing
<!-- bite: 132a608e-b49d-40f9-b810-c73469ac46a3 -->

Build 0, 1, 2 and 3 as sets, naming the axioms.

The idea: each number is the set of all the numbers before it.

- $0 = \emptyset$, by the empty set axiom.
- $1 = \{0\} = \{\emptyset\}$, by pairing, with $a = b = \emptyset$.
- $2 = \{0, 1\} = \{\emptyset, \{\emptyset\}\}$, by pairing.
- $3 = \{0, 1, 2\} = 2 \cup \{2\}$, by pairing and then union.

The rule is always: next number $= n \cup \{n\}$. So $3$ has exactly **3** elements, and $2 \in 3$ just means $2 < 3$.

![The numbers 0 to 3 as nested bags, holding 0, 1, 2 and 3 things.](../images/axs-ex2.svg)

## Worked example 3: count a power set
<!-- bite: b87b48b9-8bbe-4d7b-a055-217560ea9d2d -->

Let $A = \{\emptyset, \{\emptyset\}\}$. Find $\mathcal P(A)$. How many elements does $\mathcal P(\mathcal P(A))$ have?

$A$ has 2 elements. For each subset, take the first or not, and take the second or not:

$$\mathcal P(A) = \mathbf{\{\ \emptyset,\ \{\emptyset\},\ \{\{\emptyset\}\},\ \{\emptyset, \{\emptyset\}\}\ \}}$$

That is $2^2 = 4$ elements. The power set of a set with 4 elements has $2^4 = \mathbf{16}$.

![A tree of choices: take or leave the first element, take or leave the second, giving four subsets.](../images/axs-ex3.svg)

## Worked example 4: no set of all sets
<!-- bite: 87019a48-99f6-4f9e-9c12-ee6fa7b2fa53 -->

Prove that there is no set that contains every set.

Suppose there is one, and call it $V$. Separation lets us pick from it:

$$R = \{x \in V \mid x \notin x\}$$

- $R$ is a set, and $V$ contains every set, so $R \in V$.
- Now ask whether $R \in R$. By the way it was picked, $R \in R$ exactly when $R \notin R$.

That is impossible. So our "suppose" was wrong, and **no such $V$ exists**.

This is what became of Russell's paradox. It used to break the theory. Now it is only a proof that one collection is too big to be a set.

![The circle V with R inside it, and the question "is R in R?" that has no answer.](../images/axs-ex4.svg)

## Worked example 5: where does an intersection come from?
<!-- bite: e8fc6770-07a0-42dd-8a17-a03a8394a181 -->

There is no axiom of intersection. Show that $A \cap B$ is a set anyway, and that $A \cap B = B \cap A$.

**It is a set.** Start inside $A$, and use separation with the property "is in $B$":

$$A \cap B = \{x \in A \mid x \in B\}$$

**They are equal.** Take any $x$ in $A \cap B$. Then $x \in A$ and $x \in B$, so $x \in B$ and $x \in A$, so $x \in B \cap A$. The same steps work backwards. Both sets have the same elements, so by **extensionality** they are equal.

![Separation keeps the part of A that is also in B: the overlap of the two circles.](../images/axs-ex5.svg)

## Common pitfalls
<!-- bite: 89fa62e0-a3b4-4c30-9ea6-1cbbde09df08 -->

1. **Mixing $\in$ and $\subseteq$.** $\in$ is "is one of the things in the bag". $\subseteq$ is "all of its things are in the bag". $\emptyset \subseteq A$ always, but $\emptyset \in A$ only if it was put there.
2. **Thinking $\{\emptyset\}$ is empty.** It has one element: an empty bag inside a bag.
3. **Writing $\{x \mid \ldots\}$ with no starting set.** Say which set $x$ comes from.

## Check your understanding
<!-- bite: e2abcdcf-aa55-4a79-9a32-0e5f38d2ec79 -->

1. <!-- q: mcq id="7c39d4ee" -->
   Which axiom says that $\{a, b\} = \{b, a\}$?

   - [ ] Pairing
   - [x] Extensionality
   - [ ] Union
   - [ ] Choice

   <details><summary>Answer</summary>

   Both have the same elements, and extensionality says that this makes them equal.

   </details>

2. <!-- q: mcq id="ec9eecbb" -->
   How does the axiom of separation stop Russell's paradox?

   - [ ] It says that $R$ is empty
   - [ ] It forbids the symbol $\notin$
   - [x] It only lets you pick elements out of a set that you already have
   - [ ] It says that every set contains itself

   <details><summary>Answer</summary>

   $\{x \mid x \notin x\}$ has no starting set, so it isn't allowed. $\{x \in A \mid x \notin x\}$ is allowed, and harmless.

   </details>

3. <!-- q: gap id="783470ab" answers="1|one;8|eight" -->
   The set $\{\emptyset\}$ has ___ element. The power set of a set with 3 elements has ___ elements.

   <details><summary>Answer</summary>

   $\emptyset$ is the one element. $2^3 = 8$.

   </details>

4. <!-- q: open id="6a6e0969" -->
   A library makes a catalogue of all its catalogues that don't list themselves. Should this new catalogue list itself?

   <details><summary>Answer</summary>

   It can't be done. If it lists itself, it is a catalogue that lists itself, so it doesn't belong. If it doesn't, it belongs. It is Russell's paradox with books.

   </details>

## Check your understanding: worked problems
<!-- bite: e1ac438c-5ff5-44b5-8ca6-3527dbb0c2f9 -->

1. <!-- q: open id="d35f390f" -->
   Which of these are true? (i) $\emptyset \in \{\emptyset\}$, (ii) $\emptyset \subseteq \{1, 2\}$, (iii) $\emptyset \in \{1, 2\}$, (iv) $\{1\} \in \{1, 2\}$.

   <details><summary>Answer</summary>

   - (i) **True**: the empty set is the one element.
   - (ii) **True**: the empty set is a subset of every set.
   - (iii) **False**: the elements are only 1 and 2.
   - (iv) **False**: 1 is an element, but the set $\{1\}$ is not.

   </details>

2. <!-- q: open id="3d358360" -->
   Write 4 as a set, in terms of 0, 1, 2 and 3. How many elements does it have, and which axioms build it from 3?

   <details><summary>Answer</summary>

   $4 = 3 \cup \{3\} = \mathbf{\{0, 1, 2, 3\}}$, with **4 elements**. Pairing makes $\{3\}$ and then $\{3, \{3\}\}$, and union joins what is inside.

   </details>

3. <!-- q: open id="5cd3507d" -->
   Find $\mathcal P(\emptyset)$ and $\mathcal P(\mathcal P(\emptyset))$.

   <details><summary>Answer</summary>

   The only subset of $\emptyset$ is itself, so $\mathcal P(\emptyset) = \mathbf{\{\emptyset\}}$, with 1 element. Then $\mathcal P(\{\emptyset\}) = \mathbf{\{\emptyset, \{\emptyset\}\}}$, with 2.

   </details>

4. <!-- q: open id="9b30c947" -->
   Show that $A \setminus B$ (the elements of $A$ that are not in $B$) is a set.

   <details><summary>Answer</summary>

   Start inside $A$ and use **separation** with the property "is not in $B$": $A \setminus B = \{x \in A \mid x \notin B\}$.

   </details>

5. <!-- q: open id="5ce6021d" -->
   Prove from extensionality that there is only one empty set.

   <details><summary>Answer</summary>

   Suppose $E$ and $F$ are both empty. Every element of $E$ is in $F$, because $E$ has none to break the rule, and the same the other way. So they have the same elements, and by extensionality $\mathbf{E = F}$.

   </details>

## Flashcards
<!-- bite: 49dc4524-5257-4e86-9a71-9fe1ffb47892 -->

1. <!-- card: id="0532d719" --> What is an axiom?

   <details><summary>Answer</summary>

   A statement that we agree to accept without proof, and from which we prove everything else.

   </details>

2. <!-- card: id="4731cf2f" --> State Russell's paradox.

   <details><summary>Answer</summary>

   The set of all sets that are not elements of themselves would contain itself exactly when it doesn't.

   </details>

3. <!-- card: id="9142f2ad" --> What does the axiom of extensionality say?

   <details><summary>Answer</summary>

   Two sets are equal if they have exactly the same elements.

   </details>

4. <!-- card: id="71dac982" --> What does the axiom of separation say?

   <details><summary>Answer</summary>

   From a set that you already have, you may pick out the elements with a given property.

   </details>

5. <!-- card: id="09e6457c" --> What does the axiom of foundation rule out?

   <details><summary>Answer</summary>

   A set that contains itself.

   </details>

6. <!-- card: id="1cfd2025" --> What does ZFC stand for?

   <details><summary>Answer</summary>

   Zermelo, Fraenkel, and the axiom of Choice.

   </details>

7. <!-- card: id="4d8a44bb" --> How is the number $n + 1$ built as a set?

   <details><summary>Answer</summary>

   $n \cup \{n\}$.

   </details>

## Before moving on
<!-- bite: 2762f0da-8d27-4811-87ce-50d2a895931b -->

You are done when you can, with the lesson closed:

- [ ] Tell Russell's paradox with the barber.
- [ ] Name the axiom that makes two sets equal, and the one that stops the paradox.
- [ ] Build 3 out of the empty set.

The numbers grew one from another: each is $n \cup \{n\}$. If something is true for 0, and always passes from one number to the next, is it true for all of them? **Next:** [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]].

## Related
<!-- bite: db08b748-55a5-4139-92a7-f8898cd29d5c -->

- [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]]: power sets, relations, and infinite sets of different sizes
- [[mathematics/02-discrete-math/02-logic|Logic]]: "exactly when", and proof by contradiction

## About this lesson
<!-- bite: 9115cdb9-2723-4c23-89d9-78cc2879554a -->

**Level:** Foundation. **Covers:** Russell's paradox, what an axiom is, the axioms of ZFC in plain words, building numbers and new sets, and short proofs from the axioms. The sets are built and compared by program, and every picture drawn, by `scripts/diagrams/axioms_132.py`.
