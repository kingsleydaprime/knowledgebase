---
id: 3a295566-89a7-4617-af25-c48121d4f81c
---

# Root Locus 2: Sketching the Locus, Worked

**A root locus is the set of paths the closed-loop poles follow as the gain rises from zero.**

## Before you start
<!-- bite: aa2f8f31-1f63-4020-bcde-04829c23246a -->

You should have read [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]], which covered the six rules for drawing where the closed-loop poles go as the gain rises, used on one loop from start to finish. This lesson carries straight on from it.

## What a root locus is
<!-- bite: 133c527f-a426-472b-b3e7-3bfa0f13a658 -->

Root Locus 1 drew one locus rule by rule. Can you sketch fresh ones, and predict what an added zero or pole will do?

## Worked example 1: sketching a fresh locus by the six rules
<!-- bite: a2aa574d-5660-4ac7-9922-18f66e10548d -->

**Formula.** Centroid $\sigma_a = (\sum\text{poles} - \sum\text{zeros})/(n-m)$; asymptote angles $180°(2k+1)/(n-m)$; breakaway from $dK/ds = 0$ with $K$ written from the characteristic equation; crossing from Routh ([[control-theory/23-stability-1|lesson 23]]).

**Knowns:** $G(s) = K/(s(s+2)(s+5))$, unity feedback, so poles at $0, -2, -5$ and no zeros ($n = 3$, $m = 0$).

**Want:** the centroid, the asymptote angles, the real-axis segments, the breakaway point and the crossing $= ?$

## Worked example 1 continued: sketching a fresh locus by the six rules
<!-- bite: c28de687-12b3-4d0f-8fa7-a20cbfc90952 -->

**Put in the values:** centroid $= (0 - 2 - 5)/3 = \mathbf{-2.33}$, and three asymptotes at $60°$, $180°$ and $300°$ ($-60°$). The real axis is on the locus between $0$ and $-2$ (one pole to the right) and left of $-5$ (three to the right). For the breakaway, $K = -(s^3 + 7s^2 + 10s)$, so $dK/ds = -(3s^2 + 14s + 10) = 0$ gives $s = -0.880$ and $s = -3.786$. Only $-0.880$ sits on a locus segment, at $K = \mathbf{4.06}$; the other root gives a negative gain, so it is rejected. Routh on $s^3 + 7s^2 + 10s + K$ gives the crossing at $K_u = \mathbf{70}$, at $s = \pm j\sqrt{10} = \pm j3.162$. The picture shows the computed locus through all of it.

![Root locus of K over s(s+2)(s+5): branches from 0 and -2 meet at the breakaway -0.880, cross the imaginary axis at plus and minus 3.162j when K is 70, and bend onto 60 degree asymptotes from the centroid -2.33.](images/ct-w31-23-we1-sketch.svg)

## Worked example 2: the two conditions at one point
<!-- bite: 4067216f-60fc-4906-a500-6e4faf7d8be8 -->

**Formula.** Angle condition: zero angles minus pole angles $= \pm 180°$; magnitude condition: $K = (\text{product of distances to the poles})/(\text{product of distances to the zeros})$.

**Knowns:** $G(s) = K/(s(s+2)(s+7))$, no zeros. Test point $s = j3.742$ (that is, $j\sqrt{14}$).

**Want:** is the point on the locus, and if so, at what gain $= ?$

## Worked example 2 continued: the two conditions at one point
<!-- bite: 639716d7-d6d4-48ad-b327-a7e1d89a25cd -->

**Put in the values:** the arrows from the poles at $0$, $-2$ and $-7$ to $j3.742$ make angles $90°$, $61.87°$ and $28.13°$, totalling exactly $180°$, so the point **is** on the locus. Their lengths are $3.742$, $4.243$ and $7.937$, and $3.742 \times 4.243 \times 7.937 = \mathbf{126}$, so $K = 126$ puts a closed-loop pole there. Routh agrees that $K_u = 126$ here, at $\omega = \sqrt{14}$: the angle test found the crossing without any algebra.

![The angle and magnitude conditions at the point 3.742j on K over s(s+2)(s+7): arrows from the poles at 0, -2 and -7 have angles 90, 61.9 and 28.1 degrees summing to 180, and lengths 3.742, 4.243 and 7.937 multiplying to K = 126.](images/ct-w31-23-we2-conditions.svg)

## Worked example 3: adding a zero pulls the locus left
<!-- bite: c9cd5638-e56c-4977-9403-4718d5449e86 -->

**Formula.** Adding a zero changes $n - m$, so it moves the centroid and the asymptote angles; a branch now ends at the zero. Stability for all gains can be checked with Routh ([[control-theory/24-stability-2|lesson 24]]).

**Knowns:** our loop $K/(s(s+1)(s+2))$, now with a compensator zero added: $K(s+3)/(s(s+1)(s+2))$. Poles at $0, -1, -2$, one zero at $-3$, so $n - m = 2$.

**Want:** the new centroid and asymptotes, the breakaway, and whether any gain destabilises it $= ?$

## Worked example 3 continued: adding a zero pulls the locus left
<!-- bite: 9baa096c-3d8c-492d-8976-71eba7cf58b6 -->

**Put in the values:** centroid $= ((0 - 1 - 2) - (-3))/2 = \mathbf{0}$, and two asymptotes at $\pm 90°$, the vertical line through the origin. One branch runs from $-2$ to the zero at $-3$ and stops; the other two leave the real axis at the breakaway $s = \mathbf{-0.468}$ (at $K = 0.151$). The characteristic equation is $s^3 + 3s^2 + (2 + K)s + 3K$, and Routh needs $3(2 + K) > 3K$, which is true for every $K > 0$: **stable for all gains**, where the original loop went unstable at $K = 6$. One added zero has bent the whole locus back to safety.

![The root locus of K/(s(s+1)(s+2)) in grey and with a zero at -3 in blue: the blue locus has vertical asymptotes from the centroid 0, a breakaway at -0.468, and a branch ending at the zero -3.](images/ct-w31-23-we3-zero.svg)

## Worked example 4: adding a pole bends every branch
<!-- bite: d22ff4d9-0188-4e2d-ba59-ebd391016ab8 -->

**Formula.** Same six rules with $n = 4$, $m = 0$: centroid $= (\sum\text{poles})/4$, four asymptotes, and the crossing found by substituting $s = j\omega$ into the characteristic equation and setting both parts to zero.

**Knowns:** our loop with one extra pole: $K/(s(s+1)(s+2)(s+4))$. Characteristic equation $s^4 + 7s^3 + 14s^2 + 8s + K = 0$.

**Want:** the centroid, the asymptote angles, and the crossing gain and frequency $= ?$

## Worked example 4 continued: adding a pole bends every branch
<!-- bite: 07431296-5c0d-4469-8ef8-fa34b9852402 -->

**Put in the values:** centroid $= (0 - 1 - 2 - 4)/4 = \mathbf{-1.75}$, asymptotes at $45°$, $135°$, $225°$ and $315°$. On the imaginary axis the characteristic equation splits into a real part $\omega^4 - 14\omega^2 + K = 0$ and an imaginary part $-7\omega^3 + 8\omega = 0$, which gives $\omega^2 = 8/7$, so $\omega = \mathbf{1.069}$ rad/s and then $K = 14\omega^2 - \omega^4 = \mathbf{14.7}$. The original loop crossed at $K = 6$ and $1.414$ rad/s; the extra pole has moved both numbers and added a fourth branch that starts at $-4$.

![The root locus of K/(s(s+1)(s+2)) in grey and with an added pole at -4 in blue: four branches, asymptotes at 45, 135, 225 and 315 degrees from -1.75, crossing the imaginary axis at 1.069j when K is 14.7.](images/ct-w31-23-we4-pole.svg)

## Runnable check: breakaway and angles in numbers
<!-- bite: 91a956ba-283b-4c42-b77b-b725498a1e7b -->

The breakaway calculation of worked example 1, and the angle sum of worked example 2, as a short script. Save as `locus_check.py` and run `python3 locus_check.py` from the folder containing it — only the standard `math` import is used:

```python
import math
# breakaway for K/(s(s+2)(s+5)): K = -(s^3+7s^2+10s), dK/ds = -(3s^2+14s+10)
disc = math.sqrt(14 * 14 - 4 * 3 * 10)
for s in [(-14 + disc) / 6, (-14 - disc) / 6]:
    print(f"s = {s:.3f}  K = {-(s**3 + 7*s**2 + 10*s):.2f}")
print("on the locus segment (0 to -2): only s = -0.880, K = 4.06")
w = math.sqrt(14)
angs = [math.degrees(math.atan2(w, 0 - p)) if p == 0 else math.degrees(math.atan2(w, -p)) for p in (0, -2, -7)]
print("angles at j3.742:", [round(a, 1) for a in angs], "sum", round(sum(angs), 1))
```

You should see:

```text
s = -0.880  K = 4.06
s = -3.786  K = -8.21
on the locus segment (0 to -2): only s = -0.880, K = 4.06
angles at j3.742: [90.0, 61.9, 28.1] sum 180.0
```

The second root, $s = -3.786$ at $K = -8.21$, is the slip case in numbers: the derivative found it, but a negative gain and a point off every locus segment mean it is not a breakaway point.

## The same locus in MATLAB
<!-- bite: a5f1b8d4-8e79-42b9-92c0-9b79996a00b0 -->

MATLAB draws a root locus with one command. You need the loop as a list of coefficients. Take the loop of worked example 1, $\dfrac{K}{s(s+2)(s+5)}$. Multiplied out, the bottom is $s^3 + 7s^2 + 10s$. There is no constant, so the list ends with a 0.

**Not run yet:** there is no MATLAB on this laptop, so what each line does comes from its documentation.

```matlab
num = 1;                    % the top, without K
den = [1 7 10 0];           % s^3 + 7s^2 + 10s + 0
sys = tf(num, den);         % the loop as a transfer function
rlocus(sys)                 % draw the locus for K from 0 upwards
[K, poles] = rlocfind(sys)  % click a point: its gain and all the poles there
```

- **`tf`** makes the transfer function from the two lists.
- **`rlocus`** moves $K$ from 0 upwards and draws where the poles go. Leave $K$ out of `num`; MATLAB puts it in.
- **`rlocfind`** waits for a click. Click where the branches leave the real axis, and you should get about $K = 4.06$ with two poles near $-0.88$, as we found by hand.

**When the exam gives you the characteristic equation instead,** such as $s^3 + 7s^2 + 10s + K = 0$, divide by everything that has no $K$. That gives $1 + K\dfrac{1}{s^3 + 7s^2 + 10s} = 0$. What stands beside $K$ is your `num` and `den`.

**Trap:** forgetting the last 0 in `den`. MATLAB then reads $s^2 + 7s + 10$, and you get a neat drawing of the wrong loop.

## Common pitfalls
<!-- bite: 5e3829cb-064e-4045-9796-ba7201078c32 -->

1. **Counting poles and zeros to the left on the real axis.** The rule counts those to the *right*.
2. **Putting the centroid at the average of the poles only.** Subtract the zeros, and divide by $n - m$.
3. **Accepting every root of $dK/ds = 0$.** Only roots on the locus are breakaway points.
4. **Cancelling a right-half-plane pole.** It hides the instability; it doesn't remove it.
5. **Accepting a breakaway root with a negative gain.** Worked example 1's second root, $s = -3.786$, gives $K = -8.21$. Only roots on a locus segment at a positive gain count.
6. **Adding the zeros in the centroid.** The formula subtracts them: in worked example 3, $((0 - 1 - 2) - (-3))/2 = 0$, not $-3$. A sign slip here moves every asymptote the wrong way.

## Limits: what a hand sketch can and cannot promise
<!-- bite: 23157438-8c6a-41ac-906e-f61a323f0bb5 -->

- **The sketch is exact at its marked points, approximate between them.** The centroid, asymptotes, breakaway and crossings are computed exactly; the curve joining them is drawn smoothly and can be a little off in between. Compute a locus with a script, as the pictures here do, when the in-between shape matters.
- **The rules assume a rational loop.** A pure delay has no poles and zeros to count, so its locus cannot be sketched this way; [[control-theory/45-frequency-response-3|lesson 45]] handles delay in the frequency domain instead.
- **Positive feedback flips the rules.** Everything here is for the usual negative feedback; the complementary locus of [[control-theory/38-root-locus-3|lesson 38]] uses an even count and different asymptote angles.

## Check your understanding
<!-- bite: 98dc790b-8a68-4e01-accd-ac4377d27b29 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3b5d8e60" -->
   A designer adds a compensator zero at $s = -1.5$ to a loop. What happens to the root locus?

   - [x] It is pulled to the left, making the loop more stable
   - [ ] It is pushed to the right, making the loop less stable
   - [ ] Nothing changes; zeros don't affect the locus
   - [ ] It becomes symmetric about the imaginary axis

   <details><summary>Answer</summary>

   Adding a zero pulls the locus left. This is what a lead compensator uses.

   </details>

## Check your understanding: worked problems
<!-- bite: 902bd924-14f0-4605-ac85-a9e153513103 -->

Work each one out on paper first, then check.

1. <!-- q: exact id="7d4b8e30-ad51-4ece-a08f-520ab5280220" answer="-4" -->
   A loop has poles at $0, -1, -4, -9$ and one zero at $-2$. Where is the centroid of its asymptotes?

   <details><summary>Answer</summary>

   $\sigma_a = ((0 - 1 - 4 - 9) - (-2))/(4 - 1) = -12/3 = \mathbf{-4}$.

   </details>

2. <!-- q: exact id="da99ef3b-a826-4218-bac3-b3de9df3eac9" answer="-0.451" sigfigs="3" -->
   For $K/(s(s+1)(s+3))$, $K$ written from the characteristic equation is $-(s^3 + 4s^2 + 3s)$. Find the breakaway point on the segment between $0$ and $-1$.

   <details><summary>Answer</summary>

   $dK/ds = -(3s^2 + 8s + 3) = 0$ gives $s = -0.451$ and $s = -2.215$. Only $\mathbf{-0.451}$ is on that segment (at $K = 0.631$); the other root lies between $-1$ and $-3$, where the locus is not.

   </details>

3. <!-- q: exact id="5692d377-576b-4422-9a03-e9059d71cf8e" answer="-90" accept="-90|-90°" -->
   A loop has a zero at $-2$ and poles at $0$ and $-4$. At the point $s = -2 + 3j$, the zero angle is $90°$ and the pole angles are $123.69°$ and $56.31°$. What is the total in the angle condition, and is the point on the locus?

   <details><summary>Answer</summary>

   $90 - 123.69 - 56.31 = \mathbf{-90°}$, not $\pm 180°$, so the point is **not** on the locus and no gain puts a pole there.

   </details>

4. <!-- q: sketch id="9a750116-bd43-4fc4-8f2b-1084fae3e2c5" -->
   Sketch the root locus of $K(s+6)/(s(s+2)(s+4))$. Mark the poles, the zero, the centroid and the asymptotes, and say which branch ends at the zero.

   <details><summary>Answer</summary>

   ![Answer root locus with poles at 0, -2 and -4, a zero at -6, centroid at 0 and vertical asymptotes: one branch runs from -2 to the zero, the other two leave near the origin along the vertical asymptotes.](images/ct-w31-23-quiz-sketch.svg)

   What to check:
   - Centroid $((0 - 2 - 4) - (-6))/(3 - 1) = 0$, with $n - m = 2$ branches to infinity at $\pm 90°$.
   - Real-axis segments: between $0$ and $-2$ (one pole and zero-count to the right is odd) and between $-4$ and $-6$ (three to the right).
   - The branch starting at $-2$ runs left along the real axis and ends at the zero $-6$; the branches from $0$ and $-4$ meet near $-0.7$ and leave vertically.

   </details>

## Before moving on
<!-- bite: 0ab1c26a-bcbf-4429-8b2e-9c712f0ea165 -->

You can sketch a locus and read the response off it. **Next:** [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]], which adds the remaining sketching steps.

## Related
<!-- bite: 40a8491e-b188-48dc-9362-8986b92f04f2 -->

- Previous: [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]] — the six rules for drawing where the closed-loop poles go as the gain rises, used on one loop from start to finish.
- [[control-theory/64-pole-placement-1|64 — Pole Placement 1: State Feedback and Choosing Poles]]: putting every pole exactly where you want with state feedback.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 7a53d6cb-00c7-4d6b-a6bf-d5b7e80fa638 -->

**Level:** Intermediate. **Covers:** Four fresh loci worked by the rules, and what adding a zero or a pole does to the shape.

**Where it sits:** part 2 of 4 on root locus.

**Source:** `[reference]`, assembled from standard control texts. The locus is computed and drawn by `scripts/diagrams/control_theory.py`, which also checks the breakaway and crossing points.
