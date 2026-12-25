---
id: c46e3f2a-5d2c-4fcf-ad03-8eef7904deb8
---

# Field Identities in Index Notation

**The gradient, divergence and curl of scalar, vector and tensor fields are written in index notation with a comma for each derivative; with the product rule and the ε–δ identity, every vector-calculus identity, such as grad(u × v) or curl(φv), is proved in a few lines.**

## Before you start
<!-- bite: 40951fad-f77b-4d30-86b4-f37a32fa0199 -->

You should have worked through [[continuum-mechanics/06-differentiating-tensor-functions|06 — Differentiating Tensor Functions]] and [[continuum-mechanics/03-index-notation-by-hand|03 — Index Notation by Hand]], and know partial derivatives.

After this lesson you will be able to:

1. write grad, div and curl of scalar, vector and tensor fields in index notation;
2. say what order of tensor each operation produces;
3. prove product-rule identities for div, grad and curl;
4. prove $\operatorname{grad}(\mathbf{u}\times\mathbf{v}) = (\mathbf{u}\times)\operatorname{grad}\mathbf{v} - (\mathbf{v}\times)\operatorname{grad}\mathbf{u}$ and $\operatorname{curl}(\phi\mathbf{v}) = \phi\operatorname{curl}\mathbf{v} + \operatorname{grad}\phi\times\mathbf{v}$;
5. check an identity with numbers at a point.

## What field identities are
<!-- bite: bb961878-97d3-4076-bd40-8b0bcc52f58d -->

A **field** gives a value at every point: temperature is a scalar field $\phi(\mathbf{x})$, velocity a vector field $\mathbf{v}(\mathbf{x})$, stress a tensor field. The **comma convention** writes a partial derivative as a comma: $\phi_{,i} = \partial\phi/\partial x_i$, $v_{i,j} = \partial v_i/\partial x_j$.

A **field identity** rewrites a derivative of a product, such as $\operatorname{curl}(\phi\mathbf{v})$, in terms of simpler derivatives. They are used constantly when the balance laws are rearranged.

## Think of it like this
<!-- bite: b4a6b0f1-6ee6-4983-ac00-c9daf1b3e7df -->

Picture a map of a hilly park. The **gradient** at each spot is an arrow pointing straight uphill, longer where the slope is steep. The **divergence** of a wind field says whether air is spreading out from a spot (positive) or piling in (negative). The **curl** says whether a little paper windmill placed there would spin, and which way.

Where it stops matching: the park is two-dimensional, and the curl needs three dimensions; but the rules in index notation are the same in any number of dimensions for grad and div.

## The operations
<!-- bite: be7bea30-6371-4f2e-88a8-8905d7e653dd -->

| Operation | On | Gives | Index form |
| :--- | :--- | :--- | :--- |
| $\operatorname{grad}\phi$ | scalar | vector | $\phi_{,i}\,\mathbf{e}_i$ |
| $\operatorname{grad}\mathbf{v}$ | vector | tensor | $v_{i,j}\,\mathbf{e}_i\otimes\mathbf{e}_j$ |
| $\operatorname{div}\mathbf{v}$ | vector | scalar | $v_{i,i} = \operatorname{tr}\operatorname{grad}\mathbf{v}$ |
| $\operatorname{div}\mathbf{T}$ | tensor | vector | $T_{ij,j}\,\mathbf{e}_i$ |
| $\operatorname{curl}\mathbf{v}$ | vector | vector | $\epsilon_{ijk}v_{k,j}\,\mathbf{e}_i$ |

The gradient raises the order by one; the divergence lowers it by one (it is the trace of the gradient, contracting the new index); a scalar has no divergence. The velocity gradient $\operatorname{grad}\mathbf{v}$ is the tensor met again in kinematics.

## Seeing a gradient
<!-- bite: d2fa1681-c100-41ea-b94c-3c8436e5091f -->

![Level curves of φ = x₁x₂, which are hyperbolas, with arrows of grad φ = (x₂, x₁) at a grid of points. The arrows cross the level curves at right angles, pointing towards larger φ, and are longer further from the origin.](images/ssg431-gradient.svg)

## Two facts that do most of the work
<!-- bite: 1b51148a-11b6-4048-816c-559d2217eb3c -->

1. **The product rule** for commas: $(ab)_{,j} = a_{,j}b + ab_{,j}$, for any components.
2. **Mixed partial derivatives commute**, $v_{k,ji} = v_{k,ij}$, so a second derivative is symmetric in its two indices, and anything symmetric contracted with $\epsilon$ vanishes. That is why $\operatorname{div}\operatorname{curl}\mathbf{v} = \epsilon_{ijk}v_{k,ji} = 0$ and $\operatorname{curl}\operatorname{grad}\phi = \epsilon_{ijk}\phi_{,kj} = \mathbf{0}$.

## Worked example 1: div(φv) and grad(u · v)
<!-- bite: 38088f32-e326-4167-8497-7f81d2fb1646 -->

**$\operatorname{div}(\phi\mathbf{v}) = \operatorname{grad}\phi\cdot\mathbf{v} + \phi\operatorname{div}\mathbf{v}$:**

$(\phi v_i)_{,i} = \phi_{,i}v_i + \phi v_{i,i}$. ∎

**$\operatorname{grad}(\mathbf{u}\cdot\mathbf{v}) = (\operatorname{grad}\mathbf{u})^\mathsf{T}\mathbf{v} + (\operatorname{grad}\mathbf{v})^\mathsf{T}\mathbf{u}$:**

$(u_kv_k)_{,i} = u_{k,i}v_k + u_kv_{k,i}$. The first term is $(\operatorname{grad}\mathbf{u})_{ki}v_k = [(\operatorname{grad}\mathbf{u})^\mathsf{T}\mathbf{v}]_i$, and likewise the second. ∎

## Worked example 2: grad(u × v) (2025/26 Q2a)
<!-- bite: 494e1181-b59b-4c61-a673-4da7c700588b -->

**Show:** $\operatorname{grad}(\mathbf{u}\times\mathbf{v}) = (\mathbf{u}\times)\operatorname{grad}\mathbf{v} - (\mathbf{v}\times)\operatorname{grad}\mathbf{u}$.

**Proof:** the $(i, l)$ component of the left side is the derivative of $(\mathbf{u}\times\mathbf{v})_i = \epsilon_{ijk}u_jv_k$:

1. $(\epsilon_{ijk}u_jv_k)_{,l} = \epsilon_{ijk}u_{j,l}v_k + \epsilon_{ijk}u_jv_{k,l}$ (product rule).
2. Second term: $(\mathbf{u}\times)_{ik} = \epsilon_{ijk}u_j$ ([[continuum-mechanics/04-dyads-components-and-decompositions|lesson 04]]), so $\epsilon_{ijk}u_jv_{k,l} = (\mathbf{u}\times)_{ik}(\operatorname{grad}\mathbf{v})_{kl} = [(\mathbf{u}\times)\operatorname{grad}\mathbf{v}]_{il}$.
3. First term: swap $j$ and $k$ in $\epsilon$, which flips its sign: $\epsilon_{ijk}u_{j,l}v_k = -\epsilon_{ikj}v_ku_{j,l} = -(\mathbf{v}\times)_{ij}(\operatorname{grad}\mathbf{u})_{jl}$.
4. Together: $[(\mathbf{u}\times)\operatorname{grad}\mathbf{v} - (\mathbf{v}\times)\operatorname{grad}\mathbf{u}]_{il}$. ∎

## Worked example 3: curl(φv) (2025/26 Q2b)
<!-- bite: 07576298-9126-481a-aeaa-9be3d55f9d62 -->

**Show:** $\operatorname{curl}(\phi\mathbf{v}) = \phi\operatorname{curl}\mathbf{v} + \operatorname{grad}\phi\times\mathbf{v}$.

**Proof:**

1. $[\operatorname{curl}(\phi\mathbf{v})]_i = \epsilon_{ijk}(\phi v_k)_{,j}$.
2. Product rule: $= \epsilon_{ijk}\phi_{,j}v_k + \phi\,\epsilon_{ijk}v_{k,j}$.
3. The first term is $(\operatorname{grad}\phi\times\mathbf{v})_i$ (a cross product of $\phi_{,j}$ and $v_k$); the second is $\phi(\operatorname{curl}\mathbf{v})_i$. ∎

## Worked example 4: checking curl(φv) with numbers
<!-- bite: 7e3f968a-e913-4dc7-8259-34812f80810e -->

**What we know:** $\phi = x_1x_2 + x_3^2$, $\mathbf{v} = (x_3,\ x_1x_2,\ x_2^2)$, at the point $(1, 2, -1)$.

**The pieces at the point:**

1. $\phi = 2 + 1 = 3$; $\operatorname{grad}\phi = (x_2, x_1, 2x_3) = (2, 1, -2)$; $\mathbf{v} = (-1, 2, 4)$.
2. $\operatorname{curl}\mathbf{v} = (v_{3,2} - v_{2,3},\ v_{1,3} - v_{3,1},\ v_{2,1} - v_{1,2}) = (2x_2,\ 1,\ x_2) = (4, 1, 2)$.
3. $\operatorname{grad}\phi\times\mathbf{v} = (2, 1, -2)\times(-1, 2, 4) = (1 \cdot 4 - (-2) \cdot 2,\ (-2)(-1) - 2 \cdot 4,\ 2 \cdot 2 - 1 \cdot (-1)) = (8, -6, 5)$.

**Right side:** $3(4, 1, 2) + (8, -6, 5) = (20, -3, 11)$. Computing $\operatorname{curl}(\phi\mathbf{v})$ directly gives the same, $(20, -3, 11)$. Similarly $\operatorname{div}(\phi\mathbf{v}) = \operatorname{grad}\phi\cdot\mathbf{v} + \phi\operatorname{div}\mathbf{v} = (-2 + 2 - 8) + 3 \cdot 1 = -5$.

## Seeing the numbers at one point
<!-- bite: 4ab11c79-e8a8-4ff1-b917-e6d1960de593 -->

![Contours of φ = x₁x₂ + x₃² in the plane x₂ = 2, with gradient arrows crossing them at right angles. At the point (1, 2, −1), marked in red, φ = 3 and the arrow shows the x₁ and x₃ parts of grad φ = (2, 1, −2). There curl v = (4, 1, 2) and curl(φv) = (12, 3, 6) + (8, −6, 5) = (20, −3, 11).](images/cn-curl-check.svg)

**Read it:** along each grey curve $\phi$ keeps the same value. The red arrow leaves its curve at a right angle, two parts along $x_1$ and two parts down $x_3$. The third part of the gradient, 1 along $x_2$, points out of the page, so the picture can't show it.

## More identities
<!-- bite: 160d0206-aa6b-4058-b776-ae0d73d567eb -->

All proved the same way (product rule, then rename into known forms):

- $\operatorname{div}(\mathbf{u}\times\mathbf{v}) = \mathbf{v}\cdot\operatorname{curl}\mathbf{u} - \mathbf{u}\cdot\operatorname{curl}\mathbf{v}$
- $\operatorname{div}(\mathbf{u}\otimes\mathbf{v}) = (\operatorname{grad}\mathbf{u})\mathbf{v} + (\operatorname{div}\mathbf{v})\mathbf{u}$
- $\operatorname{div}(\phi\mathbf{T}) = \phi\operatorname{div}\mathbf{T} + \mathbf{T}\operatorname{grad}\phi$
- $\operatorname{curl}\operatorname{curl}\mathbf{v} = \operatorname{grad}\operatorname{div}\mathbf{v} - \nabla^2\mathbf{v}$ (use ε–δ)

**Proof of the second:** $(u_iv_j)_{,j} = u_{i,j}v_j + u_iv_{j,j}$: the first term is $(\operatorname{grad}\mathbf{u})\mathbf{v}$, the second $(\operatorname{div}\mathbf{v})\mathbf{u}$. ∎

## Your turn: div(u × v)
<!-- bite: 56af6346-fbf7-4745-a585-8a51fe0dbc3b -->

Prove $\operatorname{div}(\mathbf{u}\times\mathbf{v}) = \mathbf{v}\cdot\operatorname{curl}\mathbf{u} - \mathbf{u}\cdot\operatorname{curl}\mathbf{v}$.

<details><summary>Check</summary>

$(\epsilon_{ijk}u_jv_k)_{,i} = \epsilon_{ijk}u_{j,i}v_k + \epsilon_{ijk}u_jv_{k,i}$. First term: cycle to $\epsilon_{kij}u_{j,i}v_k = v_k(\operatorname{curl}\mathbf{u})_k$. Second: $\epsilon_{ijk} = -\epsilon_{jik}$, so it is $-u_j\epsilon_{jik}v_{k,i} = -u_j(\operatorname{curl}\mathbf{v})_j$. ∎

</details>

## Common pitfalls
<!-- bite: db56e336-ec68-4f83-a6fe-61c7274b264c -->

1. **The order in $\operatorname{grad}\mathbf{v}$.** $(\operatorname{grad}\mathbf{v})_{ij} = v_{i,j}$: the derivative index is second. Swapping gives the transpose, and identities then come out wrong.
2. **Curl index order.** $(\operatorname{curl}\mathbf{v})_i = \epsilon_{ijk}v_{k,j}$; writing $v_{j,k}$ flips the sign.
3. **Forgetting the product rule.** Every comma on a product makes two terms.
4. **Taking the divergence of a scalar.** It is not defined; the gradient is.

## Check your understanding
<!-- bite: 9491080e-805c-4aec-9435-9dac3199449e -->

1. <!-- q: mcq id="9b2d63f6-c46b-4c16-9655-404459c2ae31" -->
   What kind of quantity is $\operatorname{grad}\mathbf{v}$ for a vector field $\mathbf{v}$?

   - [ ] a scalar
   - [ ] a vector
   - [x] a second-order tensor
   - [ ] a third-order tensor

   <details><summary>Answer</summary>

   The gradient raises the order by one: $v_{i,j}\,\mathbf{e}_i\otimes\mathbf{e}_j$.

   </details>

2. <!-- q: mcq id="81b60234-565d-4aef-8a26-091788ab7241" -->
   Why is $\operatorname{div}\operatorname{curl}\mathbf{v} = 0$?

   - [ ] because $\mathbf{v}$ is constant
   - [x] because mixed second derivatives are symmetric and $\epsilon_{ijk}$ is antisymmetric
   - [ ] because the curl is always zero
   - [ ] because the divergence of a vector is a vector

   <details><summary>Answer</summary>

   $\epsilon_{ijk}v_{k,ji}$: $v_{k,ji}$ is symmetric in $i, j$, $\epsilon_{ijk}$ antisymmetric, so the sum is zero.

   </details>

3. <!-- q: open id="c8684d74-3fb6-4865-9132-8ed14b191cd6" -->
   Show that $\operatorname{curl}(\phi\mathbf{v}) = \phi\operatorname{curl}\mathbf{v} + (\operatorname{grad}\phi)\times\mathbf{v}$.

   <details><summary>Answer</summary>

   $[\operatorname{curl}(\phi\mathbf{v})]_i = \epsilon_{ijk}(\phi v_k)_{,j} = \epsilon_{ijk}\phi_{,j}v_k + \phi\epsilon_{ijk}v_{k,j}$ by the product rule. The first term is the $i$ component of $\operatorname{grad}\phi\times\mathbf{v}$, and the second is $\phi$ times the $i$ component of $\operatorname{curl}\mathbf{v}$.

   </details>

## Before moving on
<!-- bite: 0fe9948a-281e-44a3-ad89-b0df9fd8e17b -->

You can write and prove field identities in index notation. **Next:** [[continuum-mechanics/08-kinematics-of-deformation|08 — Kinematics of Deformation]], where the velocity gradient and the deformation gradient appear.

## Related
<!-- bite: ff9298a1-c6bd-4489-ab20-1d08e3af37d1 -->

- [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]]: the comma convention and the divergence theorem
- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: question 2

## About this lesson
<!-- bite: 8bc6da1f-a57b-4f29-957f-84520726fcd2 -->

**Level:** Advanced. **Covers:** the comma convention, gradient, divergence and curl of scalar, vector and tensor fields, the symmetry of second derivatives, and proofs of the product identities including grad(u × v) and curl(φv), with a numeric check. **Sources:** the SSG 431 course package (Chapter 3, Examples 3.13 to 3.20) and the 2025/26 paper. Every identity is tested by finite differences at a point, and the picture drawn, by `scripts/diagrams/continuum_ssg431.py`.
