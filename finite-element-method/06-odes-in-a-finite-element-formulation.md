---
id: e37ea188-1bd0-4fb3-bd86-233775986385
---

# Systems of Ordinary Differential Equations in a Finite Element Formulation

**A structure that moves with time becomes a system of ordinary differential equations: one equation for every free movement.**

## Before you start
<!-- bite: d667f449-3a65-49a6-a7d2-bd61251a8bce -->

- You can assemble springs and solve for node movements: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].
- You can assemble bars into a structure: [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].
- You know that acceleration is the second derivative of movement with respect to time.

**After this lesson you will be able to:**

1. Build the mass matrix and stiffness matrix of a structure.
2. Write the system of ordinary differential equations $M\ddot u + Ku = F$.
3. Turn that system into a first-order system ready to be stepped through time.

## From a fixed answer to a moving one
<!-- bite: 6de27e39-ca96-4ada-b6a6-c994dcecd9f7 -->

So far every load was steady, and the answer was a single set of movements. Now the load changes with time — a machine starting up, a footbridge with people walking across — and the movements change too. The structure has inertia: a mass keeps moving unless a force stops it.

> **A system of ordinary differential equations in a finite element formulation is the equation $M\ddot u + Ku = F$: the mass matrix times acceleration, plus the stiffness matrix times movement, equals the applied force at every node.**

$M$ is new: the mass matrix, in kg. Everything else is familiar: $K$ from the elements, $u$ the node movements, $F$ the forces.

## Think of it like this
<!-- bite: 9a7e5958-5ad1-44f3-b969-62a0367f52c6 -->

Hang a bucket on a spring and pull it down. It does not stay where you put it: it bounces up and down. The spring pulls back ($Ku$), and the bucket's mass keeps it moving ($M\ddot u$). Together they give the up-and-down equation of motion.

Where it stops matching: one bucket on one spring is one equation. A structure has many masses and many springs, so it gives many equations — one system.

## Terms used in ODE formulation
<!-- bite: 4f6521a7-ee61-4600-bf76-7e8dcf93911e -->

1. **Mass matrix**: This is written $M$. This says how much mass sits at each dof, in kg.
2. **Acceleration**: This is written $\ddot u$ ("u-double-dot"). This is the second derivative of movement with time, in m/s². Masses are in kg and stiffnesses in N/m here, so movements are in metres, not millimetres.
3. **Force vector**: This is written $F$. This is the applied force at each dof, which may change with time, in N.
4. **State**: This is the positions and velocities of all the dofs together — what you need to know to predict what happens next.

## The equation of one element
<!-- bite: 432e76cc-a431-4b71-ba37-cc054c73bb7b -->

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

## Worked example 1: two masses in a row
<!-- bite: 4bf286eb-ae6d-499e-baf3-3f4ffcce4d1e -->

Two masses stand in a row beside a wall: $m_1 = 2$ kg at node 1 and $m_2 = 3$ kg at node 2. Spring $k_1 = 600$ N/m joins the wall to mass 1, and spring $k_2 = 300$ N/m joins mass 1 to mass 2. Write the mass matrix, the stiffness matrix, and the two equations of motion.

![A wall, a spring, mass 1, a second spring and mass 2, in a row.](images/fem-two-masses.svg)

**What we know:** $m_1 = 2$ kg, $m_2 = 3$ kg, $k_1 = 600$ N/m, $k_2 = 300$ N/m. **What we want:** $M = ?$, $K = ?$, the two ODEs

**The mass matrix** — each mass on the diagonal of its own dof:

$$M = \begin{bmatrix} 2 & 0 \\ 0 & 3 \end{bmatrix} \text{ kg}$$

**The stiffness matrix.** The first spring joins the wall to mass 1: it adds $k_1 = 600$ to mass 1's diagonal. The second spring joins mass 1 to mass 2: it adds $k_2 = 300$ to both diagonals and $-k_2 = -300$ off the diagonal:

$$\begin{aligned}
K &= \begin{bmatrix} k_1 + k_2 & -k_2 \\ -k_2 & k_2 \end{bmatrix} &&\text{put the values in} \\
K &= \begin{bmatrix} 600 + 300 & -300 \\ -300 & 300 \end{bmatrix} &&\text{add} \\
K &= \mathbf{\begin{bmatrix} 900 & -300 \\ -300 & 300 \end{bmatrix} \text{ N/m}}
\end{aligned}$$

**The two equations of motion.** The movements are $u = (x_1, x_2)$. Row 1 of $M\ddot u + Ku = F$ is mass 1, and row 2 is mass 2:

$$2\ddot x_1 + 900x_1 - 300x_2 = F_1$$

$$3\ddot x_2 - 300x_1 + 300x_2 = F_2$$

## Your turn: lighter masses, softer springs
<!-- bite: a046b3f2-49a3-4ea3-a317-0649ec364214 -->

$m_1 = 1$ kg, $m_2 = 1$ kg, $k_1 = 400$ N/m, $k_2 = 100$ N/m. Write $M$, $K$ and the two equations of motion.

<details><summary>Check</summary>

**What we know:** $m_1 = 1$ kg, $m_2 = 1$ kg, $k_1 = 400$ N/m, $k_2 = 100$ N/m. **What we want:** $M = ?$, $K = ?$, the two ODEs

$$M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} \text{ kg}$$

$$\begin{aligned}
K &= \begin{bmatrix} k_1 + k_2 & -k_2 \\ -k_2 & k_2 \end{bmatrix} &&\text{put the values in} \\
K &= \begin{bmatrix} 400 + 100 & -100 \\ -100 & 100 \end{bmatrix} &&\text{add} \\
K &= \begin{bmatrix} 500 & -100 \\ -100 & 100 \end{bmatrix} \text{ N/m}
\end{aligned}$$

$$\ddot x_1 + 500x_1 - 100x_2 = F_1$$

$$\ddot x_2 - 100x_1 + 100x_2 = F_2$$

</details>

## Worked example 2: the first-order form
<!-- bite: 2a9d7015-79a7-42ba-bfa0-08c0b830fc28 -->

Take the system from worked example 1:

$$2\ddot x_1 + 900x_1 - 300x_2 = F_1 \qquad 3\ddot x_2 - 300x_1 + 300x_2 = F_2$$

Write it as a first-order system: four unknowns $x_1, x_2, v_1, v_2$, where $v = \dot x$.

**What we know:** the two equations of motion. **What we want:** $\dot x_1 = ?$, $\dot x_2 = ?$, $\dot v_1 = ?$, $\dot v_2 = ?$

The first two are the definition of velocity:

$$\dot x_1 = v_1$$

$$\dot x_2 = v_2$$

For the other two, write $\dot v$ in place of $\ddot x$ and get it alone:

$$\begin{aligned}
2\dot v_1 + 900x_1 - 300x_2 &= F_1 &&\text{subtract $900x_1$ from both sides} \\
2\dot v_1 - 300x_2 &= F_1 - 900x_1 &&\text{add $300x_2$ to both sides} \\
2\dot v_1 &= F_1 - 900x_1 + 300x_2 &&\text{divide both sides by $2$} \\
\dot v_1 &= \dfrac{F_1}{2} - 450x_1 + 150x_2
\end{aligned}$$

$$\begin{aligned}
3\dot v_2 - 300x_1 + 300x_2 &= F_2 &&\text{add $300x_1$ to both sides} \\
3\dot v_2 + 300x_2 &= F_2 + 300x_1 &&\text{subtract $300x_2$ from both sides} \\
3\dot v_2 &= F_2 + 300x_1 - 300x_2 &&\text{divide both sides by $3$} \\
\dot v_2 &= \dfrac{F_2}{3} + 100x_1 - 100x_2
\end{aligned}$$

Four first-order equations, one for each unknown — that is what a time-stepping program solves.

## Common pitfalls and traps
<!-- bite: e2ea1bff-82dd-4bc2-8c53-642a16bb1281 -->

1. **Forgetting the mass matrix.** Without $M\ddot u$ there is no inertia: you are back to $Ku = F$, the steady answer of lesson 05.
2. **Putting masses off the diagonal.** A mass sits at its own node: $M$ is diagonal for lumped masses.
3. **Mixing up $\dot u$ and $\ddot u$.** $\dot u$ is velocity; $\ddot u$ is acceleration — the equation needs acceleration.
4. **Signs in the stiffness matrix.** Off-diagonal entries are minus: when mass 2 moves away, the spring pulls mass 1 after it.

## Check your understanding
<!-- bite: 71822c3c-11b9-40d3-8dbe-8b96e621c738 -->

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
<!-- bite: 4728491d-c46f-488f-91b1-41d998fd802e -->

1. <!-- q: exact id="06a6b7c8" answer="400" -->
   Spring $k_1 = 250$ N/m joins a wall to mass 1, and spring $k_2 = 150$ N/m joins mass 1 to mass 2. What is $K_{11}$, in N/m?

   <details><summary>Answer</summary>

   **What we know:** $k_1 = 250$ N/m, $k_2 = 150$ N/m. **What we want:** $K_{11} = ?$

   $$\begin{aligned}
   K_{11} &= k_1 + k_2 &&\text{put the values in} \\
   K_{11} &= 250 + 150 &&\text{add} \\
   K_{11} &= \mathbf{400 \text{ N/m}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="06b6c7d8" answer="5" -->
   Masses of 3 kg and 5 kg sit at dofs 1 and 2. What is $M_{22}$, in kg?

   <details><summary>Answer</summary>

   **What we know:** $m_2 = 5$ kg at dof 2. **What we want:** $M_{22} = ?$

   $$M_{22} = \mathbf{5 \text{ kg}}$$

   </details>

3. <!-- q: exact id="06c7d8e9" answer="-450" -->
   A spring of 450 N/m joins mass 1 to mass 2. What is $K_{21}$, in N/m?

   <details><summary>Answer</summary>

   **What we know:** the joining spring, $k = 450$ N/m. **What we want:** $K_{21} = ?$

   $$\begin{aligned}
   K_{21} &= -k &&\text{put the value in} \\
   K_{21} &= \mathbf{-450 \text{ N/m}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="06d8e9f0" answer="150" -->
   Mass 1 obeys $4\ddot x_1 + 1000x_1 - 600x_2 = F_1$. Write it as $\dot v_1 = \ldots$ What number multiplies $x_2$?

   <details><summary>Answer</summary>

   **What we know:** the equation, with $\dot v_1 = \ddot x_1$. **What we want:** $\dot v_1 = ?$

   $$\begin{aligned}
   4\dot v_1 + 1000x_1 - 600x_2 &= F_1 &&\text{subtract $1000x_1$ from both sides} \\
   4\dot v_1 - 600x_2 &= F_1 - 1000x_1 &&\text{add $600x_2$ to both sides} \\
   4\dot v_1 &= F_1 - 1000x_1 + 600x_2 &&\text{divide both sides by $4$} \\
   \dot v_1 &= \dfrac{F_1}{4} - 250x_1 + 150x_2
   \end{aligned}$$

   The number in front of $x_2$ is **150**.

   </details>

## Flashcards
<!-- bite: 5f348616-fe9f-4134-b39a-b3c678e26849 -->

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
<!-- bite: 88fdbbde-4122-4893-af56-dca7e9904a03 -->

Two masses, $m_1 = 4$ kg and $m_2 = 6$ kg, stand in a row beside a wall: spring $k_1 = 800$ N/m from the wall to mass 1, spring $k_2 = 400$ N/m between the masses. Write $M$, $K$ and the two equations of motion.

**Done when:** $M = \begin{bmatrix} 4 & 0 \\ 0 & 6 \end{bmatrix}$ kg, $K = \begin{bmatrix} 1200 & -400 \\ -400 & 400 \end{bmatrix}$ N/m, and the two equations are $4\ddot x_1 + 1200x_1 - 400x_2 = F_1$ and $6\ddot x_2 - 400x_1 + 400x_2 = F_2$.

## Before moving on
<!-- bite: 5915b98a-d11a-40dd-972c-a0a862de4dfd -->

You are done when you can, with the lesson closed:

- [ ] Build $M$ and $K$ for a structure of masses and springs.
- [ ] Write $M\ddot u + Ku = F$, one equation per free dof.
- [ ] Turn it into a first-order system with velocities as extra unknowns.

The equation is set up. The next question is what it does: vibrate, settle, or shake itself apart. **Next:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

## Related
<!-- bite: df8ee49b-85c3-45db-911d-2867e1f8bfdb -->

- [[control-theory/19-time-response-1|Time Response 1: First-Order Systems]]: how a first-order system responds in time
- [[mathematics/06-calculus/05-ode/10-systems-of-linear-odes|Systems of Linear ODEs]]: solving equations with derivatives

## About this lesson
<!-- bite: adca8867-c925-4129-b60f-54f250ecb0a9 -->

**Level:** Foundation. **Covers:** the mass matrix, the equation $M\ddot u + Ku = F$, and the first-order form. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
