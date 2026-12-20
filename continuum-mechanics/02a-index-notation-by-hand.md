---
id: 11806a5e-992f-4807-9003-006f8e813f5a
---

# Index Notation by Hand

**This lesson practises index notation on paper: using the summation convention, the Kronecker delta and the alternating symbol to write vector products in components, and the ε–δ identity to prove vector identities in a few lines.**

## Before you start
<!-- bite: 87453c5c-9de5-4536-b39c-08cc66092d1c -->

You should have read [[continuum-mechanics/02-index-notation-and-tensors|Index Notation and Tensors]], which defines the summation convention, $\delta_{ij}$ and $\epsilon_{ijk}$. This part adds the worked practice the SSG 431 papers expect.

After this lesson you will be able to:

1. tell free indices from dummy indices and check an expression is well formed;
2. use the substitution rule of the Kronecker delta;
3. write dot, cross and triple products in index notation and evaluate them;
4. evaluate contractions of two alternating symbols;
5. prove vector identities with the ε–δ identity.

## What index notation by hand is
<!-- bite: 3ba67136-df34-4b55-a9c2-43cd8cea2d0c -->

Index notation replaces sums and vector pictures with symbols such as $a_i b_i$ and $\epsilon_{ijk} a_j b_k$. Doing it "by hand" means following a few strict rules, so that a long vector identity becomes a short chain of substitutions anyone can check.

This lesson drills the four tools in turn (the summation rules, $\delta_{ij}$, $\epsilon_{ijk}$ and the ε–δ identity) with worked examples and the proofs the course asks for.

## Think of it like this
<!-- bite: 9bb0a1b3-44a4-4ae1-b68d-5c0e1af8a313 -->

Index notation is bookkeeping for a shop with three tills. Instead of writing "till 1 times price 1, plus till 2 times price 2, plus till 3 times price 3", you write $q_i p_i$ and agree that a repeated letter means "add up over all three tills". The Kronecker delta is a rule that says "only the till with the same number counts", and the alternating symbol keeps track of which way round things go.

Where it stops matching: the letters are not the tills themselves. $i$ and $j$ are just labels, so $a_i b_i$ and $a_k b_k$ mean exactly the same thing.

## The rules for indices
<!-- bite: 43468528-fd50-48be-94b0-28d0803bacf3 -->

1. An index that appears **twice** in a term is a **dummy** (summed) index: $a_i b_i = a_1b_1 + a_2b_2 + a_3b_3$. Its letter can be changed freely.
2. An index that appears **once** in a term is **free**: it takes each value 1, 2, 3 in turn, so $v_i = A_{ij}x_j$ is three equations.
3. Every term of an equation must have the **same free indices**.
4. An index may **never appear more than twice** in one term: $a_ib_ic_i$ means nothing.

**Example:** $\sigma_{ij}n_j = \lambda n_i$ is well formed: $j$ is a dummy on the left, $i$ is free on both sides. $\sigma_{ij}n_j = \lambda n_j$ is not: the left side has free index $i$, the right side free index $j$.

## The Kronecker delta at work
<!-- bite: a652a328-c55e-4350-af86-d24a03ac9a79 -->

$\delta_{ij}$ is 1 when $i = j$ and 0 otherwise. Its one working rule, the **substitution rule**: multiplying by $\delta_{ij}$ and summing over $j$ replaces $j$ by $i$.

- $v_j\delta_{ij} = v_i$
- $A_{ik}\delta_{kj} = A_{ij}$
- $\delta_{ij}\delta_{jk} = \delta_{ik}$
- $\delta_{ii} = \delta_{11} + \delta_{22} + \delta_{33} = 3$
- $\delta_{ij}\delta_{ij} = \delta_{ii} = 3$

**Worked:** $\delta_{ij}\delta_{jk}\delta_{ki}$. Substitute $j \to i$ in the second delta: $\delta_{ik}\delta_{ki} = \delta_{ii} = 3$.

## Seeing the alternating symbol
<!-- bite: b4b6ad41-4ffc-421b-8ccd-e20a7da05dd8 -->

![The numbers 1, 2 and 3 placed clockwise round a circle with arrows 1 to 2, 2 to 3, 3 to 1. Reading with the arrows (123, 231, 312) gives plus one; against them (132, 321, 213) gives minus one; any repeated index gives zero. Only 6 of the 27 values are non-zero.](images/ssg431-epsilon.svg)

Swapping any two indices flips the sign: $\epsilon_{ijk} = -\epsilon_{jik}$. A symmetric quantity contracted with $\epsilon$ vanishes, for example $\epsilon_{ijk}\delta_{jk} = \epsilon_{ijj} = 0$, because every term has a repeated index.

## Products in index notation
<!-- bite: 1ea33abd-09e2-40c6-af14-0e744e06609b -->

- **Dot product:** $\mathbf{a}\cdot\mathbf{b} = a_ib_i$.
- **Cross product:** $(\mathbf{a}\times\mathbf{b})_i = \epsilon_{ijk}a_jb_k$.
- **Triple product:** $[\mathbf{a}, \mathbf{b}, \mathbf{c}] = (\mathbf{a}\times\mathbf{b})\cdot\mathbf{c} = \epsilon_{ijk}a_ib_jc_k$, which is the determinant with rows $\mathbf{a}$, $\mathbf{b}$, $\mathbf{c}$.

Cyclic order does not change the triple product, $[\mathbf{a}, \mathbf{b}, \mathbf{c}] = [\mathbf{b}, \mathbf{c}, \mathbf{a}]$, because $\epsilon_{ijk} = \epsilon_{jki}$; swapping two vectors flips its sign.

## Worked example 1: a triple product
<!-- bite: f4439666-8df6-4e09-b8b5-2afd34bc0e91 -->

**What we know:** $\mathbf{a} = (1, 2, 0)$, $\mathbf{b} = (0, 1, 3)$, $\mathbf{c} = (2, 0, 1)$.

**What we want:** $\epsilon_{ijk}a_ib_jc_k$.

**Work it out:** only the six non-zero $\epsilon$ terms survive:

- $+a_1b_2c_3 + a_2b_3c_1 + a_3b_1c_2 = 1 \cdot 1 \cdot 1 + 2 \cdot 3 \cdot 2 + 0 = 13$
- $-a_1b_3c_2 - a_3b_2c_1 - a_2b_1c_3 = -(1 \cdot 3 \cdot 0) - 0 - (2 \cdot 0 \cdot 1) = 0$

So $[\mathbf{a}, \mathbf{b}, \mathbf{c}] = 13$, and $[\mathbf{b}, \mathbf{c}, \mathbf{a}] = 13$, $[\mathbf{b}, \mathbf{a}, \mathbf{c}] = -13$.

## Contracting two alternating symbols
<!-- bite: fc81f709-2bfd-4285-ab78-41ae3021d43a -->

The working identity is the **ε–δ identity**, with one index shared in the first place:

$\epsilon_{ijk}\epsilon_{imn} = \delta_{jm}\delta_{kn} - \delta_{jn}\delta_{km}$.

Set $m = j$ (sum): $\epsilon_{ijk}\epsilon_{ijn} = 3\delta_{kn} - \delta_{kn} = 2\delta_{kn}$. Set $n = k$ too: $\epsilon_{ijk}\epsilon_{ijk} = 2\delta_{kk} = 6$.

**Before using it, put the shared index first** in both symbols, using cyclic shifts (which keep the sign): $\epsilon_{kij}\epsilon_{kmn}$ is already in shape; $\epsilon_{jki}\epsilon_{imn}$ becomes $\epsilon_{ijk}\epsilon_{imn}$.

## Worked example 2: proving BAC–CAB
<!-- bite: ca325c3d-946f-4eba-b9c6-71a00a762b8b -->

**Claim:** $\mathbf{a}\times(\mathbf{b}\times\mathbf{c}) = \mathbf{b}(\mathbf{a}\cdot\mathbf{c}) - \mathbf{c}(\mathbf{a}\cdot\mathbf{b})$.

**Proof:**

1. $[\mathbf{a}\times(\mathbf{b}\times\mathbf{c})]_i = \epsilon_{ijk}a_j(\mathbf{b}\times\mathbf{c})_k = \epsilon_{ijk}a_j\epsilon_{kmn}b_mc_n$.
2. Shift the first symbol cyclically so $k$ leads: $\epsilon_{ijk} = \epsilon_{kij}$.
3. ε–δ: $\epsilon_{kij}\epsilon_{kmn} = \delta_{im}\delta_{jn} - \delta_{in}\delta_{jm}$.
4. Substitute: $(\delta_{im}\delta_{jn} - \delta_{in}\delta_{jm})a_jb_mc_n = b_i(a_jc_j) - c_i(a_jb_j)$.
5. That is $\mathbf{b}(\mathbf{a}\cdot\mathbf{c}) - \mathbf{c}(\mathbf{a}\cdot\mathbf{b})$. ∎

**Numbers:** with the vectors of example 1, $\mathbf{b}\times\mathbf{c} = (1, 6, -2)$, $\mathbf{a}\cdot\mathbf{c} = 2$, $\mathbf{a}\cdot\mathbf{b} = 2$, so both sides give $2(0, 1, 3) - 2(2, 0, 1) = (-4, 2, 4)$.

## Worked example 3: the Lagrange identity
<!-- bite: f683c2d8-c9f5-43d6-8126-a1ed3470e614 -->

**Claim:** $(\mathbf{a}\times\mathbf{b})\cdot(\mathbf{c}\times\mathbf{d}) = (\mathbf{a}\cdot\mathbf{c})(\mathbf{b}\cdot\mathbf{d}) - (\mathbf{a}\cdot\mathbf{d})(\mathbf{b}\cdot\mathbf{c})$.

**Proof:**

1. Left side $= \epsilon_{ijk}a_jb_k\,\epsilon_{imn}c_md_n$.
2. ε–δ: $(\delta_{jm}\delta_{kn} - \delta_{jn}\delta_{km})a_jb_kc_md_n$.
3. Substitute: $a_jc_j\,b_kd_k - a_jd_j\,b_kc_k$, which is the right side. ∎

Setting $\mathbf{c} = \mathbf{a}$, $\mathbf{d} = \mathbf{b}$ gives $|\mathbf{a}\times\mathbf{b}|^2 = |\mathbf{a}|^2|\mathbf{b}|^2 - (\mathbf{a}\cdot\mathbf{b})^2$.

## Your turn: evaluate and prove
<!-- bite: 4e6c0434-6068-4ff2-8ec8-c2cd308b97c5 -->

(a) Evaluate $\epsilon_{1jk}\epsilon_{1jk}$ (no sum on 1). (b) Show that $\epsilon_{ijk}a_ia_j = 0$ for any vector $\mathbf{a}$.

<details><summary>Check</summary>

(a) The non-zero terms are $\epsilon_{123}^2$ and $\epsilon_{132}^2$, so the value is 2. (b) $a_ia_j$ is symmetric in $i, j$ and $\epsilon_{ijk}$ is antisymmetric, so swapping the dummy names $i \leftrightarrow j$ gives the same sum with a minus sign: $S = -S$, so $S = 0$. This is $\mathbf{a}\times\mathbf{a} = \mathbf{0}$ in index form.

</details>

## Common pitfalls
<!-- bite: f5659f47-9286-4e81-bdc9-1d01be402f34 -->

1. **An index three times.** $a_ib_ic_i$ has no meaning; rename one pair first.
2. **Mismatched free indices.** Every term must carry the same free indices.
3. **Using ε–δ with the shared index in the wrong place.** Cycle both symbols until the shared index leads; a non-cyclic swap changes the sign.
4. **Forgetting $\delta_{ii} = 3$.** It is a sum, not 1.

## Check your understanding
<!-- bite: ffe62c63-763a-46f2-976d-88016873ba24 -->

1. <!-- q: mcq id="bbb6fc10-950c-4811-bda7-fd2ad66447d7" -->
   What is $\epsilon_{ijk}\epsilon_{ijk}$?

   - [ ] 3
   - [ ] 1
   - [x] 6
   - [ ] 27

   <details><summary>Answer</summary>

   $2\delta_{kk} = 6$: the six non-zero values, each squared to 1.

   </details>

2. <!-- q: mcq id="691d9788-0247-409a-a4ee-3175e4c17af1" -->
   Which expression is well formed?

   - [ ] $A_{ij}x_j = b_j$
   - [x] $A_{ij}x_j = b_i$
   - [ ] $A_{ii}x_i = b_i$
   - [ ] $a_ib_ic_i = d$

   <details><summary>Answer</summary>

   $A_{ij}x_j = b_i$ has free index $i$ on both sides and $j$ used twice. The others repeat an index three times or mismatch the free indices.

   </details>

3. <!-- q: open id="5ef03031-b941-4455-b110-ba1f4ec46181" -->
   Use index notation to show that $\mathbf{a}\cdot(\mathbf{b}\times\mathbf{c}) = \mathbf{b}\cdot(\mathbf{c}\times\mathbf{a})$.

   <details><summary>Answer</summary>

   $\mathbf{a}\cdot(\mathbf{b}\times\mathbf{c}) = a_i\epsilon_{ijk}b_jc_k$. A cyclic shift keeps the sign, $\epsilon_{ijk} = \epsilon_{jki}$, so this is $b_j\epsilon_{jki}c_ka_i = \mathbf{b}\cdot(\mathbf{c}\times\mathbf{a})$.

   </details>

## Before moving on
<!-- bite: 5b4d3424-c935-4f27-bfa0-6e2911747e86 -->

You can manipulate $\delta_{ij}$ and $\epsilon_{ijk}$ and prove identities with ε–δ. **Next:** [[continuum-mechanics/02b-dyads-components-and-decompositions|02b — Dyads, Components and Decompositions]].

## Related
<!-- bite: c694c83a-8215-4611-bdcd-16d6f897dbb3 -->

- [[continuum-mechanics/02-index-notation-and-tensors|Index Notation and Tensors]]: the definitions this lesson practises
- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: the past questions

## About this lesson
<!-- bite: a25bc7b3-fe2e-4252-bfdb-52ed847509ef -->

**Level:** Intermediate. **Covers:** free and dummy indices, the Kronecker delta's substitution rule, the alternating symbol, dot, cross and triple products in components, contractions of two alternating symbols, and proofs of BAC–CAB and the Lagrange identity. **Sources:** the SSG 431 course package (Chapter 1, review of vectors). Every identity is checked over all index values, and the picture drawn, by `scripts/diagrams/continuum_ssg431.py`. An optional part (letter suffix) beside lesson 02, so nothing is renumbered.
