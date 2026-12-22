---
id: 1795b37d-f38d-4fc4-aeb2-7b929209b330
---

# Nyquist 2: The Nyquist Criterion, Worked

**The Nyquist criterion counts how many times the loop's Nyquist curve wraps $-1$ to find how many closed-loop poles are unstable.**

## Before you start
<!-- bite: c72a88ad-0b39-46e1-beb8-8947c1092f8e -->

You should have read [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]], which covered deciding stability by counting how often one curve goes around −1, and the margins on that curve. This lesson carries straight on from it.

## What the Nyquist criterion is
<!-- bite: 5723d8e2-3510-476c-af3f-64e09297e2e7 -->

Nyquist 1 gave you $N = Z - P$ and the margins on a Nyquist curve. Can you count the wraps when the plant itself is unstable?

## Worked example 1: counting encirclements on a fresh contour
<!-- bite: c5c3f1df-23cb-4210-ac23-fb0dfd09dd1c -->

**Formula.** $N = Z - P$, with $N$ counting clockwise encirclements of $-1$ by the full Nyquist curve. For this plant $P = 0$, so $Z = N$: stable exactly when $N = 0$.

**Knowns:** $L(s) = K/(s(s+1)(s+4))$. The phase is $-180°$ at $\omega = 2$ rad/s (since $\omega^2 = 1 \times 4$), where $|L| = K/20$. Test $K = 12$ and $K = 30$.

**Want:** $N$ and $Z$ in each case, and the gain margin $= ?$

## Worked example 1 continued: counting encirclements on a fresh contour
<!-- bite: d23b7c36-e981-49a4-b70b-0cb690182020 -->

**Put in the values:** at $K = 12$ the curve crosses the negative real axis at $-12/20 = \mathbf{-0.6}$, to the right of $-1$, so $-1$ sits outside the closed curve: $N = 0$ and $Z = \mathbf{0}$, stable, with $GM = 20/12 = 1.67$. At $K = 30$ the crossing is at $\mathbf{-1.5}$, left of $-1$, so the curve wraps $-1$ twice clockwise: $N = 2$ and $Z = \mathbf{2}$, unstable. Routh agrees: $K_u = 1 \times 4 \times (1 + 4) = 20$ sits between the two gains tested.

![Nyquist plots of K/(s(s+1)(s+4)): K = 12 crosses the negative real axis at -0.6, right of -1, stable with N = 0; K = 30 crosses at -1.5, left of -1, encircling it twice clockwise, N = 2 and Z = 2.](images/ct-w31-29-we1-two-gains.svg)

## Worked example 2: an unstable plant that the loop stabilises
<!-- bite: f5a383f1-bbc5-4e76-9633-2e4a0510750c -->

**Formula.** Same criterion, now with $P$ counted: $Z = N + P$. Stability needs $N = -P$, anticlockwise wraps.

**Knowns:** $L(s) = K/((s-1)(s+2))$, with one unstable pole of its own, so $P = 1$. The closed-loop characteristic equation is $s^2 + s + (K - 2)$, stable exactly when $K > 2$. Test $K = 1$ and $K = 4$.

**Want:** $N$ and $Z$ in each case $= ?$

## Worked example 2 continued: an unstable plant that the loop stabilises
<!-- bite: 7c474d51-497d-438d-aaf7-90d87b36ddbb -->

**Put in the values:** at $K = 1$ the curve never reaches around $-1$: $N = 0$, so $Z = 0 + 1 = \mathbf{1}$ — the closed loop keeps the plant's unstable mode (its root is at $s = +0.618$). At $K = 4$ the curve goes around $-1$ once **anticlockwise**: $N = -1$, so $Z = -1 + 1 = \mathbf{0}$, stable, with closed-loop poles at $-0.5 \pm 1.323j$. Too little gain left the falling pole uncaught; enough gain wraps the point the right way.

![Nyquist plots of K/((s-1)(s+2)) with P = 1: K = 1 never encircles -1 so Z = 1, while K = 4 encircles it once anticlockwise, N = -1, giving Z = 0 and a stable loop.](images/ct-w31-29-we2-unstable.svg)

## Worked example 3: all three margins on one curve
<!-- bite: 2073727c-90ca-40c8-887b-8b7f531587f1 -->

**Formula.** $GM = 1/|L|$ where the curve crosses the negative real axis; $PM$ from where it crosses the unit circle; $M_s = 1/(\text{shortest distance to } -1)$.

**Knowns:** $L(s) = 2/(s(s+1)(s+2))$, our running loop at double gain. Its phase is $-180°$ at $\omega = \sqrt{2}$ rad/s, where $|L| = 2/6 = 1/3$.

**Want:** $GM$, $PM$, and $M_s$, each against its target $= ?$

## Worked example 3 continued: all three margins on one curve
<!-- bite: 852a9063-9c59-4ef5-8ded-591da5158901 -->

**Put in the values:** $GM = \mathbf{3.0}$ ($9.5$ dB, past the $6$ dB target). Crossover is at $\omega_c = 0.749$ rad/s with phase $-147.39°$, so $PM = \mathbf{32.6°}$ — below the $45°$ target. The curve's closest approach to $-1$ is $\mathbf{0.432}$ (near $\omega = 0.92$ rad/s), giving $M_s = 1/0.432 = \mathbf{2.31}$, above its target of $2$. Verdict: the gain margin looks comfortable while the loop is fragile, exactly the lesson's warning, now on fresh numbers.

![Nyquist plot of 2/(s(s+1)(s+2)) with the unit circle dashed: gain margin 3 from the -0.333 crossing, phase margin 32.6 degrees at crossover, and a closest approach of 0.432 to -1 giving Ms = 2.31.](images/ct-w31-29-we3-margins.svg)

## Runnable check: count the wraps by winding
<!-- bite: 27a65482-7ff9-458a-8140-df88b8c8835e -->

Worked example 1's counts, computed by adding up the angle the vector to $-1$ turns through around the whole contour. Save as `winding.py` and run `python3 winding.py` — only `cmath` and `math`:

```python
import cmath, math
# winding of L(s(w)) about -1 on the full Nyquist contour (imag axis + detour + large arc)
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
for K in (12, 30):
    pts = [K / (s * (s + 1) * (s + 4)) for s in S]
    N = -round(wind(pts, -1))
    print(f"K={K}: clockwise encirclements N={N}, Z = N + P = {N + 0}")
```

You should see:

```text
K=12: clockwise encirclements N=0, Z = N + P = 0
K=30: clockwise encirclements N=2, Z = N + P = 2
```

The contour matters: joining the two ends of a frequency sweep with a straight line instead of the detour and large arc miscounts the wraps of a loop with a pole at the origin.

## Common pitfalls
<!-- bite: 9bcfccba-4d17-4c5b-b18b-98746235008e -->

1. **Counting wraps in the wrong direction.** $N$ counts clockwise; anticlockwise wraps are negative.
2. **Forgetting $P$.** With an unstable plant, "no wraps" means *unstable*.
3. **Plotting only positive frequencies and counting.** The negative half mirrors it; count the full closed curve.
4. **Trusting GM and PM alone.** Check the closest approach, $M_s$.
5. **Calling anticlockwise wraps positive.** In worked example 2 the stabilising wrap is anticlockwise, so $N = -1$; flip the sign and the verdict flips with it.
6. **Forgetting the closing arcs when counting by eye.** A type-1 curve is open until its infinite arc is drawn; without it, $-1$ can look encircled when it is not (or the other way round).

## Limits: one curve, full assumptions
<!-- bite: 7cae9c16-401b-45fe-9257-bcc14a20ef2b -->

- **The full curve, or nothing.** Encirclements are counted on the closed curve for $\omega$ from $-\infty$ to $+\infty$ including detours around poles on the contour. A positive-frequency sweep alone cannot be counted.
- **Poles on the contour need care.** The criterion as stated handles poles at the origin through the small detour; a pole exactly at a test point of the curve (for example exactly on $-1$) is marginal stability, not a count.
- **$M_s$ targets are guidance.** $M_s < 2$ guarantees the classical margins of [[control-theory/49-nyquist-1|lesson 49]], but the right target depends on how wrong the model can be, which is [[control-theory/52-nyquist-4|lesson 52]]'s subject.

## Check your understanding: worked problems
<!-- bite: dd2b8441-17bd-4073-ad4c-ff675fb44964 -->

Work each one on paper first, then check.

1. <!-- q: exact id="893baa75-a15e-42ef-87e0-912cf4efb88d" answer="1" -->
   A plant has $P = 2$ unstable poles. Its Nyquist curve encircles $-1$ once anticlockwise. How many closed-loop poles are unstable?

   <details><summary>Answer</summary>

   Anticlockwise once means $N = -1$, so $Z = N + P = -1 + 2 = \mathbf{1}$: still unstable, it needed two anticlockwise wraps.

   </details>

2. <!-- q: exact id="619fd91e-b789-417f-95ed-b9b98f0d6ec0" answer="2.5" sigfigs="2" -->
   A Nyquist curve crosses the negative real axis at $-0.4$. What is the gain margin, as a factor?

   <details><summary>Answer</summary>

   $GM = 1/0.4 = \mathbf{2.5}$.

   </details>

3. <!-- q: exact id="c3967e7c-62bc-4484-a3de-2614fe6272b0" answer="4" -->
   The closest a Nyquist curve gets to $-1$ is $0.25$. What is $M_s$, and is it inside the usual target?

   <details><summary>Answer</summary>

   $M_s = 1/0.25 = \mathbf{4}$: well above the target of $2$, so the loop is fragile however good its classical margins look.

   </details>

4. <!-- q: sketch id="eedb14a2-07c2-4f90-b51f-bc2b1e20f880" -->
   Sketch the Nyquist plot of $G(s) = 8/(s(s+2))$ (unity feedback). Mark its vertical asymptote, the point at $\omega = 2$ rad/s, and say whether the closed loop is stable.

   <details><summary>Answer</summary>

   ![Answer Nyquist sketch of 8/(s(s+2)): the curve follows the asymptote x = -2 from -j infinity, passes through -1-j at w = 2, and curls into the origin; -1 is not encircled, so the loop is stable.](images/ct-w31-29-quiz-sketch.svg)

   What to check:
   - As $\omega \to 0$ the plant behaves like $4/s$, so the real part tends to $-2$: a vertical asymptote at $x = -2$.
   - At $\omega = 2$: $G = 8/(2j(2 + 2j)) = -1 - j$, marked in the picture.
   - The phase never reaches $-180°$ at finite frequency (two poles), so there is no finite negative-real crossing; with $P = 0$ and $N = 0$, $Z = 0$: stable, as $s^2 + 2s + 8$ confirms.

   </details>

## Before moving on
<!-- bite: a33397e4-03b9-453a-9ac8-4d97b36497a0 -->

You can apply $N = Z - P$, read three margins off a Nyquist plot, and use $M_s$. **Next:** [[control-theory/51-nyquist-3|51 — Nyquist 3: Sketching Polar and Nyquist Plots]], which shows how to draw these plots by hand.

## Related
<!-- bite: f4ba4332-5d52-4889-9c1f-79e73bf068bb -->

- Previous: [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]] — deciding stability by counting how often one curve goes around −1, and the margins on that curve.
- [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]: the same loop, by Routh.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 89fe7078-3a79-44ec-9edc-2de98121903d -->

**Level:** Advanced. **Covers:** Encirclements counted on a fresh contour, an unstable plant the loop stabilises, and all three margins on one curve.

**Where it sits:** lesson 50 of 122, part 2 of 5 on nyquist.

**Source:** `[reference]`, assembled from standard control texts. The plot and its margins come from `scripts/diagrams/control_theory.py`.
