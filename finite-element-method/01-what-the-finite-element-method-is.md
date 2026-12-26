---
id: bb12e8fb-d0f2-410b-beab-8085b96310fe
---

# What the Finite Element Method Is

**Any part, however strange its shape, can be cut into small simple pieces that behave like springs.**

## Before you start
<!-- bite: cd7ac8db-5c22-4c15-99bc-9a828edc291d -->

You need two things:

- You can multiply a matrix by a column of numbers: [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].
- You can solve two equations with two unknowns.

**After this lesson you will be able to:**

1. Say what elements, nodes and a stiffness matrix are.
2. Write the stiffness matrix of one spring, and join several into one big matrix.
3. Solve a row of springs by hand, and check your answer.

## What the finite element method is
<!-- bite: f01e287c-9366-4b98-a21e-9c48dcc0a58f -->

How far will a crane hook move when a lorry hangs from it? For a straight rod there is a formula. For a curved hook there is none. So what do engineers do? They cut the hook, on the computer, into many small blocks. One small block is easy. Then they join all the easy answers together.

> **The finite element method (FEM) is a numerical method that divides a body into small elements joined at nodes, writes simple equations for each element, and assembles them into one system of equations that is solved for the unknowns at the nodes.**

Yh, I know, plenty words. Take them one by one:

1. **Numerical method**: it gives numbers, not a formula.
2. **Elements**: the small pieces.
3. **Nodes**: the points where the pieces join.
4. **Assembles**: puts all the small equations together.
5. **Unknowns at the nodes**: usually how far each node moves.

In this lesson every piece is a spring, because a spring has the easiest rule of all.

## Think of it like this
<!-- bite: 37b09fa1-e028-4776-b97b-6b8b2957a37a -->

Ten friends stand in a line holding hands, and the first one is holding a pole. You pull the last one. Everybody shifts a bit. To know how far each person moves, you don't need to study the whole crowd. You only need one rule about two people holding hands, used nine times, plus the fact that the first person can't move.

The people are nodes, and each pair of hands is an element.

Where it stops matching: friends can choose to pull harder. A node can't choose. It moves until the forces on it balance.

## Terms used in the finite element method
<!-- bite: e788903e-7f81-4702-b5a9-dbe59c7ba789 -->

1. **Element**: This is one small piece of the body.
2. **Node**: This is a point where elements join. We find the answers here.
3. **Mesh**: This is all the elements and nodes together.
4. **Displacement**: This is how far a node moves from where it started. We write it $u$, in millimetres.
5. **Stiffness**: This is the force needed to stretch something by one unit of length. We write it $k$, in N/mm. A spring of 300 N/mm needs 300 N for each millimetre.
6. **Support**: This is also known as a **boundary condition**. This is a node whose movement we already know. A node fixed to a wall has $u = 0$.
7. **Reaction**: This is the force a support pushes back with.

![A row of two springs. Node 1 is fixed to a wall, element 1 joins nodes 1 and 2, element 2 joins nodes 2 and 3, and a force F pulls node 3 to the right.](images/fem-terms.svg)

## The rule for one spring
<!-- bite: 0764de8d-56cc-4647-8e23-29c642b0597a -->

Pull a spring and it stretches. Pull twice as hard and it stretches twice as much. This is **Hooke's law**: the force is the stiffness times the stretch.

$$F = k \times \text{stretch}$$

But in a row of springs, both ends can move. If the left end moves 2 mm and the right end moves 5 mm, the spring is only 3 mm longer. So the stretch is the right movement minus the left movement:

$$\text{stretch} = u_2 - u_1$$

![A spring before and after. The left end moves 2 mm, the right end moves 5 mm, so the spring is 3 mm longer.](images/fem-stretch.svg)

## The forces at the two ends
<!-- bite: 0fcd53c1-cdc1-41dd-92cc-e4b5a3fa303b -->

To hold a spring stretched, you must pull both ends: the right end to the right, the left end to the left. We count right as plus.

- Force on the right end: $f_2 = k(u_2 - u_1)$
- Force on the left end: $f_1 = -k(u_2 - u_1)$

Open the brackets, and put $u_1$ first in each line:

$$f_1 = k\,u_1 - k\,u_2$$

$$f_2 = -k\,u_1 + k\,u_2$$

Each line needs both movements. Next, we pack the two lines into one matrix.

![A spring with nodes 1 and 2. Force f1 and movement u1 are at the left end, f2 and u2 at the right end, all counted to the right.](images/fem-spring-element.svg)

## The stiffness matrix of one spring
<!-- bite: 80554ed8-e1ad-4351-b0ff-9d320b1a5dbd -->

A matrix is a tidy way to write several lines at once. Row 1 is the line for $f_1$, and row 2 is the line for $f_2$:

$$\begin{bmatrix} f_1 \\ f_2 \end{bmatrix} = \begin{bmatrix} k & -k \\ -k & k \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \end{bmatrix}$$

> **The stiffness matrix of an element is the matrix that multiplies its node displacements to give its node forces.**

Every spring has this same square: plus on the diagonal, minus off it.

## Joining the springs: assembly
<!-- bite: 3dfe86ba-a6ca-46c8-a028-a92eb86654b3 -->

Two springs in a row share node 2. Spring 1 pulls on node 2, and so does spring 2. So at node 2 we **add** what they do. That is all assembly means.

Say $k_1 = 300$ N/mm (nodes 1 and 2) and $k_2 = 200$ N/mm (nodes 2 and 3). Three nodes give a 3 × 3 matrix. Put each small square on the rows and columns of its own nodes. Where they overlap, add.

![Assembly of two springs. The 300 square sits on rows and columns 1 and 2, the 200 square on rows and columns 2 and 3. They overlap at row 2, column 2, where 300 plus 200 gives 500.](images/fem-assembly.svg)

$$K = \begin{bmatrix} 300 & -300 & 0 \\ -300 & 500 & -200 \\ 0 & -200 & 200 \end{bmatrix}$$

The two zeros say that no spring joins node 1 to node 3. And every row adds up to 0. Use that to catch mistakes.

## The method on one page
<!-- bite: 90834e38-9b6f-46ec-8496-76092b832494 -->

Every finite element analysis, from two springs to a whole aeroplane, takes these steps:

1. **Divide** the body into elements, and number the nodes.
2. **Write the stiffness matrix** of each element.
3. **Assemble** them into one big matrix $K$, adding where nodes are shared.
4. **Write $K u = F$**, with the loads in $F$.
5. **Put in the supports**: cross out the row and column of every node that can't move.
6. **Solve** for the displacements $u$.
7. **Go back** for the rest: the force in each spring is $k(u_\text{right} - u_\text{left})$, and each crossed-out row gives a reaction.
8. **Check**: the loads and the reactions add up to 0.

Traps:

- Cross out a row only when that node's movement is 0.
- With no support at all, there is no single answer. The whole row of springs just flies away.

## Seeing the eight steps
<!-- bite: b57f88fe-d47d-450f-bf99-8a52c731f73e -->

Blue steps build and solve the equations, and green steps use the answers:

![The eight steps of a finite element analysis as a flowchart: divide, element matrices, assemble, write K u = F, supports, solve, go back for forces, check.](images/fem-steps.svg)

## Worked example 1: two springs in a row
<!-- bite: a6598bd6-1491-4ad5-95b1-c719fe1e082b -->

Two springs hang in a row from a wall: $k_1 = 300$ N/mm and $k_2 = 200$ N/mm. A force of 600 N pulls the free end to the right. Find how far each node moves, and the reaction at the wall.

![Two springs in a row from a wall, 300 and 200 N/mm, pulled with 600 N. Node 2 moves 2 mm and node 3 moves 5 mm. The wall pulls back with 600 N.](images/fem-ex1.svg)

**What we know:** $k_1 = 300$ N/mm, $k_2 = 200$ N/mm, $F_2 = 0$ N, $F_3 = 600$ N, $u_1 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$, $R_1 = ?$

**Steps 1 to 4.** We have just assembled this matrix:

$$\begin{bmatrix} 300 & -300 & 0 \\ -300 & 500 & -200 \\ 0 & -200 & 200 \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} R_1 \\ 0 \\ 600 \end{bmatrix}$$

**Step 5.** Node 1 can't move, so cross out row 1 and column 1:

$$\begin{bmatrix} 500 & -200 \\ -200 & 200 \end{bmatrix} \begin{bmatrix} u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} 0 \\ 600 \end{bmatrix}$$

**Step 6.** Write the two rows as equations:

- Row A: $500u_2 - 200u_3 = 0$
- Row B: $-200u_2 + 200u_3 = 600$

Add them:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(500u_2 - 200u_3) + (-200u_2 + 200u_3) &= 0 + 600 &&\text{cancel $-200u_3$ and $+200u_3$} \\
500u_2 - 200u_2 &= 0 + 600 &&\text{subtract on the left} \\
300u_2 &= 0 + 600 &&\text{add on the right} \\
300u_2 &= 600 &&\text{divide both sides by $300$} \\
u_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

Put $u_2$ into row B:

$$\begin{aligned}
-200u_2 + 200u_3 &= 600 &&\text{put $u_2 = 2$ in} \\
-200(2) + 200u_3 &= 600 &&\text{multiply} \\
-400 + 200u_3 &= 600 &&\text{add 400 to both sides} \\
200u_3 &= 1000 &&\text{divide both sides by $200$} \\
u_3 &= \mathbf{5 \text{ mm}}
\end{aligned}$$

**Step 7.** The row we crossed out gives the reaction:

$$\begin{aligned}
R_1 &= 300u_1 - 300u_2 &&\text{put the values in} \\
R_1 &= 300(0) - 300(2) &&\text{multiply the first pair} \\
R_1 &= 0 - 300(2) &&\text{multiply} \\
R_1 &= 0 - 600 &&\text{subtract} \\
R_1 &= \mathbf{-600 \text{ N}}
\end{aligned}$$

The minus means the wall pulls to the left.

**Step 8.** The load is 600 N and the reaction is −600 N. They add up to 0 ✓

## Your turn: two softer springs
<!-- bite: 869c3acb-c18c-4145-a29c-dbc386e63b01 -->

Two springs hang in a row from a wall: $k_1 = 100$ N/mm and $k_2 = 50$ N/mm. A 200 N force pulls the free end. Find $u_2$ and $u_3$.

![Two springs in a row from a wall, 100 and 50 N/mm, pulled at the free end with 200 N. The movements of nodes 2 and 3 are unknown.](images/fem-turn1.svg)

<details><summary>Check</summary>

**What we know:** $k_1 = 100$ N/mm, $k_2 = 50$ N/mm, $F_3 = 200$ N, $u_1 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$

At node 2 the stiffnesses add: $100 + 50 = 150$. After crossing out node 1:

- Row A: $150u_2 - 50u_3 = 0$
- Row B: $-50u_2 + 50u_3 = 200$

Add the rows:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(150u_2 - 50u_3) + (-50u_2 + 50u_3) &= 0 + 200 &&\text{cancel $-50u_3$ and $+50u_3$} \\
150u_2 - 50u_2 &= 0 + 200 &&\text{subtract on the left} \\
100u_2 &= 0 + 200 &&\text{add on the right} \\
100u_2 &= 200 &&\text{divide both sides by $100$} \\
u_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

Then row B:

$$\begin{aligned}
-50u_2 + 50u_3 &= 200 &&\text{put $u_2 = 2$ in} \\
-50(2) + 50u_3 &= 200 &&\text{multiply} \\
-100 + 50u_3 &= 200 &&\text{add 100 to both sides} \\
50u_3 &= 300 &&\text{divide both sides by $50$} \\
u_3 &= \mathbf{6 \text{ mm}}
\end{aligned}$$

</details>

## Worked example 2: a load between two walls
<!-- bite: 08103785-d088-4bc4-b2f8-9a3e6b8759c3 -->

Now fix both ends. Spring 1 ($k_1 = 100$ N/mm) joins the left wall to node 2. Spring 2 ($k_2 = 150$ N/mm) joins node 2 to the right wall. A force of 500 N pushes node 2 to the right. How much does each wall carry?

Balancing forces alone can't tell you, because there are two reactions and one equation. The displacement tells you.

![Node 2 between two walls, held by springs of 100 and 150 N/mm, pushed right with 500 N. It moves 2 mm. The left wall pulls back with 200 N and the right wall with 300 N.](images/fem-ex2.svg)

**What we know:** $k_1 = 100$ N/mm, $k_2 = 150$ N/mm, $F_2 = 500$ N, $u_1 = 0$ mm, $u_3 = 0$ mm. **What we want:** $u_2 = ?$, $R_1 = ?$, $R_3 = ?$

$$\begin{bmatrix} 100 & -100 & 0 \\ -100 & 250 & -150 \\ 0 & -150 & 150 \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} R_1 \\ 500 \\ R_3 \end{bmatrix}$$

Nodes 1 and 3 can't move, so cross out rows and columns 1 and 3. One equation is left:

$$\begin{aligned}
250u_2 &= 500 &&\text{divide both sides by $250$} \\
u_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

Row 1 gives the left reaction. The $u_1$ and $u_3$ terms are 0, so only the $u_2$ term is left:

$$\begin{aligned}
R_1 &= -100u_2 &&\text{put the value in} \\
R_1 &= -100(2) &&\text{multiply} \\
R_1 &= \mathbf{-200 \text{ N}}
\end{aligned}$$

Row 3 gives the right reaction:

$$\begin{aligned}
R_3 &= -150u_2 &&\text{put the value in} \\
R_3 &= -150(2) &&\text{multiply} \\
R_3 &= \mathbf{-300 \text{ N}}
\end{aligned}$$

**Check:** $500 - 200 - 300 = 0$ ✓. The stiffer spring carries more. Stiff things attract load.

## Worked example 3: three springs, two loads
<!-- bite: 56c48a2b-11da-478f-9509-60cc43822abd -->

Three springs sit between two walls: $k_1 = 200$, $k_2 = 100$ and $k_3 = 100$ N/mm. A force of 100 N pushes node 2 to the right, and 300 N pushes node 3 to the right. Find $u_2$ and $u_3$, and the force in the middle spring.

![Three springs of 200, 100 and 100 N/mm between two walls. Loads of 100 N at node 2 and 300 N at node 3 move them 1 mm and 2 mm.](images/fem-ex3.svg)

**What we know:** $k_1 = 200$, $k_2 = 100$, $k_3 = 100$ N/mm, $F_2 = 100$ N, $F_3 = 300$ N, $u_1 = u_4 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$, $N_2 = ?$

Node 2 belongs to springs 1 and 2: $200 + 100 = 300$. Node 3 belongs to springs 2 and 3: $100 + 100 = 200$. With nodes 1 and 4 crossed out:

$$\begin{bmatrix} 300 & -100 \\ -100 & 200 \end{bmatrix} \begin{bmatrix} u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} 100 \\ 300 \end{bmatrix}$$

- Row A: $300u_2 - 100u_3 = 100$
- Row B: $-100u_2 + 200u_3 = 300$

Adding them cancels nothing yet. So multiply every term of row A by 2:

- Row A × 2: $600u_2 - 200u_3 = 200$

Now add row B, and $u_3$ goes:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(600u_2 - 200u_3) + (-100u_2 + 200u_3) &= 200 + 300 &&\text{cancel $-200u_3$ and $+200u_3$} \\
600u_2 - 100u_2 &= 200 + 300 &&\text{subtract on the left} \\
500u_2 &= 200 + 300 &&\text{add on the right} \\
500u_2 &= 500 &&\text{divide both sides by $500$} \\
u_2 &= \mathbf{1 \text{ mm}}
\end{aligned}$$

Put $u_2$ into row B:

$$\begin{aligned}
-100u_2 + 200u_3 &= 300 &&\text{put $u_2 = 1$ in} \\
-100(1) + 200u_3 &= 300 &&\text{multiply} \\
-100 + 200u_3 &= 300 &&\text{add 100 to both sides} \\
200u_3 &= 400 &&\text{divide both sides by $200$} \\
u_3 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

The force in the middle spring:

$$\begin{aligned}
N_2 &= k_2(u_3 - u_2) &&\text{put the values in} \\
N_2 &= 100(2 - 1) &&\text{subtract in the bracket} \\
N_2 &= 100(1) &&\text{multiply} \\
N_2 &= \mathbf{100 \text{ N}}
\end{aligned}$$

It is positive, so the spring is being pulled. A negative answer would mean it is being squashed.

**Check node 2:** spring 1 pulls it left with $200 \times 1 = 200$ N. Spring 2 pulls it right with 100 N, and the load pushes it right with 100 N. $100 + 100 - 200 = 0$ ✓

## More pieces, better answers
<!-- bite: 756a6b5e-ed3a-4962-8ddd-81b14f5610d6 -->

A row of springs gives the exact answer, because each piece really is a spring. A real part, like the hook, is not. Inside each element the computer guesses a simple pattern, such as "the movement changes in a straight line". Small elements make that guess better.

![A curved line followed by straight pieces. Two pieces miss it by a lot, and eight pieces almost lie on it.](images/fem-mesh.svg)

So engineers run it, make the elements smaller, and run it again. If the answer hardly changes, the mesh is fine enough. This is called a **mesh convergence** check.

## Common pitfalls and traps
<!-- bite: f0beb376-a091-4da7-831d-f308f4770642 -->

1. **Not adding at a shared node.** If two springs meet at a node, its diagonal number is $k_1 + k_2$. Writing only one of them is the commonest mistake.
2. **Forgetting to fix anything.** Without a support, the matrix can't be solved. Its determinant is 0.
3. **Using $u$ as the stretch.** The stretch is the difference between the two ends, not how far one end moved.
4. **Mixing units.** If $k$ is in N/mm, then $u$ comes out in mm. Putting a load in kN makes the answer 1000 times too small.
5. **Trusting a pretty picture.** The program always gives an answer, even to a wrong question. Check that loads and reactions add up to 0.

## Check your understanding
<!-- bite: 9f6d5407-4337-43a0-9e3d-abef47604e22 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5c81e0a4" -->
   What is a node in the finite element method?

   - [ ] One small piece of the body
   - [x] A point where elements join, and where we find the answers
   - [ ] The force pushed back by a wall
   - [ ] The whole matrix

   <details><summary>Answer</summary>

   A node is a joining point. The small pieces are the elements.

   </details>

2. <!-- q: gap id="e2f7a913" answers="element|elements;add|sum;support|supports|boundary condition|boundary conditions" -->
   First write the stiffness matrix of each ___. Then, where two of them share a node, ___ their numbers. Next, put in the ___, the nodes whose movement we already know.

   <details><summary>Answer</summary>

   Element, add, support (also called a boundary condition). These are three of the steps of every analysis.

   </details>

3. <!-- q: open id="90b4d6fe" -->
   A student assembles a row of springs, fixes nothing, and asks the computer to solve it. The computer says the matrix is singular (its determinant is 0). Why?

   <details><summary>Answer</summary>

   Nothing holds the springs. The whole row can slide to the left or right by any amount without stretching, so there is no single answer for the displacements. One node must be fixed.

   </details>

4. <!-- q: mcq id="37ad5c20" -->
   Two springs side by side in a row hold a load between two walls. One is much stiffer than the other. Which one carries more of the load?

   - [x] The stiffer one
   - [ ] The softer one
   - [ ] They always share it equally

   <details><summary>Answer</summary>

   The stiffer one. Both ends at the middle node move by the same amount, and force = stiffness × movement.

   </details>

## Check your understanding: worked problems
<!-- bite: 99dc628e-917d-47f4-8bba-10cc9d4451fd -->

1. <!-- q: exact id="b60f2e7d" answer="650" -->
   Spring 1 (250 N/mm) joins nodes 1 and 2. Spring 2 (400 N/mm) joins nodes 2 and 3. What number goes in row 2, column 2 of the assembled matrix, in N/mm?

   <details><summary>Answer</summary>

   **What we know:** $k_1 = 250$ N/mm, $k_2 = 400$ N/mm. **What we want:** $K_{22} = ?$

   $$\begin{aligned}
   K_{22} &= k_1 + k_2 &&\text{put the values in} \\
   K_{22} &= 250 + 400 &&\text{add} \\
   K_{22} &= \mathbf{650 \text{ N/mm}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="1fd89c36" answer="6" -->
   A wall holds spring 1 (500 N/mm), then spring 2 (250 N/mm) in a row. A 1000 N force pulls the free end. How far does the free end (node 3) move, in mm?

   <details><summary>Answer</summary>

   **What we know:** $k_1 = 500$ N/mm, $k_2 = 250$ N/mm, $F_3 = 1000$ N, $u_1 = 0$ mm. **What we want:** $u_3 = ?$

   Row A: $750u_2 - 250u_3 = 0$. Row B: $-250u_2 + 250u_3 = 1000$. Add them:

   $$\begin{aligned}
   \text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
   (750u_2 - 250u_3) + (-250u_2 + 250u_3) &= 0 + 1000 &&\text{cancel $-250u_3$ and $+250u_3$} \\
   750u_2 - 250u_2 &= 0 + 1000 &&\text{subtract on the left} \\
   500u_2 &= 0 + 1000 &&\text{add on the right} \\
   500u_2 &= 1000 &&\text{divide both sides by $500$} \\
   u_2 &= 2 \text{ mm}
   \end{aligned}$$

   Row B:

   $$\begin{aligned}
   -250u_2 + 250u_3 &= 1000 &&\text{put $u_2 = 2$ in} \\
   -250(2) + 250u_3 &= 1000 &&\text{multiply} \\
   -500 + 250u_3 &= 1000 &&\text{add 500 to both sides} \\
   250u_3 &= 1500 &&\text{divide both sides by $250$} \\
   u_3 &= \mathbf{6 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c4e13b58" answer="2" -->
   A node sits between two walls. A spring of 120 N/mm joins it to the left wall and one of 180 N/mm joins it to the right wall. A 600 N force pushes the node to the right. How far does it move, in mm?

   <details><summary>Answer</summary>

   **What we know:** $k_1 = 120$ N/mm, $k_2 = 180$ N/mm, $F = 600$ N. **What we want:** $u = ?$

   $$\begin{aligned}
   (k_1 + k_2)u &= F &&\text{put the values in} \\
   (120 + 180)u &= 600 &&\text{add in the bracket} \\
   300u &= 600 &&\text{divide both sides by $300$} \\
   u &= \mathbf{2 \text{ mm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="8a7206df" answer="700" -->
   A spring of 350 N/mm joins two nodes. The left node moves 1.2 mm to the right and the right node moves 3.2 mm to the right. What is the force in the spring, in N?

   <details><summary>Answer</summary>

   **What we know:** $k = 350$ N/mm, $u_1 = 1.2$ mm, $u_2 = 3.2$ mm. **What we want:** $N = ?$

   $$\begin{aligned}
   N &= k(u_2 - u_1) &&\text{put the values in} \\
   N &= 350(3.2 - 1.2) &&\text{subtract in the bracket} \\
   N &= 350(2) &&\text{multiply} \\
   N &= \mathbf{700 \text{ N}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 4e783ba5-f04d-4937-b6bf-0b18df7f0fb4 -->

1. <!-- card: id="f3a0917b" --> What is the stiffness matrix of one spring?

   <details><summary>Answer</summary>

   $\begin{bmatrix} k & -k \\ -k & k \end{bmatrix}$: plus on the diagonal, minus off it.

   </details>

2. <!-- card: id="26de85c1" --> What do you do where two elements share a node?

   <details><summary>Answer</summary>

   Add their stiffness numbers. This is assembly.

   </details>

3. <!-- card: id="d97b40e2" --> How do you put in a fixed node?

   <details><summary>Answer</summary>

   Cross out its row and its column. The crossed-out row gives the reaction later.

   </details>

4. <!-- card: id="4be6f108" --> What is a mesh convergence check?

   <details><summary>Answer</summary>

   Make the elements smaller and solve again. If the answer hardly changes, the mesh is fine enough.

   </details>

## Practice — independent task
<!-- bite: 1fd023ee-450a-4ea8-b5c3-919f930c4a73 -->

Take four springs in a row between two walls, with stiffnesses you choose. Put a load on the middle node only. Assemble the 5 × 5 matrix, cross out the walls, and solve the three equations that are left.

**Done when:** every row of your matrix adds up to 0, and your two reactions add up to the load.

## Before moving on
<!-- bite: dac77449-9d75-4c34-9d91-ca76cbb48000 -->

You are done when you can, with the lesson closed:

- [ ] Write the stiffness matrix of one spring.
- [ ] Assemble two springs, and say why the middle number is a sum.
- [ ] Find the displacements and the reaction, and check them.

Our springs all lie in one line. But the bars of a roof or a bridge lean in different directions. What does the matrix of a sloping bar look like? **Next:** [[finite-element-method/02-truss-elements|Truss Elements]].

## Related
<!-- bite: c4539e66-5728-4e47-b75d-7a2c978da427 -->

- [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]: the same method for solid bodies, with the choice of elements

## About this lesson
<!-- bite: bc61dcf3-2b77-40a3-840c-e3a0a0706659 -->

**Level:** Foundation. **Covers:** elements, nodes, supports, the spring stiffness matrix, assembly, and the steps of every analysis. Planned from the SSG 533 (Computational Methods I) outline. Every answer is checked, and every picture drawn, by `scripts/diagrams/finite_element.py`.
