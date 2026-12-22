---
id: 547009d1-cc24-4a13-97f2-343b3f5890d8
---

# Liénard's Equation 2: Relaxation Oscillations, Worked

**A relaxation oscillation is a limit cycle made of slow drifts and sudden jumps, which Liénard's equation produces when its damping is large.**

## Before you start
<!-- bite: 4a196e71-ee2d-4e29-ae40-c97431a8410e -->

You should have read [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]], which covered Liénard's equation, the Liénard transformation, and the theorem that says when it has a limit cycle. This lesson carries straight on from it.

## What a relaxation oscillation is
<!-- bite: 41ff5f7a-4445-4728-8cb6-aa39c4c8cfe6 -->

Liénard's Equation 1 gave you Liénard's equation and when it has a limit cycle. What does that cycle look like as the damping grows and the motion turns into slow drifts and sudden jumps?

## Worked example 1: the gentle oscillator, mu = 1
<!-- bite: b478313f-4a85-48a4-8b2e-ed6c2819530d -->

**Formula.** We measure rather than solve: simulate $\dot{x}_1 = x_2$, $\dot{x}_2 = \mu(1-x_1^2)x_2 - x_1$ from $(2, 0)$, then read the amplitude (largest $x_1$ in the second half) and the period (time between successive upward zero crossings of $x_1$).

**Knowns:** $\mu = 1$, start $(2, 0)$.

**Want:** steady amplitude and period $= ?$

## Worked example 1 continued: the gentle oscillator
<!-- bite: 211628cf-6072-4891-9940-d0d433d51153 -->

**Put in the values:** the computed trace settles to amplitude **2.01** with period **6.66 s**. [[control-theory/93-limit-cycles-1|Lesson 93]]'s preview quoted exactly these numbers (amplitude 2.01, period 6.66 s) for the same equation — here you can see where they came from. The waveform is already slightly non-sinusoidal: $\mu = 1$ is not yet relaxation, but it is not a pure sine either (a pure sine would have period $2\pi \approx 6.28$ s).

![A near-sinusoidal waveform of displacement against time for mu equals 1 after transients, settling to amplitude 2.01 with period 6.66 seconds.](images/ct-w34-56-time-mu1.svg)

## Worked example 2: the relaxation oscillator, mu = 5
<!-- bite: 99228a60-362b-4e82-9e95-84f4b6ccec62 -->

**Formula.** Same measurement as worked example 1; only $\mu$ changes.

**Knowns:** $\mu = 5$, start $(2, 0)$.

**Want:** steady amplitude and period, and how the waveform changed $= ?$

## Worked example 2 continued: relaxation behaviour
<!-- bite: 5a951c0a-6e6b-4d15-a128-92ac9747dd64 -->

**Put in the values:** amplitude **2.02**, period **11.61 s**. Two facts stand out. First, the amplitude barely moved (2.01 to 2.02): the folds of the cubic at $x = \pm1$ fix the size, whatever $\mu$ is. Second, the period nearly doubled, and the shape changed completely — long slow drifts with near-vertical jumps, the relaxation waveform. For contrast, $\mu = 0.2$ gives amplitude 2.00 and period 6.30 s, almost the ideal sine's $2\pi$.

![A relaxation waveform: displacement against time for mu equals 5 settling to amplitude 2.02 with period 11.61 seconds, made of slow drifts and fast jumps.](images/ct-w34-56-time-mu5.svg)

## Worked example 3: reading the cycle on the cubic
<!-- bite: 6f1f3ef4-b527-4400-912f-7fe23d8261c6 -->

**Formula.** In the Liénard plane the slow manifold is $y = F(x) = 5(x^3/3 - x)$. Its folds are where $F'(x) = 5(x^2-1) = 0$, i.e. $x = \pm1$, with $F(1) = -10/3 \approx -3.33$ and $F(-1) = +3.33$.

**Knowns:** $\mu = 5$, start on the right-hand branch near $(2, F(2))$.

**Want:** describe one full cycle as slow pieces and jumps $= ?$

## Worked example 3 continued: slow drift, fold, jump
<!-- bite: 6f16ad44-7565-4b47-8665-dc79897d3c19 -->

**Put in the values:** on a right branch the state creeps slowly (that creep is most of the 11.61 s period). At the fold $(1, -3.33)$ the cubic turns back, the slow motion ends, and the state jumps fast at almost constant $y$ to the left branch. It creeps up that branch, folds at $(-1, 3.33)$, jumps back, and repeats. The jumps take a small fraction of the period, which is why the time trace looks like a staircase with cliffs.

![The Liénard plane for mu equals 5: the grey cubic slow manifold with folds marked at (1, -3.33) and (-1, 3.33), and the purple computed cycle creeping along the cubic and jumping between branches.](images/ct-w34-56-cubic-cycle.svg)

## Worked example 4: checking Liénard's conditions by hand
<!-- bite: 7da2a4a9-da1f-4122-9b89-75d61f578f21 -->

**Formula.** $f(x) = 5(x^2-1)$ and $F(x) = 5(x^3/3 - x)$ for $\mu = 5$. Evaluate both at $x = 0, 1, 2$.

**Knowns:** $\mu = 5$.

**Want:** $f(0)$, $f(1)$, $f(2)$, $F(1)$, $F(2)$, and a verdict $= ?$

## Worked example 4 continued: the condition check
<!-- bite: 37fe2112-9def-4c16-b71e-5890eab87ea4 -->

**Put in the values:** $f(0) = -5$ (energy fed in at the middle), $f(1) = 0$, $f(2) = 15$ (strongly damped far out). $F(1) = 5(1/3 - 1) = \mathbf{-3.33}$ and $F(2) = 5(8/3 - 2) = \mathbf{+3.33}$: $F$ is negative between 0 and 1, crosses the axis once at $x = \sqrt{3} \approx 1.73$, then grows without bound. Every condition of the theorem bite holds, $f$ is even and $F$ is odd, so there is a **unique stable limit cycle** — the one worked examples 2 and 3 measured.

![The damping curve f of x equals 5 times x squared minus 1: negative between -1 and 1, zero at both, and positive and growing outside.](images/ct-w34-56-fcurve.svg)

## Runnable check: simulate Van der Pol yourself
<!-- bite: 0b8e6688-a8ee-4980-8f2a-b64f3b098cbc -->

A fourth-order Runge–Kutta simulation (no libraries): save as `vdp.py` and run `python3 vdp.py` from the folder containing it. It measures the amplitude in the second half of the run and the period between the last two upward zero crossings, for $\mu = 1$ and $\mu = 5$:

## Runnable check continued: the program
<!-- bite: 198e6de0-6afa-480e-abd1-9cc9427c108f -->

```python
# vdp.py — run: python3 vdp.py
def simulate(mu, h=0.005, t_end=90.0):
    x, v = 2.0, 0.0
    t = 0.0
    xs, ts = [], []
    def acc(x, v):
        return mu * (1 - x * x) * v - x
    while t < t_end:
        ts.append(t); xs.append(x)
        k1x, k1v = v, acc(x, v)
        k2x, k2v = v + h / 2 * k1v, acc(x + h / 2 * k1x, v + h / 2 * k1v)
        k3x, k3v = v + h / 2 * k2v, acc(x + h / 2 * k2x, v + h / 2 * k2v)
        k4x, k4v = v + h * k3v, acc(x + h * k3x, v + h * k3v)
        x += h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        v += h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        t += h
    tail = xs[len(xs) // 2:]
    cross = [ts[i] for i in range(1, len(xs)) if xs[i - 1] < 0 <= xs[i] and ts[i] > t_end / 2]
    return max(tail), cross[-1] - cross[-2]

for mu in (1, 5):
    amp, per = simulate(mu)
    print(f"mu={mu}: amplitude {amp:.2f}, period {per:.2f} s")
```

## Runnable check continued: what you should see
<!-- bite: d17fb1c0-d79f-40fd-b65f-9bb14c64665c -->

```text
mu=1: amplitude 2.01, period 6.66 s
mu=5: amplitude 2.02, period 11.61 s
```

Those are worked examples 1 and 2, computed here by the code in the lesson rather than read off a picture. Try $\mu = 0.2$ in the loop: you should get amplitude 2.00 and period 6.30 s. Try $\mu = 20$ and the jumps get so violent that step $h = 0.005$ starts to wobble — halve $h$ and watch the period settle back; large-$\mu$ relaxation is stiff, and the step size is part of the experiment.

## Common pitfalls
<!-- bite: 864716d6-ae14-4236-b90c-283bf0b72ef4 -->

1. **Expecting the amplitude to grow with $\mu$.** It stays near 2.01–2.02 from $\mu = 1$ to $\mu = 5$; what grows is the period and the sharpness of the jumps.
2. **Calling the $\mu = 1$ waveform a sine.** Its period is 6.66 s, not $2\pi \approx 6.28$ s, and its peaks are already flattened.
3. **Forgetting which variable jumps.** In the Liénard plane the fast jump is at almost constant $y$, horizontally across to the other branch of the cubic — not a vertical drop.

## Common pitfalls continued: signs and steps
<!-- bite: b522a9c9-19e4-4477-9f32-46095b3da3ef -->

4. **Sign slip in $f$.** Van der Pol is $\ddot{x} - \mu(1-x^2)\dot{x} + x = 0$, so $f(x) = \mu(x^2-1)$ in $\ddot{x} + f(x)\dot{x} + g(x) = 0$. Writing $f = \mu(1-x^2)$ flips energy gain and loss and the theorem check fails.
5. **Reading the period off the first swings.** Measure after transients die (the second half of the run), or you report the spiral-in, not the cycle.
6. **Using a big step for large $\mu$.** The jump is nearly vertical; a coarse integrator smears it and invents periods. Halve $h$ until the numbers stop moving.

## Limits: a two-state, picture-shaped theory
<!-- bite: a43199de-174a-405a-afa1-5a745004b91b -->

- **Two states only.** The cubic picture, the fold reading and Liénard's theorem are plane results. [[control-theory/95-limit-cycles-3|Lesson 95]]'s warning applies: in three or more states, trajectories need not settle onto a simple cycle at all.
- **The theorem's shape conditions are restrictive.** Even $f$, odd $F$, one crossing — plenty of real damping curves fail these, and then existence must be shown another way ([[control-theory/95-limit-cycles-3|lesson 95]]'s trapping region, or simulation).
- **Large $\mu$ is stiff.** The slow-fast split that makes the picture readable also makes the equations hard to integrate accurately; the runnable check's step-halving note is not optional decoration.
- **Ideal circuit, ideal components.** A real Van der Pol circuit has parasitic losses that shift the amplitude from the idealised 2.02; the numbers here are the equation's, not a bench measurement.

## Check your understanding: worked problems
<!-- bite: a8751192-ff42-4f14-8227-3a35c79b3029 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="e984e489" answer="9" -->
   For $\mu = 3$, what is $f(2) = 3(2^2-1)$?

   <details><summary>Answer</summary>

   $f(2) = 3 \times 3 = \mathbf{9}$.

   </details>

2. <!-- q: exact id="8a58be22" answer="2" -->
   For $\mu = 3$, what is $F(2) = 3(2^3/3 - 2)$?

   <details><summary>Answer</summary>

   $F(2) = 3 \times (8/3 - 2) = 3 \times 2/3 = \mathbf{2}$.

   </details>

3. <!-- q: exact id="b7634f34" answer="6.3" sigfigs="2" -->
   A Van der Pol simulation with $\mu = 0.2$ measures a period of 6.30 s. How close is that to the ideal sine period $2\pi = 6.28$ s, as a percentage difference?

   <details><summary>Answer</summary>

   $(6.30 - 6.28)/6.28 \times 100 \approx \mathbf{0.3\%}$: at small $\mu$ the cycle is nearly the linear sine's.

   </details>

4. <!-- q: sketch id="8f70e679" -->
   Sketch the Liénard cubic $y = 5(x^3/3 - x)$ for $-2 \le x \le 2$. Mark both folds, the slow direction along each branch, and where the fast jumps land.

   <details><summary>Answer</summary>

   ![The cubic with folds at (1, -3.33) and (-1, 3.33) and the purple cycle creeping along it and jumping between branches.](images/ct-w34-56-cubic-cycle.svg)

   What to check: the cubic crosses the axis at $x = 0$ and $x = \pm\sqrt{3} \approx \pm1.73$; folds at $(\pm1, \mp3.33)$; creep along branches, horizontal jumps at the folds.

   </details>

## Before moving on
<!-- bite: 2af84e9c-a42f-41c7-b69c-c807cf378dca -->

You can write Liénard's equation, check its theorem conditions, and read a relaxation cycle off the cubic. **Next:** [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]], which proves stability in any number of states — the plane pictures of [[control-theory/87-phase-plane-1|lesson 87]] to [[control-theory/98-lienards-equation-2|lesson 98]] stop working there.

## Related
<!-- bite: eecc8da3-66f2-48a1-8020-47179177450c -->

- Previous: [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]] — Liénard's equation, the Liénard transformation, and the theorem that says when it has a limit cycle.
- [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]]: the same oscillator introduced.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: eec33f37-ea29-48dc-8a31-da83e19a9a72 -->

**Level:** Advanced. **Covers:** The Van der Pol oscillator gentle and slow-fast, a relaxation cycle read off the cubic, and Liénard's conditions checked by hand.

**Where it sits:** lesson 98 of 122, part 2 of 2 on liénard's equation, the last of the phase-plane lessons, before Lyapunov stability (57).

Planned from the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave34.py`; the runnable check was extracted and run with the output shown.
