---
id: 2d8d87fb-c60f-4f64-9128-56590bcd153b
---

# Limit Cycles 4: Existence Tests, Worked

**An existence test tells you whether a system can or cannot have a limit cycle, without solving it.**

## Before you start
<!-- bite: 655d4b91-6444-4948-8e1f-37a68a0ec210 -->

You should have read [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]], which covered proving an oscillation exists or can't exist, without solving anything. This lesson carries straight on from it.

## What an existence test is
<!-- bite: 01f3411a-9603-4b9c-933e-6d4a49470d67 -->

Limit Cycles 3 gave you Bendixson's test, trapping regions and the index theorem. Can you run each one on a fresh system?

## Worked example 1: Bendixson, passing and failing
<!-- bite: 6feb0e06-7b59-4e92-89f6-0a45ee8671ce -->

In words first: if the flow squeezes area everywhere, no loop can survive — it would have to return with its area intact.

**Formula.** $\nabla \cdot f$ constant in sign (and non-zero) on a simply connected region $\Rightarrow$ no closed orbit there. A sign change proves nothing either way.

**Knowns:** (a) $\dot{x}_1 = -x_1 + 0.5x_2$, $\dot{x}_2 = -0.5x_1 - x_2$ on the whole plane. (b) A flow with $\nabla \cdot f = -1 + 3x_1^2$.

**Want:** the verdict for each $= ?$

## Worked example 1 continued: Bendixson, passing and failing
<!-- bite: e8d05f50-e9a0-4472-931d-c257fbd25da7 -->

**Put in the values:** (a) $\nabla \cdot f = -1 - 1 = \mathbf{-2}$ everywhere: area shrinks like $e^{-2t}$, a closed orbit (constant area) is impossible — **no cycle anywhere**, and indeed both trajectories spiral into the origin. (b) $-1 + 3x_1^2$ is negative for $|x_1| < 0.577$ and positive beyond: the sign changes, so Bendixson is **silent** on the plane — though it still rules cycles out inside the strip $|x_1| < \mathbf{0.58}$ alone.

![Left panel flows into the origin with divergence minus 2 everywhere and right panel divergence parabola crossing zero at plus and minus 0.58.](images/ct-w33-55-we1-bendixson.svg)

## Worked example 2: a trapping disc proves a cycle
<!-- bite: 6ee5a1ae-9a7e-4bf5-bf77-9a9372de1c8f -->

In words first: fence the plane with a circle the flow cannot cross outwards, put an unstable focus inside, and something must go round for ever.

**Formula.** With $V = x_1^2 + x_2^2 = c$, trapped if $f \cdot \nabla V \le 0$ on $V = c$; Poincaré–Bendixson then needs no stable equilibrium inside.

**Knowns:** $\dot{x}_1 = 2x_1 + x_2 - x_1r^2$, $\dot{x}_2 = -x_1 + 2x_2 - x_2r^2$ where $r^2 = x_1^2 + x_2^2$.

**Want:** the trapping value of $c$, the origin's type, and the verdict $= ?$

## Worked example 2 continued: a trapping disc proves a cycle
<!-- bite: 3912e76f-0fdc-49c1-9ac6-1655b1feb277 -->

**Put in the values:** $f \cdot \nabla V = 2x_1f_1 + 2x_2f_2 = \mathbf{4c - 2c^2}$ on $V = c$ (the cross terms cancel), which is $\le 0$ for $c \ge \mathbf{2}$: the disc of radius $\sqrt{2}$ traps everything. At the origin the Jacobian $\begin{bmatrix}2 & 1\\-1 & 2\end{bmatrix}$ has eigenvalues $\mathbf{2 \pm j}$, an unstable focus — condition 1 holds, so Poincaré–Bendixson guarantees a periodic orbit inside. (In fact $\dot{r} = 2r - r^3$ here, so the cycle is exactly $r = \sqrt{2} = \mathbf{1.41}$ — the theorem promised existence; polar form names it.)

![Trapping circle of radius 1.41 around an unstable focus with trajectories winding onto the cycle inside.](images/ct-w33-55-we2-trapping.svg)

## Worked example 3: trace, determinant and the index count
<!-- bite: 53539166-6e55-44e2-ac5f-a474aeb1281e -->

In words first: for a linear system Bendixson plus the determinant test picks out centres — and the index count polices what any orbit may surround.

**Formula.** Periodic solutions need trace $0$ (Bendixson) and determinant $> 0$; eigenvalues $\pm j\sqrt{\det}$, period $2\pi/\sqrt{\det}$. Index: $N - S = 1$ inside a periodic orbit.

**Knowns:** $A = \begin{bmatrix}-1 & 4\\-1 & 1\end{bmatrix}$. Also: an orbit surrounds 3 nodes and, hypothetically, 2 saddles.

**Want:** eigenvalues and period for $A$; is the hypothetical orbit possible $= ?$

## Worked example 3 continued: trace, determinant and the index count
<!-- bite: 0a211757-0e28-4d05-901a-1d2b14ff3e1f -->

**Put in the values:** trace $= 0$, determinant $= -1 + 4 = \mathbf{3}$, so eigenvalues $\mathbf{\pm1.73j}$, period $2\pi/\sqrt{3} = \mathbf{3.63}$ s — a centre, the picture's ellipses. For the index: $N - S = 3 - 2 = 1$ — **exactly right**, so 3 nodes with 2 saddles *can* sit inside one periodic orbit. (Drop a saddle: $3 - 1 = 2 \ne 1$, impossible.)

![Closed elliptical orbits of a trace-zero centre with period 3.63 seconds around the origin.](images/ct-w33-55-we3-linear-centre.svg)

## Runnable check: where the trapping bound crosses zero
<!-- bite: 7bda96bc-8fdf-4e6a-86aa-860390d1f066 -->

Worked example 2's bound $4c - 2c^2$ tabulated against the circle value $c$. Save as `trapping_bound.py` and run `python3 trapping_bound.py` from the folder containing it:

```python
import math
# Trapping bound of WE2: f.grad V <= 4c - 2c^2 on V=c; find where it crosses 0.
for c in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
    print(f"c={c}: bound {4*c-2*c*c:+.2f} (negative means flow points in)")
print("cycle radius sqrt(2) =", round(math.sqrt(2), 3))
```

You should see:

```text
c=0.5: bound +1.50 (negative means flow points in)
c=1.0: bound +2.00 (negative means flow points in)
c=1.5: bound +1.50 (negative means flow points in)
c=2.0: bound +0.00 (negative means flow points in)
c=2.5: bound -2.50 (negative means flow points in)
c=3.0: bound -6.00 (negative means flow points in)
cycle radius sqrt(2) = 1.414
```

The bound turns negative at $c = 2$ — inside that circle the flow can only point inwards, which is the whole trapping argument in one column of numbers.

## Common pitfalls
<!-- bite: 5b809fc8-23fc-4052-935c-bd57d673d409 -->

1. **Using Bendixson in a region with a hole.** It needs a simply connected region.
2. **Reading a sign change of the divergence as proof of a cycle.** Bendixson then says nothing either way.
3. **Forgetting condition 1 of Poincaré–Bendixson.** A stable equilibrium inside the trapping region can swallow every trajectory.
4. **Using either theorem in three dimensions.** Neither holds there.

## Common pitfalls continued: holes and patches
<!-- bite: 0318d073-6eaf-4b0c-9047-3189c31fbe3e -->

5. **Applying Bendixson on an annulus.** A ring-shaped region has a hole, so Green's theorem picks up the inner boundary — the criterion needs simple connectedness (or the Dulac weighted version).
6. **A trapping disc around a stable equilibrium.** If a stable focus sits inside, trajectories settle there and condition 1 fails: trapping alone never proves a cycle.

## Limits: two dimensions, one-way implications
<!-- bite: 86444ead-0eef-4b04-87c7-cdcd9a4fb0e4 -->

- **Two states only.** In three dimensions a bounded trajectory can wander for ever without repeating (chaos, [[control-theory/103-lyapunov-stability-5|lesson 103]]) — neither theorem survives.
- **Sufficient, not necessary.** Bendixson ruling nothing out, or divergence changing sign, says nothing about existence. Non-existence proofs need the sign to hold; existence needs the trap *and* condition 1.
- **Existence is not location or stability.** Poincaré–Bendixson promises at least one periodic orbit inside the trap — worked example 2 then finds it at $r = 1.41$ by polar form, but the theorem alone gives neither its size nor its type.

## Check your understanding: worked problems
<!-- bite: b9d94edc-2f55-4eaf-a690-b97f71b1f057 -->

Work each one out on paper first, then type your answer. Draw the last one on paper before opening its answer picture.

1. <!-- q: mcq id="b6275186" -->
   What does Bendixson's criterion say about $\dot{x}_1 = 2x_1 + x_2^3$, $\dot{x}_2 = -3x_2 + x_1^3$?

   - [x] No closed orbit anywhere in the plane
   - [ ] A stable limit cycle exists
   - [ ] Nothing: the test is inconclusive
   - [ ] A periodic orbit surrounds the origin

   <details><summary>Answer</summary>

   $\nabla \cdot f = 2 - 3 = -1$, never zero and never changing sign, so there is no closed orbit.

   </details>

2. <!-- q: exact id="6e27ac5f" answer="2" -->
   On $V = c$ a system's flow satisfies $f \cdot \nabla V \le 6c - 3c^2$. For which smallest $c$ is the disc $\{V \le c\}$ trapping (bound $\le 0$)?

   <details><summary>Answer</summary>

   $6c - 3c^2 = 3c(2 - c) \le 0$ once $c \ge \mathbf{2}$.

   </details>

3. <!-- q: exact id="008f618c" answer="2" -->
   A periodic orbit surrounds 3 nodes/foci and some hyperbolic saddles. By the index theorem $N - S = 1$, how many saddles must there be?

   <details><summary>Answer</summary>

   $3 - S = 1$ gives $S = \mathbf{2}$.

   </details>

4. <!-- q: sketch id="26fddb47" -->
   For $\dot{x}_1 = 3x_1 + x_2 - x_1r^2$, $\dot{x}_2 = -x_1 + 3x_2 - x_2r^2$ ($r^2 = x_1^2 + x_2^2$), sketch the trapping circle and the guaranteed orbit, with $V = r^2$.

   <details><summary>Answer</summary>

   ![Sketch answer trapping circle of radius 1.73 with trajectories winding onto the cycle inside.](images/ct-w33-55-sketch-answer.svg)

   What to check:

   - $f \cdot \nabla V = 6c - 2c^2 \le 0$ for $c \ge 3$: the circle $r = \sqrt{3} = 1.73$ is the fence (draw it dashed).
   - The origin has Jacobian eigenvalues $3 \pm j$ — an unstable focus, so condition 1 holds and an orbit exists inside.
   - Trajectories from inside and outside wind onto the orange ring; the theorem guarantees *an* orbit, polar form ($\dot{r} = 3r - r^3$) puts it at $r = 1.73$.

   </details>

## Before moving on
<!-- bite: 720716da-4924-4809-a36d-820534adb626 -->

You can rule limit cycles out, prove one exists, and use the index theorem. That ends the phase plane. **Next:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]], which turns these existence tests into one concrete oscillator with relaxation jumps.

## Related
<!-- bite: 9ec1ea0d-5a8e-4060-b7bd-82b3de9e280c -->
- Previous: [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]] — proving an oscillation exists or can't exist, without solving anything.


- [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]]: the Lorenz system, where three states allow chaos.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: bf23e17f-6b12-415b-8dc0-980c999f369d -->

**Level:** Advanced. **Covers:** Bendixson passing and failing, a trapping disc that proves a cycle, and the index count.

It carries three formula-first worked examples (Bendixson passing and failing, a trapping disc built from scratch, and trace/determinant plus the index count), each pictured, plus a runnable trapping-bound check and a pictured sketch question.

**Where it sits:** lesson 96 of 122, part 4 of 4 on limit cycles, and the end of the phase-plane lessons.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 42 to 52. The trapping bound and the portrait are checked in `scripts/diagrams/control_theory.py`.
