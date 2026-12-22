---
id: 909e05ae-c113-45a1-af13-d5e2e8dce176
---

# Inverse Nyquist Plots 1: Reading the Inverse Plot

[[control-theory/52-nyquist-4|Lesson 52]] priced how wrong a model can be using the curve of $L$. What if you draw $1/L$ instead — what do the margins, the sensitivity circles and the encirclement count become?

## Before you start
<!-- bite: 2cf24ebb-e89f-4ad0-82bd-4b8ed55d2990 -->

You should have read [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]] (the criterion $N = Z - P$ and the three margins), [[control-theory/51-nyquist-3|51 — Nyquist 3: Sketching Polar and Nyquist Plots]] (closing arcs for poles at the origin), and [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]] (the sensitivity peak $M_s$).

After this lesson you will be able to:

1. draw the inverse Nyquist plot, the curve of $1/L(j\omega)$, and say what the mapping does to magnitudes and angles;
2. read the gain margin and phase margin off the inverse plot;
3. count encirclements of $-1$ on the inverse plot and get the number of unstable closed-loop poles directly;
4. transform an $M_s$ circle from the $L$ plane to the inverse plane and test a curve against it.

## What the inverse Nyquist plot is
<!-- bite: 78600131-b599-46d4-ac55-33507b562a18 -->

The ordinary Nyquist plot draws $L(j\omega)$: one point per frequency, with size $|L|$ and angle $\angle L$. The **inverse Nyquist plot** draws the reciprocal, $1/L(j\omega)$, point for point at the same frequencies. Nothing is added and nothing is lost: every point is turned into its reciprocal, which keeps the size as $1/|L|$ and flips the angle's sign.

Why draw it? Three reasons, all visible in the pictures below. A loop with an integrator sends $L$ to infinity at low frequency, but sends $1/L$ to the origin, so the awkward infinite arc of [[control-theory/51-nyquist-3|lesson 51]] becomes a small arc near the origin. The margins become distances and angles measured from the origin of the inverse plane. And the encirclement count on the inverse plot hands you $Z$, the number of unstable closed-loop poles, directly.

## Seeing the loop in the L plane
<!-- bite: 63a2a118-001f-48e4-b0a0-905f98870b0f -->

![Nyquist plot of 1/(s(s+1)(s+2)) in the L plane: the curve crosses the negative real axis at -0.167, right of the marked point -1, and curls into the origin; with P = 0 and no encirclement the loop is stable.](images/ct-w31-32-mapping-l.svg)

Our running loop at $K = 1$, drawn the usual way. The crossing at $-1/6$ is the gain margin $6$ of [[control-theory/49-nyquist-1|lesson 49]], read as "how far the crossing sits from $-1$".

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
4. **Sensitivity circle**: This is the forbidden disc $|1 + L| < 1/M_s$ around $-1$ in the $L$ plane ([[control-theory/49-nyquist-1|lesson 49]]). Under inversion it becomes a disc centred on the negative real axis, but not centred at $-1$.
5. **Inverse encirclement count**: This is the number of clockwise wraps of the inverse curve around $-1$, written $N_{\text{inv}}$. With no right-half-plane zeros it equals $Z$ itself.
6. **Right-half-plane zeros $P_z$**: This is the count of zeros of $L$ in the right half plane. Each one shifts the inverse count by one, as the criterion below states.

## The mapping, in rules
<!-- bite: 62ed6a5e-aac8-46c4-bc12-8a8682a1ad2b -->

Four rules cover every read-off in this lesson. In words first: reciprocation swaps near and far, and mirrors top and bottom.

1. **Sizes reciprocate.** $|1/L| = 1/|L|$, so a circle of radius $M$ about the origin becomes a circle of radius $1/M$.
2. **Angles flip sign.** $\angle(1/L) = -\angle L$, a mirror image in the real axis. The negative real axis maps to itself, reversed.
3. **The point $-1$ is fixed.** $1/(-1) = -1$, so encirclements are still judged around the same point.
4. **Zero and infinity swap.** Where $L \to \infty$ (an integrator at $\omega \to 0$), $1/L \to 0$; where $L \to 0$ (high frequency), $1/L \to \infty$. The closing arcs of [[control-theory/51-nyquist-3|lesson 51]] invert with everything else.

## Reading the margins off the inverse plot
<!-- bite: 6391e812-eddd-444f-af32-ecccadef4cd0 -->

The two classical margins become origin measurements:

- **Gain margin:** where the inverse curve crosses the negative real axis, at $-1/a$ (because $L$ crossed at $-a$), the gain margin is the distance from the origin: $GM = 1/a$. A crossing at $-6$ means $GM = 6$; a crossing at $-0.667$ means $GM = 0.667$, below $1$, so the gain must come **down**.
- **Phase margin:** $L$ crosses the unit circle at angle $-180° + PM$. Its reciprocal crosses the unit circle at the mirrored angle $180° - PM$. So $PM = 180° - (\text{angle of the inverse unit point, from the positive real axis})$.

## Counting encirclements on the inverse plot
<!-- bite: 0c745cb0-5d55-41a0-867f-d03b106c41ef -->

The count can be derived from [[control-theory/49-nyquist-1|lesson 49]]'s in three lines. Winding numbers add and subtract under products and quotients, and $1/L + 1 = (1 + L)/L$, so the inverse curve's winding about $-1$ is the $L$ curve's winding about $-1$ minus its winding about the origin. That second winding is $P - P_z$: unstable poles of $L$ minus its right-half-plane zeros. Putting [[control-theory/49-nyquist-1|lesson 49]]'s $N = Z - P$ together with it gives the criterion in its inverse form:

$$\boxed{Z = P_z + N_{\text{inv}}}$$

with $N_{\text{inv}}$ counting **clockwise** wraps of the inverse curve around $-1$. In words: **when the loop has no right-half-plane zeros, count the clockwise wraps of the $1/L$ plot and you have $Z$ directly** — no need to count $P$ at all. Each right-half-plane zero adds one to the count. Worked examples 2 and 3 test both halves of that sentence.

## Seeing the count on the inverse plot
<!-- bite: a4782c98-dc06-4f0f-ab10-1d46cb0e6d2f -->

![Inverse Nyquist plot for 30/(s(s+1)(s+4)): crosses the negative real axis at -0.667 and encircles -1 twice clockwise; with no right-half-plane zeros, Z = 2 directly from the inverse count.](images/ct-w31-32-we2-two-cw.svg)

The criterion at work (worked example 2 below reuses this picture): two clockwise wraps, no right-half-plane zeros, so $Z = 2$ straight from the inverse count.

## The sensitivity circle, inverted
<!-- bite: 3440d603-e87f-4d4d-b6ca-369fb99d6296 -->

In the $L$ plane, $M_s$ forbids the disc $|L + 1| < 1/M_s$: centre $-1$, radius $1/M_s$ ([[control-theory/49-nyquist-1|lesson 49]]). Inversion sends a disc not centred at the origin to another disc, with centre on the negative real axis at

$$\text{centre} = \frac{-1}{1 - 1/M_s^2}, \qquad \text{radius} = \frac{1/M_s}{1 - 1/M_s^2}$$

So for $M_s = 2$: centre $-1/(1 - 1/4) = -4/3$, radius $(1/2)/(3/4) = 2/3$. The test becomes: **the inverse curve must stay outside that disc.** Worked example 4 runs the test, and shows the $M_s = 1.5$ disc as the slip case.

## Seeing the inverted sensitivity disc
<!-- bite: 3d440e48-3b5f-4df1-bbf8-238841d778ec -->

![Inverse Nyquist plot of 1/(s(s+1)(s+2)) with the inverted sensitivity discs drawn: Ms = 2 disc centred at -4/3 with radius 2/3 is stayed outside (closest distance 1.016), while the Ms = 1.5 disc centred at -1.8 with radius 1.2 is entered (closest distance 1.083).](images/ct-w31-32-we4-ms-circle.svg)

Both discs from the formula above, drawn on the inverse curve of worked example 4: the $M_s = 2$ disc is avoided, the $M_s = 1.5$ disc is entered.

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

## Before moving on
<!-- bite: 59ab8874-c887-4875-8e9c-b05ce5382335 -->

You can draw $1/L$, read both margins, transform the sensitivity disc, and count $Z$ from the inverse wraps. **Next:** [[control-theory/55-inverse-nyquist-plots-2|55 — Inverse Nyquist Plots 2: The Inverse Plot, Worked]], which works four fresh inverse plots.

## Related
<!-- bite: 399eca40-8710-4368-9ac1-72db3f887681 -->

- Previous: [[control-theory/53-nyquist-5|53 — Nyquist 5: Uncertainty and Limits, Worked]] — the robustness questions this reciprocal picture re-asks.
- [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]]: the $L$-plane count this lesson transforms.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 1caca9e7-9692-4579-b88c-850a92186a75 -->

**Level:** Advanced. **Covers:** Plotting 1/G, and reading margins, encirclements and the sensitivity disc from the inverse plot.

**Where it sits:** lesson 54 of 122, part 1 of 2 on inverse nyquist plots, the last classical lesson before state space (33).

Planned from the SSG 435 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave31.py`; the runnable check was extracted from this lesson and run with the output shown.
