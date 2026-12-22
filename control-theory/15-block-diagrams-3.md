---
id: 57f2340d-077a-4563-8712-654b1245c9bd
---

# Block Diagrams 3: Multiple Inputs and Disturbances

When a system has several inputs, such as a reference and a disturbance, superposition finds the output: take one input at a time, reduce, and add the results.

## Before you start
<!-- bite: 848f3a8c-f337-4a61-bed3-23b5af625955 -->

You should have read [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]], and be able to reduce a diagram to one block.

After this lesson you will be able to:

1. use superposition to find the output of a linear system with several inputs;
2. find the transfer functions from the reference and from a disturbance;
3. calculate the steady-state effect of a step disturbance;
4. describe a multi-input, multi-output system by its matrix of transfer functions.

## What this lesson covers
<!-- bite: 33e1e539-e153-4f8d-a60f-29ae1c2118c6 -->

[[control-theory/01-what-control-theory-is-1|Lesson 01]]'s car met a hill: a **disturbance**, a second input that nobody chose. Every real loop has some: wind on a drone, load torque on a motor, an open door on a heated room. Block diagrams show them as a second arrow into a summing point. This lesson finds the output when both the reference and the disturbance act at once.

## Think of it like this
<!-- bite: 7c65e4f6-48d8-4258-ba94-f10713f6d35d -->

Two people push a swing at once. To work out how far it goes, figure out how far each push alone would move it, then add the two. That works because the swing (for small pushes) is linear: each push's effect doesn't change the other's.

**Where the analogy stops working.** Push a real swing hard enough and it stops being linear, and the two effects no longer simply add. Superposition only holds for linear systems.

## Superposition: the procedure
<!-- bite: 4e3629e4-7863-4421-acb8-b8edfabf3641 -->

For a linear system, the output due to several inputs is the sum of the outputs due to each one alone. The textbook's procedure:

1. Set every input to zero except one.
2. Rearrange the diagram into a solvable form, from that input to the output.
3. Find the output due to that input alone.
4. Repeat for each of the other inputs.
5. Add all the outputs.

Setting an input to zero means deleting its arrow; any minus sign it carried at a summing point stays with the other signals there. Where a feedback signal enters with a minus sign and you rearrange around a different input, carry the sign as a $-1$ block.

## The general disturbance loop
<!-- bite: cad82d9c-1ea9-4f3c-aa38-63075142e18c -->

The textbook's example 10: reference $R$ through a summing point (minus the output), then $G_1$, then a second summing point where a disturbance $D$ is added, then $G_2$ to the output $C$.

1. **With $D = 0$**: an ordinary loop, $C_R = \dfrac{G_1G_2}{1 + G_1G_2}R$.
2. **With $R = 0$**: $D$ goes through $G_2$ to the output, and the loop feeds back through $-1$ and $G_1$. So $C_D = \dfrac{G_2}{1 + G_1G_2}D$.
3. **Total**:

$$C(s) = \frac{G_2}{1 + G_1G_2}\big(G_1R + D\big)$$

Both share the denominator $1 + G_1G_2$: one loop, one characteristic equation, whichever input you look from. The controller $G_1$ appears in the disturbance's numerator only through the denominator, so **a big controller gain shrinks the disturbance's effect**, which is [[control-theory/01-what-control-theory-is-1|lesson 01]]'s hill, as a formula.

## Worked: a disturbance on a motor
<!-- bite: cc8bf9ff-7474-4aa3-bd5d-04648390e6a8 -->

The textbook's example 12: the reference goes through a summing point to a controller $\dfrac{K}{s+3}$; a disturbance $D$ is added after it; then $\dfrac2s$ gives the output $Y$; the feedback path is $(s + 1)$.

![A loop with a disturbance: R minus the fed-back signal goes through K over (s+3); the disturbance D is added; the sum goes through 2 over s to the output Y; Y returns through (s+1) to the first summing point.](images/ct-bd-disturbance.svg)

Setting $D = 0$, then $R = 0$:

$$\frac{Y}{R} = \frac{2K}{s(s+3) + 2K(s+1)}, \qquad \frac{Y}{D} = \frac{2(s+3)}{s(s+3) + 2K(s+1)}$$

So $Y = \dfrac{2KR + 2(s+3)D}{s(s+3) + 2K(s+1)}$.

## How much the disturbance moves the output
<!-- bite: 5f3d029c-2570-4043-a3dd-a3a0acbddc95 -->

Take $K = 10$ and unit steps on both inputs. The steady-state values are the transfer functions at $s = 0$ ([[control-theory/26-steady-state-error-1|lesson 26]]):

1. From the reference: $\dfrac{2K}{2K} = 1$. The output follows the reference exactly.
2. From the disturbance: $\dfrac{2 \times 3}{2K} = \dfrac{3}{K} = 0.3$.

Predict before reading on: what gain $K$ would cut the disturbance's effect to 0.1?

$3/K = 0.1$, so $K = 30$. Raising the controller gain rejects the disturbance better, but [[control-theory/24-stability-2|lesson 24]]'s Routh test is what tells you whether $K = 30$ is still stable.

## Many inputs, many outputs
<!-- bite: 1abc2942-0a00-4805-8ddd-419629d5f079 -->

A system with several inputs and several outputs (MIMO) is handled the same way, one input-output pair at a time. Each output is a sum over the inputs:

$$C_1 = T_{11}R_1 + T_{12}R_2, \qquad C_2 = T_{21}R_1 + T_{22}R_2$$

where $T_{ij}$ is the transfer function from input $j$ to output $i$, found with every other input set to zero. Arranged in a matrix, $\mathbf{C} = T(s)\mathbf{R}$: the **transfer function matrix**. The off-diagonal terms are the **coupling** that makes MIMO hard ([[control-theory/02-what-control-theory-is-2|lesson 02]]), and state space ([[control-theory/56-state-space-1|lesson 56]]) is the cleaner way to handle them.

## Seeing coupling
<!-- bite: 7d16b8c6-1d01-4c94-b2a7-600554e85fc2 -->

![Two inputs, two outputs. R1 reaches C1 through T11 and C2 through T21; R2 reaches C1 through T12 and C2 through T22. Each output adds what arrives from both inputs. The crossing blocks T21 and T12, in red, are the coupling. Example: a shower's hot and cold taps both change the temperature and the flow.](images/sweep-mimo.svg)

Each of the four blocks is one $T_{ij}$, and each output is a summing point that adds what arrives from both inputs. The black blocks are the paths you'd hope for: input 1 to output 1, input 2 to output 2. The red ones are the coupling: input 1 leaking into output 2, and input 2 into output 1.

A shower has all four. Open the hot tap and the water gets hotter and there's more of it. Open the cold tap and it gets colder and there's more of it. You can't change the temperature without also changing the flow, unless you move both taps together.

## Worked example 1: the general loop with numbers, and a negative disturbance
<!-- bite: a1da7779-d7bf-48a7-9a20-edac4745e7a2 -->

**Formula.** With $R$ through $G_1$, $D$ added, then $G_2$, unity feedback: $C = \dfrac{G_2}{1 + G_1G_2}(G_1R + D)$ ("The general disturbance loop" above). Every transfer function here shares the denominator $1 + G_1G_2$.

**Knowns:** $G_1 = \dfrac{4}{s+2}$, $G_2 = \dfrac{3}{s+3}$. Inputs are steps: $R = 3$ and $D = -2$ (an opposing disturbance — the sign is the slip case).

**Want:** $C/R$, $C/D$, and the total steady output $= ?$

## Worked example 1 continued: the general loop with numbers, and a negative disturbance
<!-- bite: d98d67b1-bd13-48e2-bed3-dd68156021e8 -->


**Put in the values:** $1 + G_1G_2$ over the common denominator is $(s^2 + 5s + 6) + 12 = s^2 + 5s + 18$. So $C/R = \dfrac{12}{s^2 + 5s + 18}$ (DC $\tfrac{12}{18} = \tfrac23$) and $C/D = \dfrac{3(s+2)}{s^2 + 5s + 18}$ (DC $\tfrac{6}{18} = \tfrac13$). Total steady output by superposition: $\tfrac23 \times 3 + \tfrac13 \times (-2) = 2 - \tfrac23 = \mathbf{1.33}$. Drop the disturbance's minus sign and you would answer $2.67$ — same magnitudes, opposite physics.

![A loop with reference and disturbance numbered: R minus C through G1 equals 4 over (s plus 2), plus disturbance D, through G2 equals 3 over (s plus 3), to output C. C over R has DC gain 2/3 and C over D has DC gain 1/3, sharing the denominator s squared plus 5 s plus 18.](images/ct-w29-11-general.svg)

## Worked example 2: both steps at once on the motor loop
<!-- bite: 7564a819-3e91-424c-8a51-2d7a2878b26a -->

**Formula.** $Y = \dfrac{2KR + 2(s+3)D}{s(s+3) + 2K(s+1)}$ from "Worked: a disturbance on a motor" above; steady values from $s = 0$: reference gain 1, disturbance gain $3/K$.

**Knowns:** $K = 15$; $R$ steps to 2 and $D$ steps to $-1$ at the same instant.

**Want:** the steady output, and each contribution $= ?$

## Worked example 2 continued: both steps at once on the motor loop
<!-- bite: d26168d1-49d2-4311-ac0b-bb7d305e6c80 -->


**Put in the values:** denominator $s^2 + 33s + 30$. From $R$ alone: $2 \times 1 = \mathbf{2}$. From $D$ alone: $-1 \times 3/15 = \mathbf{-0.2}$. Total $\mathbf{1.8}$, which is what the simulated step response settles at — superposition verified in the time domain, not just at DC. Raising $K$ to 30 would halve the disturbance's $-0.2$ to $-0.1$ (the textbook's question above), at a stability price [[control-theory/23-stability-1|lesson 23]] audits.

![The motor disturbance loop with K equals 15, a reference step of 2 and a disturbance step of minus 1 applied together. From the reference alone the output would settle at 2, from the opposing disturbance alone at minus 0.2. Superposition adds them: the output settles at 1.8.](images/sweep-w29-11-motor.svg)

## Worked example 3: a two-input system, coupling counted
<!-- bite: 738cbc92-deb8-4796-986b-1e43abc42928 -->

**Formula.** $C_1 = T_{11}R_1 + T_{12}R_2$ and $C_2 = T_{21}R_1 + T_{22}R_2$ at DC (each $T_{ij}$ found with the other input set to zero).

**Knowns:** DC transfer matrix $T(0) = \begin{bmatrix}0.8 & 0.3 \\ -0.2 & 1.5\end{bmatrix}$, inputs $R_1 = 4$, $R_2 = 2$.

**Want:** $C_1$ and $C_2$, and the error from ignoring coupling $= ?$

## Worked example 3 continued: a two-input system, coupling counted
<!-- bite: 5fbc8708-1dc0-4c56-af41-9ffa37b336b4 -->


**Put in the values:** $C_1 = 0.8 \times 4 + 0.3 \times 2 = 3.2 + 0.6 = \mathbf{3.8}$. $C_2 = -0.2 \times 4 + 1.5 \times 2 = -0.8 + 3.0 = \mathbf{2.2}$. Ignoring the off-diagonal (coupling) terms gives 3.2 and 3.0: the first output 16% low, the second 36% high. Coupling is not a refinement to add later; at these numbers it is a third of the answer.

![A two-input two-output system at DC with transfer matrix rows (0.8, 0.3) and (-0.2, 1.5), inputs 4 and 2. Each output is the sum over both inputs: C1 equals 3.8 and C2 equals 2.2. Ignoring the coupling terms (grey) would give 3.2 and 3.0, both wrong.](images/sweep-w29-11-mimo-bars.svg)

## Common pitfalls
<!-- bite: e29f170f-d9b7-4aaa-889e-7df81ea514bf -->

1. **Using superposition on a nonlinear system.** Effects only add for linear systems.
2. **Dropping the feedback sign when rearranging** around a disturbance. Carry it as a $-1$ block.
3. **Expecting different characteristic equations** for different inputs. A single loop has one denominator.
4. **Forgetting to check stability** after raising a gain to reject disturbances.
5. **Losing a disturbance's sign.** Worked example 1: $D = -2$ with DC gain $\tfrac13$ contributes $-\tfrac23$. Superposition adds _signed_ contributions; magnitudes alone give the wrong total whenever inputs oppose.
6. **Reading a MIMO diagonal as the whole story.** Worked example 3: tuning $C_2$ from $T_{22}$ alone misses the $-0.8$ arriving through $T_{21}$. Off-diagonal terms are the coupling [[control-theory/02-what-control-theory-is-2|lesson 02]] warned about, with numbers on.

## Check your understanding
<!-- bite: b8f438f2-8ade-44b4-b2f7-66e4b149137c -->

Try each one before you open the answer.

1. <!-- q: mcq id="7e4b2c19" -->
   In the loop $R \to$ (minus $C$) $\to G_1 \to$ (plus $D$) $\to G_2 \to C$, what is $C/D$?

   - [x] $G_2/(1 + G_1G_2)$
   - [ ] $G_1G_2/(1 + G_1G_2)$
   - [ ] $1/(1 + G_1G_2)$
   - [ ] $G_2/(1 - G_1G_2)$

   <details><summary>Answer</summary>

   With $R = 0$, $D$ passes through $G_2$ to the output, and the loop around it is $G_1G_2$ with negative feedback.

   </details>

2. <!-- q: exact id="b0c6e3f8" answer="0.090909" sigfigs="3" -->
   In the loop $R \to$ (minus $C$) $\to G_1 \to$ (plus $D$) $\to G_2 \to C$, $G_1 = 10$ and $G_2 = 1/(s + 1)$. What steady-state output does a unit-step disturbance cause, with $R = 0$?

   <details><summary>Answer</summary>

   $G_2(0)/(1 + G_1G_2(0)) = 1/(1 + 10) = 0.0909$.

   </details>

3. <!-- q: exact id="3d9f6a24" answer="0.15" -->
   In the motor example, $Y/D = 2(s+3)/(s(s+3) + 2K(s+1))$. With $K = 20$, what steady-state output does a unit-step disturbance cause?

   <details><summary>Answer</summary>

   $6/(2K) = 3/20 = 0.15$.

   </details>

4. <!-- q: gap id="1c8e7d50" answers="zero|0;add|sum" -->
   Superposition: set every input to ___ except one, find the output it causes, repeat for each input, then ___ the outputs.

   <details><summary>Answer</summary>

   Zero; add (sum) them.

   </details>

5. <!-- q: open id="f6a01b27" -->
   Why do the transfer functions from the reference and from the disturbance share the same denominator?

   <details><summary>Answer</summary>

   The denominator comes from the loop, $1 + (\text{loop gain})$, and both inputs travel round the same loop. Where an input enters only changes the numerator: which blocks it passes through on its way to the output.

   </details>

## Limits: superposition is a linear privilege
<!-- bite: d2b2def4-27f2-4da2-b907-a443729b0841 -->

- **Linear systems only.** A saturating actuator or a sticking valve makes effects non-additive; superposition then fails exactly when the loop is working hardest (pitfall 1).
- **One denominator per loop, not per input.** All inputs share the characteristic equation, so a loop unstable from one input is unstable from every input — checking one transfer function checks the poles of all.
- **The transfer matrix grows fast.** A $2 \times 2$ is readable; a $10 \times 10$ plant wants state space ([[control-theory/56-state-space-1|lesson 56]]), where coupling lives in the $A$ matrix instead of forty-five separate transfer functions.

## Check your understanding: worked problems
<!-- bite: 9d94b270-8758-4b28-b020-b2a9c3a784a9 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="b1b1300b" answer="0.1" sigfigs="2" -->
   In the general loop $C = \dfrac{G_2}{1 + G_1G_2}(G_1R + D)$ with $G_1 = 6$ and $G_2 = \dfrac{1}{s+4}$, what steady-state output does a unit-step disturbance cause with $R = 0$?

   <details><summary>Answer</summary>

   $G_2(0)/(1 + G_1G_2(0)) = (1/4)/(1 + 6/4) = 0.25/2.5 = \mathbf{0.10}$.

   </details>

2. <!-- q: exact id="37905d6d" answer="1.4" sigfigs="2" -->
   A system has DC gains $C/R = 0.8$ and $C/D = 0.25$ (superposition applies). $R$ steps to 3 and $D$ steps to $-4$ together. What is the total steady output?

   <details><summary>Answer</summary>

   $0.8 \times 3 + 0.25 \times (-4) = 2.4 - 1.0 = \mathbf{1.4}$. The disturbance's sign is part of its step.

   </details>

3. <!-- q: exact id="887830c0" answer="25" -->
   In the motor loop, the disturbance's steady effect is $3/K$. What gain $K$ cuts it to 0.12?

   <details><summary>Answer</summary>

   $3/K = 0.12$ gives $K = 3/0.12 = \mathbf{25}$.

   </details>

4. <!-- q: exact id="a4b86b97" answer="5.2" sigfigs="2" -->
   A two-input system has DC transfer matrix $\begin{bmatrix}1.2 & -0.4 \\ 0.5 & 0.9\end{bmatrix}$ and inputs $R_1 = 5$, $R_2 = 3$. What is the second output $C_2$?

   <details><summary>Answer</summary>

   $C_2 = 0.5 \times 5 + 0.9 \times 3 = 2.5 + 2.7 = \mathbf{5.2}$, coupling term included.

   </details>

5. <!-- q: mcq id="a5b9776f" -->
   Why do the transfer functions from reference and disturbance share one denominator?

   - [ ] Because both inputs are steps
   - [x] Because the denominator is $1 + (\text{loop gain})$ and both travel round the same loop
   - [ ] Because numerator terms cancel
   - [ ] Because $G_1$ and $G_2$ commute

   <details><summary>Answer</summary>

   The denominator comes from the loop both inputs travel round; the entry point changes only which blocks each passes through, i.e. the numerator.

   </details>

## Before moving on
<!-- bite: bb974ca8-fe34-4e7c-8711-f63ab9243d7c -->

You can handle reference and disturbance inputs together, and describe MIMO systems by their transfer matrix. **Next:** [[control-theory/16-signal-flow-graphs-1|16 — Signal Flow Graphs 1: Nodes, Branches and Loops]], a second way of drawing the same systems.

## Related
<!-- bite: 313f70b1-7a8b-4da0-951d-1e0bce6cbe7e -->

- Previous: [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]] — superposition here is reduction done once per input.
- [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]]: the hill as a disturbance.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: be70cd22-d310-4270-afc2-5e592f6415e0 -->

**Level:** Intermediate. **Covers:** superposition for several inputs, the general disturbance loop, a worked disturbance example with its steady-state effect, and transfer function matrices for MIMO systems.

**Where it sits:** lesson 15 of 122, part 3 of 3 on block diagrams.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 3 (section 7, examples 10 to 12 and 19). Checked numerically in `scripts/diagrams/control_theory.py`; the new step-response and coupling-bar pictures come from `scripts/diagrams/control_sweep.py`, which asserts their numbers.
