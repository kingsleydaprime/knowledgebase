---
id: 3d1259d9-c0cb-4a17-a13c-4ffd228015d8
---

# Invariants, Eigenvalues and Orthogonal Tensors

**A tensor has three principal invariants (trace, second invariant, determinant) that do not change when the axes rotate; they are the coefficients of its characteristic equation, whose roots are the eigenvalues, such as the principal stresses; and orthogonal tensors are the rotations and reflections that preserve lengths and angles.**

## Before you start
<!-- bite: 5f52158a-ac4e-45a4-803f-59bb4033147e -->

You should have worked through [[continuum-mechanics/02b-dyads-components-and-decompositions|02b — Dyads, Components and Decompositions]].

After this lesson you will be able to:

1. compute $I_1$, $I_2$ and $I_3$ by the trace formulas and by triple products;
2. find the cofactor and the inverse of a tensor;
3. derive the characteristic equation and find eigenvalues and eigenvectors, such as principal stresses;
4. use the Cayley–Hamilton theorem;
5. show a tensor is orthogonal, decide whether it is a rotation, and rotate a tensor.

## What invariants and eigenvalues are
<!-- bite: 1f77a4e9-6e52-46e5-aa4f-f270e2604495 -->

An **invariant** of a tensor is a number computed from it that comes out the same in every orthonormal basis. The three **principal invariants** are

- $I_1(\mathbf{T}) = \operatorname{tr}\mathbf{T}$;
- $I_2(\mathbf{T}) = \tfrac12\left[(\operatorname{tr}\mathbf{T})^2 - \operatorname{tr}(\mathbf{T}^2)\right]$;
- $I_3(\mathbf{T}) = \det\mathbf{T}$.

An **eigenvector** $\mathbf{n}$ of $\mathbf{T}$ is a direction the tensor only stretches: $\mathbf{T}\mathbf{n} = \lambda\mathbf{n}$, with **eigenvalue** $\lambda$. For stress, these are the principal directions and principal stresses. This lesson connects the two, then turns to orthogonal tensors.

## Think of it like this
<!-- bite: e62206dc-4a06-49bb-98b0-6ca576de3a7f -->

Describe a cardboard box to two people standing at different corners of a room. They disagree about "left" and "right", but they agree on the box's volume, the total length of its edges and its surface area. Those are the box's invariants: facts about the box, not about where you stand.

The eigenvectors are the box's own edges: push along one and it only gets longer or shorter, not skewed. Where it stops matching: a general tensor's "edges" need not be at right angles; a symmetric tensor's always are.

## Invariants by triple products
<!-- bite: 3a2f7b1f-f3be-444d-97da-cb16b0255acf -->

For any three vectors $\mathbf{a}, \mathbf{b}, \mathbf{c}$ that are not coplanar, with $[\mathbf{a}, \mathbf{b}, \mathbf{c}]$ the triple product:

- $I_1 = \dfrac{[\mathbf{T}\mathbf{a}, \mathbf{b}, \mathbf{c}] + [\mathbf{a}, \mathbf{T}\mathbf{b}, \mathbf{c}] + [\mathbf{a}, \mathbf{b}, \mathbf{T}\mathbf{c}]}{[\mathbf{a}, \mathbf{b}, \mathbf{c}]}$
- $I_2 = \dfrac{[\mathbf{T}\mathbf{a}, \mathbf{T}\mathbf{b}, \mathbf{c}] + [\mathbf{a}, \mathbf{T}\mathbf{b}, \mathbf{T}\mathbf{c}] + [\mathbf{T}\mathbf{a}, \mathbf{b}, \mathbf{T}\mathbf{c}]}{[\mathbf{a}, \mathbf{b}, \mathbf{c}]}$
- $I_3 = \dfrac{[\mathbf{T}\mathbf{a}, \mathbf{T}\mathbf{b}, \mathbf{T}\mathbf{c}]}{[\mathbf{a}, \mathbf{b}, \mathbf{c}]}$

The answer does not depend on the choice of $\mathbf{a}, \mathbf{b}, \mathbf{c}$, which is why these numbers are invariants. With $\mathbf{a}, \mathbf{b}, \mathbf{c} = \mathbf{e}_1, \mathbf{e}_2, \mathbf{e}_3$ they reduce to the trace formulas. $I_1$ is linear: $I_1(\alpha\mathbf{T} + \beta\mathbf{S}) = \alpha I_1(\mathbf{T}) + \beta I_1(\mathbf{S})$.

## Cofactor and inverse
<!-- bite: c695e763-458a-4fa0-8ca7-2b9dda00f1d8 -->

The **cofactor** $\mathbf{T}^c$ has components $(\mathbf{T}^c)_{ij} = \tfrac12\epsilon_{i\alpha\beta}\epsilon_{jmn}T_{\alpha m}T_{\beta n}$: the matrix of signed $2\times2$ minors. It maps area elements: $\mathbf{T}^c(\mathbf{u}\times\mathbf{v}) = (\mathbf{T}\mathbf{u})\times(\mathbf{T}\mathbf{v})$. Its trace is $I_2$, and the inverse is

$\mathbf{T}^{-1} = \dfrac{(\mathbf{T}^c)^\mathsf{T}}{\det\mathbf{T}}$.

## Worked example 1: cofactor and inverse
<!-- bite: 771ac290-724e-490e-a733-37c5eaec1116 -->

**What we know:** $\mathbf{A} = \begin{bmatrix} 2 & 1 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 3 \end{bmatrix}$.

**Work it out:**

1. $\det\mathbf{A} = 2 \cdot 1 \cdot 3 = 6$ (upper triangular).
2. Signed minors: $(\mathbf{A}^c)_{11} = 1 \cdot 3 - 0 = 3$, $(\mathbf{A}^c)_{21} = -(1 \cdot 3 - 0) = -3$, $(\mathbf{A}^c)_{22} = 2 \cdot 3 = 6$, $(\mathbf{A}^c)_{33} = 2 \cdot 1 = 2$, the rest 0: $\mathbf{A}^c = \begin{bmatrix} 3 & 0 & 0 \\ -3 & 6 & 0 \\ 0 & 0 & 2 \end{bmatrix}$.
3. $\mathbf{A}^{-1} = \tfrac16(\mathbf{A}^c)^\mathsf{T} = \begin{bmatrix} 1/2 & -1/2 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1/3 \end{bmatrix}$; multiplying by $\mathbf{A}$ gives $\mathbf{I}$.
4. $\operatorname{tr}\mathbf{A}^c = 11 = I_2(\mathbf{A})$.

## The characteristic equation
<!-- bite: 039289c1-1c5e-4469-ae55-b03e5b081ea1 -->

$\mathbf{T}\mathbf{n} = \lambda\mathbf{n}$ means $(\mathbf{T} - \lambda\mathbf{I})\mathbf{n} = \mathbf{0}$. A non-zero $\mathbf{n}$ exists only if $\mathbf{T} - \lambda\mathbf{I}$ is singular: $\det(\mathbf{T} - \lambda\mathbf{I}) = 0$.

**Derivation (2025/26 Q4a):** write $\det(\mathbf{T} - \lambda\mathbf{I}) = [(\mathbf{T} - \lambda\mathbf{I})\mathbf{a}, (\mathbf{T} - \lambda\mathbf{I})\mathbf{b}, (\mathbf{T} - \lambda\mathbf{I})\mathbf{c}]/[\mathbf{a}, \mathbf{b}, \mathbf{c}]$ and expand the triple product, which is linear in each slot:

1. the term with $-\lambda$ in all three slots gives $-\lambda^3$;
2. the terms with $-\lambda$ in two slots give $\lambda^2$ times the $I_1$ numerator, so $+I_1\lambda^2$;
3. the terms with $-\lambda$ in one slot give $-\lambda$ times the $I_2$ numerator, so $-I_2\lambda$;
4. the term with no $\lambda$ gives $I_3$.

So $-\lambda^3 + I_1\lambda^2 - I_2\lambda + I_3 = 0$, that is $\lambda^3 - I_1\lambda^2 + I_2\lambda - I_3 = 0$.

## Symmetric tensors and the spectral form
<!-- bite: e1ca79b4-ae6d-417e-bb13-7bd3a25715fa -->

The eigenvalues are therefore invariants too. For a **symmetric** tensor they are real and the eigenvectors are orthogonal, so $\mathbf{T} = \sum_i \lambda_i\,\mathbf{n}_i\otimes\mathbf{n}_i$ (the **spectral form**), and $\sum_i \mathbf{n}_i\otimes\mathbf{n}_i = \mathbf{I}$.

## Worked example 2: principal stresses (2025/26 Q4b)
<!-- bite: 00e76588-86d7-40ec-bfb3-757de93944bc -->

**What we know:** $\boldsymbol{\sigma} = \begin{bmatrix} 57 & 0 & 24 \\ 0 & 50 & 0 \\ 24 & 0 & 43 \end{bmatrix}$ MPa.

**Invariants:** $I_1 = 57 + 50 + 43 = 150$. $I_2$ is the sum of the principal $2\times2$ minors: $(57 \cdot 50) + (50 \cdot 43) + (57 \cdot 43 - 24^2) = 2850 + 2150 + 1875 = 6875$. $I_3 = 50(57 \cdot 43 - 24^2) = 50 \times 1875 = 93\,750$.

**Characteristic equation:** $\lambda^3 - 150\lambda^2 + 6875\lambda - 93\,750 = 0$.

**Roots:** $\mathbf{e}_2$ is clearly an eigenvector ($\sigma_{22} = 50$, no shear in row 2), so $\lambda = 50$ is a root. The $x_1$–$x_3$ block gives $(57 - \lambda)(43 - \lambda) - 576 = \lambda^2 - 100\lambda + 1875 = (\lambda - 75)(\lambda - 25)$.

**Principal stresses:** $\sigma_1 = 75$, $\sigma_2 = 50$, $\sigma_3 = 25$ MPa. **Check:** $75 + 50 + 25 = 150 = I_1$ and $75 \times 50 \times 25 = 93\,750 = I_3$.

## The principal directions
<!-- bite: d7314388-7b48-4063-8276-e8aafbf88a59 -->

For $\sigma_1 = 75$: the first row of $\boldsymbol{\sigma} - 75\mathbf{I}$ gives $-18n_1 + 24n_3 = 0$, so $n_3/n_1 = 3/4$ and $\mathbf{n}_1 = (0.8, 0, 0.6)$. For $\sigma_3 = 25$: $32n_1 + 24n_3 = 0$, so $\mathbf{n}_3 = (-0.6, 0, 0.8)$. And $\mathbf{n}_2 = \mathbf{e}_2$. The three are orthogonal, as they must be for a symmetric tensor.

![The principal directions in the x₁–x₃ plane: an element turned 36.9° from x₁ with σ₁ = 75 MPa pulling along (0.8, 0, 0.6) and σ₃ = 25 MPa along (−0.6, 0, 0.8); σ₂ = 50 MPa along x₂, out of the page. The invariants and the characteristic equation are listed beside it.](images/ssg431-principal.svg)

## Cayley–Hamilton
<!-- bite: c61cd18a-267d-4033-ab60-a913cbfadfac -->

Every tensor satisfies its own characteristic equation:

$\mathbf{T}^3 - I_1\mathbf{T}^2 + I_2\mathbf{T} - I_3\mathbf{I} = \mathbf{0}$.

Taking the trace and using $\operatorname{tr}\mathbf{I} = 3$ gives the determinant from traces alone:

$\det\mathbf{T} = \tfrac16\left[(\operatorname{tr}\mathbf{T})^3 - 3\operatorname{tr}\mathbf{T}\operatorname{tr}(\mathbf{T}^2) + 2\operatorname{tr}(\mathbf{T}^3)\right]$.

Both are checked on $\boldsymbol{\sigma}$ above by the lesson's script; the trace formula gives 93 750. Cayley–Hamilton is used in lesson 02d to differentiate $\det\mathbf{T}$.

## Orthogonal tensors
<!-- bite: 56a66703-1bd2-407f-90b1-3939fd61a5be -->

A tensor $\mathbf{Q}$ is **orthogonal** if it preserves dot products: $(\mathbf{Q}\mathbf{a})\cdot(\mathbf{Q}\mathbf{b}) = \mathbf{a}\cdot\mathbf{b}$ for all $\mathbf{a}, \mathbf{b}$, so lengths and angles are kept. That holds exactly when $\mathbf{Q}^\mathsf{T}\mathbf{Q} = \mathbf{Q}\mathbf{Q}^\mathsf{T} = \mathbf{I}$, so $\mathbf{Q}^{-1} = \mathbf{Q}^\mathsf{T}$. Then $(\det\mathbf{Q})^2 = 1$:

- $\det\mathbf{Q} = +1$: **proper orthogonal**, a rotation;
- $\det\mathbf{Q} = -1$: improper, a reflection (with or without rotation).

A rotation is its own cofactor, $\mathbf{Q}^c = \mathbf{Q}$, so it carries cross products along: $\mathbf{Q}(\mathbf{u}\times\mathbf{v}) = (\mathbf{Q}\mathbf{u})\times(\mathbf{Q}\mathbf{v})$.

## Worked example 3: an orthogonal tensor (2025/26 Q1a)
<!-- bite: e4e17114-e0aa-47ee-841c-100cd404f5ec -->

**What we know:** $\mathbf{Q} = \begin{bmatrix} 3/4 & \sqrt3/4 & 1/2 \\ \sqrt3/4 & 1/4 & -\sqrt3/2 \\ -1/2 & \sqrt3/2 & 0 \end{bmatrix}$, $\mathbf{F} = \operatorname{diag}(1, 2, 3)$.

**Orthogonal:** each row has unit length ($\tfrac{9}{16} + \tfrac{3}{16} + \tfrac{4}{16} = 1$; $\tfrac{3}{16} + \tfrac{1}{16} + \tfrac{12}{16} = 1$; $\tfrac14 + \tfrac34 = 1$) and the rows are mutually orthogonal (row 1 · row 2 $= \tfrac{3\sqrt3}{16} + \tfrac{\sqrt3}{16} - \tfrac{\sqrt3}{4} = 0$, and likewise), so $\mathbf{Q}\mathbf{Q}^\mathsf{T} = \mathbf{I}$.

**Proper:** $\det\mathbf{Q} = +1$, so $\mathbf{Q}$ is a rotation.

## Worked example 3, continued: rotating F
<!-- bite: caba855f-ea8d-4c6d-882a-d01e7cf92049 -->

**Rotate $\mathbf{F}$:** $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T} = \begin{bmatrix} 27/16 & -7\sqrt3/16 & 3/8 \\ -7\sqrt3/16 & 41/16 & \sqrt3/8 \\ 3/8 & \sqrt3/8 & 7/4 \end{bmatrix} \approx \begin{bmatrix} 1.6875 & -0.7578 & 0.375 \\ -0.7578 & 2.5625 & 0.2165 \\ 0.375 & 0.2165 & 1.75 \end{bmatrix}$.

**Eigenvalues and eigenvectors:** $\mathbf{F}$ has eigenvalues 1, 2, 3 with eigenvectors $\mathbf{e}_1, \mathbf{e}_2, \mathbf{e}_3$. $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T}$ has the **same eigenvalues** (trace 6 and determinant 6 are unchanged), with eigenvectors $\mathbf{Q}\mathbf{e}_k$, the columns of $\mathbf{Q}$: $(\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T})(\mathbf{Q}\mathbf{e}_k) = \mathbf{Q}\mathbf{F}\mathbf{e}_k = \lambda_k\mathbf{Q}\mathbf{e}_k$.

## Seeing the rotation
<!-- bite: 27907bd3-59db-4d8f-8e96-9b25de9abdfe -->

![Left: the basis e₁, e₂, e₃ as the eigenvectors of F = diag(1, 2, 3). Right: after rotating by Q, the eigenvectors of Q F Q^T are Qe₁, Qe₂, Qe₃, with the same eigenvalues 1, 2 and 3.](images/ssg431-rotation.svg)

## Your turn: invariants of a diagonal tensor
<!-- bite: 49a130c9-b78a-4691-b6e0-8c099f4a16b7 -->

Find $I_1$, $I_2$ and $I_3$ of $\operatorname{diag}(2, 3, 4)$, and check them against its eigenvalues.

<details><summary>Check</summary>

$I_1 = 9$, $I_2 = 2 \cdot 3 + 3 \cdot 4 + 2 \cdot 4 = 26$, $I_3 = 24$. The eigenvalues are 2, 3, 4: their sum 9, sum of pairwise products 26 and product 24 match.

</details>

## Common pitfalls
<!-- bite: e0cebc84-25ad-480a-b599-54c3dfdad937 -->

1. **$I_2$ as the sum of diagonal products only.** For a full tensor it is the sum of the three principal $2\times2$ minors, which subtract the squared off-diagonal terms.
2. **Not checking the roots.** The principal stresses must add to $I_1$ and multiply to $I_3$.
3. **Orthogonal means rotation.** Only if $\det\mathbf{Q} = +1$; $-1$ is a reflection.
4. **Expecting new eigenvalues after a rotation.** $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T}$ keeps the eigenvalues; only the eigenvectors turn.

## Check your understanding
<!-- bite: d42d011c-d64b-49f2-bf54-b6208383e29c -->

1. <!-- q: mcq id="af212115-fb6b-471e-8b79-95fc09482525" -->
   A symmetric stress has principal stresses 75, 50 and 25 MPa. What is $I_3$?

   - [ ] 150
   - [ ] 6875
   - [x] 93 750
   - [ ] 3125

   <details><summary>Answer</summary>

   $I_3 = \det\boldsymbol\sigma = 75 \times 50 \times 25 = 93\,750$.

   </details>

2. <!-- q: mcq id="4a723861-e99c-47af-bc04-1f93d645daf2" -->
   An orthogonal tensor has $\det\mathbf{Q} = -1$. What is it?

   - [ ] a rotation
   - [x] a reflection (possibly combined with a rotation)
   - [ ] not orthogonal after all
   - [ ] the identity

   <details><summary>Answer</summary>

   Orthogonal tensors have determinant ±1; −1 means improper, a reflection.

   </details>

3. <!-- q: open id="29402e82-78c5-496e-939d-c5bafa04ceb3" -->
   Show that if $\mathbf{n}$ is an eigenvector of $\mathbf{F}$ with eigenvalue $\lambda$, then $\mathbf{Q}\mathbf{n}$ is an eigenvector of $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T}$ with the same eigenvalue, for orthogonal $\mathbf{Q}$.

   <details><summary>Answer</summary>

   $(\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T})(\mathbf{Q}\mathbf{n}) = \mathbf{Q}\mathbf{F}(\mathbf{Q}^\mathsf{T}\mathbf{Q})\mathbf{n} = \mathbf{Q}\mathbf{F}\mathbf{n} = \mathbf{Q}(\lambda\mathbf{n}) = \lambda(\mathbf{Q}\mathbf{n})$, using $\mathbf{Q}^\mathsf{T}\mathbf{Q} = \mathbf{I}$. And $\mathbf{Q}\mathbf{n} \ne \mathbf{0}$ because $\mathbf{Q}$ keeps lengths.

   </details>

## Before moving on
<!-- bite: 9567e5d7-f3ff-4b4b-a187-1ecb37217944 -->

You can compute invariants, cofactors and inverses, find principal values and directions, and work with orthogonal tensors. **Next:** [[continuum-mechanics/02d-differentiating-tensor-functions|02d — Differentiating Tensor Functions]].

## Related
<!-- bite: 79190951-0f43-4c42-932c-97cf81b2274e -->

- [[continuum-mechanics/05-stress|Stress]]: principal stresses in context
- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: questions 1(a) and 4

## About this lesson
<!-- bite: 4d324aac-71c0-4c47-af04-3f0d5c72b895 -->

**Level:** Intermediate. **Covers:** principal invariants by trace and by triple products, cofactor and inverse, the characteristic equation and its derivation, eigenvalues and principal stresses with directions, the spectral form, Cayley–Hamilton and the trace formula for the determinant, orthogonal and proper orthogonal tensors, and rotating a tensor. **Sources:** the SSG 431 course package (Chapter 2) and the 2025/26 paper. Every invariant, eigenpair, cofactor and rotation is checked, and the pictures drawn, by `scripts/diagrams/continuum_ssg431.py`. An optional part beside lesson 02.
