---
id: 7bbcd8c8-dc27-4e45-b98c-6378b0cd71c0
---

# Signal Flow Graphs 1: Nodes, Branches and Loops

[[control-theory/15-block-diagrams-3|Lesson 15]] reduced block diagrams by moving points around. What if one drawing could list every route and every loop at once, with no moving at all?

## Before you start
<!-- bite: 5505348d-0783-4021-8334-2d0b9b22b62e -->

You should have read [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]], and be able to reduce a block diagram.

After this lesson you will be able to:

1. define nodes, branches, forward paths, loops and non-touching loops;
2. draw a signal flow graph from a set of linear equations;
3. convert a block diagram into a signal flow graph;
4. list every forward path and loop of a graph, and say which loops touch.

## What a signal flow graph is
<!-- bite: 3e31b542-d3fc-48a8-a7ca-235ac7676e47 -->

Block diagram reduction works, but on a complicated system it means redrawing the diagram again and again, moving points around. In 1953 Samuel Mason gave an alternative: draw the system as a **signal flow graph**, and read the transfer function off it with **one formula**, no moving required. This lesson is the drawing; the next is the formula.

A signal flow graph is a picture of a set of linear equations. The equation $y = ax$ is drawn as two dots, $x$ and $y$, with an arrow from $x$ to $y$ labelled $a$.

## Think of it like this
<!-- bite: 119d1fa1-ddcc-447a-84fd-ffe983dd5b8c -->

A map of one-way streets between towns, where each street multiplies whatever travels along it by its number. The value arriving at a town is the sum of everything arriving on its streets. A forward path is a road trip from the start town to the finish without visiting any town twice; a loop is a round trip back home.

**Where the analogy stops working.** A real car arriving at a town is in one place. A signal arriving at a node is copied out along *every* outgoing street at once.

## Terms used in signal flow graphs
<!-- bite: 171ecc2a-f9b0-4ff4-8fdc-f5b751b95425 -->

1. **Node**: This is also known as a **vertex** in some graph texts. It is a dot standing for one signal, such as $R$, $x_1$ or $C$. A tutoring example: the signal after a summing point is its own node.
2. **Branch**: This is an arrow joining two nodes, labelled with its gain. Signals travel only in the arrow direction, multiplied by that gain.
3. **Input node**: This is also known as a **source node**. It is a node with only outgoing branches, such as $R$ in this lesson.
4. **Output node**: This is also known as a **sink node**. It is a node with only incoming branches, such as $C$.

## More terms used in signal flow graphs
<!-- bite: 3c9f9a27-9f09-4eac-8e92-2d83f483d902 -->

5. **Mixed node**: This is a node with both incoming and outgoing branches, like most signals in the middle of a system.
6. **Forward path**: This is a chain of branches from the input node to the output node that touches no node twice. Its gain is the product of its branch gains.
7. **Loop**: This is a closed chain of branches that starts and ends at the same node, touching no other node twice. Its gain is also the product of its branch gains.
8. **Non-touching loops**: These are loops with no node in common. One shared node is enough for loops to touch.

The rule a node obeys, in words: its value is the sum of each incoming branch gain times the node that branch comes from.
## From equations to a graph
<!-- bite: ca0ddb3a-9526-47e2-adc9-3211b23d4f0f -->

Every node's equation becomes its incoming branches. The textbook's example 1:

$$x_1 = R + 7x_1 + 2x_2 + 5x_3, \quad x_2 = -6x_1 + 4x_2 + 8x_3, \quad x_3 = 3x_1 - 9x_2 + 6x_3, \quad C = 2x_1 + x_2 + 3x_3$$

1. Draw a node for $R$, $x_1$, $x_2$, $x_3$ and $C$.
2. For $x_1$: a branch from $R$ with gain 1, from $x_2$ with gain 2, from $x_3$ with gain 5, and a **self-loop** on $x_1$ with gain 7 (it depends on itself).
3. Do the same for $x_2$, $x_3$ and $C$.

## Seeing the equations as a graph
<!-- bite: fadd6113-7494-4366-b289-2af78556cbfe -->

Here is the whole graph, with every term of every equation drawn as a branch.

![The signal flow graph of the textbook's example 1: nodes R, x1, x2, x3 and C. Every term of each equation becomes a branch into that equation's node, including self-loops with gains 7, 4 and 6 on x1, x2 and x3, and branches into C with gains 2, 1 and 3.](images/ct-sfg-equations.svg)

The reverse works too: given a graph, write each node's equation by summing its incoming branches.

## Worked example 1: equations become a graph
<!-- bite: 4f00a405-4e0e-4db3-830d-7ced4bb79b23 -->

**Rule.** One node per variable. Every term on the right of a node equation becomes one incoming branch, with that term as its gain; a term in the variable itself becomes a self-loop.

**Knowns:** $x_1 = R + 2x_2$, $x_2 = 3x_1 - x_2$, $C = x_1 + 4x_2$.

**Want:** the graph, branch by branch, and how many branches in all $= ?$

## Worked example 1 continued: equations become a graph
<!-- bite: 999a27ab-2989-4679-a021-4571b5fd71c4 -->

**Put in the values.** Into $x_1$: from $R$ gain 1, from $x_2$ gain 2 — 2 branches. Into $x_2$: from $x_1$ gain 3, and a self-loop on $x_2$ of gain $-1$ because $x_2$ appears in its own equation — 2 branches. Into $C$: from $x_1$ gain 1, from $x_2$ gain 4 — 2 branches. **Total 6 branches.** The self-loop is the slip case: it is easy to drop, and dropping it changes every loop in the next lesson.

![A signal flow graph with nodes R, x1, x2 and C in a row, branches labelled 1, 2, 3, minus 1 as a self-loop on x2, 1 and 4, six branches in all.](images/ct-w30-12-we1-eq.svg)

## From a block diagram to a graph
<!-- bite: f2a5606f-43d3-4ea8-9815-95e32018f339 -->

1. Give every signal a node: the input, the output, every summing point's output and every block's output.
2. Each block becomes a branch with the block's transfer function.
3. Each summing point becomes a node whose incoming branches carry the signs: a subtracted signal gets a branch with a minus in its gain.
4. A take-off point needs nothing special: a node can send branches to as many places as you like.

## Converting the overlapping-loop diagram
<!-- bite: 63072557-9c9e-4e8b-9e1b-2b33c6e6579a -->

Take Block Diagrams 2's overlapping loops: forward $G_1$, $G_2$, $G_3$; feedback $H_1$ from after $G_2$ to the input summing point; feedback $H_2$ from the output to the summing point between $G_1$ and $G_2$.

![The overlapping-loop block diagram as a signal flow graph: nodes R, e1, y1, e2, y2 and C in a row joined by branches 1, G1, 1, G2 and G3; a branch minus H1 runs back from y2 to e1, and a branch minus H2 runs back from C to e2.](images/ct-sfg-overlap.svg)

## Its paths and loops
<!-- bite: b774f2ee-3e4f-4aff-b49e-5009b23e1408 -->

Before reading on, list the forward paths and the loops.

1. **Forward paths**: just one, $R \to e_1 \to y_1 \to e_2 \to y_2 \to C$, with gain $P_1 = G_1G_2G_3$.
2. **Loops**: $L_1 = -G_1G_2H_1$ (through $e_1$, $y_1$, $e_2$, $y_2$) and $L_2 = -G_2G_3H_2$ (through $e_2$, $y_2$, $C$).
3. **Touching?** They share nodes $e_2$ and $y_2$, so they touch.

## Worked example 2: a block diagram becomes a graph
<!-- bite: 82f64dfb-4037-460e-905f-4bb5181bdc67 -->

**Rule.** Give every signal a node, each block a branch, and a subtracted signal a branch whose gain carries the minus sign.

**Knowns:** forward blocks of gain 2 then 3, feedback $H = 0.5$ from the output back to the input summing point.

**Want:** the nodes, the forward-path gain, and the single loop gain $= ?$

## Worked example 2 continued: a block diagram becomes a graph
<!-- bite: 277cdf12-65a6-48bc-b5ce-b78cc72dd185 -->

**Put in the values.** Nodes: $R$, error $e$, block output $y$, output $C$. Branches: $R \to e$ gain 1, $e \to y$ gain 2, $y \to C$ gain 3, and $C \to e$ gain $-0.5$ (the minus is the subtraction). Forward path gain $P_1 = 1 \times 2 \times 3 = \mathbf{6}$. The one loop goes $e \to y \to C \to e$: $L_1 = 2 \times 3 \times (-0.5) = \mathbf{-3}$, and it touches the path, at $e$, $y$ and $C$.

![The same system as a signal flow graph with nodes R, e, y and C, forward branches 1, 2 and 3 for a path gain of 6, and a feedback branch minus 0.5 making a loop of gain minus 3.](images/ct-w30-12-we2-block.svg)

## Worked example 3: listing two paths and their loops
<!-- bite: 2987e00c-adea-43fc-acbc-36d9de077c5b -->

**Formula.** Path gain and loop gain are each the product of the branch gains along them. Two loops touch if they share even one node.

**Knowns:** the drawn graph has a top route through $a, b$ with branches 1, 3, 2 and a bottom route through $d, e$ with branches 1, 4, 1. A loop of gain $-2$ sits only on the top route ($a$ to $b$), a loop of gain $-3$ only on the bottom ($d$ to $e$).

**Want:** both path gains, both loop gains, and whether the loops touch $= ?$

## Worked example 3 continued: listing two paths and their loops
<!-- bite: 75f5c401-8fa5-4390-97ec-67b02a14619a -->

**Put in the values.** Top path $P_1 = 1 \times 3 \times 2 = \mathbf{6}$; bottom path $P_2 = 1 \times 4 \times 1 = \mathbf{4}$. Loops: $L_1 = \mathbf{-2}$ (nodes $a, b$ only) and $L_2 = \mathbf{-3}$ (nodes $d, e$ only). They share no node, so they **do not touch** — the fact Mason's formula in the next lesson will pay for with a product term.

![A graph with two forward paths from R to C, the top path of gain 6 with a loop of gain minus 2 and the bottom path of gain 4 with a loop of gain minus 3, the loops sharing no node.](images/ct-w30-12-we3-paths.svg)

## Common pitfalls
<!-- bite: 5dbb9921-5585-49f4-9903-ffcbb2b8369a -->

1. **Forgetting the minus sign** on a branch from a subtracted signal.
2. **Counting a path that visits a node twice.** That's not a forward path.
3. **Missing self-loops.** A variable that appears in its own equation has one.
4. **Calling loops non-touching when they share any node.** One shared node is enough to touch.

5. **Turning a block into a node and a signal into a branch.** It is the other way round: signals are nodes, blocks are branches.
6. **Dropping branch gains of 1 in a product.** They change nothing numerically, but writing them keeps the node list honest.

## Limits: a graph is only as linear as its equations
<!-- bite: 54d17607-2b29-43be-8823-b2d7d215d957 -->

- **Graphs here are linear.** Every branch gain is a constant (or a transfer function), so superposition is built in. A saturating valve or a square-root orifice has no single branch gain.

- **A self-loop must stay a self-loop.** Folding $x_2$ terms across the equals sign before drawing changes the graph, and with it every loop gain in [[control-theory/17-signal-flow-graphs-2|lesson 17]].

- **Listing is not solving.** Finding the paths and loops is only half the job; the transfer function comes from [[control-theory/17-signal-flow-graphs-2|lesson 17]]'s formula.

## Check your understanding
<!-- bite: 73e51c0a-038d-4532-9030-609f21120694 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b6d0e93" -->
   A node has two incoming branches and three outgoing ones. What kind of node is it?

   - [ ] Input node
   - [ ] Output node
   - [x] Mixed node
   - [ ] Loop

   <details><summary>Answer</summary>

   It has both incoming and outgoing branches, so it's a mixed node.

   </details>

2. <!-- q: mcq id="e8a3c751" -->
   The equation $x_2 = 3x_1 - 2x_2 + x_3$ is drawn into a graph. Which branch represents the $-2x_2$ term?

   - [ ] A branch from $x_1$ to $x_2$ with gain $-2$
   - [x] A self-loop on $x_2$ with gain $-2$
   - [ ] A branch from $x_2$ to $x_3$ with gain $-2$
   - [ ] No branch: it moves to the left side

   <details><summary>Answer</summary>

   $x_2$ depends on itself, so it's a self-loop on $x_2$ with gain $-2$.

   </details>

3. <!-- q: exact id="1f7c9a24" answer="1" -->
   A graph has loops $L_1$ through nodes $a, b$; $L_2$ through $c, d$; and $L_3$ through $b, c$. How many pairs of loops don't touch?

   <details><summary>Answer</summary>

   One. $L_1$ and $L_2$ share no node. $L_1$ and $L_3$ share $b$, and $L_2$ and $L_3$ share $c$, so those pairs touch.

   </details>

4. <!-- q: gap id="c3e81b06" answers="forward path;loop" -->
   A chain of branches from input to output touching no node twice is a ___; a closed chain back to its starting node is a ___.

   <details><summary>Answer</summary>

   A forward path; a loop.

   </details>

5. <!-- q: open id="7a5f2d94" -->
   When converting a block diagram to a signal flow graph, how is a summing point with one subtracted input represented?

   <details><summary>Answer</summary>

   As a node. Each incoming signal becomes a branch into that node, and the subtracted one carries a minus sign in its gain (for example $-H$).

   </details>

## Check your understanding: worked problems
<!-- bite: 19f84444-3d4e-49a8-9ba3-5b2d83d0e348 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="fcbaa241" answer="9" -->
   A graph is drawn from $a = R + 2b - 3a$, $b = 4a + 5c$, $c = -b + 2c$ and $C = a + b$. Counting every branch, including self-loops and the two into $C$, how many branches are there in all?

   <details><summary>Answer</summary>

   Into $a$: from $R$, from $b$, and a self-loop $-3$ (3). Into $b$: from $a$, from $c$ (2). Into $c$: from $b$, and a self-loop $2$ (2). Into $C$: from $a$, from $b$ (2). Total $3 + 2 + 2 + 2 = \mathbf{9}$.

   </details>

2. <!-- q: exact id="0d442528" answer="2" -->
   Loops $L_1$ pass through nodes $a, b$; $L_2$ through $b, c$; $L_3$ through $d, e$. How many pairs of loops do not touch?

   <details><summary>Answer</summary>

   Pairs: $L_1, L_2$ share $b$ (touch); $L_1, L_3$ share nothing; $L_2, L_3$ share nothing. **2** pairs do not touch.

   </details>

3. <!-- q: exact id="5619b90a" answer="-24" -->
   A forward path uses branches of gain $2$, $-3$ and $4$ in that order. What is the path gain?

   <details><summary>Answer</summary>

   $P = 2 \times (-3) \times 4 = \mathbf{-24}$. The minus sign survives the product, exactly as it must.

   </details>

4. <!-- q: sketch id="f213f606" -->
   Draw the signal flow graph for $y_1 = R + 3y_2$, $y_2 = -2y_1 + y_2$ and $C = y_1 + 2y_2$. Draw a node for every variable, include the self-loop, and label every branch.

   <details><summary>Answer</summary>

   ![Answer graph with nodes R, y1, y2 and C, branches 1 and 3 into y1, minus 2 and a self-loop 1 into y2, and 1 and 2 into C.](images/ct-w30-12-sketch.svg)

   What to check:
   - Five nodes: $R$, $y_1$, $y_2$, $C$, and no extra summing-point node is needed.
   - Into $y_1$: gain 1 from $R$ and gain 3 from $y_2$.
   - Into $y_2$: gain $-2$ from $y_1$ and a self-loop of gain 1 on $y_2$ itself.
   - Into $C$: gain 1 from $y_1$ and gain 2 from $y_2$.

   </details>

## Before moving on
<!-- bite: b22d929e-e419-46dc-9ae7-994ef32171e6 -->

You can draw a signal flow graph and list its paths and loops. **Next:** [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]], which turns this path-and-loop list into the transfer function in one step.

## Related
<!-- bite: 6af4be2d-20df-4e49-b274-85735beca729 -->
- Previous: [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]] — the block diagrams this lesson redraws as graphs.

[[control-theory/15-block-diagrams-3|Lesson 15]] reduced block diagrams by moving points around. What if one drawing could list every route and every loop at once, with no moving at all?

## About this lesson
<!-- bite: 963e6e6b-3e0f-4a2c-a5b9-5d001cf70f68 -->

**Level:** Intermediate. **Covers:** signal flow graph terms, building a graph from equations and from a block diagram, and listing paths and loops.

**Where it sits:** lesson 16 of 122, part 1 of 3 on signal flow graphs.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 4 (sections 1 to 4, examples 1 and 2). Graphs drawn by `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-12-` images from `scripts/diagrams/control_wave30.py`, which asserts their branch and gain counts.
