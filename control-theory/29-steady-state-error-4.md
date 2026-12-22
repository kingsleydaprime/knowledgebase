---
id: 26ddd62c-e6d7-42d0-8e4a-c9f579729fdb
---

# Steady-State Error 4: Disturbances

**A disturbance is an input, such as a load or a gust, that pushes the output from inside the loop rather than through the reference.**

## Before you start
<!-- bite: e59c012d-47a3-4a46-9d40-7d6c07b3a3d2 -->

You should have read [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]], which covered error with a sensor in the feedback path, and why it can come out negative. This lesson carries straight on from it.

## What a disturbance is
<!-- bite: 8911d4b1-2486-4224-8528-9039dd9b3326 -->

Steady-State Error 3 dealt with errors that come from the reference. What about a load or a gust that pushes the output from inside the loop?

## Errors caused by disturbances
<!-- bite: 28dc6bf4-014b-4399-ac48-44c83b8f132f -->

With a controller $G_1$ and plant $G_2$, and a disturbance $D$ added between them, Block Diagrams 3 gave $C = \dfrac{G_1G_2R + G_2D}{1 + G_1G_2}$. The error $E = R - C$ is then

$$E(s) = \frac{1}{1 + G_1G_2}R(s) - \frac{G_2}{1 + G_1G_2}D(s)$$

For a unit-step disturbance alone, the final value theorem gives

$$e_D = -\frac{1}{\displaystyle\lim_{s\to0}\frac{1}{G_2(s)} + \lim_{s\to0}G_1(s)}$$

In words: **to make the disturbance's error small, make the controller's DC gain large, or the plant's DC gain small.** An integrator in the *controller* makes $\lim G_1 = \infty$ and removes the disturbance error entirely; an integrator in the plant doesn't help in the same way.

## Seeing where the disturbance enters
<!-- bite: 4087f452-78b0-42f6-81a8-5a22b5d7596f -->

![The error R - C goes through the controller G1; the disturbance D is added between controller and plant; the sum goes through the plant G2 to C, which is fed back.](images/sweep-disturbance-loop.svg)

The disturbance $D$ comes in between the controller and the plant, like a hill pushing on a car. The controller only sees the error, so it can only fight $D$ after $D$ has moved the output. How hard it can fight in steady state is $G_1$ at $s = 0$, which is why $\lim G_1$ sits in the bottom of $e_D$.

## Worked: a disturbance on a position loop
<!-- bite: f430c2d2-c5f7-44b8-8300-4ccee12f9980 -->

$G_1 = 1000$ (a proportional controller) and $G_2 = \dfrac{1}{s(s + 25)}$. The plant has an integrator, so $\lim 1/G_2 = 0$, and

$$e_D = -\frac{1}{0 + 1000} = -0.001$$

A unit-step load pushes the output 0.001 off its target for good. Raise the gain to 10000 and it's 0.0001; give the controller an integrator and it's zero.

## Seeing the load pushed off
<!-- bite: f96c57f6-d4a4-4ac6-ad2a-b7510d17b6bd -->

![A unit-step load on the position loop G2 = 1/(s(s + 25)), output in thousandths. G1 = 1000: pushed 0.001 off for good. G1 = 10000: 0.0001. G1 = 1000(1 + 1/s), with an integrator: the push is worked off to zero.](images/sweep-disturbance-response.svg)

The three controllers from the worked example, each hit by the same unit-step load (output in thousandths). Gain 1000 (orange) gets knocked to 0.001 and stays there. Gain 10000 (blue) only gets knocked to 0.0001. The green one adds an integrator, $G_1 = 1000(1 + 1/s)$: it gets knocked just as hard at first, then keeps pushing until the output is back at zero.

## Worked example 3: a step disturbance through a proportional controller
<!-- bite: fb456865-e6cb-4a3f-8abf-78fa0a429490 -->

**Formula.** For a unit-step disturbance entering between controller $G_1$ and plant $G_2$: $e_D = -1/[1/G_2(0) + G_1(0)]$ (with an integrator in $G_1$, $e_D = 0$).

**Knowns:** $G_1 = 200$ (proportional), $G_2 = 3/(s + 5)$.

**Want:** $e_D$ $= ?$

## Worked example 3 continued: a step disturbance through a proportional controller
<!-- bite: c5ff4f23-1bed-4ffb-9efb-dd06a771090b -->

**Put in the values.** $1/G_2(0) = 5/3 = 1.67$, so $e_D = -1/(1.67 + 200) = -1/201.67 = \mathbf{-0.00496}$. In words: a unit load pushes the output $+0.00496$ off target, permanently. The minus sign is the error's sign ($r - c$), not a mistake.

![Load-only response with proportional controller gain 200 and plant 3 over (s plus 5), settling at 0.00496 for a unit step load.](images/ct-w30-19-we3-dist.svg)

## Worked example 4: where the integrator must sit (the placement slip)
<!-- bite: 223c8bc8-fc4f-42fb-93ae-01fa71de8a60 -->

**Formula.** Same $e_D$ formula. It rewards a large $\lim G_1$ — gain *before* the disturbance enters — and ignores an integrator after it.

**Knowns:** plant $G_2 = 3/(s + 5)$, unit-step load. Controller A: $G_1 = 200(1 + 1/s)$ (integrator in the controller). Controller B: $G_1 = 200$ but plant $G_2 = 3/[s(s + 5)]$ (integrator in the plant).

**Want:** $e_D$ for A and for B $= ?$

## Worked example 4 continued: where the integrator must sit (the placement slip)
<!-- bite: 1a21c021-caec-4d47-9bff-c962241c0181 -->

**Put in the values.** A: $\lim G_1 = \infty$, so $e_D = \mathbf{0}$ — the integrator keeps pushing until the load's offset is worked off. B: $1/G_2(0) = 0$ but $G_1(0) = 200$, so $e_D = -1/200 = \mathbf{-0.005}$, a permanent offset. Same word "integrator", opposite results: placement relative to the disturbance entry is everything.

![Load-only responses: with an integrator in the controller the offset decays to zero, with an integrator in the plant instead it settles at 0.005.](images/ct-w30-19-we4-place.svg)

## Common pitfalls
<!-- bite: 17ae1b96-0cff-4da7-8b44-b0d45ffe6b59 -->

1. **Using $G$ instead of $G_e$** for a non-unity loop.
2. **Reading a negative error as a mistake.** It means the output overshoots the reference for good.
3. **Putting the integrator in the wrong place.** It must sit before the disturbance enters to reject it.
4. **Skipping the stability check.** The final value theorem needs a stable loop.

5. **Using $G(0)$ where $G_e(0)$ belongs, once turned round.** Worked example 1 computes the error both ways ($0.545$); if your two routes disagree, the $G_e$ route is the one to trust.
6. **Reading $e_D < 0$ as an error in the algebra.** It means the disturbance pushed the output *up*; $e = r - c$ is negative whenever $c$ ends above $r$.

## Limits: errors are loop-shape facts
<!-- bite: fb490fd2-4244-4478-ad5a-38980f4cb06d -->

- **$G_e$ equivalence is exact, but only for the loop drawn.** Move the disturbance entry point and every "$\lim G_1$" conclusion moves with it.

- **A sensor with dynamics shapes the transient too.** $H(s)$ is not just a DC gain; [[control-theory/45-frequency-response-3|lesson 45]]'s frequency view is where that bites.

- **Disturbance rejection bought with controller gain spends stability margin,** exactly as [[control-theory/34-pid-control-3|lesson 34]]'s tuning trades warn. There is no free steady-state accuracy.

## Check your understanding
<!-- bite: e433b0bf-2b9d-403d-abc2-bee0a6648505 -->

Try each one before you open the answer.

1. <!-- q: exact id="a6c34d18" answer="-0.019231" accept="−0.019231|-1/52|−1/52" sigfigs="3" -->
   A controller $G_1 = 50$ drives a plant $G_2 = 2/(s + 4)$. What steady-state error does a unit-step disturbance (entering between them) cause?

   <details><summary>Answer</summary>

   $e_D = -1/(1/G_2(0) + G_1(0)) = -1/(2 + 50) = -0.0192$.

   </details>

2. <!-- q: mcq id="7d0f5b29" -->
   Where must an integrator be placed to remove the steady-state error caused by a step disturbance entering just before the plant?

   - [x] In the controller, before the disturbance enters
   - [ ] In the plant, after the disturbance enters
   - [ ] In the feedback path
   - [ ] Anywhere in the loop

   <details><summary>Answer</summary>

   In the controller: it makes $\lim G_1 = \infty$, so $e_D = 0$.

   </details>

## Check your understanding: worked problems
<!-- bite: 73252518-5f80-4ca4-a7ee-f1ff8227fa73 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="23154ea6" answer="-0.009804" sigfigs="3" -->
   A controller $G_1 = 100$ drives a plant $G_2 = 2/(s + 4)$. What steady-state error does a unit-step disturbance entering between them cause?

   <details><summary>Answer</summary>

   $e_D = -1/[1/G_2(0) + G_1] = -1/[2 + 100] = -1/102 = \mathbf{-0.00980}$.

   </details>

2. <!-- q: exact id="57e19b4b" answer="0" -->
   A controller is $G_1 = 100(1 + 2/s)$ and the plant is $G_2 = 2/(s + 4)$ (a disturbance enters between them). What steady-state error does a unit-step disturbance cause?

   <details><summary>Answer</summary>

   $\lim_{s\to0} G_1(s) = \infty$ (the integrator), so $e_D = -1/\infty = \mathbf{0}$. The integrator sits before the disturbance entry — that placement is what earns the zero.

   </details>

## Before moving on
<!-- bite: f2e2b475-eec0-426a-ba9e-a3ccc379b07c -->

You can find the steady-state error of any linear loop, from any input. **Next:** [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]], which asks what happens when the plant's own numbers drift instead of the sensor's.

## Related
<!-- bite: 37a2ddb6-4b77-441f-8a0f-8228f68368d9 -->
- Previous: [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]] — error with a sensor in the feedback path, and why it can come out negative.

- [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]]: disturbance transfer functions.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: e53b6787-872b-44b2-81e8-1bd2cc97faf5 -->

**Level:** Intermediate. **Covers:** Error caused by a disturbance, and where an integrator must sit to remove it.

**Where it sits:** lesson 29 of 122, part 4 of 4 on steady-state error.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 8 (section 4 and the disturbance objective); worked examples after N. S. Nise. Numbers checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-19-` images from `scripts/diagrams/control_wave30.py`, which asserts every $G_e$, settled value and disturbance error before drawing.
