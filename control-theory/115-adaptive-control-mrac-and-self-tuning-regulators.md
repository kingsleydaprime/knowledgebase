---
id: d63874a7-a227-4921-b293-16bb047b27b0
---

# Adaptive Control: MRAC and Self-Tuning Regulators

[[control-theory/113-nonlinear-design-3|Lesson 113]] named adaptive control in one bite. How does a controller actually retune itself while it runs, and why does it need to estimate the plant to do it?

## Before you start
<!-- bite: 47be307f-649e-41e0-977e-2bfa609c2b2c -->

You should have read [[control-theory/113-nonlinear-design-3|113 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]], [[control-theory/114-nonlinear-design-4|114 — Nonlinear Design 4: Feedback Linearisation and Sliding Mode, Worked]] and [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]. Least squares fitting is recapped here; system identification is in [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]].

After this lesson you will be able to:

1. explain why a fixed controller fails when plant parameters are unknown or drift, and why estimation fixes it;
2. draw the MRAC loop and use the MIT rule to update a controller gain;
3. estimate a plant gain by least squares, update it recursively, and set a self-tuning controller from it;
4. choose between gain scheduling, MRAC and a self-tuning regulator.

## What adaptive control is
<!-- bite: 467a3d27-7a6b-4a59-b933-6c78be61de29 -->

**Adaptive control is a controller that changes its own settings while it runs, to keep up with a plant whose numbers are unknown or changing.** A fixed controller is tuned for one plant. When the load, ageing or operating point changes the plant's gain, the same settings give a slower, more oscillatory or even unstable loop.

**Why parameter estimation is needed:** the controller can only retune itself correctly if it knows what the plant is now. So an adaptive controller either estimates the plant's parameters directly (a self-tuning regulator) or adjusts its gains until the plant's behaviour matches a model (MRAC), which estimates them implicitly.

## Think of it like this
<!-- bite: 2ac33bfd-4efd-4a56-9e79-af27537e0b22 -->

You drive a car you know, then borrow a heavy van. For the first minute you brake too late and turn too little. Then you notice how the van responds and adjust how hard you press. You're estimating the van's "gain" from what you see, and retuning yourself.

**Where the picture stops matching.** You adapt with judgement. An adaptive controller follows a fixed formula, and if the signals are dull (a long, straight, empty road) it has nothing to learn from and its estimates can wander. That is the "persistent excitation" caveat in [[control-theory/113-nonlinear-design-3|lesson 113]].

## Terms used in adaptive control
<!-- bite: 1f9a46f0-e05d-4cc4-8bbb-5a9a3e9313ea -->

1. **Gain scheduling**: switching or blending pre-tuned controllers by a measured variable ([[control-theory/111-nonlinear-design-1|lesson 111]]). It adapts, but only to changes you can measure in advance.
2. **Reference model**: a model of how you *want* the closed loop to behave, run alongside the plant.
3. **MRAC (model reference adaptive control)**: adjusting controller gains until the plant's output follows the reference model's output.
4. **Adaptation gain $\gamma$**: how fast the gains change. Bigger is faster, and riskier.
5. **MIT rule**: the gradient update $\dfrac{d\theta}{dt} = -\gamma\, e\, \dfrac{\partial e}{\partial \theta}$, which reduces $\tfrac{1}{2}e^2$.
6. **Self-tuning regulator (STR)**: estimate the plant's parameters on line (usually by recursive least squares), then redesign the controller from the estimates at every step.
7. **Certainty equivalence**: using the current estimates as if they were the true values when redesigning.

## The MRAC loop
<!-- bite: d82f598e-c378-45f8-9ed0-560b6b8c1fbd -->

The command $u_c$ goes to both the plant (through the controller gain $\theta$) and the reference model. The error $e = y - y_m$ tells the adjustment law which way to move $\theta$.

For a plant $kG(s)$ with unknown $k$ and a model $k_0 G(s)$, the controller $u = \theta u_c$ gives $e = (k\theta - k_0) G u_c$. The error is zero for every command when $\theta = \theta^* = \dfrac{k_0}{k}$, the **ideal gain**.

![The MRAC loop: the command uc feeds the controller theta and the plant k G(s), and in parallel the reference model k0 G(s). The difference e = y minus ym, with ym, feeds an adjust-theta block whose output retunes the controller.](images/ct-65a-mrac.svg)

## The MIT rule on one page
<!-- bite: 09e21dbb-ab50-4a77-b5e4-cdd6c29f27eb -->

1. **Pick a cost:** $J = \tfrac{1}{2}e^2$.
2. **Move against its slope:** $\dfrac{d\theta}{dt} = -\gamma \dfrac{\partial J}{\partial \theta} = -\gamma\, e\, \dfrac{\partial e}{\partial \theta}$.
3. **For the gain loop above:** $\dfrac{\partial e}{\partial \theta} = kGu_c = \dfrac{k}{k_0}\,y_m$. The unknown $\dfrac{k}{k_0}$ is folded into $\gamma$, giving $\dfrac{d\theta}{dt} = -\gamma\, e\, y_m$.
4. **In steps of $\Delta t$:** $\Delta\theta = -\gamma\, e\, y_m\, \Delta t$.

**Traps:** a positive $e$ (output too big) must lower $\theta$; too large a $\gamma$ makes the MIT rule itself unstable, so practical designs use a Lyapunov-based law with a stability guarantee.

## Worked example 1: the ideal gain for three plants
<!-- bite: 2a3da166-02cb-46e0-bf34-ee51bda47c72 -->

**Formula.** $\theta^* = \dfrac{k_0}{k}$.

**What we know:** the reference model has gain $k_0 = 2$. The plant's gain $k$ may be $4$, $0.5$ or $2$.

**What we want:** $\theta^* = ?$ for each.

**Put in the values.**

| Plant gain $k$ | $\theta^* = 2/k$ |
|---|---|
| $4$ | $\mathbf{0.5}$ |
| $0.5$ | $\mathbf{4}$ |
| $2$ | $\mathbf{1}$ |

A plant twice as strong needs half the controller gain. A fixed $\theta = 1$ is right only when $k = 2$; that is why the controller must adapt.

## Seeing worked example 1
<!-- bite: 26ec51e1-5130-46a0-9089-869a3f4974bc -->

![The curve theta star = 2 over k against the plant gain k, with the three cases marked: k = 0.5 gives 4, k = 2 gives 1, k = 4 gives 0.5.](images/ct-65a-we1-ideal.svg)

## Worked example 2: one MIT-rule step by hand
<!-- bite: 15bfd5a1-8128-4ecb-9467-7cf319302fe6 -->

**Formula.** $\Delta\theta = -\gamma\, e\, y_m\, \Delta t$.

**What we know:** $\gamma = 0.5$, the error now is $e = 0.3$ (the plant's output is above the model's), the model output is $y_m = 1.2$, and the update runs every $\Delta t = 0.1$ s.

**What we want:** $\Delta\theta = ?$

**Put in the values:** $\Delta\theta = -0.5 \times 0.3 \times 1.2 \times 0.1 = \mathbf{-0.018}$.

The output is too big, so the gain goes down, as it should. Flip the sign of $e$ and the gain goes up.

## Seeing worked example 2
<!-- bite: 2b4a188c-28d6-46d0-862c-f60b2df2898f -->

![The MIT rule's rate against the error, a straight line of slope -0.6 through the origin. At e = 0.3 the rate is -0.18.](images/ct-65a-we2-mit.svg)

## Your turn: an MIT-rule step
<!-- bite: 3a9ef16a-004c-4ca3-a56b-03f1102ca42d -->

$\gamma = 0.4$, $e = -0.5$, $y_m = 2$, $\Delta t = 0.05$ s. Find $\Delta\theta$, and say whether the output was too big or too small.

<details><summary>Check</summary>

$\Delta\theta = -0.4 \times (-0.5) \times 2 \times 0.05 = \mathbf{+0.02}$. The error is negative, so the output was too small, and the gain rises.

</details>

## Worked example 3: watching the gain converge
<!-- bite: 74eaf27e-75c6-419c-95fa-e0d3da33bef3 -->

**What we know:** a static plant $y = k u$ with $k = 4$ (unknown to the controller), a model $y_m = k_0 u_c$ with $k_0 = 2$, a constant command $u_c = 1$, $\gamma = 0.25$, and a starting gain $\theta(0) = 1$.

**What we want:** $\theta(t) = ?$, and $\theta$ and $e$ at $t = 1$ s.

**Rearrange.** Here $y_m = 2$ and $e = 4\theta - 2$, so the MIT rule gives $\dfrac{d\theta}{dt} = -0.25 \times (4\theta - 2) \times 2 = -2(\theta - 0.5)$. That is a first-order decay towards $\theta^* = 0.5$ with rate $\gamma k k_0 = 2$:

$$\theta(t) = 0.5 + 0.5\,e^{-2t}$$

## Worked example 3 continued: the numbers at one second
<!-- bite: db70fa0f-aa5e-4a1f-a30a-9135a9b27e25 -->

**Put in the values.** At $t = 1$: $\theta(1) = 0.5 + 0.5e^{-2} = \mathbf{0.568}$, and $e(1) = 4 \times 0.568 - 2 = \mathbf{0.271}$, down from $2$ at the start. The time constant is $\dfrac{1}{\gamma k k_0} = 0.5$ s.

Note what sets the speed: $\gamma$, but also the unknown $k$. A plant with a different gain adapts at a different rate, one reason tuning $\gamma$ is delicate.

![Theta falling from 1 towards the dashed line at 0.5, and the error falling from 2 towards 0, both with time constant 0.5 s. At t = 1, theta is 0.568 and the error is 0.271.](images/ct-65a-we3-converge.svg)

## Worked example 4: a self-tuning regulator's estimate
<!-- bite: c22e7625-a882-454b-98cb-da236e55ea7e -->

**Formula.** For $y = b\,u$, least squares gives $\hat b = \dfrac{\sum u y}{\sum u^2}$. Recursively, with $P = \dfrac{1}{\sum u^2}$: $K = \dfrac{P u}{1 + u^2 P}$ and $\hat b_{\text{new}} = \hat b + K\,(y - u\hat b)$.

**What we know:** three samples $(u, y) = (1, 2.1), (2, 3.9), (3, 6.2)$, then a fourth, $(4, 8.1)$. The desired loop gain is $2$.

**What we want:** $\hat b$ after three samples, after the fourth, and the controller gain $\theta = ?$

**Three samples.** $\sum uy = 2.1 + 7.8 + 18.6 = 28.5$ and $\sum u^2 = 14$, so $\hat b = \dfrac{28.5}{14} = \mathbf{2.036}$, and $P = \dfrac{1}{14}$.

## Worked example 4 continued: the recursive update and the new gain
<!-- bite: aa84d2b1-4b66-4994-ae17-b0c8af89169f -->

**The fourth sample.** $K = \dfrac{4/14}{1 + 16/14} = 0.1333$. The prediction error is $8.1 - 4 \times 2.036 = -0.043$. So $\hat b = 2.036 + 0.1333 \times (-0.043) = \mathbf{2.030}$: the same as refitting all four ($\dfrac{60.9}{30}$), without storing them.

**Redesign (certainty equivalence).** For loop gain $\hat b\,\theta = 2$: $\theta = \dfrac{2}{2.030} = \mathbf{0.985}$. Each new sample repeats the update and the redesign.

![Four data points with two fitted lines through the origin: dashed grey for the three-sample fit, b = 2.036, and solid blue after the fourth sample at (4, 8.1), b = 2.030.](images/ct-65a-we4-rls.svg)

## Your turn: estimate and retune
<!-- bite: 7b804061-5399-4675-950a-92951d42d4dc -->

Two samples: $(u, y) = (1, 3.2)$ and $(2, 5.8)$. Estimate $b$ by least squares, then find the controller gain for a loop gain of $3$.

<details><summary>Check</summary>

$\sum uy = 3.2 + 11.6 = 14.8$ and $\sum u^2 = 5$, so $\hat b = \mathbf{2.96}$. Then $\theta = \dfrac{3}{2.96} = \mathbf{1.01}$.

</details>

## Choosing: scheduling, MRAC or self-tuning
<!-- bite: 6ebcf346-c6ef-46d6-b106-a988920f55e8 -->

1. **Gain scheduling** when the change follows a variable you can measure (speed, altitude, load). Simple and predictable; tested at every scheduled point.
2. **MRAC** when you can say how the loop *should* behave (a reference model) but not what the plant is. It adapts the gains directly.
3. **Self-tuning regulator** when you want an explicit model of the plant, for monitoring or for a design method that needs one. It estimates, then redesigns.

All three need the same honesty: check the loop at the edges of the plant range ([[control-theory/42-robust-design-with-the-root-locus|lesson 42]]'s idea), and don't adapt faster than the estimates can be trusted.

## Common pitfalls
<!-- bite: 51b1c776-9eac-4e53-814a-f76d8da34aac -->

1. **Getting the sign of the update wrong.** Output too big ($e > 0$) must lower the gain. Check with worked example 2.
2. **Turning up $\gamma$ for speed.** Past a point the MIT rule goes unstable. Speed comes from a good reference model, not a huge $\gamma$.
3. **Adapting on a quiet signal.** With a constant command and no disturbance there is little to learn, and estimates can drift (persistent excitation, [[control-theory/113-nonlinear-design-3|lesson 113]]).
4. **Forgetting that the plant sets the adaptation rate.** In worked example 3 the rate was $\gamma k k_0$: a weaker plant adapts more slowly.
5. **Treating the estimate as the truth.** Certainty equivalence is a working assumption; a bad early estimate gives a bad early controller.

## Check your understanding
<!-- bite: 466a73f0-d26a-4620-9a2c-5443db928c55 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b0f6c3e-8a51-4d0e-9c2b-1f7e4a6d9b10" -->
   Why does an adaptive controller need parameter estimation?

   - [x] Because the plant's parameters are unknown or change, and the controller can only retune correctly if it knows the plant now
   - [ ] Because it has no feedback loop
   - [ ] Because estimation makes the plant linear
   - [ ] Because the reference model is unknown

   <details><summary>Answer</summary>

   A fixed design is right for one set of plant numbers. When load, ageing or operating point change them, the controller must learn the new values, explicitly (self-tuning) or implicitly (MRAC), to stay correct.

   </details>

2. <!-- q: mcq id="c3d8a2e7-4f61-4b9a-8e0d-2a5b7c9e1f34" -->
   In MRAC, what drives the adjustment of the controller gains?

   - [x] The error between the plant's output and the reference model's output
   - [ ] The plant's input alone
   - [ ] A table of gains scheduled on speed
   - [ ] The gain margin

   <details><summary>Answer</summary>

   $e = y - y_m$: the gains move until the plant follows the reference model.

   </details>

3. <!-- q: open id="9e4b1d7a-6c20-4f8e-b3a5-7d2c8f0e6a19" -->
   Explain the difference between MRAC and a self-tuning regulator.

   <details><summary>Answer</summary>

   MRAC compares the plant's output with a reference model's output and adjusts the controller gains directly to shrink the error (for example by the MIT rule); the plant's parameters are never estimated explicitly. A self-tuning regulator estimates the plant's parameters on line, usually by recursive least squares, then redesigns the controller from those estimates at every step, treating them as true (certainty equivalence).

   </details>

## Check your understanding: worked problems
<!-- bite: 92aae636-e7d1-4cee-891c-128180ed7e02 -->

Work each one on paper first, then check.

1. <!-- q: exact id="0a7e5c93-2b4d-4e1f-a8c6-3d9b5f7e2c81" answer="2" -->
   The reference model's gain is $k_0 = 3$ and the plant's gain is $k = 1.5$. What is the ideal controller gain $\theta^*$?

   <details><summary>Answer</summary>

   $\theta^* = \dfrac{k_0}{k} = \dfrac{3}{1.5} = \mathbf{2}$.

   </details>

2. <!-- q: exact id="e6f2a9b4-7c18-4d3e-9b5a-1c8d4e7f0a62" answer="-0.02" -->
   $\gamma = 1$, $e = 0.2$, $y_m = 1$, $\Delta t = 0.1$ s. What is $\Delta\theta$ from the MIT rule?

   <details><summary>Answer</summary>

   $\Delta\theta = -1 \times 0.2 \times 1 \times 0.1 = \mathbf{-0.02}$.

   </details>

3. <!-- q: exact id="4d8c1f6e-9a27-4b5c-8e3f-6a1d9c2b7e05" answer="2.3" -->
   Samples $(u, y) = (2, 5)$ and $(4, 9)$. What is the least-squares estimate of $b$ in $y = bu$?

   <details><summary>Answer</summary>

   $\sum uy = 10 + 36 = 46$ and $\sum u^2 = 20$, so $\hat b = \mathbf{2.3}$.

   </details>

4. <!-- q: exact id="b1e7d3a8-5f42-4c9b-a6e0-8d2f1c5b9e73" answer="1" -->
   In the setup of worked example 3, $\gamma = 0.1$, $k = 5$, $k_0 = 2$ and $u_c = 1$. What is the time constant of the gain's convergence, in seconds?

   <details><summary>Answer</summary>

   The rate is $\gamma k k_0 = 0.1 \times 5 \times 2 = 1$, so the time constant is $\dfrac{1}{1} = \mathbf{1}$ s.

   </details>

## Before moving on
<!-- bite: aadb042e-5ba4-4426-bd66-5d612122c2be -->

You can explain why adaptive control needs estimation, update a gain by the MIT rule, run a least-squares estimate recursively, and choose between scheduling, MRAC and self-tuning. **Next:** [[control-theory/116-where-control-is-going|116 — Where Control Is Going]], the last lesson.

## Related
<!-- bite: bcfb4939-77fa-4eda-bed9-a26eecf21503 -->

- Previous: [[control-theory/114-nonlinear-design-4|114 — Nonlinear Design 4: Feedback Linearisation and Sliding Mode, Worked]], after [[control-theory/113-nonlinear-design-3|113 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]] — adaptive control's caveats.
- [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]: the non-learning way to follow a changing plant.
- [[control-theory/42-robust-design-with-the-root-locus|42 — Robust Design with the Root Locus]]: tolerating a plant range instead of following it.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: e416b3bd-e087-4b8a-baed-70375837d02e -->

**Level:** Advanced. **Covers:** why adaptive control needs parameter estimation, the MRAC loop, the MIT rule and its ideal gain, convergence of a gain under the MIT rule, recursive least squares, the self-tuning regulator and certainty equivalence, and choosing between gain scheduling, MRAC and self-tuning.

**Where it sits:** lesson 115 of 122, after the four nonlinear design lessons.

**Source:** written for the SSG 435 (Control Systems Analysis) adaptive-control question, after K. J. Åström and B. Wittenmark, *Adaptive Control*, chapters 3 and 5 (the MIT rule and self-tuning regulators). Every number is checked in `scripts/diagrams/control_robust.py`.
