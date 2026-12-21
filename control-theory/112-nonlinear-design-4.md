---
id: 5d410172-8a75-4ba7-8436-172b91158f35
---

# Nonlinear Design 4: Feedback Linearisation and Sliding Mode, Worked

**Feedback linearisation cancels a nonlinearity with its exact opposite; sliding mode overpowers it by switching hard about a chosen surface.**

## Before you start
<!-- bite: 670b24b2-18f4-492d-95a5-d2257b5a6ba1 -->

You should have read [[control-theory/111-nonlinear-design-3|111 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]], which covered cancelling, overpowering or learning a nonlinearity. This lesson carries straight on from it.

## What feedback linearisation and sliding mode are
<!-- bite: 85f28945-68ec-44b6-8dbd-e52c93f61592 -->

Nonlinear Design 3 cancelled, overpowered and learned nonlinearities. What happens when you cancel one with the wrong number, and how big is sliding mode's switching?

## Worked example 1: cancelling a fresh pendulum coefficient
<!-- bite: 6b412052-f613-4557-b245-5739061ca1ad -->

**Formula.** $u = \text{(nonlinearity)} + v$ cancels it, leaving $\ddot{x}_1 = v$; then $v = -k_1x_1 - k_2x_2$ with $s^2 + k_2s + k_1$ the target polynomial.

**Knowns:** $\dot{x}_1 = x_2$, $\dot{x}_2 = -6\sin x_1 + u$; both poles wanted at $-2$.

**Want:** $k_1$, $k_2$, the full $u$, and $u$ at $(1, 0)$ $= ?$

## Worked example 1 continued: u = 6 sin x1 − 4 x1 − 2 x2
<!-- bite: 4da1066f-dd2b-48c9-ba31-bf8a8546966f -->

**Put in the values:** $(s+2)^2 = s^2 + 4s + 4$, so $k_1 = \mathbf{4}$, $k_2 = \mathbf{2}$ and $u = 6\sin x_1 - 4x_1 - 2x_2$. At $(x_1, x_2) = (1, 0)$: $u = 6\sin 1 - 4 = 5.048 - 4 = \mathbf{1.05}$. At $(\pi/2, 1)$ it would be $6 - 2\pi - 2 = -2.28$. The $6\sin x_1$ part is pure cancellation; the rest is ordinary linear control of the double integrator it leaves behind.

![Control effort against angle: the gravity-cancelling part 6 sin x1 in grey and the total feedback-linearising control at zero velocity in purple, with u equals 1.05 at x1 equals 1 marked.](images/ct-w34-65-fl-effort.svg)

## Worked example 2: what a wrong coefficient leaves behind
<!-- bite: 82fd41a2-1926-4892-87af-79866bcdff1f -->

**Formula.** If the true coefficient is $6 + \Delta$ but the controller cancels only 6, the residual acceleration is $-\Delta\sin x_1$ added to the designed $v$.

**Knowns:** true pendulum $-7\sin x_1 + u$; controller from worked example 1 (assumes 6).

**Want:** the residual term and its value at $x_1 = 1$ $= ?$

## Worked example 2 continued: a whole sin x1 survives
<!-- bite: b59d4eba-79c6-4e93-a3c3-e7b38b5c22d4 -->

**Put in the values:** the closed loop is really $\ddot{x}_1 = v - \sin x_1$ — a full $\sin x_1$ of uncancelled nonlinearity (the $\Delta = 1$ error). At $x_1 = 1$ that is an unwanted acceleration of $\mathbf{0.84}$ against a designed $v$ of $-4$ at that point: a 21% disturbance, from a one-unit (17%) coefficient error. This is the risks bite's first point with numbers on it: cancellation converts modelling error directly into loop disturbance.

![The surviving residual acceleration sin x1 against angle for a coefficient error of 1, valued 0.84 at x1 equals 1.](images/ct-w34-65-model-error.svg)

## Worked example 3: sliding-mode numbers with a boundary layer
<!-- bite: 3789a1ba-1cf9-40c6-a157-aae7c5a7b3f3 -->

**Formula.** Surface $s = x_2 + \lambda x_1$; reaching bound $|s_0|/(k - |d|_{max})$ for $\ddot{x} = u + d$ with $u = -\lambda x_2 - k\,\mathrm{sign}(s)$; on-surface decay $e^{-\lambda t}$.

**Knowns:** $\lambda = 3$, $k = 3$, disturbance bound $|d| \le 1.5$, start $(1, -1)$; boundary layer $\phi = 0.2$.

**Want:** $s_0$, the reaching-time bound, the on-surface time constant, and the switching term at $s = 0.1$ $= ?$

## Worked example 3 continued: inside 1.33 s, smoothed at the surface
<!-- bite: 26bbed33-70dd-4ca8-95bd-53685f27ce52 -->

**Put in the values:** $s_0 = -1 + 3(1) = \mathbf{2}$, so the guaranteed reaching time is $2/(3 - 1.5) = \mathbf{1.33}$ **s** (simulation with $d = 1.5\sin 2t$ reaches the surface at about 1.03 s). On the surface the position decays like $e^{-3t}$: time constant $\mathbf{0.33}$ **s**, whatever $d$ does. Inside the boundary layer the sign is replaced by saturation $s/\phi$: at $s = 0.1$ the switching term is $-3 \times (0.1/0.2) = \mathbf{-1.5}$ instead of $-3$ — half strength, smoothly applied, which is precisely the chattering trade.

![The state path from (1, -1) driven onto the green sliding surface s equals x2 plus 3 x1 and then along it to the origin.](images/ct-w34-65-sliding-fresh.svg)

## Common pitfalls
<!-- bite: 0e3e2404-13ae-4ef8-9938-c57cb08fb438 -->

1. **Feedback linearising with a rough model.** The cancellation leaves the errors in.
2. **Using a pure sign function in sliding mode.** Use a boundary layer.
3. **Adaptive control without excitation.** Estimates drift when nothing is happening.
4. **Reaching for these first.** Try gain scheduling first.

## Common pitfalls continued: division and gains
<!-- bite: 526a2bdb-2e86-430b-8622-bb425e5530db -->

5. **Dividing by a vanishing $g(x)$.** Feedback linearisation $u = (-f(x) + v)/g(x)$ demands unbounded effort where $g(x) \to 0$; check the input coefficient never approaches zero on the operating region.
6. **Choosing $k \le |d|_{max}$ in sliding mode.** The reaching proof needs $\dot{V} \le |s|(|d| - k) < 0$: with switching gain at or below the disturbance bound, the state may never reach the surface at all.

## Limits: four methods, four prices
<!-- bite: d4e40cb1-2ec9-4804-a849-d2ec66da0e85 -->

- **Feedback linearisation spends model accuracy.** Worked example 2 prices a 17% coefficient error as a 21% loop disturbance; with saturation, the demanded $u$ may not even be deliverable.
- **Sliding mode spends actuator smoothness.** The boundary layer trades exact convergence for a residual error band of order $\phi$; unmodelled flexible modes can still be excited by the switching.
- **Backstepping spends simplicity.** Laws grow combinatorially with chain length, and the structure (strict-feedback form) must really be the plant's.
- **Adaptive control spends excitation.** Quiet operation starves the estimator; proofs are delicate and unmodelled dynamics can break them — the caveats bite's warning stands.

## Check your understanding: worked problems
<!-- bite: 1b842969-0d68-46ad-9760-7ff1efc9d547 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="afc49526" answer="-14" -->
   For $\dot{x} = x^3 + u$, which $u$ makes the closed loop $\dot{x} = -3x$, and what is $u$ at $x = 2$?

   <details><summary>Answer</summary>

   $u = -x^3 - 3x$; at $x = 2$: $-8 - 6 = \mathbf{-14}$.

   </details>

2. <!-- q: exact id="4cc67f2a" answer="25" -->
   After feedback linearisation, $v = -k_1x_1 - k_2x_2$ should place both poles at $-5$. What is $k_1$?

   <details><summary>Answer</summary>

   $(s+5)^2 = s^2 + 10s + 25$, so $k_1 = \mathbf{25}$ (and $k_2 = 10$).

   </details>

3. <!-- q: exact id="071ac935" answer="0.2" -->
   A sliding surface is $s = x_2 + 5x_1$. What is the on-surface decay time constant, in seconds?

   <details><summary>Answer</summary>

   $1/5 = \mathbf{0.2}$ s.

   </details>

4. <!-- q: sketch id="0e52f873" -->
   Sketch the sliding surface $s = x_2 + 3x_1 = 0$ in the $(x_1, x_2)$ plane and the path of the state from $(1, -1)$ under switching gain $k = 3$.

   <details><summary>Answer</summary>

   ![Answer sketch: the state driven from (1, -1) onto the green surface line and then sliding along it into the origin.](images/ct-w34-65-sliding-fresh.svg)

   What to check:
   - The surface is the line $x_2 = -3x_1$ through the origin.
   - The path reaches it (here near $(0.2, -0.6)$) inside the bound $|s_0|/(k - |d|_{max})$.
   - From the surface it slides straight into the origin like $e^{-3t}$.

   </details>

## Before moving on
<!-- bite: 79e551bb-4412-44f8-8030-d05c748f2a08 -->

You can design feedback-linearising and sliding-mode controllers, and describe backstepping and adaptive control. **Next:** [[control-theory/113-where-control-is-going|113 — Where Control Is Going]], the last lesson.

**Optional detour:** [[control-theory/112a-adaptive-control-mrac-and-self-tuning-regulators|112a — Optional: Adaptive Control: MRAC and Self-Tuning Regulators]] works MRAC and self-tuning regulators through with numbers.

## Related
<!-- bite: b536eb80-4199-468f-a816-2775e3024648 -->

- Previous: [[control-theory/111-nonlinear-design-3|111 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]] — cancelling, overpowering or learning a nonlinearity.
- [[robotics/11-robot-control|Robot control]]: computed torque in practice.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 9c6b0b38-6272-4c07-90a9-6738a00e7448 -->

**Level:** Advanced. **Covers:** Cancelling a pendulum coefficient, what a wrong coefficient leaves, and sliding-mode numbers with a boundary layer.

**Where it sits:** lesson 112 of 119, part 4 of 4 on nonlinear design.

**Source:** `[reference]`, assembled from standard control texts.
