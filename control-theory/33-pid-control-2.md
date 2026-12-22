---
id: 97855df1-f80b-476e-b76d-907a8122b024
---

# PID Control 2: The Derivative Term

**The derivative term of a PID controller pushes on how fast the error is changing, which damps the response but amplifies noise.**

## Before you start
<!-- bite: 4b34115c-7315-4422-acb6-1a235639ebba -->

You should have read [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]], which covered what P, I and D each do, the offset P leaves, and the integral windup bug and its fixes. This lesson carries straight on from it.

## What the derivative term is
<!-- bite: 5136b38d-0d0b-4715-9739-2236d0d7e10d -->

PID Control 1 covered the terms that push on the error now and on its history. What does the third term, which looks at where the error is heading, add, and what can go wrong with it?

## Derivative
<!-- bite: b8c423c2-6f62-415d-a107-7bca0a0b50c0 -->

$u = K_d\,de/dt$ responds to how fast the error is changing, so it acts before the error is large. It adds damping: less overshoot, quicker settling, and extra stability margin, which lets you run a higher $K_p$ than you otherwise could.

It also has three problems, which is why D is often left at zero.

**Noise.** Differentiating multiplies each frequency by $\omega$, so fast sensor noise gets amplified hugely. On a noisy sensor, D is worse than useless. The fix is a **filtered derivative**, which stops differentiating above a corner frequency:

$$D(s) = \frac{K_d s}{1 + s/N}$$

with $N$ typically 8 to 20 times the loop's speed. Every practical PID filters its D term.

## Seeing why D is filtered
<!-- bite: dd6e0310-db41-4330-a831-4765b9da66a4 -->

![Top: a measurement, a slow 0.5 rad/s signal with 40 rad/s noise of size 0.02, barely visible. Middle: its plain derivative, where the noise grows to 0.8 and swamps the signal. Bottom: the filtered derivative with N = 4, where the signal comes through at 0.496 and the noise is cut to 0.08.](images/sweep-d-noise.svg)

Top: a measurement that looks clean. Riding on the slow wave is noise of size 0.02 at 40 rad/s, so small you can barely see it. Middle: its derivative. Differentiating multiplies each part by its frequency, so the slow wave becomes $0.5 \times 1 = 0.5$ but the noise becomes $40 \times 0.02 = 0.8$, bigger than the signal you wanted. Bottom: the filtered derivative with $N = 4$. The slow wave is almost untouched (0.496), and the noise is cut tenfold, to 0.08.

## Worked example 4: what a filtered derivative does to signal and noise
<!-- bite: 901054ea-dfce-41ce-9ef7-eaa725cd763b -->

**Formula.** Filtered derivative $|D(j\omega)| = K_d\omega/\sqrt{1 + (\omega/N)^2}$, against an unfiltered $K_d\omega$.

**Knowns:** $K_d = 2$, $N = 10$. Signal at $\omega = 2$ rad/s with amplitude 1; noise at $\omega = 100$ rad/s with amplitude 0.02.

**Want:** the filtered gain at both frequencies, and the noise amplitude out, filtered and plain $= ?$

## Worked example 4 continued: what a filtered derivative does to signal and noise
<!-- bite: f081bf20-17c4-496a-bd86-00248afe401b -->

**Put in the values.** Signal: $|D| = 4/\sqrt{1.04} = \mathbf{3.92}$ (plain would be 4.0 — barely touched). Noise: $|D| = 200/\sqrt{101} = \mathbf{19.9}$, so 0.02 of noise becomes **0.40** out, against $0.02 \times 200 = \mathbf{4.0}$ unfiltered. Tenfold noise reduction for a 2% signal change: that trade is the whole reason the filter exists, and $N$ between 8 and 20 is where it pays best.

![Magnitude against frequency for a filtered derivative with Kd equals 2 and N equals 10 flattening at 20, against a plain derivative rising linearly to 200 at omega equals 100.](images/ct-w30-21-we4-filter.svg)

## Derivative: kick and dead time
<!-- bite: f33343d9-653e-45b3-9a22-95862733fd7b -->

**Derivative kick.** A sudden setpoint change makes $de/dt$ momentarily infinite, and the output spikes. The fix is to differentiate the **measurement** instead. Since $e = r - y$ and $r$ is usually constant, $\dot{e} = -\dot{y}$ almost always:

$$u = K_p e + K_i \int e\,dt - K_d \frac{dy}{dt}$$

Note the minus sign. This is what you should write by default: it handles disturbances exactly the same and removes the kick.

**Dead time.** If the plant has a long delay, the derivative reacts to old news. Most process-control loops run PI, with no D, for exactly this reason.

So D earns its place on a clean sensor with a plant that wobbles, like the suspension. On the car, a first-order plant that can't wobble, it has nothing to do.

## Seeing derivative kick
<!-- bite: 8a02cfe1-535a-4d74-bd03-cfee2319029f -->

![The setpoint steps from 0 to 1 at t = 1 s on the plant 1/(s + 1)², with Kp = 2, Ki = 1, Kd = 1, computed every 0.01 s. Differentiating the error, red, the push spikes to 102 for one step. Differentiating the measurement, blue, it starts at Kp = 2.](images/sweep-d-kick.svg)

The same controller twice, on the plant $1/(s+1)^2$, computed every 0.01 s like a real one. At $t = 1$ s the setpoint jumps from 0 to 1. Red differentiates the error: the error jumped by 1 in one 0.01 s step, so the D term fires $1/0.01 = 100$, and the push spikes to 102. That's the kick, a hammer blow to the actuator. Blue differentiates the measurement, which can't jump, so its push starts at a calm $K_p \times 1 = 2$.

## Worked example 5: derivative kick, counted
<!-- bite: 266e596d-e073-4fb3-968d-83d0e0fd3a76 -->

**Formula.** In discrete code, a setpoint jump $\Delta r$ in one sample $\Delta t$ gives $de/dt \approx \Delta r/\Delta t$.

**Knowns:** setpoint jumps by 3 units in one 0.05 s sample; $K_d = 1.5$.

**Want:** the D-term spike if the error is differentiated, and if the measurement is $= ?$

## Worked example 5 continued: derivative kick, counted
<!-- bite: d37ed3d0-819c-4546-96e1-fc00ae405580 -->

**Put in the values.** On the error: $1.5 \times 3/0.05 = \mathbf{90}$ units of push for one sample — a hammer blow, against a proportional term of only $K_p \times 3$ (9 units at $K_p = 3$). On the measurement: the measurement cannot jump, so the term is **0** at that instant. Same controller, same gains, one term's input changed.

![Bar chart comparing a derivative-on-error spike of 90 units for one sample after a setpoint jump of 3, with zero for derivative-on-measurement and a proportional term of 9 for scale.](images/ct-w30-21-we5-kick.svg)

## Common pitfalls
<!-- bite: 66bf2081-307b-4a5f-b2e9-ce4fbd612b53 -->

1. **Expecting P to remove an offset.** Only an integrator does.
2. **Shipping a PID without anti-windup.** It will overshoot badly the first time the actuator saturates.
3. **Differentiating the error.** Use the measurement, and filter it.
4. **Adding D to a noisy or delay-heavy loop.** It makes things worse; use PI.
5. **Treating the terms as independent.** Adding I costs stability, which may force a lower $K_p$.

6. **Tuning the terms one at a time and stopping.** Adding I costs phase margin and may force $K_p$ down; the knobs interact, which is why [[control-theory/34-pid-control-3|lesson 34]] tunes them as a set.

## Limits: three terms, three jobs, one loop
<!-- bite: a40a045d-2d1c-49f1-867c-bae5d7dcaef3 -->

- **P shrinks offset; only I removes it; D removes neither.** Any tuning that asks a term for another term's job will disappoint.

- **Every term's help is frequency-shaped.** I helps at low frequency and lags at high; D helps mid-range and amplifies noise above it (worked example 4).

- **Anti-windup is not optional garnish.** Worked example 3's 4 units of excess exist in every saturating loop that lacks one.

## Check your understanding
<!-- bite: 66cb77dd-7e7a-4c7a-b390-e902dede5f63 -->

Try each one before you open the answer.

1. <!-- q: gap id="5a0e9f72" answers="measurement|output|y;filtered|filter" -->
   To avoid derivative kick, take the D term from the ___ instead of the error, and to stop it amplifying noise, it must be ___.

   <details><summary>Answer</summary>

   From the measurement (the output $y$), and filtered.

   </details>

2. <!-- q: open id="c2e8d4a6" -->
   Why do most process-control loops, such as temperature in a large tank, use PI rather than PID?

   <details><summary>Answer</summary>

   They have long dead times and noisy measurements. The derivative would react to old, noisy information, adding jitter without useful damping, so D is left at zero.

   </details>

## Check your understanding: worked problems
<!-- bite: 11ccd021-9461-48ea-8bcc-d424f7e41cb7 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="0152583f" answer="10.6066" sigfigs="3" -->
   A filtered derivative has $K_d = 3$, $N = 5$. What is $|D(j\omega)|$ at $\omega = 5$ rad/s?

   <details><summary>Answer</summary>

   $|D| = (3 \times 5)/\sqrt{1 + (5/5)^2} = 15/\sqrt{2} = \mathbf{10.6}$ (plain derivative would also give 15 here; the filter's win grows with $\omega$).

   </details>

2. <!-- q: sketch id="d79c6837" -->
   Sketch $e(t) = 3e^{-t/3}$ and, at $t = 3$ s, mark: the error value, the tangent slope, and the shaded area under the curve from 0 to 3 s. Then compute $u$ there for $K_p = 2$, $K_i = 0.25$, $K_d = 2$.

   <details><summary>Answer</summary>

   ![Answer sketch of e equals 3 exp(-t over 3) with the tangent at t equals 3 seconds, area 5.69 under the curve, and error 1.10 at that instant.](images/ct-w30-21-sketch.svg)

   What to check:
   - At $t = 3$: $e = 3e^{-1} \approx 1.10$.
   - Tangent slope $de/dt = -e^{-1} \approx -0.368$.
   - Area $\int_0^3 e\,dt = 9(1 - e^{-1}) \approx 5.69$.
   - $u = 2(1.10) + 0.25(5.69) + 2(-0.368) \approx 2.21 + 1.42 - 0.74 = 2.89$.

   </details>

## Before moving on
<!-- bite: 7361cdc8-fb09-4a5b-805e-672e2f072ff1 -->

You can say what each term does, explain windup and its fixes, and say when to drop D. **Next:** [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]], which picks the three gains, by hand and by recipe, so the law you now understand can be tuned on a real plant.

## Related
<!-- bite: b1114a86-757c-47a3-bea7-0eb85fca9673 -->
- Previous: [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]] — what P, I and D each do, the offset P leaves, and the integral windup bug and its fixes.

- [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]]: the steady-state error the I term removes.
- [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]]: what I and D do to phase.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: e5c18f7f-e645-4064-8005-9d6f1ffc4e60 -->

**Level:** Intermediate. **Covers:** The derivative term: why it is filtered, derivative kick, and why it struggles with dead time.

**Where it sits:** lesson 33 of 122, part 2 of 4 on PID control.

**Source:** `[reference]`, assembled from standard control texts. Diagrams and numbers from `scripts/diagrams/control_theory.py`, which simulates the same controller as [[control-theory/35-pid-control-4|lesson 35]]'s program.
The new worked examples are pictured with `ct-w30-21-` images from `scripts/diagrams/control_wave30.py`, which asserts every term, offset, windup excess and filter gain before drawing.
