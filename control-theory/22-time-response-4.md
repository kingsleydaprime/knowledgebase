---
id: a413a63b-bb16-40de-97f0-9648f2fd034a
---

# Time Response 4: Reading a Step Test

**Reading a step test is fitting a simple model, such as a gain, a time constant and a delay, to a recorded step response.**

## Before you start
<!-- bite: 97b55a05-3e64-4a5f-9cc3-5a479c65b0b6 -->

You should have read [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]], which covered when a high-order plant acts like a second-order one, and why delay is so harmful. This lesson carries straight on from it.

## What reading a step test is
<!-- bite: e44bc258-a10c-49f8-ae95-6a0474dbb771 -->

Time Response 3 showed when far-off poles can be ignored and why delay can't. How do you get a model at all when all you have is a recorded step?

## Reading a real step test
<!-- bite: 5fdca932-1d60-4a4e-9c37-029cc37483f0 -->

This is the practical skill: getting a model from data. Step the input of an unknown plant and record the output.

![A step test of a process with gain 2, dead time 3 seconds and time constant 10 seconds: the output stays flat for 3 seconds, then rises; the steepest tangent crosses the starting level at 3 seconds and the final value at 13 seconds, and the output settles at 2.](images/ct-step-test.svg)

## Reading the step test: the numbers
<!-- bite: 552d9895-8a99-4318-bd6f-392a4ebd92e6 -->

From that picture, read off three numbers:

1. **Dead time $\theta$**: the flat bit before anything happens. Here 3 s.
2. **Time constant $\tau$**: draw the steepest tangent; from where it leaves the start level to where it meets the final value is $\tau$. Here $13 - 3 = 10$ s.
3. **Gain $K$**: final change divided by step size. Here 2.
4. For an oscillating response, overshoot gives $\zeta$ ([[control-theory/20-time-response-2|lesson 20]]'s table) and the wobble period gives $\omega_d$.

That gives $G(s) = 2e^{-3s}/(10s + 1)$, enough to design a controller. This is what Ziegler–Nichols tuning does ([[control-theory/34-pid-control-3|lesson 34]]).

**The ratio $\theta/\tau$ is the most useful number** from the test: below about 0.2 the loop is easy; above about 1 it's genuinely hard, and no PID tuning will make it fast. Here it is 0.3.

## Worked example 3: a step test, read off with fresh numbers
<!-- bite: 78e7a4a2-f83f-42ed-a71f-a304e10d1afd -->

**Formula.** $K = $ output change / input step; $\theta = $ length of the flat start; $\tau = $ where the steepest tangent meets the final value, minus $\theta$.

**Knowns:** input steps by 4 units; output stays flat for 2 s, its steepest tangent meets the final value at 9 s, and it settles 12 units higher.

**Want:** $K$, $\theta$, $\tau$, the model, and $\theta/\tau = ?$

## Worked example 3 continued: a step test, read off with fresh numbers
<!-- bite: e04c9045-930c-48f3-9d5d-661a7e10643c -->

**Put in the values.** $K = 12/4 = \mathbf{3}$; $\theta = \mathbf{2}$ s; $\tau = 9 - 2 = \mathbf{7}$ s. Model: $G(s) = \mathbf{3e^{-2s}/(7s + 1)}$. Difficulty ratio $\theta/\tau = 2/7 = \mathbf{0.286}$ — moderate: controllable, but speed is already capped by the delay.

![Step test with input step 4 and output settling at 12 after a flat 2 seconds, tangent meeting the top at 9 seconds, giving gain 3, dead time 2 and time constant 7.](images/ct-w30-15-we3-step.svg)

## Runnable check: simulate that step test
<!-- bite: b5ac0b17-0d99-4d3b-85c2-23b306ca6b22 -->

The same plant, $3e^{-2s}/(7s + 1)$, stepped by 4, as explicit steps. Save as `step_test.py` and run `python3 step_test.py` from its folder — no imports needed:

```python
# step_test.py — run: python3 step_test.py
theta, tau, K, step = 2.0, 7.0, 3.0, 4.0
for t in range(0, 31, 2):
    if t in (0, 2, 4, 6, 8, 10, 20, 30):
        y = 0.0 if t < theta else K * step * (1 - 2.718281828 ** (-(t - theta) / tau))
        print(f"t={t:2d} s  y={y:5.2f}")
```

You should see:

```text
t= 0 s  y= 0.00
t= 2 s  y= 0.00
t= 4 s  y= 2.98
t= 6 s  y= 5.22
t= 8 s  y= 6.91
t=10 s  y= 8.17
t=20 s  y=11.08
t=30 s  y=11.78
```

At $t = 2 + 7 = 9$ s it has covered 63% of 12, about 7.6 — the tangent construction in worked example 3, recovered from the simulation.

## Worked example 4: zeta and omega_n from an oscillating trace
<!-- bite: 2816bd83-a4f5-4bcf-ba72-12b25ec3f3ac -->

**Formula.** From overshoot fraction $M_p$: $\zeta = -\ln M_p / \sqrt{\pi^2 + (\ln M_p)^2}$. From peak time: $\omega_d = \pi/t_p$, then $\omega_n = \omega_d/\sqrt{1-\zeta^2}$.

**Knowns:** a step response peaks at 1.25 (25% overshoot) at $t_p = 1.2$ s, then settles at 1.

**Want:** $\zeta$, $\omega_d$ and $\omega_n = ?$

## Worked example 4 continued: zeta and omega_n from an oscillating trace
<!-- bite: 94cf46d7-93b5-47eb-b60d-cc1761fe0de7 -->

**Put in the values.** $\ln 0.25 = -1.386$, so $\zeta = 1.386/\sqrt{9.870 + 1.922} = 1.386/3.433 = \mathbf{0.404}$. $\omega_d = \pi/1.2 = \mathbf{2.62}$ rad/s. $\omega_n = 2.62/\sqrt{1 - 0.404^2} = 2.62/0.915 = \mathbf{2.86}$ rad/s. The slip is to read $\omega_d$ off as $\omega_n$: [[control-theory/20-time-response-2|lesson 20]]'s table separates them by that square root.

![Oscillating step response peaking at 1.25 at 1.2 seconds, giving damping ratio 0.404 and natural frequency 2.86 radians per second.](images/ct-w30-15-we4-osc.svg)

## Common pitfalls
<!-- bite: 7d27d4a4-cfc0-4e5a-990c-d93b9ee367c2 -->

1. **Applying second-order formulas when a third pole is close.** Check the five-times rule first.
2. **Ignoring small delays.** Sensor filtering plus computing plus sampling adds up, and it all costs margin.
3. **Measuring $\tau$ from $t = 0$.** Measure it from the end of the dead time.

4. **Judging difficulty from $\theta$ alone.** A 2 s dead time with a 40 s time constant is easy; the ratio $\theta/\tau$ is the number that matters.
5. **Trusting the Padé form at high frequency.** Its phase flattens toward $-180°$ while a true delay keeps falling; use it near the frequencies you care about.
6. **Reading $\tau$ from $t = 0$ on a delayed trace.** Worked example 3: $9 - 2 = 7$ s, not 9 s. The subtraction is the whole method.

## Limits: approximations with addresses
<!-- bite: 18e631a9-0958-4aca-95da-f57554b54712 -->

- **The five-times rule is a rule of thumb, not a theorem.** Worked example 1 shows the peak barely moving at 8 times and visibly moving at 3; near the boundary, simulate.

- **Padé is a low-frequency stand-in.** It matches a delay's phase well below about $1/T$ and increasingly badly above it.

- **A step-test model is local.** $K$, $\theta$ and $\tau$ belong to the operating point and step size used; a much bigger step on a nonlinear plant gives different numbers.

## Check your understanding
<!-- bite: e5e8b48e-4abb-4f88-b9c9-4ece63533e8f -->

Try each one before you open the answer.

1. <!-- q: gap id="7e0b2d94" answers="5;12;3" -->
   A step test: the output stays flat for 5 s, the steepest tangent meets the final value at 17 s, and a step of 2 units moves the output by 6 units. The dead time is ___ s, the time constant is ___ s and the gain is ___.

   <details><summary>Answer</summary>

   Dead time 5 s; time constant $17 - 5 = 12$ s; gain $6/2 = 3$.

   </details>

2. <!-- q: mcq id="5d0a7c39" -->
   A step test gives dead time 8 s and time constant 6 s. How hard is this plant to control?

   - [ ] Easy: $\theta/\tau$ is below 0.2
   - [ ] Moderate: $\theta/\tau$ is about 0.5
   - [x] Hard: $\theta/\tau$ is above 1, and no PID tuning will make it fast
   - [ ] It can't be judged from a step test

   <details><summary>Answer</summary>

   $\theta/\tau = 8/6 = 1.33$, above 1: delay-dominated and genuinely hard.

   </details>

## Check your understanding: worked problems
<!-- bite: 261a5f7e-f449-47d8-bf1f-859c55c7f041 -->

Work each one out on paper first, then type your answer.

1. <!-- q: gap id="1b0a6cc5" answers="4;7;5" -->
   A step test: output flat for 4 s, steepest tangent meets the final value at 11 s, an input step of 2 moves the output by 10. Dead time ___ s, time constant ___ s, gain ___.

   <details><summary>Answer</summary>

   Dead time 4 s; $\tau = 11 - 4 = 7$ s; $K = 10/2 = 5$. Note $\tau$ starts when the tangent leaves the flat part, not at $t = 0$.

   </details>

2. <!-- q: exact id="e8dd02d5" answer="0.5" -->
   A step test gives dead time $\theta = 3$ s and time constant $\tau = 6$ s. What is $\theta/\tau$?

   <details><summary>Answer</summary>

   $\theta/\tau = 3/6 = \mathbf{0.5}$ — neither the easy case (below about 0.2) nor the hard one (above about 1).

   </details>

3. <!-- q: sketch id="c6f1461a" -->
   Sketch the step response of $G(s) = 1.5e^{-4s}/(6s + 1)$ to an input step of 2 from rest. Mark the flat start, the time it reaches 63% of its final value, and the final value.

   <details><summary>Answer</summary>

   ![Answer step response flat for 4 seconds then rising with time constant 6 seconds to a final value of 3, passing 1.90 at 10 seconds.](images/ct-w30-15-sketch.svg)

   What to check:
   - Flat at zero until $t = 4$ s: the dead time comes first.
   - Final value $= 1.5 \times 2 = 3$.
   - 63% of 3 is 1.90, reached one time constant after the delay, at $t = 4 + 6 = 10$ s, not at 6 s.

   </details>

## Before moving on
<!-- bite: c3b0587c-ae67-450a-85bf-e599a8226ab0 -->

You can check the dominant-pole rule, cost a delay and fit a model to a step test. **Next:** [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]. Every response so far has settled down. Raise the gain far enough and it won't: the next lesson says exactly when a loop goes unstable, and how to check before it happens.

## Related
<!-- bite: 15ec2b66-1c08-47e8-b5a4-6fdf7d23ce1c -->
- Previous: [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]] — when a high-order plant acts like a second-order one, and why delay is so harmful.

- [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]]: delay and phase margin.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 7c551460-e258-426a-b2aa-8b8731b0aa33 -->

**Level:** Intermediate. **Covers:** Getting a model from a recorded step test: dead time, time constant and gain, and the damping from a trace that rings.

**Where it sits:** lesson 22 of 122, part 4 of 4 on time response.

**Source:** `[reference]`, assembled from standard control texts. Diagrams and numbers from `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-15-` images from `scripts/diagrams/control_wave30.py`, which asserts every ratio, zero and step-test number before drawing.
