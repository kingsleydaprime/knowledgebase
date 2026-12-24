---
id: 60a864b5-4539-4f46-b20c-1ffe964d8758
---

# Nyquist 3: Sketching Polar and Nyquist Plots

**A polar plot can be sketched by hand from a handful of exact points.**

## Before you start
<!-- bite: 1664b466-a99e-461a-8ae5-ac28150c4e9f -->

You should have read [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]], and be able to find the magnitude and angle of a complex number.

After this lesson you will be able to:

1. draw the polar plots of the basic factors: integrator, differentiator, first- and second-order terms;
2. sketch a polar plot from its start, end and axis crossings;
3. complete a Nyquist plot, including the large arc that comes from a pole at the origin;
4. apply the Nyquist criterion to a sketched plot.

## What sketching a polar plot is
<!-- bite: 95a7fc89-4cd4-4698-bad9-ca0a6268b298 -->

With a pencil and five exact points, can you sketch the curve yourself and trust the count? [[control-theory/49-nyquist-1|Lesson 49]] used computer-drawn plots. In an exam, and often in design, you sketch them. Here's a short procedure: work out the few points that matter, and the rest follows from the shape.

Two words first. A **polar plot** is the curve of $G(j\omega)H(j\omega)$ for $\omega$ from 0 to $\infty$. The **Nyquist plot** is the full curve for $\omega$ from $-\infty$ to $\infty$: the polar plot plus its mirror image in the real axis, plus any closing arcs.

## Terms used in sketching polar plots
<!-- bite: a18b1ae9-881f-43de-b3e7-968272665a53 -->

1. **Polar plot**: This is the curve of $G(j\omega)$ for $\omega$ from $0$ to $\infty$ only. It is half of the Nyquist plot.
2. **Nyquist plot**: This is the full closed curve for $\omega$ from $-\infty$ to $+\infty$: the polar plot, its mirror image, and any closing arcs.
3. **Start point**: This is where the curve begins as $\omega \to 0$. Its direction reveals the system type.
4. **End angle**: This is the direction the curve approaches the origin as $\omega \to \infty$, equal to $-90°$ times (poles minus zeros).
5. **Axis crossing**: This is where the curve meets the real or imaginary axis, at a frequency you can solve for exactly. It pins the sketch down.
6. **Vertical asymptote**: This is the straight line a type-1 curve follows near $\omega = 0$, at the real-part limit you compute from the low-frequency expansion.

## Think of it like this
<!-- bite: 68b7e601-6630-4396-b895-096b0b761f91 -->

You don't need to plot every house to sketch a road on a map. Mark where it starts, where it ends, and where it crosses the main streets, and you can draw it freehand well enough to see whether it goes round the town hall (the point −1).

**Where the analogy stops working.** A road between marked points could wander anywhere. A polar plot can't: its angle changes steadily with frequency, so between the marked points it's smooth and predictable.

## The basic shapes
<!-- bite: 38b12b93-ed9c-4d18-a10d-cf23d2ba64d9 -->

1. **Integrator** $1/(j\omega)$: magnitude $1/\omega$, angle $-90°$. The whole plot lies on the **negative imaginary axis**, from $-j\infty$ in to the origin.
2. **Differentiator** $j\omega$: on the **positive imaginary axis**, from the origin outwards.
3. **First order** $1/(1 + j\omega T)$: a **semicircle** in the lower half, centre 0.5, radius 0.5, from 1 (at $\omega = 0$) to 0 (at $\omega = \infty$), passing $0.5 - 0.5j$ at $\omega = 1/T$.
4. **Second order** $\omega_n^2/(s^2 + 2\zeta\omega_ns + \omega_n^2)$: starts at 1, crosses the imaginary axis at $\omega = \omega_n$ (where it equals $1/(2j\zeta)$), and ends at 0 approaching from angle $-180°$. The point farthest from the origin is the resonance, $\omega_r$.

## The sketching procedure
<!-- bite: 39600961-9c19-43df-80c5-cb8070568d7b -->

1. Replace $s$ by $j\omega$, and write the magnitude and angle as functions of $\omega$.
2. **Start**: magnitude and angle at $\omega \to 0$.
3. **End**: magnitude and angle at $\omega \to \infty$.
4. **Real-axis crossings**: where the imaginary part is zero (the angle is $0°$ or $-180°$); find $\omega$ and the value there.
5. **Imaginary-axis crossings**: where the real part is zero (angle $-90°$ or $-270°$).
6. Join them smoothly, with the angle falling steadily as $\omega$ rises.

The start tells you the type: type 0 starts at a finite point on the positive real axis; type 1 starts at infinity along $-90°$; type 2 along $-180°$. The end angle is $-90°$ times the number of poles minus zeros.

## Worked: a type-0 third-order loop
<!-- bite: 327861f8-54a0-4015-b067-2b2ac9398364 -->

$G(s) = \dfrac{10}{(s + 1)^3}$. Predict first: does it cross the negative real axis, and where?

1. **Start**: $G(0) = 10$, angle $0°$.
2. **End**: magnitude 0, angle $-270°$ (three poles).
3. **Imaginary axis**: angle $-3\tan^{-1}\omega = -90°$ at $\omega = \tan 30° = 0.577$; there $|G| = 10/(1 + 1/3)^{3/2} = 6.50$. So it crosses at $-6.50j$.
4. **Real axis**: angle $-180°$ at $\omega = \tan 60° = \sqrt3$; there $(1 + j\sqrt3)^3 = -8$, so $G = -1.25$.

## The type-0 loop's plot and verdict
<!-- bite: 2a88e85b-2c4a-424e-9055-716d8fdae889 -->

Here is the curve through those four points.

![The polar plot of 10 over (s+1) cubed: it starts at 10 on the positive real axis, swings down through minus 6.50j at 0.577 radians per second, crosses the negative real axis at minus 1.25 at 1.73 radians per second, and spirals into the origin from angle minus 270 degrees. The point minus 1 lies inside the curve.](images/ct-nyq-sketch-type0.svg)

The curve crosses the negative real axis at $-1.25$, **beyond** $-1$. With its mirror image, the Nyquist plot goes around $-1$ twice clockwise ($N = 2$), the plant has $P = 0$, so $Z = 2$: **unstable**. The gain margin is $1/1.25 = 0.8$: the gain must drop to $10 \times 0.8 = 8$ for marginal stability.

(You may read that type-0 polar plots don't cross the axes. That's true of simple first- and second-order examples, but, as this one shows, not of type-0 plots in general.)

## Poles at the origin: closing the contour
<!-- bite: e5e02e0a-7ec5-4e79-9eb6-dcbc182b098a -->

A type-1 loop like our $L = \dfrac{1}{s(s+1)(s+2)}$ goes to infinity as $\omega \to 0$, because of the integrator. The Nyquist contour must avoid the pole at the origin, so it detours around it on a tiny semicircle, $s = \epsilon e^{j\phi}$ with $\phi$ from $-90°$ to $+90°$.

On that detour $L \approx \dfrac{1}{2\epsilon e^{j\phi}}$: a huge magnitude, with angle going from $+90°$ to $-90°$. So **in the $L$ plane the tiny detour becomes an infinitely large semicircle, swinging clockwise** from the end of the $\omega = 0^-$ branch to the start of the $\omega = 0^+$ branch. Each pole at the origin adds one such half-turn arc.

## Worked: our type-1 loop sketched
<!-- bite: d810ecb6-f02e-4e68-9366-0e8054233a6b -->

1. **Start**: as $\omega \to 0^+$, angle $\to -90°$ and magnitude $\to \infty$. The real part tends to $-3/4 = -0.75$, so the plot comes down from $-j\infty$ along a vertical asymptote at $-0.75$.
2. **End**: 0, approached from $-270°$.
3. **Real axis**: angle $-180°$ at $\omega = \sqrt2$, value $-1/6$.

![The Nyquist plot of 1 over s(s+1)(s+2): the positive-frequency branch comes down from minus j infinity along the asymptote x = minus 0.75, crosses the negative real axis at minus 1/6, and curls into the origin; its mirror image is dashed; a large clockwise arc, drawn schematically, joins the two branches through the right half plane. The point minus 1 is outside the closed curve.](images/ct-nyq-sketch-type1.svg)

With the large arc swinging through the right half plane, the curve doesn't enclose $-1$: $N = 0$, $P = 0$, so the loop is stable, and stays so until the gain reaches 6 (when $-1/6$ becomes $-1$). [[control-theory/24-stability-2|Lesson 24]]'s Routh result, from a sketch.

## Worked example 1: a type-0 second-order sketch
<!-- bite: ed4a5919-3b85-4a98-abb8-6398d4e41faf -->

**Formula.** Start from $G(0)$, end angle $-90°(n - m)$, and solve $\angle G(j\omega) = -90°$ for the imaginary-axis crossing.

**Knowns:** $G(s) = 8/(s+2)^2$, two poles, no zeros, no integrator.

**Want:** the start, the end, the imaginary-axis crossing, and the stability verdict $= ?$

## Worked example 1 continued: a type-0 second-order sketch
<!-- bite: 1668bef0-bb28-417b-b0a3-bb60c2c84246 -->

**Put in the values:** start $G(0) = 8/4 = \mathbf{2}$ on the positive real axis. The angle is $-2\tan^{-1}(\omega/2)$, reaching $-90°$ at $\omega = 2$, where $|G| = 8/|2 + 2j|^2 = 8/8 = 1$: the curve crosses the imaginary axis at $\mathbf{-1j}$. It ends at the origin from $-180°$, approaching the negative real axis but never crossing it at finite frequency. With its mirror image, $-1$ is not encircled, so $N = 0$, $P = 0$ and $Z = \mathbf{0}$: stable, as the closed-loop poles $-2 \pm 2.828j$ confirm.

![Polar plot of 8/(s+2)^2 with mirror image: starts at 2 on the real axis, crosses the imaginary axis at -1j when w = 2, and ends at the origin from -180 degrees without encircling -1.](images/ct-w31-30-we1-type0.svg)

## Worked example 2: a type-1 sketch with a zero
<!-- bite: d0e2f20f-8be3-443a-aad5-d5dcf3178e6d -->

**Formula.** Start direction from the type, the vertical asymptote from the low-frequency expansion $G(s) \approx (\text{constant}/s)(1 + s(\sum 1/\text{zero corners} - \sum 1/\text{pole corners}))$, axis crossings from the phase, end angle $-90°(n - m)$.

**Knowns:** $G(s) = 6(s+3)/(s(s+1)(s+4))$: one integrator ($n = 3$), one zero at $-3$ ($m = 1$).

**Want:** the asymptote, two exact points, the end angle, and the verdict $= ?$

## Worked example 2 continued: a type-1 sketch with a zero
<!-- bite: d16be901-69dd-4423-a77a-e618a99f5d1d -->

**Put in the values:** near $\omega = 0$, $G \approx (18/(4s))(1 + s(1/3 - 1 - 1/4)) = (4.5/s)(1 - 0.9167s)$, whose real part tends to $4.5 \times (-0.9167) = \mathbf{-4.125}$: the curve comes down from $-j\infty$ along $x = -4.125$. Exact points: at $\omega = 1$, $G = \mathbf{-2.118 - 2.471j}$ (magnitude $3.254$, phase $-130.6°$); at $\omega = 2$, $G = -0.900 - 0.600j$. The phase tends to $-180°$ as $\omega \to \infty$ without ever reaching it at finite frequency ($n - m = 2$), so there is **no finite negative-real crossing** — the zero has removed it. Closing with the infinite arc gives $N = 0$, $P = 0$, $Z = \mathbf{0}$: stable, as Routh on $s^3 + 5s^2 + 10s + 18$ ($5 \times 10 > 18$) confirms.

![Polar plot of 6(s+3)/(s(s+1)(s+4)) with mirror image: vertical asymptote at x = -4.125, through -2.118-2.471j at w = 1, into the origin from -180 degrees with no finite negative-real crossing.](images/ct-w31-30-we2-type1zero.svg)

## Worked example 3: a type-2 start
<!-- bite: 445dbe0c-b8a1-4ae7-b378-1b15e8423835 -->

**Formula.** Type 2 starts at infinity along $-180°$; evaluate $G(j\omega)$ at chosen frequencies and keep the phase unwrapped past $-180°$.

**Knowns:** $G(s) = 20/(s^2(s+5))$, two integrators and one pole.

**Want:** the points at $\omega = 1$ and $\omega = 5$ rad/s, the end angle, and what the sketch shows $= ?$

## Worked example 3 continued: a type-2 start
<!-- bite: d652d9c9-f994-4b13-aae8-23a5c4ada649 -->

**Put in the values:** at $\omega = 1$, $|G| = 20/\sqrt{26} = \mathbf{3.922}$ with unwrapped phase $-180° - \tan^{-1}(1/5) = \mathbf{-191.3°}$, so the point is $3.922\angle{-191.3°} = \mathbf{-3.846 + 0.769j}$ — in the upper half plane, because the unwrapped angle has passed $-180°$. At $\omega = 5$ the point is $\mathbf{-0.080 + 0.080j}$ (phase $-225°$ unwrapped). The end angle is $-90° \times 3 = \mathbf{-270°}$, approached as $\omega \to \infty$ at the origin. The sketch therefore starts far down the negative real axis, swings through the upper half plane, and curls into the origin from the $-270°$ direction: the type-2 signature.

![Polar plot of 20/(s^2(s+5)): starts along the negative real axis, at w = 1 sits at -3.846+0.769j in the upper half plane (unwrapped phase -191.3 degrees), at w = 5 sits at -0.08+0.08j, ending at the origin from -270 degrees.](images/ct-w31-30-we3-type2.svg)

## Runnable check: the sketch points themselves
<!-- bite: 039aebd0-1fda-4bc6-b6d4-c4c7ff93bf9a -->

Worked example 2's exact points, computed directly. Save as `polar_points.py` and run `python3 polar_points.py` — only `cmath` and `math`:

```python
import cmath, math
def G(s):
    return 6 * (s + 3) / (s * (s + 1) * (s + 4))
for w in (0.1, 1, 2, 5):
    v = G(1j * w)
    print(f"w={w:g}: {v.real:.3f} {v.imag:+.3f}j, |G|={abs(v):.3f}, phase {math.degrees(cmath.phase(v)):.1f} deg")
print("real part tends to -4.125 as w -> 0: the vertical asymptote")
```

You should see:

```text
w=0.1: -4.085 -44.601j, |G|=44.788, phase -95.2 deg
w=1: -2.118 -2.471j, |G|=3.254, phase -130.6 deg
w=2: -0.900 -0.600j, |G|=1.082, phase -146.3 deg
w=5: -0.203 -0.070j, |G|=0.214, phase -161.0 deg
real part tends to -4.125 as w -> 0: the vertical asymptote
```

Notice the real part settling onto $-4.125$ as $\omega$ shrinks: that is the asymptote the hand sketch draws first, before any exact point.

## Common pitfalls
<!-- bite: 77b0080b-453e-49a0-88bc-d50bccf04c84 -->

1. **Forgetting the mirror image.** The Nyquist plot includes $\omega < 0$.
2. **Leaving a type-1 plot open.** Close it with the infinite clockwise arc.
3. **Assuming type-0 plots never cross the axes.** Third-order and higher ones do.
4. **Getting the end angle wrong.** It's $-90°$ times (poles minus zeros).
5. **Hunting for a crossing that the zero removed.** Worked example 2's phase approaches $-180°$ only as $\omega \to \infty$; there is no finite negative-real crossing to find, and the sketch must say so.
6. **Plotting the wrapped angle past $-180°$.** Worked example 3's point at $\omega = 1$ has unwrapped phase $-191.3°$ and sits in the upper half plane; a wrapped reading would put it in the wrong quadrant entirely.

## Limits: how much sketch is enough
<!-- bite: 1a901ab8-3dc7-4991-aef2-30a1423303ca -->

- **Five points pin the topology, not the exact curve.** Start, end, asymptote and axis crossings decide encirclements and verdicts; distances to $-1$ read off a sketch are only as good as the drawing.
- **Close pole pairs and zeros look like one corner.** Two factors within a factor of two in frequency merge into a single slope change on a hand sketch; the true curve differs between them.
- **Delays spiral.** A delay factor rotates the curve indefinitely as $\omega$ grows, so the tidy end at the origin becomes a spiral; sketch only as far out as the spiral stays clear of $-1$. 

## Check your understanding
<!-- bite: 1f66a2e4-149b-4c90-b136-c488c9d39e6a -->

Try each one before you open the answer.

1. <!-- q: exact id="3e1c8b76" answer="-180" accept="−180|180" -->
   A loop has two poles and no zeros. At what angle, in degrees, does its polar plot end as $\omega \to \infty$?

   <details><summary>Answer</summary>

   $-90° \times 2 = -180°$.

   </details>

2. <!-- q: mcq id="c9a24f05" -->
   Where does the polar plot of $1/(1 + j\omega T)$ lie?

   - [x] On a semicircle of radius 0.5 centred at 0.5, in the lower half plane
   - [ ] On the negative imaginary axis
   - [ ] On a full circle around the origin
   - [ ] On the positive real axis

   <details><summary>Answer</summary>

   It goes from 1 to 0 along a lower semicircle centred at 0.5.

   </details>

3. <!-- q: exact id="6d07e2b9" answer="-0.625" accept="−0.625" -->
   Using the same steps as the worked example, $G(s) = 5/(s + 1)^3$ crosses the negative real axis at $\omega = \sqrt3$. Where?

   <details><summary>Answer</summary>

   $(1 + j\sqrt3)^3 = -8$, so $G = 5/(-8) = -0.625$. Inside $-1$: stable, with a gain margin of 1.6.

   </details>

4. <!-- q: mcq id="5a8f3e12" -->
   A loop has one pole at the origin. What does the tiny detour around that pole become on the Nyquist plot?

   - [ ] A small circle around −1
   - [x] An infinitely large clockwise semicircle
   - [ ] A point at the origin
   - [ ] A straight line along the real axis

   <details><summary>Answer</summary>

   Near the pole, $L$ is huge, and its angle swings through 180° as the detour goes round: an infinite clockwise half-circle.

   </details>

5. <!-- q: open id="0b6e9d24" -->
   Why is it enough to compute only the start, the end and the axis crossings when sketching a polar plot?

   <details><summary>Answer</summary>

   The magnitude and angle change smoothly with frequency, and for typical loops the angle decreases steadily. So once the endpoints and the places where it crosses the axes (the quadrant boundaries) are fixed, the curve between them is determined closely enough to see whether it encircles −1, which is what the criterion needs.

   </details>

## Check your understanding: worked problems
<!-- bite: 78b65ddb-27e7-4dbc-90c4-a16b22c2297b -->

Work each one on paper first, then check.

1. <!-- q: exact id="5a1da32e-5e63-42eb-9c9e-66696b5960d4" answer="-180" accept="-180|180" -->
   A loop has $3$ poles and $1$ zero. At what angle does its polar plot end as $\omega \to \infty$?

   <details><summary>Answer</summary>

   $-90° \times (3 - 1) = \mathbf{-180°}$.

   </details>

2. <!-- q: exact id="51746575-5faa-4bf3-af67-5be5bb9656d3" answer="-0.667" sigfigs="3" accept="-0.667|-2/3" -->
   Sketching $G(s) = 12/(s+3)^2$: where does it cross the imaginary axis, and at what frequency?

   <details><summary>Answer</summary>

   The phase $-2\tan^{-1}(\omega/3)$ is $-90°$ at $\omega = 3$ rad/s, where $G = 12/(3 + 3j)^2 = \mathbf{-0.667j}$: crossing at $-0.667j$.

   </details>

3. <!-- q: mcq id="fe35baa6-a79a-4377-bbcb-87dcb9e8b085" -->
   The polar plot of $K/(1 + j\omega T)$ with $K = 4$ is which semicircle?

   - [ ] Centre $0.5$, radius $0.5$
   - [x] Centre $2$, radius $2$, from $4$ at $\omega = 0$ to the origin
   - [ ] Centre $4$, radius $4$
   - [ ] A full circle around the origin

   <details><summary>Answer</summary>

   Scaling the unit case by $K$: from $4 \angle 0°$ through $2 - 2j$ at $\omega = 1/T$ (centre $2$, radius $2$) into the origin; the gain scales the picture, the corner does not move.

   </details>

4. <!-- q: sketch id="307a795e-9c36-4731-8a36-df0fb85232bb" -->
   Sketch the polar plot of $G(s) = 12/(s+3)^2$ for $\omega$ from $0$ to $\infty$. Mark the start, the imaginary-axis crossing and the end.

   <details><summary>Answer</summary>

   ![Answer polar sketch of 12/(s+3)^2: starts at 1.33 on the real axis, crosses the imaginary axis at -0.67j when w = 3, and ends at the origin from -180 degrees.](images/ct-w31-30-quiz-sketch.svg)

   What to check:
   - Start $G(0) = 12/9 = \mathbf{1.33}$ at angle $0°$.
   - Imaginary crossing at $\omega = 3$ rad/s: $G = -0.667j$, as in question 2.
   - End at the origin from $-180°$ (two poles), with no finite negative-real crossing; the mirror image plus the start point enclose no point of interest, and with $P = 0$ the closed loop is stable.

   </details>

## Before moving on
<!-- bite: 44f5932f-b71f-42fa-9d75-d86cd289359e -->

You can sketch polar and Nyquist plots by hand and apply the criterion to them. **Next:** [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]], which asks how wrong the model behind your sketch can be.

## Related
<!-- bite: 2986d4c6-ffae-4627-945e-834ebfc68038 -->

- Previous: [[control-theory/50-nyquist-2|50 — Nyquist 2: The Nyquist Criterion, Worked]] — the criterion these sketches are tested with.
- [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]]: the same information as Bode plots.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: e7443812-fce0-491d-b290-c58bb2013699 -->

**Level:** Intermediate. **Covers:** polar plots of basic factors, the sketching procedure, a type-0 third-order example, poles at the origin and the infinite arc, and the criterion on a sketched plot.

**Where it sits:** lesson 51 of 122, part 3 of 5 on nyquist, part 2 of the Nyquist lessons.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 13 (sections 1 and 2, examples 1 to 7). Plots computed in `scripts/diagrams/control_theory.py`.
