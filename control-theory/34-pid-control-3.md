---
id: df292e0f-0d02-420a-997d-be82ec7a94a0
---

# PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda

[[control-theory/32-pid-control-1|Lesson 32]] said what each PID term does, but not what numbers to put in. How do you choose the three gains — and turn the law into code that survives real hardware?

## Before you start
<!-- bite: 5439fe56-c042-458e-912c-bce4841418c1 -->

You should have read [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]], and be able to read dead time, time constant and gain off a step test ([[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]]). You need Python 3 for the worked example; no libraries.

After this lesson you will be able to:

1. tune a loop by hand, and with the Ziegler–Nichols and lambda recipes;
2. say why Ziegler–Nichols is only a starting point;
3. write a discrete PID with anti-windup, a filtered derivative on the measurement and setpoint weighting, and run it on a simulated plant;
4. explain cascade control and when PID isn't enough.

## What PID tuning and implementation are
<!-- bite: 1237d04b-046d-4596-b528-88bacb86c089 -->

[[control-theory/32-pid-control-1|Lesson 32]] said what each term does. Now the two practical questions: what numbers to put in, and how to write the code. Both matter equally. A well-tuned PID with no anti-windup still overshoots wildly, and perfect code with bad gains still oscillates. We'll finish by running the car's controller as a real program.

## Think of it like this
<!-- bite: 6aca066c-3b3e-4ab7-bdb7-a4e02ca469ef -->

Tuning a PID is like adjusting a shower with three knobs: one for how hard you react, one for how patient you are, one for how much you look ahead. There are recipes that get you close quickly, then you nudge each knob and watch.

**Where the analogy stops working.** In a shower the knobs barely affect each other. In a PID they do: more I usually means you need less P, and the recipes only know the plant through two or three numbers, so they are a starting point, never the answer.

## Terms used in tuning and implementation
<!-- bite: 45846fca-fbe6-4074-9f15-260e6af6eae8 -->

1. **Ultimate period $T_u$**: This is the oscillation period at the ultimate gain $K_u$, when the loop rings steadily. It is measured by raising gain until sustained oscillation starts.
2. **Integral time $T_i$** and **derivative time $T_d$**: These are times, with $K_i = K_p/T_i$ and $K_d = K_pT_d$. Recipes quote gains in this form; code usually wants $K_i$ and $K_d$ directly.
3. **Lambda $\lambda$**: This is the closed-loop time constant you *ask for* in lambda tuning, in seconds. Bigger $\lambda$, slower and calmer loop.
4. **Cascade control**: This is two loops, one inside the other: the outer loop's output is the inner loop's setpoint. The inner loop must be 5 to 10 times faster.
5. **Setpoint weighting $\beta$**: This multiplies only the reference in the proportional term, $K_p(\beta r - y)$. Lower $\beta$ softens setpoint steps without touching disturbance response.
6. **Bumpless transfer**: This is switching manual-to-automatic (or changing gains) without a jump in the output, by setting the integral state to match.

## What each knob does
<!-- bite: 31ac06a3-3195-4545-b6a6-e528def5d10a -->

These are trends, not guarantees, because the terms interact:

| Increase | Rise time | Overshoot | Settling | Offset | Stability |
| --- | --- | --- | --- | --- | --- |
| $K_p$ | faster | worse | small change | smaller | worse |
| $K_i$ | faster | worse | worse | **removed** | worse |
| $K_d$ | small change | better | better | none | better |

## Tuning by hand
<!-- bite: 70e2d9a8-f4dd-4b8a-ad8e-a93a511f549c -->

The method to use when you can experiment on the plant:

1. Set $K_i = 0$ and $K_d = 0$.
2. Raise $K_p$ until the loop oscillates steadily. Note that gain: it's $K_u$.
3. Halve it. You now have a stable P controller with an offset.
4. Add $K_i$, raising it until the offset goes away quickly enough. Too much and it hunts slowly.
5. Add $K_d$ only if you need less overshoot and the sensor is clean. Back off when the output gets jittery.
6. **Test against a disturbance, not just a setpoint change.** They are different problems, and a loop tuned for one can be poor at the other.

## Ziegler–Nichols: two recipes
<!-- bite: 775ceaeb-e065-49dc-95d9-eccce2ee11e2 -->

The classic recipes, from 1942. Here $T_i$ and $T_d$ are times, with $K_i = K_p/T_i$ and $K_d = K_pT_d$.

**Closed loop.** Find $K_u$ and the oscillation period $T_u$ as in step 2 above:

| Controller | $K_p$ | $T_i$ | $T_d$ |
| --- | --- | --- | --- |
| P | $0.5K_u$ | | |
| PI | $0.45K_u$ | $T_u/1.2$ | |
| PID | $0.6K_u$ | $T_u/2$ | $T_u/8$ |

**Open loop.** From a step test, read gain $K$, dead time $\theta$ and time constant $\tau$:

| Controller | $K_p$ | $T_i$ | $T_d$ |
| --- | --- | --- | --- |
| P | $\tau/(K\theta)$ | | |
| PI | $0.9\tau/(K\theta)$ | $3.3\theta$ | |
| PID | $1.2\tau/(K\theta)$ | $2\theta$ | $0.5\theta$ |

## Ziegler–Nichols: worked, and its warning
<!-- bite: 2f690431-216f-4263-ace8-8cef312985d5 -->

Take [[control-theory/22-time-response-4|lesson 22]]'s step test: $K = 2$, $\theta = 3$ s, $\tau = 10$ s. Predict the PID gains before reading on.

$K_p = 1.2 \times 10/(2 \times 3) = 2$, $T_i = 2 \times 3 = 6$ s, $T_d = 0.5 \times 3 = 1.5$ s. So $K_i = 2/6 = 0.33$ and $K_d = 2 \times 1.5 = 3$.

Remember this one: **Ziegler–Nichols is aggressive.** It aims for each oscillation peak to be a quarter of the last, which means roughly 25% overshoot and thin stability margins. Treat it as a starting point: halve the gain, then tune from there. And never run the closed-loop test on anything where steady oscillation is dangerous.

For plants with a lot of dead time ($\theta/\tau > 0.3$), the **Cohen–Coon** recipe does better.

## Worked example 1: Ziegler-Nichols from a step test, fresh numbers
<!-- bite: e5d36995-07a9-4b2b-bd88-fad7645cac61 -->

**Formula.** Open-loop PID: $K_p = 1.2\tau/(K\theta)$, $T_i = 2\theta$, $T_d = 0.5\theta$; then $K_i = K_p/T_i$, $K_d = K_pT_d$.

**Knowns:** step test: plant gain $K = 1.5$, dead time $\theta = 2$ s, time constant $\tau = 12$ s.

**Want:** the PI and PID gains $= ?$

## Worked example 1 continued: Ziegler-Nichols from a step test, fresh numbers
<!-- bite: d5cf079d-cf72-4cc2-8ac4-cd56010f8277 -->

**Put in the values.** PID: $K_p = 1.2 \times 12/(1.5 \times 2) = 14.4/3 = \mathbf{4.8}$; $T_i = \mathbf{4}$ s so $K_i = 4.8/4 = \mathbf{1.2}$; $T_d = \mathbf{1}$ s so $K_d = 4.8 \times 1 = \mathbf{4.8}$. (PI row, for comparison: $K_p = 0.9\tau/(K\theta) = \mathbf{3.6}$, $T_i = 3.3\theta = \mathbf{6.6}$ s, $K_i = \mathbf{0.55}$.) Remember the warning below: these are starting gains, typically halved before use.

![Bar chart of Ziegler-Nichols open-loop gains for K equals 1.5, theta equals 2 and tau equals 12, showing PI Kp 3.6 and PID Kp 4.8, Ki 1.2 and Kd 4.8.](images/ct-w30-22-we1-znopen.svg)

## Worked example 2: Ziegler-Nichols from the ultimate gain
<!-- bite: a58fe340-afb2-4097-9a2f-173ff35f617b -->

**Formula.** Closed-loop PID: $K_p = 0.6K_u$, $T_i = T_u/2$, $T_d = T_u/8$; then $K_i = K_p/T_i$, $K_d = K_pT_d$.

**Knowns:** steadily oscillating loop at $K_u = 12$ with period $T_u = 6$ s.

**Want:** the PI and PID gains $= ?$

## Worked example 2 continued: Ziegler-Nichols from the ultimate gain
<!-- bite: cc9ff394-dee2-420e-8bc3-ae691a2f63c1 -->

**Put in the values.** PID: $K_p = 0.6 \times 12 = \mathbf{7.2}$; $T_i = 6/2 = \mathbf{3}$ s, $K_i = 7.2/3 = \mathbf{2.4}$; $T_d = 6/8 = \mathbf{0.75}$ s, $K_d = 7.2 \times 0.75 = \mathbf{5.4}$. PI row: $K_p = 0.45 \times 12 = \mathbf{5.4}$, $T_i = 6/1.2 = \mathbf{5}$ s, $K_i = 5.4/5 = \mathbf{1.08}$. Never run this identification test on a plant where steady oscillation is dangerous — that caveat is part of the recipe.

![Bar chart of Ziegler-Nichols closed-loop gains for ultimate gain 12 and period 6 seconds, showing PI Kp 5.4 and PID Kp 7.2, Ki 2.4 and Kd 5.4.](images/ct-w30-22-we2-znclosed.svg)

## Lambda tuning
<!-- bite: 0a8a0b2b-846c-4ddf-ba09-38c33925aa79 -->

What modern process control actually uses. You choose the closed-loop time constant $\lambda$ you want, and the gains follow from the model. For a first-order-plus-dead-time plant:

$$K_p = \frac{\tau}{K(\lambda + \theta)}, \qquad T_i = \tau$$

Same plant, asking for $\lambda = 6$ s: $K_p = 10/(2 \times 9) = 0.56$ and $T_i = 10$ s. Much gentler than Ziegler–Nichols.

The appeal is that $\lambda$ means something physical: "I want this loop to settle in about 30 seconds" instead of a bare number. A larger $\lambda$ is slower and more robust. When you have a model, this is the recommended default.

## Worked example 3: lambda tuning: choosing the speed you ask for
<!-- bite: 188ac3db-cd38-4951-9c16-a07b50b14ed3 -->

**Formula.** $K_p = \tau/[K(\lambda + \theta)]$, $T_i = \tau$, so $K_i = K_p/\tau$.

**Knowns:** plant $K = 3$, $\theta = 2$ s, $\tau = 15$ s. Compare asking for $\lambda = 3$ s against $\lambda = 8$ s.

**Want:** $K_p$ (and $K_i$) for each $\lambda = ?$

## Worked example 3 continued: lambda tuning: choosing the speed you ask for
<!-- bite: 2fc75e0b-61e0-4855-903e-d897e14b20a0 -->

**Put in the values.** $\lambda = 8$: $K_p = 15/[3 \times (8 + 2)] = 15/30 = \mathbf{0.5}$, $K_i = 0.5/15 = \mathbf{0.033}$. $\lambda = 3$: $K_p = 15/[3 \times 5] = \mathbf{1.0}$, twice as aggressive. The slip is choosing $\lambda$ smaller than the dead time and expecting speed: the delay caps what any tuning can ask for, and $\lambda$ below $\theta$ mostly buys overshoot.

![Curve of lambda-tuning Kp equals 15 over 3(lambda plus 2) falling from 1.0 at lambda equals 3 seconds to 0.5 at lambda equals 8 seconds.](images/ct-w30-22-we3-lambda.svg)

## Seeing lambda against Ziegler–Nichols
<!-- bite: f1ccfa35-4c45-4704-aadc-dc0d8404deaf -->

![The plant 2e^(-3s)/(10s + 1) after a unit setpoint step. Ziegler-Nichols PID, Kp = 2, Ti = 6 s, Td = 1.5 s: 49 percent overshoot and ringing. Lambda PI with lambda = 6 s, Kp = 0.56, Ti = 10 s: a smooth rise with no overshoot, within 2 percent by 24 s.](images/sweep-lambda-vs-zn.svg)

Both tunings on the same plant, simulated. The Ziegler–Nichols gains (red) shoot up to 1.49 and ring before settling. That's even more than the "roughly 25%" warning: the recipe aims for swings that die quickly, and a setpoint step on this plant overshoots by more. The lambda PI (green) rises smoothly, never overshoots, and is within 2% by 24 s. Slower to start, calmer all the way.

## Check your understanding
<!-- bite: 1497bc1b-56ad-4f74-aa2c-ee41bb9d40de -->

Try each one before you open the answer.

1. <!-- q: exact id="0d4b7e19" answer="4" -->
   A step test gives $K = 1.5$, $\theta = 2$ s, $\tau = 10$ s. What is the Ziegler–Nichols open-loop PID gain $K_p$?

   <details><summary>Answer</summary>

   $K_p = 1.2\tau/(K\theta) = 12/3 = 4$. If you got 3, you used the PI factor 0.9 instead of 1.2.

   </details>

2. <!-- q: exact id="e7c3a5f2" answer="5" -->
   Closed-loop Ziegler–Nichols: a loop oscillates steadily at $K_u = 8$ with period $T_u = 10$ s. What is the PID integral time $T_i$, in seconds?

   <details><summary>Answer</summary>

   $T_i = T_u/2 = 5$ s. (And $K_p = 0.6 \times 8 = 4.8$, $T_d = 10/8 = 1.25$ s.)

   </details>

3. <!-- q: exact id="a3f8c6d0" answer="0.5" accept="1/2" -->
   Lambda tuning on a plant with $K = 4$, $\theta = 1$ s, $\tau = 10$ s, asking for $\lambda = 4$ s. What is $K_p$?

   <details><summary>Answer</summary>

   $K_p = \tau/(K(\lambda + \theta)) = 10/(4 \times 5) = 0.5$, with $T_i = 10$ s.

   </details>

## Check your understanding: worked problems
<!-- bite: 8676dc34-77a4-40b9-b7a2-f78a5f0edb8d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="d3001896" answer="2.25" -->
   A step test gives $K = 2$, $\theta = 3$ s, $\tau = 15$ s. What is the Ziegler-Nichols open-loop **PI** gain $K_p$?

   <details><summary>Answer</summary>

   $K_p = 0.9\tau/(K\theta) = 0.9 \times 15/(2 \times 3) = 13.5/6 = \mathbf{2.25}$. (The PID factor 1.2 would give 3.0 — a common slip.)

   </details>

2. <!-- q: exact id="1f443539" answer="1.5" -->
   Closed-loop Ziegler-Nichols: $K_u = 10$, $T_u = 8$ s. For the PID row, what is $K_i$ (with $K_p = 6$, $T_i = 4$ s)?

   <details><summary>Answer</summary>

   $K_p = 0.6 \times 10 = 6$; $T_i = T_u/2 = 4$ s; $K_i = K_p/T_i = 6/4 = \mathbf{1.5}$.

   </details>

3. <!-- q: exact id="569fbc31" answer="1.25" -->
   Lambda tuning on $K = 2$, $\theta = 2$ s, $\tau = 20$ s, asking for $\lambda = 6$ s. What is $K_p$?

   <details><summary>Answer</summary>

   $K_p = \tau/[K(\lambda + \theta)] = 20/[2 \times 8] = \mathbf{1.25}$, with $T_i = 20$ s.

   </details>

4. <!-- q: sketch id="cb31772e" -->
   Sketch the expected shape (not exact numbers) of a lambda-tuned PI response to a unit setpoint step on a plant with dead time $\theta = 2$ s, when $\lambda = 8$ s was asked for. Mark the dead time and the 63% point.

   <details><summary>Answer</summary>

   ![Answer sketch of a lambda tuning target shape, flat for 2 seconds then rising as 1 minus exp(-(t minus 2) over 8) with no overshoot, reaching 0.632 at 10 seconds.](images/ct-w30-22-sketch.svg)

   What to check:
   - Flat at zero until $t = \theta = 2$ s: no tuning moves output before the delay.
   - Then a smooth rise with no overshoot, the lambda PI target shape $1 - e^{-(t-2)/8}$.
   - 63% of the step (0.632) at $t = 2 + 8 = 10$ s; settled (98%) near $t = 2 + 4\times8 = 34$ s.

   </details>

## Before moving on
<!-- bite: 0781a8ee-7b51-4e04-b329-9ed60746ec9f -->

You can tune a PID by hand, by Ziegler–Nichols from a step test or the ultimate gain, and by lambda. **Next:** [[control-theory/35-pid-control-4|35 — PID Control 4: Setpoint Weighting, Implementation and Cascade]], which turns those gains into working code and shows the fixes real controllers need.

## Related
<!-- bite: 095057c1-a0f6-4825-854b-f3a0e4cc1797 -->
- Previous: [[control-theory/33-pid-control-2|33 — PID Control 2: The Derivative Term]] — what each gain tuned here actually does.

- [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]]: sampling the controller properly.
- [[control-theory/projects|Projects]]: tune a PID on a simulated plant with dead time.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 40ebdd61-11c9-479f-abf1-e47ee6c1e914 -->

**Level:** Intermediate. **Covers:** Choosing the three gains by hand, by the Ziegler–Nichols recipes and by lambda tuning.

**Where it sits:** lesson 34 of 122, part 3 of 4 on PID control.

**Source:** `[reference]`, assembled from standard control texts. The program was run as shown; its output and [[control-theory/32-pid-control-1|lesson 32]]'s figures come from the same controller in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-22-` images from `scripts/diagrams/control_wave30.py`, which asserts every Ziegler-Nichols, lambda and weighting number before drawing.
