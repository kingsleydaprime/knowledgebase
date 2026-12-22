---
id: 57b35b19-1574-48d1-a572-56c1be2e24e6
---

# Time Response 3: Dominant Poles and Time Delay

[[control-theory/20-time-response-2|Lesson 20]]'s formulas were exact for perfect first- and second-order systems. When can they still be trusted on a real plant with more poles — and what ruins them completely?

## Before you start
<!-- bite: 78a404c3-ac10-4229-ab28-4be176c3291d -->

You should have read [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]], and be able to work out overshoot and settling time from $\zeta$ and $\omega_n$.

After this lesson you will be able to:

1. decide when a high-order system can be treated as second order;
2. explain why delay is so harmful, estimate its effect with the Padé approximation, and list where delay comes from;
3. read a first-order-plus-dead-time model off a step test, and judge how hard the plant is to control.

## What dominant poles, delay and step tests are
<!-- bite: 53e463dc-4034-4c89-9db0-82f09ad75821 -->

[[control-theory/20-time-response-2|Lesson 20]]'s formulas are for perfect first- and second-order systems. Real plants have more poles than that, so the first question is when the formulas still work. The second is the enemy hiding in every real loop: delay. And the third is practical: how to get a model from a measured response when you can't derive one.

## Think of it like this
<!-- bite: 6bbaf73e-2e7e-47cc-8852-079bb47ec343 -->

You're in a shower with a slow tap. You turn it hotter and nothing happens, so you turn it more. Then both turns arrive at once and you're scalded, so you turn it cold, and the same thing happens the other way. The tap isn't the problem; the delay between turning and feeling is.

**Where the analogy stops working.** In the shower you eventually learn to wait. A controller only waits if it was designed to, and the only cure for delay is a slower loop or a model that predicts what the delayed output will be.

## Terms used in dominant poles, delay and step tests
<!-- bite: 07aecb1d-c734-455a-a12d-309cea89052b -->

1. **Dominant poles**: These are the poles closest to the imaginary axis. They die out slowest, so they shape most of the response.
2. **Dead time $\theta$**: This is also called the **delay**. It is the flat gap at the start of a step response before anything moves.
3. **Padé approximation**: This is a polynomial stand-in for a delay, $(1 - sT/2)/(1 + sT/2)$ for $e^{-sT}$. It is exact at steady state and close at low frequency, and wrong at high frequency.
4. **First-order-plus-dead-time model**: This is also written $Ke^{-\theta s}/(\tau s + 1)$. It is the three-number model read off a step test: gain $K$, dead time $\theta$, time constant $\tau$.

## Dominant poles
<!-- bite: db13cde3-5b89-422a-a374-3112262723bb -->

Here is the approximation that makes classical design work: **poles far to the left die out fast and barely matter; the response is dominated by the poles closest to the imaginary axis.**

Rule of thumb: if the other poles are at least **five times further left** than the dominant pair, treat the system as second order and use [[control-theory/20-time-response-2|lesson 20]]'s formulas.

## Dominant poles: an example
<!-- bite: 98db8c31-9255-47d7-abbc-bd0fba85e9e1 -->

Here is a pair at $-0.5 \pm 0.87j$, alone and with a third pole added at two different places.

![Step responses of a second-order system with poles at minus 0.5 plus or minus 0.87j, alone, with an extra pole at minus 5, and with an extra pole at minus 1. The pole at minus 5 barely changes the curve; the pole at minus 1 slows it noticeably and cuts the overshoot.](images/ct-dominant-poles.svg)

The extra pole at $-5$ is ten times further left than the pair's real part ($-0.5$), and the curve hardly changes. The one at $-1$ is only twice as far, and it slows the response and cuts the overshoot. This is the first thing to check when a system doesn't behave as designed: a neglected pole or an unmodelled delay has crept close enough to matter.

## Worked example 1: when a third pole may be ignored
<!-- bite: 93c1b2fb-d2f2-46e1-9601-44e75c231bc6 -->

**Formula.** If every other pole is at least five times further left than the dominant pair's real part, treat the system as second order.

**Knowns:** dominant pair $-1 \pm 1.7j$ (real part $-1$). Variant A adds a pole at $-8$; variant B adds one at $-3$ instead.

**Want:** for each variant, may the pair's formulas be used, and how much does the peak move $= ?$

## Worked example 1 continued: when a third pole may be ignored
<!-- bite: b7b88140-64cd-4309-a3ad-b262a789e553 -->

**Put in the values.** Variant A: $|-8|/|-1| = 8$, more than five times, so yes — simulated peak moves from **1.158** (pair alone) to **1.152**, a change under 1%. Variant B: ratio 3, below the rule, so no — peak falls to **1.118** and the peak comes later. The rule of thumb is doing real work: 8 times is invisible, 3 times is not.

![Step responses of poles at minus 1 plus or minus 1.7j alone peaking at 1.158, with an extra pole at minus 8 peaking at 1.152, and with an extra pole at minus 3 peaking at 1.118.](images/ct-w30-15-we1-dom.svg)

## Time delay
<!-- bite: fc5795aa-a20e-46d3-984a-1a1b253bda9d -->

A pure delay of $T$ seconds has transfer function

$$G_{delay}(s) = e^{-sT}$$

It doesn't change how big a signal is at any frequency, but it shifts it later, and the faster the signal wobbles, the bigger that shift is as a fraction of a wobble. [[control-theory/45-frequency-response-3|Lesson 45]] shows this is exactly what eats a loop's safety margin, while giving nothing back.

For analysis, $e^{-sT}$ is often replaced by a ratio of polynomials, the **Padé approximation**:

$$e^{-sT} \approx \frac{1 - sT/2}{1 + sT/2}$$

Look at the numerator: a zero at $s = +2/T$, in the right half plane. So delay behaves like the wrong-way plants of [[control-theory/04-modelling-2|lesson 04]], with the same speed limit.

## Worked example 2: the Padé zero of a delay
<!-- bite: 3068b6e1-6620-47fa-b40f-2b385f3f8f52 -->

**Formula.** $e^{-sT} \approx (1 - sT/2)/(1 + sT/2)$: a pole at $-2/T$ and a zero at $+2/T$.

**Knowns:** delay $T = 0.4$ s.

**Want:** the Padé pole and zero, and the phase of each form at $\omega = 2.5$ rad/s $= ?$

## Worked example 2 continued: the Padé zero of a delay
<!-- bite: 53bf5130-1fd3-4f9f-b50c-095c7c5f16c1 -->

**Put in the values.** Pole $-2/0.4 = \mathbf{-5}$, zero $+2/0.4 = \mathbf{+5}$ — in the right half plane, like the wrong-way plants of [[control-theory/04-modelling-2|lesson 04]]. Phase at $\omega = 2.5$: true delay $-\omega T = -1.0$ rad $= \mathbf{-57.3°}$; Padé $-2\tan^{-1}(\omega T/2) = -2\tan^{-1}(0.5) = \mathbf{-53.1°}$. Close at this frequency, which is the point of the approximation; the slip is to place the zero on the left by habit.

![Phase against frequency for a true 0.4 second delay falling linearly and its Pade form flattening away, marked minus 57.3 degrees and minus 53.1 degrees at 2.5 radians per second.](images/ct-w30-15-we2-pade.svg)

## Where delay comes from
<!-- bite: e8a2a48b-ce47-42ac-a00d-ff36eb6aaee7 -->

All of these count, and they add up:

1. **Transport**: fluid travelling down a pipe, material on a conveyor.
2. **Sensors**: processing and filtering take time.
3. **Computation**: the controller takes time to calculate.
4. **Sampling**: a digital controller holds each command for one sample period, an average delay of half a sample. → [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]]
5. **Networks**: messages between parts of a distributed system.

Delay is why cloud autoscaling oscillates: new servers take minutes to boot, so the controller keeps adding more while the first batch is still starting. The classic remedy is the **Smith predictor**: use a model to predict what the delayed output *will* be and control against the prediction. It works well when the delay is known and steady, and badly when it isn't.

## Check your understanding
<!-- bite: 063b914e-de7f-4dcc-aaee-1e77ed5274d3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f3a9c021" -->
   A system has poles at $-1 \pm 2j$ and $-12$. Can you use second-order formulas from the pair?

   - [x] Yes: $-12$ is more than five times further left than $-1$
   - [ ] No: any third pole breaks the formulas
   - [ ] No: the third pole is real
   - [ ] Only if the third pole is on the imaginary axis

   <details><summary>Answer</summary>

   Yes. The pair's real part is $-1$, and $-12$ is twelve times further left, so it dies away quickly and the pair dominates.

   </details>

2. <!-- q: exact id="b6f2e8a1" answer="20" -->
   A loop has a pure delay of 0.1 s. Using the Padé approximation $e^{-sT} \approx (1 - sT/2)/(1 + sT/2)$, where is the right-half-plane zero?

   <details><summary>Answer</summary>

   At $s = 2/T = 20$. That zero caps the loop's speed, like any right-half-plane zero.

   </details>

## Check your understanding: worked problems
<!-- bite: 8f1d3db6-297f-4935-a490-366d3fd34313 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="5ec261ce" answer="7.5" -->
   A dominant pair has real part $-2$. An extra pole sits at $-15$. What is the ratio of the extra pole's distance to the pair's real part, and does it pass the five-times rule?

   <details><summary>Answer</summary>

   Ratio $= 15/2 = \mathbf{7.5}$, which is more than five times, so the pair's formulas may be used.

   </details>

2. <!-- q: exact id="119eca84" answer="8" -->
   A loop has a pure delay of $T = 0.25$ s. Using the Padé approximation, where is its right-half-plane zero?

   <details><summary>Answer</summary>

   Zero at $s = 2/T = 2/0.25 = \mathbf{8}$, in the right half plane.

   </details>

## Before moving on
<!-- bite: aafad689-04a2-4e02-86ea-1fe9206c37e9 -->

You can tell when a third pole can be ignored and what a delay does to a loop. **Next:** [[control-theory/22-time-response-4|22 — Time Response 4: Reading a Step Test]], which reads a model straight off a recorded step test, the way most real plants are modelled.

## Related
<!-- bite: c0956efa-ed97-4488-b589-3365178a3f40 -->
- Previous: [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]] — the formulas this lesson stretches to real plants.

- [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]]: delay and phase margin.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: a256fd5f-fc54-4505-90e6-6a37f183183a -->

**Level:** Intermediate. **Covers:** When a high-order plant acts like a second-order one, and why delay is so harmful.

**Where it sits:** lesson 21 of 122, part 3 of 4 on time response.

**Source:** `[reference]`, assembled from standard control texts. Diagrams and numbers from `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-15-` images from `scripts/diagrams/control_wave30.py`, which asserts every ratio, zero and step-test number before drawing.
