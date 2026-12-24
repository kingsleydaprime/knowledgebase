---
id: 8d76bc56-1650-45b3-9235-468b2493c0d0
---

# Modelling 8: Linearisation and System Identification

**Zoom in close enough on a smooth curve and it looks like a straight line.**

## Before you start
<!-- bite: 1fc7c658-7460-4f05-9ce0-abea541ebbd5 -->

You should have read [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]] or at least [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]], and be able to differentiate a function.

After this lesson you will be able to:

1. linearise a nonlinear equation about an operating point;
2. say when a linearised model stops being valid;
3. describe three ways to measure a model, and the traps in each;
4. recognise the standard first- and second-order forms.

## What this lesson covers
<!-- bite: 63fbfb3b-f0f0-4d01-8a0b-c50240901c5f -->

Every modelling lesson so far assumed the plant was linear and that we knew its numbers. Neither is quite true. Real drag isn't a straight line in speed, and some plants are too messy to write down at all. Engineers get a usable transfer function anyway, in two ways: **linearisation** makes a curved plant straight near one operating point, and **identification** measures a model you can't derive.

## Think of it like this
<!-- bite: 3947b1e9-73bd-4899-95ad-2499d24ea02e -->

The Earth is round, but a map of your street can be flat, because over a short distance the curve doesn't show. Linearising is drawing that flat map around the point where the machine usually runs. And when you can't survey the land at all, you walk it and measure: that's identification.

**Where the analogy stops working.** A street map stays useful however long you use it. A linearised model goes wrong as soon as the machine drifts far from its operating point, and an identified model is only as good as the walk you took.

## Linearisation
<!-- bite: f4aeb468-317b-4e3d-a895-32373124a36f -->

Transfer functions need a linear plant, and real plants aren't linear. Real air drag grows with speed squared: say $F_d = 2.5v^2$, which is 1000 N at 20 m/s.

The fix is to look only at small changes around an **operating point**. Near 20 m/s the curve is almost a straight line: its tangent. The slope of the tangent is the derivative, $dF_d/dv = 5v = 100$ N per m/s at 20 m/s. So near 20 m/s the car behaves like a linear plant with $b = 100$.

![Drag force 2.5 v squared against speed, with its tangent line at 20 metres per second, where drag is 1000 newtons and the slope is 100 newtons per metre per second. The tangent matches the curve closely between about 15 and 25 metres per second.](images/ct-linearise-drag.svg)

## Linearisation in general
<!-- bite: edc5d0f2-f43e-4dc4-9394-d9e03bfd0363 -->

The car's tangent line is one case of a general recipe. For $\dot{x} = f(x, u)$, keep the first-order terms of a Taylor series about $(x_0, u_0)$:

$$\delta\dot{x} \approx \left.\frac{\partial f}{\partial x}\right|_0 \delta x + \left.\frac{\partial f}{\partial u}\right|_0 \delta u$$

## Linearisation: the pendulum and the limits
<!-- bite: fafedccb-5250-4db8-9b8a-bd0ca59ef85b -->

The standard textbook example is the pendulum, $\ddot\theta + (g/L)\sin\theta = 0$. Near hanging straight down, $\sin\theta \approx \theta$, giving the linear $\ddot\theta + (g/L)\theta = 0$. It is accurate to about 20°.

Three things to keep in mind:

1. **A linearised model is local.** It holds near the operating point and nowhere else. A drone model linearised at hover doesn't describe a fast dive.
2. **Gain scheduling** is the practical answer: linearise at several points, design a controller for each, and switch between them. → [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]
3. **Some nonlinearities can't be linearised away**: actuator limits, gear play, friction that sticks. Those need the nonlinear methods from [[control-theory/86-nonlinear-systems|lesson 86]] on.

## System identification
<!-- bite: 43aee48c-de52-4235-934a-26f970280bc1 -->

Often you can't derive a model: the plant is too complicated or its numbers are unknown. So you measure one. This is **system identification**.

1. **Step test.** Apply a sudden change, record the output, fit a model. A first-order model with a dead time, $G(s) = Ke^{-\theta s}/(\tau s + 1)$, describes a surprising number of industrial processes with three numbers. [[control-theory/22-time-response-4|Lesson 22]] shows how to read them off.
2. **Frequency sweep.** Inject sine waves of many frequencies and measure how much each is amplified and delayed. This gives the Bode plot directly ([[control-theory/43-frequency-response-1|lesson 43]]). Most informative, but slow.
3. **Least-squares fitting.** Apply a rich, random-looking input, then fit a model numerically. This is what identification software does.

## Identification: the traps
<!-- bite: b7faf748-93c5-4d8d-a5cd-07ab1062afee -->

1. **Excite the frequencies you care about.** A slow ramp tells you nothing about fast behaviour.
2. **Stay in the linear region.** Push too hard and you hit the actuator's limit, and fit a model of the limit.
3. **Check on different data** from the data you fitted, the same discipline as [[machine-learning/05-model-evaluation/index|any model fitting]].
4. **The model only holds over the range you tested.** Beyond it, you're guessing.

## Standard forms
<!-- bite: 76a967da-a106-457d-aaf8-05cb74a6e36d -->

Most plants look like one of two forms, so learn to recognise them on sight.

**First order:**

$$G(s) = \frac{K}{\tau s + 1}$$

$K$ is the DC gain and $\tau$ the **time constant**. The car is first order with $K = 0.02$ and $\tau = 20$ s. Heating, simple circuits and motor speed are too.

**Second order:**

$$G(s) = \frac{K\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$$

$\omega_n$ is the **natural frequency** and $\zeta$ (zeta) the **damping ratio**. Anything with mass and springiness, like the suspension, is second order. These two numbers decide the whole character of the response, which is the next lesson.

## Seeing first order
<!-- bite: 08a3330c-90cf-4281-8bd7-8c94e755169c -->

![The car's speed after a step of 1000 newtons, rising towards 20 metres per second, reaching 63 percent at 20 seconds, 86 percent at 40, 95 percent at 60 and 98 percent at 80.](images/ct-first-order.svg)

First order: the car, $K = 0.02$ and $\tau = 20$ s, after a 1000 N step. $K$ sets where it ends ($0.02 \times 1000 = 20$ m/s). $\tau$ sets how fast: 63% of the way after one $\tau$ (20 s), 95% after three.

## Seeing second order
<!-- bite: e5ad3e8a-073f-46b0-9932-0bba3f8ea254 -->

![Step responses of a second-order system with the same natural frequency and damping ratios 0.2, 0.5, 0.7, 1 and 2: 0.2 rings for a long time, 0.5 overshoots by 16 percent, 0.7 overshoots by under 5 percent, 1 has no overshoot, and 2 is sluggish.](images/ct-second-order-zetas.svg)

Second order: one $\omega_n$, five values of $\zeta$. Small $\zeta$ wobbles, $\zeta = 1$ just doesn't, and big $\zeta$ is slow. [[control-theory/20-time-response-2|Lesson 20]] reads these curves properly.

## Worked example 1: linearising drag at a different operating point
<!-- bite: 54bb3752-0a2c-4fed-aca5-4960016126c0 -->

**Formula.** For $F_d = cv^2$, the linearised (incremental) drag near $v_0$ is $\Delta F_d \approx \left.\dfrac{dF_d}{dv}\right|_{v_0}\Delta v = 2cv_0\,\Delta v$, around the operating value $F_{d0} = cv_0^2$.

**Knowns:** a fan with $F_d = 0.8v^2$ N, operating at $v_0 = 15$ m/s.

**Want:** the operating drag, the linearised slope, and the tangent's prediction at 20 m/s against the true value $= ?$

## Worked example 1 continued: linearising drag at a different operating point
<!-- bite: 283fce01-b7cb-490c-b81c-0f96637649e2 -->


**Put in the values:** $F_{d0} = 0.8 \times 225 = \mathbf{180}$ N. Slope $= 2 \times 0.8 \times 15 = \mathbf{24}$ N per m/s — near 15 m/s the fan behaves like a linear drag of 24, with the mass term from [[control-theory/03-modelling-1|lesson 03]] giving a pole that moves if the operating point moves. At 20 m/s the tangent predicts $180 + 24 \times 5 = \mathbf{300}$ N against the true $0.8 \times 400 = 320$ N: 6% low, five metres per second away. That gap is the model going stale, measured.

![Drag force 0.8 v squared against speed, tangent at 15 metres per second where drag is 180 newtons and the slope is 24 newtons per metre per second. The tangent predicts 300 newtons at 20 metres per second against a true 320, close in the neighbourhood and worse further away.](images/sweep-w29-07-linearise.svg)

## Worked example 2: identifying a heater from its step test
<!-- bite: 2a9afd36-a9bb-4413-b49b-9d185a32e218 -->

**Formula.** For $G(s) = Ke^{-\theta s}/(\tau s + 1)$: gain $K = \Delta\text{output}/\Delta\text{input}$ from the settled values, and $\tau$ is the time from the end of the dead time to the 63% point.

**Knowns:** a heater is stepped by $+2$ kW. Nothing happens for 2 s (dead time $\theta = 2$ s). The temperature rise reaches 63% of its final value at $t = 12$ s, and finally settles $9$ °C higher.

**Want:** $K$, $\tau$, the model, and the predicted rise at 22 s $= ?$

## Worked example 2 continued: identifying a heater from its step test
<!-- bite: 1d2a777f-7869-419d-936a-4c9f9f8e9c64 -->


**Put in the values:** $K = 9/2 = \mathbf{4.5}$ °C per kW. The 63% point is 10 s after the dead time ended, so $\tau = 12 - 2 = \mathbf{10}$ s and $G(s) = \mathbf{4.5e^{-2s}/(10s + 1)}$. At 22 s the model predicts $9(1 - e^{-(22-2)/10}) = 9(1 - e^{-2}) = \mathbf{7.78}$ °C — a number to check against the real test before trusting the model anywhere else.

![A step test on a heater: a 2 kilowatt step, output rising after a 2 second dead time towards 9 degrees, reaching 63 percent of the rise, 5.7 degrees, at 12 seconds. The model is 4.5 exp(-2s) over (10s plus 1): gain 9 over 2, time constant 10 seconds once the dead time is subtracted.](images/sweep-w29-07-identify.svg)

## Worked example 3: recognising the standard second-order form
<!-- bite: 49c1377e-2b3d-4258-8aa1-9682a707c012 -->

**Formula.** Divide top and bottom to make the denominator monic, then read off $\omega_n^2 = $ constant term and $2\zeta\omega_n = $ the $s$ coefficient. DC gain is the value at $s = 0$.

**Knowns:** $G(s) = \dfrac{20}{2s^2 + 6s + 25}$.

**Want:** $\omega_n$, $\zeta$, the DC gain, and the poles $= ?$

## Worked example 3 continued: recognising the standard second-order form
<!-- bite: f04d3e75-81ed-4fd4-91eb-098e90cf1136 -->


**Put in the values:** divide by 2: $G = 10/(s^2 + 3s + 12.5)$, so $\omega_n^2 = 12.5$, $\omega_n = \mathbf{3.54}$, and $2\zeta\omega_n = 3$ gives $\zeta = 3/(2 \times 3.54) = \mathbf{0.42}$. DC gain $= 20/25 = \mathbf{0.8}$. Poles: $-1.5 \pm \sqrt{12.5 - 2.25}j = \mathbf{-1.5 \pm 3.19j}$. The picture's overshoot to about 0.98 (23% over the 0.8 settle) is what $\zeta = 0.42$ looks like — [[control-theory/20-time-response-2|lesson 20]] reads these curves in detail.

![Step response of 20 over (2 s squared plus 6 s plus 25). In standard form the DC gain is 0.8, natural frequency 3.54 and damping ratio 0.42, with poles at minus 1.5 plus or minus 3.19j. The step overshoots to about 0.98 before settling at 0.8.](images/sweep-w29-07-standard-form.svg)

## Common pitfalls
<!-- bite: 553476da-40a5-4dfc-8939-d65437f54d33 -->

1. **Linearising about the wrong point.** The slope depends on where you are: the car's linear drag is 100 at 20 m/s but only 50 at 10 m/s.
2. **Trusting a linear model far from its operating point.** It's local.
3. **Fitting a model to saturated data.** If the actuator hit its limit during the test, the model is wrong.
4. **Testing on the fitting data.** Check on fresh data.
5. **Counting dead time inside $\tau$.** In worked example 2 the 63% point is at 12 s but $\tau = 12 - 2 = 10$ s. Forgetting the subtraction overstates the lag and understates how fast the plant really moves.
6. **Reading $\omega_n$ off the un-divided denominator.** In $20/(2s^2 + 6s + 25)$ the constant term 25 is not $\omega_n^2$ until the denominator is made monic: $\omega_n^2 = 25/2 = 12.5$.

## Check your understanding
<!-- bite: a149f366-fb00-4ee9-a062-78e332553f83 -->

Try each one before you open the answer.

1. <!-- q: exact id="7d21e9b4" answer="12" -->
   A fan's drag torque is $0.5\omega^2$. What is the slope of the linearised drag at $\omega = 12$ rad/s?

   <details><summary>Answer</summary>

   $d(0.5\omega^2)/d\omega = \omega = 12$ (newton metres per rad/s).

   </details>

2. <!-- q: open id="1f5c8e73" -->
   An engineer identifies a heater model from a step test, but during the test the heater was at full power the whole time. Why is the model untrustworthy?

   <details><summary>Answer</summary>

   The heater was saturated, so the output wasn't responding to the input the model thinks it was. The fitted model describes the limit, not the plant, and the step test should be repeated with a smaller step that stays in the linear range.

   </details>

3. <!-- q: mcq id="6a2d9f13" -->
   Which transfer function is in standard first-order form with time constant 5 s and DC gain 3?

   - [x] $3/(5s + 1)$
   - [ ] $5/(3s + 1)$
   - [ ] $3/(s + 5)$
   - [ ] $15/(s + 1)$

   <details><summary>Answer</summary>

   $K/(\tau s + 1)$ with $K = 3$, $\tau = 5$. ($3/(s + 5)$ has time constant 0.2 s and DC gain 0.6.)

   </details>

4. <!-- q: exact id="c95e1b04" answer="0.5" accept="1/2" -->
   A plant is $\dfrac{16}{s^2 + 4s + 16}$. What is its damping ratio?

   <details><summary>Answer</summary>

   $\omega_n = 4$ and $2\zeta\omega_n = 4$, so $\zeta = 0.5$.

   </details>

## Limits: local models, measured honestly
<!-- bite: e8956654-3000-47a0-8bdc-ce6d897c3d49 -->

- **Linearisation is a neighbourhood, not a plant.** Worked example 1's tangent is 6% low five units away and worse beyond; gain scheduling (several linear models, switched) is the practical answer [[control-theory/111-nonlinear-design-1|lesson 111]] develops.
- **Identification sees only what the test excited.** A slow step says nothing about fast behaviour, and saturated data fits the limit, not the plant — the traps above are not optional extras.
- **Standard forms assume the plant really is first or second order.** [[control-theory/21-time-response-3|Lesson 21]] shows when dominant poles let a big plant pretend, and what delay does to that pretence.

## Check your understanding: worked problems
<!-- bite: 4b8a717c-c5d4-4a76-9cea-71e79b845641 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="18c3792e" answer="30" -->
   A pump's torque is $0.6\omega^2$. What is the slope of the linearised torque at $\omega = 25$ rad/s, in N·m·s/rad?

   <details><summary>Answer</summary>

   $d(0.6\omega^2)/d\omega = 1.2\omega = 1.2 \times 25 = \mathbf{30}$.

   </details>

2. <!-- q: exact id="7be55403" answer="8" -->
   A heater test: step input, output starts moving after a 3 s dead time and reaches 63% of its final rise at $t = 11$ s. What is the time constant $\tau$, in seconds?

   <details><summary>Answer</summary>

   $\tau = 11 - 3 = \mathbf{8}$ s. The dead time comes off first, exactly as in worked example 2.

   </details>

3. <!-- q: exact id="6a7e703e" answer="3" sigfigs="2" -->
   A step of 4 units in input produces a settled output change of 12 units in a first-order-plus-dead-time fit. What is the gain $K$?

   <details><summary>Answer</summary>

   $K = 12/4 = \mathbf{3.0}$ (output units per input unit).

   </details>

4. <!-- q: exact id="4b80cd4e" answer="0.1667" accept="1/6" sigfigs="3" -->
   A plant is $\dfrac{9}{s^2 + s + 9}$. What is its damping ratio $\zeta$?

   <details><summary>Answer</summary>

   $\omega_n^2 = 9$ so $\omega_n = 3$, and $2\zeta\omega_n = 1$ gives $\zeta = 1/(2 \times 3) = 1/6 \approx \mathbf{0.167}$.

   </details>

5. <!-- q: mcq id="11a5bd68" -->
   A model was fitted to step-test data from a rig whose actuator was saturated for the whole test. What is wrong with using it?

   - [ ] Nothing: saturated data fits better because the signal is larger
   - [x] The fit describes the actuator's limit, not the plant's response to the input
   - [ ] Only the dead time is affected
   - [ ] The gain is understated by exactly the saturation amount

   <details><summary>Answer</summary>

   The output never responded to the input the model thinks it received — it was pinned by the limit. Refit from a smaller, unsaturated step (pitfall 3).

   </details>

## Before moving on
<!-- bite: 4cbb9f0a-bbed-46ac-b9ed-c6c329c7cf70 -->

You can linearise, identify and recognise standard forms. **Next:** [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]], which models a heated block with the same first-order lag, the first of two lessons on thermal and fluid systems before block diagrams join all these models into control loops.

## Related
<!-- bite: 6ea85f4d-fd67-4505-9a57-b837e28bffc5 -->

- Previous: [[control-theory/09-modelling-7|09 — Modelling 7: Rotational Systems and the DC Motor, Worked]] — the last plant modelled from first principles before models are measured instead.
- [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]]: linearisation again, for nonlinear systems with several equilibria.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 1aec7157-a581-40f9-9653-c23cacde70a2 -->

**Level:** Intermediate. **Covers:** linearisation about an operating point, its limits, system identification and its traps, and the standard first- and second-order forms.

**Where it sits:** lesson 10 of 122, part 8 of 10 on modelling.

**Source:** `[reference]`, assembled from standard control texts. Original diagrams and numbers from `scripts/diagrams/control_theory.py`; new worked-example pictures from `scripts/diagrams/control_sweep.py`, which asserts their numbers.
