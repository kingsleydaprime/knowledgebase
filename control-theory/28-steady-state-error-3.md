---
id: 5898cbf7-cf77-4aff-b6c9-1b0ed8304001
---

# Steady-State Error 3: Non-Unity Feedback

[[control-theory/26-steady-state-error-1|Lesson 26]] assumed the sensor feeds the output back perfectly and nothing else pushes the plant. What changes when the sensor lies a little — or a load pushes back?

## Before you start
<!-- bite: b5d70650-79bf-4dbd-a15a-2c8f810c3684 -->

You should have read [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]] and [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]] (disturbance inputs).

After this lesson you will be able to:

1. define the error of a non-unity feedback system and convert it to an equivalent unity-feedback system;
2. compute its steady-state error, including a negative one;
3. find the steady-state error caused by a step disturbance;
4. say which part of the loop must hold the gain or integrator to reject a disturbance.

## What non-unity feedback and disturbances do
<!-- bite: 2ba4b75d-e759-4de7-b66e-139f7f560465 -->

Lesson Steady-State Error 1 assumed unity feedback ($H = 1$) and a reference as the only input. Real loops break both: sensors have their own dynamics and gains, so $H \ne 1$, and disturbances act on the plant. This lesson extends the error calculation to both.

## Think of it like this
<!-- bite: b27e2bc8-1884-4d88-a8f6-d071f46bed6a -->

You're steering a boat towards a buoy using a compass that reads a few degrees off. You'll faithfully steer to where the compass says the buoy is, and miss the real one. A non-unity feedback path is like that compass. And a side current pushing the boat is a disturbance: how much it pushes you off depends on how hard you steer back, and on where your steering acts.

**Where the analogy stops working.** A compass error is a fixed offset. A feedback path $H(s)$ can also change with frequency, so it shapes the transient as well as the final value.

## Terms used in non-unity feedback and disturbances
<!-- bite: 25e7aaf0-0785-49cb-94d1-785f823e54c4 -->

1. **True error**: This is $E = R - C$, reference minus actual output. It is what you care about, and it is not always the signal fed into the comparison.
2. **Actuating signal**: This is $R - HC$, reference minus what the sensor reports. The error constants of [[control-theory/26-steady-state-error-1|lesson 26]] are defined for loops where this equals the true error, which needs $H = 1$.
3. **Equivalent unity-feedback path $G_e$**: This is a made-up forward path $G/(1 + GH - G)$ whose unity-feedback loop has the same closed-loop response as yours. Its error constants give the true error.
4. **Disturbance error $e_D$**: This is the steady offset a step disturbance leaves. To shrink it you grow the controller's steady gain, $\lim_{s\to0} G_1(s)$, before the disturbance entry point.

## The error with non-unity feedback
<!-- bite: ba7aa4e8-740b-41fb-a075-20095578dd56 -->

With forward path $G$ and feedback $H$, the actuating signal is $R - HC$, but the **error** we care about is still $E = R - C$: how far the output is from what we asked for. To use the error constants, rewrite the loop as unity feedback with an equivalent forward path $G_e$ chosen so that the closed loop is unchanged:

$$\frac{G_e}{1 + G_e} = \frac{G}{1 + GH} \quad\Longrightarrow\quad G_e(s) = \frac{G(s)}{1 + G(s)H(s) - G(s)}$$

Then find $K_p$, $K_v$ or $K_a$ from $G_e$ as before.

## Seeing the equivalent loop
<!-- bite: a7b6e1a8-bd43-4fb4-b1c5-445ad2819431 -->

![Top: the real loop, forward path G and sensor H in the feedback. Bottom: a unity-feedback loop with the equivalent forward path G_e = G/(1 + GH - G). Same closed-loop response; because the bottom loop has unity feedback, the error constants apply to G_e.](images/sweep-nonunity-equiv.svg)

Top: the loop you have, with the sensor $H$ in the feedback path. Bottom: a made-up loop with plain unity feedback and $G_e$ in front. The two give the same $C/R$, but only in the bottom one is the signal fed into the comparison the real output, so only there is "reference minus what's fed back" the true error. That's why the error constants are taken from $G_e$.

## Worked example 1: a constant sensor gain: the positive-error case
<!-- bite: 83988a6c-7fc3-4457-8502-f208a08a078b -->

**Formula.** Closed-loop DC gain is $G(0)/[1 + G(0)H]$; true error is $1 - C/R$ for a unit step. Cross-check with $G_e(0) = G(0)/[1 + G(0)H - G(0)]$ and $e_{ss} = 1/[1 + G_e(0)]$.

**Knowns:** $G(s) = 20/(s + 4)$, constant sensor $H = 2$, unit step.

**Want:** the settled output, the true error, and the $G_e$ cross-check $= ?$

## Worked example 1 continued: a constant sensor gain: the positive-error case
<!-- bite: 9c5162be-bbbc-4b64-909e-5340f7ab3bcc -->

**Put in the values.** $G(0) = 5$. Settled output $C = 5/(1 + 5 \times 2) = 5/11 = \mathbf{0.455}$, so $e_{ss} = 1 - 0.455 = \mathbf{0.545}$. Cross-check: $G_e(0) = 5/(1 + 10 - 5) = 5/6$, and $1/(1 + 5/6) = 6/11 = 0.545$. Same answer both ways — the sensor over-reports by 2, so the loop stops with the output barely half of what was asked.

![Step response of G equals 20 over (s plus 4) with sensor gain 2, settling at 0.455 against a unit reference for an error of 0.545.](images/ct-w30-19-we1-nonunity.svg)

## Worked: a negative error
<!-- bite: e69b3e2f-193f-4bc1-b8c9-0e3d7acdbff4 -->

$G(s) = \dfrac{100}{s(s + 10)}$ with $H(s) = \dfrac{1}{s + 5}$, and a unit step. First check stability: $1 + GH = 0$ gives $s^3 + 15s^2 + 50s + 100 = 0$, and Routh's cubic test $15 \times 50 > 100$ passes.

$$G_e = \frac{100(s + 5)}{s^3 + 15s^2 - 50s - 400}$$

This is type 0, with $K_p = G_e(0) = 500/(-400) = -1.25$, so

$$e_{ss} = \frac{1}{1 + K_p} = \frac{1}{-0.25} = -4$$

A negative error means the output settles **above** the reference: at 5 for a reference of 1. Predict why: the feedback path has DC gain $H(0) = 0.2$, so the loop "sees" only a fifth of the output, and keeps pushing until that fifth matches the reference.

## Seeing the output settle at 5
<!-- bite: fd7d5c2f-6146-438f-a79d-691f40a3c937 -->

![The loop G = 100/(s(s + 10)) with sensor H = 1/(s + 5), after a unit step: the output settles at 5, not 1, so the error is 1 - 5 = -4. The sensor passes only 0.2 of the output back.](images/sweep-negative-error.svg)

The worked loop, simulated. The output overshoots a little and settles at 5, four above the reference: that's $e_{ss} = -4$. The orange note on the right is the reason: the sensor's DC gain is $H(0) = 1/5 = 0.2$, and the loop is happy once $0.2 \times 5 = 1$ matches the reference.

## Worked example 2: a dynamic sensor: the negative-error case, with fresh numbers
<!-- bite: 89345e58-4655-48b6-80e8-feb092cf4382 -->

**Formula.** With an integrator in $G$, the loop drives $HC$ to $R$ in steady state, so $C$ settles at $1/H(0)$ and the error is $1 - 1/H(0)$ for a unit step.

**Knowns:** $G(s) = 60/[s(s + 6)]$, sensor $H(s) = 1/(s + 4)$, unit step. (Stability first: $1 + GH = 0$ gives $s^3 + 10s^2 + 24s + 60$, and $10 \times 24 > 60$.)

**Want:** $H(0)$, the settled output, and $e_{ss} = ?$

## Worked example 2 continued: a dynamic sensor: the negative-error case, with fresh numbers
<!-- bite: f8e89bbf-b633-4ba1-a237-2a7cbc6942a9 -->

**Put in the values.** $H(0) = 1/4 = \mathbf{0.25}$: the sensor passes back only a quarter of the output. The loop is satisfied when $0.25C = 1$, i.e. $C = \mathbf{4}$, so $e_{ss} = 1 - 4 = \mathbf{-3}$. Negative error, positive overshoot for good: the output settles *above* the reference, exactly as the worked example below found with different numbers.

![Step response of G equals 60 over s(s plus 6) with sensor 1 over (s plus 4), settling at 4 against a unit reference for an error of minus 3.](images/ct-w30-19-we2-neg.svg)

## Check your understanding
<!-- bite: 3b4f60dd-6ec2-46fa-9aa5-9e45949f525e -->

Try each one before you open the answer.

1. <!-- q: exact id="2e9b7f40" answer="0.52381" accept="11/21" sigfigs="3" -->
   A loop has $G(s) = 10/(s + 1)$ and a constant feedback gain $H = 2$. What is the steady-state error $R - C$ to a unit step?

   <details><summary>Answer</summary>

   $C/R = 10/(s + 21)$, so $C$ settles at $10/21$ and $e_{ss} = 1 - 10/21 = 11/21 = 0.524$. With $G_e = 10/(s + 11)$: $1/(1 + 10/11) = 11/21$ too.

   </details>

2. <!-- q: gap id="f3b8e061" answers="above|higher|over" -->
   A negative steady-state error means the output settles ___ the reference.

   <details><summary>Answer</summary>

   Above. $e = r - c < 0$ means $c > r$.

   </details>

3. <!-- q: open id="49e1c7a6" -->
   Why is the equivalent forward path $G_e = G/(1 + GH - G)$ needed for a non-unity feedback loop?

   <details><summary>Answer</summary>

   The error constants are defined for unity feedback, where the actuating signal equals the true error $R - C$. With $H \ne 1$ they differ. $G_e$ is the forward path of a unity-feedback loop with the same closed-loop transfer function, so its error constants give the true error.

   </details>

## Check your understanding: worked problems
<!-- bite: df333a37-c649-4172-b60f-710bb1385e5b -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="edec8ad4" answer="0.545455" sigfigs="3" -->
   A loop has $G(s) = 15/(s + 3)$ and constant feedback $H = 2$. What is the true steady-state error $R - C$ to a unit step?

   <details><summary>Answer</summary>

   $G(0) = 5$, settled $C = 5/(1 + 10) = 5/11$, so $e_{ss} = 1 - 5/11 = 6/11 = \mathbf{0.545}$.

   </details>

2. <!-- q: exact id="654f6d1d" answer="-0.333333" sigfigs="3" -->
   $G(s) = 20/(s + 5)$ with constant $H = 0.5$. Find $G_e(0)$ and hence the true error to a unit step.

   <details><summary>Answer</summary>

   $G(0) = 4$; $G_e(0) = 4/(1 + 2 - 4) = -4$; $e_{ss} = 1/(1 - 4) = -1/3 = \mathbf{-0.333}$. Negative: the loop under-reports, so the output settles above the reference.

   </details>

3. <!-- q: sketch id="308548ff" -->
   Sketch the unit step response of the loop $G(s) = 12/(s + 3)$ with constant sensor $H = 3$ in the feedback. Mark where it settles.

   <details><summary>Answer</summary>

   ![Answer step response of G equals 12 over (s plus 3) with sensor gain 3 settling at 0.308 against a unit reference.](images/ct-w30-19-sketch.svg)

   What to check:
   - Settled value: $G(0) = 4$, so $C = 4/(1 + 4 \times 3) = 4/13 \approx 0.308$.
   - True error $= 1 - 0.308 = 0.692$, positive: the sensor over-reads by 3, so the loop stops early.
   - Shape is first-order-like (one closed-loop pole at $-39$): fast rise, no overshoot.

   </details>

## Before moving on
<!-- bite: b134ebd3-9a14-4641-8096-b615b3527f0f -->

You can find the true error of a loop with a sensor in the feedback path, using the equivalent forward path. **Next:** [[control-theory/29-steady-state-error-4|29 — Steady-State Error 4: Disturbances]], because real loops are also pushed by loads and gusts, and the error those leave follows different rules.

## Related
<!-- bite: b298409c-cf5c-4700-9e24-ace5c70112ac -->
- Previous: [[control-theory/27-steady-state-error-2|27 — Steady-State Error 2: Error Constants Worked and Designing a Gain]] — the unity-feedback formulas this lesson extends.

- [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]]: disturbance transfer functions.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: c983581d-abfd-46ce-af0b-98732aa8ff4b -->

**Level:** Intermediate. **Covers:** Error with a sensor in the feedback path, and why it can come out negative.

**Where it sits:** lesson 28 of 122, part 3 of 4 on steady-state error.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 8 (section 4 and the disturbance objective); worked examples after N. S. Nise. Numbers checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-19-` images from `scripts/diagrams/control_wave30.py`, which asserts every $G_e$, settled value and disturbance error before drawing.
