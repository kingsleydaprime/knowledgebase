---
id: 2083a301-d08d-49ca-ac97-e9436e1d1782
---

# Kinematics and Strain by Hand

**Kinematics by hand means taking a motion $\mathbf{x} = \boldsymbol{\chi}(\mathbf{X}, t)$ and working out, with numbers, its inverse, its displacement both ways, its deformation gradient $\mathbf{F}$, the strains $\mathbf{C}$ and $\mathbf{E}$, the polar decomposition and the velocity gradient.**

## Before you start
<!-- bite: 8b8dfacf-234d-4018-8554-4a751925f70d -->

You should have read [[continuum-mechanics/08-kinematics-of-deformation|08 — Kinematics of Deformation]] and [[continuum-mechanics/09-strain-measures|09 — Strain Measures]], and be able to multiply and invert 3 × 3 matrices.

After this lesson you will be able to:

1. invert a motion to get the Eulerian (spatial) description;
2. write the displacement in material and in spatial form;
3. compute $\mathbf{F}$ and $J = \det\mathbf{F}$ and say what happens to a block;
4. compute $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F}$ and $\mathbf{E} = \tfrac12(\mathbf{C} - \mathbf{I})$, and show a rotation gives no strain;
5. split a simple $\mathbf{F}$ into a rotation and a stretch;
6. split a velocity gradient into $\mathbf{D}$ and $\mathbf{W}$.

## What kinematics by hand is
<!-- bite: 1eb69e58-8f39-4cbb-b630-aad0a0cd6d55 -->

A **motion** tells you where each particle, labelled by its starting position $\mathbf{X}$, is at time $t$: $\mathbf{x} = \boldsymbol{\chi}(\mathbf{X}, t)$. That is the **Lagrangian** (material) description. Solving for $\mathbf{X}$ in terms of $\mathbf{x}$ gives the **Eulerian** (spatial) description. The **displacement** is $\mathbf{u} = \mathbf{x} - \mathbf{X}$, and can be written in either set of variables.

The **deformation gradient** $F_{iJ} = \partial x_i/\partial X_J$ holds everything about the local stretching and turning. Everything after it is arithmetic on $\mathbf{F}$.

## Think of it like this
<!-- bite: 9fb79f47-9319-483f-a359-240a5d9a9669 -->

Think of a class photo taken twice: once at the start of the year, once at the end. The Lagrangian view follows each student: "the student who started in seat 3 is now in seat 7". The Eulerian view watches each seat: "seat 7 now holds the student who started in seat 3". The displacement is how far each student moved; $\mathbf{F}$ is how the gaps between neighbours changed.

Where it stops matching: students jump about, but in a continuum neighbours stay neighbours, which is why $\mathbf{F}$ exists and $J > 0$.

## Worked example 1: inverting a motion (2025/26 Q6a)
<!-- bite: 28578248-7256-4f06-beae-28a3cc2172fa -->

**What we know:** $x_1 = X_1e^t + X_3(e^t - 1)$, $x_2 = X_2 + X_3(e^t - e^{-t})$, $x_3 = X_3$.

**Inverse (Eulerian form):**

1. The third line gives $X_3 = x_3$ at once.
2. Put that into the first: $X_1e^t = x_1 - x_3(e^t - 1)$, so $X_1 = x_1e^{-t} - x_3(1 - e^{-t})$.
3. Into the second: $X_2 = x_2 - x_3(e^t - e^{-t})$.

**Displacement, material form:** $u_1 = x_1 - X_1 = (X_1 + X_3)(e^t - 1)$, $u_2 = X_3(e^t - e^{-t})$, $u_3 = 0$.

**Displacement, spatial form:** use the inverse in $u = x - X$: $u_1 = (x_1 + x_3)(1 - e^{-t})$, $u_2 = x_3(e^t - e^{-t})$, $u_3 = 0$.

## The deformation gradient of Q6a
<!-- bite: 01e6a109-04fa-4f5f-bd14-cc3e3f444dab -->

Differentiate each $x_i$ by each $X_J$: $\mathbf{F} = \begin{bmatrix} e^t & 0 & e^t - 1 \\ 0 & 1 & e^t - e^{-t} \\ 0 & 0 & 1 \end{bmatrix}$.

It is upper triangular, so $J = \det\mathbf{F}$ is the product of the diagonal, $J = e^t$. At $t = 0$, $\mathbf{F} = \mathbf{I}$ and $J = 1$: nothing has happened yet. As $t$ grows the volume grows like $e^t$, and $J > 0$ always, so the motion can be inverted, as step 1 found.

**Quick check:** at $t = 0$ both displacement forms give $\mathbf{u} = \mathbf{0}$, as they must.

## Seeing the motion at t = 0.5
<!-- bite: 9ad13a6d-c5ca-43d8-b3dc-032784a77c3c -->

![Worked example 1 at t = 0.5, drawn in the X₁–X₃ plane: x₁ = X₁eᵗ + X₃(eᵗ − 1), x₃ = X₃, with e^0.5 = 1.649. Left, particles on a grid in the reference configuration. Right, the same particles: each x₁ has stretched by 1.649 and shifted right by 0.649 per unit X₃. Reading the picture backwards is the inverse motion.](images/cn-inverting-motion.svg)

**Read it:** the right-hand grid is the left-hand grid stretched in x₁ and sheared by X₃. The inverse you wrote above is exactly the walk back from right to left.

## Worked example 2: a sheared block (2025/26 Q6c)
<!-- bite: 17863e42-b39b-409a-8a77-ea2ad15ba9c6 -->

**What we know:** $\boldsymbol{\chi}(\mathbf{X}) = (3.5 + X_1 + 0.5X_2)\,\mathbf{e}_1 + (4 + X_2)\,\mathbf{e}_2$ in the plane, applied to a square of side 2 centred at the origin.

1. **$\mathbf{F}$:** $\partial x_1/\partial X_1 = 1$, $\partial x_1/\partial X_2 = 0.5$, $\partial x_2/\partial X_1 = 0$, $\partial x_2/\partial X_2 = 1$, so $\mathbf{F} = \begin{bmatrix} 1 & 0.5 \\ 0 & 1 \end{bmatrix}$, a simple shear of 0.5, with $J = 1$ (area kept).
2. **Displacement:** $\mathbf{u} = \boldsymbol{\chi} - \mathbf{X} = (3.5 + 0.5X_2)\,\mathbf{e}_1 + 4\,\mathbf{e}_2$: a shift of $(3.5, 4)$ plus a sideways slide that grows with height.
3. **Corners:** $(1, 1) \to (5, 5)$, $(-1, 1) \to (3, 5)$, $(-1, -1) \to (2, 3)$, $(1, -1) \to (4, 3)$.

**A note on the paper:** as printed, the third component is $X_2$, which would give a third row $(0, 1, 0)$ and $J = 0$, which is impossible. Read it as $X_3$, giving $\mathbf{F} = \begin{bmatrix} 1 & 0.5 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$, or treat the block as flat, and say which you chose.

## Seeing the sheared block
<!-- bite: c422d36a-d2b0-4b56-b4c2-09fef1c6f3fb -->

![The block of 2025/26 Q6c: a square of side 2 centred at the origin is sheared by 0.5 and moved by (3.5, 4). Corners (1, 1), (−1, 1), (−1, −1), (1, −1) go to (5, 5), (3, 5), (2, 3), (4, 3), so the square becomes a parallelogram of the same area.](images/ssg431-shear-block.svg)

## Worked example 3: a rotation has no strain (2025/26 Q5b)
<!-- bite: 9cc03c5c-df7a-40ca-b5a9-35e65bd87291 -->

**What we know:** $x_1 = X_1\cos\alpha - X_2\sin\alpha$, $x_2 = X_1\sin\alpha + X_2\cos\alpha$, $x_3 = X_3$.

1. $\mathbf{F} = \begin{bmatrix} \cos\alpha & -\sin\alpha & 0 \\ \sin\alpha & \cos\alpha & 0 \\ 0 & 0 & 1 \end{bmatrix}$.
2. $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F}$: the diagonal entries are $\cos^2\alpha + \sin^2\alpha = 1$ and the off-diagonal ones are $-\cos\alpha\sin\alpha + \sin\alpha\cos\alpha = 0$, so $\mathbf{C} = \mathbf{I}$.
3. $\mathbf{E} = \tfrac12(\mathbf{C} - \mathbf{I}) = \mathbf{0}$.

**Why:** the motion is a rigid turn about $\mathbf{e}_3$. Lengths and angles do not change, so there is no strain, which is exactly the requirement [[continuum-mechanics/09-strain-measures|lesson 09]] starts from.

## Seeing a rotation with no strain
<!-- bite: 7d5046ca-f42d-4d73-ae7a-1d92fc977abd -->

![A unit square turned 30° as a rigid body, with no stretching at all. The Green–Lagrange strain E = ½(FᵀF − I) is exactly zero. The small-strain measure ε = ½(F + Fᵀ) − I is not: it wrongly reports strain where there is only turning.](images/cm-rigid-rotation.svg)

**Read it:** the square is turned, not stretched — every edge keeps its length. That is the whole of worked example 3: $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F}$ comes back as $\mathbf{I}$ however large α is.

## Worked example 4: strain of a simple shear
<!-- bite: 2eca1e4c-6762-4912-acc6-e309f42c0573 -->

**What we know:** $\mathbf{F} = \begin{bmatrix} 1 & 0.5 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{bmatrix}$, the shear of Worked example 2.

1. $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F} = \begin{bmatrix} 1 & 0.5 & 0 \\ 0.5 & 1.25 & 0 \\ 0 & 0 & 1 \end{bmatrix}$ (for example $C_{22} = 0.5^2 + 1^2 = 1.25$).
2. $\mathbf{E} = \tfrac12(\mathbf{C} - \mathbf{I}) = \begin{bmatrix} 0 & 0.25 & 0 \\ 0.25 & 0.125 & 0 \\ 0 & 0 & 0 \end{bmatrix}$.
3. **Stretch of a fibre along $\mathbf{e}_2$:** $\lambda^2 = \mathbf{e}_2\cdot\mathbf{C}\,\mathbf{e}_2 = 1.25$, so $\lambda = 1.118$: the vertical edge of the block in the picture above became 11.8% longer (it leans over).
4. **Small-strain comparison:** $\boldsymbol{\varepsilon} = \tfrac12(\nabla\mathbf{u} + \nabla\mathbf{u}^\mathsf{T})$ has only the 0.25 shear terms. It misses $E_{22} = 0.125$, the quadratic term of [[continuum-mechanics/09-strain-measures|lesson 09]]. At a shear of 0.5 that error is not small.

## Worked example 5: polar decomposition
<!-- bite: e654f89b-cbea-4eea-a2c8-5a19754880bb -->

**What we know:** $\mathbf{F} = \begin{bmatrix} 0 & -1 & 0 \\ 2 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}$.

1. $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F} = \operatorname{diag}(4, 1, 1)$. Since $\mathbf{C} = \mathbf{U}^2$, take the positive square root: $\mathbf{U} = \operatorname{diag}(2, 1, 1)$.
2. $\mathbf{R} = \mathbf{F}\mathbf{U}^{-1} = \begin{bmatrix} 0 & -1 & 0 \\ 1 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}$, a 90° turn about $\mathbf{e}_3$. Check: $\mathbf{R}^\mathsf{T}\mathbf{R} = \mathbf{I}$ and $\det\mathbf{R} = 1$.
3. $\mathbf{V} = \mathbf{R}\mathbf{U}\mathbf{R}^\mathsf{T} = \operatorname{diag}(1, 2, 1)$, and $\mathbf{V}\mathbf{R} = \mathbf{F}$ as well.

**Reading it:** stretch the $X_1$ direction by 2, then turn 90°. Or turn first, and then the doubling falls along $\mathbf{e}_2$, which is why $\mathbf{V}$ doubles the second axis.

## Seeing the polar decomposition
<!-- bite: f70b200d-6a75-46ad-8330-107f75024176 -->

![Polar decomposition F = RU: the unit square is first stretched by U = diag(2, 1), doubling its width with no rotation, then turned 90° by R. The stretch carries all the strain; the rotation carries none.](images/ssg431-polar.svg)

## Worked example 6: rate of deformation and spin
<!-- bite: 785b8854-6f8e-4710-a9fe-f50305b98017 -->

**What we know:** a shear flow $v_1 = 2x_2$, $v_2 = v_3 = 0$.

1. $\mathbf{L} = \operatorname{grad}\mathbf{v}$ has the single entry $L_{12} = \partial v_1/\partial x_2 = 2$.
2. $\mathbf{D} = \tfrac12(\mathbf{L} + \mathbf{L}^\mathsf{T})$ has $D_{12} = D_{21} = 1$ and zeros elsewhere: the rate of shearing.
3. $\mathbf{W} = \tfrac12(\mathbf{L} - \mathbf{L}^\mathsf{T})$ has $W_{12} = 1$, $W_{21} = -1$: a spin.

**Reading it:** a shear flow is half stretching and half spinning. A paddle wheel in it turns, and a viscous fluid resists only the $\mathbf{D}$ part.

## Seeing the shear flow
<!-- bite: a7fbd17c-c12d-42d2-a29f-ed17b60dba9c -->

![The shear flow v₁ = 2x₂. Arrows show the speed at six heights, from 0 at the bottom to 2 at x₂ = 1. Each layer slides over the one below it. The rate of deformation is D₁₂ = 1 and the spin is W₁₂ = 1.](images/cn-shear-flow.svg)

**Read it:** neighbouring layers slide past each other. A small square dropped in would both stretch along the diagonal and turn — D₁₂ = 1 is the stretching, W₁₂ = 1 the turning.

## Your turn: a uniform stretch
<!-- bite: ce6f457f-9523-4aa0-8d8e-bc7cdb74a31d -->

For $\mathbf{x} = (2X_1,\ X_2,\ X_3)$, find $\mathbf{F}$, $\mathbf{C}$, $\mathbf{E}$ and $J$.

<details><summary>Check</summary>

$\mathbf{F} = \operatorname{diag}(2, 1, 1)$, $\mathbf{C} = \operatorname{diag}(4, 1, 1)$, $\mathbf{E} = \operatorname{diag}(1.5, 0, 0)$ and $J = 2$: the volume doubles, and the Green strain along $\mathbf{e}_1$ is $\tfrac12(4 - 1) = 1.5$, not the engineering strain 1.

</details>

## Common pitfalls
<!-- bite: 6f45091c-dd57-4a94-8bfc-6706bbf063ff -->

1. **Inverting in the wrong order.** Start from the equation with the fewest unknowns (here $x_3 = X_3$) and substitute upwards.
2. **Mixing the two forms of $\mathbf{u}$.** In material form use only $X$s; in spatial form only $x$s.
3. **Writing $\mathbf{F}\mathbf{F}^\mathsf{T}$ for $\mathbf{C}$.** $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F}$; $\mathbf{F}\mathbf{F}^\mathsf{T}$ is the left tensor $\mathbf{b}$.
4. **Forgetting the $\tfrac12$ in $\mathbf{E}$.** Without it a small stretch reads twice too large.
5. **Taking $\mathbf{U} = \mathbf{F}$ when $\mathbf{F}$ is not symmetric.** Find $\mathbf{U}$ from $\mathbf{C}$, then $\mathbf{R} = \mathbf{F}\mathbf{U}^{-1}$.

## Check your understanding
<!-- bite: 1558a35b-be6b-4f5d-961f-7e359aa8c8b3 -->

1. <!-- q: mcq id="f8251004-6c05-4f16-863e-60a9dce81a41" -->
   For $x_1 = X_1e^t + X_3(e^t - 1)$, $x_2 = X_2 + X_3(e^t - e^{-t})$, $x_3 = X_3$, what is $J$?

   - [ ] 1
   - [x] $e^t$
   - [ ] $e^{2t}$
   - [ ] $e^t - e^{-t}$

   <details><summary>Answer</summary>

   $\mathbf{F}$ is upper triangular with diagonal $e^t, 1, 1$, so $J = e^t$.

   </details>

2. <!-- q: mcq id="44cc3729-3f84-4543-ac7f-5873734d91f2" -->
   A body is turned rigidly through an angle $\alpha$. What is its Green–Lagrange strain $\mathbf{E}$?

   - [x] the zero tensor
   - [ ] $\tfrac12(\cos\alpha - 1)\mathbf{I}$
   - [ ] the rotation tensor itself
   - [ ] it depends on $\alpha$

   <details><summary>Answer</summary>

   $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F} = \mathbf{R}^\mathsf{T}\mathbf{R} = \mathbf{I}$, so $\mathbf{E} = \tfrac12(\mathbf{C} - \mathbf{I}) = \mathbf{0}$.

   </details>

3. <!-- q: mcq id="7960d132-d8ae-4dc1-a479-d4cbd2fea4ed" -->
   Under $\mathbf{F} = \begin{bmatrix} 1 & 0.5 \\ 0 & 1 \end{bmatrix}$, where does the corner $(-1, -1)$ of a square go, if the motion also shifts by $(3.5, 4)$?

   - [ ] $(3, 3)$
   - [x] $(2, 3)$
   - [ ] $(2.5, 3)$
   - [ ] $(3, 5)$

   <details><summary>Answer</summary>

   $x_1 = 3.5 + (-1) + 0.5(-1) = 2$ and $x_2 = 4 + (-1) = 3$.

   </details>

4. <!-- q: open id="09347b8c-75fe-484d-ada3-06fc08f06702" -->
   Find $\mathbf{U}$ and $\mathbf{R}$ for $\mathbf{F} = \begin{bmatrix} 0 & -1 & 0 \\ 2 & 0 & 0 \\ 0 & 0 & 1 \end{bmatrix}$.

   <details><summary>Answer</summary>

   $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F} = \operatorname{diag}(4, 1, 1)$, so $\mathbf{U} = \operatorname{diag}(2, 1, 1)$, and $\mathbf{R} = \mathbf{F}\mathbf{U}^{-1}$ is the 90° turn about $\mathbf{e}_3$ with rows $(0, -1, 0)$, $(1, 0, 0)$, $(0, 0, 1)$.

   </details>

## Before moving on
<!-- bite: 929cf859-ffe4-4259-995c-3780333f28c4 -->

You can go from a motion to its inverse, displacement, $\mathbf{F}$, $J$, $\mathbf{C}$, $\mathbf{E}$, polar decomposition and velocity gradient. **Next:** [[continuum-mechanics/11-stress|11 — Stress]].

## Related
<!-- bite: 842ce6c7-22e6-48cf-b1e5-cebdb007f10e -->

- [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]]: the definitions used here
- [[continuum-mechanics/09-strain-measures|Strain Measures]]: why $\mathbf{C}$ and $\mathbf{E}$ ignore rotation
- [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]: questions 5 and 6

## About this lesson
<!-- bite: d0811724-7832-4d28-b756-890ef8d9a25c -->

**Level:** Advanced. **Covers:** Lagrangian and Eulerian forms of a motion, displacement both ways, the deformation gradient and Jacobian, $\mathbf{C}$ and $\mathbf{E}$ by hand, why a rotation has no strain, a hand polar decomposition, and the split of the velocity gradient. **Sources:** the SSG 431 course package and the 2025/26 paper (questions 5b, 6a and 6c). Every number and both pictures are checked and drawn by `scripts/diagrams/continuum_ssg431.py`.
