---
id: 2b8a80bf-5034-4539-9433-f2cb8487bb19
---

# Root Locus 4: Test Points and Angles, Worked

**The angle test says a point is on the root locus when the loop's angles there add up to an odd multiple of 180°.**

## Before you start
<!-- bite: f5d74f72-1896-4fae-ad8a-12bae2408a5c -->

You should have read [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]], which covered testing whether a point is on the locus, finding the gain there, departure angles, and the positive-feedback locus. This lesson carries straight on from it.

## What the angle test is
<!-- bite: f90ae3da-2927-44bb-a572-af94a98e569a -->

Root Locus 3 gave you the angle test, the gain at a point and departure angles. Do they hold up on fresh loops?

## Worked example 1: a point that is on the locus, and its gain
<!-- bite: 0276b69e-06b4-4c44-b90d-8083977384b2 -->

**Formula.** Angle condition: sum of zero angles minus sum of pole angles $= \pm 180°$; magnitude condition: $K = (\text{product of distances to the poles})/(\text{product of distances to the zeros})$.

**Knowns:** $G(s) = K/((s+1)(s+3))$, no zeros. Test point $s = -2 + 2j$.

**Want:** is the point on the locus, and what gain puts a closed-loop pole there $= ?$

## Worked example 1 continued: a point that is on the locus, and its gain
<!-- bite: 06a70a38-413f-40e7-b6e3-98a0d59deb45 -->

**Put in the values:** from the pole at $-1$ the arrow to $-2 + 2j$ is $-1 + 2j$, at $116.57°$ with length $\sqrt{5} = 2.236$; from the pole at $-3$ it is $1 + 2j$, at $63.43°$ with length $2.236$. Subtracting pole angles gives $-(116.57 + 63.43) = -180°$, so the point **is** on the locus. With no zeros, $K = 2.236 \times 2.236 = \mathbf{5.00}$. Same test as the lesson's opening example, opposite verdict: there the sum was $-114°$ and no gain worked.

![Testing s = -2 + 2j on the locus of K over (s+1)(s+3): arrows from the poles at -1 and -3 have angles 116.6 and 63.4 degrees summing to 180, lengths 2.236 each giving K = 5, and the locus is the vertical line through x = -2.](images/ct-w31-24-we1-test.svg)

## Worked example 2: departure angle at a complex pole
<!-- bite: e66c7fa9-4aad-4004-aed2-e614c23882fb -->

**Formula.** $\theta_D = 180° + \sum\angle(\text{from zeros}) - \sum\angle(\text{from the other poles})$, with every angle measured to the complex pole in question.

**Knowns:** $G(s) = K(s+4)/(s^2 + 4s + 13)$, with poles at $-2 \pm 3j$ and a zero at $-4$. Find where the branch leaves the upper pole $-2 + 3j$.

**Want:** the angle of departure $= ?$

## Worked example 2 continued: departure angle at a complex pole
<!-- bite: 54c72363-366c-464a-9578-cba22b3c0757 -->

**Put in the values:** from the zero at $-4$ to the pole the vector is $2 + 3j$, at $56.31°$. From the other pole at $-2 - 3j$ the vector is $6j$, straight up at $90°$. So $\theta_D = 180 + 56.31 - 90 = \mathbf{146.31°}$: the branch leaves heading up and to the left, then curves round towards the zero at $-4$, exactly as the computed locus in the picture does.

![The departure angle for K(s+4) over (s squared + 4s + 13): poles at -2 plus or minus 3j, zero at -4; the branch leaves the upper pole at 146.3 degrees, up and to the left, then curves towards the zero.](images/ct-w31-24-we2-departure.svg)

## Worked example 3: the complementary locus, with answers
<!-- bite: 7281712c-1678-4483-a155-431acd0cf39d -->

**Formula.** Positive feedback: $1 - KG(s) = 0$, so the angle condition is $0°$, real-axis points need an even count of poles and zeros to the right, and asymptote angles are $360°k/(n-m)$.

**Knowns:** $G(s) = K/((s+1)(s+3))$ in a positive-feedback loop. The characteristic equation is $(s+1)(s+3) - K = 0$, that is $(s+2)^2 = 1 + K$.

**Want:** where the branches go, and the gain at which the loop goes unstable $= ?$

## Worked example 3 continued: the complementary locus, with answers
<!-- bite: d670c529-5f56-4981-be6b-4709dbbb8f2f -->

**Put in the values:** the closed-loop poles are $s = -2 \pm \sqrt{1 + K}$, always real, so the complementary locus is just the real axis: right of $-1$ (zero poles to the right, even) and left of $-3$ (two to the right, even). At $K = 0$ the poles are at $-1$ and $-3$; at $K = 3$ the right branch reaches $\mathbf{0}$, and beyond that it is in the right half plane, so the loop is unstable for $K > 3$. The $0°$ asymptote lies along the positive real axis, which is where the right branch runs off to.

![The complementary root locus for positive feedback K over (s+1)(s+3): branches on the real axis at -2 plus or minus sqrt(1+K), the right branch crossing the origin at K = 3.](images/ct-w31-24-we3-positive.svg)

## Worked example 4: arrival angle at a complex zero
<!-- bite: 1698b0c3-fb98-4c6a-b5d6-29786f5608ed -->

**Formula.** At a point just before arrival at a zero, that zero's own angle is the unknown $\theta_A$ in the angle condition, so $\theta_A = 180° - \sum\angle(\text{from the other zeros}) + \sum\angle(\text{from the poles})$. The branch travels into the zero in the direction $\theta_A + 180°$.

**Knowns:** $G(s) = K(s^2 + 2s + 5)/((s+1)(s+3))$, with zeros at $-1 \pm 2j$ and poles at $-1$ and $-3$. Find the arrival at the upper zero $-1 + 2j$.

**Want:** the angle of arrival $= ?$

## Worked example 4 continued: arrival angle at a complex zero
<!-- bite: aa6fa910-b42d-4a33-9e72-d16119cbaf06 -->

**Put in the values:** from the pole at $-1$ to the zero the vector is $2j$, at $90°$; from the pole at $-3$ it is $2 + 2j$, at $45°$. From the other zero at $-1 - 2j$ it is $4j$, at $90°$. So $\theta_A = 180 - 90 + 90 + 45 = \mathbf{225°}$ (equivalently $-135°$): just before arrival the locus point sits down and to the left of the zero, and it travels into the zero heading $45°$, up and to the right. At $K = 100$ the computed pole is at $-1.010 + 1.990j$, down and to the left of the zero, as predicted.

![Near the zero -1+2j of K(s squared + 2s + 5) over (s+1)(s+3): the locus approaches from down and to the left, at -135 degrees from the zero, with the K = 100 pole marked just southwest of the zero.](images/ct-w31-24-we4-arrival.svg)

## Runnable check: test a point, name the gain
<!-- bite: 42c72460-f920-4879-80c4-3e92fda53d62 -->

Worked examples 1 and 2 as a script. Save as `test_point.py` and run `python3 test_point.py` — only `cmath` and `math` from the standard library:

```python
import cmath, math
def ang(z):
    return math.degrees(cmath.phase(z))
pt = -2 + 2j
a1, a2 = ang(pt + 1), ang(pt + 3)
print(f"pole -1 angle {a1:.2f} deg, pole -3 angle {a2:.2f} deg, sum {a1 + a2:.2f}")
print(f"K = |pt+1| x |pt+3| = {abs(pt + 1) * abs(pt + 3):.2f}")
up = -2 + 3j
print(f"departure: 180 + {ang(up + 4):.2f} - 90 = {180 + ang(up + 4) - 90:.2f} deg")
```

You should see:

```text
pole -1 angle 116.57 deg, pole -3 angle 63.43 deg, sum 180.00
K = |pt+1| x |pt+3| = 5.00
departure: 180 + 56.31 - 90 = 146.31 deg
```

Change `pt` to $-3 + 4j$ and the angle sum and your hand test from the lesson's opening example should agree that the point is not on that other locus.

## Common pitfalls
<!-- bite: 34ddc3b1-629a-42d4-82f1-64be22304cdf -->

1. **Measuring angles from the point to the poles.** Measure from each pole or zero *to* the point.
2. **Forgetting to subtract pole angles.** Zeros add, poles subtract.
3. **Including the pole itself in its departure-angle sum.** Use only the *other* poles.
4. **Using 180° for positive feedback.** The complementary locus uses 0°.
5. **Reporting the arrival direction backwards.** Worked example 4's angle, $-135°$, is from the zero to the approaching point; the branch itself travels into the zero heading $45°$.
6. **Testing a point with the magnitude condition first.** A point off the locus still has distances, and their product is a number, but no gain puts a pole there. Angle first, gain second.

## Limits: hand tests, exact points
<!-- bite: c05762e6-61f6-4f23-9de1-dcd1feb0b059 -->

- **The angle test is exact, the sketch between points is not.** A tested point and its gain are exact; departure angles are exact at the pole. The curve joining your marked points is still an estimate.
- **Complex poles need the other poles excluded.** The departure formula breaks if you include the pole itself, because its angle is the answer you are solving for.
- **Positive-feedback loci are usually short-lived.** They often head into the right half plane quickly (worked example 3 crosses at $K = 3$), so check the crossing gain before trusting any design built on one.

## Check your understanding: worked problems
<!-- bite: 631fcaf7-a5fe-4e60-ac9a-92a4cbf380f7 -->

Work each one on paper first, then check.

1. <!-- q: exact id="7589b004-cc53-4e6e-8673-98c0865a981a" answer="1.768" sigfigs="3" -->
   A point is at distance $2.236$ from each of the poles at $-2$ and $-4$, and at distance $2.828$ from a zero at $-1$. (The point is on the locus.) What gain $K$ puts a closed-loop pole there?

   <details><summary>Answer</summary>

   $K = (2.236 \times 2.236)/2.828 = \mathbf{1.77}$ — distances to the poles multiply, distances to the zeros divide.

   </details>

2. <!-- q: exact id="b1989ea4-7e8a-47b5-898e-4bbc4b00cb7a" answer="90" accept="90°" -->
   $G(s) = K/(s^2 + 4s + 8)$ has poles at $-2 \pm 2j$ and no zeros. What is the departure angle from the upper pole, in degrees?

   <details><summary>Answer</summary>

   From the lower pole the vector to the upper one points straight up ($90°$), and there are no zeros, so $\theta_D = 180 - 90 = \mathbf{90°}$: the branch leaves straight up.

   </details>

3. <!-- q: mcq id="faf9fb79-6afd-489b-8441-de8ede4f3df6" -->
   For positive feedback with poles at $-1$ and $-4$ and no zeros, which real-axis stretches are on the complementary locus?

   - [ ] Between $-1$ and $-4$ only
   - [x] Right of $-1$, and left of $-4$
   - [ ] Right of $-1$ only
   - [ ] The whole real axis

   <details><summary>Answer</summary>

   An even count must lie to the right: none right of $-1$, two left of $-4$. Between them the count is one, which is odd.

   </details>

4. <!-- q: sketch id="1d414b35-e054-41b5-b52c-71f5ae20546e" -->
   A loop $K(s+1)/(s^2 + 6s + 25)$ has poles at $-3 \pm 4j$ and a zero at $-1$. Work out the departure angle from the upper pole, then sketch the locus near that pole and the zero.

   <details><summary>Answer</summary>

   ![Answer locus sketch with poles at -3 plus or minus 4j and a zero at -1: the upper branch leaves at 206.6 degrees, down and to the left, curves round and comes back along the real axis to the zero.](images/ct-w31-24-quiz-departure.svg)

   What to check:
   - From the zero to the upper pole: vector $-2 + 4j$ at $116.57°$; from the other pole: $90°$.
   - $\theta_D = 180 + 116.57 - 90 = \mathbf{206.6°}$ ($-153.4°$): down and to the left, not up as in worked example 2.
   - The branch curves round and ends at the zero at $-1$; the other branch runs off to infinity at $180°$ (centroid $-5$).

   </details>

## Before moving on
<!-- bite: c59f240f-75f4-4bb9-b0c0-89c2344a54f0 -->

You can test points, find gains, compute departure angles and sketch a complementary locus. **Next:** [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]], which bends the locus itself so the poles land where a specification needs them.

## Related
<!-- bite: 8b4f71e1-ce0d-4e76-8cf9-480650069fc8 -->

- Previous: [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]] — testing whether a point is on the locus, finding the gain there, departure angles, and the positive-feedback locus.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 88b2de0c-742c-4bb4-ae98-8a27560a9bb2 -->

**Level:** Intermediate. **Covers:** The point test, departure and arrival angles and the positive-feedback locus, each worked with fresh numbers.

**Where it sits:** lesson 39 of 121, part 4 of 4 on root locus, before design.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 10 (sections 2.1 to 3). Angles and gains checked in `scripts/diagrams/control_theory.py`.
