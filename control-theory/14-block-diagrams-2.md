---
id: 42201742-234e-48de-b770-7a4ee9d5d41c
---

# Block Diagrams 2: Reduction Rules

Any single-input, single-output block diagram reduces to one block by combining connections and moving points past blocks.

## Before you start
<!-- bite: b0b18c96-45cb-4e77-a0f7-283899328f88 -->

You should have read [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]], and know the series, parallel and feedback rules.

After this lesson you will be able to:

1. move a summing point or a take-off point past a block without changing the system;
2. follow the six-step reduction procedure;
3. reduce nested loops and overlapping loops to a single block;
4. find a system's characteristic equation when a parameter is left as a letter.

## What block diagram reduction is
<!-- bite: 6b1fff2d-5283-4c51-9eea-32bd9fed9241 -->

Real diagrams aren't one tidy loop. A motor drive has a current loop inside a speed loop inside a position loop; a feedback path may start in the middle of the forward path. The three rules of lesson Block Diagrams 1 only apply when blocks are *already* in series, parallel or a single loop. **Reduction** rearranges the diagram, without changing what it does, until those rules apply, ending in the canonical single loop and then one block.

## Think of it like this
<!-- bite: 806c8df3-499f-4147-8a95-78d47e717af2 -->

Untangling a knot of headphone cables. You don't cut anything; you slide loops along the cable until each one comes free, then pull it straight. Moving a summing or take-off point past a block is the slide; combining a loop into one block is pulling it straight.

**Where the analogy stops working.** Sliding a cable changes nothing. Sliding a point past a block changes the signal it carries, so you must add a correcting block to make up for it, and the rules say exactly what to add.

## Moving a summing point
<!-- bite: e402513b-582f-4cbf-8f36-9e23a9b58aa6 -->

A summing point adds a signal $X$ to the signal entering or leaving a block $G$.

1. **Moving it forward past $G$** (in the direction of signal flow): the added signal now skips the block, so multiply it by $G$. Before: $C = G(R + X)$. After: $C = GR + GX$.
2. **Moving it backward past $G$**: the added signal now passes through the block, so divide it by $G$ first. Before: $C = GR + X$. After: $C = G(R + X/G)$.

The rule in words: **whatever the moved signal gains or loses by the move, put a block on it to cancel the change.**

## Moving a take-off point
<!-- bite: e44d951e-5844-43e5-8bf6-609f4fd9df79 -->

A take-off point copies a signal to a side branch.

1. **Moving it forward past $G$**: the copy is now taken after the block, so it carries $G$ times too much. Divide the branch by $G$.
2. **Moving it backward past $G$**: the copy is taken before the block, so it's missing $G$. Multiply the branch by $G$.

![The four moves. Moving a summing point forward past G puts G on the added signal; moving it backward puts 1 over G. Moving a take-off point forward past G puts 1 over G on the branch; moving it backward puts G.](images/ct-bd-moves.svg)

## The reduction procedure
<!-- bite: dba0bcbc-dca8-4cc3-83b8-9a643d7f2a7c -->

The textbook's six steps:

1. Combine all **cascade** (series) blocks.
2. Combine all **parallel** blocks.
3. Eliminate all **minor (interior) feedback loops** with the feedback rule.
4. Shift summing points to the **left**.
5. Shift take-off points to the **right**.
6. Repeat until the **canonical form** is reached, then apply the feedback rule once more.

Steps 4 and 5 are only for untangling: use them when loops overlap, so that no loop can be closed without breaking another.

## Worked: nested loops
<!-- bite: da16a3b7-08f4-4e85-b5c4-b8ebef311094 -->

The textbook's example 13: the forward path is $12$, then $\dfrac{5}{s+8}$, then $\dfrac{2}{s+T}$, then $\dfrac1s$. Three feedback paths: $\tfrac{3}{20}$ around the first two blocks, $\tfrac{3}{40}$ around the first three, and $\tfrac{51}{40}$ around everything. Here $T$ is a parameter left as a letter.

![The nested-loop example: forward blocks 12, 5 over (s+8), 2 over (s+T) and 1 over s, with feedback 3 over 20 around the first two, 3 over 40 around the first three, and 51 over 40 around all four.](images/ct-bd-nested.svg)

## Nested loops: working from the inside out
<!-- bite: 495e04aa-0f9c-4770-8b03-b9ade1d1927d -->

The loops are nested, so work from the inside out:

1. Cascade $12 \times \dfrac{5}{s+8} = \dfrac{60}{s+8}$. Close the $\tfrac{3}{20}$ loop: $\dfrac{60}{s + 8 + 60 \times 3/20} = \dfrac{60}{s+17}$.
2. Cascade with $\dfrac{2}{s+T}$, giving $\dfrac{120}{(s+17)(s+T)}$. Close the $\tfrac{3}{40}$ loop: $\dfrac{120}{(s+17)(s+T) + 9}$.
3. Cascade with $\dfrac1s$ and close the outer loop, where $120 \times \tfrac{51}{40} = 153$:

$$\frac{C(s)}{R(s)} = \frac{120}{s^3 + (17 + T)s^2 + (17T + 9)s + 153}$$

The characteristic equation is $s^3 + (17 + T)s^2 + (17T + 9)s + 153 = 0$, ready for Routh's test with $T$ still a letter (lesson on Routh design).

## Worked: overlapping loops
<!-- bite: d489001b-7e54-4583-97fa-d536dbb85384 -->

Now the case that needs a move. The forward path is $G_1$, $G_2$, $G_3$. Feedback $H_1$ takes off **after $G_2$** and returns to the input summing point; feedback $H_2$ takes off **after $G_3$** (the output) and returns to the summing point **between $G_1$ and $G_2$**. Predict: why can't you close either loop directly?

![Overlapping loops, before and after the move: in the first diagram H1 takes off between G2 and G3 and H2 between G3 and the output, so the loops share G2; in the second, H1's take-off point has been moved past G3 and its branch becomes H1 over G3.](images/ct-bd-overlap.svg)

## Overlapping loops: making the move
<!-- bite: 2c51a06a-5aa5-4168-b2f0-9139710a862f -->

The $H_1$ loop contains $G_1$ and $G_2$, the $H_2$ loop contains $G_2$ and $G_3$: they share $G_2$, so neither is a closed loop on its own. **Move $H_1$'s take-off point forward past $G_3$**, so its branch becomes $H_1/G_3$. Now:

1. The inner loop is $G_2G_3$ with feedback $H_2$: $\dfrac{G_2G_3}{1 + G_2G_3H_2}$.
2. In series with $G_1$, inside the outer loop with feedback $H_1/G_3$:

$$\frac{C}{R} = \frac{G_1G_2G_3}{1 + G_2G_3H_2 + G_1G_2H_1}$$

Notice the pattern in the denominator: one plus each loop's gain. Signal flow graphs make that pattern a rule (Mason's formula).

## Worked example 1: nested loops, fresh numbers
<!-- bite: f6061113-5a3f-474a-b4e4-10dbdcaf279f -->

**Formula.** Work inside out (step 3 of the procedure): cascade series blocks, close the innermost loop with $G/(1 + GH)$, cascade the next block, close the next loop, until one block remains.

**Knowns:** forward path $4$, $\dfrac{2}{s+3}$, $\dfrac{1}{s+1}$; feedback $\tfrac12$ around the first two blocks, and $\tfrac14$ around all three.

**Want:** the single equivalent block $C/R$, and its DC gain $= ?$

## Worked example 1 continued: nested loops, fresh numbers
<!-- bite: f8e9c400-bf40-431f-892b-177403e0299a -->


**Put in the values.** Cascade the first two: $4 \times \dfrac{2}{s+3} = \dfrac{8}{s+3}$. Close the inner loop: $\dfrac{8}{s + 3 + 8 \times 1/2} = \dfrac{8}{s+7}$. Cascade $\dfrac{1}{s+1}$: $\dfrac{8}{(s+7)(s+1)}$. Close the outer loop with feedback $\tfrac14$ (loop gain $8 \times \tfrac14 = 2$ in the numerator's place):

$$\frac{C}{R} = \frac{8}{(s+7)(s+1) + 2} = \mathbf{\frac{8}{s^2 + 8s + 9}}$$

DC gain $= 8/9 = \mathbf{0.89}$. The textbook example above left a parameter $T$ in the answer; here everything is a number, and the poles ($-4 \pm \sqrt7$, both negative) can be read off before any test.

![Nested loops: forward 4, 2 over (s plus 3), 1 over (s plus 1), with feedback 0.5 around the first two blocks and 0.25 around all three. Closing inside out gives 8 over (s squared plus 8 s plus 9), DC gain 8 over 9 equals 0.89.](images/ct-w29-10-nested.svg)

## Worked example 2: overlapping loops, with numbers
<!-- bite: 8b52b98d-4a2c-4b43-9dc5-c6e85e6bf6a8 -->

**Formula.** Move one take-off point so no loop contains a block belonging to another loop's interior, then close inside out (as in "Overlapping loops: making the move" above, which derives $C/R = G_1G_2G_3/(1 + G_2G_3H_2 + G_1G_2H_1)$).

**Knowns:** $G_1 = 2$, $G_2 = \dfrac{4}{s+2}$, $G_3 = \dfrac{3}{s+5}$; $H_1 = 0.5$ from after $G_2$ to the input; $H_2 = 0.25$ from the output to the summing point after $G_1$.

**Want:** $C/R$ and its DC gain $= ?$

## Worked example 2 continued: overlapping loops, with numbers
<!-- bite: b5ae1c65-9ef9-4037-95c7-46ee165e6e3a -->


**Put in the values.** Numerator: $2 \times 4 \times 3 = 24$ over $(s+2)(s+5)$. Denominator: $1 + G_2G_3H_2 + G_1G_2H_1 = 1 + \dfrac{3}{(s+2)(s+5)} + \dfrac{4}{s+2}$. Over the common denominator $(s+2)(s+5) = s^2 + 7s + 10$: $(s^2 + 7s + 10) + 4(s+5) + 3 = s^2 + 11s + 33$. So

$$\frac{C}{R} = \mathbf{\frac{24}{s^2 + 11s + 33}}, \qquad \text{DC gain} = 24/33 = \mathbf{0.73}$$

Note the denominator again: one, plus each loop's gain, over the shared blocks — never the product of the two loop denominators, because the loops touch (share $G_2$).

![Overlapping loops with numbers: forward 2, 4 over (s plus 2), 3 over (s plus 5); feedback 0.5 from after the second block to the input, and 0.25 from the output to a summing point after the first block. The loops share the middle block. Reduced: 24 over (s squared plus 11 s plus 33), DC gain 0.73.](images/ct-w29-10-overlap.svg)

## Worked example 3: moving a summing point backward, checked at DC
<!-- bite: b0567854-6297-4c97-b60a-068def50adfd -->

**Formula.** Before: $C = GR + X$. After moving the summing point _backward_ past $G$: $C = G(R + X/G)$ — divide the moved signal by $G$ first, because it will now pass through $G$.

**Knowns:** $G = \dfrac{5}{s+1}$, and DC values $R = 1$, $X = 2$ (so $G(0) = 5$).

**Want:** $C$ each way at DC $= ?$

## Worked example 3 continued: moving a summing point backward, checked at DC
<!-- bite: 5448fb6b-0997-4ccf-bdba-905513e4bd9a -->


**Put in the values:** before, $C = 5 \times 1 + 2 = \mathbf{7}$. After: the branch carries $X/G = 2/5 = 0.4$ at DC, enters the sum beside $R$, and $C = 5 \times (1 + 0.4) = \mathbf{7}$. The slip this guards against is moving the point and forgetting the $1/G$ block: that would give $5 \times (1 + 2) = 15$, more than double. Moving a point is never free — the correcting block is the price, forward or backward, summing or take-off.

![Moving a summing point backward past a block G: before, C equals G times R plus X. After, X passes through 1 over G first, so C equals G times (R plus X over G). At DC with G equals 5, R equals 1 and X equals 2, both give C equals 7.](images/ct-w29-10-moving.svg)

## Common pitfalls
<!-- bite: 8841928c-e51f-4756-8f3f-ceb19ad837f0 -->

1. **Multiplying when you should divide.** Ask what the moved signal gains or loses, and cancel it.
2. **Closing an overlapping loop directly.** Move a point first.
3. **Losing a sign.** Positive feedback paths give minus signs in the denominator.
4. **Stopping early.** Keep going until there's one block.
5. **Moving a point without its correcting block.** Worked example 3: forget the $1/G$ and the DC answer jumps from 7 to 15. The headphone-cable picture stops here — sliding a point changes the signal it carries.
6. **Closing the outer loop first.** In nested diagrams the outer forward path is not one block until the inner loops are closed (worked example 1, step 1). Inside out, always.

## Check your understanding
<!-- bite: 8190d416-fe83-4626-b76c-a2c456cc409e -->

Try each one before you open the answer.

1. <!-- q: mcq id="8c1e5f30" -->
   A summing point adds a signal $X$ just before a block $G$. You move the summing point to just after $G$. What block must go on $X$?

   - [x] $G$
   - [ ] $1/G$
   - [ ] $1 + G$
   - [ ] Nothing

   <details><summary>Answer</summary>

   Before the move, $X$ passed through $G$. After the move it doesn't, so multiply it by $G$ to keep $C = GR + GX$.

   </details>

2. <!-- q: mcq id="2d7a9b46" -->
   A take-off point copies the signal after a block $G$. You move it to before $G$. What block must go on the branch?

   - [x] $G$
   - [ ] $1/G$
   - [ ] $G^2$
   - [ ] Nothing

   <details><summary>Answer</summary>

   The branch used to carry $G$ times the input. Taken before $G$, it carries the input itself, so multiply the branch by $G$.

   </details>

3. <!-- q: exact id="e5f02c91" answer="-10" accept="−10" -->
   A block $\dfrac{20}{s + 2}$ has a minor feedback loop of gain $0.4$ around it. After closing the loop, where is its pole?

   <details><summary>Answer</summary>

   $\dfrac{20}{s + 2 + 20 \times 0.4} = \dfrac{20}{s + 10}$, so the pole is at $-10$.

   </details>

4. <!-- q: mcq id="5b3c8d72" -->
   Forward path $G_1G_2G_3$; feedback $H_1$ from after $G_2$ to the input; feedback $H_2$ from the output to between $G_1$ and $G_2$. What is $C/R$?

   - [ ] $G_1G_2G_3/(1 + G_1G_2G_3H_1H_2)$
   - [x] $G_1G_2G_3/(1 + G_1G_2H_1 + G_2G_3H_2)$
   - [ ] $G_1G_2G_3/(1 + G_1H_1 + G_3H_2)$
   - [ ] $G_1G_2G_3/((1 + G_1G_2H_1)(1 + G_2G_3H_2))$

   <details><summary>Answer</summary>

   Move $H_1$'s take-off point past $G_3$ (branch becomes $H_1/G_3$), close the inner loop, then the outer: $G_1G_2G_3/(1 + G_2G_3H_2 + G_1G_2H_1)$. The loops share $G_2$, so they don't multiply.

   </details>

5. <!-- q: open id="9a6d1e08" -->
   In the nested-loop example, why is it fine to close the $\tfrac{3}{20}$ loop first, but not to start with the $\tfrac{51}{40}$ loop?

   <details><summary>Answer</summary>

   The $\tfrac{3}{20}$ loop is innermost: it contains only series blocks, so the feedback rule applies directly. The outer loop contains the other loops inside its forward path, and its forward path isn't a single block until they've been closed.

   </details>

## Limits: reduction assumes the diagram is the system
<!-- bite: b9ff8fe2-91ec-488c-a0ae-0b9b9d7e5f86 -->

- **Linear, unloaded blocks.** Every move and combination here is exact for linear transfer-function blocks whose outputs do not load what they drive ([[control-theory/05-modelling-3|lesson 05]] and [[control-theory/13-block-diagrams-1|lesson 13]]). A diagram that hides a loading connection reduces beautifully and wrongly.
- **Internal signals vanish.** The single equivalent block knows $C/R$ and nothing about saturation or sensor limits _inside_ the original diagram; keep the unreduced drawing for hardware questions.
- **Signal flow graphs do it without redrawing.** [[control-theory/17-signal-flow-graphs-2|Lesson 17]]'s Mason formula gets worked example 2's denominator by listing loops — same answer, no moves. Reduction is worth learning anyway: it shows _why_ the denominator has that shape.

## Check your understanding: worked problems
<!-- bite: 2fe1a684-952f-4a8f-8535-4e0bee8243e5 -->

Work each one out on paper first, then type your answer.

1. <!-- q: mcq id="a36a7605" -->
   A take-off point copies the signal _after_ a block $G$. You move it _forward_ past $G$. What block must go on the branch?

   - [x] $1/G$
   - [ ] $G$
   - [ ] $1 + G$
   - [ ] Nothing

   <details><summary>Answer</summary>

   $1/G$: after the move the copy is taken after the block, so it carries $G$ times too much; dividing by $G$ restores the original branch value.

   </details>

2. <!-- q: exact id="e94119dd" answer="-9" accept="−9" -->
   A block $\dfrac{12}{s+3}$ has a minor feedback loop of gain 0.5 around it. After closing the loop, where is its pole?

   <details><summary>Answer</summary>

   $\dfrac{12}{s + 3 + 12 \times 0.5} = \dfrac{12}{s+9}$, so the pole is at $\mathbf{-9}$.

   </details>

3. <!-- q: exact id="cfe0331f" answer="0.769" sigfigs="3" -->
   Forward path $G_1 = 3$, $G_2 = \dfrac{2}{s+1}$, $G_3 = \dfrac{1}{s+2}$; feedback $H_1 = 0.4$ from after $G_2$ to the input, $H_2 = 0.5$ from the output to the summing point after $G_1$ (overlapping loops as in worked example 2). What is the DC gain $C/R$ at $s = 0$?

   <details><summary>Answer</summary>

   Numerator at DC: $3 \times 2 \times \tfrac12 = 3$. Denominator: $1 + G_1G_2H_1 + G_2G_3H_2$ at DC $= 1 + 3 \times 2 \times 0.4 + 2 \times \tfrac12 \times 0.5 = 1 + 2.4 + 0.5 = 3.9$. DC gain $= 3/3.9 = \mathbf{0.769}$.

   </details>

4. <!-- q: exact id="04b50528" answer="2" -->
   A summing point adds $X$ just before a block $G = \dfrac{10}{s+5}$. You move the summing point to just after $G$, so $X$ now skips the block and needs a correcting block $G$ on it. What is that correcting block's DC gain, $G(0)$?

   <details><summary>Answer</summary>

   Moving forward past $G$, $X$ must be multiplied by $G$ (it no longer passes through the block). $G(0) = 10/5 = \mathbf{2}$.

   </details>

5. <!-- q: exact id="10a9590e" answer="2" sigfigs="2" -->
   A block $\dfrac{8}{s+2}$ has a feedback loop of gain 0.25 around it. What is the closed-loop DC gain?

   <details><summary>Answer</summary>

   Closed: $\dfrac{8}{s + 2 + 8 \times 0.25} = \dfrac{8}{s+4}$, DC gain $8/4 = \mathbf{2.0}$.

   </details>

## Before moving on
<!-- bite: 3b0c3eeb-394b-4081-9334-9a8286d2a102 -->

You can move points and reduce nested and overlapping loops. **Next:** [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]].

## Related
<!-- bite: eb2f1746-6710-4585-bc5b-facada13f76d -->

- Previous: [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]] — the three rules this lesson rearranges diagrams to apply.
- [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]]: the same answers without moving anything.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 02803483-f11f-4158-ae30-0770662799c8 -->

**Level:** Intermediate. **Covers:** moving summing and take-off points, the six-step reduction procedure, nested loops with a parameter, and overlapping loops.

**Where it sits:** lesson 14 of 122, part 2 of 3 on block diagrams.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 3 (sections 5.4 to 6.1, examples 5 to 9 and 13). Every reduction is checked numerically in `scripts/diagrams/control_theory.py`, which also draws the diagrams.
