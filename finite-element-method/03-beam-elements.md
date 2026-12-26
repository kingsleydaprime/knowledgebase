---
id: f06fa819-5b52-455b-a97c-d7da8911e17a
---

# Beam Elements

**A beam is a bar that bends, so a node on it moves and turns.**

## Before you start
<!-- bite: 031a2b3c -->

- You can assemble springs and solve for the node movements: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].
- You can write the stiffness matrix of a sloping bar and solve a truss by hand: [[finite-element-method/02-truss-elements|Truss Elements]].
- You know a moment: moment = force × perpendicular distance.

**After this lesson you will be able to:**

1. Say what a beam element is, and how it differs from a truss bar.
2. Write the stiffness matrix of one beam element.
3. Solve a cantilever and a fixed-fixed beam by hand: deflections, slopes and reactions.

## What a beam element is
<!-- bite: 032d3e4f -->

Last lesson every bar was pinned at both ends, so it could only stretch or squash. A beam's ends are fixed into the structure, so they cannot turn freely — load a beam, and it bends.

> **A beam element (also called a flexural element) is a straight element whose ends are held against rotation, so it carries shear force and bending moment as well as axial force.**

Each node now has **two** unknowns: how far it moves up or down ($v$), and how much it turns ($\theta$). A beam element has four unknowns in all: $v_1$ and $\theta_1$ at node 1, $v_2$ and $\theta_2$ at node 2.

## Think of it like this
<!-- bite: 033f4a5b -->

Hold a ruler over the edge of a table and press on its free end. The ruler bends, and its free end turns as well as moves down. A diving board under a diver does the same.

Where it stops matching: the ruler bends in one smooth curve. Our beam element guesses the curve between its two nodes, so it is exact only when that guess is right — more elements, smaller guess, better answer.

## Terms used in beam elements
<!-- bite: 034a5b6c -->

1. **Bending moment**: This is written $M$. This is the turning effect at a section of the beam, force times perpendicular distance, in N mm.
2. **Shear force**: This is written $V$. This is the force trying to slide one part of the beam past the other, in N.
3. **Rotation**: This is written $\theta$. This is how much a node turns, in radians; one radian is about 57°.
4. **Flexural rigidity**: This is written $EI$. Young's modulus $E$ times the second moment of area $I$; it says how hard the beam is to bend, in N mm².
5. **Hogging and sagging**: Hogging bends the beam like a frown (top stretched); sagging bends it like a smile (bottom stretched).

![A beam element with its four unknowns: vertical movement $v$ and rotation $\theta$ at each node, with the sign convention.](images/fem-beam-element.svg)

## The stiffness matrix of one beam element
<!-- bite: 035b6c7d -->

For one beam of length $L$, with $E$ and $I$ constant along it, the rule is the standard beam stiffness matrix. The rows and columns go in the order $v_1, \theta_1, v_2, \theta_2$:

$$K_e = \dfrac{EI}{L^3}\begin{bmatrix} 12 & 6L & -12 & 6L \\ 6L & 4L^2 & -6L & 2L^2 \\ -12 & -6L & 12 & -6L \\ 6L & 2L^2 & -6L & 4L^2 \end{bmatrix}$$

The first and third columns multiply movements ($v$, in mm), so their entries are in N/mm. The second and fourth columns multiply rotations ($\theta$, in radians), so their entries are in N per radian in the force rows and N mm per radian in the moment rows.

Entry $12EI/L^3$, for example: hold node 1 fixed in every way, push node 2 down by 1 mm, and the force you need at node 2 is $12EI/L^3$. The matrix is symmetric: $K_{12} = K_{21}$, and so on — what node 1 does to node 2 is what node 2 does to node 1.

## A beam on one page
<!-- bite: 036c7d8e -->

1. **Number the nodes.** Each node has two unknowns: $v$ (up) and $\theta$ (turn).
2. **For each beam**, find $L$, $E$ and $I$, then $EI/L^3$ and the twelve matrix entries (six distinct ones, repeated by symmetry).
3. **Assemble** $K$, adding entries at shared nodes.
4. **Write $Ku = F$**: vertical forces on the force rows, moments (couples) on the moment rows.
5. **Supports:** cross out the row and column of every fixed DOF — a fixed node has $v = 0$ and $\theta = 0$.
6. **Solve** for the remaining $v$ and $\theta$.
7. **Go back:** the crossed-out rows give the reactions, and each beam's end forces follow from its own matrix.
8. **Check:** forces and moments balance.

## Worked example 1: the stiffness matrix of one beam
<!-- bite: 037d8e9f -->

A steel beam ($E = 200{,}000$ MPa) has $I = 2{,}000{,}000$ mm⁴ and $L = 1000$ mm. Write its stiffness matrix.

![A beam 1000 mm long, with $E = 200{,}000$ MPa and $I = 2{,}000{,}000$ mm⁴ marked.](images/fem-beam-matrix.svg)

**What we know:** $E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, $L = 1000$ mm. **What we want:** $EI/L^3 = ?$, $K_e = ?$

$$\begin{aligned}
EI &= E \times I &&\text{put the values in} \\
EI &= 200{,}000 \times 2{,}000{,}000 &&\text{multiply} \\
EI &= 400{,}000{,}000{,}000 \text{ N mm}^2
\end{aligned}$$

$$\begin{aligned}
L^3 &= L \times L \times L &&\text{put the values in} \\
L^3 &= 1000^3 &&\text{cube} \\
L^3 &= 1{,}000{,}000{,}000 \text{ mm}^3
\end{aligned}$$

$$\begin{aligned}
\dfrac{EI}{L^3} &= \dfrac{EI}{L^3} &&\text{put the values in} \\
\dfrac{EI}{L^3} &= \dfrac{400{,}000{,}000{,}000}{1{,}000{,}000{,}000} &&\text{divide} \\
\dfrac{EI}{L^3} &= \mathbf{400 \text{ N/mm}}
\end{aligned}$$

Multiplying each entry by 400:

$$K_e = \begin{bmatrix} 4800 & 2{,}400{,}000 & -4800 & 2{,}400{,}000 \\ 2{,}400{,}000 & 1{,}600{,}000{,}000 & -2{,}400{,}000 & 800{,}000{,}000 \\ -4800 & -2{,}400{,}000 & 4800 & -2{,}400{,}000 \\ 2{,}400{,}000 & 800{,}000{,}000 & -2{,}400{,}000 & 1{,}600{,}000{,}000 \end{bmatrix}$$

**Check:** the matrix is symmetric, and the centre entries are far larger than the corner ones — a stiff beam resists turning much more than it resists moving.

## Your turn: a shorter beam
<!-- bite: 038e9f0a -->

The same steel beam ($E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴) is now $800$ mm long. Find $EI/L^3$ and the four distinct entries of its matrix.

<details><summary>Check</summary>

**What we know:** $E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, $L = 800$ mm. **What we want:** $EI/L^3 = ?$, $12EI/L^3 = ?$, $6LEI/L^3 = ?$, $4L^2EI/L^3 = ?$, $2L^2EI/L^3 = ?$

$$\begin{aligned}
EI &= E \times I &&\text{put the values in} \\
EI &= 200{,}000 \times 2{,}000{,}000 &&\text{multiply} \\
EI &= 400{,}000{,}000{,}000 \text{ N mm}^2
\end{aligned}$$

$$\begin{aligned}
L^3 &= L \times L \times L &&\text{put the values in} \\
L^3 &= 800^3 &&\text{cube} \\
L^3 &= 512{,}000{,}000 \text{ mm}^3
\end{aligned}$$

$$\begin{aligned}
\dfrac{EI}{L^3} &= \dfrac{EI}{L^3} &&\text{put the values in} \\
\dfrac{EI}{L^3} &= \dfrac{400{,}000{,}000{,}000}{512{,}000{,}000} &&\text{divide} \\
\dfrac{EI}{L^3} &= \mathbf{781.25 \text{ N/mm}}
\end{aligned}$$

$$\begin{aligned}
12EI/L^3 &= 12 \times \dfrac{EI}{L^3} &&\text{put the value in} \\
12EI/L^3 &= 12 \times 781.25 &&\text{multiply} \\
12EI/L^3 &= \mathbf{9375}
\end{aligned}$$

$$\begin{aligned}
6L \times EI/L^3 &= 6 \times L \times \dfrac{EI}{L^3} &&\text{put the values in} \\
6L \times EI/L^3 &= 6 \times 800 \times 781.25 &&\text{multiply the first two} \\
6L \times EI/L^3 &= 4{,}800 \times 781.25 &&\text{multiply} \\
6L \times EI/L^3 &= \mathbf{3{,}750{,}000}
\end{aligned}$$

$$\begin{aligned}
4L^2 \times EI/L^3 &= 4 \times L^2 \times \dfrac{EI}{L^3} &&\text{put the values in} \\
4L^2 \times EI/L^3 &= 4 \times 640{,}000 \times 781.25 &&\text{multiply the first two} \\
4L^2 \times EI/L^3 &= 2{,}560{,}000 \times 781.25 &&\text{multiply} \\
4L^2 \times EI/L^3 &= \mathbf{2{,}000{,}000{,}000}
\end{aligned}$$

$$\begin{aligned}
2L^2 \times EI/L^3 &= 2 \times L^2 \times \dfrac{EI}{L^3} &&\text{put the values in} \\
2L^2 \times EI/L^3 &= 2 \times 640{,}000 \times 781.25 &&\text{multiply the first two} \\
2L^2 \times EI/L^3 &= 1{,}280{,}000 \times 781.25 &&\text{multiply} \\
2L^2 \times EI/L^3 &= \mathbf{1{,}000{,}000{,}000}
\end{aligned}$$

</details>

## Worked example 2: a cantilever with a tip load
<!-- bite: 039f0a1b -->

A steel cantilever ($E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴) is $1000$ mm long and is fixed into a wall at node 1. A load of $960$ N pulls down on the free end, node 2. Find the deflection and slope of the free end, and the reaction and moment at the wall.

![A cantilever fixed at node 1, pulled down with 960 N at node 2; the free end moves down and turns.](images/fem-cantilever.svg)

**What we know:** $E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, $L = 1000$ mm, $F_2 = -960$ N, $v_1 = 0$ mm, $\theta_1 = 0$ rad. **What we want:** $v_2 = ?$, $\theta_2 = ?$, $R_1 = ?$, $M_1 = ?$

$$\begin{aligned}
\dfrac{EI}{L^3} &= \dfrac{EI}{L^3} &&\text{put the values in} \\
\dfrac{EI}{L^3} &= \dfrac{400{,}000{,}000{,}000}{1{,}000{,}000{,}000} &&\text{divide} \\
\dfrac{EI}{L^3} &= \mathbf{400 \text{ N/mm}}
\end{aligned}$$

Node 1 is fixed in every way, so cross out dofs $v_1$ and $\theta_1$. The free dofs are $v_2$ and $\theta_2$:

$$\begin{aligned}
\begin{bmatrix} 4800 & -2{,}400{,}000 \\ -2{,}400{,}000 & 1{,}600{,}000{,}000 \end{bmatrix} \begin{bmatrix} v_2 \\ \theta_2 \end{bmatrix} &= \begin{bmatrix} -960 \\ 0 \end{bmatrix}
\end{aligned}$$

Row B gives $\theta_2$ in terms of $v_2$:

$$\begin{aligned}
-2{,}400{,}000v_2 + 1{,}600{,}000{,}000\theta_2 &= 0 &&\text{add $2{,}400{,}000v_2$ to both sides} \\
1{,}600{,}000{,}000\theta_2 &= 2{,}400{,}000v_2 &&\text{divide both sides by $1{,}600{,}000{,}000$} \\
\theta_2 &= 0.0015\,v_2
\end{aligned}$$

Row A:

$$\begin{aligned}
4800v_2 - 2{,}400{,}000\theta_2 &= -960 &&\text{put $\theta_2 = 0.0015v_2$ in} \\
4800v_2 - 2{,}400{,}000(0.0015v_2) &= -960 &&\text{multiply} \\
4800v_2 - 3600v_2 &= -960 &&\text{subtract on the left} \\
1200v_2 &= -960 &&\text{divide both sides by $1200$} \\
v_2 &= \mathbf{-0.8 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\theta_2 &= 0.0015v_2 &&\text{put $v_2 = -0.8$ in} \\
\theta_2 &= 0.0015(-0.8) &&\text{multiply} \\
\theta_2 &= \mathbf{-0.0012 \text{ rad}}
\end{aligned}$$

The free end moves 0.8 mm down and turns 0.0012 rad clockwise. The crossed-out rows give the wall reaction:

$$\begin{aligned}
R_1 &= -4800v_2 + 2{,}400{,}000\theta_2 &&\text{put $v_1 = \theta_1 = 0$ in} \\
R_1 &= -4800(-0.8) + 2{,}400{,}000(-0.0012) &&\text{put the values in} \\
R_1 &= 3840 + 2{,}400{,}000(-0.0012) &&\text{multiply the first pair} \\
R_1 &= 3840 - 2880 &&\text{multiply the last pair} \\
R_1 &= 3840 - 2880 &&\text{subtract} \\
R_1 &= \mathbf{960 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
M_1 &= -2{,}400{,}000v_2 + 800{,}000{,}000\theta_2 &&\text{put $v_1 = \theta_1 = 0$ in} \\
M_1 &= -2{,}400{,}000(-0.8) + 800{,}000{,}000(-0.0012) &&\text{put the values in} \\
M_1 &= 1{,}920{,}000 + 800{,}000{,}000(-0.0012) &&\text{multiply the first pair} \\
M_1 &= 1{,}920{,}000 - 960{,}000 &&\text{multiply the last pair} \\
M_1 &= 1{,}920{,}000 - 960{,}000 &&\text{subtract} \\
M_1 &= \mathbf{960{,}000 \text{ N mm}}
\end{aligned}$$

**Check:** $960$ N up at the wall balances the $960$ N down at the tip ✓, and the wall moment is $960 \times 1000 = 960{,}000$ N mm ✓.

## Worked example 3: a beam fixed at both ends
<!-- bite: 03a0b1c2 -->

A beam ($E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴) is $1000$ mm long and is fixed into walls at both ends. A load of $768$ N pulls down on the middle, node 2, which we model as two beam elements of $500$ mm each. Find the movement of the middle, the end moments, and the wall reactions.

![A beam fixed at both walls, pulled down with 768 N at midspan node 2; the middle moves down slightly.](images/fem-fixed-fixed.svg)

**What we know:** $E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, each element $L = 500$ mm, $F_2 = -768$ N, $v_1 = \theta_1 = v_3 = \theta_3 = 0$. **What we want:** $v_2 = ?$, $M_1 = ?$, $M_3 = ?$, $R_1 = ?$, $R_3 = ?$

$$\begin{aligned}
\dfrac{EI}{L^3} &= \dfrac{EI}{L^3} &&\text{put the values in} \\
\dfrac{EI}{L^3} &= \dfrac{400{,}000{,}000{,}000}{125{,}000{,}000} &&\text{divide} \\
\dfrac{EI}{L^3} &= \mathbf{3200 \text{ N/mm}}
\end{aligned}$$

For one element, with $6L = 3000$ and $4L^2 = 1{,}000{,}000$:

$$3200\begin{bmatrix} 12 & 3000 & -12 & 3000 \\ 3000 & 1{,}000{,}000 & -3000 & 500{,}000 \\ -12 & -3000 & 12 & -3000 \\ 3000 & 500{,}000 & -3000 & 1{,}000{,}000 \end{bmatrix} = \begin{bmatrix} 38{,}400 & 9{,}600{,}000 & -38{,}400 & 9{,}600{,}000 \\ 9{,}600{,}000 & 3{,}200{,}000{,}000 & -9{,}600{,}000 & 1{,}600{,}000{,}000 \\ -38{,}400 & -9{,}600{,}000 & 38{,}400 & -9{,}600{,}000 \\ 9{,}600{,}000 & 1{,}600{,}000{,}000 & -9{,}600{,}000 & 3{,}200{,}000{,}000 \end{bmatrix}$$

Assemble the two elements at node 2. The free dofs are $v_2$ and $\theta_2$:

$$\begin{aligned}
K_{22} &= k_e + k_e &&\text{put the values in} \\
K_{22} &= 38{,}400 + 38{,}400 &&\text{add the two elements} \\
K_{22} &= \mathbf{76{,}800}
\end{aligned}$$

$$K_{23} = -9{,}600{,}000 + 9{,}600{,}000 = \mathbf{0}, \qquad K_{33} = 3{,}200{,}000{,}000 + 3{,}200{,}000{,}000 = \mathbf{6{,}400{,}000{,}000}$$

So:

$$\begin{aligned}
\begin{bmatrix} 76{,}800 & 0 \\ 0 & 6{,}400{,}000{,}000 \end{bmatrix} \begin{bmatrix} v_2 \\ \theta_2 \end{bmatrix} &= \begin{bmatrix} -768 \\ 0 \end{bmatrix}
\end{aligned}$$

$$\begin{aligned}
76{,}800v_2 &= -768 &&\text{divide both sides by $76{,}800$} \\
v_2 &= \mathbf{-0.01 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
6{,}400{,}000{,}000\theta_2 &= 0 &&\text{divide both sides by $6{,}400{,}000{,}000$} \\
\theta_2 &= \mathbf{0 \text{ rad}}
\end{aligned}$$

By symmetry the middle turns neither way — sensible, since the load sits exactly in the middle. The crossed-out rows give the reactions:

$$\begin{aligned}
R_1 &= -38{,}400v_2 &&\text{put $v_1=\theta_1=v_3=\theta_3=0$ in} \\
R_1 &= -38{,}400(-0.01) &&\text{multiply} \\
R_1 &= \mathbf{384 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
M_1 &= 9{,}600{,}000(-v_2) &&\text{put $v_2 = -0.01$ in} \\
M_1 &= 9{,}600{,}000(0.01) &&\text{multiply} \\
M_1 &= \mathbf{96{,}000 \text{ N mm}}
\end{aligned}$$

By symmetry $R_3 = 384$ N and $M_3 = -96{,}000$ N mm (the other wall's moment has the opposite sign — both ends hog).

**Check:** $384 + 384 = 768$ N, so the two wall reactions balance the load ✓.

## Common pitfalls and traps
<!-- bite: 03b2c3d4 -->

1. **Treating a beam like a truss bar.** A beam's ends turn; a bar's ends are pinned. Using $k = EA/L$ for a beam gives the wrong answer.
2. **Mixing up $v$ and $\theta$ rows.** A force goes on a $v$ row; a moment (couple) goes on a $\theta$ row.
3. **Forgetting to fix the rotation.** A fixed node has $v = 0$ **and** $\theta = 0$ — cross out both dofs.
4. **Signs of moments.** Hogging at both ends of a fixed-fixed beam means the two end moments have opposite signs on the two nodes.

## Check your understanding
<!-- bite: 03c4d5e6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="03d6e7f8" -->
   A beam element's node has how many unknowns?

   - [x] Two: vertical movement $v$ and rotation $\theta$
   - [ ] One: vertical movement only
   - [ ] Three: movement up, movement across, and rotation
   - [ ] Four: two movements and two rotations

   <details><summary>Answer</summary>

   A beam node moves up or down and turns: two unknowns. A truss bar node has two too (across and up), but a spring node has one.

   </details>

2. <!-- q: gap id="03e7f8a9" answers="EI/L³;12" -->
   In the beam stiffness matrix, the entry in row 1, column 1 is $12\times$___, and entry $12EI/L^3$ is the force needed to push node 2 down by 1 mm with node 1 held ___.

   <details><summary>Answer</summary>

   $EI/L^3$, fixed in every way ($v_1 = 0$ and $\theta_1 = 0$).

   </details>

3. <!-- q: open id="03f8a9b0" -->
   A fixed-fixed beam with a load at midspan: why can you not solve it with equilibrium alone?

   <details><summary>Answer</summary>

   There are four unknown reactions (force and moment at each wall) but only three equilibrium equations, so the problem is statically indeterminate. The beam's stiffness — its deflections — supplies the missing equation.

   </details>

4. <!-- q: mcq id="03a9b0c1" -->
   In a fixed-fixed beam with a downward midspan load, what happens at the ends?

   - [x] Both ends hog, with moments of opposite sign on the two walls
   - [ ] Both ends sag
   - [ ] The ends are free to turn
   - [ ] Nothing: the ends carry no moment

   <details><summary>Answer</summary>

   The beam bends concave-down over the supports (hogging); the wall on the left pushes one way, the wall on the right the other.

   </details>

## Check your understanding: worked problems
<!-- bite: 03b0c1d2 -->

1. <!-- q: exact id="03c1d2e3" answer="781.25" -->
   A steel beam ($E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴) is $800$ mm long. What is $EI/L^3$, in N/mm?

   <details><summary>Answer</summary>

   **What we know:** $E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, $L = 800$ mm. **What we want:** $EI/L^3 = ?$

   $$\begin{aligned}
   EI &= E \times I &&\text{put the values in} \\
   EI &= 200{,}000 \times 2{,}000{,}000 &&\text{multiply} \\
   EI &= 400{,}000{,}000{,}000 \text{ N mm}^2
   \end{aligned}$$

   $$\begin{aligned}
   L^3 &= L \times L \times L &&\text{put the values in} \\
   L^3 &= 800^3 &&\text{cube} \\
   L^3 &= 512{,}000{,}000 \text{ mm}^3
   \end{aligned}$$

   $$\begin{aligned}
   \dfrac{EI}{L^3} &= \dfrac{EI}{L^3} &&\text{put the values in} \\
   \dfrac{EI}{L^3} &= \dfrac{400{,}000{,}000{,}000}{512{,}000{,}000} &&\text{divide} \\
   \dfrac{EI}{L^3} &= \mathbf{781.25 \text{ N/mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="03d2e3f4" answer="-0.8" -->
   A steel cantilever ($E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, $L = 1000$ mm) carries a 960 N load down at its free end. How far does the free end move, in mm?

   <details><summary>Answer</summary>

   **What we know:** $E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴, $L = 1000$ mm, $F = -960$ N. **What we want:** $v = ?$

   $$\begin{aligned}
   v &= \dfrac{FL^3}{3EI} &&\text{put the values in} \\
   v &= \dfrac{-960 \times 1000^3}{3 \times 400{,}000{,}000{,}000} &&\text{cube $1000$} \\
   v &= \dfrac{-960 \times 1{,}000{,}000{,}000}{1{,}200{,}000{,}000{,}000} &&\text{multiply below} \\
   v &= \dfrac{-960{,}000{,}000{,}000}{1{,}200{,}000{,}000{,}000} &&\text{divide} \\
   v &= \mathbf{-0.8 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="03e3f4a5" answer="960000" accept="960,000" -->
   The same cantilever: what is the fixed-end moment at the wall, in N mm?

   <details><summary>Answer</summary>

   **What we know:** $F = 960$ N, $L = 1000$ mm. **What we want:** $M = ?$

   $$\begin{aligned}
   M &= FL &&\text{put the values in} \\
   M &= 960 \times 1000 &&\text{multiply} \\
   M &= \mathbf{960{,}000 \text{ N mm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="03f4a5b6" answer="96000" accept="96,000" -->
   A beam fixed at both ends ($L = 1000$ mm) carries a 768 N load down at midspan. What is the fixed-end moment at each wall, in N mm?

   <details><summary>Answer</summary>

   **What we know:** $F = 768$ N, $L = 1000$ mm. **What we want:** $M = ?$

   $$\begin{aligned}
   M &= \dfrac{FL}{8} &&\text{put the values in} \\
   M &= \dfrac{768 \times 1000}{8} &&\text{multiply on top} \\
   M &= \dfrac{768{,}000}{8} &&\text{divide} \\
   M &= \mathbf{96{,}000 \text{ N mm}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 03a5b6c7 -->

1. <!-- card: id="03b6c7d8" --> What are the four unknowns of a beam element?

   <details><summary>Answer</summary>

   $v_1, \theta_1, v_2, \theta_2$: vertical movement and rotation at each node.

   </details>

2. <!-- card: id="03c7d8e9" --> Write the factor that multiplies the beam matrix.

   <details><summary>Answer</summary>

   $EI/L^3$: flexural rigidity divided by length cubed.

   </details>

3. <!-- card: id="03d8e9f0" --> What do you cross out for a fixed node?

   <details><summary>Answer</summary>

   Its row and column — both dofs, $v = 0$ and $\theta = 0$.

   </details>

4. <!-- card: id="03e9f0a1" --> What is the fixed-end moment of a fixed-fixed beam with a midspan load $F$?

   <details><summary>Answer</summary>

   $FL/8$ at each end, hogging.

   </details>

## Practice — independent task
<!-- bite: 03f0a1b2 -->

Take a steel beam ($E = 200{,}000$ MPa, $I = 2{,}000{,}000$ mm⁴) of length $600$ mm, fixed at both ends, with a 480 N load down at midspan. Model it as two elements and find the midspan movement, the end moment and each wall reaction.

**Done when:** the movement is $-0.01$ mm, each end moment is $30{,}000$ N mm hogging, and each wall reaction is 240 N up — with the reactions adding up to the load.

## Before moving on
<!-- bite: 03a1b2c3 -->

You are done when you can, with the lesson closed:

- [ ] Write the stiffness matrix of one beam element from $E$, $I$ and $L$.
- [ ] Solve a cantilever with a tip load: deflection, slope, reaction and moment.
- [ ] Solve a fixed-fixed beam with a midspan load, and check the reactions.

Beams bend one way. But real structures are loaded from every direction, and parts are not all flexible. **Next:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]], where a stiff part joins a flexible one.

## Related
<!-- bite: 03b2c3d4 -->

- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: elements and checking a mesh
- [[statics/09-beams-and-cables/01-shear-force-and-bending-moment|Shear Force and Bending Moment]]: the forces inside a beam

## About this lesson
<!-- bite: 03c3d4e5 -->

**Level:** Foundation. **Covers:** the beam element, its stiffness matrix, and cantilever and fixed-fixed beams solved by hand. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
