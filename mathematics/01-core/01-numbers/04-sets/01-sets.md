---
id: 455a0619-61bd-4156-8623-239876df47bf
---

# 2. SETS

**A set is a collection of different things, with no repeats, like the students in a class or the contacts in your phone.**

## Before you start
<!-- bite: 6cb2467c-9b14-4a49-b617-4d7014b3656a -->

- You know what a number system is — [[01-number-systems|numbers]].

**What you will be able to do after this lesson:**

1. Use set notation for membership, subset, union, intersection and complement.
2. Draw and read a Venn diagram for up to three sets.
3. Apply the inclusion-exclusion principle to a counting problem.
4. Explain why sets underpin databases, type systems and search.

**Study route:** read the lesson, then attempt every problem before opening the answers.

---

Now let's introduce another fundamental mathematical idea.

A **set** is simply a collection of distinct objects.

For example:

$$
A=\{1,2,3,4,5\}
$$

We say:

> 3 belongs to set $A$.

Written:

$$
3\in A
$$

But:

$$
7\notin A
$$

A set can contain numbers:

$$
A=\{1,2,3\}
$$

letters:

$$
B=\{a,b,c\}
$$

or even objects:

$$
C=\{\text{CPU},\text{RAM},\text{SSD}\}
$$

---

## What a set is
<!-- bite: 21e02b53-fbf3-4582-bc69-8a705414f5ec -->

How do you talk clearly about a group? Sets give us a clear way to talk about groups, what they share and what they don't, and the same idea sits behind database searches and the filters in a shopping app.

## Why are sets important to computing?
<!-- bite: 7c37f408-0a76-48ce-8ae4-5d0bc533140e -->

Because computers constantly deal with **collections of things**.

For example:

```text
Set of valid states
Set of memory addresses
Set of instructions
Set of possible inputs
Set of characters
Set of numbers
```

Later, when we talk about **Boolean logic**, we'll essentially be working with systems containing a very small set of possible states:

$$
\{0,1\}
$$

That's where our earlier transistor discussion starts connecting back to mathematics.

---

## Seeing a Venn diagram
<!-- bite: f04892a4-a07c-49d0-b55a-cc6e28ac9ef4 -->

![A Venn diagram of A = {1, 2, 3, 4, 5} and B = {4, 5, 6, 7} inside U = {1, …, 10}. 4 and 5 are in both, the overlap A ∩ B. 1, 2, 3 are only in A; 6, 7 only in B; 8, 9, 10 are in neither. 3 ∈ A, but 7 ∉ A](../../../images/sweep-sets-venn.svg)

Each circle is a set and the box is everything we are talking about, $U$. A number sits inside a circle when it belongs to that set, so $3 \in A$ but $7 \notin A$. Where the circles overlap are the members of both, $A \cap B = \{4, 5\}$. The numbers outside both circles, 8, 9 and 10, are in neither.

## The four operations
<!-- bite: aceb2e2b-70c3-47d5-818f-d77884bf2ab1 -->

An **operation** takes sets and makes a new one from them. There are four.

| Name | Written | Say it as | What it keeps |
| :--- | :--- | :--- | :--- |
| Union | $A \cup B$ | $A$ or $B$ | everything in $A$, in $B$, or in both |
| Intersection | $A \cap B$ | $A$ and $B$ | only what is in both |
| Difference | $A \setminus B$ | $A$ but not $B$ | what is in $A$ and not in $B$ |
| Complement | $A'$ | not $A$ | everything in $U$ that is not in $A$ |

$U$ is the **universal set**: everything you are talking about. Without it, "not $A$" has no meaning.

![Four Venn diagrams. The shaded parts are the union, the intersection, the difference A but not B, and the complement of A.](../../../images/axs-ops.svg)

## Worked example 1: do all four
<!-- bite: 1dc37aa0-f2db-47ac-8fe7-c5090fcf7c7c -->

Let $U = \{1, 2, \ldots, 12\}$, $A$ = the multiples of 2 and $B$ = the multiples of 3. Find $A \cup B$, $A \cap B$, $A \setminus B$ and $A'$.

List the sets first: $A = \{2, 4, 6, 8, 10, 12\}$ and $B = \{3, 6, 9, 12\}$.

- $A \cup B = \mathbf{\{2, 3, 4, 6, 8, 9, 10, 12\}}$: put them together, and write 6 and 12 once.
- $A \cap B = \mathbf{\{6, 12\}}$: the ones on both lists.
- $A \setminus B = \mathbf{\{2, 4, 8, 10\}}$: start with $A$, and cross out 6 and 12.
- $A' = \mathbf{\{1, 3, 5, 7, 9, 11\}}$: what is left of $U$.

![A Venn diagram of the numbers 1 to 12. 6 and 12 are in the overlap, and 1, 5, 7 and 11 are outside both circles.](../../../images/axs-twelve.svg)

## De Morgan's laws
<!-- bite: 03597afd-19e9-4e40-9389-184303f1edfa -->

> **De Morgan's laws: $(A \cup B)' = A' \cap B'$ and $(A \cap B)' = A' \cup B'$.**

In words: "not in $A$ or $B$" is the same as "not in $A$, **and** not in $B$". If you eat neither rice nor beans, then you don't eat rice and you don't eat beans.

So when a $'$ goes inside the brackets, it lands on each set, and $\cup$ and $\cap$ swap.

## Worked example 2: check De Morgan's law
<!-- bite: b96a9591-446d-4f73-b0c0-acf03ff92d24 -->

Use the sets of worked example 1. The left side: everything outside the union.

$$(A \cup B)' = \{1, 5, 7, 11\}$$

The right side: $A' = \{1, 3, 5, 7, 9, 11\}$ and $B' = \{1, 2, 4, 5, 7, 8, 10, 11\}$. Keep what is on both lists.

$$A' \cap B' = \mathbf{\{1, 5, 7, 11\}}$$

They are the same set. ✓ In the picture above, it is the part outside both circles.

## Counting two sets
<!-- bite: 781d7176-091b-4f87-82e0-2d39ea39c937 -->

$|A|$, or $n(A)$, means **how many** elements $A$ has.

> **Inclusion–exclusion: $|A \cup B| = |A| + |B| - |A \cap B|$.**

If you add $|A|$ and $|B|$, everything in the overlap is counted twice. So take the overlap away once.

## Worked example 3: football and draughts
<!-- bite: a5f670da-ffea-4e5e-a1ca-cfcbdcae6ce3 -->

In a class of 30, 18 play football, 14 play draughts, and 5 play neither. How many play both?

**Knowns:** $|F| = 18$, $|D| = 14$, $|F \cup D| = 30 - 5 = 25$. **Unknown:** $|F \cap D| = ?$

$$\begin{aligned}
|F \cup D| &= |F| + |D| - |F \cap D| &&\text{add } |F \cap D| \text{ to both sides, and take } |F \cup D| \text{ away} \\
|F \cap D| &= |F| + |D| - |F \cup D| &&\text{put the values in} \\
&= 18 + 14 - 25 &&\text{add, then take away} \\
&= \mathbf{7}
\end{aligned}$$

**Check:** football only $11$, both $7$, draughts only $7$, neither $5$. They add up to 30. ✓

![Two circles, football and draughts: 11 only football, 7 both, 7 only draughts and 5 outside.](../../../images/axs-class.svg)

## Counting three sets
<!-- bite: f1558dae-c292-4400-8d1c-e2cdeddcc49d -->

Add the three, take away each overlap of two, and add the middle back:

$$|A \cup B \cup C| = |A| + |B| + |C| - |A \cap B| - |A \cap C| - |B \cap C| + |A \cap B \cap C|$$

The middle was added three times and taken away three times, so it must go back in once.

The easier way is a drawing. **Start in the middle and work outwards.**

## Worked example 4: three sets, from the middle out
<!-- bite: ad6d3060-adcc-46f7-9d75-7a6fdb3337af -->

Of 50 traders, 28 sell rice, 25 beans and 20 garri. 12 sell rice and beans, 10 rice and garri, 9 beans and garri, and 5 sell all three. How many sell none of them?

1. **The middle:** 5.
2. **Overlaps of two only:** rice and beans $12 - 5 = 7$, rice and garri $10 - 5 = 5$, beans and garri $9 - 5 = 4$.
3. **One only:** rice $28 - 7 - 5 - 5 = 11$, beans $25 - 7 - 4 - 5 = 9$, garri $20 - 5 - 4 - 5 = 6$.
4. **Add all seven parts:** $11 + 9 + 6 + 7 + 5 + 4 + 5 = 47$.

So $50 - 47 = \mathbf{3}$ sell none.

**Check by the formula:** $28 + 25 + 20 - 12 - 10 - 9 + 5 = 47$. ✓

![Three circles for rice, beans and garri with the seven parts filled in, 5 in the middle and 3 outside.](../../../images/axs-traders.svg)

## Practice — problems
<!-- bite: cfdeef53-d8a3-4401-9c49-7255e222adcc -->

Attempt all of these before opening the answers.

1. Given $A = \{1,2,3,4,5\}$, $B = \{4,5,6,7\}$, $U = \{1,\ldots,10\}$, find $A \cup B$, $A \cap B$, $A \setminus B$, $A'$, and $(A \cap B)'$.
2. **Inclusion–exclusion.** In a class of 40, 25 study Physics, 20 study Chemistry and 8 study both. How many study neither? Draw the Venn diagram first.
3. **Three sets.** Of 100 people, 60 like tea, 50 like coffee, 40 like juice; 30 like tea and coffee, 20 tea and juice, 15 coffee and juice, and 10 like all three. How many like none?
4. **Why is $|A \cup B| = |A| + |B| - |A \cap B|$ rather than $|A| + |B|$?** Answer in one sentence about double counting.
5. **Where do you already use this?** Name the set operation each of these performs: SQL `UNION`, SQL `INNER JOIN`, Python's `&` on sets, a search query `cats -dogs`.

<details><summary>Answers — open only after an attempt</summary>

1. $A \cup B = \{1,2,3,4,5,6,7\}$; $A \cap B = \{4,5\}$; $A \setminus B = \{1,2,3\}$; $A' = \{6,7,8,9,10\}$; $(A \cap B)' = \{1,2,3,6,7,8,9,10\}$.
2. $|P \cup C| = 25 + 20 - 8 = 37$, so $40 - 37 = \mathbf{3}$ study neither.
3. $|T \cup C \cup J| = 60+50+40-30-20-15+10 = 95$, so $\mathbf{5}$ like none. Note the pattern: add singles, subtract pairs, add back the triple — each region must be counted exactly once.
4. Because elements in both sets are counted once in $|A|$ and again in $|B|$, so the overlap must be subtracted once to leave every element counted exactly once.
5. `UNION` is $\cup$; `INNER JOIN` is $\cap$ on the join key; Python's `&` is $\cap$; `cats -dogs` is set difference $\setminus$.
</details>

## Check your understanding
<!-- bite: c87b9dc5-83fc-4823-b371-892701f9d9a7 -->

1. <!-- q: mcq id="bbdb7d5e" -->
   Which one means "in both sets"?

   - [ ] $A \cup B$
   - [x] $A \cap B$
   - [ ] $A \setminus B$
   - [ ] $A'$

   <details><summary>Answer</summary>

   $\cap$ is the intersection: only what is in $A$ **and** in $B$.

   </details>

2. <!-- q: exact id="95170c9f" answer="{1,2}" accept="{1, 2}|{2,1}|{2, 1}|1,2|1, 2" -->
   Let $A = \{1, 2, 3, 4\}$ and $B = \{3, 4, 5\}$. Find $A \setminus B$.

   <details><summary>Answer</summary>

   Start with $A$ and cross out what is also in $B$: $\{1, 2\}$.

   </details>

3. <!-- q: mcq id="2f218fff" -->
   Which is the same as $(A \cap B)'$?

   - [ ] $A' \cap B'$
   - [ ] $A \cup B$
   - [x] $A' \cup B'$
   - [ ] $A \setminus B$

   <details><summary>Answer</summary>

   De Morgan: the $'$ goes onto each set, and $\cap$ becomes $\cup$.

   </details>

4. <!-- q: exact id="c014cadd" answer="38" -->
   In a street, 26 homes have a borehole, 21 have a tank and 9 have both. How many homes have at least one?

   <details><summary>Answer</summary>

   $26 + 21 - 9 = 38$.

   </details>

## Before moving on
<!-- bite: b8369798-84b4-467f-a14a-6c8ab56dd977 -->

You are done with this lesson when you can, closed-book:

- [ ] Use union, intersection, difference and complement correctly.
- [ ] Draw a three-set Venn diagram and label every region.
- [ ] Apply inclusion–exclusion and explain why the alternating signs appear.
- [ ] Name a computing operation that is each set operation.

**Recap:** A set is an unordered collection with no duplicates, and set notation is the language for saying precisely which things belong. Union, intersection, difference and complement combine sets; Venn diagrams show the regions. Inclusion–exclusion corrects for double counting by adding singles, subtracting pairs and adding back triples, so every element is counted exactly once. Databases, type systems and search queries are all set operations wearing different syntax.

**Next:** [[02-variables|Variables]] — what happens when you stop naming specific numbers and start naming unknown ones.
