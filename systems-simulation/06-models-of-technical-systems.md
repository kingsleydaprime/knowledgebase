---
id: 13db3b8b-7c23-4c7c-96d7-3615379c0cfb
---

# Models of Technical Systems: Second-Order Circuits and the Moving Pendulum

**A second-order model is a model of a system with two energy stores, such as a capacitor and an inductor, so its equation has a second derivative and its output can overshoot and swing before it settles.**

## Before you start
<!-- bite: ca2f74bf-9409-41ab-9633-1479002ee5f9 -->

You should have read [[systems-simulation/05-modelling-2|05 — Modelling 2]]: balances, constitutive relations and linearisation.

After this lesson you will be able to:

1. derive the second-order model of an RLC circuit fed by a current source or a voltage source;
2. read the natural frequency $\omega_n$ and damping ratio $\zeta$ off a second-order model, and say whether it will overshoot;
3. derive the model of a pendulum on a moving support, and linearise it and a tank model about an operating point.

## What second order means
<!-- bite: be739d8a-8d6f-4901-8b21-fd19cf6df2fb -->

What happens when a system can store energy in two places? A first-order model, such as the RC filter in [[systems-simulation/05-modelling-2|lesson 05]], has one place to store energy: the capacitor. It can only creep towards its final value.

With two stores, such as a capacitor and an inductor, or the height and the speed of a pendulum bob, energy can slosh between them, so the output can **overshoot** its final value.

Think of a swing in a playground. Push it once and it does not just drift to the bottom; it passes the bottom and swings back, because its energy moves between height and speed. Friction (the damping) decides how fast the swinging dies away.

## The RLC circuit fed by a current source
<!-- bite: a64db776-d130-49af-8b7a-9243057fd1f5 -->

A current source $i(t)$ feeds a capacitor $C$ in parallel with a branch of $R$ and $L$ in series. Call the capacitor voltage $u_C$ and the branch current $i_L$.

1. **Flow balance (Kirchhoff's current law) at the top node:** $i = C\,\dot u_C + i_L$.
2. **Effort balance (Kirchhoff's voltage law) round the branch:** $u_C = R\,i_L + L\,\dot i_L$.
3. **Eliminate $i_L$:** from step 1, $i_L = i - C\dot u_C$. Put it into step 2: $u_C = R(i - C\dot u_C) + L(\dot i - C\ddot u_C)$.

Tidy up and you get the model:

$$LC\,\ddot u_C + RC\,\dot u_C + u_C = R\,i + L\,\frac{di}{dt}$$

## Seeing the current-source circuit
<!-- bite: f06ef4e0-8b09-4929-93a3-643a7f1c443c -->

![The RLC circuit fed by a current source: the source current i splits between the capacitor C and a branch of R in series with L; the capacitor voltage u_C is across both.](images/ss-05a-current-source.svg)

## Reading the natural frequency and the damping ratio
<!-- bite: 9a443d87-2018-44e8-8db3-02d343854e72 -->

Every second-order model can be written in the standard form $\dfrac{1}{\omega_n^2}\ddot y + \dfrac{2\zeta}{\omega_n}\dot y + y = \text{input}$. Match it term by term:

- the **natural frequency** $\omega_n$ (rad/s) is how fast it would swing with no damping;
- the **damping ratio** $\zeta$ says how quickly the swinging dies: $\zeta < 1$ overshoots, $\zeta = 1$ is critically damped, and $\zeta > 1$ creeps up with no overshoot.

For the current-source circuit, $\dfrac{1}{\omega_n^2} = LC$ and $\dfrac{2\zeta}{\omega_n} = RC$, so $\omega_n = \dfrac{1}{\sqrt{LC}}$ and $\zeta = \dfrac{R}{2}\sqrt{\dfrac{C}{L}}$.

## Worked example 1: a circuit that overshoots
<!-- bite: ce71b2e7-2deb-4b88-bb70-2444af84f439 -->

**Formula.** $\omega_n = \dfrac{1}{\sqrt{LC}}$, $\zeta = \dfrac{R}{2}\sqrt{\dfrac{C}{L}}$, and at steady state (nothing changing) $u_C = R\,i$.

**What we know:** $R = 10\ \Omega$, $L = 0.5$ H, $C = 0.002$ F, and a constant current $i = 2$ A is switched on. **What we want:** $\omega_n$, $\zeta$, the final voltage, and whether it overshoots.

**Put in the values:** $LC = 0.001$, so $\omega_n = 1/\sqrt{0.001} = \mathbf{31.62}$ **rad/s**. $\zeta = 5\sqrt{0.004} = \mathbf{0.316}$. Final voltage $u_C = 10 \times 2 = \mathbf{20}$ **V**.

Because $\zeta = 0.316 < 1$, the voltage overshoots. A simulation of the two state equations ($C\dot u_C = i - i_L$ and $L\dot i_L = u_C - R i_L$) shows a peak of **36.8 V** before it settles at 20 V. The peak is higher than a plain second-order system with this $\zeta$ would give, because the $L\,di/dt$ term on the right kicks the voltage up at the switch-on.

## Seeing worked example 1
<!-- bite: 63281801-d3b9-48f8-8de3-b5901e5b46a0 -->

![Simulated capacitor voltage of worked example 1 after a 2 amp current is switched on: it rises past the final 20 volts to a peak of about 36.8 volts, then swings and settles at 20 volts.](images/ss-05a-we1-response.svg)

## Worked example 2: more resistance, no overshoot
<!-- bite: fe6ff866-9769-4d5a-b5d8-ecd07f52e923 -->

**Formula.** The same: $\zeta = \dfrac{R}{2}\sqrt{\dfrac{C}{L}}$, final value $u_C = R\,i$.

**What we know:** the circuit of worked example 1 with $R = 40\ \Omega$ instead. **What we want:** $\zeta$, the final voltage, and the shape of the response.

**Put in the values:** $\zeta = 20\sqrt{0.004} = \mathbf{1.265}$, and $\omega_n$ is still $31.62$ rad/s because it does not depend on $R$. Final voltage $u_C = 40 \times 2 = \mathbf{80}$ **V**.

With $\zeta > 1$ the circuit is overdamped: the simulation climbs to 80 V and never passes it. The resistor soaks up the energy before it can slosh back.

## Seeing worked example 2
<!-- bite: 879ca6b0-52d1-4df8-b37f-d31f9a5a64eb -->

![Simulated capacitor voltage of worked example 2, with 40 ohms: it climbs to the final 80 volts without overshooting, because the damping ratio is 1.265.](images/ss-05a-we2-response.svg)

## Your turn: find the resistance's effect
<!-- bite: aff67493-5944-4a30-879d-98abda25c07d -->

The same circuit has $R = 20\ \Omega$, $L = 0.5$ H and $C = 0.002$ F. Find $\zeta$, and say whether the voltage overshoots.

<details><summary>Check</summary>

$\zeta = 10\sqrt{0.004} = 0.632$. It is below 1, so it still overshoots, but less than in worked example 1.

</details>

## The circuit fed by a voltage source
<!-- bite: 0fbf587b-3584-4fca-ac33-5d790ae46f25 -->

Now a voltage source $V_a$ feeds a resistor $R$ in series with an inductor $L$ and a capacitor $C$ connected in parallel. Call the voltage across the L–C pair $v$, the resistor current $i$ and the inductor current $i_L$.

1. **Effort balance round the loop:** $V_a = R\,i + v$.
2. **Flow balance at the top of the pair:** $i = C\,\dot v + i_L$.
3. **The inductor:** $v = L\,\dot i_L$, so $\dot v = L\,\ddot i_L$.

Put steps 2 and 3 into step 1: $V_a = R(LC\,\ddot i_L + i_L) + L\,\dot i_L$, which is

$$RLC\,\ddot i_L + L\,\dot i_L + R\,i_L = V_a$$

Dividing by $RLC$: $2\zeta\omega_n = \dfrac{1}{RC}$ and $\omega_n^2 = \dfrac{1}{LC}$. At steady state the inductor is a plain wire, so $i_L = V_a/R$.

## Worked example 3: the voltage-source circuit
<!-- bite: aa761655-642f-49b1-b7f7-5515ecda51a2 -->

**Formula.** $\omega_n = \dfrac{1}{\sqrt{LC}}$, $\zeta = \dfrac{1/(RC)}{2\omega_n}$, final current $V_a/R$, and overshoot $= e^{-\zeta\pi/\sqrt{1 - \zeta^2}}$.

**What we know:** $R = 100\ \Omega$, $L = 0.2$ H, $C = 20\ \mu$F, $V_a = 12$ V switched on. **What we want:** $\omega_n$, $\zeta$, the final current and its peak.

**Put in the values:** $LC = 4 \times 10^{-6}$, so $\omega_n = \mathbf{500}$ **rad/s**. $1/(RC) = 500$, so $\zeta = 500/1000 = \mathbf{0.5}$. Final current $12/100 = \mathbf{0.12}$ **A**. Overshoot $e^{-0.5\pi/0.866} = 16.3\%$, so the peak is $0.12 \times 1.163 = \mathbf{0.1396}$ **A**. The simulation agrees.

![The circuit of worked example 3: a 12 volt source feeds a 100 ohm resistor in series with an inductor of 0.2 henry and a capacitor of 20 microfarads connected in parallel.](images/ss-05a-voltage-source.svg)

## Seeing worked example 3
<!-- bite: e1865ab3-74a6-46fb-8d56-bba7ffaad6eb -->

![Simulated inductor current of worked example 3 after 12 volts is switched on: it peaks at 139.6 milliamps, 16.3 percent above the final 120 milliamps, and settles.](images/ss-05a-we3-response.svg)

## The pendulum on a moving support
<!-- bite: 8814d99c-191a-4a29-9fa5-f6e99a0eb65f -->

A bob of mass $m$ hangs on a rod of length $l$ from a support at $u(t)$ that moves sideways. The rod is at angle $\theta$, so the bob is at $y = u + l\sin\theta$.

1. **Effort (force) balance, sideways:** $m\ddot y = -F\sin\theta$, where $F$ is the rod tension.
2. **Effort balance, up and down:** $m\ddot z = F\cos\theta - mg$.
3. **Eliminate $F$:** $l\ddot\theta + g\sin\theta = -\ddot u\cos\theta$, which is nonlinear because of $\sin\theta$ and $\cos\theta$.

![A pendulum hanging from a support that moves sideways: the support is at u, the bob at y, the rod of length l makes angle theta with the vertical, and the rod tension F and the weight mg act on the bob.](images/ss-05a-pendulum.svg)

## Linearising the pendulum
<!-- bite: c63ac619-aea9-426d-aa57-4560a8612fab -->

For small swings, $\sin\theta \approx \theta$ and $\cos\theta \approx 1$ ([[systems-simulation/05-modelling-2|lesson 05]]'s linearisation, at the operating point $\theta = 0$). The error is small near the point: at $\theta = 0.3$ rad, $\sin\theta = 0.2955$, out by 1.5%; at $\theta = 1$ rad, $\sin\theta = 0.8415$, out by 18.8%.

With $\theta \approx (y - u)/l$, the model becomes $\ddot y = \dfrac{g}{l}(u - y)$: **the bob is pulled towards the support**, harder the further away it is. It is a second-order model with $\omega_n = \sqrt{g/l}$ and, with no friction, $\zeta = 0$.

## Worked example 4: the support jumps
<!-- bite: 81204b92-022c-436a-8f60-aa8d4d25fb4c -->

**Formula.** $\omega_n = \sqrt{g/l}$, period $= 2\pi/\omega_n$. With the bob at rest at $0$ and the support moved to $u$, the linear model gives $y(t) = u(1 - \cos\omega_n t)$.

**What we know:** $l = 0.5$ m, $g = 9.81$ m/s², and the support jumps to $u = 0.1$ m. **What we want:** $\omega_n$, the period, and $y$ at $t = 0.3$ s.

**Put in the values:** $\omega_n = \sqrt{19.62} = \mathbf{4.429}$ **rad/s**, period $= 2\pi/4.429 = \mathbf{1.419}$ **s**. At $t = 0.3$ s: $y = 0.1(1 - \cos 1.329) = \mathbf{0.076}$ **m**.

The bob swings between 0 and 0.2 m for ever, because $\zeta = 0$. A real pendulum has a little friction, so it slowly settles under the support.

## Seeing worked example 4
<!-- bite: d01226b4-7035-4ea8-bcec-3f0cd44df13b -->

![Worked example 4: after the support steps 0.1 metres to the right, the linear model makes the bob swing between 0 and 0.2 metres for ever with a period of 1.419 seconds; at 0.3 seconds it is at 0.076 metres.](images/ss-05a-we4-pendulum.svg)

## Worked example 5: linearising a tank
<!-- bite: 3267d498-732e-48da-97ec-d461e0fc51fc -->

**Formula.** A tank with free outflow: $A\dot h = q_{in} - a\sqrt{2gh}$. Linearised at level $\bar h$: outflow $\approx \bar q + k(h - \bar h)$ with $k = \dfrac{a\sqrt{2g}}{2\sqrt{\bar h}}$, which gives $A\,\Delta\dot h + k\,\Delta h = \Delta q_{in}$, a first-order model with time constant $A/k$.

**What we know:** $A = 2$ m², outlet $a = 0.01$ m², $g = 9.81$ m/s², operating level $\bar h = 1.8$ m. **What we want:** the steady inflow $\bar q$, the slope $k$ and the time constant.

**Put in the values:** $\bar q = 0.01\sqrt{35.32} = \mathbf{0.0594}$ **m³/s**. $k = 0.01 \times 4.429/(2 \times 1.342) = \mathbf{0.01651}$ **m²/s**. Time constant $= 2/0.01651 = \mathbf{121.2}$ **s**.

Near the point the line is good: at $h = 2.0$ it gives 0.0627 against the exact 0.0626. Far away it is not: at $h = 0.5$ it gives 0.0380 against 0.0313.

## Seeing worked example 5
<!-- bite: c0404d6d-cbf5-497c-948a-9400b7468785 -->

![Worked example 5: the tank outflow, 0.01 times the square root of 2 g h, against the level h, with its tangent at h = 1.8 metres; near the point (h = 2) the line is out by 0.0001, far away (h = 0.5) by 0.0067 cubic metres per second.](images/ss-05a-we5-tank.svg)

## Common pitfalls and limits
<!-- bite: 54dc9439-59a4-4d2b-ab97-b4ff3a1f12d7 -->

1. **Dropping the $L\,di/dt$ input term.** With a current source it is part of the model, and it changes the peak.
2. **Mixing up the two circuits.** In the current-source circuit the resistor is in the branch with $L$; in the voltage-source circuit it is in series with the source. The damping formulas differ.
3. **Treating $\omega_n$ as depending on $R$.** It depends only on $L$ and $C$; $R$ sets the damping.
4. **Trusting $\sin\theta \approx \theta$ for big swings.** It is out by 18.8% at 1 rad.
5. **Forgetting that a linear model belongs to its operating point.** The tank model at 1.8 m is wrong at 0.5 m.
6. **Expecting the undamped pendulum to settle.** With $\zeta = 0$ the model swings for ever; add friction if the real one settles.

## Check your understanding
<!-- bite: 39845436-7210-4ced-9c16-663e13ecceac -->

Try each one before you open the answer.

1. <!-- q: mcq id="2dbf159b-681b-4698-b583-1402e44ae952" -->
   Why can a second-order system overshoot when a first-order one cannot?

   - [ ] Because its equation has a larger constant
   - [x] Because energy can move between two stores and swing past the final value
   - [ ] Because it has no damping
   - [ ] Because it is always nonlinear

   <details><summary>Answer</summary>

   It has two energy stores, so energy sloshes between them and the output can pass its final value. A first-order system has one store and can only creep up.

   </details>

2. <!-- q: exact id="4767241f-c8ad-4406-8f2c-a6902819d0d4" answer="50" -->
   A current-source RLC circuit has $L = 0.1$ H and $C = 0.004$ F. What is $\omega_n$, in rad/s?

   <details><summary>Answer</summary>

   $\omega_n = 1/\sqrt{LC} = 1/\sqrt{0.0004} = 50$ rad/s.

   </details>

3. <!-- q: exact id="0b2602b8-0b77-4348-bdb0-265d27f5b417" answer="0.5" -->
   A current-source RLC circuit has $R = 5\ \Omega$, $L = 0.1$ H and $C = 0.004$ F. What is its damping ratio $\zeta = \dfrac{R}{2}\sqrt{C/L}$?

   <details><summary>Answer</summary>

   $\zeta = 2.5\sqrt{0.04} = 2.5 \times 0.2 = 0.5$. It overshoots.

   </details>

4. <!-- q: exact id="ab7f54ea-573c-401e-92c2-7b38b2eac83c" answer="2.21" sigfigs="3" -->
   A pendulum has a rod of $l = 2.0$ m. With $g = 9.81$ m/s², what is its natural frequency $\sqrt{g/l}$, in rad/s?

   <details><summary>Answer</summary>

   $\sqrt{9.81/2.0} = \sqrt{4.905} = 2.21$ rad/s. A longer rod swings more slowly.

   </details>

5. <!-- q: mcq id="62fafdd7-f00d-4060-923e-ce308d1ec96d" -->
   In the voltage-source circuit, what is the inductor current at steady state?

   - [ ] Zero
   - [x] $V_a/R$
   - [ ] $V_a/L$
   - [ ] $V_a\,C$

   <details><summary>Answer</summary>

   $V_a/R$. When nothing changes, the inductor has no voltage across it, so it behaves as a plain wire and all the current flows through it.

   </details>

6. <!-- q: open id="5bc21ad3-ec1d-40d8-9ab3-22196c999111" -->
   An engineer linearises a tank model at a level of 1.8 m and uses it to predict the outflow at 0.5 m. What goes wrong, and what should they do?

   <details><summary>Answer</summary>

   A linear model only holds near its operating point. At 0.5 m it predicts 0.0380 m³/s against the true 0.0313, about 21% too high. They should linearise again near 0.5 m, or simulate the nonlinear model.

   </details>

## Before moving on
<!-- bite: 185285ef-b554-430b-a098-178e7b012fef -->

You can derive second-order circuit and pendulum models, read $\omega_n$ and $\zeta$ off them, and linearise about an operating point. **Next:** [[systems-simulation/07-types-and-components-of-simulation-models|07 — Types and Components of Simulation Models]].

## Related
<!-- bite: 9f2a8e2b-ba65-42a5-8bf2-3efcc3398fd2 -->

- Previous: [[systems-simulation/05-modelling-2|05 — Modelling 2]]: balances, constitutive relations and first-order models.
- [[control-theory/04-modelling-2|Control Theory 04 — Modelling 2]] and [[control-theory/05-modelling-3|05 — Modelling 3]]: more electrical and mechanical models, as transfer functions.
- [[control-theory/19-time-response-1|Control Theory 19 — Time Response 1]]: overshoot and damping in detail.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 1c5999d5-27e5-4ef1-97b9-4979a152b3e4 -->

**Level:** Intermediate. **Covers:** second-order models, the RLC circuit with a current source and with a voltage source, natural frequency and damping ratio, the pendulum on a moving support, and linearising the pendulum and a tank.

**Where it sits:** in part 1 (systems and models).

**Source:** SSG 418 study notes on mathematical modelling principles (the RLC circuit, the pendulum on a moving support and the tank with free outflow). Every number is asserted in `scripts/diagrams/systems_simulation_ssg418.py`, which also simulates the responses and draws the pictures.
