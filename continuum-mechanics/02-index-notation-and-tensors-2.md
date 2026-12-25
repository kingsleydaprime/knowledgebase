---
id: cc6e5ba9-9d02-5377-a9d1-39159cfeb5fd
---

# Index Notation and Tensors 2: Products and Bases

**Two vectors can be multiplied to give a number, a vector or a whole table, and the numbers you get for vectors and tables depend on which axes you use.**

## Before you start
<!-- bite: 61359529-b11e-51a0-bd1a-ec25aa30249c -->

You should have worked through [[continuum-mechanics/02-index-notation-and-tensors-1|02 — Index Notation and Tensors 1]]. You need the summation convention, $\delta_{ij}$ and $\epsilon_{ijk}$.

This is part 2 of 3. After it you will be able to:

1. tell the dot, cross and dyadic products apart and find each one;
2. find the volume of a slanted box with the triple product;
3. say what a dyad does to a vector;
4. find the components of a vector in turned axes.

## What the products of vectors are
<!-- bite: 3627cab5-8830-552b-974c-aa318f217a2e -->

There is one way to multiply two numbers. For two vectors there are three, and each answers a different question. How much do they agree? What is at right angles to both? What are **all** the products of their components?

> **The dot product of two vectors is a scalar, the cross product is a vector at right angles to both, and the dyadic product is a second-order tensor.**

So the first thing to ask about a product is: what kind of thing comes out?

## Think of it like this
<!-- bite: abe39d04-3526-5f40-928c-d3c7067b99b6 -->

A seller has 2 loaves and 1 egg. Loaves cost 1 coin, eggs 2. The **total price**, $2\times1 + 1\times2 = 4$, is a dot product: everything added into one number. A **table** of each count times each price keeps every product apart, and is a dyad. You can get the total from the table, but not the table from the total.

Where it stops matching: prices and counts have no direction. The cross product needs arrows in space, so there is no shop for it.

## Three ways to multiply two vectors
<!-- bite: 2d111413-d805-4eec-bbae-705afd84bd77 -->

| Product | Symbol | Result | Component form | Also called |
| --- | --- | --- | --- | --- |
| Dot | $\mathbf{a}\cdot\mathbf{b}$ | scalar (a number) | $a_i b_i$ | scalar product, **inner product** |
| Cross | $\mathbf{a}\times\mathbf{b}$ | vector | $\epsilon_{ijk}a_j b_k$ (component $i$) | vector product |
| Dyad | $\mathbf{a}\otimes\mathbf{b}$ | second-order tensor | $a_i b_j$ | dyadic product, **outer product**, tensor product |

You can read the kind of result from the **free indices**. None: a number. One: a vector. Two: a table.

## Seeing the three products
<!-- bite: 3c12e1bd-f423-40eb-98f2-391b2c9e272b -->

![The three products of a = (2, 1, 0) and b = (1, 2, 0). Dot: a · b = 2 + 2 = 4, one number, and the angle between them is 36.9°. Cross: a × b = (0, 0, 3), a vector straight out of the page whose length 3 is the area of the parallelogram they span. Dyad: a ⊗ b is the 3 × 3 table of products a_i b_j, with rows (2, 4, 0), (1, 2, 0), (0, 0, 0)](images/cm-three-products.svg)

## The dot and cross products in components
<!-- bite: e65c467a-b536-551c-a8a8-8c3264e21ac7 -->

Write each vector as a sum and let the basis vectors do the work.

**Dot product:**

$$\mathbf{a}\cdot\mathbf{b} = (a_i\mathbf{e}_i)\cdot(b_j\mathbf{e}_j) = a_i b_j\,(\mathbf{e}_i\cdot\mathbf{e}_j) = a_i b_j\,\delta_{ij} = a_i b_i$$

There are two letters, $i$ and $j$, so that no index appears more than twice. In pictures it is $|\mathbf{a}||\mathbf{b}|\cos\theta$: how much the two point the same way.

**Cross product:**

$$\mathbf{a}\times\mathbf{b} = (a_j\mathbf{e}_j)\times(b_k\mathbf{e}_k) = a_j b_k\,(\mathbf{e}_j\times\mathbf{e}_k) = \epsilon_{ijk}\,a_j b_k\,\mathbf{e}_i$$

Write out component 1 and you get the formula you know:

$$(\mathbf{a}\times\mathbf{b})_1 = \epsilon_{123}a_2b_3 + \epsilon_{132}a_3b_2 = a_2b_3 - a_3b_2$$

Every other term has a repeated index, so it is zero. The cross product exists only in three dimensions.

## The scalar triple product
<!-- bite: dd3da7f4-2db0-59c0-a1bd-2d4f0e5302b9 -->

Chain the two, **cross first, then dot**:

$$\mathbf{a}\cdot(\mathbf{b}\times\mathbf{c}) = \epsilon_{ijk}\,a_ib_jc_k$$

Nothing is free, so it is a number. It is the **signed volume** of the box with edges $\mathbf{a}, \mathbf{b}, \mathbf{c}$: positive if they are right-handed, negative if left-handed, and **zero if they lie in one plane**. It equals the determinant with the three vectors as rows, so it also tests for independence.

**Why must the cross come first?** $(\mathbf{a}\cdot\mathbf{b})\times\mathbf{c}$ means nothing: $\mathbf{a}\cdot\mathbf{b}$ is a number, and you can't cross a number with a vector.

A cyclic shift changes nothing, and a swap turns the sign round:

$$\mathbf{a}\cdot(\mathbf{b}\times\mathbf{c}) = \mathbf{b}\cdot(\mathbf{c}\times\mathbf{a}) = \mathbf{c}\cdot(\mathbf{a}\times\mathbf{b})$$

## Worked example 1: the volume of a slanted box
<!-- bite: ade11768-8cfe-50d1-bc7e-05a01ddae986 -->

**What we know:** the edges are $\mathbf{a} = (2, 0, 0)$, $\mathbf{b} = (1, 3, 0)$ and $\mathbf{c} = (0, 1, 4)$.

**What we want:** $V = ?$

1. **The cross product.** With $\mathbf{d} = \mathbf{b}\times\mathbf{c}$:

$$\begin{aligned}
d_1 &= b_2c_3 - b_3c_2 &&\text{put the values in} \\
d_1 &= 3 \times 4 - 0 \times 1 &&\text{multiply the first pair} \\
d_1 &= 12 - 0 \times 1 &&\text{multiply} \\
d_1 &= 12 - 0 &&\text{subtract} \\
d_1 &= 12
\end{aligned}$$

The others come the same way: $d_2 = b_3c_1 - b_1c_3 = -4$ and $d_3 = b_1c_2 - b_2c_1 = 1$.

2. **The dot product:**

$$\begin{aligned}
V &= a_1d_1 + a_2d_2 + a_3d_3 &&\text{put the values in} \\
V &= 2 \times 12 + 0 \times (-4) + 0 \times 1 &&\text{multiply the first pair} \\
V &= 24 + 0 \times (-4) + 0 \times 1 &&\text{multiply the next pair} \\
V &= 24 + 0 + 0 \times 1 &&\text{multiply the last pair} \\
V &= 24 + 0 + 0 &&\text{add the first two} \\
V &= 24 + 0 &&\text{add} \\
V &= \mathbf{24}
\end{aligned}$$

![The slanted box with edges a = (2, 0, 0), b = (1, 3, 0) and c = (0, 1, 4). Its volume is the triple product a · (b × c) = 2 × 12 = 24](images/ce-box-volume.svg)

It isn't zero, so the three vectors are independent.

## The dyad (dyadic product, outer product)
<!-- bite: eb8466d5-f48a-52a9-a4e5-d0af945d921e -->

The third product keeps **everything**. Nothing is added:

$$\mathbf{a}\otimes\mathbf{b} = a_i b_j\;\mathbf{e}_i\otimes\mathbf{e}_j$$

Two free indices, so nine components: a **second-order tensor**. It is often written $\mathbf{ab}$ with no sign between, a pair, and that is what **dyad** means.

## What a dyad does
<!-- bite: d51629c1-20e7-5b43-b1c4-cbd729ae4f51 -->

What is a dyad for? It is a machine that takes in a vector and gives back a vector:

$$(\mathbf{a}\otimes\mathbf{b})\cdot\mathbf{c} = \mathbf{a}\,(\mathbf{b}\cdot\mathbf{c})$$

It measures how much $\mathbf{c}$ agrees with $\mathbf{b}$, and gives back $\mathbf{a}$ stretched by that number.

![A dyad as a machine. The vector c = (3, 1, 0) goes in. The machine measures it against b and gets the number 5. Out comes 5 times a, which is (10, 5, 0)](images/ce-dyad-machine.svg)

**Order matters.** $\mathbf{b}\otimes\mathbf{a}$ is the transpose of $\mathbf{a}\otimes\mathbf{b}$.

## Dyads and matrices
<!-- bite: 37550888-1325-47e1-b04f-a06b6c84d348 -->

Put the nine components in a grid, with $a_ib_j$ in row $i$, column $j$:

$$[\mathbf{a}\otimes\mathbf{b}] = \begin{bmatrix} a_1 \\ a_2 \\ a_3 \end{bmatrix}\begin{bmatrix} b_1 & b_2 & b_3 \end{bmatrix} = \begin{bmatrix} a_1b_1 & a_1b_2 & a_1b_3 \\ a_2b_1 & a_2b_2 & a_2b_3 \\ a_3b_1 & a_3b_2 & a_3b_3 \end{bmatrix}$$

**Inner product:** row times column, one number. **Outer product:** column times row, a $3 \times 3$ table.

**Every second-order tensor is a sum of dyads**, just as every vector is a sum of basis vectors:

$$\mathbf{T} = T_{ij}\;\mathbf{e}_i\otimes\mathbf{e}_j$$

One dyad alone is a very plain tensor: every row is a multiple of $\mathbf{b}$, so its rank is 1. Added together, dyads make any tensor, stress included.

The **trace** is the sum of the diagonal, $\operatorname{tr}\mathbf{T} = T_{ii}$. For a dyad that is $a_1b_1 + a_2b_2 + a_3b_3$:

$$\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) = \mathbf{a}\cdot\mathbf{b}$$

**The trace of the outer product is the inner product.**

## Worked example 2: a dyad at work
<!-- bite: 275c8f7d-d3cf-5d40-8167-2f7ddfc40ff7 -->

**What we know:** $\mathbf{a} = (2, 1, 0)$, $\mathbf{b} = (1, 2, 0)$ and $\mathbf{c} = (3, 1, 0)$. Find $\mathbf{v} = (\mathbf{a}\otimes\mathbf{b})\cdot\mathbf{c}$ in two ways.

**What we want:** $\mathbf{v} = ?$

1. **The short way:** measure, then stretch.

$$\begin{aligned}
\mathbf{b}\cdot\mathbf{c} &= b_1c_1 + b_2c_2 + b_3c_3 &&\text{put the values in} \\
\mathbf{b}\cdot\mathbf{c} &= 1 \times 3 + 2 \times 1 + 0 \times 0 &&\text{multiply the first pair} \\
\mathbf{b}\cdot\mathbf{c} &= 3 + 2 \times 1 + 0 \times 0 &&\text{multiply the next pair} \\
\mathbf{b}\cdot\mathbf{c} &= 3 + 2 + 0 \times 0 &&\text{multiply the last pair} \\
\mathbf{b}\cdot\mathbf{c} &= 3 + 2 + 0 &&\text{add the first two} \\
\mathbf{b}\cdot\mathbf{c} &= 5 + 0 &&\text{add} \\
\mathbf{b}\cdot\mathbf{c} &= 5
\end{aligned}$$

$$\begin{aligned}
\mathbf{v} &= \mathbf{a}\,(\mathbf{b}\cdot\mathbf{c}) &&\text{put the values in} \\
\mathbf{v} &= 5\,(2, 1, 0) &&\text{multiply} \\
\mathbf{v} &= \mathbf{(10, 5, 0)}
\end{aligned}$$

2. **The long way,** to check: the table times the column.

$$\begin{aligned}
\mathbf{v} &= \begin{bmatrix} 2 & 4 & 0 \\ 1 & 2 & 0 \\ 0 & 0 & 0 \end{bmatrix}\begin{bmatrix} 3 \\ 1 \\ 0 \end{bmatrix} &&\text{multiply row by column} \\
\mathbf{v} &= \begin{bmatrix} 10 \\ 5 \\ 0 \end{bmatrix}
\end{aligned}$$

## Changing basis: coordinate transformations
<!-- bite: b510d381-7978-4cb9-a308-66abb217355f -->

Take two orthonormal bases, the old $\mathbf{e}_j$ and a turned one $\mathbf{e}'_i$. One arrow can be written in either:

$$\mathbf{v} = v_j\,\mathbf{e}_j = v'_i\,\mathbf{e}'_i$$

To get a new component, dot both sides with that new basis vector:

$$v'_i = (\mathbf{e}'_i\cdot\mathbf{e}_j)\,v_j = Q_{ij}\,v_j \qquad\qquad Q_{ij} = \mathbf{e}'_i\cdot\mathbf{e}_j$$

$Q_{ij}$ is the cosine of the angle between new axis $i$ and old axis $j$. In a plane, turning the axes by $\theta$ gives:

$$\mathbf{Q} = \begin{bmatrix} \cos\theta & \sin\theta \\ -\sin\theta & \cos\theta \end{bmatrix}$$

$\mathbf{Q}$ is **orthogonal**: $\mathbf{Q}\mathbf{Q}^\mathsf{T} = \mathbf{I}$, or $Q_{ik}Q_{jk} = \delta_{ij}$. That says turning keeps lengths and angles.

## Changing basis for tensors
<!-- bite: b3b4b40d-953b-5324-936b-f794cbc42d7a -->

Now turn the axes under a dyad. Each of its two vectors picks up its own $Q$: $a'_ib'_j = Q_{ik}Q_{jl}\,a_kb_l$. Every second-order tensor is a sum of dyads, so all of them change like this:

$$T'_{ij} = Q_{ik}Q_{jl}T_{kl} \qquad\qquad [\mathbf{T}'] = [\mathbf{Q}][\mathbf{T}][\mathbf{Q}]^\mathsf{T}$$

## Worked example 3: the same arrow in turned axes
<!-- bite: eb73c58f-2307-5100-b378-5793e99b5447 -->

**What we know:** $\mathbf{v} = (2, 1)$. Turn the axes by 30°, with $\cos 30° = 0.8660$ and $\sin 30° = 0.5$.

**What we want:** $v'_1,\ v'_2 = ?$

$$\begin{aligned}
v'_1 &= \cos\theta\,v_1 + \sin\theta\,v_2 &&\text{put the values in} \\
v'_1 &= 0.8660 \times 2 + 0.5 \times 1 &&\text{multiply the first pair} \\
v'_1 &= 1.732 + 0.5 \times 1 &&\text{multiply} \\
v'_1 &= 1.732 + 0.5 &&\text{add} \\
v'_1 &= \mathbf{2.232}
\end{aligned}$$

$$\begin{aligned}
v'_2 &= -\sin\theta\,v_1 + \cos\theta\,v_2 &&\text{put the values in} \\
v'_2 &= -0.5 \times 2 + 0.8660 \times 1 &&\text{multiply the first pair} \\
v'_2 &= -1 + 0.8660 \times 1 &&\text{multiply} \\
v'_2 &= -1 + 0.8660 &&\text{add} \\
v'_2 &= \mathbf{-0.134}
\end{aligned}$$

**Check the length.** Old: $\sqrt{2^2 + 1^2} = 2.236$. New: $\sqrt{2.232^2 + 0.134^2} = 2.236$. **The arrow never moved. Only the numbers did.**

![One arrow and two sets of axes. In the old axes its components are 2 and 1. In axes turned by 30° they are 2.232 and −0.134. The arrow has not moved and its length is 2.236 in both](images/ce-turned-axes.svg)

## Seeing a change of basis
<!-- bite: aadeb28f-426e-420e-9098-56ea08d6b147 -->

![Left: the basis e₁, e₂, e₃ as the eigenvectors of F = diag(1, 2, 3). Right: after rotating by Q, the eigenvectors of Q F Q^T are Qe₁, Qe₂, Qe₃, with the same eigenvalues 1, 2 and 3.](images/ssg431-rotation.svg)

Here the tensor itself is turned and the axes stay. The three special directions turn with it, and the numbers 1, 2 and 3 stay the same.

## Vectors are not matrices
<!-- bite: 07715ba4-bf55-4613-94b4-94ede1eacf11 -->

**A matrix is a table of numbers. A vector is an arrow.** They belong together, but they are not the same thing.

1. A **vector** exists without any axes.
2. A **column of three numbers** is that arrow's components **in one particular basis**.
3. Turn the axes and the column changes, while the arrow stays put.

**Here is how it goes wrong.** $\mathbf{v}$ has components $(1, 0)$ in the usual axes. $\mathbf{w}$ has components $(1, 0)$ in axes turned by 90°, whose first axis points along the old $y$. Add the columns and you get $(2, 0)$. But $\mathbf{w}$ really points along $y$, so the true sum is $(1, 1)$. The adding was perfect and the answer is wrong.

> **You may add or compare columns only when they are written in the same basis.**

## Common pitfalls
<!-- bite: 3af26125-7490-507f-969a-b52b31abab7d -->

1. **Dotting before crossing** in a triple product. Only cross first makes sense.
2. **Taking $\mathbf{a}\otimes\mathbf{b}$ and $\mathbf{b}\otimes\mathbf{a}$ for the same table.** Each is the transpose of the other.
3. **Mixing up turning the axes with turning the arrow.** The signs of the sines swap.
4. **Adding columns from different bases.**

## Check your understanding
<!-- bite: 60484c4d-6d45-5739-ba15-07cb6a8b3ac3 -->

1. <!-- q: exact id="c5a17104-3ef9-5459-90a5-25e0067d95d2" answer="3" -->
   $\mathbf{a} = (1, 2, 0)$ and $\mathbf{b} = (3, 0, 1)$. What is the trace of $\mathbf{a}\otimes\mathbf{b}$?

   <details><summary>Answer</summary>

   **What we want:** $\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) = ?$

   $$\begin{aligned}
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= a_1b_1 + a_2b_2 + a_3b_3 &&\text{put the values in} \\
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 1 \times 3 + 2 \times 0 + 0 \times 1 &&\text{multiply the first pair} \\
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 3 + 2 \times 0 + 0 \times 1 &&\text{multiply the next pair} \\
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 3 + 0 + 0 \times 1 &&\text{multiply the last pair} \\
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 3 + 0 + 0 &&\text{add the first two} \\
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 3 + 0 &&\text{add} \\
   \operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 3
   \end{aligned}$$

   The whole table has rows $(3, 0, 1)$, $(6, 0, 2)$ and $(0, 0, 0)$, and its diagonal adds to 3.

   </details>

2. <!-- q: exact id="f054c74d-f323-55eb-9bcc-dfd49849b4f8" answer="-13" accept="−13" -->
   With the same $\mathbf{a}$ and $\mathbf{b}$, and $\mathbf{c} = (0, 1, 2)$, find $\mathbf{a}\cdot(\mathbf{b}\times\mathbf{c})$.

   <details><summary>Answer</summary>

   **What we want:** $V = ?$

   First $\mathbf{d} = \mathbf{b}\times\mathbf{c}$. Its first component:

   $$\begin{aligned}
   d_1 &= b_2c_3 - b_3c_2 &&\text{put the values in} \\
   d_1 &= 0 \times 2 - 1 \times 1 &&\text{multiply the first pair} \\
   d_1 &= 0 - 1 \times 1 &&\text{multiply} \\
   d_1 &= 0 - 1 &&\text{subtract} \\
   d_1 &= -1
   \end{aligned}$$

   In the same way $d_2 = b_3c_1 - b_1c_3$ gives $-6$ and $d_3 = b_1c_2 - b_2c_1$ gives $3$.

   $$\begin{aligned}
   V &= a_1d_1 + a_2d_2 + a_3d_3 &&\text{put the values in} \\
   V &= 1 \times (-1) + 2 \times (-6) + 0 \times 3 &&\text{multiply the first pair} \\
   V &= -1 + 2 \times (-6) + 0 \times 3 &&\text{multiply the next pair} \\
   V &= -1 - 12 + 0 \times 3 &&\text{multiply the last pair} \\
   V &= -1 - 12 + 0 &&\text{subtract} \\
   V &= -13 + 0 &&\text{add} \\
   V &= -13
   \end{aligned}$$

   The volume is 13. The minus sign says the three are left-handed.

   </details>

3. <!-- q: mcq id="0e9954a2-5b39-51e3-a4ae-72e4c43ce4ff" -->
   What kind of thing is $(\mathbf{a}\cdot\mathbf{b})\,\mathbf{c}$?

   - [ ] a number
   - [x] a vector
   - [ ] a second-order tensor
   - [ ] it means nothing

   <details><summary>Answer</summary>

   $\mathbf{a}\cdot\mathbf{b}$ is a number, and a number times a vector is a vector. In index form it is $a_ib_ic_j$, with one free index.

   </details>

4. <!-- q: exact id="2a21454e-5692-5a1a-a496-a58b946ae389" answer="11" -->
   The axes are turned so that $\cos\theta = 0.6$ and $\sin\theta = 0.8$. What is $v'_1$ for $\mathbf{v} = (5, 10)$?

   <details><summary>Answer</summary>

   **What we want:** $v'_1 = ?$

   $$\begin{aligned}
   v'_1 &= \cos\theta\,v_1 + \sin\theta\,v_2 &&\text{put the values in} \\
   v'_1 &= 0.6 \times 5 + 0.8 \times 10 &&\text{multiply the first pair} \\
   v'_1 &= 3 + 0.8 \times 10 &&\text{multiply} \\
   v'_1 &= 3 + 8 &&\text{add} \\
   v'_1 &= 11
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="935cb52a-10b0-5b14-939a-dbfe56673783" -->
   A dyad $\mathbf{a}\otimes\mathbf{b}$ is given a vector $\mathbf{c}$ at right angles to $\mathbf{b}$. What comes out?

   - [ ] $\mathbf{a}$
   - [ ] $\mathbf{c}$
   - [x] the zero vector
   - [ ] a vector along $\mathbf{b}$

   <details><summary>Answer</summary>

   It gives $\mathbf{a}\,(\mathbf{b}\cdot\mathbf{c})$, and $\mathbf{b}\cdot\mathbf{c} = 0$ at right angles.

   </details>

6. <!-- q: open id="d872a9da-7cd5-5223-9102-f39407b3e1e2" -->
   Explain in two sentences why a column of numbers is not, by itself, a vector.

   <details><summary>Answer</summary>

   The numbers say how far to go along each basis direction, so they mean nothing until you say which basis. The same arrow has different columns in different axes, and the same column is a different arrow in other axes.

   </details>

## Before moving on
<!-- bite: 7c9b4154-9109-5a5f-ac3f-bbbf64a45785 -->

You can multiply vectors in three ways and follow them into turned axes. **Next:** [[continuum-mechanics/02-index-notation-and-tensors-3|02 — Index Notation and Tensors 3]]: what a tensor really is.

## Related
<!-- bite: 2fc59019-6c1b-589f-9f28-4ae95377ce0f -->

- [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]] — the notation used here
- [[continuum-mechanics/04-dyads-components-and-decompositions|Dyads, Components and Decompositions]] — dyads in full, worked by hand
- [[continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors|Invariants, Eigenvalues and Orthogonal Tensors]] — more on turning axes
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 02a8f568-9dce-539b-b311-d319c628391a -->

**Level:** Intermediate. **Covers:** dot, cross and dyadic products, the triple product, and components in turned axes.
