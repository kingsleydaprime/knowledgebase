---
id: e37ea188-1bd0-4fb3-bd86-233775986385
---

# Systems of Ordinary Differential Equations in a Finite Element Formulation

**A structure that moves with time becomes a system of ordinary differential equations: one equation for every free movement.**

## Before you start
<!-- bite: 061a2b3c -->

- You can assemble springs and solve for node movements: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].
- You can assemble bars into a structure: [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].
- You know that acceleration is the second derivative of movement with respect to time.

**After this lesson you will be able to:**

1. Build the mass matrix and stiffness matrix of a structure.
2. Write the system of ordinary differential equations $M\ddot u + Ku = F$.
3. Turn that system into a first-order system ready to be stepped through time.

## From a fixed answer to a moving one
<!-- bite: 062d3e4f -->

So far every load was steady, and the answer was a single set of movements. Now the load changes with time — a machine starting up, a footbridge with people walking across — and the movements change too. The structure has inertia: a mass keeps moving unless a force stops it.

> **A system of ordinary differential equations in a finite element formulation is the equation $M\ddot u + Ku = F$: the mass matrix times acceleration, plus the stiffness matrix times movement, equals the applied force at every node.**

$M$ is new: the mass matrix, in kg. Everything else is familiar: $K$ from the elements, $u$ the node movements, $F$ the forces.

## Think of it like this
<!-- bite: 063f4a5b -->

Hang a bucket on a spring and pull it down. It does not stay where you put it: it bounces up and down. The spring pulls back ($Ku$), and the bucket's mass keeps it moving ($M\ddot u$). Together they give the up-and-down equation of motion.

Where it stops matching: one bucket on one spring is one equation. A structure has many masses and many springs, so it gives many equations — one system.

## Terms used in ODE formulation
<!-- bite: 064a5b6c -->

1. **Mass matrix**: This is written $M$. This says how much mass sits at each dof, in kg.
2. **Acceleration**: This is written $\ddot u$ ("u-double-dot"). This is the second derivative of movement with time, in mm/s².
3. **Force vector**: This is written $F$. This is the applied force at each dof, which may change with time, in N.
4. **State**: This is the positions and velocities of all the dofs together — what you need to know to predict what happens next.

## The equation of one element
<!-- bite: 065b6c7d -->

One mass $m$ on one spring $k$, pulled by a force $F(t)$:

$$m\ddot x + kx = F(t)$$

The spring pulls back with $kx$, the mass resists acceleration with $m\ddot x$, and the applied force does the rest. With several masses and springs, the same idea becomes one equation per dof, all solved together:

$$M\ddot u + Ku = F$$

A structure on one page:

1. **Number the nodes and the dofs**, and lump each mass at its node.
2. **Build $K$** from the elements, exactly as in lessons 02 and 05.
3. **Build $M$:** each mass goes on the diagonal of its own dof.
4. **Write $M\ddot u + Ku = F$** — one equation per free dof.
5. **For a first-order system**, add the velocities as new unknowns: $\dot u = v$, and write $\dot v$ from the equation above.

## Worked example 1: two masses between two walls
<!-- bite: 066c7d8e -->

Two masses sit between two walls: $m_1 = 2$ kg at node 1 and $m_2 = 3$ kg at node 2. Spring $k_1 = 600$ N/m joins the left wall to mass 1, and spring $k_2 = 300$ N/m joins mass 1 to mass 2. Write the mass matrix, the stiffness matrix, and the two equations of motion.

![Two masses between two walls, each joined by a spring.](images/fem-two-masses.svg)

**What we know:** $m_1 = 2$ kg, $m_2 = 3$ kg, $k_1 = 600$ N/m, $k_2 = 300$ N/m. **What we want:** $M = ?$, $K = ?$, the two ODEs

**The mass matrix** — each mass on the diagonal of its own dof:

$$M = \begin{bmatrix} 2 & 0 \\ 0 & 3 \end{bmatrix} \text{ kg}$$

**The stiffness matrix.** The first spring joins the wall to mass 1: it adds $k_1 = 600$ to mass 1's diagonal. The second spring joins mass 1 to mass 2: it adds $k_2 = 300$ to both diagonals and $-k_2 = -300$ off the diagonal:

$$K = \begin{bmatrix} k_1 + k_2 & -k_2 \\ -k_2 & k_2 \end{bmatrix} = \begin{bmatrix} 600 + 300 & -300 \\ -300 & 300 \end{bmatrix}$$

$$\begin{aligned}
K &= \begin{bmatrix} 900 & -300 \\ -300 & 300 \end{bmatrix} &&\text{add $600 + 300$} \\
K &= \mathbf{\begin{bmatrix} 900 & -300 \\ -300 & 300 \end{bmatrix} \text{ N/m}}
\end{aligned}$$

**The two equations of motion:**

$$\begin{aligned}
2\ddot x_1 + 900x_1 - 300x_2 &= F_1 &&\text{put $M$ and $K$ in} \\
3\ddot x_2 - 300x_1 + 300x_2 &= F_2 &&\text{put $M$ and $K$ in}
\end{aligned}$$

## Your turn: lighter masses, softer springs
<!-- bite: 067d8e9f -->

$m_1 = 1$ kg, $m_2 = 1$ kg, $k_1 = 400$ N/m, $k_2 = 100$ N/m. Write $M$, $K$ and the two equations of motion.

<details><summary>Check</summary>

**What we know:** $m_1 = 1$ kg, $m_2 = 1$ kg, $k_1 = 400$ N/m, $k_2 = 100$ N/m. **What we want:** $M = ?$, $K = ?$, the two ODEs

$$M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} \text{ kg}$$

$$K = \begin{bmatrix} 400 + 100 & -100 \\ -100 & 100 \end{bmatrix} = \begin{bmatrix} 500 & -100 \\ -100 & 100 \end{bmatrix} \text{ N/m}$$

$$\begin{aligned}
1\ddot x_1 + 500x_1 - 100x_2 &= F_1 \\
1\ddot x_2 - 100x_1 + 100x_2 &= F_2
\end{aligned}$$

</details>

## Worked example 2: the first-order form
<!-- bite: 068e9f0a -->

Take the system from worked example 1:

$$2\ddot x_1 + 900x_1 - 300x_2 = F_1 \qquad 3\ddot x_2 - 300x_1 + 300x_2 = F_2$$

Write it as a first-order system: four unknowns $x_1, x_2, v_1, v_2$, where $v = \dot x$.

**What we know:** the two equations of motion. **What we want:** $\dot x_1 = ?$, $\dot x_2 = ?$, $\dot v_1 = ?$, $\dot v_2 = ?$

$$\begin{aligned}
\dot x_1 &= v_1 &&\text{definition of velocity} \\
\dot x_2 &= v_2 &&\text{definition of velocity}
\end{aligned}$$

From the first equation: $\ddot x_1 = (-900x_1 + 300x_2 + F_1)/2$:

$$\begin{aligned}
\dot v_1 &= -450x_1 + 150x_2 + \dfrac{F_1}{2} &&\text{divide by $2$}
\end{aligned}$$

From the second: $\ddot x_2 = (300x_1 - 300x_2 + F_2)/3$:

$$\begin{aligned}
\dot v_2 &= 100x_1 - 100x_2 + \dfrac{F_2}{3} &&\text{divide by $3$}
\end{aligned}$$

Four first-order equations, one for each unknown — that is what a time-stepping program solves.

## Common pitfalls and traps
<!-- bite: 069f0a1b -->

1. **Forgetting the mass matrix.** Without $M$, every mass is 1 kg — the wrong answer.
2. **Putting masses off the diagonal.** A mass sits at its own node: $M$ is diagonal for lumped masses.
3. **Mixing up $\dot u$ and $\ddot u$.** $\dot u$ is velocity; $\ddot u$ is acceleration — the equation needs acceleration.
4. **Signs in the stiffness matrix.** Off-diagonal entries are minus: a pull on one mass is a pull back on its neighbour.

## Check your understanding
<!-- bite: 06a0b1c2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="06b1c2d3" -->
   What does $M\ddot u$ mean in $M\ddot u + Ku = F$?

   - [x] mass times acceleration at every dof
   - [ ] stiffness times movement
   - [ ] force times time
   - [ ] mass times movement

   <details><summary>Answer</summary>

   $M\ddot u$ is inertia: the mass matrix times the acceleration at every dof.

   </details>

2. <!-- q: gap id="06c2d3e4" answers="diagonal;off-diagonal" -->
   The masses go on the ___ of $M$, and the spring between two masses puts $-k$ on the ___ of $K$.

   <details><summary>Answer</summary>

   diagonal, off-diagonal.

   </details>

3. <!-- q: open id="06d3e4f5" -->
   Why do we turn $M\ddot u + Ku = F$ into a first-order system?

   <details><summary>Answer</summary>

   Time-stepping methods work with first-order equations: positions and velocities together give the state, and each step finds the next state from the current one.

   </details>

4. <!-- q: mcq id="06e4f5a6" -->
   In $2\ddot x_1 + 900x_1 - 300x_2 = F_1$, what multiplies $x_2$?

   - [x] $-300$
   - [ ] $300$
   - [ ] $2$
   - [ ] $900$

   <details><summary>Answer</summary>

   $-300$: the off-diagonal entry of the stiffness matrix is minus the joining spring.

   </details>

## Check your understanding: worked problems
<!-- bite: 06f5a6b7 -->

1. <!-- q: exact id="06a6b7c8" answer="900" -->
   Two masses, $m_1 = 2$ kg and $m_2 = 3$ kg, joined by springs $k_1 = 600$ N/m and $k_2 = 300$ N/m. What is $K_{11}$, in N/m?

   <details><summary>Answer</summary>

   **What we know:** $k_1 = 600$ N/m, $k_2 = 300$ N/m. **What we want:** $K_{11} = ?$

   $$\begin{aligned}
   K_{11} &= k_1 + k_2 &&\text{put the values in} \\
   K_{11} &= 600 + 300 &&\text{add} \\
   K_{11} &= \mathbf{900 \text{ N/m}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="06b6c7d8" answer="5" -->
   Masses of 3 kg and 5 kg sit at dofs 1 and 2. What is $M_{22}$, in kg?

   <details><summary>Answer</summary>

   **What we know:** $m_2 = 5$ kg at dof 2. **What we want:** $M_{22} = ?$

   $$M_{22} = \mathbf{5 \text{ kg}}$$

   </details>

3. <!-- q: exact id="06c7d8e9" answer="-300" -->
   In $3\ddot x_2 - 300x_1 + 300x_2 = F_2$, what multiplies $x_1$?

   <details><summary>Answer</summary>

   **What we know:** the equation above. **What we want:** the multiplier of $x_1$

   **$-300$**: the off-diagonal entry of $K$ is $-k_2 = -300$.

   </details>

4. <!-- q: exact id="06d8e9f0" answer="150" -->
   In $\dot v_1 = -450x_1 + 150x_2 + F_1/2$, what multiplies $x_2$?

   <details><summary>Answer</summary>

   **What we know:** the equation above. **What we want:** the multiplier of $x_2$

   $$\begin{aligned}
   300/2 &= \mathbf{150} &&\text{divide}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 06e9f0a1 -->

1. <!-- card: id="06f0a1b2" --> Write the finite element equation of motion.

   <details><summary>Answer</summary>

   $M\ddot u + Ku = F$.

   </details>

2. <!-- card: id="06a1b2c3" --> Where does a lumped mass go in $M$?

   <details><summary>Answer</summary>

   On the diagonal of its own dof.

   </details>

3. <!-- card: id="06b2c3d4" --> What is the first-order form used for?

   <details><summary>Answer</summary>

   Time stepping: positions and velocities together give the state, and each step finds the next state.

   </details>

4. <!-- card: id="06c3d4e5" --> What is the off-diagonal entry of $K$ for a joining spring $k$?

   <details><summary>Answer</summary>

   $-k$.

   </details>

## Practice — independent task
<!-- bite: 06d4e5f6 -->

Two masses, $m_1 = 4$ kg and $m_2 = 6$ kg, sit between two walls: spring $k_1 = 800$ N/m from the wall to mass 1, spring $k_2 = 400$ N/m between the masses. Write $M$, $K$ and the two equations of motion.

**Done when:** $M = \begin{bmatrix} 4 & 0 \\ 0 & 6 \end{bmatrix}$ kg, $K = \begin{bmatrix} 1200 & -400 \\ -400 & 400 \end{bmatrix}$ N/m, and the two equations are $4\ddot x_1 + 1200x_1 - 400x_2 = F_1$ and $6\ddot x_2 - 400x_1 + 400x_2 = F_2$.

## Before moving on
<!-- bite: 06e5f6a7 -->

You are done when you can, with the lesson closed:

- [ ] Build $M$ and $K$ for a structure of masses and springs.
- [ ] Write $M\ddot u + Ku = F$, one equation per free dof.
- [ ] Turn it into a first-order system with velocities as extra unknowns.

The equation is set up. The next question is what it does: vibrate, settle, or shake itself apart. **Next:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

## Related
<!-- bite: 06f6a7b8 -->

- [[control-theory/19-time-response-1|First-order Systems]]: how a first-order system responds in time
- [[mathematics/06-calculus/05-ode|Ordinary Differential Equations]]: solving equations with derivatives

## About this lesson
<!-- bite: 06a7b8c9 -->

**Level:** Foundation. **Covers:** the mass matrix, the equation $M\ddot u + Ku = F$, and the first-order form. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
