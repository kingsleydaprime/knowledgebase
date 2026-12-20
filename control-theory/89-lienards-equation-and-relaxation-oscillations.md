---
id: 547009d1-cc24-4a13-97f2-343b3f5890d8
---

# Liénard's Equation and Relaxation Oscillations

Lessons 87 and 88 asked whether a limit cycle exists. What does that cycle actually look like, and what happens when the middle of the swing actively feeds energy in? Liénard's equation is the standard second-order oscillator with a position-dependent damping term, and the Van der Pol circuit is its famous example: gentle settings give a near-sine wave, strong settings give a slow drift punctuated by sudden jumps.

## Before you start
<!-- bite: 4a196e71-ee2d-4e29-ae40-c97431a8410e -->

You should have read [[control-theory/87-limit-cycles-1|87 — Limit Cycles 1: Stable, Unstable and Semi-Stable]] (what a limit cycle is) and [[control-theory/88-limit-cycles-2|88 — Limit Cycles 2: Proving They Exist or Don't]] (Bendixson's and Poincaré–Bendixson's tests), and be comfortable with phase-plane trajectories from lesson 84.

After this lesson you will be able to:

1. write a second-order oscillator in Liénard's form and transform it to the Liénard plane;
2. say when Liénard's theorem guarantees a limit cycle;
3. read a relaxation oscillation as slow motion along a cubic plus fast jumps off its folds;
4. measure a limit cycle's amplitude and period from a simulation you ran yourself.

## What Liénard's equation is
<!-- bite: b137d513-c54a-4bde-bc6d-9e8bdb57c6bb -->

In words first: a mass on a spring whose friction depends on where the mass is. Near the middle the "friction" is actually negative — it pushes the swing bigger — while far out it is strongly positive and wastes energy. That balance is what fixes the swing size.

$$\ddot{x} + f(x)\dot{x} + g(x) = 0$$

Here $x$ is the displacement, $f(x)$ is the damping function, and $g(x)$ is the restoring term (for a spring, $g(x) = x$). The Van der Pol oscillator of lesson 87 is

$$\ddot{x} - \mu(1 - x^2)\dot{x} + x = 0, \qquad \mu > 0$$

so $f(x) = \mu(x^2 - 1)$ and $g(x) = x$. Small $\mu$ means weak nonlinear damping; large $\mu$ means the negative damping near the middle is strong.

## Seeing the damping curve
<!-- bite: 8c244904-333d-48f7-9eb6-f53f86f7a512 -->

![The damping curve f of x equals 5 times x squared minus 1, negative between -1 and 1 and positive outside.](images/ct-w34-56-fcurve.svg)

## Think of it like this
<!-- bite: fb76fa1c-dbec-42f2-a5b5-cef32b9ef035 -->

A cistern that fills slowly through a thin pipe, then empties quickly through the flush valve. Most of the time nothing dramatic happens — the water creeps up — and then, suddenly, it all goes. A relaxation oscillator does the same thing in phase space: a long slow creep along a curve, then a near-instant jump to the other side, over and over.

**Where the analogy stops working.** A cistern's jump is triggered by a float reaching a level. Here there is no switch: the jump happens because the slow curve simply ends (it folds back), so the state has nowhere slow left to be.

## Terms used in Liénard's equation
<!-- bite: 9528beb6-5a2c-4211-a129-0abb6d57a4d7 -->

1. **Liénard's equation**: This is also known as the **Liénard oscillation equation**. It is the second-order equation $\ddot{x} + f(x)\dot{x} + g(x) = 0$ above, with the damping depending on position rather than being a constant.
2. **Damping function $f(x)$**: This is how much friction (or energy gain, when negative) the system applies at displacement $x$. For Van der Pol, $f(x) = \mu(x^2-1)$: negative between $-1$ and $1$, positive outside.
3. **Restoring term $g(x)$**: This is the spring-like pull back towards the middle. In most of this lesson $g(x) = x$.

## More terms used in Liénard's equation
<!-- bite: 1c93c11e-ff5d-48eb-a904-25b795d679ee -->

4. **Integral curve $F(x)$**: This is the accumulated damping, $F(x) = \int_0^x f(y)\,dy$. For Van der Pol, $F(x) = \mu(x^3/3 - x)$, a cubic.
5. **Relaxation oscillation**: This is also known as a **slow-fast oscillation**. It is a periodic motion made of long slow phases and short fast jumps, produced when $\mu$ is large.
6. **Slow manifold and fold**: The slow manifold is the cubic curve $y = F(x)$ in the Liénard plane, where the motion creeps. A fold is a local maximum or minimum of that cubic, where the slow motion runs out of road and jumps.

## The Liénard transformation
<!-- bite: 4d9b554c-3572-4269-af47-abd77e034ccf -->

Why transform at all? Because the $x$–$\dot{x}$ plane hides the structure. Set $y = \dot{x} + F(x)$, where $F'(x) = f(x)$. Differentiating and using the equation gives the Liénard plane system:

$$\dot{x} = y - F(x), \qquad \dot{y} = -g(x)$$

For Van der Pol with $g(x) = x$ this is $\dot{x} = y - \mu(x^3/3 - x)$, $\dot{y} = -x$. Now the cubic $y = F(x)$ is the $x$-nullcline: where $\dot{x} = 0$. When $\mu$ is large, trajectories hug this cubic (the slow manifold) and jump horizontally off its folds — worked example 3 draws exactly that. Seeing the cubic and its cycle: ![The cubic slow manifold for mu equals 5 with folds at (1, -3.33) and (-1, 3.33) and the computed cycle creeping along it.](images/ct-w34-56-cubic-cycle.svg)

## When a limit cycle exists
<!-- bite: 46e9a8bc-bdb6-4a1a-8e0f-a2d5419e86fd -->

Liénard's theorem, in the form this lesson uses: suppose $f$ is even, $g(x) = x$, and $F(x) = \int_0^x f$ is odd, negative just right of the origin, and eventually increasing without bound, crossing the axis exactly once for $x > 0$. Then the equation has a limit cycle, and for the Van der Pol-shaped $F$ it is the unique one — every starting point except the origin is drawn to it.

Read the conditions physically: negative $F$ near the middle means energy is fed in there; $F$ growing without bound far out means energy is wasted there. Small swings grow, large swings shrink, so a self-sustained swing sits in between. Lesson 88's Poincaré–Bendixson test would also apply here, but it only promises *a* cycle somewhere in a trap; Liénard's shape conditions pin down the Van der Pol case completely.

## Worked example 1: the gentle oscillator, mu = 1
<!-- bite: b478313f-4a85-48a4-8b2e-ed6c2819530d -->

**Formula.** We measure rather than solve: simulate $\dot{x}_1 = x_2$, $\dot{x}_2 = \mu(1-x_1^2)x_2 - x_1$ from $(2, 0)$, then read the amplitude (largest $x_1$ in the second half) and the period (time between successive upward zero crossings of $x_1$).

**Knowns:** $\mu = 1$, start $(2, 0)$.

**Want:** steady amplitude and period $= ?$

## Worked example 1 continued: the gentle oscillator
<!-- bite: 211628cf-6072-4891-9940-d0d433d51153 -->

**Put in the values:** the computed trace settles to amplitude **2.01** with period **6.66 s**. Lesson 87's preview quoted exactly these numbers (amplitude 2.01, period 6.66 s) for the same equation — here you can see where they came from. The waveform is already slightly non-sinusoidal: $\mu = 1$ is not yet relaxation, but it is not a pure sine either (a pure sine would have period $2\pi \approx 6.28$ s).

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

- **Two states only.** The cubic picture, the fold reading and Liénard's theorem are plane results. Lesson 88's warning applies: in three or more states, trajectories need not settle onto a simple cycle at all.
- **The theorem's shape conditions are restrictive.** Even $f$, odd $F$, one crossing — plenty of real damping curves fail these, and then existence must be shown another way (lesson 88's trapping region, or simulation).
- **Large $\mu$ is stiff.** The slow-fast split that makes the picture readable also makes the equations hard to integrate accurately; the runnable check's step-halving note is not optional decoration.
- **Ideal circuit, ideal components.** A real Van der Pol circuit has parasitic losses that shift the amplitude from the idealised 2.02; the numbers here are the equation's, not a bench measurement.

## Check your understanding
<!-- bite: 61e45664-2e1c-4108-ae3a-3737f05b00d6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8396eb9f" -->
   For Van der Pol with $\mu = 5$ in Liénard form $\ddot{x} + f(x)\dot{x} + g(x) = 0$, what are $f$ and $g$?

   - [ ] $f(x) = 5(1-x^2)$, $g(x) = x$
   - [x] $f(x) = 5(x^2-1)$, $g(x) = x$
   - [ ] $f(x) = 5(x^2-1)$, $g(x) = 5x$
   - [ ] $f(x) = x^2-1$, $g(x) = x$

   <details><summary>Answer</summary>

   $\ddot{x} - \mu(1-x^2)\dot{x} + x = 0$ moves to $\ddot{x} + \mu(x^2-1)\dot{x} + x = 0$, so $f(x) = \mu(x^2-1)$ and $g(x) = x$.

   </details>

2. <!-- q: exact id="0edbe115" answer="15" -->
   For $\mu = 5$, what is $f(2) = 5(2^2-1)$?

   <details><summary>Answer</summary>

   $f(2) = 5 \times 3 = \mathbf{15}$: strongly positive damping far from the middle.

   </details>

3. <!-- q: mcq id="de934537" -->
   What happens to the Van der Pol limit cycle as $\mu$ grows from 1 to 5?

   - [ ] Amplitude roughly doubles, period stays near 6.66 s
   - [x] Amplitude stays near 2, period grows from 6.66 s to 11.61 s and the waveform develops fast jumps
   - [ ] Amplitude shrinks to 1, period halves
   - [ ] The cycle disappears

   <details><summary>Answer</summary>

   Amplitude 2.01 to 2.02, period 6.66 s to 11.61 s, and slow drift plus fast jumps replace the near-sine.

   </details>

4. <!-- q: open id="c243d80b" -->
   On the Liénard cubic for $\mu = 5$, a trajectory reaches the fold $(1, -3.33)$. What happens next, and why?

   <details><summary>Answer</summary>

   It jumps fast, at almost constant $y$, to the other (left) branch of the cubic, then creeps slowly along it. At the fold the cubic turns back, so there is no nearby slow motion to continue with; the fast dynamics carry the state across until it meets the cubic again.

   </details>

5. <!-- q: open id="d4d11e30" -->
   Why does Liénard's theorem give a limit cycle for Van der Pol, in one sentence about energy?

   <details><summary>Answer</summary>

   $F$ is negative near the middle (small swings gain energy) and grows without bound outside (large swings lose energy), so small and large swings are both pushed towards a middle size, which is the cycle.

   </details>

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

You can write Liénard's equation, check its theorem conditions, and read a relaxation cycle off the cubic. **Next:** [[control-theory/90-lyapunov-stability-1|90 — Lyapunov Stability 1: What Stable Means]], which proves stability in any number of states — the plane pictures of lessons 84 to 89 stop working there.

## Related
<!-- bite: eecc8da3-66f2-48a1-8020-47179177450c -->

- Previous: [[control-theory/88-limit-cycles-2|88 — Limit Cycles 2: Proving They Exist or Don't]] — its trapping test is the general tool behind this lesson's special-case theorem.
- [[control-theory/87-limit-cycles-1|87 — Limit Cycles 1: Stable, Unstable and Semi-Stable]]: the same oscillator introduced.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: eec33f37-ea29-48dc-8a31-da83e19a9a72 -->

**Level:** Advanced. **Covers:** Liénard's equation and the Van der Pol oscillator, the damping and integral curves, the Liénard transformation, Liénard's theorem, and relaxation oscillations read as slow cubics plus fast jumps — four formula-first worked examples, each pictured, and a runnable simulation checked against them.

**Where it sits:** lesson 89 of 105, the last of the phase-plane lessons, before Lyapunov stability (57).

Planned from the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave34.py`; the runnable check was extracted and run with the output shown.
