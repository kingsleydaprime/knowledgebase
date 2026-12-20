---
id: e485d8e8-2d29-4a71-9862-caa4fea34967
---

# Dyads, Components and Decompositions

**A second-order tensor is a linear map from vectors to vectors; the dyad $\mathbf{u}\otimes\mathbf{v}$ is the simplest one, every tensor is a sum of dyads, and every tensor splits into symmetric and skew parts and into spherical and deviatoric parts.**

## Before you start
<!-- bite: 1263a1ca-f9f0-429c-bed3-96d2ef6d7678 -->

You should have worked through [[continuum-mechanics/02a-index-notation-by-hand|02a — Index Notation by Hand]].

After this lesson you will be able to:

1. say what makes a tensor a linear map, and find its components;
2. apply a dyad to a vector, and multiply chains of dyads;
3. write $\mathbf{a}\otimes\mathbf{b}$ as a matrix and find its trace;
4. find the transpose, and the symmetric, skew, spherical and deviatoric parts of a tensor;
5. build the vector cross $(\mathbf{u}\times)$ of a vector and recover the axial vector of a skew tensor.

## What a tensor and a dyad are
<!-- bite: ff6c974d-af3c-4318-8a71-695ac0c070b0 -->

A **second-order tensor** $\mathbf{T}$ is a linear transformation of vectors into vectors: $\mathbf{T}(\alpha\mathbf{a} + \beta\mathbf{b}) = \alpha\mathbf{T}\mathbf{a} + \beta\mathbf{T}\mathbf{b}$. Stress turns a normal into a traction; the deformation gradient turns a material fibre into its deformed shape.

The **dyad** $\mathbf{u}\otimes\mathbf{v}$ is defined by what it does to a vector:

$(\mathbf{u}\otimes\mathbf{v})\mathbf{w} = (\mathbf{v}\cdot\mathbf{w})\,\mathbf{u}$.

This lesson builds components, products of dyads and the standard splits from that one definition.

## Think of it like this
<!-- bite: 3c41e167-7448-465c-abbf-af9f91965c3e -->

A dyad is a machine with an input sensor and an output nozzle. The sensor $\mathbf{v}$ measures how much of the incoming vector lines up with it; the nozzle $\mathbf{u}$ always sprays in the same direction. Whatever you feed in, the output points along $\mathbf{u}$; only its size changes.

Where it stops matching: a general tensor is a sum of several such machines, so its output can point in any direction.

## Seeing a dyad act
<!-- bite: d02416a2-a7de-482e-bb16-7fb2b1493d00 -->

![Vectors in the plane: u = (2, 1), v = (1, 1), w = (1, 2). The dyad u ⊗ v sends w to (v · w)u = 3u = (6, 3), which lies along u.](images/ssg431-dyad.svg)

## Components
<!-- bite: a4c9be54-8a3e-42d6-a080-b5f5a6f48f37 -->

In an orthonormal basis $\{\mathbf{e}_1, \mathbf{e}_2, \mathbf{e}_3\}$, every tensor is a sum of the nine basis dyads:

$\mathbf{T} = T_{ij}\,\mathbf{e}_i\otimes\mathbf{e}_j$, with $T_{ij} = \mathbf{e}_i\cdot\mathbf{T}\mathbf{e}_j$.

The identity is $\mathbf{I} = \delta_{ij}\,\mathbf{e}_i\otimes\mathbf{e}_j = \mathbf{e}_i\otimes\mathbf{e}_i$. The components of a dyad are $(\mathbf{a}\otimes\mathbf{b})_{ij} = a_ib_j$: a column times a row.

## Worked example 1: a dyad and its trace (2025/26 Q2c)
<!-- bite: 4c6c1098-00e2-4604-9df9-a0bb1e986f27 -->

**What we know:** $\mathbf{a} = 3\mathbf{e}_1 + \mathbf{e}_2 - 2\mathbf{e}_3$, $\mathbf{b} = \mathbf{e}_1 - 3\mathbf{e}_2 + 4\mathbf{e}_3$.

**What we want:** $\mathbf{a}\otimes\mathbf{b}$ and its trace.

**Work it out:** row $i$ is $a_i$ times $(1, -3, 4)$:

| | $j = 1$ | $j = 2$ | $j = 3$ |
| :--- | :--- | :--- | :--- |
| $i = 1$ | 3 | −9 | 12 |
| $i = 2$ | 1 | −3 | 4 |
| $i = 3$ | −2 | 6 | −8 |

$\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) = 3 - 3 - 8 = -8$, which equals $\mathbf{a}\cdot\mathbf{b} = 3 - 3 - 8$. In general $\operatorname{tr}(\mathbf{u}\otimes\mathbf{v}) = \mathbf{u}\cdot\mathbf{v}$.

## Chains of dyads
<!-- bite: d6fff08e-b5b8-4ef7-a208-6b47cfd05342 -->

Applying $(\mathbf{c}\otimes\mathbf{d})$ and then $(\mathbf{a}\otimes\mathbf{b})$ to a vector $\mathbf{w}$: $(\mathbf{a}\otimes\mathbf{b})(\mathbf{d}\cdot\mathbf{w})\mathbf{c} = (\mathbf{b}\cdot\mathbf{c})(\mathbf{d}\cdot\mathbf{w})\mathbf{a}$. So

$(\mathbf{a}\otimes\mathbf{b})(\mathbf{c}\otimes\mathbf{d}) = (\mathbf{b}\cdot\mathbf{c})\,\mathbf{a}\otimes\mathbf{d}$.

**Rule for any chain:** keep the first and last vectors, and multiply by the dot products of each pair of neighbouring inner vectors. For basis dyads, $(\mathbf{e}_\alpha\otimes\mathbf{e}_\beta)(\mathbf{e}_i\otimes\mathbf{e}_j) = \delta_{\beta i}\,\mathbf{e}_\alpha\otimes\mathbf{e}_j$, which gives the matrix product: $\mathbf{S}\mathbf{T} = S_{ik}T_{kj}\,\mathbf{e}_i\otimes\mathbf{e}_j$.

## Worked example 2: a chain of four dyads (2025/26 Q1b)
<!-- bite: c4130e0c-f507-4b75-84f0-3ee1fe879c37 -->

**Show:** $(\mathbf{e}_\alpha\otimes\mathbf{e}_\beta)(\mathbf{e}_m\otimes\mathbf{e}_n)(\mathbf{e}_p\otimes\mathbf{e}_q)(\mathbf{e}_i\otimes\mathbf{e}_j) = (\mathbf{e}_\alpha\otimes\mathbf{e}_j)(\mathbf{e}_\beta\cdot\mathbf{e}_m)(\mathbf{e}_n\cdot\mathbf{e}_p)(\mathbf{e}_q\cdot\mathbf{e}_i)$.

**Proof:** apply the two-dyad rule from the left.

1. First pair: $(\mathbf{e}_\beta\cdot\mathbf{e}_m)\,\mathbf{e}_\alpha\otimes\mathbf{e}_n = \delta_{\beta m}\,\mathbf{e}_\alpha\otimes\mathbf{e}_n$.
2. With the third: $\delta_{\beta m}(\mathbf{e}_n\cdot\mathbf{e}_p)\,\mathbf{e}_\alpha\otimes\mathbf{e}_q = \delta_{\beta m}\delta_{np}\,\mathbf{e}_\alpha\otimes\mathbf{e}_q$.
3. With the fourth: $\delta_{\beta m}\delta_{np}\delta_{qi}\,\mathbf{e}_\alpha\otimes\mathbf{e}_j$.
4. The deltas are the three dot products, so this is the right-hand side. ∎

## Transpose, symmetric and skew parts
<!-- bite: 392519c0-f700-497c-9c5c-67bf2a40824b -->

The **transpose** is defined by $\mathbf{u}\cdot\mathbf{T}\mathbf{v} = \mathbf{v}\cdot\mathbf{T}^\mathsf{T}\mathbf{u}$ for all $\mathbf{u}, \mathbf{v}$; in components $(\mathbf{T}^\mathsf{T})_{ij} = T_{ji}$, and $(\mathbf{a}\otimes\mathbf{b})^\mathsf{T} = \mathbf{b}\otimes\mathbf{a}$.

Every tensor splits uniquely into a **symmetric** part and a **skew** part:

$\mathbf{T} = \tfrac12(\mathbf{T} + \mathbf{T}^\mathsf{T}) + \tfrac12(\mathbf{T} - \mathbf{T}^\mathsf{T})$.

The **tensor scalar product** is $\mathbf{S}:\mathbf{T} = \operatorname{tr}(\mathbf{S}^\mathsf{T}\mathbf{T}) = S_{ij}T_{ij}$; a symmetric tensor and a skew tensor always give $\mathbf{S}:\mathbf{W} = 0$.

## Spherical and deviatoric parts
<!-- bite: 10e48ff4-71b0-4fb8-ada8-1c135d6979ec -->

The **spherical** part is $\operatorname{sph}\mathbf{T} = \tfrac13(\operatorname{tr}\mathbf{T})\,\mathbf{I}$, and the **deviatoric** part is $\operatorname{dev}\mathbf{T} = \mathbf{T} - \operatorname{sph}\mathbf{T}$, whose trace is zero. A tensor is called **deviatoric** if its trace is zero. In stress, the spherical part is the pressure (it changes volume) and the deviator changes shape.

## Worked example 3: the four parts
<!-- bite: e6054d88-9531-4db4-8e27-4f6c7f70c366 -->

**Symmetric and skew:** for $\mathbf{T} = \begin{bmatrix} 1 & 2 & 0 \\ 4 & 3 & 1 \\ 2 & -1 & 5 \end{bmatrix}$,

- symmetric part $\begin{bmatrix} 1 & 3 & 1 \\ 3 & 3 & 0 \\ 1 & 0 & 5 \end{bmatrix}$ (average of $T_{ij}$ and $T_{ji}$);
- skew part $\mathbf{W} = \begin{bmatrix} 0 & -1 & -1 \\ 1 & 0 & 1 \\ 1 & -1 & 0 \end{bmatrix}$ (half the difference). They add back to $\mathbf{T}$.

**Spherical and deviatoric:** for the symmetric $\mathbf{S} = \begin{bmatrix} 4 & 1 & 0 \\ 1 & 2 & 3 \\ 0 & 3 & 0 \end{bmatrix}$, $\operatorname{tr}\mathbf{S} = 6$, so $\operatorname{sph}\mathbf{S} = 2\mathbf{I}$ and $\operatorname{dev}\mathbf{S} = \begin{bmatrix} 2 & 1 & 0 \\ 1 & 0 & 3 \\ 0 & 3 & -2 \end{bmatrix}$, trace 0.

## The vector cross and the axial vector
<!-- bite: e23dc07e-be86-4a4c-b18a-a6a7c649b4fa -->

A skew tensor has only three independent components, so it can be stored as a vector. For a vector $\mathbf{u}$ the **vector cross** $(\mathbf{u}\times)$ is the skew tensor with $(\mathbf{u}\times)\mathbf{v} = \mathbf{u}\times\mathbf{v}$ for every $\mathbf{v}$. Its components are $(\mathbf{u}\times)_{ij} = \epsilon_{i\alpha j}u_\alpha$:

$(\mathbf{u}\times) = \begin{bmatrix} 0 & -u_3 & u_2 \\ u_3 & 0 & -u_1 \\ -u_2 & u_1 & 0 \end{bmatrix}$.

Going back, the **axial vector** of a skew tensor $\boldsymbol{\Omega}$ is $u_k = -\tfrac12\epsilon_{ijk}\Omega_{ij}$. For the skew part $\mathbf{W}$ above this gives $\mathbf{u} = (-1, -1, 1)$, and indeed $(\mathbf{u}\times) = \mathbf{W}$.

## Worked example 4: vector cross, and is it deviatoric? (2025/26 Q5a)
<!-- bite: ba48c223-7103-4cce-971f-fda9beda2ffd -->

**What we know:** $\mathbf{u} = \mathbf{e}_1 + 4\mathbf{e}_2 - 3\mathbf{e}_3$.

**Put in the values:** $u_1 = 1$, $u_2 = 4$, $u_3 = -3$:

$(\mathbf{u}\times) = \begin{bmatrix} 0 & 3 & 4 \\ -3 & 0 & -1 \\ -4 & 1 & 0 \end{bmatrix}$.

**Check:** with $\mathbf{v} = \mathbf{e}_1$, the first column $(0, -3, -4)$ equals $\mathbf{u}\times\mathbf{e}_1 = (0, -3, -4)$.

**Deviatoric?** Its trace is $0 + 0 + 0 = 0$, so its spherical part is zero: **yes, it is deviatoric**. Every skew tensor is.

## Your turn: a vector cross
<!-- bite: f0e95821-99df-421e-8f37-e388efb5c42b -->

Write $(\mathbf{u}\times)$ for $\mathbf{u} = (2, 0, 1)$, and check one column against a cross product.

<details><summary>Check</summary>

$(\mathbf{u}\times) = \begin{bmatrix} 0 & -1 & 0 \\ 1 & 0 & -2 \\ 0 & 2 & 0 \end{bmatrix}$. Second column: $\mathbf{u}\times\mathbf{e}_2 = (-u_3, 0, u_1) = (-1, 0, 2)$. ✓

</details>

## Common pitfalls
<!-- bite: 78253100-dec9-46f3-a124-37ecb3cdeac9 -->

1. **Writing $(\mathbf{u}\otimes\mathbf{v})\mathbf{w} = (\mathbf{u}\cdot\mathbf{w})\mathbf{v}$.** The vector next to $\mathbf{w}$ (here $\mathbf{v}$) is the one dotted.
2. **Multiplying chains in the wrong place.** Only neighbouring inner vectors are dotted; the outer two survive.
3. **Confusing trace zero with skew.** A skew tensor has trace zero, but a trace-zero tensor need not be skew ($\operatorname{dev}\mathbf{S}$ above is symmetric).
4. **A sign error in $(\mathbf{u}\times)$.** Check one column against $\mathbf{u}\times\mathbf{e}_j$.

## Check your understanding
<!-- bite: 234af1d6-a363-477b-b03e-5c8dec2d0815 -->

1. <!-- q: mcq id="6885febb-92a3-401a-9194-a7b697cc360d" -->
   What is $(\mathbf{a}\otimes\mathbf{b})(\mathbf{c}\otimes\mathbf{d})$?

   - [ ] $(\mathbf{a}\cdot\mathbf{d})\,\mathbf{b}\otimes\mathbf{c}$
   - [x] $(\mathbf{b}\cdot\mathbf{c})\,\mathbf{a}\otimes\mathbf{d}$
   - [ ] $(\mathbf{a}\cdot\mathbf{c})\,\mathbf{b}\otimes\mathbf{d}$
   - [ ] $\mathbf{a}\otimes\mathbf{b}\otimes\mathbf{c}\otimes\mathbf{d}$

   <details><summary>Answer</summary>

   Keep the outer vectors $\mathbf{a}$ and $\mathbf{d}$; dot the inner pair $\mathbf{b}\cdot\mathbf{c}$.

   </details>

2. <!-- q: mcq id="0bd2b1e3-3785-49df-9758-bf39d4567945" -->
   What is $\operatorname{tr}(\mathbf{u}\otimes\mathbf{v})$?

   - [ ] $|\mathbf{u}||\mathbf{v}|$
   - [x] $\mathbf{u}\cdot\mathbf{v}$
   - [ ] $\mathbf{u}\times\mathbf{v}$
   - [ ] 3

   <details><summary>Answer</summary>

   The diagonal is $u_1v_1, u_2v_2, u_3v_3$, which adds to $\mathbf{u}\cdot\mathbf{v}$.

   </details>

3. <!-- q: open id="c3777b02-0591-47c1-b250-34e270e7ef6b" -->
   Show that the symmetric and skew parts of any tensor are orthogonal, that is $\operatorname{sym}\mathbf{T} : \operatorname{skw}\mathbf{T} = 0$.

   <details><summary>Answer</summary>

   Let $S_{ij} = S_{ji}$ and $W_{ij} = -W_{ji}$. Then $\mathbf{S}:\mathbf{W} = S_{ij}W_{ij}$. Renaming the dummy indices $i \leftrightarrow j$ gives $S_{ji}W_{ji} = S_{ij}(-W_{ij}) = -\mathbf{S}:\mathbf{W}$. A number equal to its own negative is zero.

   </details>

## Before moving on
<!-- bite: da12767e-f93a-4a6e-9ab7-8689e98b5a27 -->

You can work with dyads, components and the standard splits. **Next:** [[continuum-mechanics/02c-invariants-eigenvalues-and-orthogonal-tensors|02c — Invariants, Eigenvalues and Orthogonal Tensors]].

## Related
<!-- bite: 696c77d5-460f-4ca3-95c7-1e9c260cc517 -->

- [[continuum-mechanics/02-index-notation-and-tensors|Index Notation and Tensors]]: dyads and the splits in brief
- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: questions 1(b), 2(c) and 5(a)

## About this lesson
<!-- bite: d3c8d26f-f41e-470d-a8d7-050e704cfce6 -->

**Level:** Intermediate. **Covers:** tensors as linear maps, dyads and components, chains of dyads, transpose, the tensor scalar product, symmetric and skew parts, spherical and deviatoric parts, the vector cross and the axial vector. **Sources:** the SSG 431 course package (Chapter 2, tensor algebra) and the 2025/26 paper. Every tensor here is multiplied out, and the dyad chain checked for all index values, by `scripts/diagrams/continuum_ssg431.py`, which also draws the picture. An optional part (letter suffix) beside lesson 02.
