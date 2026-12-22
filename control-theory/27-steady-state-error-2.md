---
id: 4b72fb4c-0d03-4a42-bf91-fe9a3610b57e
---

# Steady-State Error 2: Error Constants Worked and Designing a Gain

**An error constant sets the steady-state error a loop leaves for a step, a ramp or a parabola.**

## Before you start
<!-- bite: 5aa3a9cb-5c51-4d02-aaca-bed51d26d5bf -->

You should have read [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]], which covered the error left once a response settles, the three test inputs, and how the number of integrators decides it. This lesson carries straight on from it.

## What the error constants are
<!-- bite: b99f8aef-f294-4e2c-a2c3-da1d6c9b283d -->

Steady-State Error 1 gave you the three error constants and the integrator table. How do you use them on ramps and parabolas, and pick a gain that meets an error limit?

## Worked example 2: a velocity constant and ramp errors
<!-- bite: 45a4a879-8607-405c-8240-15c1e96b0dec -->

**Formula.** Type 1: $K_v = \lim_{s\to0} sL(s)$, and a ramp of slope $A$ leaves $e_{ss} = A/K_v$.

**Knowns:** $L(s) = 24/[s(s + 3)]$.

**Want:** the type, $K_v$, and $e_{ss}$ for ramps of slope 1 and slope 3 $= ?$

## Worked example 2 continued: a velocity constant and ramp errors
<!-- bite: a7993cfe-672e-48b8-afac-eebb69970c0c -->

**Put in the values.** One integrator: type 1, so step error is 0. $K_v = 24/3 = \mathbf{8}$. Ramp $t$: $e_{ss} = 1/8 = \mathbf{0.125}$, a constant lag. Ramp $3t$: $e_{ss} = 3/8 = \mathbf{0.375}$. The output runs parallel to the ramp, behind by exactly that much — the picture shows both pairs.

![Ramp tracking for a type 1 loop with velocity constant 8, a unit ramp lagged by 0.125 and a slope 3 ramp lagged by 0.375.](images/ct-w30-18-we2-kv.svg)

## Worked example 3: an acceleration constant (and the half in t squared over 2)
<!-- bite: 4a59a641-46da-4d2b-b787-29a46f0f055f -->

**Formula.** Type 2: $K_a = \lim_{s\to0} s^2L(s)$; a unit parabola $\tfrac12t^2$ leaves $e_{ss} = 1/K_a$.

**Knowns:** $L(s) = 36(s + 3)/[s^2(s + 6)]$ — the zero at $-3$ is what stabilises this loop, so the final value theorem applies.

**Want:** $K_a$, and $e_{ss}$ for $\tfrac12t^2$ and for $2t^2 = ?$

## Worked example 3 continued: an acceleration constant (and the half in t squared over 2)
<!-- bite: 6d1f37fb-a323-4ac5-b283-5a27fa33377e -->

**Put in the values.** $K_a = 36 \times 3/6 = \mathbf{18}$. Unit parabola: $e_{ss} = 1/18 = \mathbf{0.056}$. And $2t^2$ is *four* unit parabolas ($4 \times \tfrac12t^2$), so $e_{ss} = 4/18 = \mathbf{0.222}$. Reading $2t^2$ as if it were the unit parabola is the classic factor-of-four slip; the half is doing work.

![Parabola tracking for a type 2 loop with acceleration constant 18, the half t squared input lagged by 0.056 and the 2 t squared input lagged by 0.222.](images/ct-w30-18-we3-ka.svg)

## Worked: three inputs, one system
<!-- bite: 01240129-5261-403d-9e8a-787d0a866680 -->

An example: $G(s) = \dfrac{120(s + 2)}{(s + 3)(s + 4)}$, unity feedback. Find the error for inputs $5u(t)$, $5t\,u(t)$ and $5t^2u(t)$. Predict the type first.

No pole at the origin: type 0. So $K_p = \dfrac{120 \times 2}{3 \times 4} = 20$, $K_v = 0$, $K_a = 0$.

1. **Step of 5**: $e_{ss} = \dfrac{5}{1 + 20} = 0.238$.
2. **Ramp $5t$**: $e_{ss} = 5/K_v = \infty$. The output falls further and further behind.
3. **$5t^2$**: that's $10 \times \tfrac12t^2$, so $e_{ss} = 10/K_a = \infty$.

Always check stability first: the final value theorem only applies to a stable closed loop.

## Designing a gain for an error specification
<!-- bite: a49bbadc-9e8a-4a34-bb53-374da923293c -->

Turn it round: choose the gain to meet a required error. For $G(s) = \dfrac{K(s + 5)}{s(s + 6)(s + 7)(s + 8)}$ (type 1), find $K$ for a ramp error of 0.1.

$$K_v = \lim_{s\to0}sG(s) = \frac{5K}{6 \times 7 \times 8} = \frac{5K}{336}, \qquad e_{ss} = \frac{1}{K_v} = 0.1 \;\Rightarrow\; K_v = 10 \;\Rightarrow\; K = 672$$

Then check that $K = 672$ keeps the closed loop stable (Routh, [[control-theory/24-stability-2|lesson 24]]), since a high gain bought for accuracy may cost stability.

## Seeing the designed gain
<!-- bite: 62374be2-b39d-40d3-92de-2a351d332a5a -->

![With K = 672, the error between a ramp and the output of G = K(s + 5)/(s(s + 6)(s + 7)(s + 8)) settles at 0.1. Routh first column 1, 21, 98, 288, 3360: all positive, so the high gain is still stable.](images/sweep-sse-gain-design.svg)

The design, simulated: ramp in, and the gap between ramp and output. It swings at first, then settles at exactly 0.1, the specification. And the stability check passes: the closed loop's Routh first column is 1, 21, 98, 288, 3360, all positive.

## Worked example 4: designing a gain for a ramp specification
<!-- bite: 52defdab-1333-4b53-9f2d-55045fe4be58 -->

**Formula.** Work backwards: required lag gives required $K_v$, and $K_v$ gives $K$. Then check stability ([[control-theory/23-stability-1|lesson 23]]) before believing it.

**Knowns:** $G(s) = K(s + 2)/[s(s + 3)(s + 5)]$ (type 1); required ramp lag $e_{ss} = 0.2$ for a unit ramp.

**Want:** $K$, and confirmation the loop is still stable $= ?$

## Worked example 4 continued: designing a gain for a ramp specification
<!-- bite: ae0cde2c-7dbc-4299-8170-31d070265f06 -->

**Put in the values.** $e_{ss} = 1/K_v = 0.2$ needs $K_v = 5$. Also $K_v = \lim sG = 2K/(3 \times 5) = 2K/15$, so $K = 5 \times 15/2 = \mathbf{37.5}$. Check: characteristic $s^3 + 8s^2 + (15 + K)s + 2K = 0$ becomes $s^3 + 8s^2 + 52.5s + 75$, and $8 \times 52.5 = 420 > 75$ — **stable**, and the simulated ramp error settles at exactly 0.2. An accuracy spec that fails this check is a different design problem, not a bigger gain.

![Ramp error for the designed gain K equals 37.5 on K(s plus 2) over s(s plus 3)(s plus 5), settling at the specified 0.2.](images/ct-w30-18-we4-design.svg)

## Common pitfalls
<!-- bite: 59ebc332-8334-4e3b-aae8-d80a063c320d -->

1. **Using the final value theorem on an unstable loop.** It gives a number that means nothing.
2. **Forgetting the input's size.** A step of 5 gives five times the unit-step error.
3. **Mistaking $t^2$ for the unit parabola.** The unit parabola is $\tfrac12t^2$.
4. **Expecting more gain to remove a type-0 step error.** It only shrinks it; an integrator removes it.

5. **Designing the gain for accuracy and never checking stability.** Worked example 4 passes its Routh check ($420 > 75$); a gain that meets the error spec but fails Routh meets nothing.
6. **Confusing type with order.** Type counts only poles at the origin. $K(s+2)/[s(s+3)(s+5)]$ is fourth order but type 1, and it is the type row that sets the error.

## Limits: settled values on a stable loop only
<!-- bite: bb40d00a-e901-46e3-9dc0-e003be026d61 -->

- **Every formula here needs a stable closed loop first.** The final value theorem on an unstable loop returns a number with no meaning.

- **Error constants are steady-frequency facts.** $K_p$, $K_v$ and $K_a$ say where the response ends (or how it lags), not how it gets there.

- **Infinity in the table means finite-time tracking, not magic.** A type 1 loop's zero step error still arrives through a transient that may overshoot.

## Check your understanding
<!-- bite: 29dd75b0-e67a-4195-907e-0fe1f801ec6b -->

Try each one before you open the answer.

1. <!-- q: exact id="a85d4e10" answer="0.25" accept="1/4" -->
   A type-1 loop has $L(s) = 8/(s(s + 2))$. What is its steady-state error to a unit ramp?

   <details><summary>Answer</summary>

   $K_v = \lim_{s\to0} sL(s) = 8/2 = 4$, so $e_{ss} = 1/K_v = 0.25$.

   </details>

2. <!-- q: exact id="8f1c3b52" answer="0.5" accept="1/2" -->
   $G(s) = \dfrac{10}{s^2(s + 5)}$ with unity feedback. On its own this loop is unstable, so assume a compensator has stabilised it without changing $K_a$. What is the steady-state error to a unit parabola $\tfrac12t^2$?

   <details><summary>Answer</summary>

   Type 2, $K_a = \lim s^2G = 10/5 = 2$, so $e_{ss} = 1/K_a = 0.5$.

   </details>

3. <!-- q: exact id="d4a07e96" answer="80" -->
   $G(s) = \dfrac{K}{s(s + 4)}$ with unity feedback. What $K$ gives a steady-state error of 0.05 to a unit ramp?

   <details><summary>Answer</summary>

   $K_v = K/4$ and $e_{ss} = 1/K_v = 0.05$, so $K_v = 20$ and $K = 80$.

   </details>

## Check your understanding: worked problems
<!-- bite: 5078d6ea-7673-4bc6-a46e-2338568b2d35 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="3b92bd16" answer="0.333333" sigfigs="3" -->
   $L(s) = 30/[s(s + 5)]$ with unity feedback. What is the error to a ramp of slope 2?

   <details><summary>Answer</summary>

   $K_v = 30/5 = 6$, so $e_{ss} = 2/K_v = 2/6 = \mathbf{0.333}$.

   </details>

2. <!-- q: exact id="355107cb" answer="0.05" -->
   $G(s) = 40(s + 2)/[s^2(s + 4)]$ (assume stabilised, with $K_a$ unchanged). What is the error to a unit parabola $\tfrac12t^2$?

   <details><summary>Answer</summary>

   $K_a = 40 \times 2/4 = 20$, so $e_{ss} = 1/20 = \mathbf{0.05}$ — not $1/40$; the zero at $-2$ contributes its factor of 2.

   </details>

3. <!-- q: exact id="cd72ab77" answer="50" -->
   $G(s) = K/[s(s + 5)]$ with unity feedback. What $K$ gives a ramp error of 0.1 to a unit ramp?

   <details><summary>Answer</summary>

   $K_v = K/5$ and $1/K_v = 0.1$ give $K_v = 10$, so $K = \mathbf{50}$. (Then check Routh, as in worked example 4.)

   </details>

4. <!-- q: sketch id="466f83d2" -->
   Sketch the response of the type 1 loop $G(s) = 20/[s(s + 4)]$ to a ramp input $2t$. Mark the steady lag between input and output.

   <details><summary>Answer</summary>

   ![Answer ramp tracking with velocity constant 5, the ramp 2t lagged constantly by 0.4.](images/ct-w30-18-sketch.svg)

   What to check:
   - $K_v = 20/4 = 5$, so the lag is $2/5 = 0.4$.
   - Input and output end up as parallel lines, output 0.4 *below* the ramp for good.
   - The lag is constant, not growing: that is the type 1 row of the table.

   </details>

## Before moving on
<!-- bite: 1cbd975a-0bea-4e40-9a20-f5a246976485 -->

You can compute any of the three error constants and design a gain for an accuracy spec. **Next:** [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]], which drops the unity-feedback assumption, because real loops measure the output through a sensor with its own gain.

## Related
<!-- bite: 21a482ea-5307-4038-a7d8-53eba6bc7878 -->
- Previous: [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]] — the error left once a response settles, the three test inputs, and how the number of integrators decides it.

- [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]: the I term that adds an integrator.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 3b58d1ab-d040-41ac-b951-6734aff3ccfc -->

**Level:** Intermediate. **Covers:** Velocity and acceleration constants worked, one system under three inputs, and choosing a gain to meet an error limit.

**Where it sits:** lesson 27 of 122, part 2 of 4 on steady-state error.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapters 7 (introduction) and 8 (sections 1 to 3, example 1); gain design after N. S. Nise. Numbers checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-18-` images from `scripts/diagrams/control_wave30.py`, which asserts every $K_p$, $K_v$, $K_a$ and designed gain before drawing.
