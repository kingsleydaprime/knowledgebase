---
id: 9579eacf-5a2f-44ca-a6b9-42888b9671b0
---

# Limit Cycles 3: Proving They Exist or Don't

**A flow that only ever shrinks can't go round in a loop, and a flow that is trapped with nowhere to rest has to.**

## Before you start
<!-- bite: 084d4790-7157-4fc9-a61c-f71dfb89c02f -->

Read these first, in this order:

1. [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]], for changing one input at a time, and for the gradient.
2. [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], for nodes, foci, saddles and centres.
3. [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], for the Jacobian.
4. [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], for closed orbits and limit cycles.

By the end of this lesson you can:

1. use Bendixson's criterion to show that a region has no closed orbit;
2. use the Poincaré–Bendixson theorem to show that a closed orbit exists;
3. check whether paths can leave a region, using $f \cdot \nabla V$;
4. use the index theorem to say which resting points a closed orbit must surround.

## What deciding limit cycles without solving is
<!-- bite: 488b77b3-6c11-4f17-9823-4f5c9fbd4ba9 -->

In [[control-theory/93-limit-cycles-1|lesson 93]], the systems were chosen to turn into neat rules for $r$ and $\theta$. Real systems are rarely that kind.

So you have built a circuit, and you want to know: will it start to oscillate by itself? You could try every starting point on a computer, but there is no end to starting points. It would be better to look at the equations and just know.

Three results let you do that:

1. **Bendixson's criterion** can tell you: there is no loop here.
2. **The Poincaré–Bendixson theorem** can tell you: there is a loop here.
3. **The index theorem** tells you what a loop must have inside it.

All three work only for systems with **two states**. On a flat page, a path can't cross itself, so it soon runs out of new places to go. With three states, a path can wander for ever without settling or repeating. That is called **chaos**.

## Think of it like this
<!-- bite: ac9eafb7-7378-4165-ac77-9a548f920910 -->

Picture a field with cars that can never stop unless they find a parking space.

**No loop.** Say every group of cars keeps getting squeezed closer together, everywhere in the field. Then no group can drive round and come back the same size as before. So there is no racetrack.

**A loop.** Now put a fence round the field that cars can enter but can't leave, and remove every parking space. The cars can't get out and they can't stop. In the end, they must go round and round.

**Where the picture stops working.** Real cars could drive about at random inside the fence. Paths on the phase plane can't, because they are not allowed to cross each other. And the fence only tells you that *some* loop is inside. It doesn't tell you where.

## Terms used in deciding limit cycles
<!-- bite: 8a6de848-8475-4454-a230-e94fbe0c7cd0 -->

1. **Flow**: This is the movement of all the states together, as if the phase plane were covered in moving water.
2. **Divergence**, $\nabla \cdot f$: This is a number at each point that says whether the flow is spreading out (positive) or squeezing together (negative).
3. **Simply connected region**: This is a region with no holes in it. A disc is one. A ring is not.
4. **Closed, bounded set**: This is a region that includes its own edge (closed) and doesn't go on for ever (bounded).
5. **Trapping region**: This is a closed, bounded set that no path can leave. It is the fence.
6. **Index**: This is a whole number that belongs to a resting point. It is $+1$ for a node, a focus or a centre, and $-1$ for a saddle.

## Divergence: is the flow spreading or squeezing?
<!-- bite: 2f62b533-7359-4571-bb70-f6b6a8a6b0a7 -->
Take $\dot{x}_1 = f_1(x_1, x_2)$ and $\dot{x}_2 = f_2(x_1, x_2)$. The divergence adds two slopes:

$$\nabla \cdot f = \frac{\partial f_1}{\partial x_1} + \frac{\partial f_2}{\partial x_2}$$

The first asks: as I move right, does the push to the right get stronger? The second asks: as I move up, does the push upwards get stronger? If yes, points are being pulled apart.

If the total is positive, the flow is spreading out there. If it is negative, the flow is squeezing in.

## Seeing three flows
<!-- bite: 9d8f3c80-4e79-48ac-8302-36a80aa6535f -->
![Three flows. Arrows pointing away from the middle spread out: divergence plus 2. Arrows going round only turn: divergence 0. Arrows pointing to the middle squeeze in: divergence minus 2.](images/ssg531-spread-squeeze.svg)

- **Left:** $f_1 = x_1$, $f_2 = x_2$. Divergence $= 1 + 1 = 2$. It spreads.
- **Middle:** $f_1 = x_2$, $f_2 = -x_1$. There is no $x_1$ in $f_1$ and no $x_2$ in $f_2$, so the divergence is $0 + 0 = 0$. It only turns.
- **Right:** $f_1 = -x_1$, $f_2 = -x_2$. Divergence $= -1 + (-1) = -2$. It squeezes.

## Bendixson's criterion: no limit cycles
<!-- bite: 9d952ca2-de2c-4cab-a75e-849b08bc39bf -->

If the flow is always squeezing, or always spreading, there is no loop:

> **Bendixson's criterion: if, in a simply connected region, the divergence $\nabla \cdot f$ is not zero over any part of the region with area, and does not change sign, then the region contains no closed orbit.**

I see you looking at that sentence twice. It's fine. Take it in pieces:

1. **Simply connected**: no holes in the region.
2. **Not zero over any part with area**: it may be zero at a point or along a line. It may not be zero over a whole patch.
3. **Does not change sign**: it is never positive in one place and negative in another.
4. **Contains no closed orbit**: so no limit cycle either.

**It only works one way.** If the test passes, there is no loop. If it fails, you have learned nothing: there may be a loop, or there may not. That is why it is called a **sufficient** condition.

## Bendixson's criterion: why it works
<!-- bite: 9f547ee7-87e1-404a-baf0-33585ba2e6c0 -->
Suppose there *is* a closed orbit $L$, with area $S$ inside it. We will run into trouble. (This way of proving is called **proof by contradiction**.)

On the orbit, the state moves by $dx_1 = f_1\,dt$ and $dx_2 = f_2\,dt$ in a tiny time $dt$. So on every tiny piece of it:

$$\begin{aligned}
f_2\,dx_1 - f_1\,dx_2 &= f_2(f_1\,dt) - f_1\,dx_2 &&\text{put } dx_1 \text{ in} \\
f_2\,dx_1 - f_1\,dx_2 &= f_2(f_1\,dt) - f_1(f_2\,dt) &&\text{put } dx_2 \text{ in} \\
f_2\,dx_1 - f_1\,dx_2 &= 0 &&\text{the two terms are the same}
\end{aligned}$$

Add up those zeros all the way round, and the total is 0:

$$\oint_L (f_2\,dx_1 - f_1\,dx_2) = 0$$

The sign $\oint_L$ means "add up once round $L$". Now we use **Green's theorem**. It says that this total round the edge has the same size as the total divergence over the area inside. So:

$$\iint_S \nabla \cdot f\,dA = 0$$

$\iint_S$ means "add up over the whole area $S$". But if the divergence is always negative, its total must be negative. If it is always positive, its total must be positive. Neither can be 0.

So the closed orbit can't exist.

## Seeing what divergence does
<!-- bite: 96a87b86-0fe7-4477-afdc-3744a38575b2 -->

Here is the same idea with your eyes. Take a small square of starting points, and let them all move for 2 seconds. The system is $\dot{x}_1 = x_2$, $\dot{x}_2 = -2x_1 - x_2$, whose divergence is $0 + (-1) = -1$ everywhere.

![A square patch of starting points with area 0.25. After 1 second it has moved, turned and shrunk to area 0.092. After 2 seconds its area is 0.034.](images/sweep-divergence-area.svg)

The patch moves and turns, and it shrinks: 0.25, then 0.092, then 0.034. Each second, about 0.37 of the area is left. That number is $e^{-1}$, and the $-1$ is the divergence.

A closed orbit would carry everything inside it round and back into the same loop, with the same area. If areas can only shrink, that is impossible.

## Bendixson: two examples
<!-- bite: e7bb7588-0bf3-4652-8050-c2d83438c907 -->

**Example 1: any linear system.** Take $\dot{x}_1 = ax_1 + bx_2$ and $\dot{x}_2 = cx_1 + dx_2$. **What we want:** $\nabla \cdot f = \ ?$

$$\begin{aligned}
\nabla \cdot f &= \frac{\partial f_1}{\partial x_1} + \frac{\partial f_2}{\partial x_2} &&\text{the formula} \\
\nabla \cdot f &= a + \frac{\partial f_2}{\partial x_2} &&\text{the slope of } ax_1 + bx_2 \text{ in } x_1 \\
\nabla \cdot f &= a + d &&\text{the slope of } cx_1 + dx_2 \text{ in } x_2
\end{aligned}$$

This number, $a + d$, is called the **trace** of the matrix. It is the same everywhere, so if it isn't 0, **there is no closed orbit**.

That agrees with [[control-theory/89-phase-plane-3|lesson 89]]. The only linear system with loops is the centre, and a centre needs $a + d = 0$ and a positive determinant.

**Example 2: a nonlinear system.** $g$ and $h$ can be any functions at all:

$$\dot{x}_1 = g(x_2) + 4x_1x_2^2, \qquad \dot{x}_2 = h(x_1) + 4x_1^2x_2$$

$$\begin{aligned}
\nabla \cdot f &= \frac{\partial f_1}{\partial x_1} + \frac{\partial f_2}{\partial x_2} &&\text{the formula} \\
\nabla \cdot f &= 4x_2^2 + \frac{\partial f_2}{\partial x_2} &&g(x_2) \text{ has no } x_1 \text{ in it} \\
\nabla \cdot f &= 4x_2^2 + 4x_1^2 &&h(x_1) \text{ has no } x_2 \text{ in it}
\end{aligned}$$

Squares are never negative, so this is positive everywhere except at the origin, which is only one point. So **there is no limit cycle anywhere on the plane**.

## Seeing the two examples
<!-- bite: 4f05e9f7-1eeb-4466-9472-41981db0dea3 -->

![Left: with a + d = 0 the purple path closes. With a + d = minus 0.4, the orange path from the same start spirals in. Right: the divergence 4 x1 squared + 4 x2 squared, shaded darker where it is bigger. It is 0 only at the origin.](images/sweep-bendixson-examples.svg)

On the left are two linear systems from the same start. With $a + d = 0$, the path closes (purple). With $a + d = -0.4$, it spirals in (orange), and Bendixson says it must never close.

On the right is the divergence of the second example. The darker the red, the bigger the number. It is 0 only at the dot in the middle, and positive everywhere else. The flow is always spreading, so no loop can fit.

## Poincaré–Bendixson: a limit cycle exists
<!-- bite: b096b1e0-042e-4cab-825a-eea16ee56c6c -->

Now the other side: how do you prove that a loop *is* there? You build the fence.

> **The Poincaré–Bendixson theorem: let $M$ be a closed, bounded region of the plane such that (1) $M$ contains no equilibrium, or only one, whose Jacobian has eigenvalues with positive real parts, and (2) every trajectory that starts in $M$ stays in $M$. Then $M$ contains a periodic solution.**

Two French-sounding names and a long sentence, and it is still just the field with the fence:

1. **Closed, bounded region $M$**: this is the field, with its fence.
2. **Condition 1**: there is nowhere to park. If there is one resting point, it must push everything away (an unstable node or an unstable focus).
3. **Condition 2**: nobody can leave.
4. **Periodic solution**: so somebody must be going round in a loop.

## Poincaré–Bendixson: why it is true
<!-- bite: c29a1ba0-78e6-40f6-ae97-b91a50365bc9 -->
On the plane, a path that is trapped must end up close to a resting point or close to a loop. There is no third choice, because paths can't cross: every trip round leaves less new space for the next one.

- **No resting point inside?** Then it can only be a loop.
- **One resting point, and it pushes everything away?** Cut a small disc out around it. What is left is a ring with no resting point in it, and nothing can leave the ring. So it must hold a loop.

This only works on a flat page. With three states, a path can pass over or under itself, so it never runs out of space.

## Checking that trajectories stay inside
<!-- bite: 5d43886f-9b9b-49e3-8dcc-4ab48660927c -->

Condition 2 needs a check at the fence. Make the fence a curve $V(x) = c$, such as the circle $x_1^2 + x_2^2 = c$. The gradient $\nabla V$ points straight out of it. Compare it with the flow $f$, using the **dot product**:

$$f \cdot \nabla V = \frac{\partial V}{\partial x_1}f_1 + \frac{\partial V}{\partial x_2}f_2$$

![Left, a disc. At its edge, the flow points in when the dot product is negative, along the edge when it is 0, and out when it is positive. Right, a ring: the outer edge pushes in and the inner edge pushes out, so the flow is trapped between them.](images/ssg531-in-or-out.svg)

- **Negative**: the flow points **in**.
- **Zero**: it runs **along** the fence.
- **Positive**: it points **out**. Someone can escape there.

## Checking a disc and a ring
<!-- bite: 2eefd786-cba1-4f6c-98c9-4e4876497ff7 -->
There are two kinds of field you will meet:

1. **A disc**, $V(x) \le c$. It traps paths if $f \cdot \nabla V \le 0$ all along the edge.
2. **A ring**, between an inner curve $W(x) = c_1$ and an outer curve $V(x) = c_2$. It traps paths if $f \cdot \nabla V \le 0$ on the outer curve and $f \cdot \nabla W \ge 0$ on the inner one. 

Why does the sign change for the inner curve? Because pointing out of the hole means pointing *into* the ring, and that is where we want the flow to go.

Use a disc when the resting point inside pushes everything away. Use a ring when you want to leave a resting point out completely: put it in the hole.

## Poincaré–Bendixson: worked
<!-- bite: 1f5835ad-4323-4920-9180-a2130a111b8b -->

**The system.** Write $r^2$ for $x_1^2 + x_2^2$:

$$\dot{x}_1 = x_1 + x_2 - x_1r^2, \qquad \dot{x}_2 = -2x_1 + x_2 - x_2r^2$$

**What we want:** a disc that traps every path, with only an unstable resting point inside.

**Step 1: find the resting points.** The origin is one, since both rules give 0 there. Is there another? At a resting point $\dot{x}_1 = \dot{x}_2 = 0$, so $x_1\dot{x}_2 - x_2\dot{x}_1$ must be 0 too.

$$\begin{aligned}
x_1\dot{x}_2 - x_2\dot{x}_1 &= x_1(-2x_1 + x_2 - x_2r^2) - x_2(x_1 + x_2 - x_1r^2) &&\text{put the rules in} \\
&= -2x_1^2 + x_1x_2 - x_1x_2r^2 - x_2(x_1 + x_2 - x_1r^2) &&\text{open the first bracket} \\
&= -2x_1^2 + x_1x_2 - x_1x_2r^2 - x_1x_2 - x_2^2 + x_1x_2r^2 &&\text{open the second bracket} \\
&= -2x_1^2 - x_1x_2r^2 - x_2^2 + x_1x_2r^2 &&\text{the } x_1x_2 \text{ terms cancel} \\
&= -2x_1^2 - x_2^2 &&\text{the } x_1x_2r^2 \text{ terms cancel}
\end{aligned}$$

That is 0 only when $x_1 = 0$ and $x_2 = 0$. So the origin is the only resting point.

**Step 2: what kind is it?** Near the origin the $r^2$ terms are tiny, so the Jacobian is $\begin{bmatrix}1 & 1 \\ -2 & 1\end{bmatrix}$. Then $a + d = 1 + 1 = 2$ and $ad - bc = (1)(1) - (1)(-2) = 1 + 2 = 3$.

$$\begin{aligned}
\lambda^2 - 2\lambda + 3 &= 0 &&\lambda^2 - (a + d)\lambda + (ad - bc) = 0 \\
\lambda &= \frac{2 \pm \sqrt{2^2 - 4(3)}}{2} &&\text{the quadratic formula} \\
\lambda &= \frac{2 \pm \sqrt{4 - 4(3)}}{2} &&\text{square} \\
\lambda &= \frac{2 \pm \sqrt{4 - 12}}{2} &&\text{multiply} \\
\lambda &= \frac{2 \pm \sqrt{-8}}{2} &&\text{subtract} \\
\lambda &= \frac{2 \pm 2\sqrt{2}\,j}{2} &&\text{since } \sqrt{8} = 2\sqrt{2} \\
\lambda &= \mathbf{1 \pm \sqrt{2}\,j} &&\text{divide by 2}
\end{aligned}$$

The real part is $+1$: an **unstable focus**. Condition 1 holds.

**Step 3: test the fence.** Try circles, $V = x_1^2 + x_2^2 = c$. Then $\frac{\partial V}{\partial x_1} = 2x_1$ and $\frac{\partial V}{\partial x_2} = 2x_2$.

$$\begin{aligned}
f \cdot \nabla V &= 2x_1f_1 + 2x_2f_2 &&\text{the formula} \\
&= 2x_1(x_1 + x_2 - x_1r^2) + 2x_2(-2x_1 + x_2 - x_2r^2) &&\text{put the rules in} \\
&= 2x_1^2 + 2x_1x_2 - 2x_1^2r^2 + 2x_2(-2x_1 + x_2 - x_2r^2) &&\text{open the first bracket} \\
&= 2x_1^2 + 2x_1x_2 - 2x_1^2r^2 - 4x_1x_2 + 2x_2^2 - 2x_2^2r^2 &&\text{open the second bracket} \\
&= 2x_1^2 - 2x_1x_2 - 2x_1^2r^2 + 2x_2^2 - 2x_2^2r^2 &&\text{collect the } x_1x_2 \text{ terms} \\
&= 2(x_1^2 + x_2^2) - 2x_1x_2 - 2x_1^2r^2 - 2x_2^2r^2 &&\text{take 2 out of the squares} \\
&= 2(x_1^2 + x_2^2) - 2x_1x_2 - 2r^2(x_1^2 + x_2^2) &&\text{take out } -2r^2 \\
&= 2c - 2x_1x_2 - 2c^2 &&\text{on the circle, } x_1^2 + x_2^2 = r^2 = c
\end{aligned}$$

**Step 4: deal with $-2x_1x_2$.** It changes as you go round, so find the most it can be. A square is never negative:

$$\begin{aligned}
(x_1 + x_2)^2 &\ge 0 &&\text{a square} \\
x_1^2 + 2x_1x_2 + x_2^2 &\ge 0 &&\text{open the bracket} \\
x_1^2 + x_2^2 &\ge -2x_1x_2 &&\text{subtract } 2x_1x_2 \text{ from both sides} \\
c &\ge -2x_1x_2 &&\text{since } x_1^2 + x_2^2 = c
\end{aligned}$$

So $-2x_1x_2$ is never more than $c$:

$$\begin{aligned}
f \cdot \nabla V &\le 2c + c - 2c^2 &&\text{put its biggest value in} \\
f \cdot \nabla V &\le 3c - 2c^2 &&\text{add}
\end{aligned}$$

**Step 5: choose $c$.** We need $3c - 2c^2 \le 0$. Before you read on, which $c$ would you pick?

$$\begin{aligned}
3c - 2c^2 &\le 0 &&\text{the flow must not point out} \\
3 - 2c &\le 0 &&\text{divide both sides by } c, \text{ which is positive} \\
3 &\le 2c &&\text{add } 2c \text{ to both sides} \\
\mathbf{1.5} &\le c &&\text{divide both sides by 2}
\end{aligned}$$

So take the disc $x_1^2 + x_2^2 \le 1.5$. No path can leave it, and condition 2 holds. **There is at least one periodic orbit inside it.**

## Seeing the trapped orbit
<!-- bite: 74ea39f7-7ea8-44c0-86f9-a3ff5127d9d3 -->

We never solved the system, but we said a loop is in there. Let a computer check.

![The dashed orange circle, x1 squared + x2 squared = 1.5, is the fence. The red dot in the middle is an unstable focus. A blue path from near the middle and purple paths from outside all wind onto the same black closed orbit.](images/ct-lc-poincare-bendixson.svg)

There it is, in black. The blue path starts near the middle and is pushed outwards. The purple paths start at the fence or near it and are pushed inwards. They meet on the loop.

Notice that the loop isn't a circle, and it isn't at the fence. The theorem promised a loop somewhere inside. Its shape and place are a job for the computer.

## The index theorem
<!-- bite: 55d81720-0caa-45b3-9c11-638bb1ca2f6d -->

What must a loop have inside it? Walk once round a resting point, anticlockwise, and watch the arrow of the flow as you go.

![Two walks, from stop 1 to stop 8. Round a node, the arrow turns once the same way as you: plus 1. Round a saddle, the arrow turns once the opposite way: minus 1.](images/ssg531-index-turns.svg)

> **The index of an isolated equilibrium is the number of full anticlockwise turns the vector $f(x)$ makes as you go once anticlockwise round a closed curve that surrounds only that equilibrium.**

- **Node, focus or centre: index $+1$.** The arrow turns the same way as you.
- **Saddle: index $-1$.** The arrow turns the opposite way. (From stop 1 to stop 3, it goes from pointing right to pointing down.) With index $k$, it turns through an angle of $2\pi k$.

## The index theorem: what a closed orbit must surround
<!-- bite: 9b9b79f6-d718-4169-9431-8fed938c8bae -->
Now walk round a closed orbit. The flow runs along the orbit, so the arrow turns exactly once with you. The total index inside must be $+1$.

> **Index theorem: a closed orbit must surround at least one equilibrium. If it surrounds $N$ nodes and foci and $S$ saddles, and none of them has an eigenvalue with a zero real part, then $N - S = 1$.**

Resting points with no zero real part are called **hyperbolic**. A centre isn't one, but its index is $+1$ too, so it is counted with the $N$.

![The system x1 dot = x2, x2 dot = x1 minus x1 cubed. A small orbit goes round one centre, so the count is 1. A big orbit goes round two centres and one saddle, so the count is 2 minus 1, which is also 1.](images/ssg531-index-count.svg)

## Using the index count
<!-- bite: 4b9e68d3-957f-4f7d-8c86-e0b0ad31f4b0 -->
The count $N - S$ tells you quickly what a closed orbit can and can't have inside it:

- One saddle alone: $0 - 1 = -1$. **Impossible.**
- Two nodes alone: $2 - 0 = 2$. **Impossible.**
- Two nodes and one saddle: $2 - 1 = 1$. **Possible.**

"Possible" doesn't mean the loop is there. It only means the count doesn't rule it out.

The most useful case is the simplest one. If a region has **no resting point** in it, no closed orbit fits inside that region, because a loop must surround at least one.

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

   $$\begin{aligned}
   \nabla \cdot f &= \frac{\partial f_1}{\partial x_1} + \frac{\partial f_2}{\partial x_2} &&\text{the formula} \\
   \nabla \cdot f &= -1 + (-1) &&x_2^2 \text{ has no } x_1, \text{ and } x_1^2 \text{ has no } x_2 \\
   \nabla \cdot f &= -2 &&\text{add}
   \end{aligned}$$

   It is negative everywhere, so there is no closed orbit.

   </details>

2. <!-- q: mcq id="e4a9d613" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -x_1 - x_2 + x_1^2x_2$, what does Bendixson say on the whole plane?

   - [ ] No closed orbit
   - [x] Nothing: the divergence $-1 + x_1^2$ changes sign
   - [ ] A limit cycle exists
   - [ ] The origin is unstable

   <details><summary>Answer</summary>

   There is no $x_1$ in $f_1$, so its slope is 0. The slope of $f_2$ in $x_2$ is $-1 + x_1^2$. So $\nabla \cdot f = -1 + x_1^2$.

   At $x_1 = 0$ that is $-1$, and at $x_1 = 2$ it is $+3$. It changes sign, so the test can't say anything about the whole plane. (Between $x_1 = -1$ and $x_1 = 1$ it is always negative, so no closed orbit fits inside that strip.)

   </details>

3. <!-- q: mcq id="1d8f5a42" -->
   Which linear system can have periodic solutions?

   - [ ] $A = \begin{bmatrix}1 & 2 \\ 3 & -4\end{bmatrix}$
   - [x] $A = \begin{bmatrix}2 & 5 \\ -1 & -2\end{bmatrix}$
   - [ ] $A = \begin{bmatrix}-1 & 0 \\ 0 & -1\end{bmatrix}$
   - [ ] $A = \begin{bmatrix}0 & 1 \\ 2 & 1\end{bmatrix}$

   <details><summary>Answer</summary>

   It needs $a + d = 0$ (Bendixson) and a positive determinant. The values of $a + d$, in order, are $-3$, $0$, $-2$ and $1$. Only the second one is 0. Its determinant:

   $$\begin{aligned}
   ad - bc &= (2)(-2) - (5)(-1) &&\text{put the values in} \\
   ad - bc &= -4 - (5)(-1) &&\text{multiply the first pair} \\
   ad - bc &= -4 + 5 &&\text{multiply the second pair} \\
   ad - bc &= 1 &&\text{add}
   \end{aligned}$$

   So $\lambda^2 + 1 = 0$ and $\lambda = \pm j$: a centre.

   </details>

4. <!-- q: exact id="7c0b3e95" answer="1" -->
   A periodic orbit surrounds two nodes and some saddles, all hyperbolic. How many saddles?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   N - S &= 1 &&\text{the index theorem} \\
   2 - S &= 1 &&\text{put } N = 2 \text{ in} \\
   2 &= 1 + S &&\text{add } S \text{ to both sides} \\
   S &= 1 &&\text{subtract 1 from both sides}
   \end{aligned}$$

   </details>

5. <!-- q: open id="a2f60d17" -->
   Take $\dot{x}_1 = x_1 + x_2 - x_1(x_1^2 + x_2^2)$, $\dot{x}_2 = -2x_1 + x_2 - x_2(x_1^2 + x_2^2)$ and $V = x_1^2 + x_2^2$. On the circle $V = 1.5$, $f \cdot \nabla V \le 0$. Why does that show that trajectories can't leave the disc inside it?

   <details><summary>Answer</summary>

   Model answer: $\nabla V$ points straight out of the circle, so $f \cdot \nabla V$ tells you how much of the flow points outwards. Where it is negative, the flow points in. Where it is zero, the flow runs along the circle. It is never positive, so the flow never points out, and no trajectory can cross the circle outwards.

   </details>

## Before moving on
<!-- bite: 9a884b9d-e647-4124-9d37-cba8afe9e1b5 -->

To show there is no loop, find the divergence and check that it keeps one sign. To show there is one, build a fence with nothing but an unstable resting point inside. To check a claim, count $N - S$.

**Done when** you can do the disc example without looking, and explain why a failed Bendixson test tells you nothing.

**Next:** [[control-theory/96-limit-cycles-4|96 — Limit Cycles 4: Existence Tests, Worked]], where you run each test on a new system.

## Related
<!-- bite: c9d87a98-13c9-46f7-8c17-68a641e9d053 -->

- Previous: [[control-theory/94-limit-cycles-2|94 — Limit Cycles 2: Limit Cycles, Worked]], where the rings are found from the polar form.
- [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]], with the Lorenz system, where three states allow chaos.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 4f0fece7-8651-44db-8288-80b65a72f5ff -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** proving that an oscillation exists, or can't exist, without solving anything.

**Where it sits:** lesson 95 of 122, part 3 of 4 on limit cycles. More worked examples are in part 4.

**Source:** F. Abdollahi, *Nonlinear Control*, lecture 2, slides 42 to 52. Pictures and numbers are checked in `scripts/diagrams/control_theory.py`, `control_sweep.py` and `control_ssg531.py`.
