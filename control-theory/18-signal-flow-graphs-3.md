---
id: c80238fc-daf0-4124-b68e-d91401c20e93
---

# Signal Flow Graphs 3: Mason's Gain Formula, Worked

**Mason's gain formula gives the overall gain of a signal flow graph from its forward paths, its loops and its determinant.**

## Before you start
<!-- bite: 97c2a050-c834-4083-ba08-7840b738b169 -->

You should have read [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]], which covered Mason's formula: the determinant, the cofactors, and the transfer function in one step from a signal flow graph. This lesson carries straight on from it.

## What Mason's gain formula is
<!-- bite: bd01c4eb-82c9-466a-9985-49ffface3c01 -->

Signal Flow Graphs 2 built Mason's formula from loops, the determinant and cofactors. Can you apply it cleanly when the graph gets crowded?

## Worked example 2: one path, every loop touching it
<!-- bite: f50c1e38-9eb8-4bbe-a3ec-fa9237ac3042 -->

**Formula.** $T = P_1\Delta_1/\Delta$, with $\Delta_1 = 1$ when the only path touches every loop.

**Knowns:** $P_1 = 12$; loops $L_1 = -4$, $L_2 = -2$, all three touching each other and the path.

**Want:** $\Delta$, $\Delta_1$ and $T = ?$

## Worked example 2 continued: one path, every loop touching it
<!-- bite: 92a48fd9-403d-4969-9930-dfebbc7062b5 -->

**Put in the values.** No non-touching pair, so $\Delta = 1 - (-4 - 2) = \mathbf{7}$. The path touches both loops, so $\Delta_1 = \mathbf{1}$. Then $T = 12 \times 1 / 7 = \mathbf{1.71}$ (12/7). Forgetting that $\Delta_1$ is 1 only because the path touches everything is the slip this case is built to catch.

![One forward path of gain 12 from R to C touching two loops of gain minus 4 and minus 2, with Delta equals 7 and T equals 12 over 7.](images/ct-w30-13-we2-single.svg)

## Worked example 3: two paths, cofactors that matter
<!-- bite: 9b53562c-5f2d-49bf-b7a9-bff2405d5b0b -->

**Formula.** $T = (P_1\Delta_1 + P_2\Delta_2)/\Delta$.

**Knowns:** $P_1 = 6$ with loop $L_1 = -2$ touching only it; $P_2 = 4$ with loop $L_2 = -5$ touching only it; $L_1$ and $L_2$ do not touch each other.

**Want:** $\Delta$, both cofactors, and $T = ?$

## Worked example 3 continued: two paths, cofactors that matter
<!-- bite: 7b6a5c0b-9c90-4978-9e15-a8cc77a4ba86 -->

**Put in the values.** $\Delta = 1 - (-2 - 5) + (-2)(-5) = 1 + 7 + 10 = \mathbf{18}$. $\Delta_1$ keeps only the loop path 1 does not touch: $1 - L_2 = 1 - (-5) = \mathbf{6}$. Likewise $\Delta_2 = 1 - (-2) = \mathbf{3}$. So $T = (6 \times 6 + 4 \times 3)/18 = 48/18 = \mathbf{2.67}$.

![Two forward paths from R to C, the top of gain 6 with loop minus 2 and the bottom of gain 4 with loop minus 5, loops not touching, Delta equals 18 and T equals 2.67.](images/ct-w30-13-we3-twopath.svg)

## Worked example 4: three loops that touch nothing (the slip case)
<!-- bite: c8287a28-efd1-47ad-bfba-8ab202ef1580 -->

**Formula.** $\Delta = 1 - \sum L_i + \sum L_iL_j - L_1L_2L_3$ for three mutually non-touching loops.

**Knowns:** $L_1 = -1$, $L_2 = -2$, $L_3 = -3$, no two sharing a node.

**Want:** $\Delta = ?$

## Worked example 4 continued: three loops that touch nothing (the slip case)
<!-- bite: 81bbc40b-29ec-4549-bed6-8fb6fe13332e -->

**Put in the values.** Singles: $-(-1 - 2 - 3) = +6$. Pairs: $(-1)(-2) + (-1)(-3) + (-2)(-3) = 2 + 3 + 6 = +11$. Triple: $-((-1)(-2)(-3)) = -(-6) = +6$. Total $\Delta = 1 + 6 + 11 + 6 = \mathbf{24}$. Stopping after the singles gives 7 — a factor of more than three wrong, which is why step 3 of the procedure says check every pair node by node.

![Bar chart of the four pieces of Delta for three separate loops of gains minus 1, minus 2 and minus 3, namely 1, plus 6, plus 11 and plus 6 adding to 24.](images/ct-w30-13-we4-triple.svg)

## The procedure, step by step
<!-- bite: 985f209f-6d35-4256-9404-0b5ccae119e7 -->

1. List every forward path and its gain $P_k$.
2. List every loop and its gain $L_i$.
3. Find every pair (then triple, and so on) of non-touching loops.
4. Compute $\Delta$.
5. For each path, compute $\Delta_k$ from the loops it doesn't touch.
6. Apply the formula.

Remember this one: **most mistakes are in step 3.** Check each pair of loops node by node; one shared node means they touch.

## Common pitfalls
<!-- bite: a110fccb-0fb4-4b1e-a9f6-6ad1b7c61abc -->

1. **Adding all loop products to Δ.** Only products of non-touching loops appear.
2. **Getting the signs wrong.** Subtract single loops, add pairs, subtract triples.
3. **Setting every Δk to 1.** It's 1 only if the path touches every loop.
4. **Forgetting minus signs inside loop gains.** A negative-feedback loop already has a negative gain.

5. **Stopping Delta at the singles.** Worked example 4: three separate loops give 24, not 7; pair and triple products are real terms.
6. **Recomputing Delta for each cofactor from scratch.** A cofactor is Delta with touching loops removed — if none are removed it is 1, and if two remain its pair product still counts.

## Limits: the formula trusts your loop list
<!-- bite: 6296e9b0-735c-4182-971c-a4eaceb0f8bf -->

- **Mason's formula is exact for the graph drawn, not for the system.** A missed loop or a wrongly signed branch flows straight into $\Delta$.

- **Every loop must be a simple loop.** A chain that revisits a node is not a loop and earns no term, however tempting its gain looks.

- **Non-touching means no shared node, full stop.** Loops on nearby branches that share an endpoint touch, and their product stays out of $\Delta$.

## Check your understanding: worked problems
<!-- bite: fa7ed695-c7e5-4d3a-a578-d8f450e5510c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="32c3e1b7" answer="7" -->
   A graph has two loops of gain $-5$ and $-1$ which touch. What is $\Delta$?

   <details><summary>Answer</summary>

   $\Delta = 1 - (-5 - 1) = \mathbf{7}$. Touching loops contribute no pair product.

   </details>

2. <!-- q: exact id="708ef8a2" answer="12" -->
   The same two loops, $-5$ and $-1$, do not touch. What is $\Delta$ now?

   <details><summary>Answer</summary>

   $\Delta = 1 - (-5 - 1) + (-5)(-1) = 7 + 5 = \mathbf{12}$.

   </details>

3. <!-- q: exact id="8489b4ac" answer="2.857143" sigfigs="3" -->
   One forward path has gain $P_1 = 20$ and touches both its loops, of gains $-5$ and $-1$, which touch each other. What is the transfer function $T$?

   <details><summary>Answer</summary>

   No non-touching pair: $\Delta = 1 - (-5 - 1) = 7$, and $\Delta_1 = 1$. So $T = 20/7 = \mathbf{2.857}$.

   </details>

4. <!-- q: exact id="da392fc9" answer="4" -->
   Two forward paths: $P_1 = 10$ touched only by $L_1 = -4$, and $P_2 = 6$ touched only by $L_2 = -2$. The loops do not touch each other. What is $T$?

   <details><summary>Answer</summary>

   $\Delta = 1 + 4 + 2 + 8 = 15$. $\Delta_1 = 1 - (-2) = 3$ and $\Delta_2 = 1 - (-4) = 5$. $T = (10 \times 3 + 6 \times 5)/15 = 60/15 = \mathbf{4}$.

   </details>

5. <!-- q: sketch id="58ad8d56" -->
   On paper, draw a signal flow graph with two forward paths from $R$ to $C$: the top path of gain 8 touched only by a loop $L_1 = -2$, the bottom path of gain 5 touched only by a loop $L_2 = -4$, the loops not touching each other. Then compute $\Delta$ and $T$.

   <details><summary>Answer</summary>

   ![Answer graph with two forward paths, the top of gain 8 with loop minus 2 and the bottom of gain 5 with loop minus 4, Delta equals 15 and T equals 3.67.](images/ct-w30-13-sketch.svg)

   What to check:
   - $\Delta = 1 - (-2 - 4) + (-2)(-4) = 1 + 6 + 8 = 15$, because the loops do not touch.
   - Cofactors: $\Delta_1 = 1 - L_2 = 5$ and $\Delta_2 = 1 - L_1 = 3$.
   - $T = (8 \times 5 + 5 \times 3)/15 = 55/15 = 3.67$.

   </details>

## Before moving on
<!-- bite: 32059f10-f937-44f8-811a-97844fb9835b -->

You can find any transfer function from a signal flow graph with Mason's formula. **Next:** [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]], which asks what the transfer functions you can now read off actually do over time.

## Related
<!-- bite: 42e0fba6-e535-4451-8932-ce7cccc3639c -->
- Previous: [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]] — Mason's formula: the determinant, the cofactors, and the transfer function in one step from a signal flow graph.

[[control-theory/16-signal-flow-graphs-1|Lesson 16]] listed every path and loop of a graph, but gave no number for the system as a whole. How do those lists combine into one transfer function?

## About this lesson
<!-- bite: f44f36a1-8d46-4cb7-a0eb-42381ec90d46 -->

**Level:** Intermediate. **Covers:** Three graphs worked by Mason's formula, including the slip with loops that touch nothing, and the procedure step by step.

**Where it sits:** lesson 18 of 122, part 3 of 3 on signal flow graphs.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 4 (section 5, examples 3 to 8). Both examples are checked numerically against a direct solution in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-13-` images from `scripts/diagrams/control_wave30.py`, which asserts every $\Delta$, cofactor and $T$ before drawing.
