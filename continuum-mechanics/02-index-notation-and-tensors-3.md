---
id: 7d552813-5ad5-51ea-9828-1ce57b894bda
---

# Index Notation and Tensors 3: Tensors

**A tensor is a physical or geometric object whose components follow a fixed rule when the axes are turned, so that every choice of axes describes the same thing.**

## Before you start
<!-- bite: 0dde3970-8584-5681-ac0d-43f1d8d05ae3 -->

You should have worked through [[continuum-mechanics/02-index-notation-and-tensors-2|02 — Index Notation and Tensors 2]]. You need the matrix $\mathbf{Q}$ that turns axes, dyads, partial derivatives, and the eigenvalues of a small matrix.

This is part 3 of 3. After it you will be able to:

1. say what makes a table of numbers a tensor;
2. find a stress in turned axes;
3. split a tensor in the two standard ways;
4. find principal values and check them with invariants;
5. read derivatives written with a comma.

## What a tensor actually is
<!-- bite: 48d2a727-8bdc-48d5-87a9-efc2f5de85b6 -->

In part 2 the arrow stayed and its numbers changed. What about something that needs a whole table, such as stress?

> **A tensor is a physical or geometric object whose components transform in a specific way when you change coordinate systems.**

A list of numbers with several indices is only how you **write** it. What makes it a tensor is the rule. When $\mathbf{Q}$ takes the old axes to the new:

| Order | Example | Rule |
|---|---|---|
| 0, a scalar | temperature | $\phi' = \phi$ |
| 1, a vector | velocity | $a'_i = Q_{ij}a_j$ |
| 2 | stress | $\sigma'_{ij} = Q_{ik}Q_{jl}\,\sigma_{kl}$ |
| 4 | stiffness | $C'_{ijkl} = Q_{im}Q_{jn}Q_{ko}Q_{lp}\,C_{mnop}$ |

**One $Q$ for each index.** That is the whole pattern.

## Think of it like this
<!-- bite: e0b1f60b-3bc9-5e2f-9411-8921109c2326 -->

Two people stand on opposite sides of a house and draw it. The drawings differ, and both are right. If you know where each person stood, you can work out one drawing from the other. The house is the tensor, a drawing is its table of numbers, and the rule with $\mathbf{Q}$ takes you from drawing to drawing.

![One pull of 100 MPa seen from two sets of axes. Along the pull, the table is 100, 0, 0, 0. In axes turned by 45° it is 50, −50, −50, 50. The state of the material is the same; only the table has changed](images/ce-stress-tables.svg)

Where it stops matching: a drawing leaves out the back of the house. A tensor's table leaves out nothing, so any one of them is enough.

## Why the rule matters
<!-- bite: 85e4a7a0-65a1-5747-b550-c83177939cde -->

The stress at a point is a fact about the material. It can't depend on how you happened to lay your axes. The rule makes sure that two people with different axes are talking about the same thing.

**So a $3 \times 3$ table is not automatically a tensor.** Take the table of your marks in three subjects over three terms. Turning axes means nothing to it. If you write an equation with a table that doesn't follow the rule, it says something different in each set of axes, and it can't be a law of physics.

In [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/02-matrices|machine learning]] "tensor" means only an array with several indices, with no rule attached. The word is the same and the idea is looser.

## Worked example 1: a stress in turned axes
<!-- bite: 2b144cff-0a3c-5eaa-867b-a1401b6b109a -->

**What we know:** a sheet is pulled along $x_1$, so $\boldsymbol\sigma = \begin{bmatrix} 100 & 0 \\ 0 & 0 \end{bmatrix}$ MPa. Turn the axes by 45°, so $Q_{11} = Q_{12} = Q_{22} = 0.7071$ and $Q_{21} = -0.7071$.

**What we want:** $\sigma'_{11},\ \sigma'_{12} = ?$

Only $\sigma_{11}$ isn't zero, so the double sum has one term left:

$$\begin{aligned}
\sigma'_{11} &= Q_{1k}Q_{1l}\,\sigma_{kl} &&\text{keep the term with $k = l = 1$} \\
\sigma'_{11} &= Q_{11}Q_{11}\,\sigma_{11} &&\text{put the values in} \\
\sigma'_{11} &= 0.7071 \times 0.7071 \times 100 &&\text{multiply the first two} \\
\sigma'_{11} &= 0.5 \times 100 &&\text{multiply} \\
\sigma'_{11} &= \mathbf{50} \text{ MPa}
\end{aligned}$$

$$\begin{aligned}
\sigma'_{12} &= Q_{1k}Q_{2l}\,\sigma_{kl} &&\text{keep the term with $k = l = 1$} \\
\sigma'_{12} &= Q_{11}Q_{21}\,\sigma_{11} &&\text{put the values in} \\
\sigma'_{12} &= 0.7071 \times (-0.7071) \times 100 &&\text{multiply the first two} \\
\sigma'_{12} &= -0.5 \times 100 &&\text{multiply} \\
\sigma'_{12} &= \mathbf{-50} \text{ MPa}
\end{aligned}$$

In the same way $\sigma'_{22} = 50$. A shear has appeared, though nothing about the sheet has changed. These are the 50 and 50 that the slanted cut gave in lesson 01.

## Operations
<!-- bite: 0018715b-1789-44ef-a316-e88931f27c4f -->

| Written | Name | Result |
|---|---|---|
| $a_ib_i$ | inner product | scalar |
| $a_ib_j$ | outer product | order 2 |
| $\sigma_{ij}n_j$ | contraction | vector |
| $\sigma_{ij}\varepsilon_{ij}$ | double contraction | scalar |
| $\sigma_{ii}$ | trace | scalar, the same in all axes |

A **contraction** sets two indices equal and adds over them. **Each contraction lowers the order by two.** Count it on Hooke's law: $C_{ijkl}\varepsilon_{kl}$ starts with $4 + 2 = 6$ indices, two pairs are summed, and $6 - 4 = 2$ are left. That is the order of stress.

## Splitting a tensor: even and odd
<!-- bite: a0dc6b58-b6fc-5193-b908-99095f827e49 -->

Any second-order tensor splits in one way into a **symmetric** and an **antisymmetric** part:

$$A_{ij} = \underbrace{\tfrac{1}{2}(A_{ij} + A_{ji})}_{\text{symmetric}} + \underbrace{\tfrac{1}{2}(A_{ij} - A_{ji})}_{\text{antisymmetric}}$$

This is more than algebra. Split how the velocity changes from place to place, and the symmetric part is the real **stretching** while the antisymmetric part is plain **turning**. Only the first causes stress in a fluid. → [[continuum-mechanics/08-kinematics-of-deformation|Kinematics]]

In 3D a symmetric tensor has **6** different components and an antisymmetric one has 3. Three numbers make a vector, called the **axial vector**: for turning, it points along the axis.

## Splitting a tensor: size and shape
<!-- bite: 94c3fd2d-30b8-547e-a9e4-514f81d932da -->

The other split separates changing volume from changing shape:

$$\sigma_{ij} = \underbrace{\tfrac{1}{3}\sigma_{kk}\,\delta_{ij}}_{\text{hydrostatic}} + \underbrace{s_{ij}}_{\text{deviatoric}}$$

The first part is the same squeeze or pull in every direction. The second, the **deviator**, is what is left, and its trace is zero.

**Metals yield because of the deviator alone.** Deep-sea pressure crushes a hollow ball, but a solid steel ball down there doesn't yield: the pressure is the same from all sides, so its deviator is zero. → [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]

## Worked example 2: size and shape
<!-- bite: c79fd113-9599-5d9b-8645-911a995f6516 -->

**What we know:** a point has stresses $90$, $30$ and $0$ MPa along the three axes and no shear.

**What we want:** $s_{11},\ s_{22},\ s_{33} = ?$

1. **The even part:**

$$\begin{aligned}
\sigma_m &= \dfrac{\sigma_{11} + \sigma_{22} + \sigma_{33}}{3} &&\text{put the values in} \\
\sigma_m &= \dfrac{90 + 30 + 0}{3} &&\text{add} \\
\sigma_m &= \dfrac{120}{3} &&\text{divide} \\
\sigma_m &= 40 \text{ MPa}
\end{aligned}$$

2. **What is left:**

$$\begin{aligned}
s_{11} &= \sigma_{11} - \sigma_m &&\text{put the values in} \\
s_{11} &= 90 - 40 &&\text{subtract} \\
s_{11} &= \mathbf{50} \text{ MPa}
\end{aligned}$$

Take 40 from the other two in the same way: $s_{22} = \mathbf{-10}$ and $s_{33} = \mathbf{-40}$ MPa.

**Check:** $50 - 10 - 40 = 0$. A deviator always adds up to zero.

![Stresses of 90, 30 and 0 MPa split into two parts. The even part is 40 in every direction and changes the volume. The rest is 50, −10 and −40, adds up to zero, and changes the shape](images/ce-stress-split.svg)

## Eigenvalues, principal values, invariants
<!-- bite: 332e96aa-5462-4df4-a3e7-f02fe8364de5 -->

In worked example 1, turning the axes made a shear appear. Can you turn them so that all the shear **disappears**? For a symmetric tensor, always. You find the directions from the eigenvalue problem:

$$\sigma_{ij}n_j = \lambda\, n_i$$

It has three real eigenvalues, with directions at right angles to each other. For stress they are the **principal stresses** $\sigma_1 \geq \sigma_2 \geq \sigma_3$ and the **principal directions**. A brittle material cracks across the direction of $\sigma_1$, so most failure rules start here.

Three combinations stay the same however you turn the axes, the **invariants**:

$$I_1 = \sigma_{kk} \qquad I_2 = \tfrac{1}{2}(\sigma_{ii}\sigma_{jj} - \sigma_{ij}\sigma_{ij}) \qquad I_3 = \det(\boldsymbol\sigma)$$

**A law that must not depend on the axes is written with invariants.** For an isotropic material there is no other choice. → [[continuum-mechanics/13-constitutive-models|Constitutive Models]] The von Mises stress is built from one, which is why a single number can be compared with the yield stress whichever way the load points.

## Worked example 3: principal stresses in a plane
<!-- bite: 3d398e56-58f1-5239-85c9-fd83ae99bad5 -->

**What we know:** $\sigma_{11} = 50$, $\sigma_{22} = -30$ and $\sigma_{12} = 30$ MPa.

**What we want:** $\lambda_1,\ \lambda_2 = ?$

For a $2 \times 2$ symmetric table the eigenvalues are a middle value $m$ plus and minus a radius $r$.

1. **The middle:**

$$\begin{aligned}
m &= \dfrac{\sigma_{11} + \sigma_{22}}{2} &&\text{put the values in} \\
m &= \dfrac{50 - 30}{2} &&\text{subtract} \\
m &= \dfrac{20}{2} &&\text{divide} \\
m &= 10 \text{ MPa}
\end{aligned}$$

2. **The radius:**

$$\begin{aligned}
r &= \sqrt{\left(\dfrac{\sigma_{11} - \sigma_{22}}{2}\right)^2 + \sigma_{12}^2} &&\text{put the values in} \\
r &= \sqrt{\left(\dfrac{50 - (-30)}{2}\right)^2 + 30^2} &&\text{subtract} \\
r &= \sqrt{\left(\dfrac{80}{2}\right)^2 + 30^2} &&\text{divide} \\
r &= \sqrt{40^2 + 30^2} &&\text{square the 40} \\
r &= \sqrt{1600 + 30^2} &&\text{square the 30} \\
r &= \sqrt{1600 + 900} &&\text{add} \\
r &= \sqrt{2500} &&\text{take the root} \\
r &= 50 \text{ MPa}
\end{aligned}$$

3. **The principal stresses:**

$$\begin{aligned}
\lambda_1 &= m + r &&\text{put the values in} \\
\lambda_1 &= 10 + 50 &&\text{add} \\
\lambda_1 &= \mathbf{60} \text{ MPa}
\end{aligned}$$

$$\begin{aligned}
\lambda_2 &= m - r &&\text{put the values in} \\
\lambda_2 &= 10 - 50 &&\text{subtract} \\
\lambda_2 &= \mathbf{-40} \text{ MPa}
\end{aligned}$$

**Check with the invariants.** The trace: $50 - 30 = 20$, and $60 - 40 = 20$. The determinant: $50 \times (-30) - 30^2 = -2400$, and $60 \times (-40) = -2400$. Both agree.

## Tensor calculus
<!-- bite: b14d7f57-505f-4dc4-b70e-cef2bc1a65c8 -->

A comma in a subscript means a derivative: $\phi_{,i} \equiv \dfrac{\partial \phi}{\partial x_i}$. Everything you know from vector calculus gets shorter:

| Name | In symbols | With indices |
|---|---|---|
| gradient of a scalar | $\nabla\phi$ | $\phi_{,i}$ |
| divergence of a vector | $\nabla\cdot\mathbf{v}$ | $v_{i,i}$ |
| gradient of a vector | $\nabla\mathbf{v}$ | $v_{i,j}$ |
| divergence of a tensor | $\nabla\cdot\boldsymbol\sigma$ | $\sigma_{ij,j}$ |
| Laplacian | $\nabla^2\phi$ | $\phi_{,ii}$ |

**The one that matters most is $\sigma_{ij,j}$**: the net force of the stresses on each unit of volume, and the heart of the momentum balance.

**The divergence theorem** turns an integral over a surface into one over the volume inside:

$$\int_S \sigma_{ij}n_j\,dS = \int_V \sigma_{ij,j}\,dV$$

Every balance law in this course comes from one pattern: write it over a surface and a volume, use this theorem, and say that since any volume will do, the thing inside the integral must be zero. You will meet it four times in [[continuum-mechanics/12-conservation-laws|lesson 12]].

## Worked example 4: a divergence with commas
<!-- bite: 587284a4-cfa0-5aea-9163-1c000574222b -->

**What we know:** a flow in a plane has $v_1 = x_1^2$ and $v_2 = x_1x_2$. Is material spreading out at the point $(2, 1)$?

**What we want:** $v_{i,i} = ?$

$$\begin{aligned}
v_{i,i} &= v_{1,1} + v_{2,2} &&\text{take the two derivatives} \\
v_{i,i} &= 2x_1 + x_1 &&\text{add} \\
v_{i,i} &= 3x_1 &&\text{put $x_1 = 2$ in} \\
v_{i,i} &= 3 \times 2 &&\text{multiply} \\
v_{i,i} &= \mathbf{6}
\end{aligned}$$

It is positive, so yes: more flows out of a small region round the point than flows in.

## Practical advice
<!-- bite: 212c8e6f-0b94-4e07-b582-3695e8d28a62 -->

1. **Check the free indices on both sides.** It costs nothing and finds most mistakes.
2. **$\delta_{ii} = 3$, not 1.**
3. **Never let an index appear three times.** Rename the dummy.
4. **Learn the $\epsilon$-$\delta$ identity.** It settles most work with curls.
5. **Symmetric means** 6 components, real eigenvalues and directions at right angles. Almost every tensor in this course is symmetric.
6. **A law that can't depend on the axes** is written with invariants.
7. **Straight axes only.** In curved coordinates (cylinders, spheres) you meet two kinds of component, covariant and contravariant, and extra terms called Christoffel symbols. You need them for shells, and not in this course.

## Common pitfalls
<!-- bite: 97327a45-2886-5d63-b057-6d7b5e6fb77c -->

1. **Using one $Q$ on a table.** A second-order tensor needs two: $\mathbf{Q}\mathbf{T}\mathbf{Q}^\mathsf{T}$.
2. **Thinking a new shear stress means a new load.** It can come from turning the axes.
3. **Leaving out the $\tfrac13$** when you take the hydrostatic part away.
4. **Reading $v_{i,j}$ as a product.** The comma means a derivative.

## Check your understanding
<!-- bite: f82fdf9d-82c4-55ea-a331-fcacbb1f95dc -->

1. <!-- q: exact id="134d34d9-d63b-5b24-aa18-19d841c007f6" answer="40" -->
   A stress table has $\sigma_{11} = 80$ MPa and every other component 0. The axes are turned by 45°. What is $\sigma'_{11}$ in MPa?

   <details><summary>Answer</summary>

   **What we want:** $\sigma'_{11} = ?$

   $$\begin{aligned}
   \sigma'_{11} &= Q_{11}Q_{11}\,\sigma_{11} &&\text{put the values in} \\
   \sigma'_{11} &= 0.7071 \times 0.7071 \times 80 &&\text{multiply the first two} \\
   \sigma'_{11} &= 0.5 \times 80 &&\text{multiply} \\
   \sigma'_{11} &= 40 \text{ MPa}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="4fd995e5-88b5-5e08-a7a6-686562034adc" answer="20" -->
   Stresses of 60, 30 and 30 MPa act along the axes, with no shear. What is $s_{11}$, in MPa?

   <details><summary>Answer</summary>

   **What we want:** $s_{11} = ?$

   $$\begin{aligned}
   \sigma_m &= \dfrac{\sigma_{11} + \sigma_{22} + \sigma_{33}}{3} &&\text{put the values in} \\
   \sigma_m &= \dfrac{60 + 30 + 30}{3} &&\text{add} \\
   \sigma_m &= \dfrac{120}{3} &&\text{divide} \\
   \sigma_m &= 40 \text{ MPa}
   \end{aligned}$$

   $$\begin{aligned}
   s_{11} &= \sigma_{11} - \sigma_m &&\text{put the values in} \\
   s_{11} &= 60 - 40 &&\text{subtract} \\
   s_{11} &= 20 \text{ MPa}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="18ae58d6-2e6f-5a44-81d8-193f000de410" answer="110" -->
   In a plane, $\sigma_{11} = 90$, $\sigma_{22} = 30$ and $\sigma_{12} = 40$ MPa. What is the larger principal stress, in MPa?

   <details><summary>Answer</summary>

   **What we want:** $\lambda_1 = ?$

   The middle:

   $$\begin{aligned}
   m &= \dfrac{\sigma_{11} + \sigma_{22}}{2} &&\text{put the values in} \\
   m &= \dfrac{90 + 30}{2} &&\text{add} \\
   m &= \dfrac{120}{2} &&\text{divide} \\
   m &= 60 \text{ MPa}
   \end{aligned}$$

   The radius:

   $$\begin{aligned}
   r &= \sqrt{\left(\dfrac{\sigma_{11} - \sigma_{22}}{2}\right)^2 + \sigma_{12}^2} &&\text{put the values in} \\
   r &= \sqrt{\left(\dfrac{90 - 30}{2}\right)^2 + 40^2} &&\text{subtract} \\
   r &= \sqrt{\left(\dfrac{60}{2}\right)^2 + 40^2} &&\text{divide} \\
   r &= \sqrt{30^2 + 40^2} &&\text{square the 30} \\
   r &= \sqrt{900 + 40^2} &&\text{square the 40} \\
   r &= \sqrt{900 + 1600} &&\text{add} \\
   r &= \sqrt{2500} &&\text{take the root} \\
   r &= 50 \text{ MPa}
   \end{aligned}$$

   $$\begin{aligned}
   \lambda_1 &= m + r &&\text{put the values in} \\
   \lambda_1 &= 60 + 50 &&\text{add} \\
   \lambda_1 &= 110 \text{ MPa}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="344c16ed-ffcb-587c-a154-650d2268faa4" -->
   What is the order of $C_{ijkl}\,\varepsilon_{kl}$?

   - [ ] 0
   - [x] 2
   - [ ] 4
   - [ ] 6

   <details><summary>Answer</summary>

   $k$ and $l$ are summed. $i$ and $j$ are left free, so the order is 2.

   </details>

5. <!-- q: mcq id="77d141c8-6c43-560c-a301-02678c4a96bd" -->
   Two people measure the stress at one point with different axes. Which of these must they agree on?

   - [ ] $\sigma_{11}$
   - [ ] $\sigma_{12}$
   - [x] $\sigma_{11} + \sigma_{22} + \sigma_{33}$
   - [ ] the whole table

   <details><summary>Answer</summary>

   The trace is an invariant. Single components change when the axes turn.

   </details>

6. <!-- q: open id="33607d4f-8125-5f0e-b466-0a4342cbd367" -->
   A friend says, "Any $3 \times 3$ matrix is a tensor." What would you say?

   <details><summary>Answer</summary>

   A tensor is an object whose components follow the rule $T'_{ij} = Q_{ik}Q_{jl}T_{kl}$ when the axes turn. A matrix is only a table of numbers. A table of marks or prices has no axes to turn, so it is not a tensor. The numbers of a stress state do follow the rule, so they are the components of one.

   </details>

## Before moving on
<!-- bite: dc2b32dd-8f86-5d1b-9e6e-e314390a5897 -->

You have the language of the whole course. **Next:** [[continuum-mechanics/03-index-notation-by-hand|03 — Index Notation by Hand]]: practise it until it is easy. If it already is, go on to [[continuum-mechanics/08-kinematics-of-deformation|08 — Kinematics of Deformation]].

## Related
<!-- bite: 484eaf8a-5da5-5b42-bca9-43485fe27d46 -->

- [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]] — the first real use
- [[continuum-mechanics/11-stress|Stress]] — the tensor that makes all of this worth learning
- [[continuum-mechanics/05-invariants-eigenvalues-and-orthogonal-tensors|Invariants, Eigenvalues and Orthogonal Tensors]] — principal values of a full $3 \times 3$ table
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra for machine learning]] — eigenvalues once more
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 80015b39-a087-5206-83ed-aae826538045 -->

**Level:** Intermediate → Advanced. **Covers:** the transformation rule, contractions, the two splits, principal values, invariants and the comma notation.
