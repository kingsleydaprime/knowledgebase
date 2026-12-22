---
id: 2a596762-12d7-4466-bc24-5baacafc05e9
---

# Block Diagrams 1: Connections and the Feedback Rule

A block diagram draws a system as boxes of transfer functions joined by arrows, and three connection rules combine them.

## Before you start
<!-- bite: fafae28f-3e8e-4e52-9eb7-635810e9fa99 -->

You should have read [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]], or at least [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]].

After this lesson you will be able to:

1. name every element and signal of a block diagram in standard terms;
2. combine blocks in series, in parallel and in a feedback loop;
3. write the canonical form of a feedback system and its characteristic equation;
4. find the closed-loop transfer function of the cruise control.

## What a block diagram is
<!-- bite: 3c2ebc22-925b-463b-9333-54e997b287d2 -->

The modelling lessons gave each part of a system its own transfer function: the motor, the gears, the circuit. A **block diagram** puts them together. Each block holds a transfer function $G(s)$, with its input arrow on the left and output on the right, so that

$$C(s) = G(s)R(s)$$

Unlike a pile of differential equations, a block diagram lets you combine parts by algebra. This lesson gives the three basic connections; the next two lessons reduce complicated diagrams and handle several inputs.

## Seeing one block
<!-- bite: a9588288-0fd5-42bd-8526-856921b544a1 -->

![The input, a steady push of 1000 N from time 0, goes into the block holding the car, G(s) = 1/(1000 s + 50); the output is the speed, rising to 20 m/s, 12.64 m/s at 20 s. Output = block × input: V(s) = G(s) U(s).](images/sweep-one-block.svg)

The car from the modelling lessons as one block. The push $u$ goes in on the left, the speed $v$ comes out on the right, and the block holds everything the car does to turn one into the other. In $s$ that is just a multiplication, $V(s) = G(s)U(s)$. In time it is the curve on the right: 20 m/s in the end, 12.64 m/s after 20 s.

## Think of it like this
<!-- bite: 1b14faa9-cc3f-42e1-ae8e-39ae1625be33 -->

A factory line: raw material goes into machine 1, its output into machine 2, and so on. Each machine changes what it's given in its own way. A block diagram is the factory's floor plan. Some lines split (a take-off point), some merge (a summing point), and some send finished products back to the start for checking (feedback).

**Where the analogy stops working.** Splitting a factory line divides the material between branches. Splitting a signal doesn't: every branch gets the full signal, because it's information, not stuff.

## The elements of a block diagram
<!-- bite: f7173c06-7396-4bea-ba49-d4defc1da5fa -->

1. **Block**: a box holding a transfer function. Output = transfer function × input.
2. **Arrow**: a signal, flowing one way.
3. **Summing point**: a circle where signals are added or subtracted; the sign at each arrowhead says which.
4. **Take-off point**: also known as a **pick-off point** or **branch point**. It is a dot where one signal goes to several places at once, unchanged.

## Terms used in feedback systems
<!-- bite: 72d10019-f2f1-49e1-8981-6d90d0e053f8 -->

The textbook names every part of the standard loop. With controller $G_2$, plant $G_3$ and feedback element $H$:

1. **Reference input $R(s)$**: the command, often the ideal output.
2. **Controlled output $C(s)$**: the quantity being controlled.
3. **Primary feedback signal $B(s)$**: the output after the feedback element, $B = HC$.
4. **Actuating signal $E(s)$**: also called the **error**. It is $R \pm B$, usually $R - B$.
5. **Control elements (controller)**: they turn $E$ into the **manipulated variable** $M(s)$, the signal applied to the plant.
6. **Plant**: the thing being controlled.
7. **Forward path**: from $E$ to $C$. **Feedback path**: from $C$ to $B$.

## Series and parallel
<!-- bite: 3f745e0a-3c63-4f0f-8afd-f45fc18dabdd -->

1. **Series** (cascade): blocks one after another, each fed by the last. The output is the input times every block, so they **multiply**: $G_1G_2G_3$.
2. **Parallel**: blocks sharing one input, outputs added at a summing point. They **add** (with the summing point's signs): $G_1 \pm G_2 \pm G_3$.

![Series and parallel connections: three blocks in a row combine to G1 G2 G3; three blocks fed by one input and summed combine to G1 plus G2 plus G3.](images/ct-bd-series-parallel.svg)

## The feedback rule
<!-- bite: d9f062e6-d7eb-488e-bb21-47d668a4dd00 -->

The third connection makes a loop. In words first: the output is $G$ times the error, and the error is the reference minus $H$ times the output. Solve those two together:

$$C = G(R - HC) \quad\Longrightarrow\quad (1 + GH)C = GR \quad\Longrightarrow\quad \frac{C(s)}{R(s)} = \frac{G(s)}{1 + G(s)H(s)}$$

![A negative feedback loop: the reference minus H times the output goes into G, which gives the output. The closed-loop transfer function is G over one plus G H.](images/ct-feedback-rule.svg)

For **positive** feedback (the summing point adds $B$), the sign flips: $G/(1 - GH)$. A single loop drawn like this, one forward block and one feedback block, is the **canonical form**, and any block diagram with one input and one output can be reduced to it (next lesson).

## The loop gain and the characteristic equation
<!-- bite: 6014f8db-3215-422a-be94-4127b3586b75 -->

The product $L = GH$ is the **loop gain**: what a signal is multiplied by on one trip around the loop. It is the central object of classical design.

The closed-loop poles are where the denominator is zero:

$$1 + G(s)H(s) = 0$$

This is the **characteristic equation**. Routh's test, the root locus and the Nyquist criterion are all, in the end, ways of studying the roots of this one equation.

The insensitivity result from [[control-theory/01-what-control-theory-is-1|lesson 01]] drops straight out: when $|L| \gg 1$, the 1 in the denominator hardly matters, so $C/R \approx G/(GH) = 1/H$. With $H = 1$, $C/R \approx 1$ whatever $G$ is. The output depends on the sensor, not on the plant.

## The cruise control as a loop
<!-- bite: 67d382b0-77dd-4392-b54d-ab1c11fe790a -->

Put the car in the loop. The plant is $G = 1/(1000s + 50)$, the controller multiplies the error by 500, and the sensor is perfect ($H = 1$). In series, the forward path is $500G$:

$$\frac{C}{R} = \frac{500/(1000s + 50)}{1 + 500/(1000s + 50)} = \frac{500}{1000s + 550}$$

Before reading on, predict the steady speed for a 20 m/s reference, and the closed-loop pole.

The DC gain is $500/550 = 0.909$, so the car settles at $0.909 \times 20 = 18.18$ m/s, the same as [[control-theory/01-what-control-theory-is-1|lesson 01]]'s force balance. The pole has moved from $-0.05$ to $-0.55$: eleven times further from the axis, so eleven times faster. One formula gave us both [[control-theory/01-what-control-theory-is-1|lesson 01]] results.

## Seeing the cruise loop
<!-- bite: 3e58e9f0-733a-4b09-95ab-b2204287d1ff -->

![The cruise control loop: reference 20 minus the measured speed, times a gain of 500, into the car 1/(1000 s + 50). Bottom left: the speed settles at 18.18 m/s, 63 percent of the way at 1.82 s. Bottom right: feedback moved the pole from -0.05 to -0.55.](images/sweep-cruise-loop.svg)

Top: the loop the formula reduced. Bottom left: what $500/(1000s + 550)$ does with a 20 m/s reference. It settles at 18.18 m/s, short of the red line, and gets 63% of the way there in $1/0.55 = 1.82$ s. On its own the car took 20 s for the same 63%.

Bottom right: why it got faster. Feedback moved the pole from $-0.05$ to $-0.55$, eleven times further from the imaginary axis.

## Worked example 1: series multiplies, parallel adds — with a subtraction
<!-- bite: 60bed4f4-bde3-4efe-9a6f-0628b11c2aed -->

**Formula.** Series: multiply the blocks. Parallel: add them, keeping the summing point's signs.

**Knowns:** series blocks $3$, $\dfrac{1}{s+2}$, $\dfrac{2}{s+5}$; and, on a separate input, parallel blocks $2$, $\dfrac{3}{s+1}$ and $-\dfrac{1}{s+4}$ (the minus is a summing-point sign, the usual slip).

**Want:** each equivalent transfer function and its DC gain $= ?$

## Worked example 1 continued: series multiplies, parallel adds — with a subtraction
<!-- bite: 3e3d07d6-9165-4f43-b905-2c75707c49a2 -->


**Put in the values.** Series: $\dfrac{3 \times 1 \times 2}{(s+2)(s+5)} = \mathbf{\dfrac{6}{s^2 + 7s + 10}}$, DC gain $6/10 = \mathbf{0.6}$. Parallel: $2 + \dfrac{3}{s+1} - \dfrac{1}{s+4} = \dfrac{2s^2 + 12s + 19}{s^2 + 5s + 4}$ over the common denominator $(s+1)(s+4)$, DC gain $2 + 3 - \tfrac14 = \mathbf{4.75}$. The two rules are the whole game at this level; [[control-theory/14-block-diagrams-2|lesson 14]] is about rearranging diagrams until they can be applied.

![Series blocks 3, 1 over (s plus 2), 2 over (s plus 5) multiply to 6 over ((s plus 2)(s plus 5)) with DC gain 0.6. Parallel blocks 2, 3 over (s plus 1) and minus 1 over (s plus 4) add to a transfer function with DC gain 4.75.](images/ct-w29-09-series-parallel.svg)

## Worked example 2: a sensor that is not unity
<!-- bite: 80f0b552-b43f-4d7c-80a4-a7310604e2bf -->

**Formula.** $\dfrac{C}{R} = \dfrac{G}{1 + GH}$ — with the _actual_ $H$, however inconvenient.

**Knowns:** forward path $G = \dfrac{40}{s+4}$ (controller and plant together), sensor $H = 0.5$ (it reads half the true output).

**Want:** the closed-loop transfer function and DC gain, and the wrong answer a unity assumption gives $= ?$

## Worked example 2 continued: a sensor that is not unity
<!-- bite: 07e713a5-4cbf-4cdc-abd8-9600da502ea8 -->


**Put in the values:** $C/R = \dfrac{40}{s + 4 + 40 \times 0.5} = \mathbf{\dfrac{40}{s + 24}}$, DC gain $40/24 = \mathbf{1.67}$. The output settles at $1.67\times$ the reference, because the controller drives the _measured_ value ($0.5C$) to the reference — the sensor's halving is compensated by the output doubling-ish. Forget $H$ (treat it as 1) and you predict $40/(s + 44)$, DC gain $0.91$: not a rounding error but a different loop. Non-unity feedback is [[control-theory/28-steady-state-error-3|lesson 28]]'s whole topic; the habit to form now is writing $GH$, never just $G$, in the denominator.

![A negative feedback loop with forward path 40 over (s plus 4) and sensor gain H equals 0.5. Closed loop is 40 over (s plus 24), DC gain 1.67. Forgetting H would give DC gain 0.91.](images/ct-w29-09-nonunity.svg)

## Worked example 3: positive feedback eats the denominator
<!-- bite: 8eb65942-50a9-4621-a522-ecca523c79ec -->

**Formula.** Positive feedback (summing point adds $B$): $\dfrac{C}{R} = \dfrac{G}{1 - GH}$. Poles where $1 - GH = 0$.

**Knowns:** $G = \dfrac{6}{s+2}$, feedback gain $H$ to be varied: 0.25, then $\tfrac13$, then 1.

**Want:** the closed-loop pole in each case $= ?$

## Worked example 3 continued: positive feedback eats the denominator
<!-- bite: 905dffb7-f16d-44e8-ab95-bf471dc9c214 -->


**Put in the values:** denominator $s + 2 - 6H$. At $H = 0.25$: $s + 0.5$, pole $\mathbf{-0.5}$ — stable, but dragged toward the axis and slowed (compare negative feedback, which pushes poles away). At $H = \tfrac13$: $s + 0$, pole at the **origin** — an integrator, holds whatever it is pushed to. At $H = 1$: $s - 4$, pole $\mathbf{+4}$ — unstable, growing without limit. One sign in a summing point moves the pole from $-0.5$ through $0$ to $+4$ as $H$ rises: that is why pitfall 1 below ("writing $1 - GH$ for negative feedback") is not a cosmetic slip.

![A positive feedback loop with forward path 6 over (s plus 2) and feedback gain H. H equals 0.25 leaves a pole at minus 0.5, H equals one third puts a pole at the origin, H equals 1 puts a pole at plus 4 and the loop is unstable.](images/ct-w29-09-positive.svg)

## Common pitfalls
<!-- bite: 2ad71ea7-9545-4988-bc8a-897c2d0845da -->

1. **Writing $G/(1 - GH)$ for negative feedback.** Negative feedback puts a plus sign in the denominator.
2. **Forgetting $H$.** With a sensor that isn't perfect, the loop gain is $GH$, not $G$.
3. **Splitting a signal's value at a take-off point.** Every branch carries the full signal.
4. **Multiplying blocks that load each other.** The series rule needs each block's output unaffected by what it drives.
5. **Forgetting $H$ in the loop gain.** With a scaled sensor the denominator is $1 + GH$ with the real $H$ (worked example 2: $GH$ contributes 20, not 40). Unity feedback is a special case, not a default.
6. **Using the negative-feedback sign for a positive loop.** Positive feedback puts $1 - GH$ in the denominator, and a pole that was safely at $-8$ can walk through the origin (worked example 3).

## Check your understanding
<!-- bite: db0d9c7e-ceaf-4d1b-991a-6d3c66ef19d2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9e4b1d02" -->
   A forward path $G$ has a feedback path $H$, with negative feedback. What is the closed-loop transfer function?

   - [x] $G/(1 + GH)$
   - [ ] $G/(1 - GH)$
   - [ ] $GH/(1 + G)$
   - [ ] $G + H$

   <details><summary>Answer</summary>

   $G/(1 + GH)$. Negative feedback puts a plus sign in the denominator.

   </details>

2. <!-- q: exact id="3a7c55e8" answer="-12" accept="−12" -->
   A plant $G(s) = 2/(s + 2)$ is in a unity-feedback loop with a controller gain of 5. Where is the closed-loop pole?

   <details><summary>Answer</summary>

   $C/R = 10/(s + 2 + 10) = 10/(s + 12)$, so the pole is at $-12$.

   </details>

3. <!-- q: exact id="c86f0a1d" answer="0.8333" sigfigs="3" -->
   A plant $G(s) = 2/(s + 2)$ is in a unity-feedback loop with a controller gain of 5. What is the closed-loop DC gain?

   <details><summary>Answer</summary>

   $10/12 = 0.833$.

   </details>

4. <!-- q: gap id="f4c0a729" answers="actuating|error;manipulated" -->
   The signal $E = R - B$ is called the ___ signal, and the controller's output, applied to the plant, is the ___ variable.

   <details><summary>Answer</summary>

   The actuating signal (the error); the manipulated variable.

   </details>

5. <!-- q: mcq id="2b8e6d15" -->
   Three blocks $2$, $1/(s+1)$ and $3/s$ are in parallel, all added. What is the equivalent block?

   - [ ] $6/(s(s+1))$
   - [x] $2 + 1/(s+1) + 3/s$
   - [ ] $(2 + 3)/(s(s+1))$
   - [ ] $2 \times 3/(s+1)$

   <details><summary>Answer</summary>

   Parallel blocks add: $2 + 1/(s+1) + 3/s$. Multiplying is for series.

   </details>

## Limits: algebra assumes the blocks behave
<!-- bite: e5a5123d-e2ce-47cc-960b-fd88d9c409cd -->

- **Series means unloaded.** The multiplication rule needs each block's output unaffected by the next block ([[control-theory/05-modelling-3|lesson 05]]'s loading). Diagram algebra cannot see a 2 Ω stage dragging on a 1 Ω stage.
- **Linear blocks only.** Saturation, dead zone and backlash break every rule here; the algebra describes the unsaturated neighbourhood of a loop.
- **Canonical form is a destination, not the plant.** Reducing to $G/(1 + GH)$ is exact for linear diagrams ([[control-theory/14-block-diagrams-2|lesson 14]]), but internal signals — what saturates, what the sensor really sees — live in the unreduced diagram.

## Check your understanding: worked problems
<!-- bite: c861b6d1-f230-4903-b94e-397062d91963 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="62b361fe" answer="2.5" sigfigs="2" -->
   Blocks $2$, $\dfrac{1}{s+1}$ and $\dfrac{5}{s+4}$ are in series. What is the DC gain of the combination?

   <details><summary>Answer</summary>

   Series blocks multiply: at $s = 0$, $2 \times 1 \times (5/4) = \mathbf{2.5}$.

   </details>

2. <!-- q: exact id="bf616494" answer="-1" -->
   Blocks $1$, $\dfrac{2}{s+2}$ and $-\dfrac{3}{s+1}$ are in parallel, all added. What is the DC gain of the combination?

   <details><summary>Answer</summary>

   Parallel blocks add (with signs): $1 + 2/2 - 3/1 = 1 + 1 - 3 = \mathbf{-1}$.

   </details>

3. <!-- q: exact id="ba73784f" answer="-20" accept="−20" -->
   A forward path $G = \dfrac{30}{s+5}$ sits in a negative-feedback loop with $H = 0.5$. Where is the closed-loop pole?

   <details><summary>Answer</summary>

   $C/R = 30/(s + 5 + 30 \times 0.5) = 30/(s + 20)$, so the pole is at $\mathbf{-20}$.

   </details>

4. <!-- q: exact id="10043f80" answer="-1" -->
   A forward path $G = \dfrac{8}{s+3}$ sits in a **positive**-feedback loop with $H = 0.25$. Where is the closed-loop pole?

   <details><summary>Answer</summary>

   Denominator $s + 3 - 8 \times 0.25 = s + 1$, so the pole is at $\mathbf{-1}$ — moved toward the axis from the open-loop $-3$, as positive feedback does.

   </details>

5. <!-- q: mcq id="48b961a5" -->
   A take-off point copies a signal of 10 V to a side branch. What value does the branch carry?

   - [ ] 5 V, because the signal is shared between the main path and the branch
   - [x] 10 V, unchanged: a take-off copies information, it does not divide it
   - [ ] 10 V divided by whatever block follows
   - [ ] 0 V until the main path finishes

   <details><summary>Answer</summary>

   10 V. Every branch of a take-off point carries the full signal (think of it like this, above, and [[control-theory/05-modelling-3|lesson 05]]'s loading caveat for when the copy is _not_ free).

   </details>

## Before moving on
<!-- bite: 6e4523aa-2f63-47ed-9305-801fbf74000b -->

You can name a loop's parts and combine blocks three ways. **Next:** [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]], for diagrams with several loops.

## Related
<!-- bite: 12b240ff-996d-4df3-94b6-91ba7349c4f8 -->

- Previous: [[control-theory/12-modelling-10|12 — Modelling 10: Fluid Systems]] — the tank and thermal lags that now become blocks like any other.
- [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]]: the loop's parts in words.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: eb240814-c301-4737-8c3c-c1b1adc25715 -->

**Level:** Intermediate. **Covers:** block diagram elements, feedback-system terms, series, parallel and feedback connections, canonical form, loop gain, the characteristic equation, and the cruise control as a loop.

**Where it sits:** lesson 13 of 122, part 1 of 3 on block diagrams.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 3 (sections 4 and 5); `[reference]` for the cruise-control example. Diagrams from `scripts/diagrams/control_theory.py`.
