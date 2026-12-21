---
id: a33bab7b-38d1-466d-83d6-41d02373cec4
---

# Limit Cycles 2: Limit Cycles, Worked

**A limit cycle is an isolated closed path in the phase plane that nearby trajectories approach or leave.**

## Before you start
<!-- bite: cbcdd8fa-406c-4821-a7cd-4bea4a11a9f5 -->

You should have read [[control-theory/92-limit-cycles-1|92 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], which covered self-sustaining oscillations, and their three kinds. This lesson carries straight on from it.

## What a limit cycle is
<!-- bite: af31b6b2-c28f-4896-975e-c911258ed651 -->

Limit Cycles 1 named the three kinds of limit cycle in polar form. Can you find each kind from a fresh equation?

## Worked example 1: a stable cycle of radius 2
<!-- bite: e66f740a-08b2-4829-b370-f6eef53a1489 -->

In words first: inside the circle the flow grows, outside it shrinks — both sides are herded onto the ring.

**Formula.** Zeros of $g(r)$ (other than $r = 0$) are circular orbits; the sign of $g$ just inside and just outside decides the type. Period $= 2\pi/|\dot\theta|$.

**Knowns:** $\dot{r} = r(4 - r^2)$, $\dot\theta = 2$.

**Want:** the cycle radius, its type and its period; $\dot{r}$ at $r = 1$ and $r = 3 = ?$

## Worked example 1 continued: a stable cycle of radius 2
<!-- bite: f50fd6da-02c4-43ca-b167-b19a9ca004ce -->

**Put in the values:** $g(r) = 0$ at $r = \mathbf{2}$. Inside: $g(1) = 1 \times 3 = \mathbf{+3}$ (grows outwards). Outside: $g(3) = 3 \times (4 - 9) = \mathbf{-15}$ (shrinks inwards). Both sides approach: a **stable limit cycle**, period $2\pi/2 = \mathbf{3.14}$ s. Starts at $r = 0.5$ and $r = 3.5$ in the picture wind onto the same orange ring — the amplitude no longer remembers the start.

![Stable limit cycle of radius 2 with trajectories from radii 0.5 and 3.5 winding onto it.](images/ct-w33-54-we1-stable-r2.svg)

## Worked example 2: two cycles, one stable, one unstable
<!-- bite: 89c2f551-fab4-4f04-93ea-795a458a07a4 -->

In words first: a cubic in $r^2$ can herd trajectories onto one ring while a second ring throws them off in both directions.

**Formula.** Recipe as worked example 1, applied at each positive zero of $g$, with the sign read between the zeros.

**Knowns:** $\dot{r} = r(1 - r^2)(3 - r^2)$, $\dot\theta = 1$.

**Want:** both cycle radii, both types, from the signs at $r = 0.5, 1.2, 2 = ?$

## Worked example 2 continued: two cycles, one stable, one unstable
<!-- bite: c34ee246-3ae8-4684-88ac-29c91d5eba17 -->

**Put in the values:** zeros at $r = 1$ and $r = \mathbf{1.73}$. Signs: $g(0.5) > 0$, $g(1.2) < 0$, $g(2) > 0$. At $r = 1$: inside grows towards it, between-cycle shrinks back to it — **stable**. At $r = 1.73$: below it trajectories fall away down to $r = 1$, above it they run outwards — **unstable**. The picture's blue and purple trajectories both end on the green ring; the red ring keeps nothing.

![Two cycles of radii 1 and 1.73, the inner attracting and the outer repelling, with trajectories between them.](images/ct-w33-54-we2-two-cycles.svg)

## Worked example 3: the one-sided cycle
<!-- bite: 0d55fb0e-b20e-414f-885c-840154e287ea -->

In words first: squaring the bracket makes the flow point the same way on both sides — the ring catches travellers from outside only.

**Formula.** Recipe as before; a double zero of $g$ cannot change sign.

**Knowns:** $\dot{r} = -r(r^2 - 1)^2$, $\dot\theta = -2$.

**Want:** the cycle, its type from both sides, and its period $= ?$

## Worked example 3 continued: the one-sided cycle
<!-- bite: 5d80c21f-f614-41ef-8048-282f78bf508f -->

**Put in the values:** zero at $r = \mathbf{1}$, but $(r^2 - 1)^2 \ge 0$ makes $\dot{r} \le 0$ everywhere: outside, trajectories shrink **onto** the ring; inside, they shrink **away** from it towards the origin — the blue hook in the picture. **Semi-stable**, period $2\pi/2 = \mathbf{3.14}$ s. Check only one side of a cycle and you will misjudge exactly this case.

![Semi-stable cycle of radius 1 attracting from outside while the inside trajectory falls to the origin.](images/ct-w33-54-we3-semistable.svg)

## Runnable check: radii converge to the cycle
<!-- bite: 95dd60eb-fda5-4f32-9104-56b412cc30f6 -->

Worked example 1 stepped in polar coordinates from inside ($r_0 = 0.5$) and outside ($r_0 = 3.5$). Save as `polar_radius.py` and run `python3 polar_radius.py` from the folder containing it:

```python
import math
# Polar radius of WE1 (rdot = r(4-r^2)) from inside and outside, Euler steps.
for r0 in (0.5, 3.5):
    r, h = r0, 0.01
    out = []
    for step in range(701):
        if step % 200 == 0: out.append(f"{r:.2f}")
        r += h * r * (4 - r*r)
    print(f"r0={r0}: r at 0,2,4,6 s =", ", ".join(out))
```

You should see:

```text
r0=0.5: r at 0,2,4,6 s = 0.50, 2.00, 2.00, 2.00
r0=3.5: r at 0,2,4,6 s = 3.50, 2.00, 2.00, 2.00
```

Both radii sit at 2.00 long before the run ends — the picture, the sign test and the simulation agree that $r = 2$ is where motion settles.

## Common pitfalls
<!-- bite: a9efe6ba-ab88-4a37-aa67-3bfdcd9911a7 -->

1. **Calling a centre's orbits limit cycles.** A limit cycle must be isolated.
2. **Checking only one side.** Semi-stable cycles look stable from one side.
3. **Forgetting $\dot\theta$.** The period is $2\pi/|\dot\theta|$ when $\dot\theta$ is constant.
4. **Expecting limit cycles in linear systems.** Linear oscillations always come in a continuous family.

## Common pitfalls continued: sides and periods
<!-- bite: b87dc98d-f5fb-4b4a-8718-3be744a798af -->

5. **Reading the period off $r$ alone.** The orbit period is $2\pi/|\dot\theta|$ only when $\dot\theta$ is constant; if $\dot\theta$ varies with $r$ or $\theta$, integrate the angle too.
6. **Counting the origin as a cycle.** $r = 0$ is an equilibrium, not a closed orbit. The recipe's zeros must be at $r > 0$ with $\dot\theta \ne 0$.

## Limits: the polar recipe is a special form
<!-- bite: 0c574828-1e72-4226-9fb7-71a154ef14e8 -->

- **Separated polar form assumed.** The sign recipe needs $\dot{r} = g(r)$ with $\dot\theta$ constant (or at least non-zero). General systems need the tests of the next lesson, or numerical portraits.
- **Stability is local to the ring.** Neighbouring cycles and equilibria (worked example 2) bound the basin: "stable" here means nearby trajectories, nothing further.
- **$\dot\theta$ must not vanish on the orbit.** If the angular motion stops somewhere on the ring, the "orbit" is a chain of equilibria, not a periodic motion.

## Check your understanding: worked problems
<!-- bite: c6257a7f-7f59-43f2-b9de-3967d303f86d -->

Work each one out on paper first, then type your answer. Draw the last one on paper before opening its answer picture.

1. <!-- q: exact id="cd7d7825" answer="12.566" sigfigs="3" -->
   A circular limit cycle has $\dot\theta = 0.5$ rad/s. What is its period, in seconds?

   <details><summary>Answer</summary>

   $T = 2\pi/0.5 = \mathbf{12.57}$ s.

   </details>

2. <!-- q: mcq id="75918cf0" -->
   $\dot{r} = -r(r^2 - 4)$, $\dot\theta = 1$. What kind of limit cycle is $r = 2$?

   - [x] Stable
   - [ ] Unstable
   - [ ] Semi-stable
   - [ ] Not a limit cycle

   <details><summary>Answer</summary>

   At $r = 1$: $\dot{r} = -1 \times (1 - 4) = +3 > 0$ (grows towards 2). At $r = 3$: $\dot{r} = -3 \times 5 = -15 < 0$ (shrinks towards 2). Both sides approach: stable.

   </details>

3. <!-- q: mcq id="6dd0e349" -->
   $\dot{r} = r(r - 2)^2$, $\dot\theta = -1$. What kind of limit cycle is $r = 2$?

   - [ ] Stable
   - [ ] Unstable
   - [x] Semi-stable
   - [ ] Not a limit cycle

   <details><summary>Answer</summary>

   $\dot{r} \ge 0$ on both sides: inside, trajectories grow up to the ring; outside, they grow away from it. Attracting from one side only.

   </details>

4. <!-- q: sketch id="0e4c2e50" -->
   Sketch the portrait for $\dot{r} = r(9 - r^2)$, $\dot\theta = -1$, from starts at $r = 1$ and $r = 4.2$.

   <details><summary>Answer</summary>

   ![Sketch answer stable cycle of radius 3 with trajectories from radii 1 and 4.2 winding onto it.](images/ct-w33-54-sketch-answer.svg)

   What to check:

   - The cycle is the circle $r = 3$, drawn clockwise ($\dot\theta < 0$).
   - Inside: $g(1) = 8 > 0$, the start grows out to the ring. Outside: $g(4.2) < 0$, the start shrinks in.
   - Both end on the *same* ring — that recovery from both sides is stability.

   </details>

## Before moving on
<!-- bite: 1b056adb-6108-445b-a9f9-3fa226017db1 -->

You can say what a limit cycle is and classify one in polar form. **Next:** [[control-theory/94-limit-cycles-3|94 — Limit Cycles 3: Proving They Exist or Don't]], with tests that work without polar coordinates.

## Related
<!-- bite: afe58347-3aa0-4ee7-a247-4b9993f7ad66 -->
- Previous: [[control-theory/92-limit-cycles-1|92 — Limit Cycles 1: Stable, Unstable and Semi-Stable]] — self-sustaining oscillations, and their three kinds.


- [[control-theory/109-nonlinear-design-1|109 — Nonlinear Design 1: Describing Functions and Gain Scheduling]]: describing functions, an engineer's way to predict limit cycles in a loop.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 599f6fb9-6c9b-4cf3-b02f-358f8331f38a -->

**Level:** Advanced. **Covers:** A stable cycle of radius 2, two cycles of opposite kinds, and the one-sided cycle.

It carries three formula-first worked examples (a stable radius-2 cycle, two cycles classified by signs, and a semi-stable ring), each pictured, plus a runnable polar check and a pictured sketch question.

**Where it sits:** lesson 93 of 119, part 2 of 4 on limit cycles.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 35 to 41. Portraits computed in `scripts/diagrams/control_theory.py`.
