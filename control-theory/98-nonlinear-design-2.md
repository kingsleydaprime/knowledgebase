---
id: 310ac35b-8037-4f8f-adc0-dfe202a2985f
---

# Nonlinear Design 2: Feedback Linearisation, Sliding Mode and Adaptive Control

Gain scheduling works around a nonlinearity. What if you could cancel it, overpower it, or learn it instead — and what does each choice cost? When gain scheduling isn't enough, four methods design directly for the nonlinearity, each with a stability proof and a price.

## Before you start
<!-- bite: ec11a90c-741b-481d-84b3-b6b3ba3be3c0 -->

You should have read [[control-theory/97-nonlinear-design-1|97 — Nonlinear Design 1: Describing Functions and Gain Scheduling]] and [[control-theory/91-lyapunov-stability-2|91 — Lyapunov Stability 2: The Direct Method]].

After this lesson you will be able to:

1. design a feedback-linearising controller for a simple plant, and name its risks;
2. design a sliding surface and explain chattering and its fix;
3. describe backstepping and adaptive control, and when each is used;
4. choose among the nonlinear methods for a given problem.

## Terms used in nonlinear design 2
<!-- bite: 34fdd690-0a53-4f9a-b601-a919652a3f93 -->

1. **Feedback linearisation**: This is also known as **computed-torque control** for robot arms. It chooses the input to cancel the plant's nonlinear terms exactly, leaving a linear system to control by linear methods.
2. **Sliding surface**: This is a chosen hypersurface $s(x) = 0$ (for a double integrator, $s = x_2 + \lambda x_1$) on which the motion is the desired first-order decay. **Sliding-mode control** switches the input hard to reach the surface and stay on it.
3. **Chattering**: This is the rapid buzzing of the switching input across the surface in real hardware. The standard fix is a **boundary layer**: replace $\mathrm{sign}(s)$ by a saturation linear inside a thin band $|s| < \phi$.

## More terms used in nonlinear design 2
<!-- bite: 5a449276-ed72-454b-a582-1792081aaef2 -->

4. **Backstepping**: This is a recursive Lyapunov design for plants in **strict-feedback (chain) form**. Each state is stabilised in turn, treating the next state as a virtual control, until the real input closes the chain.
5. **Adaptive control**: This is also known as **model reference adaptive control (MRAC)** in one form. It estimates unknown or drifting plant parameters online and updates the controller as it goes; honest estimates need **persistent excitation** — sufficiently rich signals.

## What this lesson covers
<!-- bite: d10664a4-6e4d-45b2-b8f5-4ba6a32af4c7 -->

Lesson 97's tools work around the nonlinearity: approximate it, or switch between linear designs. This lesson's tools face it head-on. Each comes with a proof of stability built on lessons 90 to 93, and each has a practical price. Keep the pendulum in mind, now with a motor torque $u$ at the pivot:

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = -10\sin x_1 + u$$

## Seeing the pendulum with a motor
<!-- bite: 6e963631-bf49-409c-8785-32113cf4ad68 -->

![The pendulum with a motor at the pivot, gravity pulling back with -10 sin x1 and the motor adding torque u, where the holding torque 10 sin x1 is 4.79 at 0.5 rad, 10 at pi/2 and back to 0 at the top, while the linear model 10 x1 is badly wrong beyond about 0.5 rad.](images/sweep-pendulum-motor.svg)

The running example. Gravity pulls the pendulum back with $-10\sin x_1$, and the motor at the pivot adds a torque $u$. On the right is the torque needed just to hold it still at each angle, $u = 10\sin x_1$. That's 4.79 at 0.5 rad, the full 10 at $\pi/2$, and back to 0 at the top.

The grey line is the linear model's answer, $10x_1$. It's fine up to about 0.5 rad and badly wrong beyond. Every method in this lesson deals with the purple curve itself.

## Think of it like this
<!-- bite: f7801805-a21b-47ce-a15d-553da40f78be -->

You're carrying a tray on a ship that rolls. You could **cancel** the roll exactly by tilting your hands opposite to it (feedback linearisation): perfect if you know the roll exactly. You could just **grip hard and force** the tray level whatever happens (sliding mode): crude, robust, and tiring. Or you could **learn** the ship's rhythm as you walk and adjust (adaptive control).

**Where the analogy stops working.** You'd blend all three without thinking. A controller must commit to one structure, and each one's weakness (wrong model, chattering, slow learning) shows up in a different way.

## Feedback linearisation
<!-- bite: b965bcd9-9181-45c1-90c5-25fdcec339b3 -->

Cancel the nonlinearity with the input itself. For the pendulum, choose

$$u = 10\sin x_1 + v$$

The $\sin$ terms cancel exactly, leaving $\dot{x}_1 = x_2$, $\dot{x}_2 = v$: a linear double integrator. Now control it linearly with $v = -k_1x_1 - k_2x_2$, giving the characteristic polynomial $s^2 + k_2s + k_1$. For both poles at $-4$, $s^2 + 8s + 16$: $k_1 = 16$, $k_2 = 8$. The pendulum now behaves like a linear system at **every** angle, not just near the bottom.

In general, for $\dot{x} = f(x) + g(x)u$, choose $u = (-f(x) + v)/g(x)$, leaving $\dot{x} = v$. For robot arms this is **computed-torque control**, and it works well because rigid-body dynamics are known precisely. → [[robotics/11-robot-control|Robot control]]

## Seeing gravity cancelled
<!-- bite: d56228a0-ebbf-49fd-832c-36ade089a6d3 -->

![The pendulum from 2.5 rad with target poles both at -4, where purple u = 10 sin x1 - 16 x1 - 8 x2 cancels gravity exactly and follows the target 2.5(1 + 4t)e^(-4t) (dots), while orange u = -6 x1 - 8 x2, correct only on the linearised model, lags the target by up to 0.50 rad.](images/sweep-feedback-lin.svg)

Both controllers aim for poles at $-4$, starting from 2.5 rad, far from the bottom. The feedback-linearising one (purple) cancels $10\sin x_1$ exactly, so the angle follows the target $2.5(1 + 4t)e^{-4t}$ (dots) exactly, even from this far out.

The orange one, $u = -6x_1 - 8x_2$, puts the poles at $-4$ on the linearised model, where gravity is $-10x_1$. At 2.5 rad, gravity's real pull is much weaker than $10x_1$, so the response is slower and lags the target by up to 0.50 rad.

## Feedback linearisation: the risks
<!-- bite: def81d08-b33f-4425-be22-cc42d7647671 -->

1. **It needs an exact model.** You're cancelling terms; any cancellation error goes straight into the response. If the real pendulum's $g/L$ is 11, not 10, a $\sin x_1$ term survives.
2. **It can demand large effort**, and it may cancel *helpful* natural behaviour (like damping), wasting effort fighting it.
3. **Watch the hidden dynamics.** When only some states are linearised, the remaining **zero dynamics** must be stable by themselves: the nonlinear cousin of lesson 04's right-half-plane zero.

## Sliding mode control
<!-- bite: 82236548-ffb4-46f0-b7c4-633e1e0c1bfc -->

Choose a **sliding surface** $s(x) = 0$ on which the motion is what you want, then switch the input hard to drive the state onto it and hold it there. For a double integrator $\ddot{x} = u + d$, with $d$ an unknown but bounded disturbance:

$$s = x_2 + \lambda x_1, \qquad u = -\lambda x_2 - k\,\text{sign}(s)$$

On the surface, $s = 0$ means $\dot{x}_1 = -\lambda x_1$: the position decays like $e^{-\lambda t}$ whatever the disturbance. To reach the surface, check with $V = \tfrac12s^2$: $\dot{V} = s\dot{s} = s(d - k\,\text{sign}(s)) \le |s|(|d| - k)$, which is negative whenever $k > |d|$. So with enough switching gain, the state reaches the surface in finite time and stays.

That's the attraction: **provable robustness** to model error and disturbances that enter with the input, which is rare in nonlinear control. With $\lambda = 2$, the position then decays with time constant 0.5 s.

## Seeing the state slide
<!-- bite: 2e1e4805-6583-4a19-a6a8-7be3737a4743 -->

![Sliding mode on a double integrator with disturbance 0.5 sin 2t, lambda = 2 and k = 1, where from (1, 1) the state is driven onto the line s = x2 + 2x1 = 0 (reached at 3.01 s) and slides along it into the origin, and once on the line the position follows x(t_hit) e^(-2(t - t_hit)) (dots) whatever the disturbance does.](images/sweep-sliding-mode.svg)

The double integrator with an unknown disturbance $0.5\sin 2t$, $\lambda = 2$ and $k = 1$. On the left, the state starts at $(1, 1)$. The switching input drives it onto the green line $s = 0$, reaching it at 3.01 s, well inside the guaranteed $|s_0|/(k - 0.5) = 6$ s. From there it slides along the line into the origin.

On the right is the position. After it reaches the line, it follows $e^{-2(t - t_{hit})}$ (dots) exactly. The disturbance is still pushing, but on the surface it has no effect.

## Sliding mode: chattering
<!-- bite: b590aa2b-37ea-4f00-9010-36f693c9ff9a -->

The catch is **chattering**. The ideal switch flips infinitely fast; a real one flips as fast as the hardware allows, buzzing back and forth across the surface. That wears actuators and excites modes nobody modelled.

The standard fix is a **boundary layer**: replace $\text{sign}(s)$ by a saturation that is linear in a thin band $|s| < \phi$. Inside the band the control is smooth; you trade exact convergence for a small band of error. Sliding mode is common in power electronics, where switching is what the hardware does anyway.

## Backstepping
<!-- bite: d4fe9cb4-83e7-48d2-bf2e-b02273fb082e -->

A recursive design for plants in a chain, where each state drives the next (**strict-feedback form**), like $\dot{x}_1 = f_1(x_1) + x_2$, $\dot{x}_2 = f_2(x_1, x_2) + u$:

1. Treat $x_2$ as if it were a control for the first equation, and choose the value it *should* have to stabilise $x_1$, with a Lyapunov function $V_1$.
2. Define the error between $x_2$ and that desired value, add its square to get $V_2$, and choose $u$ to make $\dot{V}_2$ negative.
3. Repeat for longer chains.

It's systematic and comes with a Lyapunov proof (lessons 91 and 92), but the control laws grow complicated fast, and it depends on the model's structure.

## Adaptive control
<!-- bite: 48f5d2cd-df57-4aba-9b88-13b1f9409c11 -->

When the plant's numbers are unknown or drift, **estimate them online and update the controller as you go**:

1. **Model reference adaptive control (MRAC)**: adjust the gains so the plant behaves like a chosen reference model.
2. **Self-tuning regulators**: identify the plant model continuously (lesson 10), and redesign the controller from it.

## Adaptive control: the caveats
<!-- bite: 97077a35-ec6d-45bb-8468-e0a1321ae58e -->

Caveats worth taking seriously:

1. **Persistent excitation.** The estimates stay honest only if the signals are rich enough. In a quiet steady state they can drift.
2. **Delicate proofs.** Stability guarantees need care, and unmodelled dynamics can break them.
3. **Real accidents.** The X-15 rocket plane crash in 1967 involved an adaptive flight controller, and the field's reputation for fragility is earned.

Use it where parameters genuinely change a lot and you can't schedule on a measured variable.

## Choosing a method
<!-- bite: 7e7134c3-3b4f-46e1-8117-1c95f2139de9 -->

1. **Smooth nonlinearity, measurable operating point**: gain scheduling first (lesson 97).
2. **Accurate model, like a rigid robot**: feedback linearisation (computed torque).
3. **Uncertain model or strong disturbances, actuator that tolerates switching**: sliding mode with a boundary layer.
4. **A chain structure and a need for a proof**: backstepping.
5. **Parameters that change a lot and can't be scheduled**: adaptive, carefully.
6. **Constraints that bind**: MPC (lesson 79), not nonlinear theory.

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

## Check your understanding
<!-- bite: bfc6a169-5175-4d86-a108-592c116a1883 -->

Try each one before you open the answer.

1. <!-- q: gap id="7f3b2e60" answers="9;6" -->
   After feedback linearisation the pendulum is $\ddot{x}_1 = v$. With $v = -k_1x_1 - k_2x_2$, both poles at $-3$ need $k_1 = $ ___ and $k_2 = $ ___.

   <details><summary>Answer</summary>

   $(s + 3)^2 = s^2 + 6s + 9$, so $k_1 = 9$ and $k_2 = 6$.

   </details>

2. <!-- q: mcq id="c41d8a57" -->
   For $\dot{x} = x^2 + u$, which control makes the closed loop $\dot{x} = -2x$?

   - [x] $u = -x^2 - 2x$
   - [ ] $u = x^2 - 2x$
   - [ ] $u = -2x$
   - [ ] $u = -x^2$

   <details><summary>Answer</summary>

   $\dot{x} = x^2 - x^2 - 2x = -2x$. The first term cancels the nonlinearity.

   </details>

3. <!-- q: exact id="0e8a6f24" answer="0.25" accept="1/4" -->
   A sliding surface is $s = x_2 + 4x_1$. On the surface, the position decays like $e^{-4t}$. What is its time constant, in seconds?

   <details><summary>Answer</summary>

   $1/4 = 0.25$ s.

   </details>

4. <!-- q: mcq id="9b6e1d03" -->
   A sliding-mode motor drive buzzes loudly. What is the standard fix?

   - [ ] Raise the switching gain $k$
   - [x] Replace the sign function with a saturation over a thin boundary layer
   - [ ] Remove the sliding surface
   - [ ] Switch to feedback linearisation

   <details><summary>Answer</summary>

   A boundary layer smooths the control near the surface, trading a small error band for no chattering.

   </details>

5. <!-- q: open id="38c7e5a1" -->
   Why does feedback linearisation work well for industrial robot arms but poorly for, say, a chemical reactor?

   <details><summary>Answer</summary>

   It cancels the nonlinear terms exactly, so it needs an accurate model. A rigid robot's dynamics follow from known masses and lengths and are modelled precisely; a reactor's kinetics are uncertain and drift, so the cancellation would leave large errors.

   </details>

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
<!-- bite: eb2afd3a-9726-4491-a5f6-66a0a3cb89f3 -->

You can design feedback-linearising and sliding-mode controllers, and describe backstepping and adaptive control. **Next:** [[control-theory/99-where-control-is-going|99 — Where Control Is Going]], the last lesson.

## Related
<!-- bite: 5fd84a3f-34bb-488b-80e8-b60fc597386f -->

- Previous: [[control-theory/97-nonlinear-design-1|97 — Nonlinear Design 1: Describing Functions and Gain Scheduling]] — the workaround-first methods this lesson goes beyond.
- [[robotics/11-robot-control|Robot control]]: computed torque in practice.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 7ab7b268-75bc-4aa3-8867-fd42e0242e1b -->

**Level:** Advanced. **Covers:** feedback linearisation and its risks, sliding mode control with a reaching proof, chattering and the boundary layer, backstepping, adaptive control, and choosing a method.

**Where it sits:** lesson 98 of 105, part 2 of 2 on nonlinear design.

**Source:** `[reference]`, assembled from standard control texts.
