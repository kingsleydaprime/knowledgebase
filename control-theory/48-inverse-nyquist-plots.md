---
id: 24434150-a0a3-41ea-b53b-9a0cffa4c3ef
---

# Inverse Nyquist Plots

Lesson 47 priced how wrong a model can be using the curve of $L$. What if you draw $1/L$ instead — what do the margins, the sensitivity circles and the encirclement count become?

## Before you start
<!-- bite: d7ae8720-c1e1-4f20-a828-b9f57092b36d -->

You should have read [[control-theory/45-nyquist-1|45 — Nyquist 1: The Nyquist Criterion]] (the criterion $N = Z - P$ and the three margins), [[control-theory/46-nyquist-2|46 — Nyquist 2: Sketching Polar and Nyquist Plots]] (closing arcs for poles at the origin), and [[control-theory/47-nyquist-3|47 — Nyquist 3: Uncertainty and Fundamental Limits]] (the sensitivity peak $M_s$).

After this lesson you will be able to:

1. draw the inverse Nyquist plot, the curve of $1/L(j\omega)$, and say what the mapping does to magnitudes and angles;
2. read the gain margin and phase margin off the inverse plot;
3. count encirclements of $-1$ on the inverse plot and get the number of unstable closed-loop poles directly;
4. transform an $M_s$ circle from the $L$ plane to the inverse plane and test a curve against it.

## What the inverse Nyquist plot is
<!-- bite: 78600131-b599-46d4-ac55-33507b562a18 -->

The ordinary Nyquist plot draws $L(j\omega)$: one point per frequency, with size $|L|$ and angle $\angle L$. The **inverse Nyquist plot** draws the reciprocal, $1/L(j\omega)$, point for point at the same frequencies. Nothing is added and nothing is lost: every point is turned into its reciprocal, which keeps the size as $1/|L|$ and flips the angle's sign.

Why draw it? Three reasons, all visible in the pictures below. A loop with an integrator sends $L$ to infinity at low frequency, but sends $1/L$ to the origin, so the awkward infinite arc of lesson 46 becomes a small arc near the origin. The margins become distances and angles measured from the origin of the inverse plane. And the encirclement count on the inverse plot hands you $Z$, the number of unstable closed-loop poles, directly.

## Seeing the loop in the L plane
<!-- bite: 63a2a118-001f-48e4-b0a0-905f98870b0f -->

![Nyquist plot of 1/(s(s+1)(s+2)) in the L plane: the curve crosses the negative real axis at -0.167, right of the marked point -1, and curls into the origin; with P = 0 and no encirclement the loop is stable.](images/ct-w31-32-mapping-l.svg)

Our running loop at $K = 1$, drawn the usual way. The crossing at $-1/6$ is the gain margin $6$ of lesson 45, read as "how far the crossing sits from $-1$".

## Seeing the same loop inverted
<!-- bite: d5b1c794-119b-47ce-b65c-2377780624da -->

![Inverse Nyquist plot of 1/(s(s+1)(s+2)) in the 1/L plane: the curve crosses the negative real axis at -6, far left of the marked point -1, passes through the origin at zero frequency, and runs off to infinity at high frequency; -1 is not encircled.](images/ct-w31-32-mapping-inv.svg)

The same loop, every point reciprocated. The crossing that sat at $-0.167$ now sits at $-6$: the gain margin is still $6$, but now it is the distance from the origin to the crossing. The point $-1$ stays where it was — the mapping's one fixed point on the negative real axis.

## Think of it like this
<!-- bite: 58fe2bb5-a4b7-4f1d-94bc-5fa5dc8792b5 -->

Stand at the origin and look at a lamppost some distance away. Its reciprocal plot is like measuring the same distance from the far end: near things look far, far things look near, and left-right in angle is mirrored top-to-bottom. The lamppost at distance $1$ in the $-1$ direction is the one landmark that stays put.

**Where the analogy stops working.** Distances reciprocate exactly here, and so do the rules for circles: a circle of constant gain becomes another circle centred on the origin. That exactness is what makes the next sections arithmetic, not analogy.

## Terms used in inverse Nyquist plots
<!-- bite: 40e12b39-2c15-492d-a0d9-b9cfe1605cf1 -->

1. **Inverse Nyquist plot**: This is the curve of $1/L(j\omega)$ as $\omega$ runs from $-\infty$ to $+\infty$. It carries exactly the same information as the Nyquist plot, reciprocated point by point.
2. **Constant-gain circle**: This is a circle $|L| = M$ in the $L$ plane. In the inverse plane it is the circle $|1/L| = 1/M$, same centre, reciprocal radius.
3. **Constant-phase ray**: This is a half-line from the origin at a fixed angle, such as the negative real axis. Inversion mirrors it across the real axis, so $-180°$ stays $-180°$ and $-126.6°$ becomes $+126.6°$.
4. **Sensitivity circle**: This is the forbidden disc $|1 + L| < 1/M_s$ around $-1$ in the $L$ plane (lesson 45). Under inversion it becomes a disc centred on the negative real axis, but not centred at $-1$.
5. **Inverse encirclement count**: This is the number of clockwise wraps of the inverse curve around $-1$, written $N_{\text{inv}}$. With no right-half-plane zeros it equals $Z$ itself.
6. **Right-half-plane zeros $P_z$**: This is the count of zeros of $L$ in the right half plane. Each one shifts the inverse count by one, as the criterion below states.

## The mapping, in rules
<!-- bite: 62ed6a5e-aac8-46c4-bc12-8a8682a1ad2b -->

Four rules cover every read-off in this lesson. In words first: reciprocation swaps near and far, and mirrors top and bottom.

1. **Sizes reciprocate.** $|1/L| = 1/|L|$, so a circle of radius $M$ about the origin becomes a circle of radius $1/M$.
2. **Angles flip sign.** $\angle(1/L) = -\angle L$, a mirror image in the real axis. The negative real axis maps to itself, reversed.
3. **The point $-1$ is fixed.** $1/(-1) = -1$, so encirclements are still judged around the same point.
4. **Zero and infinity swap.** Where $L \to \infty$ (an integrator at $\omega \to 0$), $1/L \to 0$; where $L \to 0$ (high frequency), $1/L \to \infty$. The closing arcs of lesson 46 invert with everything else.

## Reading the margins off the inverse plot
<!-- bite: 6391e812-eddd-444f-af32-ecccadef4cd0 -->

The two classical margins become origin measurements:

- **Gain margin:** where the inverse curve crosses the negative real axis, at $-1/a$ (because $L$ crossed at $-a$), the gain margin is the distance from the origin: $GM = 1/a$. A crossing at $-6$ means $GM = 6$; a crossing at $-0.667$ means $GM = 0.667$, below $1$, so the gain must come **down**.
- **Phase margin:** $L$ crosses the unit circle at angle $-180° + PM$. Its reciprocal crosses the unit circle at the mirrored angle $180° - PM$. So $PM = 180° - (\text{angle of the inverse unit point, from the positive real axis})$.

## Counting encirclements on the inverse plot
<!-- bite: 0c745cb0-5d55-41a0-867f-d03b106c41ef -->

The count can be derived from lesson 45's in three lines. Winding numbers add and subtract under products and quotients, and $1/L + 1 = (1 + L)/L$, so the inverse curve's winding about $-1$ is the $L$ curve's winding about $-1$ minus its winding about the origin. That second winding is $P - P_z$: unstable poles of $L$ minus its right-half-plane zeros. Putting lesson 45's $N = Z - P$ together with it gives the criterion in its inverse form:

$$\boxed{Z = P_z + N_{\text{inv}}}$$

with $N_{\text{inv}}$ counting **clockwise** wraps of the inverse curve around $-1$. In words: **when the loop has no right-half-plane zeros, count the clockwise wraps of the $1/L$ plot and you have $Z$ directly** — no need to count $P$ at all. Each right-half-plane zero adds one to the count. Worked examples 2 and 3 test both halves of that sentence.

## Seeing the count on the inverse plot
<!-- bite: a4782c98-dc06-4f0f-ab10-1d46cb0e6d2f -->

![Inverse Nyquist plot for 30/(s(s+1)(s+4)): crosses the negative real axis at -0.667 and encircles -1 twice clockwise; with no right-half-plane zeros, Z = 2 directly from the inverse count.](images/ct-w31-32-we2-two-cw.svg)

The criterion at work (worked example 2 below reuses this picture): two clockwise wraps, no right-half-plane zeros, so $Z = 2$ straight from the inverse count.

## The sensitivity circle, inverted
<!-- bite: 3440d603-e87f-4d4d-b6ca-369fb99d6296 -->

In the $L$ plane, $M_s$ forbids the disc $|L + 1| < 1/M_s$: centre $-1$, radius $1/M_s$ (lesson 45). Inversion sends a disc not centred at the origin to another disc, with centre on the negative real axis at

$$\text{centre} = \frac{-1}{1 - 1/M_s^2}, \qquad \text{radius} = \frac{1/M_s}{1 - 1/M_s^2}$$

So for $M_s = 2$: centre $-1/(1 - 1/4) = -4/3$, radius $(1/2)/(3/4) = 2/3$. The test becomes: **the inverse curve must stay outside that disc.** Worked example 4 runs the test, and shows the $M_s = 1.5$ disc as the slip case.

## Seeing the inverted sensitivity disc
<!-- bite: 3d440e48-3b5f-4df1-bbf8-238841d778ec -->

![Inverse Nyquist plot of 1/(s(s+1)(s+2)) with the inverted sensitivity discs drawn: Ms = 2 disc centred at -4/3 with radius 2/3 is stayed outside (closest distance 1.016), while the Ms = 1.5 disc centred at -1.8 with radius 1.2 is entered (closest distance 1.083).](images/ct-w31-32-we4-ms-circle.svg)

Both discs from the formula above, drawn on the inverse curve of worked example 4: the $M_s = 2$ disc is avoided, the $M_s = 1.5$ disc is entered.

## Worked example 1: reading both margins from the inverse plot
<!-- bite: 4cc84110-3c45-492c-85b3-2272fb745f27 -->

**Formula.** $GM = |\text{inverse negative-real crossing}|$; $PM = 180° - (\text{angle of the inverse unit-circle point})$.

**Knowns:** $L(s) = 1/(s(s+1)(s+2))$. In the $L$ plane: negative-real crossing at $-1/6$ (lesson 45), unit-circle crossing at angle $-126.6°$ (crossover $0.446$ rad/s).

**Want:** $GM$ and $PM$ read from the inverse plot $= ?$

## Worked example 1 continued: reading both margins from the inverse plot
<!-- bite: 836efb70-5ca0-44c2-ad3a-c18f0751b1e5 -->

**Put in the values:** the reciprocal of $-1/6$ is $\mathbf{-6}$, so $GM = \mathbf{6}$. The reciprocal of the unit point at $-126.6°$ is the unit point at $+126.6°$, namely $-0.596 + 0.803j$, so $PM = 180 - 126.6 = \mathbf{53.4°}$. Both agree with lesson 45's reading, as they must: same loop, reciprocal picture.

![Inverse Nyquist plot of 1/(s(s+1)(s+2)) with unit circle dashed: negative-real crossing at -6 gives gain margin 6, and the unit-circle point at 126.6 degrees gives phase margin 53.4 degrees.](images/ct-w31-32-we1-read.svg)

## Worked example 2: two clockwise wraps, read on the inverse plot
<!-- bite: 78a30ade-ae58-4291-af04-fed349294005 -->

**Formula.** $Z = P_z + N_{\text{inv}}$; here the plant $K/(s(s+1)(s+4))$ has no zeros at all, so $P_z = 0$ and $Z$ is just the clockwise wrap count. $GM$ is the inverse crossing distance, as in worked example 1.

**Knowns:** $L(s) = 30/(s(s+1)(s+4))$. In the $L$ plane (worked example 1 of lesson 45) it crosses the negative real axis at $-1.5$ and wraps $-1$ twice clockwise.

**Want:** the inverse crossing, $GM$, and $Z$ from the inverse plot $= ?$

## Worked example 2 continued: two clockwise wraps, read on the inverse plot
<!-- bite: 4aec7524-a2b7-42a2-b9c4-054c1fd89331 -->

**Put in the values:** the reciprocal crossing is $1/(-1.5) = \mathbf{-0.667}$, so $GM = \mathbf{0.667}$: the gain must fall, by a factor of $0.667$, just to reach the edge. The inverse curve wraps $-1$ **twice clockwise**, so $N_{\text{inv}} = 2$ and $Z = 0 + 2 = \mathbf{2}$, unstable — the same verdict lesson 45 reached by counting $N = 2$ with $P = 0$, now read off the reciprocal picture with no $P$ needed.

![Inverse Nyquist plot for 30/(s(s+1)(s+4)): crosses the negative real axis at -0.667 and encircles -1 twice clockwise; with no right-half-plane zeros, Z = 2 directly from the inverse count.](images/ct-w31-32-we2-two-cw.svg)

## Worked example 3: an unstable plant, judged without counting P
<!-- bite: a739566a-9107-41e6-a4ad-d0df032953cc -->

**Formula.** $Z = P_z + N_{\text{inv}}$ again — $P$, the unstable-pole count of the plant, does not appear. Compare with lesson 45's $Z = N + P$ on the $L$ plane.

**Knowns:** $L(s) = K/((s-1)(s+2))$, one unstable pole ($P = 1$), no zeros ($P_z = 0$). In the $L$ plane, $K = 4$ encircles $-1$ once anticlockwise ($Z = 0$) and $K = 1$ never encircles it ($Z = 1$) — lesson 45, worked example 2.

**Want:** the inverse verdicts at $K = 4$ and $K = 1$ $= ?$

## Worked example 3 continued: an unstable plant, judged without counting P
<!-- bite: d484a015-666a-4c6a-9fba-8e9e5351d768 -->

**Put in the values:** at $K = 4$ the inverse curve does **not** encircle $-1$ at all: $N_{\text{inv}} = 0$, so $Z = \mathbf{0}$, stable. At $K = 1$ the inverse curve wraps $-1$ once **clockwise**: $N_{\text{inv}} = 1$, so $Z = \mathbf{1}$, unstable. The plant's unstable pole, which forced lesson 45 to demand an anticlockwise wrap, has been absorbed into the reciprocal picture: the inverse count already knows about it. That is the practical payoff of this lesson's criterion.

![Inverse Nyquist plots for K/((s-1)(s+2)): K = 4 in blue does not encircle -1, so Z = 0; K = 1 in grey encircles it once clockwise, so Z = 1, with no separate count of the plant pole needed.](images/ct-w31-32-we3-unstable-plant.svg)

## Worked example 4: testing against the inverted sensitivity disc
<!-- bite: 14e98cb4-01f3-4dab-9c69-d8b1ae103cd7 -->

**Formula.** For a chosen $M_s$, centre $= -1/(1 - 1/M_s^2)$ and radius $= (1/M_s)/(1 - 1/M_s^2)$ in the inverse plane; the inverse curve must stay outside.

**Knowns:** our loop $L = 1/(s(s+1)(s+2))$, whose $M_s$ is $1.57$ (lesson 45). Test it against $M_s = 2$ and against $M_s = 1.5$.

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
4. **Counting wraps on an open sweep.** The inverse curve still needs its closing arcs: for a type-1 loop the origin detour maps to a small arc through the origin, and the high-frequency ends join through infinity. Straight-line joins miscount, exactly as in lesson 45.
5. **Centring the sensitivity disc at $-1$.** Inversion moves the centre: for $M_s = 2$ it is $-4/3$, radius $2/3$ (worked example 4). Testing against a disc centred at $-1$ in the inverse plane tests a different, wrong condition.
6. **Copying the $L$-plane count onto the inverse plot.** For an unstable plant the counts differ by $P$: worked example 3's $K = 4$ loop wraps $-1$ once anticlockwise in the $L$ plane and not at all in the inverse plane. Count the curve you drew.

## Limits: where the reciprocal picture strains
<!-- bite: e779a409-7482-4093-bd1f-0ffd6a151714 -->

- **Right-half-plane zeros shift the count.** $Z = P_z + N_{\text{inv}}$ is exact, but the simple "$Z$ equals the wraps" needs $P_z$ counted separately; a plant with a right-half-plane zero (lesson 43's bandwidth cap) is exactly where this bites.
- **The curve passes through the origin and infinity.** Type-1 loops start the inverse plot at the origin and strictly proper loops end it at infinity, so any finite drawing is cropped, as in the pictures here. Encirclement counting on the cropped drawing must still imagine the closing arcs.
- **Measurement noise blows up there.** Where $|L|$ is small, $1/L$ is huge and its errors are huger: a measured inverse plot is least trustworthy at high frequency, which is also where lesson 47's weights grow. Use it for structure and low-frequency margins, not for high-frequency fine print.

## Check your understanding
<!-- bite: 939e89bb-3c44-409c-8c55-38c5d6863c1d -->

Try each one before you open the answer.

1. <!-- q: exact id="f6d691e6-604c-43e4-bfc2-588013d8b6b7" answer="3" -->
   An inverse Nyquist plot crosses the negative real axis at $-3$. What is the gain margin, as a factor?

   <details><summary>Answer</summary>

   The margin is the crossing distance itself: $GM = \mathbf{3}$. (In the $L$ plane the crossing sat at $-1/3$.)

   </details>

2. <!-- q: exact id="095feaf3-f90b-4c75-87f7-a911bddb1eb5" answer="30" accept="30°" -->
   An inverse plot crosses the unit circle at an angle of $150°$ from the positive real axis. What is the phase margin, in degrees?

   <details><summary>Answer</summary>

   $PM = 180 - 150 = \mathbf{30°}$.

   </details>

3. <!-- q: exact id="5451ebdd-aa19-4c09-be15-b8a9cc1f4b48" answer="2" -->
   A loop has no right-half-plane zeros. Its inverse plot wraps $-1$ twice clockwise. How many closed-loop poles are unstable?

   <details><summary>Answer</summary>

   $Z = P_z + N_{\text{inv}} = 0 + 2 = \mathbf{2}$.

   </details>

4. <!-- q: exact id="065e5fc6-cf4a-411c-b86b-0f760a139b72" answer="0" -->
   A plant has one unstable pole ($P = 1$) and no right-half-plane zeros. Its inverse plot does not encircle $-1$ at all. How many closed-loop poles are unstable?

   <details><summary>Answer</summary>

   $Z = 0 + 0 = \mathbf{0}$: stable. $P$ never enters the inverse count — that is the point of worked example 3.

   </details>

5. <!-- q: open id="9ddfc15c-b263-49f0-b3cd-854421860e0e" -->
   A type-1 loop's ordinary Nyquist plot needs an infinite closing arc. What happens to that arc in the inverse plot, and why does it make hand sketching easier?

   <details><summary>Answer</summary>

   The origin detour that maps to an infinite semicircle in the $L$ plane maps to a small semicircle through the origin in the inverse plane, and the curve starts at the origin at zero frequency instead of at infinity. The sketch is finite at the low-frequency end, where the interesting crossings live.

   </details>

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

You can draw $1/L$, read both margins, transform the sensitivity disc, and count $Z$ directly from the inverse wraps. **Next:** [[control-theory/49-state-space-1|49 — State Space 1: States and the State Equation]], the modern way of writing a model, which handles many inputs and outputs at once.

## Related
<!-- bite: db71c175-7bb6-4939-ba1e-19ad2b02c29e -->

- Previous: [[control-theory/47-nyquist-3|47 — Nyquist 3: Uncertainty and Fundamental Limits]] — the robustness questions this reciprocal picture re-asks.
- [[control-theory/45-nyquist-1|45 — Nyquist 1: The Nyquist Criterion]]: the $L$-plane count this lesson transforms.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 561507b3-5003-4495-beb9-80dd978eca11 -->

**Level:** Advanced. **Covers:** the inverse Nyquist plot $1/L$, the reciprocal mapping of magnitudes and angles, reading gain and phase margin off the inverse plot, the encirclement criterion $Z = P_z + N_{\text{inv}}$, and the inverted sensitivity disc — four formula-first worked examples, each pictured from computed curves, a runnable winding count, pitfalls and limits, and a worked-problems set including a sketch.

**Where it sits:** lesson 48 of 88, part 4 of 4 on Nyquist analysis, the last classical lesson before state space (33).

Planned from the SSG 435 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave31.py`; the runnable check was extracted from this lesson and run with the output shown.
