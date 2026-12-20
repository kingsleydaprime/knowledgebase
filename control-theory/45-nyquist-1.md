---
id: a3945129-5c7d-4bd6-98b9-9b6325f9a6bf
---

# Nyquist 1: The Nyquist Criterion

Lesson 43's margins assumed a stable plant and one phase crossing. What decides stability when the plant itself is unstable — and how do you count it on a fresh contour?

## Before you start
<!-- bite: 4049ab25-9cfd-4505-9c2a-53d191b1c030 -->

You should have read [[control-theory/43-frequency-response-2|43 — Frequency Response 2: Loop Shaping, Bandwidth and Margins]], and be able to read gain and phase margin off a Bode plot.

After this lesson you will be able to:

1. draw what a Nyquist plot is and say why the point −1 matters;
2. apply $N = Z - P$ to decide closed-loop stability, including for an unstable plant;
3. read gain margin, phase margin and vector margin off a Nyquist plot;
4. explain why good gain and phase margins can still hide a fragile loop, and use $M_s$ instead.

## What the Nyquist plot is
<!-- bite: 871935b4-6701-4aa5-a721-e69beca638c2 -->

A Bode plot shows the loop gain $L(j\omega)$ as two graphs: size and angle. A **Nyquist plot** shows the same numbers as one curve: for each frequency, plot the complex number $L(j\omega)$ as a point, and join the points as $\omega$ runs from $-\infty$ to $+\infty$. (The negative frequencies just mirror the positive ones in the real axis.)

Why bother, when Bode margins are so handy? Because Bode margins quietly assume two things: **the plant is stable on its own, and the phase crosses −180° only once.** For an unstable plant, a plant with several crossings, or a big delay, Bode margins can give a confidently wrong answer. Nyquist handles all of it, because it is a proper theorem, not a rule of thumb.

## Terms used in the Nyquist criterion
<!-- bite: 3b88d902-8d71-4fff-ae58-702a763e9a05 -->

1. **Nyquist plot**: This is the curve of $L(j\omega)$ as $\omega$ runs from $-\infty$ to $+\infty$, mirror image and closing arcs included. Each point is one frequency's gain and phase.
2. **Encirclement**: This is one full trip of the curve around the point $-1$. Clockwise trips count positive in $N$; anticlockwise trips count negative.
3. **Open-loop unstable poles $P$**: This is the number of poles of $L$ itself in the right half plane, before closing the loop.
4. **Closed-loop unstable poles $Z$**: This is the number of poles of the closed loop in the right half plane. $Z = 0$ means stable, and this is the number the criterion finds.
5. **Gain margin**: This is the factor by which the gain can grow before the curve reaches $-1$, read from where it crosses the negative real axis.
6. **Vector margin**: This is the shortest distance from the curve to $-1$, in any direction. Its reciprocal is the sensitivity peak $M_s$.

## Think of it like this
<!-- bite: 188ee401-64e0-4eca-bcba-2764c4c4a755 -->

Imagine walking a dog on a long lead around a tree. Afterwards, you can tell how many times the lead wrapped around the tree just by counting how many times you circled it, without tracing every step. Nyquist does the same: the point −1 is the tree, the curve is your walk, and the number of wraps tells you how many unstable poles the closed loop has.

**Where the analogy stops working.** With the dog, zero wraps is always good. In Nyquist, if the plant is unstable on its own, you *need* some wraps, in the right direction, for the loop to be stable.

## Why the point −1
<!-- bite: 9c0d3b62-4731-4606-81f5-3805d58953ad -->

Closed-loop poles are the roots of $1 + L(s) = 0$, which means $L(s) = -1$. The point −1 is a loop gain of size 1 and angle 180°: a signal goes around the loop, comes back the same size and exactly upside down, and the minus sign at the comparator turns it right way up again, so it feeds itself. **That's the definition of a steady oscillation.**

So everything about stability and robustness comes down to where the curve is relative to that one point, and how close it gets.

## The criterion
<!-- bite: 15df40cc-f06b-419b-9edb-d5c599a05e53 -->

Count three things:

1. **$P$**: the number of the plant's own (open-loop) poles in the right half plane: how many unstable modes it already has.
2. **$N$**: the number of times the Nyquist curve goes **clockwise** around −1 (anticlockwise counts as negative).
3. **$Z$**: the number of closed-loop poles in the right half plane. This is what you want to know.

They are linked by

$$\boxed{N = Z - P}$$

You need $Z = 0$, so in words: **the closed loop is stable exactly when the curve goes around −1 anticlockwise $P$ times.**

## Seeing encirclements
<!-- bite: 2149e702-a0ea-407f-b936-29d7b597828d -->

![Our loop K/(s(s + 1)(s + 2)), with P = 0, for positive frequency, solid, and negative frequency, dashed. Left, K = 1: it crosses the negative real axis at -0.167, right of -1, and -1 is outside the loop the curve makes: N = 0, Z = 0, stable. Right, K = 10: it crosses at -1.67, left of -1, and -1 is inside: N = 2, Z = 2, unstable.](images/sweep-nyquist-two-gains.svg)

Our loop has no unstable poles of its own, so $P = 0$ and stability needs $N = 0$. The solid curve is positive frequency, the dashed one its mirror image for negative frequency. Left, $K = 1$: the two halves meet at $-0.167$, and −1 is outside the loop they make: $N = 0$, stable. Right, $K = 10$: everything is ten times bigger, they meet at $-1.67$, and now −1 is inside: the curve goes round it twice clockwise, $N = 2$, so $Z = 2$ closed-loop poles on the right. Routh agrees: $K = 10$ is past $K_u = 6$.

## The two cases in practice
<!-- bite: 89540c83-fe8e-4ed5-8be9-ef39b0b17cf9 -->

**A stable plant ($P = 0$).** Stable exactly when the curve **doesn't go around −1 at all**. This is the case you meet most often, and it's a glance at the picture.

**An unstable plant ($P > 0$).** You *need* anticlockwise wraps. And that means an unstable plant needs **enough** gain: too little and the curve doesn't reach far enough to go around −1. This is the formal version of "you must be quick enough to catch a falling pole", and it's why lesson 43 gave unstable plants a *lower* limit on bandwidth.

## Our loop on a Nyquist plot
<!-- bite: 8d2ec373-da58-4d1f-bba7-690736a09910 -->

Take $L = K/(s(s+1)(s+2))$ once more, at $K = 1$. The plant has no right-half-plane poles (the one at 0 is handled by a small detour around it), so $P = 0$, and we need no wraps.

![The Nyquist plot of 1 over s times s plus 1 times s plus 2 for positive frequencies, with the unit circle and the point minus 1 marked. The curve comes up from far below, crosses the unit circle at an angle of 53 degrees from the negative real axis, and crosses the negative real axis at minus 0.167, a sixth of the way to minus 1. The closest approach to minus 1 is 0.64, marked with a circle.](images/ct-nyquist.svg)

The curve crosses the negative real axis at $-1/6$. Multiply $K$ by 6 and that crossing lands on −1; multiply by more and the curve wraps around it, $N = 2$, so $Z = 2$: two unstable closed-loop poles. Exactly lesson 23's result, from a third direction.

## Reading margins off the plot
<!-- bite: d9ead66d-998d-4622-ba11-e7196ac0e6f9 -->

The distance from the curve to −1 is how close you are to instability. The margins measure it in different ways:

1. **Gain margin**: where the curve crosses the negative real axis, at $-a$, GM $= 1/a$. Here $1/0.167 = 6$.
2. **Phase margin**: where the curve crosses the unit circle, the angle from there to the negative real axis. Here 53.4°.
3. **Vector margin**: the **shortest** distance from the curve to −1, in any direction. Here 0.64.

The vector margin is the honest one, and the next section shows why.

## Margins can lie
<!-- bite: 5b499aeb-f739-468e-9b65-5ad15de22ead -->

A design can have GM = 10 dB and PM = 60°, textbook-good numbers, and still be one small change away from instability. How? The curve swings in *close* to −1 without crossing the unit circle or the negative real axis anywhere near it. Each classical margin measures along its own line, so both miss the near miss completely.

Remember this one: **gain and phase margin measure two particular directions; real model errors come from every direction.**

The fix is the **sensitivity peak**, the largest value of $|S|$ over all frequencies:

$$M_s = \max_\omega \left|\frac{1}{1 + L(j\omega)}\right| = \frac{1}{\text{shortest distance from the curve to } -1}$$

So $M_s$ is one over the vector margin, and one number captures the closest approach from any direction. Our loop has $M_s = 1/0.64 = 1.57$.

## Seeing margins lie
<!-- bite: 3b5510ab-e3a7-4e19-9f00-a55d7bb6176a -->

![The loop 0.3(s + 1)/(s(s² + 0.5s + 1)) has a gain margin of 10.5 dB and a phase margin of 98 degrees, yet its curve swings in to 0.48 from -1, closer than our loop gets, 0.64, with only 53 degrees of phase margin. M_s = 1/0.48 = 2.1.](images/sweep-margins-lie.svg)

A real loop that does it: $0.3(s + 1)/\big(s(s^2 + 0.5s + 1)\big)$, with a lightly damped resonance. Its gain margin is 10.5 dB and its phase margin 98°, both well past the targets. But the resonance swings the curve in towards −1 between the two places the margins look, and the closest approach is 0.48 (red). Our running loop has only 53° of phase margin, yet stays 0.64 away. By $M_s$, the "better" loop is the worse one: 2.1 against 1.57.

## What a good $M_s$ guarantees
<!-- bite: 9eb4205d-72a4-45f3-9a8b-222633872bc9 -->

**Target $M_s < 2$** (6 dB). A good $M_s$ guarantees good classical margins:

$$GM \geq \frac{M_s}{M_s - 1}, \qquad PM \geq 2\sin^{-1}\frac{1}{2M_s}$$

With $M_s = 2$ that's GM of at least 2 (6 dB) and PM of at least 29°. But it doesn't work the other way: **a good $M_s$ guarantees good classical margins; good classical margins don't guarantee a good $M_s$.** If you check only one robustness number, check this one.

## Seeing the sensitivity circle
<!-- bite: 77e7fdf2-20d0-4773-83d3-444068dd3787 -->

![For M_s = 2 the curve must stay outside the red circle of radius 0.5 around -1. So it cannot cross the negative real axis left of -0.5, a gain margin of at least 2, and it cannot cross the unit circle within 29 degrees of the negative real axis, a phase margin of at least 29 degrees.](images/sweep-ms-circle.svg)

Why the guarantee only goes one way. $M_s = 2$ says the curve stays outside the red circle of radius 0.5 around −1. Then it can't cross the negative real axis left of −0.5, so the gain margin is at least 2. And it can't cross the dashed unit circle inside the red circle, which reaches 29° either side of the negative real axis, so the phase margin is at least 29°. The other way fails because the margins only guard those two crossing points, and the curve can sneak into the red circle anywhere else.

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
- **$M_s$ targets are guidance.** $M_s < 2$ guarantees the classical margins of lesson 45, but the right target depends on how wrong the model can be, which is lesson 47's subject.

## Check your understanding
<!-- bite: 664e76c9-4db7-47da-a7c4-99b2d12c4c2a -->

Try each one before you open the answer.

1. <!-- q: exact id="3e7d1a26" answer="0" -->
   A stable plant's Nyquist curve does not go around −1 at all. How many closed-loop poles are in the right half plane?

   <details><summary>Answer</summary>

   $P = 0$ and $N = 0$, so $Z = N + P = 0$. Stable.

   </details>

2. <!-- q: exact id="b0c4f8e9" answer="2" -->
   A plant has one right-half-plane pole ($P = 1$). Its Nyquist curve goes around −1 once **clockwise**. How many unstable closed-loop poles are there?

   <details><summary>Answer</summary>

   $N = 1$, so $Z = N + P = 2$. Unstable: it needed one anticlockwise wrap instead.

   </details>

3. <!-- q: exact id="1f9a6d53" answer="4" -->
   A Nyquist curve crosses the negative real axis at $-0.25$. What is the gain margin, as a factor?

   <details><summary>Answer</summary>

   GM $= 1/0.25 = 4$, about 12 dB.

   </details>

4. <!-- q: exact id="c72e0b14" answer="2.5" -->
   The closest a Nyquist curve gets to −1 is 0.4. What is $M_s$?

   <details><summary>Answer</summary>

   $M_s = 1/0.4 = 2.5$: above the target of 2, so the loop is fragile even if its GM and PM look fine.

   </details>

5. <!-- q: open id="64a8f0d2" -->
   Why does an unstable plant need a *minimum* amount of loop gain to be stabilised?

   <details><summary>Answer</summary>

   With $P > 0$ the curve must go around −1 anticlockwise $P$ times. If the gain is too small, the curve stays too close to the origin to reach around −1, so the wraps can't happen and the closed loop stays unstable.

   </details>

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
<!-- bite: c5589e02-ef0c-409d-b20d-c79148990fa9 -->

You can apply $N = Z - P$, read three margins off a Nyquist plot, and use $M_s$. **Next:** [[control-theory/46-nyquist-2|46 — Nyquist 2: Sketching Polar and Nyquist Plots]], which shows how to draw these plots by hand.

## Related
<!-- bite: 091de540-930e-4fc4-929a-20b0b468f9ca -->

- Previous: [[control-theory/44-frequency-response-3|44 — Frequency Response 3: Reading Bode Plots and Design by Gain Adjustment]] — the margins this lesson re-derives without their assumptions.
- [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]: the same loop, by Routh.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 1b45117e-3bee-4632-a075-c8d2ca8473ea -->

**Level:** Advanced. **Covers:** the Nyquist plot, why −1 matters, the criterion $N = Z - P$, reading three margins, and the sensitivity peak $M_s$.

**Where it sits:** lesson 45 of 88, part 1 of 3 on nyquist.

**Source:** `[reference]`, assembled from standard control texts. The plot and its margins come from `scripts/diagrams/control_theory.py`.
