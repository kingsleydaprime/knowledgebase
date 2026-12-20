---
id: 8634f97d-69ab-4ae2-9996-06ea8c3197a1
kind: reference
---

# SSG 431 Question Bank

Past questions for SSG 431 Continuum Mechanics II (old UNILAG curriculum), with model answers. Each question points to the lesson that teaches it. Answers sit in a hidden "Check" block.

**How to use this:** answer each question on paper first, in the time the marks allow, then open the Check block. If you are off, go to the linked lesson.

**Paper format:** 2025/26 exam: 2 hours, answer any four of six questions.

**What comes up:** tensor algebra and calculus far more than the constitutive models of the outline: index notation and dyads, the vector cross, invariants and principal stresses, orthogonal tensors, derivatives of tensor functions by the Gateaux method, field identities, and kinematics (inverting a motion, displacement, the deformation gradient and strain).

**About the wording:** no scan of this paper was available when this bank was written. The questions below are taken from a student's typed summary of the paper, so the wording is close but not exact, and marks are not shown. Part (b) of question 6 was not in that summary.

---

## 2025/26 exam

SSG 431 (also GEG 431), first semester 2025/26 (2 hours; answer any four).

### Question 1: orthogonal tensors and dyads

- **(a)** Given $\mathbf{Q} = \begin{bmatrix} 3/4 & \sqrt3/4 & 1/2 \\ \sqrt3/4 & 1/4 & -\sqrt3/2 \\ -1/2 & \sqrt3/2 & 0 \end{bmatrix}$, show that $\mathbf{Q}$ is orthogonal and say whether it is proper. With $\mathbf{F} = \operatorname{diag}(1, 2, 3)$, compute $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T}$, and give the eigenvalues and eigenvectors of $\mathbf{F}$ and of $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T}$. → [[continuum-mechanics/02c-invariants-eigenvalues-and-orthogonal-tensors|Invariants, Eigenvalues and Orthogonal Tensors]]

  <details><summary>Check</summary>

  Each row has length 1 ($9/16 + 3/16 + 4/16 = 1$, and so on) and the rows are mutually perpendicular, so $\mathbf{Q}\mathbf{Q}^\mathsf{T} = \mathbf{I}$. $\det\mathbf{Q} = +1$, so it is proper: a rotation.

  $\mathbf{Q}\mathbf{F}\mathbf{Q}^\mathsf{T} = \begin{bmatrix} 27/16 & -7\sqrt3/16 & 3/8 \\ -7\sqrt3/16 & 41/16 & \sqrt3/8 \\ 3/8 & \sqrt3/8 & 7/4 \end{bmatrix}$.

  $\mathbf{F}$ has eigenvalues 1, 2, 3 along $\mathbf{e}_1, \mathbf{e}_2, \mathbf{e}_3$. The rotated tensor has the same eigenvalues (trace 6 and determinant 6 are unchanged), with eigenvectors $\mathbf{Q}\mathbf{e}_i$, the columns of $\mathbf{Q}$.

  </details>

- **(b)** Show that $(\mathbf{e}_\alpha\otimes\mathbf{e}_\beta)(\mathbf{e}_m\otimes\mathbf{e}_n)(\mathbf{e}_p\otimes\mathbf{e}_q)(\mathbf{e}_i\otimes\mathbf{e}_j) = (\mathbf{e}_\alpha\otimes\mathbf{e}_j)(\mathbf{e}_\beta\cdot\mathbf{e}_m)(\mathbf{e}_n\cdot\mathbf{e}_p)(\mathbf{e}_q\cdot\mathbf{e}_i)$. → [[continuum-mechanics/02b-dyads-components-and-decompositions|Dyads, Components and Decompositions]]

  <details><summary>Check</summary>

  Use $(\mathbf{a}\otimes\mathbf{b})(\mathbf{c}\otimes\mathbf{d}) = (\mathbf{b}\cdot\mathbf{c})(\mathbf{a}\otimes\mathbf{d})$ three times. The first pair gives $\delta_{\beta m}(\mathbf{e}_\alpha\otimes\mathbf{e}_n)$; with the third, $\delta_{\beta m}\delta_{np}(\mathbf{e}_\alpha\otimes\mathbf{e}_q)$; with the fourth, $\delta_{\beta m}\delta_{np}\delta_{qi}(\mathbf{e}_\alpha\otimes\mathbf{e}_j)$, which is the right side.

  </details>

### Question 2: field identities and a dyad

- **(a)** Show that $\operatorname{grad}(\mathbf{u}\times\mathbf{v}) = (\mathbf{u}\times)\operatorname{grad}\mathbf{v} - (\mathbf{v}\times)\operatorname{grad}\mathbf{u}$. → [[continuum-mechanics/02e-field-identities-in-index-notation|Field Identities in Index Notation]]

  <details><summary>Check</summary>

  $(\epsilon_{ijk}u_jv_k)_{,l} = \epsilon_{ijk}u_{j,l}v_k + \epsilon_{ijk}u_jv_{k,l}$. The second term is $(\mathbf{u}\times)_{ik}v_{k,l}$. In the first, swapping $j$ and $k$ in $\epsilon$ flips the sign: $-\epsilon_{ikj}v_ku_{j,l} = -(\mathbf{v}\times)_{ij}u_{j,l}$.

  </details>

- **(b)** Show that $\operatorname{curl}(\phi\mathbf{v}) = \phi\operatorname{curl}\mathbf{v} + (\operatorname{grad}\phi)\times\mathbf{v}$. → [[continuum-mechanics/02e-field-identities-in-index-notation|Field Identities in Index Notation]]

  <details><summary>Check</summary>

  $\epsilon_{ijk}(\phi v_k)_{,j} = \epsilon_{ijk}\phi_{,j}v_k + \phi\,\epsilon_{ijk}v_{k,j}$: the first term is $(\operatorname{grad}\phi\times\mathbf{v})_i$, the second $\phi(\operatorname{curl}\mathbf{v})_i$.

  </details>

- **(c)** For $\mathbf{a} = 3\mathbf{e}_1 + \mathbf{e}_2 - 2\mathbf{e}_3$ and $\mathbf{b} = \mathbf{e}_1 - 3\mathbf{e}_2 + 4\mathbf{e}_3$, find $\mathbf{a}\otimes\mathbf{b}$ and its trace. → [[continuum-mechanics/02b-dyads-components-and-decompositions|Dyads, Components and Decompositions]]

  <details><summary>Check</summary>

  $\mathbf{a}\otimes\mathbf{b} = \begin{bmatrix} 3 & -9 & 12 \\ 1 & -3 & 4 \\ -2 & 6 & -8 \end{bmatrix}$, and $\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) = \mathbf{a}\cdot\mathbf{b} = 3 - 3 - 8 = -8$.

  </details>

### Question 3: derivatives of tensor functions

- **(a)** Show that $\dfrac{\partial}{\partial\mathbf{S}}\operatorname{tr}(\mathbf{A}\mathbf{S}^\mathsf{T}\mathbf{B}^\mathsf{T}) = \mathbf{B}^\mathsf{T}\mathbf{A}$. → [[continuum-mechanics/02d-differentiating-tensor-functions|Differentiating Tensor Functions]]

  <details><summary>Check</summary>

  By cycling, $\operatorname{tr}(\mathbf{A}\mathbf{S}^\mathsf{T}\mathbf{B}^\mathsf{T}) = \operatorname{tr}(\mathbf{B}^\mathsf{T}\mathbf{A}\mathbf{S}^\mathsf{T}) = \operatorname{tr}[(\mathbf{B}^\mathsf{T}\mathbf{A})^\mathsf{T}\mathbf{S}]$, and the derivative of $\operatorname{tr}(\mathbf{C}\mathbf{S})$ is $\mathbf{C}^\mathsf{T}$, here $\mathbf{B}^\mathsf{T}\mathbf{A}$.

  </details>

- **(b)** Find the derivatives of the three principal invariants $I_1$, $I_2$, $I_3$ of $\mathbf{S}$ with respect to $\mathbf{S}$. → [[continuum-mechanics/02d-differentiating-tensor-functions|Differentiating Tensor Functions]]

  <details><summary>Check</summary>

  $\partial I_1/\partial\mathbf{S} = \mathbf{I}$; $\partial I_2/\partial\mathbf{S} = I_1\mathbf{I} - \mathbf{S}^\mathsf{T}$; $\partial I_3/\partial\mathbf{S} = I_3\mathbf{S}^{-\mathsf{T}}$ (for symmetric $\mathbf{S}$ the transposes drop). The paper as summarised prints $I_2\mathbf{I} - \mathbf{S}$ and $I_2\mathbf{S}^{-1}$: those are misprints, and the correct results use $I_1$ and $I_3$. Say so in your answer.

  </details>

### Question 4: eigenvalues and principal stresses

- **(a)** Show that the eigenvalues of a tensor $\mathbf{T}$ satisfy $\lambda^3 - I_1\lambda^2 + I_2\lambda - I_3 = 0$. → [[continuum-mechanics/02c-invariants-eigenvalues-and-orthogonal-tensors|Invariants, Eigenvalues and Orthogonal Tensors]]

  <details><summary>Check</summary>

  $\mathbf{T}\mathbf{u} = \lambda\mathbf{u}$ with $\mathbf{u}\neq\mathbf{0}$ means $(\mathbf{T} - \lambda\mathbf{I})\mathbf{u} = \mathbf{0}$ has a non-zero solution, so $\det(\mathbf{T} - \lambda\mathbf{I}) = 0$. Expanding the triple product $[(\mathbf{T} - \lambda\mathbf{I})\mathbf{a}, (\mathbf{T} - \lambda\mathbf{I})\mathbf{b}, (\mathbf{T} - \lambda\mathbf{I})\mathbf{c}]/[\mathbf{a}, \mathbf{b}, \mathbf{c}]$ term by term gives $-\lambda^3 + I_1\lambda^2 - I_2\lambda + I_3 = 0$.

  </details>

- **(b)** The stress at a point is $\boldsymbol{\sigma} = \begin{bmatrix} 57 & 0 & 24 \\ 0 & 50 & 0 \\ 24 & 0 & 43 \end{bmatrix}$ MPa. Find the principal stresses and their directions. → [[continuum-mechanics/02c-invariants-eigenvalues-and-orthogonal-tensors|Invariants, Eigenvalues and Orthogonal Tensors]]

  <details><summary>Check</summary>

  $I_1 = 150$, $I_2 = 6875$, $I_3 = 93\,750$, so $\lambda^3 - 150\lambda^2 + 6875\lambda - 93\,750 = 0$. Roots: $\sigma_1 = 75$ MPa along $(0.8, 0, 0.6)$; $\sigma_2 = 50$ MPa along $\mathbf{e}_2$; $\sigma_3 = 25$ MPa along $(-0.6, 0, 0.8)$. Check: $75 + 50 + 25 = 150$.

  </details>

### Question 5: the vector cross and a rotation

- **(a)** For $\mathbf{u} = \mathbf{e}_1 + 4\mathbf{e}_2 - 3\mathbf{e}_3$, find the vector cross $(\mathbf{u}\times)$ using $(\mathbf{u}\times) = \epsilon_{ijk}u_j\,\mathbf{e}_i\otimes\mathbf{e}_k$. Is it deviatoric? → [[continuum-mechanics/02b-dyads-components-and-decompositions|Dyads, Components and Decompositions]]

  <details><summary>Check</summary>

  $(\mathbf{u}\times) = \begin{bmatrix} 0 & -u_3 & u_2 \\ u_3 & 0 & -u_1 \\ -u_2 & u_1 & 0 \end{bmatrix} = \begin{bmatrix} 0 & 3 & 4 \\ -3 & 0 & -1 \\ -4 & 1 & 0 \end{bmatrix}$. It is skew, so its trace is 0 and its spherical part is zero: yes, it is deviatoric.

  </details>

- **(b)** For $x_1 = X_1\cos\alpha - X_2\sin\alpha$, $x_2 = X_1\sin\alpha + X_2\cos\alpha$, $x_3 = X_3$, find the Green–Lagrange strain and explain the result. → [[continuum-mechanics/04a-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]]

  <details><summary>Check</summary>

  $\mathbf{F}$ is the rotation about $\mathbf{e}_3$ through $\alpha$, so $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F} = \mathbf{I}$ and $\mathbf{E} = \tfrac12(\mathbf{C} - \mathbf{I}) = \mathbf{0}$. The motion is a rigid turn: lengths and angles do not change, so there is no strain.

  </details>

### Question 6: kinematics

- **(a)** For the motion $x_1 = X_1e^t + X_3(e^t - 1)$, $x_2 = X_2 + X_3(e^t - e^{-t})$, $x_3 = X_3$, find (i) the Eulerian description (the inverse), and (ii) the displacement in material and spatial form. → [[continuum-mechanics/04a-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]]

  <details><summary>Check</summary>

  (i) $X_3 = x_3$, $X_1 = x_1e^{-t} - x_3(1 - e^{-t})$, $X_2 = x_2 - x_3(e^t - e^{-t})$.

  (ii) Material: $u_1 = (X_1 + X_3)(e^t - 1)$, $u_2 = X_3(e^t - e^{-t})$, $u_3 = 0$. Spatial: $u_1 = (x_1 + x_3)(1 - e^{-t})$, $u_2 = x_3(e^t - e^{-t})$, $u_3 = 0$.

  </details>

- **(c)** The motion $\boldsymbol{\chi}(\mathbf{X}) = (3.5 + X_1 + 0.5X_2)\,\mathbf{e}_1 + (4 + X_2)\,\mathbf{e}_2 + X_2\,\mathbf{e}_3$ acts on a square block of side 2 centred at the origin. Find (i) the deformation gradient, and (ii) the displacement, and sketch the deformed block. → [[continuum-mechanics/04a-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]]

  <details><summary>Check</summary>

  (i) In the plane, $\mathbf{F} = \begin{bmatrix} 1 & 0.5 \\ 0 & 1 \end{bmatrix}$: a simple shear of 0.5. The third component as printed ($X_2$) would make $J = 0$, so read it as $X_3$ (giving $\mathbf{F}$ with a third row $(0, 0, 1)$) or treat the block as flat, and say which.

  (ii) $\mathbf{u} = (3.5 + 0.5X_2)\,\mathbf{e}_1 + 4\,\mathbf{e}_2$. The corners $(1, 1)$, $(-1, 1)$, $(-1, -1)$, $(1, -1)$ go to $(5, 5)$, $(3, 5)$, $(2, 3)$, $(4, 3)$: a parallelogram of the same area.

  </details>

---

## Class Assignment 2

Use the Gateaux–Fréchet method and explain every step. → [[continuum-mechanics/02d-differentiating-tensor-functions|Differentiating Tensor Functions]]

1. Show that $\dfrac{d}{d\mathbf{S}}\operatorname{tr}(\mathbf{S}^2) = 2\mathbf{S}^\mathsf{T}$.
2. Show that $\dfrac{dI_2}{d\mathbf{S}} = (\operatorname{tr}\mathbf{S})\mathbf{I} - \mathbf{S}^\mathsf{T}$.
3. Show that $\dfrac{dI_3}{d\mathbf{S}} = I_2\mathbf{I} - I_1\mathbf{S}^\mathsf{T} + (\mathbf{S}^\mathsf{T})^2$.

<details><summary>Check</summary>

1. $\operatorname{tr}(\mathbf{S} + h\mathbf{A})^2 = \operatorname{tr}\mathbf{S}^2 + 2h\operatorname{tr}(\mathbf{S}\mathbf{A}) + h^2\operatorname{tr}\mathbf{A}^2$. The Gateaux differential is $2\operatorname{tr}(\mathbf{S}\mathbf{A}) = 2\mathbf{S}^\mathsf{T}:\mathbf{A}$, so the derivative is $2\mathbf{S}^\mathsf{T}$.
2. $I_2 = \tfrac12[(\operatorname{tr}\mathbf{S})^2 - \operatorname{tr}\mathbf{S}^2]$, so its differential is $\operatorname{tr}\mathbf{S}\,\operatorname{tr}\mathbf{A} - \mathbf{S}^\mathsf{T}:\mathbf{A} = [(\operatorname{tr}\mathbf{S})\mathbf{I} - \mathbf{S}^\mathsf{T}]:\mathbf{A}$.
3. By Cayley–Hamilton, $I_3 = \tfrac16[(\operatorname{tr}\mathbf{S})^3 - 3\operatorname{tr}\mathbf{S}\operatorname{tr}\mathbf{S}^2 + 2\operatorname{tr}\mathbf{S}^3]$. Differentiate each term, using $d(\operatorname{tr}\mathbf{S}^3)/d\mathbf{S} = 3(\mathbf{S}^\mathsf{T})^2$, and collect: $\tfrac12(I_1^2 - \operatorname{tr}\mathbf{S}^2)\mathbf{I} - I_1\mathbf{S}^\mathsf{T} + (\mathbf{S}^\mathsf{T})^2 = I_2\mathbf{I} - I_1\mathbf{S}^\mathsf{T} + (\mathbf{S}^\mathsf{T})^2$.

</details>

---

## Related

- [[continuum-mechanics/index|Continuum Mechanics]]: the subject's lessons
- [[old-unilag-systems-engineering/400l/ssg-431-continuum-mechanics-ii|SSG 431 course page]]: the course outline and topics
