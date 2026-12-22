---
id: a2b34d8e-73d8-4d84-9ec2-d3ca79042ebe
---

# Nonlinear Design 2: Describing Functions and Scheduling, Worked

**A describing function treats a nonlinearity as a gain that depends on the size of the signal, so a limit cycle shows up where that gain meets the loop.**

## Before you start
<!-- bite: 69290b12-4fdb-4688-8acf-5db47247d380 -->

You should have read [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]], which covered predicting oscillations caused by hard nonlinearities, and gain scheduling. This lesson carries straight on from it.

## What a describing function predicts
<!-- bite: 36ad69a8-f493-46d3-ba85-2d68a50419ec -->

Nonlinear Design 1 predicted limit cycles with describing functions and introduced gain scheduling. What numbers do they give on a real saturation, a relay and a schedule?

## Worked example 1: the saturation describing function at three amplitudes
<!-- bite: c9f369da-a8a5-4ebd-bb79-54db96285f20 -->

**Formula.** Saturation slope $k = 1$, limit $a = 1$: $N = 1$ for $A \le 1$; for $A > 1$, $N(A) = \frac{2}{\pi}\left[\sin^{-1}\frac{1}{A} + \frac{1}{A}\sqrt{1 - \frac{1}{A^2}}\right]$.

**Knowns:** $k = 1$, $a = 1$.

**Want:** $N(1)$, $N(2)$, $N(4)$ $= ?$

## Worked example 1 continued: 1, 0.609, 0.315
<!-- bite: e6eb680a-5635-46e4-ad5d-017267670b5c -->

**Put in the values:** $N(1) = \mathbf{1}$ (still linear at the limit). $N(2) = (2/\pi)[\sin^{-1}(1/2) + (1/2)\sqrt{3}/2] = \mathbf{0.609}$. $N(4) = (2/\pi)[\sin^{-1}(1/4) + (1/4)\sqrt{15}/4] = \mathbf{0.315}$. The gain the fundamental sees falls steadily once the sine outgrows the linear range — which is why saturating loops settle at a definite amplitude instead of growing for ever.

![The saturation describing function against amplitude: flat at 1 up to A equals 1, then 0.609 at A equals 2 and 0.315 at A equals 4.](images/ct-w34-64-sat-df.svg)

## Worked example 2: a bigger relay, M = 3
<!-- bite: 6ad8eff0-a129-4c67-aca9-ba570c13bd69 -->

**Formula.** Balance: $L(j\omega) = -1/N(A)$ with $N(A) = 4M/(\pi A)$ for a relay; the locus $L = 1/(s(s+1)(s+2))$ crosses the negative real axis at $-1/6$ when $\omega = \sqrt{2}$.

**Knowns:** relay height $M = 3$; crossing $-1/6$ at $\omega = 1.414$ rad/s.

**Want:** $A$, the period, and $K_u$ by relay auto-tuning $= ?$

## Worked example 2 continued: amplitude 0.637, ultimate gain 6
<!-- bite: 73bb2706-bfc4-40c4-8506-10ce802d08d9 -->

**Put in the values:** $1/N(A) = \pi A/(4M) = 1/6$ gives $A = 4M/(6\pi) = 12/(6\pi) = \mathbf{0.637}$, at period $2\pi/\sqrt{2} = \mathbf{4.44}$ **s**. Relay auto-tuning reads the same experiment backwards: $K_u = 4M/(\pi A) = \mathbf{6}$, $T_u = 4.44$ s — exactly [[control-theory/23-stability-1|lesson 23]]'s Routh result for this loop, measured here without pushing the loop unstable.

![The Nyquist locus of 1 over s(s plus 1)(s plus 2) crossing the negative real axis at -1/6, where a relay of height 3 predicts amplitude 0.637.](images/ct-w34-64-relay-m3.svg)

## Worked example 3: interpolating a gain schedule
<!-- bite: 8987110c-fac1-490c-9ef8-bf5cf84ebcbf -->

**Formula.** Linear interpolation in the scheduling variable $v$: gain$(v)$ = gain$(v_1)$ + $\frac{v - v_1}{v_2 - v_1}$(gain$(v_2)$ − gain$(v_1)$).

**Knowns:** at $v = 10$ m/s: $K_p = 8$, $K_i = 2$. At $v = 20$ m/s: $K_p = 12$, $K_i = 5$.

**Want:** both gains at $v = 15$ m/s $= ?$

## Worked example 3 continued: midway gains for a midway speed
<!-- bite: 05ae5593-9d7f-4b6b-99ba-35b537f55ea0 -->

**Put in the values:** $15$ is halfway between $10$ and $20$, so $K_p(15) = 8 + \tfrac12(12-8) = \mathbf{10}$ and $K_i(15) = 2 + \tfrac12(5-2) = \mathbf{3.5}$. (The lesson body's car is the motivation: its linearised drag doubles from 50 to 100 N per m/s between 10 and 20 m/s, so one fixed PI pair cannot behave the same at both speeds.) Interpolation is the simple choice; the caveat bite's warning applies — the interpolated loop itself must still be checked.

![Scheduled proportional and integral gains against speed: design points at 10 and 20 metres per second with the interpolated midpoint gains Kp equals 10 and Ki equals 3.5 at 15 marked.](images/ct-w34-64-gain-schedule.svg)

## Common pitfalls
<!-- bite: afe7f828-c0b3-4063-830a-8661a024d2d5 -->

1. **Using a describing function on a plant with no roll-off.** The harmonics don't get filtered and the prediction fails.
2. **Forgetting the minus sign in $-1/N(A)$.** The intersection is with $-1/N$, not $N$.
3. **Scheduling on a fast-changing variable.** It must vary slowly relative to the loop.
4. **Designing only at the ends of the operating range.** Check the points in between.

## Common pitfalls continued: describing and scheduling
<!-- bite: 0a70fe10-2a72-4231-a4d2-bb5478d846db -->

5. **Ignoring a complex $N(A)$.** Backlash (gear play) shifts phase as well as gain, so its $-1/N(A)$ curve is not on the real axis; forcing a real-axis reading misses the hunting it causes.
6. **Interpolating in the wrong variable.** The schedule must use the _same_ measured variable the linearisations were taken at (speed, in worked example 3). Scheduling on a correlated proxy silently moves every design point.

## Limits: filtered harmonics and checked midpoints
<!-- bite: 06d3391f-082f-4adb-9dc8-6d4889fd9b6c -->

- **The low-pass assumption is load-bearing.** Describing-function predictions stand or fall with the linear part filtering harmonics (quiz question 5). On a resonant or lightly damped plant, expect the measured amplitude to differ — worked example 2's loop agrees to ~5% in simulation, and worse plants agree worse.
- **Gain scheduling has no automatic between-points guarantee.** Designs at the table's corners say nothing rigorous midway; simulate or analyse the interpolated controllers too, and keep the scheduling variable slow relative to the loop.

## Check your understanding: worked problems
<!-- bite: 0ef0613c-8450-4818-993e-39f79c2e27ef -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="3878d41a" answer="0.8488" sigfigs="3" -->
   A relay with $M = 4$ drives $L = 1/(s(s+1)(s+2))$ (crossing $-1/6$). Using $\pi A/(4M) = 1/6$, what amplitude $A$ is predicted?

   <details><summary>Answer</summary>

   $A = 4M/(6\pi) = 16/(6\pi) = \mathbf{0.849}$.

   </details>

2. <!-- q: exact id="f590add1" answer="0.4165" sigfigs="3" -->
   For a saturation with slope 1 and limit 1, what is $N(3)$?

   <details><summary>Answer</summary>

   $N(3) = (2/\pi)[\sin^{-1}(1/3) + (1/3)\sqrt{1-1/9}] = (2/\pi)(0.3398 + 0.3143) = \mathbf{0.416}$.

   </details>

3. <!-- q: exact id="9d43bd1a" answer="4" -->
   A schedule gives $K_i = 2$ at $v = 10$ m/s and $K_i = 6$ at $v = 20$ m/s. Interpolating linearly, what is $K_i$ at $v = 15$ m/s?

   <details><summary>Answer</summary>

   Halfway: $2 + \tfrac12(6-2) = \mathbf{4}$.

   </details>

4. <!-- q: sketch id="fe3b51dd" -->
   Sketch the Nyquist locus of $L = 1/(s(s+1)(s+2))$ and mark the relay balance point for $M = 3$. What amplitude and frequency does it give?

   <details><summary>Answer</summary>

   ![Answer sketch: the locus crossing the negative real axis at -1/6 at omega 1.41, where a relay of height 3 predicts amplitude 0.637.](images/ct-w34-64-relay-m3.svg)

   What to check:
   - The crossing is at $-1/6$, $\omega = \sqrt{2} \approx 1.41$ rad/s.
   - Balance $\pi A/(4M) = 1/6$ with $M = 3$ gives $A = 0.637$.
   - Period $2\pi/\omega \approx 4.44$ s.

   </details>

## Before moving on
<!-- bite: 05bb3858-7a80-48e3-9968-3fcdc1a85e7c -->

You can predict a limit cycle with a describing function and explain gain scheduling. **Next:** [[control-theory/113-nonlinear-design-3|113 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]].

## Related
<!-- bite: 37a059f9-516f-4a63-a46e-88a8519115d5 -->

- Previous: [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]] — predicting oscillations caused by hard nonlinearities, and gain scheduling.
- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: Ziegler–Nichols, which relay auto-tuning feeds.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: bdf1e36a-9c01-41b3-a34b-088543679739 -->

**Level:** Advanced. **Covers:** The saturation describing function at three amplitudes, a bigger relay, and an interpolated gain schedule.

**Where it sits:** lesson 112 of 122, part 2 of 4 on nonlinear design.

**Source:** `[reference]`, assembled from standard control texts. Numbers checked in `scripts/diagrams/control_theory.py`.
