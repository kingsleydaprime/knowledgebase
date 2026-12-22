---
id: aae6bfe4-20b2-4de0-b96f-2ead37c31768
---

# Sensitivity to Parameter Changes 2: Time Constants, Sensors and Peaking

**Sensitivity measures how much a closed loop's behaviour changes when one part, such as a time constant or the sensor, drifts.**

## Before you start
<!-- bite: 463757f5-8967-41ed-b62c-1c56ee9820fb -->

You should have read [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]], which covered how much a loop's output shifts when the plant's gain drifts, and how feedback shrinks that. This lesson carries straight on from it.

## What sensitivity to a drifting part is
<!-- bite: 95f32cf7-1a14-406a-b75e-d8c09e43891d -->

Sensitivity to Parameter Changes 1 showed feedback shrinking the effect of a drifting plant gain. Does it protect you just as well when a time constant or the sensor drifts?

## Worked example 3: a time constant drifts instead of a gain
<!-- bite: 34f519e5-a660-4a90-bf3c-5ca7f7b0153e -->

**Formula.** Same loop, different parameter: plant $G(s) = 10/(\tau s + 1)$, evaluate magnitudes at $\omega = 2$ rad/s before and after $\tau$ rises from 2 s to 3 s (+50%).

**Knowns:** $\tau = 2 \to 3$ s; steady gain stays 10 (a time-constant change does not touch the steady value).

**Want:** $|G|$ and closed-loop $|T|$ at $\omega = 2$, before and after $= ?$

## Worked example 3 continued: a time constant drifts instead of a gain
<!-- bite: e175832c-c8c8-4ac6-acd2-39c643edd720 -->

**Put in the values.** Plant: $|G| = 10/\sqrt{1 + (2\tau)^2}$ falls from $10/\sqrt{17} = \mathbf{2.43}$ to $10/\sqrt{37} = \mathbf{1.64}$, a drop of **32.2%**. Closed loop $|T| = |G/(1 + G)|$ falls only from **0.854 to 0.798**, a drop of **6.6%**. The local sensitivity factor there is $|S| = 0.352$, which is why most of the plant's 32% never arrives — and the steady gain, hence the settled value, does not move at all.

![Grouped bars at omega equals 2 radians per second: plant magnitude falling from 2.43 to 1.64 as tau rises from 2 to 3 seconds, closed-loop magnitude falling only from 0.854 to 0.798.](images/ct-w30-20-we3-tau.svg)

## Worked example 4: sensitivity to the sensor: the sign flips
<!-- bite: 07a9da0e-d6e9-4c36-96ed-e6d78e978c91 -->

**Formula.** Closed loop $T = G/(1 + GH)$; relative sensitivity to $H$ is $-T$ at $H = 1$, so a $+10\%$ sensor error moves the output by about $-8\%$ when $T(0) = 0.8$.

**Knowns:** plant steady gain $G(0) = 4$; sensor drifts from $H = 1$ to $H = 1.1$ (it reads 10% high).

**Want:** the exact settled output before and after, and its percentage change $= ?$

## Worked example 4 continued: sensitivity to the sensor: the sign flips
<!-- bite: 858d70a5-5d5b-47dc-8ded-a3840a1ae0f4 -->

**Put in the values.** Before: $4/(1 + 4) = \mathbf{0.800}$. After: $4/(1 + 4 \times 1.1) = 4/5.4 = \mathbf{0.741}$. Change: $0.741/0.800 - 1 = \mathbf{-7.4\%}$ (the derivative guess was $-8\%$). Same loop that shrugged off a plant drift in worked example 2 now moves almost one-for-one with the sensor — and backwards. Where you measure is where you are honest; feedback cannot fix a lying ruler.

![Bar chart of closed-loop steady gain falling from 0.800 to 0.741 as the sensor gain rises from 1.0 to 1.1, a change of minus 7.4 percent.](images/ct-w30-20-we4-sensor.svg)

## Worked example 5: S + T = 1, and the peaking slip
<!-- bite: 751b18e2-fd9e-4c91-8e39-96dcf649b597 -->

**Formula.** $S + T = 1$ as complex numbers, at every frequency. Magnitudes $|S|$ and $|T|$ have no such duty to obey.

**Knowns:** $L(s) = 8/[s(s + 2)]$ evaluated at $\omega = 2$ rad/s, where $L(j2) = 8/[j2(2 + 2j)] = -1 - j$.

**Want:** $S$, $T$, their magnitudes, and the check $S + T = ?$

## Worked example 5 continued: S + T = 1, and the peaking slip
<!-- bite: 0c04dfd4-0515-4ba8-a4bd-41950689e2f2 -->

**Put in the values.** $1 + L = -j$, so $S = 1/(-j) = \mathbf{j}$ ($|S| = \mathbf{1.00}$) and $T = (-1 - j)/(-j) = 1 - j$ ($|T| = \mathbf{1.41}$). Sum: $j + (1 - j) = \mathbf{1}$, exactly. But $|S| + |T| = 2.41$: adding magnitudes is the slip, and $|T| > 1$ is real — near crossover this loop *amplifies* both disturbances and sensitivity, which is [[control-theory/52-nyquist-4|lesson 52]]'s fundamental limit arriving early.

![Magnitudes of S and T against frequency for L equals 8 over s(s plus 2), with S passing 1.00 and T peaking at 1.41 near omega equals 2 radians per second, yet S plus T equals 1 exactly as complex numbers.](images/ct-w30-20-we5-peak.svg)

## Runnable check: S and T from the formula
<!-- bite: 7a78f06e-0a06-4617-9201-0ebf7ed74678 -->

Worked example 1 as code. Save as `sens_table.py` and run `python3 sens_table.py` from its folder — the only import is the built-in complex arithmetic:

```python
# sens_table.py — run: python3 sens_table.py
for w in (0, 3, 12, 30):
    L = 12 / (3 + 1j * w)          # loop gain at this frequency
    S = 1 / (1 + L)                # sensitivity function
    T = L / (1 + L)                # complementary sensitivity
    print(f"w={w:2d} |S|={abs(S):.3f} |T|={abs(T):.3f} S+T={S+T:.3f}")
```

You should see:

```text
w= 0 |S|=0.200 |T|=0.800 S+T=1.000+0.000j
w= 3 |S|=0.277 |T|=0.784 S+T=1.000-0.000j
w=12 |S|=0.644 |T|=0.625 S+T=1.000+0.000j
w=30 |S|=0.899 |T|=0.358 S+T=1.000+0.000j
```

The last column is the lesson in one line: at every frequency the complex numbers sum to 1, even where their magnitudes (worked example 5) plainly do not.

## Common pitfalls
<!-- bite: 28a07f19-4e27-473c-8a34-61f249e87878 -->

1. **Quoting a steady-state $S$ as if it held at every frequency.** Worked example 1: $S$ is 0.20 at steady state and 0.90 at $\omega = 30$. Sensitivity is a *function*, not a number.
2. **Adding magnitudes because $S + T = 1$.** The identity is complex: worked example 5 has $|S| = 1.00$ and $|T| = 1.41$ at the same frequency, summing (as complex numbers) to 1.
3. **Treating the derivative prediction as exact for big drifts.** Worked example 2: predicted +4%, exact +3.45% for a 20% plant change. Recompute exactly when the change is not small.

## Common pitfalls continued: frequencies and sensors
<!-- bite: c8f13154-8fdb-4a85-b85d-87fa89753850 -->

4. **Assuming feedback protects against the sensor too.** Worked example 4: a +10% sensor drift moved the output $-7.4\%$, nearly undiminished and with the opposite sign.
5. **Forgetting that an integrator forces $S(0) = 0$ only at zero frequency.** Loop gain is infinite at steady state and finite everywhere else; the protection is a low-frequency gift.
6. **Blaming the plant for a sensitivity problem the loop gain caused.** Near crossover $|S|$ and $|T|$ peak whatever the plant; that is a loop-shaping fact ([[control-theory/52-nyquist-4|lesson 52]]), not a modelling error.

## Limits: what sensitivity can and cannot promise
<!-- bite: 5f8ce374-26ff-40f6-b47e-2ef4dee4b001 -->

- **Small changes only, for the percentage rule.** $S$ is a derivative; finite drifts need the exact recomputation of worked example 2.
- **Protection lives where $|L|$ is large.** At high frequency $S \to 1$: the loop is simply not looking, and the plant's uncertainty arrives undiminished.
- **$S$ and $T$ cannot both be small at one frequency,** because they sum to 1 there. Suppressing plant uncertainty and suppressing sensor noise are opposite wishes at the same frequency.
- **Peaking is the price tag.** Where $|T|$ exceeds 1 near crossover, sensitivity and noise are *amplified*, not reduced (worked example 5).
- **A parameter list is a modelling choice.** Unnamed drifts are outside the calculation.

## Check your understanding
<!-- bite: 9bff9dad-5a67-466b-94e6-4491a3f46864 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2c42f237" -->
   Why can feedback not make both $|S|$ and $|T|$ small at the same frequency?

   - [ ] Loop gain cannot exceed 1
   - [x] Because $S + T = 1$ there: if one is small the other is near 1
   - [ ] Because the sensor always adds noise
   - [ ] Because $S$ is defined only at steady state

   <details><summary>Answer</summary>

   

   </details>

2. <!-- q: open id="13dd9844" -->
   Worked example 4 found that a sensor drift moves the output almost as much as the drift itself, while worked example 2 found a plant drift mostly shrugged off. Explain the difference in one or two sentences.

   <details><summary>Answer</summary>

   The plant is inside the loop: a plant change is corrected by the feedback action, shrinking its effect by $S = 1/(1+L)$. The sensor *defines* what the loop thinks the output is, so a sensor drift simply re-aims the loop at the wrong target (sensitivity $-T$, about $-0.8$ here) — there is nothing downstream to correct it.

   </details>

## Check your understanding: worked problems
<!-- bite: 602f0798-40ce-42e9-b701-2265411b7433 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="e3731cf3" answer="-4.30622" sigfigs="3" -->
   Plant steady gain 9, sensor $H$ drifts from 1 to 1.05. What is the exact percentage change in the closed-loop steady gain?

   <details><summary>Answer</summary>

   Nominal $9/(1 + 9) = 0.900$; after: $9/(1 + 9 \times 1.05) = 9/10.45 = 0.861$. Change $= 0.861/0.900 - 1 = \mathbf{-4.31\%}$.

   </details>

2. <!-- q: exact id="0c92a48f" answer="1.414214" sigfigs="3" -->
   At one frequency $L = -1 - j$. What is $|T|$, where $T = L/(1 + L)$?

   <details><summary>Answer</summary>

   $T = (-1 - j)/(-j) = 1 - j$, so $|T| = \sqrt{2} = \mathbf{1.414}$ — greater than 1, so the loop amplifies there, even though $S + T = 1$ exactly.

   </details>

## Before moving on
<!-- bite: 8a67505c-88eb-4d16-92ce-00d9645df563 -->

You can compute $S$ and $T$, predict percentage changes, and say where feedback stops protecting you. **Next:** [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]], which shapes the loop gain $L$ itself — and with it, exactly where $S$ is small.

## Related
<!-- bite: 1597da0e-6885-4263-b42c-d018035f284f -->

- Previous: [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]] — how much a loop's output shifts when the plant's gain drifts, and how feedback shrinks that.
- [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]]: $S(0) = 0$ is the integrator's zero step error, restated.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 1f631492-9bbd-40ba-a12b-f767fb4f541d -->

**Level:** Intermediate. **Covers:** Drift in a time constant, why sensor drift passes straight through, and why the two sensitivity functions always add to one.

**Where it sits:** lesson 31 of 122, part 2 of 2 on sensitivity to parameter changes, between steady-state error (19) and PID control (21).

Planned from the SSG 522 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave30.py`; the runnable check was extracted and run with the output shown.
