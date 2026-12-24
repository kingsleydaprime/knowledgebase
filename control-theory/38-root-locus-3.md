---
id: 008ab218-7fbf-4ba3-9194-d4a3acc41add
---

# Root Locus 3: Test Points, Departure Angles and Positive Feedback

**Any point can be tested for being on the root locus by measuring the angles from the poles and zeros to it.**

## Before you start
<!-- bite: 6de525a1-a43f-4a81-bb36-7095452eb142 -->

You should have read [[control-theory/37-root-locus-2|37 — Root Locus 2: Sketching the Locus, Worked]], and be able to sketch a locus with the basic rules.

After this lesson you will be able to:

1. test whether a point is on the root locus with the angle condition, measuring each vector's angle;
2. find the gain that puts a closed-loop pole at a given point;
3. compute the angle of departure from a complex pole, or arrival at a complex zero;
4. sketch the complementary root locus of a positive-feedback system.

## What testing points and departure angles are
<!-- bite: e630b634-7776-409d-87f7-76fabf38fd86 -->

Can you test any point you like, read off the gain that puts a pole there, and say which way a branch leaves a complex pole? The root locus lesson gave six rules. The full method has nine steps; the extra ones are below: testing points by measuring vectors, the angle at which a branch leaves a complex pole, and finding the gain at a chosen point. Then a twist: the locus for positive feedback.

The nine steps, for reference: (1) poles, (2) zeros, (3) number of asymptotes $|n - m|$, (4) their angles, (5) their centroid, (6) real-axis segments, (7) departure and arrival angles, (8) breakaway and break-in points, (9) imaginary-axis crossings.

## Think of it like this
<!-- bite: 710f39e4-a517-47d4-9848-6f3d156b8aee -->

Imagine standing at a spot in a field with several flagpoles (poles) and markers (zeros). Point your arm at each one and note its compass direction. The spot is "on the locus" only if the directions to the markers minus the directions to the flagpoles add up to exactly 180°. And how far you are from each one says how much gain it takes to put a pole on that spot.

**Where the analogy stops working.** You measure directions *from* the flagpoles *to* you, not from you to them, which is easy to get backwards.

## Terms used in testing points
<!-- bite: 1be0ae49-1166-45c5-a504-695f09d6aea4 -->

1. **Test point**: This is any point in the $s$ plane that you check with the angle condition. If the angles from the poles and zeros to the point sum to $\pm 180°$, the point is on the locus.
2. **Angle of departure**: This is the direction a branch takes as it leaves a complex pole. It comes from the angle condition with that pole's own contribution left out, because that contribution is the unknown.
3. **Angle of arrival**: This is the direction from a complex zero to the locus point just before the branch arrives there. The branch travels into the zero heading the opposite way.
4. **Complementary locus**: This is the root locus of a positive-feedback loop, drawn with a $0°$ angle condition instead of $180°$. Its branches start at the poles just the same.

## Testing a point
<!-- bite: dc84dfe0-779e-4f5a-8d26-6fe955bd6358 -->

For $G(s)H(s) = K\dfrac{\prod(s + z_i)}{\prod(s + p_j)}$, each factor $(s + z_i)$ is a **vector from the zero at $-z_i$ to the point $s$**. The angle condition says $s$ is on the locus when

$$\sum \angle(s + z_i) - \sum \angle(s + p_j) = \pm180°(2k + 1)$$

with every angle measured from the positive real axis.

An example: is $s = -3 + 4j$ on the locus of $\dfrac{K(s + 1)}{s(s + 2)}$?

1. Zero at $-1$: vector $-2 + 4j$, angle 116.57°.
2. Pole at 0: vector $-3 + 4j$, angle 126.87°.
3. Pole at $-2$: vector $-1 + 4j$, angle 104.04°.

Sum: $116.57 - 126.87 - 104.04 = -114.34°$. Not $\pm180°$, so the point is **not** on the locus, and no gain will put a closed-loop pole there.

## Seeing the test
<!-- bite: f9d2ed2d-cb09-4a3b-b4f0-d0ee5381a9fd -->

![Testing s = -3 + 4j on the locus of K(s + 1)/(s(s + 2)): arrows from the zero at -1, angle 116.57 degrees, and from the poles at 0, 126.87, and -2, 104.04. 116.57 - 126.87 - 104.04 = -114.34 degrees, not 180, so the point is not on the locus.](images/sweep-rl-test-point.svg)

The three arrows of the worked test, drawn from the zero (circle) and the two poles (crosses) to the point. Zero angles count plus, pole angles minus, and the total is $-114.34°$. A point on the locus would give $\pm 180°$, so no gain puts a pole at $-3 + 4j$.

## Finding the gain at a point
<!-- bite: 1fd24508-1afe-4c7a-a392-4530d1c9a6c4 -->

For a point that *is* on the locus, the magnitude condition gives the gain that puts a closed-loop pole there:

$$K = \frac{\prod|s + p_j|}{\prod|s + z_i|} = \frac{\text{product of distances to the poles}}{\text{product of distances to the zeros}}$$

Worked: for $\dfrac{K}{s(s + 4)(s + 6)}$, the line of $\zeta = 0.358$ (30% overshoot) crosses the locus at $s = -1.006 + 2.627j$. The distances to the poles at $0$, $-4$ and $-6$ multiply to 63.2, so $K = 63.2$, with no zeros to divide by. This is the starting point of the lead design example in the next lesson.

## Seeing the gain from the distances
<!-- bite: 3e7c3785-0e3e-4043-b3fd-a7d868b2cc87 -->

![The locus of K/(s(s + 4)(s + 6)), grey, and the zeta = 0.358 line, dashed, crossing it at -1.006 + 2.627j. Lines from the poles at 0, -4 and -6 to that point have lengths 2.81, 3.98 and 5.64, and their product is K = 63.2.](images/sweep-rl-gain-at-point.svg)

The worked example, drawn. The grey dots are the locus, computed, and the dashed line is $\zeta = 0.358$; where they cross is the pole the design wants. Measure the three coloured lines from the poles to that point and multiply: $2.81 \times 3.98 \times 5.64 = 63.2$. With no zeros there is nothing to divide by, so $K = 63.2$.

## Departure and arrival angles
<!-- bite: f1bccfa0-75ff-4946-88bc-91e8b854548c -->

When a pole is complex, the locus doesn't leave it along the real axis. Its **angle of departure** comes from the angle condition applied to a point just next to the pole: everything else sees that point as if it were the pole itself. So

$$\theta_D = 180° + \sum\angle(\text{from zeros}) - \sum\angle(\text{from the other poles})$$

with the angles measured to the complex pole. The **angle of arrival** at a complex zero works the same way, with the roles of poles and zeros swapped and the sign flipped.

## Seeing a departure angle
<!-- bite: b989fee2-c6fe-43f9-8bb0-32730ecc378f -->

![The departure angle for K(s + 2)/(s² + 2s + 3): poles at -1 plus or minus 1.414j, zero at -2. From the zero to the upper pole the angle is 54.74 degrees; from the other pole, 90. The branch leaves at 180 + 54.74 - 90 = 144.74 degrees, up and to the left, and follows a circle of radius 1.73 round the zero.](images/sweep-rl-departure.svg)

The worked example in the next bite, drawn. The green arrow comes from the zero, the blue one from the other pole; the red arrow is the direction the branch leaves in, 144.74°. The grey dots are the true locus, computed: it leaves up and to the left, then swings round in a circle about the zero and comes down to the real axis.

## Worked: a departure angle
<!-- bite: 787f7080-fe8c-40da-ab98-8c8d576c0341 -->

$G(s)H(s) = \dfrac{K(s + 2)}{s^2 + 2s + 3}$, with poles at $-1 \pm j\sqrt2$ and a zero at $-2$. Find the departure angle from the upper pole.

1. From the zero at $-2$ to the pole: vector $1 + j\sqrt2$, angle 54.74°.
2. From the other pole, $-1 - j\sqrt2$, to this one: vector $2j\sqrt2$, straight up, angle 90°.
3. $\theta_D = 180° + 54.74° - 90° = 144.74°$.

The branch leaves the upper pole heading up and to the **left**, and curves round towards the zero, the classic circular arc for one zero and a complex pole pair.

## Positive feedback: the complementary locus
<!-- bite: 9fa1d6b0-f09c-48ac-ae06-6355e2e7dbd7 -->

With **positive** feedback the characteristic equation is $1 - KGH = 0$, so $KGH = +1$: the angle condition becomes **0°** instead of 180°. The rules change accordingly:

1. **Real axis**: a point is on the locus if the number of poles and zeros to its right is **even** (including zero).
2. **Asymptote angles**: $\dfrac{360°k}{n - m}$ instead of $\dfrac{180°(2k + 1)}{n - m}$. One asymptote always lies along the positive real axis.
3. **Departure angles**: use 0° in place of 180°.

Everything else (start at poles, end at zeros, centroid, symmetry) stays. Positive feedback appears in inner loops and some electronic circuits, and its locus usually heads into the right half plane: a positive-feedback loop with enough gain is unstable.

## Check your understanding
<!-- bite: f0b3cc56-cc65-4ce5-b1ad-e110b48367ef -->

Try each one before you open the answer.

1. <!-- q: mcq id="5c2e0b87" -->
   At a test point, the zero angles sum to 60° and the pole angles sum to 240°. Is the point on the root locus of a negative-feedback system?

   - [x] Yes: $60 - 240 = -180°$
   - [ ] No: the angles must sum to 0°
   - [ ] No: the pole angles must be smaller
   - [ ] It depends on the gain

   <details><summary>Answer</summary>

   $\sum$zero angles $-$ $\sum$pole angles $= -180°$, which satisfies the angle condition. The gain then comes from the magnitude condition.

   </details>

2. <!-- q: exact id="e8d41a96" answer="40" -->
   A point on the locus of $K/((s + 2)(s + 4))$ is at distance 5 from the pole at $-2$ and 8 from the pole at $-4$. What gain $K$ puts a closed-loop pole there?

   <details><summary>Answer</summary>

   $K = 5 \times 8 = 40$ (no zeros).

   </details>

3. <!-- q: exact id="0f6b9c34" answer="90" accept="90°" -->
   $G(s) = K/(s^2 + 2s + 2)$ has poles at $-1 \pm j$ and no zeros. What is the departure angle from the upper pole, in degrees?

   <details><summary>Answer</summary>

   The vector from the lower pole to the upper one points straight up, at 90°, and there are no zeros. So $\theta_D = 180° - 90° = 90°$: the branch leaves straight up, along the line $\text{Re}(s) = -1$.

   </details>

4. <!-- q: mcq id="a37e5d10" -->
   For positive feedback with poles at $0$ and $-3$ and no zeros, which real-axis points are on the complementary locus?

   - [ ] Between 0 and $-3$ only
   - [x] Right of 0, and left of $-3$
   - [ ] The whole real axis
   - [ ] None

   <details><summary>Answer</summary>

   An even number of poles must lie to the right: none right of 0 (zero is even), two left of $-3$.

   </details>

5. <!-- q: open id="6b9f2c45" -->
   Why does the departure angle from a complex pole exclude that pole's own contribution?

   <details><summary>Answer</summary>

   The angle from the pole to a point right next to it is exactly the departure direction we're solving for; it's the unknown, not a known term. Every other pole and zero is far away, so it sees the nearby point at the same angle as the pole itself.

   </details>

## Before moving on
<!-- bite: 5f6dec41-42c4-4b99-82c2-12ff96c9a12b -->

You can test a point with the angle condition, find its gain from distances, and work a departure angle. **Next:** [[control-theory/39-root-locus-4|39 — Root Locus 4: Test Points and Angles, Worked]], which works each of these on fresh loops, so they are ready when you design compensators.

## Related
<!-- bite: 88a30cd1-4d5e-46f4-b5a8-df86d00f3e25 -->

- Previous: [[control-theory/37-root-locus-2|37 — Root Locus 2: Sketching the Locus, Worked]] — the first six rules this lesson extends.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 45b297ee-ecff-4c9a-9421-4e472a1ef84b -->

**Level:** Intermediate. **Covers:** Testing whether a point is on the locus, finding the gain there, departure angles, and the positive-feedback locus.

**Where it sits:** lesson 38 of 122, part 3 of 4 on root locus, before design.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 10 (sections 2.1 to 3). Angles and gains checked in `scripts/diagrams/control_theory.py`.
