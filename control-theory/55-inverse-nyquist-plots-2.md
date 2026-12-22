---
id: 24434150-a0a3-41ea-b53b-9a0cffa4c3ef
---

# Inverse Nyquist Plots 2: The Inverse Plot, Worked

**An inverse Nyquist plot draws $1/G(j\omega)$ instead of $G(j\omega)$, and its stability verdicts are read against the same point, $-1$.**

## Before you start
<!-- bite: d7ae8720-c1e1-4f20-a828-b9f57092b36d -->

You should have read [[control-theory/54-inverse-nyquist-plots-1|54 — Inverse Nyquist Plots 1: Reading the Inverse Plot]], which covered plotting 1/G, and reading margins, encirclements and the sensitivity disc from the inverse plot. This lesson carries straight on from it.

## What an inverse Nyquist plot is
<!-- bite: f817b6ae-bdc9-42a1-9ed0-d5048919b2fd -->

Inverse Nyquist Plots 1 turned every Nyquist rule into its inverse form. Can you read the verdicts straight off an inverse plot you've never seen?

## Worked example 1: reading both margins from the inverse plot
<!-- bite: 4cc84110-3c45-492c-85b3-2272fb745f27 -->

**Formula.** $GM = |\text{inverse negative-real crossing}|$; $PM = 180° - (\text{angle of the inverse unit-circle point})$.

**Knowns:** $L(s) = 1/(s(s+1)(s+2))$. In the $L$ plane: negative-real crossing at $-1/6$ ([[control-theory/49-nyquist-1|lesson 49]]), unit-circle crossing at angle $-126.6°$ (crossover $0.446$ rad/s).

**Want:** $GM$ and $PM$ read from the inverse plot $= ?$

## Worked example 1 continued: reading both margins from the inverse plot
<!-- bite: 836efb70-5ca0-44c2-ad3a-c18f0751b1e5 -->

**Put in the values:** the reciprocal of $-1/6$ is $\mathbf{-6}$, so $GM = \mathbf{6}$. The reciprocal of the unit point at $-126.6°$ is the unit point at $+126.6°$, namely $-0.596 + 0.803j$, so $PM = 180 - 126.6 = \mathbf{53.4°}$. Both agree with [[control-theory/49-nyquist-1|lesson 49]]'s reading, as they must: same loop, reciprocal picture.

![Inverse Nyquist plot of 1/(s(s+1)(s+2)) with unit circle dashed: negative-real crossing at -6 gives gain margin 6, and the unit-circle point at 126.6 degrees gives phase margin 53.4 degrees.](images/ct-w31-32-we1-read.svg)

## Worked example 2: two clockwise wraps, read on the inverse plot
<!-- bite: 78a30ade-ae58-4291-af04-fed349294005 -->

**Formula.** $Z = P_z + N_{\text{inv}}$; here the plant $K/(s(s+1)(s+4))$ has no zeros at all, so $P_z = 0$ and $Z$ is just the clockwise wrap count. $GM$ is the inverse crossing distance, as in worked example 1.

**Knowns:** $L(s) = 30/(s(s+1)(s+4))$. In the $L$ plane (worked example 1 of [[control-theory/50-nyquist-2|lesson 50]]) it crosses the negative real axis at $-1.5$ and wraps $-1$ twice clockwise.

**Want:** the inverse crossing, $GM$, and $Z$ from the inverse plot $= ?$

## Worked example 2 continued: two clockwise wraps, read on the inverse plot
<!-- bite: 4aec7524-a2b7-42a2-b9c4-054c1fd89331 -->

**Put in the values:** the reciprocal crossing is $1/(-1.5) = \mathbf{-0.667}$, so $GM = \mathbf{0.667}$: the gain must fall, by a factor of $0.667$, just to reach the edge. The inverse curve wraps $-1$ **twice clockwise**, so $N_{\text{inv}} = 2$ and $Z = 0 + 2 = \mathbf{2}$, unstable — the same verdict [[control-theory/49-nyquist-1|lesson 49]] reached by counting $N = 2$ with $P = 0$, now read off the reciprocal picture with no $P$ needed.

![Inverse Nyquist plot for 30/(s(s+1)(s+4)): crosses the negative real axis at -0.667 and encircles -1 twice clockwise; with no right-half-plane zeros, Z = 2 directly from the inverse count.](images/ct-w31-32-we2-two-cw.svg)

## Worked example 3: an unstable plant, judged without counting P
<!-- bite: a739566a-9107-41e6-a4ad-d0df032953cc -->

**Formula.** $Z = P_z + N_{\text{inv}}$ again — $P$, the unstable-pole count of the plant, does not appear. Compare with [[control-theory/49-nyquist-1|lesson 49]]'s $Z = N + P$ on the $L$ plane.

**Knowns:** $L(s) = K/((s-1)(s+2))$, one unstable pole ($P = 1$), no zeros ($P_z = 0$). In the $L$ plane, $K = 4$ encircles $-1$ once anticlockwise ($Z = 0$) and $K = 1$ never encircles it ($Z = 1$) — [[control-theory/49-nyquist-1|lesson 49]], worked example 2.

**Want:** the inverse verdicts at $K = 4$ and $K = 1$ $= ?$

## Worked example 3 continued: an unstable plant, judged without counting P
<!-- bite: d484a015-666a-4c6a-9fba-8e9e5351d768 -->

**Put in the values:** at $K = 4$ the inverse curve does **not** encircle $-1$ at all: $N_{\text{inv}} = 0$, so $Z = \mathbf{0}$, stable. At $K = 1$ the inverse curve wraps $-1$ once **clockwise**: $N_{\text{inv}} = 1$, so $Z = \mathbf{1}$, unstable. The plant's unstable pole, which forced [[control-theory/49-nyquist-1|lesson 49]] to demand an anticlockwise wrap, has been absorbed into the reciprocal picture: the inverse count already knows about it. That is the practical payoff of this lesson's criterion.

![Inverse Nyquist plots for K/((s-1)(s+2)): K = 4 in blue does not encircle -1, so Z = 0; K = 1 in grey encircles it once clockwise, so Z = 1, with no separate count of the plant pole needed.](images/ct-w31-32-we3-unstable-plant.svg)

## Worked example 4: testing against the inverted sensitivity disc
<!-- bite: 14e98cb4-01f3-4dab-9c69-d8b1ae103cd7 -->

**Formula.** For a chosen $M_s$, centre $= -1/(1 - 1/M_s^2)$ and radius $= (1/M_s)/(1 - 1/M_s^2)$ in the inverse plane; the inverse curve must stay outside.

**Knowns:** our loop $L = 1/(s(s+1)(s+2))$, whose $M_s$ is $1.57$ ([[control-theory/49-nyquist-1|lesson 49]]). Test it against $M_s = 2$ and against $M_s = 1.5$.

**Want:** both discs, and the verdicts $= ?$

## Worked example 4 continued: testing against the inverted sensitivity disc
<!-- bite: eafecf55-add4-4938-9313-5408e4fb2cde -->

**Put in the values:** for $M_s = 2$: centre $\mathbf{-4/3}$, radius $\mathbf{2/3}$. The inverse curve's closest distance to that centre is $\mathbf{1.016} > 0.667$: outside the disc, so $M_s \leq 2$ passes, consistent with $M_s = 1.57$. For $M_s = 1.5$: centre $\mathbf{-1.8}$, radius $\mathbf{1.2}$; the closest distance is $\mathbf{1.083} < 1.2$: inside the disc, so $M_s \leq 1.5$ fails — again consistent, since $1.57 > 1.5$. One disc, one distance measurement, the whole robustness verdict, in the reciprocal plane.

![Inverse Nyquist plot of 1/(s(s+1)(s+2)) with the inverted sensitivity discs drawn: Ms = 2 disc centred at -4/3 with radius 2/3 is stayed outside (closest distance 1.016), while the Ms = 1.5 disc centred at -1.8 with radius 1.2 is entered (closest distance 1.083).](images/ct-w31-32-we4-ms-circle.svg)

## Runnable check: winding numbers on the contour
<!-- bite: edaf297a-7384-4886-88b1-fc5eba61bb6a -->

The inverse winding count of worked example 3, computed on the full Nyquist contour (imaginary axis, origin detour, large arc), with the $K = 1$ gain-margin read-off. Save as `inverse_winding.py` and run `python3 inverse_winding.py` — only `cmath` and `math`:

```python
import cmath, math
def L(s):
    return 4 / ((s - 1) * (s + 2))
S = []
ws = [10 ** (-3 + i * 0.05) for i in range(107)]
S += [-1j * w for w in reversed(ws)]
S += [0.001 * cmath.exp(1j * math.radians(-90 + 5 * i)) for i in range(37)]
S += [1j * w for w in ws]
S += [200 * cmath.exp(1j * math.radians(90 - 5 * i)) for i in range(1, 37)]
def wind(pts, centre):
    tot, prev = 0.0, pts[0] - centre
    for p in pts[1:] + [pts[0]]:
        cur = p - centre
        tot += math.degrees(cmath.phase(cur / prev))
        prev = cur
    return tot / 360
pts = [1 / L(s) for s in S]
print(f"inverse plot, clockwise wraps of -1: {-round(wind(pts, -1))} (Pz=0) so Z = {-round(wind(pts, -1))}")
print(f"GM read-off: inverse crosses at -6 for the K=1 loop of WE1, GM = 6")
```

You should see:

```text
inverse plot, clockwise wraps of -1: 0 (Pz=0) so Z = 0
GM read-off: inverse crosses at -6 for the K=1 loop of WE1, GM = 6
```

Set the gain in `L` to $1$ instead of $4$ and the first line becomes one clockwise wrap, $Z = 1$: the unstable plant of worked example 3, counted without ever counting $P$.

## Common pitfalls
<!-- bite: 655807fe-63f7-4936-8dfd-407c0af8f0d4 -->

1. **Reciprocating the gain margin.** The margin **is** the inverse crossing distance ($-6$ means $GM = 6$). Taking $1/6$ again undoes the mapping and reports the $L$-plane crossing as a margin.
2. **Measuring phase margin from the negative axis.** In the inverse plane the unit point sits at $180° - PM$ from the **positive** real axis. The $53.4°$ of worked example 1 is $180 - 126.6$, not $126.6 - 90$ or any other combination.

## Common pitfalls continued: counts and circles
<!-- bite: 6dba042d-e0e1-479b-ae22-61e402dcca7f -->

3. **Forgetting the right-half-plane zeros.** The clean count $Z = N_{\text{inv}}$ holds only when $P_z = 0$. Each right-half-plane zero adds one: a loop with one such zero and an anticlockwise inverse wrap ($N_{\text{inv}} = -1$) has $Z = 0$, not $-1$.
4. **Counting wraps on an open sweep.** The inverse curve still needs its closing arcs: for a type-1 loop the origin detour maps to a small arc through the origin, and the high-frequency ends join through infinity. Straight-line joins miscount, exactly as in [[control-theory/49-nyquist-1|lesson 49]].
5. **Centring the sensitivity disc at $-1$.** Inversion moves the centre: for $M_s = 2$ it is $-4/3$, radius $2/3$ (worked example 4). Testing against a disc centred at $-1$ in the inverse plane tests a different, wrong condition.
6. **Copying the $L$-plane count onto the inverse plot.** For an unstable plant the counts differ by $P$: worked example 3's $K = 4$ loop wraps $-1$ once anticlockwise in the $L$ plane and not at all in the inverse plane. Count the curve you drew.

## Limits: where the reciprocal picture strains
<!-- bite: e779a409-7482-4093-bd1f-0ffd6a151714 -->

- **Right-half-plane zeros shift the count.** $Z = P_z + N_{\text{inv}}$ is exact, but the simple "$Z$ equals the wraps" needs $P_z$ counted separately; a plant with a right-half-plane zero ([[control-theory/45-frequency-response-3|lesson 45]]'s bandwidth cap) is exactly where this bites.
- **The curve passes through the origin and infinity.** Type-1 loops start the inverse plot at the origin and strictly proper loops end it at infinity, so any finite drawing is cropped, as in the pictures here. Encirclement counting on the cropped drawing must still imagine the closing arcs.
- **Measurement noise blows up there.** Where $|L|$ is small, $1/L$ is huge and its errors are huger: a measured inverse plot is least trustworthy at high frequency, which is also where [[control-theory/52-nyquist-4|lesson 52]]'s weights grow. Use it for structure and low-frequency margins, not for high-frequency fine print.

## Check your understanding: worked problems
<!-- bite: 59ea5719-b20e-4987-bc9b-ac656cbe204f -->

Work each one on paper first, then check.

1. <!-- q: exact id="31d82313-2612-43a9-b48f-b6faebfc7b9b" answer="0.4" sigfigs="2" -->
   An inverse plot crosses the negative real axis at $-0.4$. What is the gain margin, and what does its size tell you about the gain?

   <details><summary>Answer</summary>

   $GM = \mathbf{0.4}$, below $1$: the loop is already past the edge, and the gain must **fall** to $0.4$ of its present value just to reach marginal stability (compare worked example 2).

   </details>

2. <!-- q: exact id="05ba3119-c458-44ce-830a-e82d2af12fa4" answer="10" accept="10°" -->
   An inverse plot's unit-circle point sits at $170°$ from the positive real axis. What is the phase margin?

   <details><summary>Answer</summary>

   $PM = 180 - 170 = \mathbf{10°}$: very fragile, however good the gain margin looks.

   </details>

3. <!-- q: mcq id="c4da7a20-802e-46f7-ad03-5be9346d71e0" -->
   For $M_s = 2$, where is the forbidden disc in the inverse plane?

   - [ ] Centre $-1$, radius $0.5$
   - [x] Centre $-4/3$, radius $2/3$
   - [ ] Centre $-2$, radius $0.5$
   - [ ] Centre $0$, radius $0.5$

   <details><summary>Answer</summary>

   Centre $-1/(1 - 1/4) = -4/3$ and radius $(1/2)/(3/4) = 2/3$ (worked example 4). The disc moves when inverted; only its $L$-plane version is centred at $-1$.

   </details>

4. <!-- q: exact id="490edfa0-0f97-4b5c-89a8-5b2f94658090" answer="0" -->
   A loop has one right-half-plane zero ($P_z = 1$). Its inverse plot encircles $-1$ once anticlockwise. How many closed-loop poles are unstable?

   <details><summary>Answer</summary>

   Anticlockwise once is $N_{\text{inv}} = -1$, so $Z = P_z + N_{\text{inv}} = 1 - 1 = \mathbf{0}$: stable, by the zero's contribution exactly cancelling the anticlockwise wrap.

   </details>

5. <!-- q: sketch id="f0a93c69-5693-4ecc-8ddd-0b1f307f8d1b" -->
   Sketch the inverse Nyquist plot of $L(s) = 4/(s(s+1)(s+3))$. Mark the negative-real crossing, the unit-circle point, and give the verdict.

   <details><summary>Answer</summary>

   ![Answer inverse sketch of 4/(s(s+1)(s+3)): crosses the negative real axis at -3, unit point at 150.2 degrees giving phase margin 29.8 degrees, and does not encircle -1.](images/ct-w31-32-quiz-sketch.svg)

   What to check:
   - In the $L$ plane the crossing is at $-4/12 = -1/3$ (at $\omega = \sqrt{3}$ rad/s), so the inverse crossing is $\mathbf{-3}$ and $GM = \mathbf{3}$.
   - Crossover in the $L$ plane is at $\omega_c = 0.932$ rad/s with phase $-150.2°$; inverted, the unit point is at $150.2°$, so $PM = \mathbf{29.8°}$.
   - No encirclement of $-1$ and $P_z = 0$ give $Z = \mathbf{0}$: stable, though the phase margin is below target.

   </details>

## Before moving on
<!-- bite: 3c406f44-f26a-4bf9-9e47-acfdace95b85 -->

You can draw $1/L$, read both margins, transform the sensitivity disc, and count $Z$ directly from the inverse wraps. **Next:** [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]], the modern way of writing a model, which handles many inputs and outputs at once.

## Related
<!-- bite: db71c175-7bb6-4939-ba1e-19ad2b02c29e -->

- Previous: [[control-theory/54-inverse-nyquist-plots-1|54 — Inverse Nyquist Plots 1: Reading the Inverse Plot]] — plotting 1/G, and reading margins, encirclements and the sensitivity disc from the inverse plot.
- [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]]: the $L$-plane count this lesson transforms.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 561507b3-5003-4495-beb9-80dd978eca11 -->

**Level:** Advanced. **Covers:** Both margins, two clockwise wraps, an unstable plant and the inverted sensitivity disc, all read on the inverse plot.

**Where it sits:** lesson 55 of 122, part 2 of 2 on inverse nyquist plots, the last classical lesson before state space (33).

Planned from the SSG 435 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave31.py`; the runnable check was extracted from this lesson and run with the output shown.
