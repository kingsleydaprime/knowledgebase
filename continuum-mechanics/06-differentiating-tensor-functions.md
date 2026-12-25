---
id: 1e025eef-8769-473c-a8d6-f088bd6bfdc8
---

# Differentiating Tensor Functions

**The Gateaux differential turns the derivative of any function of scalars, vectors or tensors into one ordinary derivative along a direction; matching it to a product with the direction gives the Fréchet derivative, which is how the derivatives of the trace, the invariants and the determinant are found.**

## Before you start
<!-- bite: 45b35873-398d-4238-a34a-385dfd3de98c -->

You should have worked through [[continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors|05 — Invariants, Eigenvalues and Orthogonal Tensors]], and be comfortable with ordinary derivatives and the product rule.

After this lesson you will be able to:

1. compute a Gateaux differential as an ordinary derivative;
2. read off the Fréchet derivative (gradient) for scalar, vector and tensor arguments;
3. derive $\partial\operatorname{tr}\mathbf{S}/\partial\mathbf{S}$, $\partial\operatorname{tr}(\mathbf{S}^2)/\partial\mathbf{S}$ and the derivatives of $I_2$, $I_3$ and $\log\det\mathbf{T}$;
4. differentiate traces of products, such as $\operatorname{tr}(\mathbf{A}\mathbf{S}^\mathsf{T}\mathbf{B}^\mathsf{T})$;
5. check a derivative in components.

## What differentiating a tensor function is
<!-- bite: 1c6469cc-4a92-4737-bbff-114207851dd4 -->

Constitutive models write energy and stress as functions of tensors: a strain-energy $W(\mathbf{C})$ depends on the invariants of the Cauchy–Green tensor, and the stress is its derivative. So we need "the derivative of a scalar with respect to a tensor": a tensor $\partial f/\partial\mathbf{S}$ whose components are $\partial f/\partial S_{ij}$.

The **Gateaux differential** gives a single method that works for every kind of argument.

## Think of it like this
<!-- bite: 235323d7-61b9-4088-bced-918dc0ed6e54 -->

You are standing on a hillside in fog and want to know how steep it is. You cannot see the whole hill, but you can take one small step in a chosen direction and see how much you rose. That rise per step is the Gateaux differential: the slope **along one direction**.

If you know the rise for every direction you could step, you know the gradient: the one arrow that, dotted with your step, gives the rise. Where it stops matching: for a tensor argument the "directions" are themselves tensors, and the "dot" is the tensor scalar product $\mathbf{A}:\mathbf{B}$.

## The Gateaux differential
<!-- bite: 01b90767-ce9a-40c5-a8e1-c1b24d75a43c -->

For a function $F$ at a point $x$ (a scalar, vector or tensor) and a direction $h$ of the same kind,

$DF(x, h) = \displaystyle\lim_{\alpha\to 0}\frac{F(x + \alpha h) - F(x)}{\alpha} = \left.\frac{d}{d\alpha}F(x + \alpha h)\right|_{\alpha = 0}$.

Three facts make it easy to use:

1. it is **one ordinary derivative** in the scalar $\alpha$, so the product and chain rules apply;
2. it is **linear in the direction** $h$;
3. there is one value for each direction, and the derivative collects them all.

## Seeing the Gateaux differential
<!-- bite: b9375719-e485-4aca-9f7c-b2b0c1544274 -->

![A graph of f(S + αH) against α for f(S) = tr S², S = diag(1, 2) and direction H = I: the curve (1 + α)² + (2 + α)² passes through 5 at α = 0, where its tangent has slope 6. The slope is the Gateaux differential.](images/ssg431-gateaux.svg)

**Worked:** $f(\mathbf{S}) = \operatorname{tr}(\mathbf{S}^2)$ with $\mathbf{S} = \operatorname{diag}(1, 2)$ and $\mathbf{H} = \mathbf{I}$: $f(\mathbf{S} + \alpha\mathbf{I}) = (1 + \alpha)^2 + (2 + \alpha)^2$, whose derivative at $\alpha = 0$ is $2 + 4 = 6$. The formula derived below, $2\mathbf{S}^\mathsf{T}:\mathbf{H} = 2\operatorname{tr}\mathbf{S} = 6$, agrees.

## The Fréchet derivative
<!-- bite: eca0f0ba-a8ca-4c75-9a1c-b7d5522ad64e -->

The **Fréchet derivative** (gradient) $\operatorname{grad}F(x)$ is the object that turns every direction into its Gateaux differential:

$\operatorname{grad}F(x) \bullet h = DF(x, h)$ for every $h$.

The product "•" depends on the types:

| $F$ | argument | $\operatorname{grad}F$ is | product • |
| :--- | :--- | :--- | :--- |
| scalar | scalar | scalar | multiplication |
| scalar | vector | vector | dot product |
| scalar | tensor | tensor | tensor scalar product $:$ |
| vector | vector | tensor | tensor acting on the vector |
| tensor | scalar | tensor | scalar multiplication |
| tensor | tensor | fourth-order tensor | contraction |

**The method:** compute $DF$ by one ordinary derivative, then rearrange it into "something • $h$"; the something is the derivative.

## Worked example 1: a scalar of a vector
<!-- bite: f0d47349-8ae7-49f6-a93e-59f40620a4d2 -->

**Function:** $\phi(\mathbf{x}) = \mathbf{x}\cdot\mathbf{x}$.

1. $\phi(\mathbf{x} + \alpha\mathbf{h}) = \mathbf{x}\cdot\mathbf{x} + 2\alpha\,\mathbf{x}\cdot\mathbf{h} + \alpha^2\,\mathbf{h}\cdot\mathbf{h}$.
2. $D\phi = \dfrac{d}{d\alpha}(\dots)\Big|_0 = 2\,\mathbf{x}\cdot\mathbf{h}$.
3. Match with $\operatorname{grad}\phi\cdot\mathbf{h}$: $\operatorname{grad}\phi = 2\mathbf{x}$.

**Numbers:** at $\mathbf{x} = (1, 2, -1)$ in the direction $\mathbf{h} = (0.5, 0, 2)$, $D\phi = 2(0.5 + 0 - 2) = -3$.

## Worked example 2: traces
<!-- bite: a1fa9d5b-8cbf-40a3-810b-3aaafc44db26 -->

**$\operatorname{tr}\mathbf{S}$:** $\operatorname{tr}(\mathbf{S} + \alpha\mathbf{H}) = \operatorname{tr}\mathbf{S} + \alpha\operatorname{tr}\mathbf{H}$, so $D = \operatorname{tr}\mathbf{H} = \mathbf{I}:\mathbf{H}$, and

$\dfrac{\partial\operatorname{tr}\mathbf{S}}{\partial\mathbf{S}} = \mathbf{I}$.

**$\operatorname{tr}(\mathbf{S}^2)$:** by the product rule, $D = \operatorname{tr}(\mathbf{H}\mathbf{S} + \mathbf{S}\mathbf{H}) = 2\operatorname{tr}(\mathbf{S}\mathbf{H})$. Since $\operatorname{tr}(\mathbf{S}\mathbf{H}) = \mathbf{S}^\mathsf{T}:\mathbf{H}$,

$\dfrac{\partial\operatorname{tr}(\mathbf{S}^2)}{\partial\mathbf{S}} = 2\mathbf{S}^\mathsf{T}$.

The same steps give $\partial\operatorname{tr}(\mathbf{S}^k)/\partial\mathbf{S} = k(\mathbf{S}^\mathsf{T})^{k-1}$.

## Worked example 3: the second invariant
<!-- bite: 7cd88a1a-8dc7-4828-aec0-59113d034e76 -->

$I_2 = \tfrac12\left[(\operatorname{tr}\mathbf{S})^2 - \operatorname{tr}(\mathbf{S}^2)\right]$. Differentiate each part along $\mathbf{H}$:

1. $D(\operatorname{tr}\mathbf{S})^2 = 2\operatorname{tr}\mathbf{S}\,\operatorname{tr}\mathbf{H} = 2I_1\,\mathbf{I}:\mathbf{H}$;
2. $D\operatorname{tr}(\mathbf{S}^2) = 2\mathbf{S}^\mathsf{T}:\mathbf{H}$;
3. so $DI_2 = (I_1\mathbf{I} - \mathbf{S}^\mathsf{T}):\mathbf{H}$, and

$\dfrac{\partial I_2}{\partial\mathbf{S}} = I_1\mathbf{I} - \mathbf{S}^\mathsf{T}$, which is $I_1\mathbf{I} - \mathbf{S}$ when $\mathbf{S}$ is symmetric.

## Worked example 4: the determinant
<!-- bite: a2f18aeb-6b90-4d51-b626-50bee7dc7866 -->

**By Cayley–Hamilton** ([[continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors|lesson 05]]): $I_3 = \tfrac16\left[(\operatorname{tr}\mathbf{S})^3 - 3\operatorname{tr}\mathbf{S}\operatorname{tr}(\mathbf{S}^2) + 2\operatorname{tr}(\mathbf{S}^3)\right]$. Differentiate term by term with the trace results:

$\dfrac{\partial I_3}{\partial\mathbf{S}} = \tfrac16\left[3I_1^2\mathbf{I} - 3\operatorname{tr}(\mathbf{S}^2)\mathbf{I} - 6I_1\mathbf{S}^\mathsf{T} + 6(\mathbf{S}^\mathsf{T})^2\right] = I_2\mathbf{I} - I_1\mathbf{S}^\mathsf{T} + (\mathbf{S}^\mathsf{T})^2$,

using $\tfrac12(I_1^2 - \operatorname{tr}\mathbf{S}^2) = I_2$. Cayley–Hamilton again turns this into the cofactor:

$\dfrac{\partial\det\mathbf{S}}{\partial\mathbf{S}} = \mathbf{S}^c = (\det\mathbf{S})\,\mathbf{S}^{-\mathsf{T}}$, which is $I_3\mathbf{S}^{-1}$ for symmetric $\mathbf{S}$.

**Logarithm:** by the chain rule, $\dfrac{\partial\log\det\mathbf{T}}{\partial\mathbf{T}} = \dfrac{1}{\det\mathbf{T}}(\det\mathbf{T})\mathbf{T}^{-\mathsf{T}} = \mathbf{T}^{-\mathsf{T}}$.

## Seeing the determinant's slope
<!-- bite: 35f23f99-4d17-4a55-bd09-50ec2ced9b2c -->

![The determinant of S + αH for S = diag(2, 3) and H = I: f(α) = (2 + α)(3 + α) = 6 + 5α + α². The slope at α = 0 is 5, and that slope is the Gateaux differential D det(S)[H] = 5. The cofactor matrix of S is diag(3, 2), and 3×1 + 2×1 = 5.](images/cn-det-deriv.svg)

**Read it:** the tangent (dashed) at α = 0 has slope 5. Walk S one step in the direction H = I and det grows by 5 per unit step — the cofactor formula prices that walk without you taking it.

## Traces of products
<!-- bite: ecf3aea1-fd6f-4a58-8632-c6d9cfa29986 -->

Two results used in the papers, both from $D\operatorname{tr}(\mathbf{C}\mathbf{S}) = \operatorname{tr}(\mathbf{C}\mathbf{H}) = \mathbf{C}^\mathsf{T}:\mathbf{H}$, so $\partial\operatorname{tr}(\mathbf{C}\mathbf{S})/\partial\mathbf{S} = \mathbf{C}^\mathsf{T}$:

- $\operatorname{tr}(\mathbf{A}\mathbf{S}\mathbf{B}^\mathsf{T}) = \operatorname{tr}(\mathbf{B}^\mathsf{T}\mathbf{A}\mathbf{S})$ (cycle the product), so $\dfrac{\partial}{\partial\mathbf{S}}\operatorname{tr}(\mathbf{A}\mathbf{S}\mathbf{B}^\mathsf{T}) = (\mathbf{B}^\mathsf{T}\mathbf{A})^\mathsf{T} = \mathbf{A}^\mathsf{T}\mathbf{B}$.
- $\operatorname{tr}(\mathbf{A}\mathbf{S}^\mathsf{T}\mathbf{B}^\mathsf{T})$: take the transpose inside the trace (it does not change a trace), $\operatorname{tr}(\mathbf{B}\mathbf{S}\mathbf{A}^\mathsf{T}) = \operatorname{tr}(\mathbf{A}^\mathsf{T}\mathbf{B}\mathbf{S})$, so $\dfrac{\partial}{\partial\mathbf{S}}\operatorname{tr}(\mathbf{A}\mathbf{S}^\mathsf{T}\mathbf{B}^\mathsf{T}) = (\mathbf{A}^\mathsf{T}\mathbf{B})^\mathsf{T} = \mathbf{B}^\mathsf{T}\mathbf{A}$.

## Checking in components
<!-- bite: 2729cc31-320b-4ace-9862-ab833889a24c -->

For symmetric $\mathbf{S}$ the same results come from differentiating components with $\partial S_{\alpha\beta}/\partial S_{ij} = \delta_{i\alpha}\delta_{j\beta}$:

1. $\dfrac{\partial I_1}{\partial S_{ij}} = \dfrac{\partial S_{\alpha\alpha}}{\partial S_{ij}} = \delta_{i\alpha}\delta_{\alpha j} = \delta_{ij}$, so $\mathbf{I}$.
2. $\dfrac{\partial I_2}{\partial S_{ij}} = \tfrac12\dfrac{\partial}{\partial S_{ij}}(S_{\alpha\alpha}S_{\beta\beta} - S_{\alpha\beta}S_{\beta\alpha}) = \tfrac12(2\delta_{ij}S_{\beta\beta} - 2S_{ji}) = I_1\delta_{ij} - S_{ji}$, which is $I_1\delta_{ij} - S_{ij}$ for symmetric $\mathbf{S}$.
3. $\det\mathbf{S} = \tfrac16\epsilon_{ijk}\epsilon_{rst}S_{ir}S_{js}S_{kt}$; differentiating each of the three equal factors gives $\tfrac12\epsilon_{i\alpha\beta}\epsilon_{jmn}S_{\alpha m}S_{\beta n}$, the cofactor.

## Your turn: a trace of a cube
<!-- bite: 80d15bb0-4d6e-4b0f-9a84-a41460dbde7a -->

Use $\partial\operatorname{tr}(\mathbf{S}^3)/\partial\mathbf{S} = 3(\mathbf{S}^\mathsf{T})^2$ at $\mathbf{S} = \operatorname{diag}(1, 2, 3)$. What is the derivative, and what does it say about $\partial\operatorname{tr}(\mathbf{S}^3)/\partial S_{22}$?

<details><summary>Check</summary>

$3\operatorname{diag}(1, 4, 9) = \operatorname{diag}(3, 12, 27)$. The $(2,2)$ entry is 12: increasing $S_{22}$ from 2 by a small $\delta$ raises $\operatorname{tr}(\mathbf{S}^3) = 1 + 8 + 27$ by about $3 \cdot 2^2\delta = 12\delta$.

</details>

## Common pitfalls
<!-- bite: 00f996fe-c11f-41b3-b99f-ba6e7eece38c -->

1. **Dropping the transpose.** $\partial\operatorname{tr}(\mathbf{S}^2)/\partial\mathbf{S} = 2\mathbf{S}^\mathsf{T}$, not $2\mathbf{S}$, unless $\mathbf{S}$ is symmetric.
2. **Swapping the invariants.** For symmetric $\mathbf{S}$, $\partial I_2/\partial\mathbf{S} = I_1\mathbf{I} - \mathbf{S}$ and $\partial I_3/\partial\mathbf{S} = I_3\mathbf{S}^{-1}$; writing $I_2$ in either place is wrong.
3. **Forgetting it is linear in the direction.** If your $DF$ has $\mathbf{H}$ squared, you have not set $\alpha = 0$.
4. **Cycling a trace wrongly.** $\operatorname{tr}(\mathbf{ABC}) = \operatorname{tr}(\mathbf{BCA})$, but not $\operatorname{tr}(\mathbf{BAC})$.

## Check your understanding
<!-- bite: 5b28fe25-3dab-4e70-a83a-d81529a5cb54 -->

1. <!-- q: mcq id="d13dd53c-0d9e-4590-bc89-5aa77457ab07" -->
   What is $\partial I_1/\partial\mathbf{S}$?

   - [ ] $\mathbf{S}$
   - [x] $\mathbf{I}$
   - [ ] $3$
   - [ ] $\mathbf{S}^\mathsf{T}$

   <details><summary>Answer</summary>

   $D\operatorname{tr}\mathbf{S} = \operatorname{tr}\mathbf{H} = \mathbf{I}:\mathbf{H}$, so the derivative is $\mathbf{I}$.

   </details>

2. <!-- q: mcq id="dd900c7c-cc5b-4ee1-93a4-66207cb5e939" -->
   What is $\partial\log\det\mathbf{T}/\partial\mathbf{T}$?

   - [ ] $\mathbf{T}^{-1}$
   - [x] $\mathbf{T}^{-\mathsf{T}}$
   - [ ] $\det\mathbf{T}\,\mathbf{I}$
   - [ ] $\mathbf{T}^c$

   <details><summary>Answer</summary>

   $\partial\det\mathbf{T}/\partial\mathbf{T} = (\det\mathbf{T})\mathbf{T}^{-\mathsf{T}}$; dividing by $\det\mathbf{T}$ leaves $\mathbf{T}^{-\mathsf{T}}$.

   </details>

3. <!-- q: open id="afa6e362-b7d9-470a-bd25-40da060e51be" -->
   Using the Gateaux differential, show that $\partial I_2/\partial\mathbf{S} = (\operatorname{tr}\mathbf{S})\mathbf{I} - \mathbf{S}^\mathsf{T}$, explaining each step.

   <details><summary>Answer</summary>

   $I_2(\mathbf{S} + \alpha\mathbf{H}) = \tfrac12[(\operatorname{tr}\mathbf{S} + \alpha\operatorname{tr}\mathbf{H})^2 - \operatorname{tr}((\mathbf{S} + \alpha\mathbf{H})^2)]$. Differentiate with respect to $\alpha$ and set $\alpha = 0$: $DI_2 = \operatorname{tr}\mathbf{S}\operatorname{tr}\mathbf{H} - \tfrac12\operatorname{tr}(\mathbf{S}\mathbf{H} + \mathbf{H}\mathbf{S}) = \operatorname{tr}\mathbf{S}\,(\mathbf{I}:\mathbf{H}) - \operatorname{tr}(\mathbf{S}\mathbf{H})$. Write $\operatorname{tr}(\mathbf{S}\mathbf{H}) = \mathbf{S}^\mathsf{T}:\mathbf{H}$, so $DI_2 = [(\operatorname{tr}\mathbf{S})\mathbf{I} - \mathbf{S}^\mathsf{T}]:\mathbf{H}$ for every $\mathbf{H}$, which identifies the derivative.

   </details>

## Before moving on
<!-- bite: 7fad64a3-776a-4edc-a480-5f2093a9bd7b -->

You can differentiate scalar functions of tensors by the Gateaux method and know the standard results. **Next:** [[continuum-mechanics/07-field-identities-in-index-notation|07 — Field Identities in Index Notation]].

## Related
<!-- bite: 54dc0b29-01ce-4abb-a979-577d1fa120a4 -->

- [[continuum-mechanics/16-finite-deformation|Finite Deformation]]: strain energies as functions of the invariants, differentiated to get stress
- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: question 3 and Class Assignment 2

## About this lesson
<!-- bite: d97cde88-7cae-4245-8e32-c7d4fe8443d2 -->

**Level:** Advanced. **Covers:** the Gateaux differential, the Fréchet derivative for each kind of argument, derivatives of the trace, of $\operatorname{tr}\mathbf{S}^k$, of $I_2$, of $I_3$ and of $\log\det\mathbf{T}$, traces of products, and component checks. **Sources:** the SSG 431 course package (Chapter 3, tensor calculus), Class Assignment 2 and the 2025/26 paper. Every derivative is tested against finite differences, and the picture drawn, by `scripts/diagrams/continuum_ssg431.py`.
