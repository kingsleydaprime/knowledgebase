---
id: 6be50071-a83d-4ba3-bdd3-18d6aabc149f
---

# Static Analysis of Complex Structures

**Many elements joined at many nodes: assemble them all, cross out the supports, and solve.**

## Before you start
<!-- bite: 6d16f3f1-f342-49cb-9320-76d0df0c2ef9 -->

- You can write the stiffness matrix of a sloping bar: [[finite-element-method/02-truss-elements|Truss Elements]].
- You can assemble springs at a shared node: [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].
- You know moments and equilibrium of a rigid body: [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

**After this lesson you will be able to:**

1. Assemble the stiffness matrix of a structure with several bars.
2. Solve for the node movements, the bar forces and the reactions.
3. Check your answer with equilibrium.

## What static analysis of a complex structure is
<!-- bite: 23a9c051-ede6-47e3-bafc-cbee8dd78f64 -->

A real structure — a roof truss, a gantry, a bridge — has many bars and many nodes. Every bar has its own small stiffness matrix, and every shared node adds the bars' numbers together. That is assembly, and after it comes the same solve you already know: cross out the fixed dofs, solve for the rest, and go back for the forces and reactions.

> **Static analysis of a complex structure is the assembly and solution of many elements under steady loads, giving the movement of every node, the force in every element, and the reaction at every support.**

Nothing here moves with time — that is for lessons 06 and 07.

## Think of it like this
<!-- bite: 554b8df4-8757-4083-bafe-ccf1d786cfd7 -->

A row of people holding hands, each person joined to the neighbours on both sides. Pull one person, and the force spreads through every link in the row. To find how far each person moves, you write one rule for each pair of hands, add them where people meet, and solve the whole lot at once.

Where it stops matching: people choose how hard to hold on. Nodes do not choose — the forces at a shared node must balance exactly.

## Terms used in static analysis
<!-- bite: 4d336cef-aa92-4761-9d2b-353a8c25356d -->

1. **Assembly**: adding each element's numbers into the big matrix at the rows and columns of its own nodes, where nodes are shared.
2. **Free dof**: a movement that is not fixed — an unknown to be solved for.
3. **Reaction**: the force a support pushes back with, read from a crossed-out row.
4. **Statically determinate**: a structure whose reactions and forces follow from equilibrium alone. Both trusses in this lesson are, which is why we can check them with equilibrium. A fixed-fixed beam is not — its end moments need the stiffness, as you saw in lesson 03.

![A roof truss: two sloping bars hold a load at the apex, and both ends are supported.](images/fem-roof-truss.svg)

## A structure on one page
<!-- bite: 883d2545-0f2c-4cc4-bc07-730a5998d1b8 -->

1. **Number the nodes and bars**, and write down the node positions.
2. **For each bar**, find $L$, $k = EA/L$, $c$ and $s$, then $kc^2$, $kcs$ and $ks^2$.
3. **Assemble** at every free node: add $kc^2$, $kcs$ and $ks^2$ from each bar that touches it.
4. **Write $Ku = F$** for the free dofs only — loads pointing down or left are minus.
5. **Solve** for the free movements.
6. **Bar force:** $N = k[c(u_2 - u_1) + s(v_2 - v_1)]$. Plus is tension, minus is compression.
7. **Reactions** from the crossed-out rows.
8. **Check:** forces balance at every joint, and loads plus reactions add to 0.

## Worked example 1: a roof truss
<!-- bite: 6137f7b7-0d0c-48d2-9b71-fc1ec4aa1b02 -->

A roof truss has two steel bars ($E = 200{,}000$ MPa, $A = 500$ mm² each) meeting at the apex, node 3. Node 1 (0, 0) is pinned to the left wall, node 2 (4000, 0) is pinned to the right wall, so neither can move, and the apex node 3 is at (2000, 1500), all in millimetres. A load of 28,800 N pulls down at the apex. Find how far the apex moves, the force in each bar, and the wall reactions.

![A roof truss: two sloping bars hold a load at the apex, and both ends are supported.](images/fem-roof-truss.svg)

**What we know:** node 1 (0, 0) and node 2 (4000, 0) fixed, node 3 (2000, 1500), $E = 200{,}000$ MPa, $A = 500$ mm², load 28,800 N down at node 3. **What we want:** $u_3 = ?$, $v_3 = ?$, $N_1 = ?$, $N_2 = ?$, reactions $= ?$

**Bar 1-3:** from node 1 to node 3 is $x = 2000$ mm across and $y = 1500$ mm up:

$$\begin{aligned}
L &= \sqrt{x^2 + y^2} &&\text{put the values in} \\
L &= \sqrt{2000^2 + 1500^2} &&\text{square the first} \\
L &= \sqrt{4{,}000{,}000 + 1500^2} &&\text{square the second} \\
L &= \sqrt{4{,}000{,}000 + 2{,}250{,}000} &&\text{add} \\
L &= \sqrt{6{,}250{,}000} &&\text{take the square root} \\
L &= 2500 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
c &= \dfrac{x}{L} &&\text{put the values in} \\
c &= \dfrac{2000}{2500} &&\text{divide} \\
c &= 0.8
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{y}{L} &&\text{put the values in} \\
s &= \dfrac{1500}{2500} &&\text{divide} \\
s &= 0.6
\end{aligned}$$

$$\begin{aligned}
k &= \dfrac{EA}{L} &&\text{put the values in} \\
k &= \dfrac{200{,}000 \times 500}{2500} &&\text{multiply on top} \\
k &= \dfrac{100{,}000{,}000}{2500} &&\text{divide} \\
k &= 40{,}000 \text{ N/mm}
\end{aligned}$$

Now the three numbers of the bar, with $k = 40{,}000$ N/mm:

| | Multiplier | × $k$, in N/mm |
|:--|--:|--:|
| $kc^2$ | $0.8^2 = 0.64$ | 25,600 |
| $kcs$ | $0.8 \times 0.6 = 0.48$ | 19,200 |
| $ks^2$ | $0.6^2 = 0.36$ | 14,400 |

**Bar 2-3** goes 2000 left and 1500 up from node 2 to node 3, so $c = -0.8$ and $s = 0.6$:

$$kc^2 = 25{,}600, \qquad kcs = -19{,}200, \qquad ks^2 = 14{,}400$$

**Assemble at node 3**, the only free node. The $kc^2$ and $ks^2$ numbers add, and the two $kcs$ numbers cancel:

| N/mm | $kc^2$ | $kcs$ | $ks^2$ |
|:--|--:|--:|--:|
| Bar 1 | 25,600 | 19,200 | 14,400 |
| Bar 2 | 25,600 | −19,200 | 14,400 |
| **Total** | **51,200** | **0** | **28,800** |

With 0 in the $kcs$ place, each row has one unknown:

$$\begin{aligned}
51{,}200u_3 &= 0 &&\text{divide both sides by $51{,}200$} \\
u_3 &= \mathbf{0 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
28{,}800v_3 &= -28{,}800 &&\text{divide both sides by $28{,}800$} \\
v_3 &= \mathbf{-1 \text{ mm}}
\end{aligned}$$

The apex moves 1 mm down and not across — as symmetry demands.

**Bar forces.** With $u_3 = 0$ and $v_3 = -1$ mm:

$$\begin{aligned}
N_1 &= k\bigl[c(u_3 - u_1) + s(v_3 - v_1)\bigr] &&\text{put the values in} \\
N_1 &= 40{,}000\bigl[0.8(0) + 0.6(-1)\bigr] &&\text{multiply each pair} \\
N_1 &= 40{,}000(0 - 0.6) &&\text{subtract in the bracket} \\
N_1 &= 40{,}000(-0.6) &&\text{multiply} \\
N_1 &= \mathbf{-24{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
N_2 &= k\bigl[c(u_3 - u_2) + s(v_3 - v_2)\bigr] &&\text{put the values in} \\
N_2 &= 40{,}000\bigl[-0.8(0) + 0.6(-1)\bigr] &&\text{multiply each pair} \\
N_2 &= 40{,}000(0 - 0.6) &&\text{subtract in the bracket} \\
N_2 &= 40{,}000(-0.6) &&\text{multiply} \\
N_2 &= \mathbf{-24{,}000 \text{ N}}
\end{aligned}$$

Both bars are in compression: the load pushes the apex down, and the bars push back.

**Stresses:**

$$\begin{aligned}
\sigma_1 &= \dfrac{N_1}{A} &&\text{put the values in} \\
\sigma_1 &= \dfrac{-24{,}000}{500} &&\text{divide} \\
\sigma_1 &= \mathbf{-48 \text{ MPa}}
\end{aligned}$$

and the same for bar 2.

**Reactions.** Each bar pushes its wall outwards and downwards, so each wall pushes back inwards and upwards. The across part is 0.8 of the bar force, 19,200 N, and the up part is 0.6 of it, 14,400 N:

| | across N | up N |
|:--|--:|--:|
| wall 1 on the truss | 19,200 | 14,400 |
| wall 2 on the truss | −19,200 | 14,400 |

**Check:** across: $19{,}200 - 19{,}200 = 0$ ✓. Up: $14{,}400 + 14{,}400 = 28{,}800$ N, the load ✓.

## Worked example 2: the wall bracket, solved by assembly
<!-- bite: d3fedc45-1270-4b9c-b58c-98e50afd6a68 -->

The bracket from lesson 02: node 1 (0, 0) and node 2 (0, 1500) are fixed into the wall, node 3 (2000, 0) carries a 12,000 N load straight down. Bar 1-3 is flat, $A = 400$ mm²; bar 2-3 slopes, $A = 625$ mm². Solve it again with the assembly table.

![The wall bracket: node 3 moves down and towards the wall.](images/fem-bracket.svg)

**What we know:** the positions, $E = 200{,}000$ MPa, $A_1 = 400$ mm², $A_2 = 625$ mm², load 12,000 N down at node 3. **What we want:** $u_3 = ?$, $v_3 = ?$, $N_1 = ?$, $N_2 = ?$

**Bar 1-3** is flat: $L = 2000$ mm, $c = 1$, $s = 0$.

$$\begin{aligned}
k_1 &= \dfrac{EA_1}{L_1} &&\text{put the values in} \\
k_1 &= \dfrac{200{,}000 \times 400}{2000} &&\text{multiply on top} \\
k_1 &= \dfrac{80{,}000{,}000}{2000} &&\text{divide} \\
k_1 &= 40{,}000 \text{ N/mm}
\end{aligned}$$

$$kc^2 = 40{,}000, \qquad kcs = 0, \qquad ks^2 = 0$$

**Bar 2-3** is 2000 across and 1500 down, so $L = 2500$ mm, $c = 0.8$, $s = -0.6$:

$$\begin{aligned}
k_2 &= \dfrac{EA_2}{L_2} &&\text{put the values in} \\
k_2 &= \dfrac{200{,}000 \times 625}{2500} &&\text{multiply on top} \\
k_2 &= \dfrac{125{,}000{,}000}{2500} &&\text{divide} \\
k_2 &= 50{,}000 \text{ N/mm}
\end{aligned}$$

$$kc^2 = 32{,}000, \qquad kcs = -24{,}000, \qquad ks^2 = 18{,}000$$

**Assemble at node 3:**

| N/mm | $kc^2$ | $kcs$ | $ks^2$ |
|:--|--:|--:|--:|
| Bar 1 | 40,000 | 0 | 0 |
| Bar 2 | 32,000 | −24,000 | 18,000 |
| **Total** | **72,000** | **−24,000** | **18,000** |

$$\begin{aligned}
\begin{bmatrix} 72{,}000 & -24{,}000 \\ -24{,}000 & 18{,}000 \end{bmatrix} \begin{bmatrix} u_3 \\ v_3 \end{bmatrix} &= \begin{bmatrix} 0 \\ -12{,}000 \end{bmatrix}
\end{aligned}$$

Row A gives $v_3$ in terms of $u_3$:

$$\begin{aligned}
72{,}000u_3 - 24{,}000v_3 &= 0 &&\text{add $24{,}000v_3$ to both sides} \\
72{,}000u_3 &= 24{,}000v_3 &&\text{divide both sides by $24{,}000$} \\
3u_3 &= v_3
\end{aligned}$$

Row B:

$$\begin{aligned}
-24{,}000u_3 + 18{,}000v_3 &= -12{,}000 &&\text{put $v_3 = 3u_3$ in} \\
-24{,}000u_3 + 18{,}000(3u_3) &= -12{,}000 &&\text{multiply} \\
-24{,}000u_3 + 54{,}000u_3 &= -12{,}000 &&\text{add on the left} \\
30{,}000u_3 &= -12{,}000 &&\text{divide both sides by $30{,}000$} \\
u_3 &= \mathbf{-0.4 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
v_3 &= 3u_3 &&\text{put the value in} \\
v_3 &= 3(-0.4) &&\text{multiply} \\
v_3 &= \mathbf{-1.2 \text{ mm}}
\end{aligned}$$

**Bar forces** (nodes 1 and 2 do not move):

$$\begin{aligned}
N_1 &= k_1(cu_3 + sv_3) &&\text{put the values in} \\
N_1 &= 40{,}000\bigl[1(-0.4) + 0(-1.2)\bigr] &&\text{multiply each pair} \\
N_1 &= 40{,}000(-0.4) &&\text{multiply} \\
N_1 &= \mathbf{-16{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
N_2 &= k_2(cu_3 + sv_3) &&\text{put the values in} \\
N_2 &= 50{,}000\bigl[0.8(-0.4) + (-0.6)(-1.2)\bigr] &&\text{multiply each pair} \\
N_2 &= 50{,}000(-0.32 + 0.72) &&\text{add in the bracket} \\
N_2 &= 50{,}000(0.4) &&\text{multiply} \\
N_2 &= \mathbf{20{,}000 \text{ N}}
\end{aligned}$$

**Stresses:**

$$\begin{aligned}
\sigma_1 &= \dfrac{N_1}{A_1} &&\text{put the values in} \\
\sigma_1 &= \dfrac{-16{,}000}{400} &&\text{divide} \\
\sigma_1 &= \mathbf{-40 \text{ MPa}}
\end{aligned}$$

$$\begin{aligned}
\sigma_2 &= \dfrac{N_2}{A_2} &&\text{put the values in} \\
\sigma_2 &= \dfrac{20{,}000}{625} &&\text{divide} \\
\sigma_2 &= \mathbf{32 \text{ MPa}}
\end{aligned}$$

**Check at node 3:** bar 2 pulls up with $0.6 \times 20{,}000 = 12{,}000$ N — the load ✓; bar 2 pulls towards the wall with $0.8 \times 20{,}000 = 16{,}000$ N, and bar 1 pushes away with 16,000 N ✓.

## Common pitfalls and traps
<!-- bite: 4dad3ee7-6968-47b7-be25-d37c75d60bb9 -->

1. **Adding at the wrong node.** Each bar's numbers go on the rows and columns of its own two nodes — check both ends.
2. **Losing the minus in $c$ or $s$.** Take end 2 minus end 1, for both across and up.
3. **Solving dofs that are fixed.** Cross out fixed dofs first — only free movements are unknowns.
4. **Stopping at the movements.** The movement is not the answer: the bar force and the reaction are what the structure needs.

## Check your understanding
<!-- bite: 743fd168-3b39-4c16-bcaf-0e9a0d879037 -->

Try each one before you open the answer.

1. <!-- q: mcq id="05a0b1c2" -->
   In assembly, what happens where two bars share a node?

   - [x] Their numbers are added
   - [ ] They are multiplied
   - [ ] The smaller one is dropped
   - [ ] Nothing: each bar keeps its own matrix

   <details><summary>Answer</summary>

   Their numbers are added — that is what assembly means.

   </details>

2. <!-- q: gap id="05b1c2d3" answers="kc²;kcs;ks²" -->
   For each bar you work out ___, ___ and ___, then add them at every node the bar touches.

   <details><summary>Answer</summary>

   $kc^2$, $kcs$ and $ks^2$.

   </details>

3. <!-- q: open id="05c2d3e4" -->
   Why can you not always solve a structure by writing equilibrium for each joint alone?

   <details><summary>Answer</summary>

   Each joint gives two equations. A simple truss has just enough of them. Add extra bars or supports, and there are more unknown forces than equations. The elements' stiffness — how much they stretch — supplies the missing equations.

   </details>

4. <!-- q: mcq id="05d3e4f5" -->
   A node is fixed into a wall. What do you do with its dofs before solving?

   - [ ] Keep them as unknowns
   - [x] Cross out their rows and columns
   - [ ] Set all their loads to zero
   - [ ] Double their stiffness

   <details><summary>Answer</summary>

   A fixed node has $u = 0$ and $v = 0$ — cross out both dofs, and read its reaction from the crossed-out row later.

   </details>

## Check your understanding: worked problems
<!-- bite: 81e040f8-8a82-42a5-a0d7-ac55508396bf -->

1. <!-- q: exact id="05f5a6b7" answer="25000" -->
   A node is held by two bars in the across direction: bar 1 gives $kc^2 = 10{,}000$ N/mm and bar 2 gives $kc^2 = 15{,}000$ N/mm. What number goes on the across row of the assembled matrix at that node?

   <details><summary>Answer</summary>

   **What we know:** $kc^2_1 = 10{,}000$ N/mm, $kc^2_2 = 15{,}000$ N/mm. **What we want:** $K = ?$

   $$\begin{aligned}
   K &= kc^2_1 + kc^2_2 &&\text{put the values in} \\
   K &= 10{,}000 + 15{,}000 &&\text{add} \\
   K &= \mathbf{25{,}000 \text{ N/mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="05a6b7c8" answer="2000" -->
   A bar has $k = 20{,}000$ N/mm, $c = 0.6$ and $s = 0.8$. End 2 moves 0.5 mm across and −0.25 mm up relative to end 1. What is the force in the bar?

   <details><summary>Answer</summary>

   **What we know:** $k = 20{,}000$ N/mm, $c = 0.6$, $s = 0.8$, $u_2 - u_1 = 0.5$ mm, $v_2 - v_1 = -0.25$ mm. **What we want:** $N = ?$

   $$\begin{aligned}
   N &= k\bigl[c(u_2 - u_1) + s(v_2 - v_1)\bigr] &&\text{put the values in} \\
   N &= 20{,}000\bigl[0.6(0.5) + 0.8(-0.25)\bigr] &&\text{multiply each pair} \\
   N &= 20{,}000(0.3 - 0.2) &&\text{subtract in the bracket} \\
   N &= 20{,}000(0.1) &&\text{multiply} \\
   N &= \mathbf{2{,}000 \text{ N}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="05b7c8d9" answer="4500" -->
   Two identical walls hold a structure, and a load of 9,000 N hangs symmetrically between them. What is each wall's vertical reaction?

   <details><summary>Answer</summary>

   **What we know:** load $W = 9{,}000$ N, shared equally by two walls. **What we want:** $R = ?$

   $$\begin{aligned}
   R &= \dfrac{W}{2} &&\text{put the values in} \\
   R &= \dfrac{9{,}000}{2} &&\text{divide} \\
   R &= \mathbf{4{,}500 \text{ N}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="05c8d9e0" answer="0.003" -->
   A rigid base 5000 mm long has its left end move down 25 mm and its right end move down 10 mm. What is its tilt, in radians?

   <details><summary>Answer</summary>

   **What we know:** left end $\delta_A = 25$ mm down, right end $\delta_B = 10$ mm down, length $L = 5000$ mm. **What we want:** $\theta = ?$

   $$\begin{aligned}
   \theta &= \dfrac{\delta_A - \delta_B}{L} &&\text{put the values in} \\
   \theta &= \dfrac{25 - 10}{5000} &&\text{subtract on top} \\
   \theta &= \dfrac{15}{5000} &&\text{divide} \\
   \theta &= \mathbf{0.003 \text{ rad}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 44de7525-903e-4bf1-adc0-a76ab15fc162 -->

1. <!-- card: id="05e0f1a2" --> What is assembly?

   <details><summary>Answer</summary>

   Adding each element's stiffness numbers into the big matrix at its own nodes, where nodes are shared.

   </details>

2. <!-- card: id="05f1a2b3" --> What are $kc^2$, $kcs$ and $ks^2$?

   <details><summary>Answer</summary>

   The three numbers that fill the matrix of a sloping bar: across-across, across-up, and up-up.

   </details>

3. <!-- card: id="05a2b3c4" --> How do you get the force in a bar from the movements?

   <details><summary>Answer</summary>

   $N = k[c(u_2 - u_1) + s(v_2 - v_1)]$. Plus is tension.

   </details>

4. <!-- card: id="05b3c4d5" --> Where does a reaction come from?

   <details><summary>Answer</summary>

   From a crossed-out row of the assembled matrix.

   </details>

## Practice — independent task
<!-- bite: 91b3d86a-b0fb-4978-be00-496dba20574e -->

A small gantry: node 1 (0, 0) and node 2 (3000, 0) are both pinned to walls, and node 3 (1500, 2000) carries a 64,000 N load down. Two steel bars ($E = 200{,}000$ MPa, $A = 625$ mm²) join node 3 to the walls. Find the apex movement, each bar force, and each wall reaction.

**Done when:** the apex moves straight down by 1 mm, each bar carries −40,000 N (compression), each wall reaction is 32,000 N up, and the across reactions, 24,000 N each, cancel — forces adding to the load.

## Before moving on
<!-- bite: 664dfe16-afc5-4f43-b095-dbff82ac6cf3 -->

You are done when you can, with the lesson closed:

- [ ] Assemble several bars into one matrix and solve for the free movements.
- [ ] Find each bar force and each reaction, and check them.
- [ ] Say which structures equilibrium alone cannot solve.

Many elements under steady loads — solved. But structures do not always stay still: loads come and go, and things vibrate. **Next:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

## Related
<!-- bite: e6e84803-6d35-4426-868d-aeabe9420e28 -->

- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: elements and mesh checks
- [[statics/08-trusses-and-structures|Trusses and Structures]]: truss equilibrium by hand

## About this lesson
<!-- bite: 6388edd6-c193-48a0-b2cc-4b12d7127dd9 -->

**Level:** Foundation. **Covers:** assembly of many bar elements, node movements, bar forces, reactions, and checking. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
