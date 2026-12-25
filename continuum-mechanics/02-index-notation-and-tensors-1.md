---
id: c7c3b2d3-fce5-4f0f-a0dd-ad87e6b2efbb
---

# Index Notation and Tensors 1: The Notation

**Index notation is a short way of writing equations that involve many numbers at once, using small letters under the symbols to say which numbers go together.**

## Before you start
<!-- bite: 07fe6ad9-7a8c-5c8d-9cc3-72f2b6ff179e -->

You should have read [[continuum-mechanics/01-what-continuum-mechanics-is|01 — What Continuum Mechanics Is]]. You need to add vectors and multiply a matrix by a column.

This is part 1 of 3. After it you will be able to:

1. test whether vectors are linearly independent;
2. read an index equation, and say how many equations it stands for;
3. use the summation convention without breaking its rules;
4. use the Kronecker delta and the Levi-Civita symbol.

## What index notation and tensors are
<!-- bite: af4ae294-9b31-4ca2-a729-ecad56ded756 -->

Why write equations with little letters under the symbols? Because some quantities need a whole table of numbers.

> **Index notation writes a vector or tensor through its components, with subscripts that run over 1, 2 and 3. A tensor is a quantity whose components change by a fixed rule when the axes are turned.**

The push and pull inside a loaded bridge is a tensor. Index notation lets you write an equation about it in one short line. This part teaches the notation, [[continuum-mechanics/02-index-notation-and-tensors-2|part 2]] multiplies vectors with it, and [[continuum-mechanics/02-index-notation-and-tensors-3|part 3]] is about tensors.

## Think of it like this
<!-- bite: 55030069-a399-53b1-911f-399f252c5bc4 -->

"Go 3 blocks east and 2 blocks north." That sentence has two kinds of thing in it: **directions** (east, north) and **how far** along each one (3, 2). Every vector works like that.

![An arrow from home to a shop. Go 3 steps east and 2 steps north. The arrow is 3 times the east step plus 2 times the north step, so its components are 3 and 2](images/ce-directions.svg)

Where it stops matching: streets run only two ways, and are fixed. In this subject there are three directions, and you may turn them however you like.

## Why index notation
<!-- bite: 73821156-68de-4510-ba75-a4ad0349e7ff -->

Vector notation runs out. You can write $\mathbf{a} \cdot \mathbf{b}$ and $\mathbf{a} \times \mathbf{b}$, but what symbol joins the 81 stiffness numbers of a material to its 9 strains?

Index notation writes the components and lets a few rules do the work:

$$\mathbf{a} \cdot \mathbf{b} = a_i b_i \qquad\qquad \sigma_{ij} = C_{ijkl}\,\varepsilon_{kl}$$

The second one is the general form of Hooke's law. You can also write it $\boldsymbol\sigma = \mathbb{C} : \boldsymbol\varepsilon$, but that hides which index pairs with which, and you need the pairing as soon as you work with it.

Stress, strain, the deformation gradient, the stiffness of a material: all are tensors. So this is the language of the whole course.

## Vectors, bases and linear independence
<!-- bite: b0e25094-03ab-4d30-a370-d59c1ea365d8 -->

A vector is an arrow. It has a length and a direction, and it is there whether or not you draw axes. Once you **do** choose axes, you can describe it as a recipe:

$$\mathbf{f} = \alpha\,\mathbf{i} + \beta\,\mathbf{j} + \gamma\,\mathbf{k}$$

1. The unit vectors $\mathbf{i}, \mathbf{j}, \mathbf{k}$ are the **basis**: the directions.
2. The numbers $\alpha, \beta, \gamma$ are the **components**: how far along each one.

This basis is **orthonormal**, which packs two facts into one word. **Ortho**: the basis vectors are at right angles. **Normal**: each has length 1.

Vectors are **linearly independent** when you can't build any one of them out of the others. However much you stretch and add $\mathbf{i}$ and $\mathbf{j}$, you never get $\mathbf{k}$. Put exactly, the only way to make

$$c_1\mathbf{v}_1 + c_2\mathbf{v}_2 + c_3\mathbf{v}_3 = \mathbf{0}$$

is to set every $c$ to zero. If other values of $c$ work too, the vectors are **dependent**.

## Independence and dimension
<!-- bite: 4da168be-3065-5ac3-8713-1ca265a184b0 -->

1. $(1, 0)$ and $(0, 1)$ are independent. Neither is a stretched copy of the other.
2. $(1, 2)$ and $(2, 4)$ are dependent. The second is twice the first, so both lie on one line.
3. **Any three vectors in a plane are dependent.** A plane has room for only two independent directions.

![Left: (1, 0) and (0, 1) point in different directions, so together they reach the whole plane. Right: (1, 2) and (2, 4) lie on one line, so they can never leave it](images/ce-independent.svg)

That last one gives us a definition. **The dimension of a space is the largest number of linearly independent vectors it can hold**: 1 for a line, 2 for a plane, 3 for ordinary space.

A **basis** is any independent set of that size. Every vector in the space is then a sum of basis vectors in exactly one way.

## Worked example 1: independent or not?
<!-- bite: da849b40-5718-551c-ace1-c0e95e340bb3 -->

**What we know:** $\mathbf{v}_1 = (1, 1, 0)$, $\mathbf{v}_2 = (0, 1, 1)$ and $\mathbf{v}_3 = (1, 0, 1)$. Are they independent?

**What we want:** $c_1,\ c_2,\ c_3 = ?$

Set $c_1\mathbf{v}_1 + c_2\mathbf{v}_2 + c_3\mathbf{v}_3 = \mathbf{0}$ and write one line for each component:

1. First component: $c_1 + c_3 = 0$, so $c_3 = -c_1$.
2. Second component: $c_1 + c_2 = 0$, so $c_2 = -c_1$.
3. Third component:

$$\begin{aligned}
c_2 + c_3 &= 0 &&\text{put $-c_1$ in for both} \\
-c_1 - c_1 &= 0 &&\text{collect} \\
-2c_1 &= 0 &&\text{divide both sides by $-2$} \\
c_1 &= \mathbf{0}
\end{aligned}$$

Then $c_2$ and $c_3$ are zero too. Only zeros work, so the three vectors **are independent** and can serve as a basis.

## Renaming the basis
<!-- bite: 23b34ecf-539a-552e-8da9-a131b812805e -->

Now change the names. Call the basis vectors $\mathbf{e}_1, \mathbf{e}_2, \mathbf{e}_3$ and the components $a_1, a_2, a_3$:

$$\mathbf{f} = a_1\mathbf{e}_1 + a_2\mathbf{e}_2 + a_3\mathbf{e}_3 = \sum_{i=1}^{3} a_i\,\mathbf{e}_i$$

The letter says **what kind** of thing it is, and the number says **which one**. That gives **parsimony**: the same thing said with fewer symbols.

1. **Fewer letters.** Six before, two now: $a$ and $\mathbf{e}$.
2. **It grows easily.** In 10 dimensions you still need only two.
3. **It works for any basis**, also after you turn the axes.

A matrix times a vector looks like this in the same style:

$$y_i = \sum_{j=1}^{3} a_{ij}\,x_j, \qquad i = 1, 2, 3$$

"For each $i$, add up $a_{ij}x_j$ over $j$." It is three equations; the first is $y_1 = a_{11}x_1 + a_{12}x_2 + a_{13}x_3$. The left side is $y_i$ and not $y_{ij}$, because $j$ has been added away.

**From here on the basis is always orthonormal.** The shortcuts below need it.

## The summation convention
<!-- bite: e2660bc7-1eaa-499e-bdad-7324b05424dc -->

Look at the sums above. The index being added always appears **twice** in its term. Einstein noticed, and dropped the $\sum$ sign.

> **An index that appears twice in one term is summed over 1, 2 and 3.**

$$a_i b_i \equiv \sum_{i=1}^{3} a_i b_i = a_1b_1 + a_2b_2 + a_3b_3$$

So $\mathbf{f} = a_i\mathbf{e}_i$ and $y_i = a_{ij}x_j$. Every text in this field assumes it, mostly without saying so.

A **term** is a piece between $+$, $-$ or $=$ signs:

1. $a_{ij}x_j$ is one term. $j$ appears twice, so it is summed.
2. $a_i b_i + c_i d_i$ is two terms, and each is its own sum.
3. $a_i + b_i$ is two terms with $i$ **once** in each. No sum.

## Two kinds of index, three rules
<!-- bite: 0f857d4d-bd08-5f2f-9710-b83bc361db1c -->

1. **Dummy index:** repeated in a term, so summed over. Its name doesn't matter: $a_i b_i = a_k b_k$.
2. **Free index:** appears once in a term. It stands for 1, 2 or 3 in turn.

In $c_i = A_{ij} b_j$, $j$ is a dummy and $i$ is free. It is three equations, one for each $i$.

The rules that catch mistakes:

1. **Free indices match on both sides.** $c_i = A_{ij}b_j$ is right. $c_i = A_{ij}b_i$ is wrong: on the right $i$ is summed and $j$ is left free.
2. **No index appears more than twice in a term.** $a_i b_i c_i$ means nothing.
3. **Rename a dummy whenever you like**, but never to a letter already in the term.

> **Checking the indices is like checking units.** If the free indices don't match, the equation is wrong, and you didn't need any physics to see it.

## How to read an index equation
<!-- bite: 632a11b5-e766-578c-aaf2-d4fd721577ee -->

Take $a_{ij}\,a_{jk} = b_{ik}$ and read it in three steps:

1. **Find the repeated index.** $j$ appears twice, so add over $j$.
2. **Find the free ones.** $i$ and $k$ appear once on each side. They match.
3. **Count.** Two free indices give $3 \times 3 = 9$ equations.

One of the nine, for $i = 1$ and $k = 2$:

$$b_{12} = a_{11}a_{12} + a_{12}a_{22} + a_{13}a_{32}$$

That is row 1 of $\mathbf{A}$ times column 2 of $\mathbf{A}$. So the index equation **is** the matrix equation $\mathbf{A}\mathbf{A} = \mathbf{B}$, written one entry at a time.

**Watch where the dummy sits.** In $a_{ij}a_{jk}$ the two $j$s are next to each other: a plain matrix product. In $a_{ji}a_{jk}$ they are both first, so you add down the columns: that is $\mathbf{A}^\mathsf{T}\mathbf{A}$.

## Worked example 2: one entry with numbers
<!-- bite: 65193cbc-8af0-532a-9ac7-f5cd627ebf62 -->

**What we know:** $\mathbf{A} = \begin{bmatrix} 2 & 0 & 1 \\ 1 & 3 & 0 \\ 0 & 1 & 4 \end{bmatrix}$ and $\mathbf{b} = (1, 2, 3)$. Find $c_2$ from $c_i = A_{ij}b_j$.

**What we want:** $c_2 = ?$

Hold $i$ at 2 and let $j$ run:

$$\begin{aligned}
c_i &= A_{ij}b_j &&\text{put $i = 2$ in} \\
c_2 &= A_{2j}b_j &&\text{write out the sum over $j$} \\
c_2 &= A_{21}b_1 + A_{22}b_2 + A_{23}b_3 &&\text{put the values in} \\
c_2 &= 1 \times 1 + 3 \times 2 + 0 \times 3 &&\text{multiply the first pair} \\
c_2 &= 1 + 3 \times 2 + 0 \times 3 &&\text{multiply the next pair} \\
c_2 &= 1 + 6 + 0 \times 3 &&\text{multiply the last pair} \\
c_2 &= 1 + 6 + 0 &&\text{add the first two} \\
c_2 &= 7 + 0 &&\text{add} \\
c_2 &= \mathbf{7}
\end{aligned}$$

![The table A with rows (2, 0, 1), (1, 3, 0), (0, 1, 4) times the column (1, 2, 3). Row 2 is marked: 1 × 1 + 3 × 2 + 0 × 3 = 7. The answer is (5, 7, 14)](images/ce-matrix-row.svg)

The other two work the same way: $c_1 = 5$ and $c_3 = 14$.

## The Kronecker delta
<!-- bite: a7599ad4-4d79-45b2-8caf-387249361390 -->

Take two vectors from an orthonormal basis and dot them. Two different ones are at right angles, so they give 0. One with itself gives 1. That is nine facts, and the **Kronecker delta** is one name for all of them:

$$\mathbf{e}_i\cdot\mathbf{e}_j = \delta_{ij} = \begin{cases} 1 & i = j \\ 0 & i \neq j \end{cases}$$

Write the nine values in a grid and you have the **identity matrix**. That is all it is.

What is it good for? It **swaps one index for another**:

$$\delta_{ij}\,a_j = a_i$$

To see why, take $i = 2$. The sum is $\delta_{21}a_1 + \delta_{22}a_2 + \delta_{23}a_3$. Only the middle delta is 1, so what is left is $a_2$. The delta removes the sum and puts $i$ where $j$ was. In the same way:

$$\delta_{ij}\,\delta_{jk} = \delta_{ik} \qquad\qquad \delta_{ii} = \delta_{11} + \delta_{22} + \delta_{33} = 3$$

The last one catches everybody once. $i$ is repeated, so it is a sum: 3, not 1.

## The Levi-Civita (alternating) symbol
<!-- bite: a226ab78-3a39-4c41-bea2-2e1bb5c51da8 -->

The delta deals with dot products. For cross products you need a symbol with **three** indices, $\epsilon_{ijk}$, also called the **alternating** or **permutation** symbol:

$$\epsilon_{ijk} = \begin{cases} +1 & (i,j,k) \text{ is a cyclic arrangement of } 1,2,3 \\ -1 & (i,j,k) \text{ is an acyclic (anticyclic) arrangement} \\ 0 & \text{any index repeats} \end{cases}$$

Write 1, 2, 3 round a circle, clockwise:

1. **Cyclic** is reading **with** the arrows: 123, 231, 312. These give $+1$.
2. **Acyclic** is reading **against** them: 132, 321, 213. These give $-1$.
3. **Any repeat** gives 0, such as $\epsilon_{112}$.

It has 27 values and only 6 are not zero. **Swapping any two indices turns the sign round.**

## Seeing the alternating symbol
<!-- bite: b743689b-d452-431b-966a-5b68eea6a61f -->

![The numbers 1, 2 and 3 placed clockwise round a circle with arrows 1 to 2, 2 to 3, 3 to 1. Reading with the arrows (123, 231, 312) gives plus one; against them (132, 321, 213) gives minus one; any repeated index gives zero. Only 6 of the 27 values are non-zero.](images/ssg431-epsilon.svg)

Cover the right side and try one: is $\epsilon_{312}$ plus or minus? Start at 3 and follow the arrows.

## What epsilon does: cross products
<!-- bite: 28bc3b8d-4769-5088-be8d-3200028b50ee -->

Cross two basis vectors of a right-handed basis:

$$\mathbf{e}_1\times\mathbf{e}_2 = \mathbf{e}_3 \qquad \mathbf{e}_2\times\mathbf{e}_1 = -\mathbf{e}_3 \qquad \mathbf{e}_1\times\mathbf{e}_1 = \mathbf{0}$$

In cyclic order you get plus, the other way minus, and a vector with itself gives zero. That is epsilon's rule exactly, so all nine products fit in one line:

$$\mathbf{e}_i\times\mathbf{e}_j = \epsilon_{ijk}\,\mathbf{e}_k$$

It also gives the determinant of a $3\times3$ matrix:

$$\det(\mathbf{A}) = \epsilon_{ijk}A_{1i}A_{2j}A_{3k}$$

Three sums make 27 terms, and only 6 survive: the six products you know from working out a determinant by hand.

## Products of alternating symbols
<!-- bite: 2ca0e234-d736-56ba-8df2-f305e2ab03d1 -->

Two epsilons multiplied can always be written with deltas. The one to **learn by heart** shares one index, and is called the **$\epsilon$-$\delta$ identity**:

$$\epsilon_{ijk}\,\epsilon_{imn} = \delta_{jm}\delta_{kn} - \delta_{jn}\delta_{km}$$

With the shared index first in both: "first with first, second with second, minus first with second, second with first".

Share more indices and it gets shorter:

1. **Two shared:** $\epsilon_{ijk}\,\epsilon_{ijn} = 2\,\delta_{kn}$.
2. **All three shared:** $\epsilon_{ijk}\,\epsilon_{ijk} = 6$. That is just six entries, each squared to 1.

**Check one by hand.** Put $j = 2, k = 3, m = 2, n = 3$ in the identity. On the left only $i = 1$ survives: $\epsilon_{123}\epsilon_{123} = 1$. On the right, $\delta_{22}\delta_{33}$ is 1 and $\delta_{23}\delta_{32}$ is 0, so the difference is 1. They agree.

It is how you prove $\nabla \times (\nabla \times \mathbf{v}) = \nabla(\nabla\cdot\mathbf{v}) - \nabla^2\mathbf{v}$, which turns up in both elasticity and flow.

## When no index is shared
<!-- bite: 9f8c663d-57d4-5360-8041-f1e86f9fe547 -->

If two epsilons share nothing, the general rule is a determinant of deltas. You will rarely need it:

$$\epsilon_{ijk}\,\epsilon_{lmn} = \det\begin{bmatrix} \delta_{il} & \delta_{im} & \delta_{in} \\ \delta_{jl} & \delta_{jm} & \delta_{jn} \\ \delta_{kl} & \delta_{km} & \delta_{kn} \end{bmatrix}$$

## Words used in this note
<!-- bite: c6246248-6d2e-44df-ae45-f16773c75e24 -->

1. A **component** says how far a vector goes along one basis direction.
2. A **basis** is a set of independent vectors that every other vector can be built from.
3. An **orthonormal** basis has its vectors at right angles, each of length 1.
4. Vectors are **linearly independent** when none can be built from the others.
5. The **dimension** is the largest number of independent vectors a space can hold.
6. **Parsimony** means saying the same with fewer symbols.
7. A **term** is a piece between plus, minus or equals signs.
8. A **dummy index** appears twice in a term and is summed over.
9. A **free index** appears once in a term, and in every term of the equation.
10. The **Kronecker delta** is 1 when its indices are equal and 0 otherwise.
11. The **Levi-Civita symbol** is $+1$ for a cyclic order, $-1$ for an acyclic one and 0 for a repeat.

## Common pitfalls
<!-- bite: bb283f31-3225-5aeb-a61b-4db8a4be090a -->

1. **Writing $\delta_{ii} = 1$.** It is a sum, so it is 3.
2. **Using an index three times.** When you join two expressions, rename a dummy first.
3. **Leaving a summed index on the left side.**
4. **Taking $A_{ji}b_j$ for $A_{ij}b_j$.** The place of the dummy decides whether it is the matrix or its transpose.

## Check your understanding
<!-- bite: 7785fef3-fde4-46e0-b98f-28d5f8157a22 -->

1. <!-- q: mcq id="2cf359a9-288e-5a05-872a-16cbdcd76673" -->
   Are $(1, 1, 0)$, $(0, 1, 1)$ and $(1, 2, 1)$ linearly independent?

   - [ ] yes, no two of them are parallel
   - [ ] yes, there are three of them
   - [x] no, the third is the sum of the first two
   - [ ] no, one of them is zero

   <details><summary>Answer</summary>

   $(1,1,0) + (0,1,1) = (1,2,1)$. So all three lie in one plane, and they can't reach the whole of space. Checking pairs isn't enough.

   </details>

2. <!-- q: mcq id="1b43fa97-6470-5e1e-96cc-4c094dfb3b92" -->
   Which matrix equation is $c_i = A_{ji}b_j$?

   - [ ] $\mathbf{c} = \mathbf{A}\mathbf{b}$
   - [x] $\mathbf{c} = \mathbf{A}^\mathsf{T}\mathbf{b}$
   - [ ] $\mathbf{c} = \mathbf{b}\mathbf{A}^\mathsf{T}$
   - [ ] none, the indices do not match

   <details><summary>Answer</summary>

   $j$ is the dummy and it is the **first** index of $A$, so you add down column $i$. That is the transpose times $\mathbf{b}$. For example $c_2 = A_{12}b_1 + A_{22}b_2 + A_{32}b_3$.

   </details>

3. <!-- q: exact id="559ef066-7727-54cc-a901-ae5411a6d172" answer="4" -->
   With the $\mathbf{A}$ and $\mathbf{b}$ of worked example 2, find $c_1$ when $c_i = A_{ji}b_j$.

   <details><summary>Answer</summary>

   **What we want:** $c_1 = ?$

   $$\begin{aligned}
   c_1 &= A_{11}b_1 + A_{21}b_2 + A_{31}b_3 &&\text{put the values in} \\
   c_1 &= 2 \times 1 + 1 \times 2 + 0 \times 3 &&\text{multiply the first pair} \\
   c_1 &= 2 + 1 \times 2 + 0 \times 3 &&\text{multiply the next pair} \\
   c_1 &= 2 + 2 + 0 \times 3 &&\text{multiply the last pair} \\
   c_1 &= 2 + 2 + 0 &&\text{add the first two} \\
   c_1 &= 4 + 0 &&\text{add} \\
   c_1 &= 4
   \end{aligned}$$

   </details>

4. <!-- q: exact id="cb56ed7e-b7a7-56ae-930a-66cef3901e17" answer="3" -->
   What is $\delta_{ij}\delta_{ij}$ in three dimensions?

   <details><summary>Answer</summary>

   Use one delta to swap an index: $\delta_{ij}\delta_{ij} = \delta_{ii}$. That is a sum, $1 + 1 + 1 = 3$.

   </details>

5. <!-- q: exact id="7428574b-154e-5143-878b-16d3e55970fd" answer="-1" accept="−1" -->
   What is $\epsilon_{321}$?

   <details><summary>Answer</summary>

   Going 3, 2, 1 is against the arrows of the circle, so it is $-1$. You can also swap the first and last of 123 once.

   </details>

6. <!-- q: open id="cf53d6af-c9e7-5af3-8c52-849fd7ee6cfb" -->
   What is wrong with $a_ib_ic_i$, and what is wrong with $y_{ij} = a_{ij}x_j$?

   <details><summary>Answer</summary>

   In $a_ib_ic_i$ the index $i$ appears three times in one term, so nobody can tell what to sum. In $y_{ij} = a_{ij}x_j$ the $j$ is summed on the right, so it is gone and can't be free on the left. It should be $y_i = a_{ij}x_j$.

   </details>

## Before moving on
<!-- bite: 69b4c327-952b-57b2-8001-0e146546a87c -->

You can read and write index equations, and check them at a glance. **Next:** [[continuum-mechanics/02-index-notation-and-tensors-2|02 — Index Notation and Tensors 2]]: the three ways to multiply two vectors.

## Related
<!-- bite: 4bdff31d-dc0b-4dcd-b240-6b14d29a02ba -->

- [[continuum-mechanics/02-index-notation-and-tensors-2|Index Notation and Tensors 2]] — products of vectors and turning the axes
- [[continuum-mechanics/03-index-notation-by-hand|Index Notation by Hand]] — more practice, with proofs
- [[mathematics/04-linear-algebra/index|Linear Algebra]] — independence, bases and matrices
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 6adce663-20fd-4eb3-be8f-f0fb65bd5c9b -->

**Level:** Intermediate. **Covers:** bases and independence, the summation convention, the Kronecker delta and the Levi-Civita symbol.
