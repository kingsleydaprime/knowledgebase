---
id: 9579eacf-5a2f-44ca-a6b9-42888b9671b0
---

# Limit Cycles 2: Proving They Exist or Don't

Lesson 87 built limit cycles in polar coordinates — how do you prove a cycle exists, or cannot exist, without that special form?

## Before you start
<!-- bite: 084d4790-7157-4fc9-a61c-f71dfb89c02f -->

You should have read [[control-theory/87-limit-cycles-1|87 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], and be able to take partial derivatives and a dot product with a gradient.

After this lesson you will be able to:

1. use Bendixson's criterion to show a region has no closed orbits;
2. use the Poincaré–Bendixson theorem, with a trapping region, to show a limit cycle exists;
3. check whether trajectories can leave a region using $f \cdot \nabla V$;
4. use the index theorem to say which equilibria a closed orbit must surround.

## What deciding limit cycles without solving is
<!-- bite: 488b77b3-6c11-4f17-9823-4f5c9fbd4ba9 -->

Lesson 87's examples were built to separate neatly in polar coordinates. Real systems rarely do. Is there an oscillation hiding in a circuit model, or isn't there? You'd like an answer without simulating every starting point. These three results give it. All three are **two-dimensional only**: in three or more states, trajectories can wander in bounded regions for ever without settling or repeating (chaos).

## Think of it like this
<!-- bite: ac9eafb7-7378-4165-ac77-9a548f920910 -->

To prove there's no racetrack in a field, show the ground slopes downhill everywhere in the same direction: you can't drive a loop that always goes downhill. To prove there *is* a racetrack, build a fence that cars can't drive out of and make sure there's nowhere to park inside: then they must end up driving round and round.

**Where the analogy stops working.** Bendixson's "slope" isn't height; it's the divergence of the vector field, whether the flow spreads out or squeezes together. And Poincaré–Bendixson only promises *some* closed orbit inside the fence, not where it is.

## Terms used in deciding limit cycles
<!-- bite: 8a6de848-8475-4454-a230-e94fbe0c7cd0 -->

1. **Divergence**: This is $\nabla \cdot f = \partial f_1/\partial x_1 + \partial f_2/\partial x_2$, the rate at which the flow spreads area out (positive) or squeezes it (negative) at a point.
2. **Simply connected region**: This is a region with no holes — any loop inside it can shrink to a point without leaving. Bendixson's criterion needs it.
3. **Trapping region**: This is a closed bounded set that no trajectory can leave, verified by showing $f \cdot \nabla V \le 0$ on its boundary for a suitable function $V$.
4. **Index of an equilibrium**: This is $+1$ for a node or focus and $-1$ for a saddle — the number of extra turns the vector makes around it. Inside any periodic orbit, nodes minus saddles equals 1.

## Bendixson's criterion: no limit cycles
<!-- bite: 9d952ca2-de2c-4cab-a75e-849b08bc39bf -->

For $\dot{x}_1 = f_1(x_1, x_2)$, $\dot{x}_2 = f_2(x_1, x_2)$, define the **divergence**

$$\nabla \cdot f = \frac{\partial f_1}{\partial x_1} + \frac{\partial f_2}{\partial x_2}$$

**Bendixson's criterion**: in a **simply connected** region $\Omega$ (one with no holes), if $\nabla \cdot f$ doesn't change sign and isn't zero over any patch, then $\Omega$ contains **no closed orbit**. It's a *sufficient* condition for non-existence: if it fails, you've learned nothing.

The proof, by contradiction: along any trajectory $dx_2/dx_1 = f_2/f_1$, so $f_2\,dx_1 - f_1\,dx_2 = 0$, and the integral of that around a closed orbit $L$ is zero. Green's theorem turns it into the integral of $\nabla \cdot f$ over the area $S$ inside $L$, which must therefore be zero too. That's only possible if $\nabla \cdot f$ is zero there or changes sign, which contradicts the assumption.

## Seeing what divergence does
<!-- bite: 96a87b86-0fe7-4477-afdc-3744a38575b2 -->

![A square patch of starts, area 0.25, flowed forward under x1 dot = x2, x2 dot = -2x1 - x2, whose divergence is -1 everywhere. After 1 s the area is 0.092 (e^-1 of the start), after 2 s 0.034 (e^-2).](images/sweep-divergence-area.svg)

What the divergence measures, seen directly. Take a small square of starting points (blue, area 0.25) and let every point move under a system whose divergence is $-1$ everywhere. After 1 s the patch has turned and squashed to area 0.092. After 2 s it's down to 0.034. Each second the area shrinks by a factor of $e^{-1}$.

A closed orbit would carry the region inside it round and back to itself, with the same area. If the divergence never changes sign, areas only ever shrink (or only ever grow), so that can't happen. That's Bendixson's argument.

## Bendixson: two examples
<!-- bite: e7bb7588-0bf3-4652-8050-c2d83438c907 -->

**Linear systems.** For $\dot{x} = Ax$, $\nabla \cdot f = a_{11} + a_{22}$, the trace of $A$. If the trace isn't zero, there's no periodic solution. That agrees with lesson 85: a centre needs eigenvalues $\pm j\beta$, which needs trace zero and positive determinant.

**A nonlinear one:**

$$\dot{x}_1 = g(x_2) + 4x_1x_2^2, \qquad \dot{x}_2 = h(x_1) + 4x_1^2x_2$$

Whatever $g$ and $h$ are, $\nabla \cdot f = 4x_2^2 + 4x_1^2 > 0$ everywhere except the origin. So there is **no limit cycle anywhere in the plane**.

## Seeing the two examples
<!-- bite: 4f05e9f7-1eeb-4466-9472-41981db0dea3 -->

![Left: with trace 0 the orbit closes; with trace -0.4 the same start spirals in, so there is no periodic solution. Right: the divergence 4x1² + 4x2² of the nonlinear example, shaded; zero only at the origin and positive everywhere else.](images/sweep-bendixson-examples.svg)

On the left are the linear cases from the same start. With trace 0 (purple) the orbit closes. With trace $-0.4$ (orange) the divergence is $-0.4$ everywhere and the state spirals in, as Bendixson says it must.

On the right is the nonlinear example's divergence, $4x_1^2 + 4x_2^2$, shaded more darkly where it is smaller. It is zero only at the single point at the origin and positive everywhere else. Whatever $g$ and $h$ are, no closed orbit can fit anywhere.

## Poincaré–Bendixson: a limit cycle exists
<!-- bite: b096b1e0-042e-4cab-825a-eea16ee56c6c -->

**The theorem**: suppose there's a closed, bounded set $M$ such that

1. $M$ contains **no equilibrium**, or contains only **one**, whose Jacobian has eigenvalues with positive real parts (an unstable node or focus); and
2. **every trajectory starting in $M$ stays in $M$** for all future time.

Then $M$ contains a **periodic solution**.

The idea: in the plane, a trajectory trapped in a bounded region must end up approaching either an equilibrium or a closed orbit. If there's no equilibrium to approach (or only one that pushes everything away), cut out a small disc around that unstable point, and what's left must hold a closed orbit.

## Checking that trajectories stay inside
<!-- bite: 5d43886f-9b9b-49e3-8dcc-4ab48660927c -->

How do you show condition 2? Take a smooth function $V(x)$ and the curve $V(x) = c$. At a point on that curve, the flow points:

1. **inward** if $f \cdot \nabla V < 0$;
2. **outward** if $f \cdot \nabla V > 0$;
3. **along the curve** if $f \cdot \nabla V = 0$.

Here $f \cdot \nabla V = \dfrac{\partial V}{\partial x_1}f_1 + \dfrac{\partial V}{\partial x_2}f_2$. Trajectories can only leave through a point where the flow points outward. So:

1. For a region $M = \{V(x) \le c\}$, trajectories are trapped if $f \cdot \nabla V \le 0$ all along $V = c$.
2. For a ring-shaped region $M = \{W(x) \ge c_1 \text{ and } V(x) \le c_2\}$, they're trapped if $f \cdot \nabla V \le 0$ on the outer curve and $f \cdot \nabla W \ge 0$ on the inner one.

## Poincaré–Bendixson: worked
<!-- bite: 1f5835ad-4323-4920-9180-a2130a111b8b -->

An example:

$$\dot{x}_1 = x_1 + x_2 - x_1(x_1^2 + x_2^2), \qquad \dot{x}_2 = -2x_1 + x_2 - x_2(x_1^2 + x_2^2)$$

1. **The only equilibrium** is the origin. Its Jacobian is $\begin{bmatrix}1 & 1 \\ -2 & 1\end{bmatrix}$, eigenvalues $1 \pm j\sqrt2$: an **unstable focus**. Condition 1 holds.
2. **Take $V = x_1^2 + x_2^2$**, circles $V = c$. Then

$$f \cdot \nabla V = 2(x_1^2 + x_2^2) - 2(x_1^2 + x_2^2)^2 - 2x_1x_2 \le 3c - 2c^2$$

using $|2x_1x_2| \le x_1^2 + x_2^2$. Predict: for which $c$ is that $\le 0$?

For $c \ge 1.5$, the right side is $\le 0$, so trajectories can't leave the disc $V \le 1.5$. Condition 2 holds, and **there's at least one periodic orbit** inside it.

## Seeing the trapped orbit
<!-- bite: 74ea39f7-7ea8-44c0-86f9-a3ff5127d9d3 -->

Here are the trapping circle and the orbit inside it.

![The worked Poincaré–Bendixson example: the dashed circle x1 squared plus x2 squared = 1.5 traps every trajectory, the origin is an unstable focus, and trajectories from just outside the origin and from the circle both wind onto a closed orbit between them.](images/ct-lc-poincare-bendixson.svg)

## The index theorem
<!-- bite: 55d81720-0caa-45b3-9c11-638bb1ca2f6d -->

One more tool, about what a closed orbit must surround. Walk counter-clockwise around a simple closed curve $C$ that passes through no equilibrium, and watch the direction of the arrow $f(x)$. When you get back to the start it has turned through $2\pi k$ for some whole number $k$. If $C$ encircles a single isolated equilibrium, $k$ is that equilibrium's **index**:

1. **Node or focus**: index $+1$.
2. **Saddle**: index $-1$.

The consequence: **inside any periodic orbit there's at least one equilibrium.** If the equilibria inside are all hyperbolic (no eigenvalues on the imaginary axis), with $N$ nodes and foci and $S$ saddles, then

$$N - S = 1$$

So a closed orbit can't surround just a saddle, or two nodes alone; it could surround two nodes and one saddle.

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

- **Two states only.** In three dimensions a bounded trajectory can wander for ever without repeating (chaos, lesson 92) — neither theorem survives.
- **Sufficient, not necessary.** Bendixson ruling nothing out, or divergence changing sign, says nothing about existence. Non-existence proofs need the sign to hold; existence needs the trap *and* condition 1.
- **Existence is not location or stability.** Poincaré–Bendixson promises at least one periodic orbit inside the trap — worked example 2 then finds it at $r = 1.41$ by polar form, but the theorem alone gives neither its size nor its type.

## Check your understanding
<!-- bite: e9da66e9-efb5-4378-8d91-44b500f2ac35 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b2e7c08" -->
   What does Bendixson's criterion say about $\dot{x}_1 = -x_1 + x_2^2$, $\dot{x}_2 = -x_2 + x_1^2$?

   - [x] No closed orbit anywhere in the plane
   - [ ] There's a stable limit cycle
   - [ ] Nothing: the test is inconclusive
   - [ ] There's an unstable limit cycle

   <details><summary>Answer</summary>

   $\nabla \cdot f = -1 - 1 = -2$, never zero and never changing sign, so there's no closed orbit.

   </details>

2. <!-- q: mcq id="e4a9d613" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -x_1 - x_2 + x_1^2x_2$, what does Bendixson say on the whole plane?

   - [ ] No closed orbit
   - [x] Nothing: the divergence $-1 + x_1^2$ changes sign
   - [ ] A limit cycle exists
   - [ ] The origin is unstable

   <details><summary>Answer</summary>

   $\nabla \cdot f = 0 + (-1 + x_1^2)$, negative for $|x_1| < 1$ and positive beyond, so the test can't rule a cycle out. (It does rule one out inside the strip $|x_1| < 1$.)

   </details>

3. <!-- q: mcq id="1d8f5a42" -->
   Which linear system can have periodic solutions?

   - [ ] $A = \begin{bmatrix}1 & 2 \\ 3 & -4\end{bmatrix}$
   - [x] $A = \begin{bmatrix}2 & 5 \\ -1 & -2\end{bmatrix}$
   - [ ] $A = \begin{bmatrix}-1 & 0 \\ 0 & -1\end{bmatrix}$
   - [ ] $A = \begin{bmatrix}0 & 1 \\ 2 & 1\end{bmatrix}$

   <details><summary>Answer</summary>

   It needs trace 0 (Bendixson) and positive determinant. $\begin{bmatrix}2 & 5 \\ -1 & -2\end{bmatrix}$ has trace 0 and determinant $-4 + 5 = 1$, so eigenvalues $\pm j$: a centre.

   </details>

4. <!-- q: exact id="7c0b3e95" answer="1" -->
   A periodic orbit surrounds two nodes and some saddles, all hyperbolic. How many saddles?

   <details><summary>Answer</summary>

   $N - S = 1$ with $N = 2$, so $S = 1$.

   </details>

5. <!-- q: open id="a2f60d17" -->
   For the worked example, why does $f \cdot \nabla V \le 0$ on the circle $x_1^2 + x_2^2 = 1.5$ show that trajectories can't leave the disc inside it?

   <details><summary>Answer</summary>

   $\nabla V$ points straight outwards from the circle, so $f \cdot \nabla V$ is the outward part of the flow. Where it's negative the flow points in, and where it's zero it runs along the circle. Nowhere does it point out, so no trajectory can cross the circle outwards.

   </details>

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
<!-- bite: 9a884b9d-e647-4124-9d37-cba8afe9e1b5 -->

You can rule limit cycles out, prove one exists, and use the index theorem. That ends the phase plane. **Next:** [[control-theory/89-lienards-equation-and-relaxation-oscillations|89 — Liénard's Equation and Relaxation Oscillations]], which turns these existence tests into one concrete oscillator with relaxation jumps.

## Related
<!-- bite: c9d87a98-13c9-46f7-8c17-68a641e9d053 -->
- Previous: [[control-theory/87-limit-cycles-1|87 — Limit Cycles 1: Stable, Unstable and Semi-Stable]] — its polar recipe is replaced here by tests that need no special form.


- [[control-theory/92-lyapunov-stability-3|92 — Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time]]: the Lorenz system, where three states allow chaos.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 4f0fece7-8651-44db-8288-80b65a72f5ff -->

**Level:** Advanced. **Covers:** divergence and Bendixson's criterion with its proof, the Poincaré–Bendixson theorem, trapping regions with $f \cdot \nabla V$, the lecture's worked example, and the index theorem.

It carries three formula-first worked examples (Bendixson passing and failing, a trapping disc built from scratch, and trace/determinant plus the index count), each pictured, plus a runnable trapping-bound check and a pictured sketch question.

**Where it sits:** lesson 88 of 105, part 2 of 2 on limit cycles, and the end of the phase-plane lessons.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2, slides 42 to 52. The trapping bound and the portrait are checked in `scripts/diagrams/control_theory.py`.
