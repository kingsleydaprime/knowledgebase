---
id: c76a3f10-c102-4d05-97b7-3af5a2ebd0c7
---

# Modelling 2: Poles and Zeros

**Each pole of a transfer function is a natural way the system moves, and where the pole sits tells you whether that movement dies out, keeps going or grows.**

## Before you start
<!-- bite: 0a60bc15-f3e4-4caf-9756-49ee63363996 -->

You should have read [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]], which covered turning physics into a differential equation, then into a transfer function you can read the DC gain from. This lesson carries straight on from it.

## What poles mean
<!-- bite: 15302692-eec5-4ae0-a798-137e13d6a729 -->

Every transfer function from Modelling 1 has a top and a bottom. What do their roots, the poles and zeros, tell you about how the system will move? The answer is the single most important idea in classical control: **a pole at $p$ adds a term $e^{p t}$ to the response.**

![The s-plane with the left half shaded as stable: a pole at minus 2 gives a decaying exponential, a complex pair at minus 1 plus or minus 2j gives a damped oscillation, a pair on the imaginary axis at plus or minus 2j oscillates forever, a pole at the origin is an integrator, and a pole at plus 1 grows.](images/ct-pole-map.svg)

## The five kinds of pole
<!-- bite: e5d69fe9-b6b8-497d-af0d-16a5a5938449 -->

Reading across the map from left to right:

1. A **real negative** pole at $-a$ gives $e^{-at}$, which decays.
2. A **complex pair** $-\sigma \pm j\omega$ gives $e^{-\sigma t}\sin\omega t$, a wobble that dies away.
3. A pair **on the imaginary axis** $\pm j\omega$ gives $\sin\omega t$, a wobble that never dies.
4. A pole **at the origin** gives a constant that holds whatever it was pushed to: an integrator.
5. A **real positive** pole at $+a$ gives $e^{at}$, which grows without limit.

## Poles: the stability rule
<!-- bite: 5df619c6-afdf-452e-b41f-f9fddbaf23ed -->

From that list, one rule follows, and the whole field rests on it. A system is stable when every term dies away, and a term dies away only when its pole has a negative real part. So:

$$\boxed{\text{Stable} \iff \text{every pole has a negative real part}}$$

That is, every pole sits in the **left half** of the s-plane. → [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]

Distance from the imaginary axis sets the speed. A pole at $-10$ decays ten times faster than one at $-1$. Our car's pole at $-0.05$ is very close to the axis, which is why the car takes about 80 seconds to settle. The poles nearest the axis are the slowest, so they dominate the response, and [[control-theory/21-time-response-3|lesson 21]] uses that.

## What zeros mean
<!-- bite: 135ddc9d-0732-4db9-8953-54f4a1a83a52 -->

Zeros don't decide stability, because they don't change which terms appear, only how much of each. They shape the start of the response: a zero can add overshoot, speed up the first part, or cancel a pole.

The zeros to watch are in the **right half plane**. A system with one is called **non-minimum phase**, and it starts by going the **wrong way**. Take $G(s) = (1 - s)/(s+1)^2$, with a zero at $s = +1$. Its step response is $y = 1 - e^{-t} - 2te^{-t}$: it dips to $-0.21$ at $t = 0.5$ s before rising to 1.

![The step response of a system with a right-half-plane zero: it first dips below zero to minus 0.21 at half a second, then rises and settles at 1.](images/ct-rhp-zero.svg)

## Right-half-plane zeros in real life
<!-- bite: e8fb1808-6732-41ac-b8c3-c1651fdfcad9 -->

You've met wrong-way starts:

1. **Reversing a car with a trailer.** To move the trailer left, you first steer the car right.
2. **A bicycle at speed.** To turn left, you first push the handlebar right (countersteering).
3. **A boiler's water level.** Add cold water and the level first *drops*, as steam bubbles collapse, before it rises.
4. **An aircraft pitching up.** It briefly loses height before it climbs.

Remember this one: **a right-half-plane zero puts a hard limit on how fast you can control the plant.** If the controller reacts hard to the wrong-way start, it fights the plant and goes unstable. That limit is a law, not a tuning problem, so spotting it early saves a lot of wasted effort.

## Worked example 1: a tank, from balance to poles
<!-- bite: 47d225c0-32fc-499c-9fc7-df3f77197eac -->

**Formula.** Transform the balance ($ah$ derivative becomes $asH$), collect $H$, divide by $Q$: $H/Q = 1/(as + b)$.

**Knowns:** a tank obeys $5\dot{h} + 10h = q$, starting empty. **Want:** $H(s)/Q(s) = ?$, its pole, its DC gain, and the level after a step inflow of $q = 30$ $= ?$

## Worked example 1 continued: a tank, from balance to poles
<!-- bite: d7c7745c-b2f9-435c-bdfb-0b565d2662f3 -->


**Put in the values:** $5sH + 10H = Q$, so $H/Q = 1/(5s + 10) = \mathbf{0.1/(0.5s + 1)}$. The denominator is zero at $s = \mathbf{-2}$: one stable pole, time constant $1/2 = 0.5$ s. DC gain $= 0.1$, so 30 units of inflow settle the level at $0.1 \times 30 = \mathbf{3}$ units, reaching $3(1 - e^{-2t})$: 1.90 at 0.5 s.

![A tank level with transfer function 0.1 over (0.5 s plus 1) and a pole at minus 2. A step inflow of 30 units raises the level to 3 units, reaching 1.90 at half a second and 2.95 at 2 seconds.](images/sweep-w29-03-tank.svg)

## Worked example 2: suspension poles, and the sign-slip that kills them
<!-- bite: 398847aa-cae5-4f43-9384-0e9079c67f06 -->

**Formula.** $X/F = 1/(ms^2 + cs + k)$; poles are the roots of $ms^2 + cs + k = 0$; DC gain is $1/k$ (put $s = 0$).

**Knowns:** $m = 2$ kg, $c = 6$ N·s/m, $k = 50$ N/m, and a steady push $F = 120$ N. **Want:** the transfer function, its poles, and the settled displacement $= ?$

## Worked example 2 continued: suspension poles, and the sign-slip that kills them
<!-- bite: 8b0d9a7a-1461-4b98-a350-ed15cba598b8 -->


**Put in the values:** $X/F = 1/(2s^2 + 6s + 50)$. Dividing by 2, $s^2 + 3s + 25 = 0$ gives $s = -1.5 \pm \sqrt{25 - 2.25}j = \mathbf{-1.5 \pm 4.77j}$: a damped wobble, stable because both real parts are $-1.5$. Settled displacement $= 120/50 = \mathbf{2.4}$ m. Now the slip case: write the damper term with the wrong sign, $2s^2 - 6s + 50$, and the poles become $+1.5 \pm 4.77j$ — still wobbly, but growing without limit. One sign in the denominator is the whole difference between a suspension and a crash, which is why "solve $s - p = 0$" beats reading signs off by eye.

![A mass of 2 kilograms on a spring of 50 newtons per metre with damping 6, pushed by a steady 120 newtons. The transfer function is 1 over (2 s squared plus 6 s plus 50), poles at minus 1.5 plus or minus 4.77j, natural frequency 5 and damping ratio 0.3. The displacement peaks at 3.29 metres at about 0.66 seconds and settles at 2.4 metres.](images/sweep-w29-03-suspension.svg)

## Common pitfalls
<!-- bite: 8598083f-a1a9-474a-98a2-a994b3145a0d -->

1. **Forgetting "starting from rest".** A transfer function assumes zero initial conditions. Starting conditions are handled separately.
2. **Reading the pole off the numerator.** Poles come from the denominator, zeros from the numerator.
3. **Thinking zeros decide stability.** Only poles do.
4. **Mixing up $-0.05$ and $0.05$.** Write the denominator as $s - p$ and solve; a sign slip turns a stable plant into an unstable one.
5. **Cancelling a pole with a zero and declaring it gone.** An exact cancellation hides the mode from the input–output map; it still lives inside the system and can still be excited by a disturbance or a starting condition.
6. **Reading DC gain at the wrong place.** DC gain is $G(0)$. Reading the numerator's leading coefficient, or $G$ at large $s$ (the direct-feed term), gives the short-term jump, not where a step settles.

## Check your understanding
<!-- bite: ed9df5ed-2d42-4dc8-8208-96c08d6b1689 -->

Try each one before you open the answer.

1. <!-- q: exact id="6f0c2d15" answer="-4" accept="−4" -->
   A plant has $G(s) = 3/(s + 4)$. Where is its pole?

   <details><summary>Answer</summary>

   $s = -4$, where the denominator $s + 4$ is zero.

   </details>

2. <!-- q: mcq id="d4a70e2c" -->
   Which set of poles gives a stable system?

   - [ ] $-1,\ +2$
   - [x] $-3,\ -1 \pm 4j$
   - [ ] $\pm 3j$
   - [ ] $0,\ +1$

   <details><summary>Answer</summary>

   $-3$ and $-1 \pm 4j$: every real part is negative. $+2$ and $+1$ grow; $\pm 3j$ oscillates forever, which is only marginally stable.

   </details>

3. <!-- q: open id="58e3b7a1" -->
   A plant has a zero at $s = +2$. What will its step response do first, and why does that limit how aggressive the controller can be?

   <details><summary>Answer</summary>

   It starts by moving the wrong way, because a right-half-plane zero makes the system non-minimum phase. A controller that reacts hard to that early wrong-way movement pushes even harder in the wrong direction and can go unstable, so there is a speed limit no tuning can beat.

   </details>

## Limits: where a transfer function stops applying
<!-- bite: 8f9b9b04-50f4-49f5-a6da-30bb133db941 -->

- **Small signals around one operating point.** The transform and the algebra assume a linear plant; push a real machine far from where the model was taken and the poles move. [[control-theory/10-modelling-8|Lesson 10]] linearises honestly about a point.
- **Starting from rest.** $G(s)$ says nothing about a plant already moving; initial conditions need their own terms ([[control-theory/57-state-space-2|lesson 57]]).
- **Delay is not a polynomial.** $e^{-sT}$ breaks the poles-and-zeros picture — there is no finite pole list — which is exactly why delay gets its own lesson (15).

## Check your understanding: worked problems
<!-- bite: 244bcfc7-2244-4ecd-9fe9-f5975e9cb94b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="7d03365f" answer="-3" accept="−3" -->
   A tank obeys $4\dot{h} + 12h = q$. Where is the pole of $H(s)/Q(s)$?

   <details><summary>Answer</summary>

   $H/Q = 1/(4s + 12)$, zero denominator at $s = \mathbf{-3}$.

   </details>

2. <!-- q: exact id="54086a44" answer="-2" -->
   A plant is $G(s) = 10/(s^2 + 4s + 20)$. What is the real part of its two poles?

   <details><summary>Answer</summary>

   $s^2 + 4s + 20 = 0$ gives $s = -2 \pm 4j$, so the real part is $\mathbf{-2}$.

   </details>

3. <!-- q: mcq id="532e5293" -->
   Which change turns the plant $1/(s^2 + 3s + 4)$ unstable by flipping one sign?

   - [ ] Changing the constant term: $1/(s^2 + 3s + 40)$
   - [x] Flipping the middle sign: $1/(s^2 - 3s + 4)$
   - [ ] Adding a right-half-plane zero at $s = +1$
   - [ ] Multiplying the numerator by 10

   <details><summary>Answer</summary>

   Flipping the $s$ coefficient's sign moves the poles to $+1.5 \pm 1.32j$: same wobble, growing instead of dying. A zero at $+1$ changes the start of the response, not stability.

   </details>

4. <!-- q: exact id="c5840299" answer="3" accept="+3" -->
   A plant has transfer function $G(s) = (s - 3)/((s + 1)(s + 2))$. Where is its zero, and is it in the right half-plane? Type the zero's location.

   <details><summary>Answer</summary>

   The numerator $s - 3$ is zero at $s = \mathbf{+3}$, in the right half-plane: the plant is non-minimum phase and its step response starts the wrong way (as in "What zeros mean" above).

   </details>

## Before moving on
<!-- bite: c0dbb904-0a57-453d-9ccd-70e6d07dbd1b -->

You can go from a physical balance to a transfer function, and read its poles and zeros. **Next:** [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]], which finds transfer functions straight from circuit impedances, without writing a differential equation.

## Related
<!-- bite: ea17a772-0fdc-4ac4-9416-a339c485ce7a -->

- Previous: [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]] — turning physics into a differential equation, then into a transfer function you can read the DC gain from.
- [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]]: what these poles produce over time.
- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]: the other way to write a model.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 0e380e24-192b-4597-9915-ef9d4dc038c9 -->

**Level:** Intermediate. **Covers:** What a transfer function's poles and zeros tell you, worked on a tank and a suspension.

**Where it sits:** lesson 4 of 122, part 2 of 10 on modelling.

**Source:** `[reference]`, assembled from standard control texts. Original diagrams and numbers from `scripts/diagrams/control_theory.py`; new worked-example pictures from `scripts/diagrams/control_sweep.py`, which asserts their numbers.
