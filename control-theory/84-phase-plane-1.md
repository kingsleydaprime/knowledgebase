---
id: 5ee990b8-721b-419b-90ec-8f338584f9c8
---

# Phase Plane 1: Trajectories, Vector Fields and Isoclines

Lesson 83 said stability for nonlinear systems is local — how do you see every motion of a two-state system in one picture?

## Before you start
<!-- bite: 9a64570d-0b98-4b4a-9534-a5da2400c698 -->

You should have read [[control-theory/83-nonlinear-systems|83 — Nonlinear Systems]], and remember the state plane picture of the suspension from [[control-theory/55-state-space-1|55 — State Space 1: States and the State Equation]].

After this lesson you will be able to:

1. define the phase plane, a trajectory and a phase portrait;
2. draw a vector field by hand and use it to follow a trajectory;
3. construct a phase portrait with the isocline method;
4. read stability and oscillation off a phase portrait, and say the method's main limit.

## What phase plane analysis is
<!-- bite: 73dfd3cb-55fe-4e71-804f-3a08301ce38b -->

**Phase plane analysis** is a graphical method for second-order systems. You draw the motion for many starting points, look at the shapes, and read off stability and other behaviour. Henri Poincaré developed it in the 19th century.

It applies to an **autonomous** second-order system, one whose equations don't depend on time directly:

$$\dot{x}_1 = f_1(x_1, x_2), \qquad \dot{x}_2 = f_2(x_1, x_2)$$

## Seeing the two views
<!-- bite: efba078d-5dde-4f3c-812c-87cfb9a5f777 -->

![The damped pendulum released from 2 rad. Left: angle x1 and speed x2 against time. Right: the same motion as one curve in the phase plane, x2 against x1, spiralling into the origin.](images/sweep-two-views.svg)

One motion, drawn two ways: the damped pendulum released from 2 rad. On the left are the usual time plots, angle and speed each against time. On the right the time axis is gone, and the speed is plotted against the angle. The whole motion becomes one curve, spiralling into the origin as the swings die.

That curve is a phase-plane trajectory. Because it doesn't need a time axis, many starts fit on one picture, and the shapes show the behaviour.

## Why use the phase plane
<!-- bite: b6ad593c-4980-4a63-8804-2804fbb83f93 -->

Why it's worth learning:

1. With two states, every solution is a **curve in a plane**, so behaviour is easy to see.
2. You can study a nonlinear system **without solving its equations**.
3. It works for **hard** nonlinearities (saturation, friction), not just smooth ones.
4. Many real systems are well approximated by second-order ones.

Its one big limit: **it only works for two states.** Three or more get geometrically messy.

## Think of it like this
<!-- bite: eda58b75-25eb-4136-9f95-cd24f5bb2ccc -->

Imagine a marble rolling on a tilted, bumpy tray, seen from above. Wherever you drop it, it rolls along a path decided by the tray's slopes. Draw the paths from dozens of drop points and you see the whole tray's personality at once: the dips where marbles settle, the ridges they roll away from, the rings they circle for ever.

**Where the analogy stops working.** A real marble's path depends on the tray's height. A phase plane's arrows come straight from the equations, and one of the two axes is a *speed*, not a position, so "rolling downhill" isn't quite what's happening.

## Terms used in the phase plane
<!-- bite: 647c9711-eb4a-4f0d-a2a2-1a78eacee05c -->

1. **Phase plane**: This is also known as the **state plane**. It is the plane with $x_1$ on one axis and $x_2$ on the other.
2. **Trajectory**: This is also known as an **orbit**. It is the curve traced in the phase plane by the solution starting at a given point $x_0$, for all later time.
3. **Phase portrait**: This is the family of trajectories for many different starting points, drawn together.
4. **Vector field**: This is the arrow $f(x) = (f_1, f_2)$ attached to every point, showing which way and how fast the state moves from there.

## More terms used in the phase plane
<!-- bite: a2b5812c-2829-4e6c-8cac-129664272d5b -->

5. **Isocline**: This is a curve along which every trajectory crosses with the same slope $\alpha$, given by $f_2 = \alpha f_1$. The short segments drawn on it carry the slope; the curve itself does not.
6. **Equilibrium point**: This is a point where both arrows vanish, $f_1 = f_2 = 0$ — the signatures the portraits in this lesson are read around.

## The vector field
<!-- bite: 0acf2d32-9250-463d-9917-b0d9c8674b86 -->

At each point $x = (x_1, x_2)$, the equations give a velocity $f(x) = (f_1(x), f_2(x))$. Draw it as a small arrow there. Do this at enough points and you get a **vector field diagram**.

A tiny example: for $f(x) = (2x_1^2,\ x_2)$, at the point $(1, 1)$ the arrow is $(2, 1)$, so a step of one unit along it takes you to $(1, 1) + (2, 1) = (3, 2)$.

The key fact: the arrow at a point is **tangent to the trajectory through that point**, because the trajectory's slope is

$$\frac{dx_2}{dx_1} = \frac{f_2}{f_1}$$

So from any starting point, follow the arrows and you trace the trajectory.

## The pendulum's vector field
<!-- bite: 925e70fc-e45d-44da-b18a-d78ba8151048 -->

Back to the frictionless pendulum, $\dot{x}_1 = x_2$, $\dot{x}_2 = -10\sin x_1$. Predict before looking: what do the trajectories look like near hanging straight down?

![The vector field of the frictionless pendulum, x1 dot = x2, x2 dot = minus 10 sin x1, for angles from minus 2 pi to 2 pi. Arrows circle the points (0, 0) and (plus or minus 2 pi, 0), where the pendulum hangs down; trajectories drawn through them are closed loops. Near (plus or minus pi, 0), where it balances upright, arrows come in along one direction and leave along another. A wavy trajectory along the top and bottom shows the pendulum going over the top.](images/ct-pp-vector-field.svg)

Around hanging down, the trajectories are **closed loops**: the pendulum swings back and forth for ever. Near upright, the arrows come in one way and leave another: it's unstable. And far up or down, wavy curves show the pendulum whirling over the top, round and round.

## The isocline method
<!-- bite: 03e37092-791e-4db5-a880-8b7eb51c486d -->

Drawing arrows everywhere by hand is slow. The **isocline** method (Greek for "same slope") is a shortcut. An isocline is a curve along which every trajectory crosses with the **same slope** $\alpha$:

$$S(x) = \frac{f_2(x_1, x_2)}{f_1(x_1, x_2)} = \alpha \quad\Longleftrightarrow\quad f_2(x_1, x_2) = \alpha f_1(x_1, x_2)$$

The algorithm:

1. Plot the curve $S(x) = \alpha$ in the phase plane.
2. Along it, draw short line segments with slope $\alpha$. Their direction (which way along the segment) follows the signs of $f_1$ and $f_2$ there.
3. Repeat for enough values of $\alpha$ that the plane is full of isoclines.
4. From a starting point, sketch the trajectory crossing each isocline at its slope.

One thing is lost: **time is eliminated.** Isoclines give the shape of trajectories, not when the state is where, so you read stability and oscillation from them, not $x_1(t)$ itself.

## Isoclines of the pendulum
<!-- bite: 34535fdb-be45-4bc7-bc06-d871c552ef58 -->

Take the frictionless pendulum with $g/L = 1$: $\dot{x}_1 = x_2$, $\dot{x}_2 = -\sin x_1$. The slope is $S = -\sin x_1/x_2$, so the isocline for slope $c$ is

$$x_2 = -\frac{1}{c}\sin x_1$$

Every isocline is a sine wave, scaled by $-1/c$. On the $c = 0$ isocline ($x_1 = 0, \pm\pi$) trajectories cross flat; on the $c = \infty$ one ($x_2 = 0$) they cross vertically.

## Seeing the isoclines
<!-- bite: 8f71af63-fc65-4891-98cd-cd334ea549fb -->

Here are six isoclines with their slope marks, and the trajectory that crosses them.

![Isoclines of the frictionless pendulum, x2 = minus sin(x1) over c, for slopes c of minus 2, minus 1, minus 0.5, 0.5, 1 and 2, each marked with short line segments at its slope. The trajectory starting at (pi over 2, 0) crosses each isocline at that slope and closes on itself, an oval through (plus or minus pi over 2, 0) and (0, plus or minus 1.41).](images/ct-pp-isoclines.svg)

The trajectory from $x_0 = (\pi/2, 0)$, the pendulum let go from horizontal, closes on itself. **A closed trajectory means it oscillates for ever**: the frictionless pendulum is only marginally stable.

## Adding friction
<!-- bite: 0a590a13-104c-42dd-a436-b52855206c7e -->

Now add friction: $\dot{x}_2 = -0.5x_2 - \sin x_1$. The isoclines become

$$S = \frac{-0.5x_2 - \sin x_1}{x_2} = c \quad\Longrightarrow\quad x_2 = -\frac{\sin x_1}{0.5 + c}$$

The same sine-wave shapes, with different slopes attached. And now the trajectory from $(\pi/2, 0)$ no longer closes: it **spirals inwards** to the origin, each swing smaller than the last.

## The spiral with friction
<!-- bite: d11490aa-14fe-4e02-84eb-83eaa1b242cb -->

Here is that trajectory, from the same starting point.

![The pendulum with friction, x2 dot = minus 0.5 x2 minus sin x1, started from (pi over 2, 0): the trajectory spirals clockwise into the origin, crossing the x1 axis at smaller and smaller angles each half-swing.](images/ct-pp-friction.svg)

That's asymptotic stability, read straight from the picture. Lesson 85 names the shapes properly: a closed loop around a point is a **centre**, a spiral inwards a **stable focus**.

## Worked example 1: one arrow, read properly
<!-- bite: 5ecb17a4-293d-4fa0-88db-ed294c342f05 -->

In words first: the vector at a point is the direction and speed of every trajectory through that point.

**Formula.** Arrow $= (f_1, f_2)$ at the point; trajectory slope $= f_2/f_1$ there.

**Knowns:** $\dot{x}_1 = x_1x_2$, $\dot{x}_2 = -x_1^2 + x_2$, at the point $(2, 1)$.

**Want:** the arrow, its slope, and where a unit step along it lands $= ?$

## Worked example 1 continued: one arrow, read properly
<!-- bite: 7f09e29b-538f-4028-9d2e-44842180463d -->

**Put in the values:** $f_1 = 2 \times 1 = 2$; $f_2 = -4 + 1 = -3$. The arrow is $\mathbf{(2, -3)}$ with slope $-3/2 = \mathbf{-1.5}$, and one unit step from $(2,1)$ lands at $\mathbf{(4, -2)}$. Every nearby trajectory crosses $(2,1)$ heading down-right at that slope — the field *is* the family of trajectories, sampled.

![Vector field arrows with the highlighted arrow at (2,1) pointing along (2, minus 3) with slope minus 1.5.](images/ct-w33-51-we1-vector-point.svg)

## Worked example 2: isoclines for a damped oscillator
<!-- bite: 3c013e10-cea0-469e-9334-0010433bf240 -->

In words first: instead of arrows everywhere, draw curves of constant slope and sketch across them.

**Formula.** Isocline for slope $c$: $f_2 = cf_1$, here $-4x_1 - 2x_2 = cx_2$, i.e. $x_2 = -4x_1/(c+2)$.

**Knowns:** $\dot{x}_1 = x_2$, $\dot{x}_2 = -4x_1 - 2x_2$; slopes $c = -1, 0, 1, 2$.

**Want:** the four isocline lines, and the portrait they build from $(3, 0) = ?$

## Worked example 2 continued: isoclines for a damped oscillator
<!-- bite: 360ce16f-af51-4d4f-9ca1-2907e55c5602 -->

**Put in the values:** the lines through the origin have slopes $-4/(c+2)$: $\mathbf{-4, -2, -1.33, -1}$ for $c = -1, 0, 1, 2$. Marking slope segments on each (direction from the signs of $f_1, f_2$) and sketching across them from $(3, 0)$ gives the black curve: it crosses every isocline at its own slope and spirals into the origin. Time never appears — shapes only, which is the method's bargain.

![Isocline lines for slopes from the damped oscillator with the black trajectory from (3,0) crossing each at its slope into the origin.](images/ct-w33-51-we2-isoclines.svg)

## Worked example 3: a trajectory from computed points
<!-- bite: d876557c-e5c3-4a30-a8b1-50b75ef57530 -->

In words first: when hand-stepping is slow, integrate numerically and plot the same curve the arrows promised.

**Formula.** RK4 steps on $(\dot{x}_1, \dot{x}_2)$ (the runnable check), plotted as $(x_1, x_2)$ pairs.

**Knowns:** damped pendulum $\dot{x}_2 = -4\sin x_1 - 0.4x_2$ ($g/L = 4$), start $(2, 0)$.

**Want:** the trajectory and its end behaviour $= ?$

## Worked example 3 continued: a trajectory from computed points
<!-- bite: a474cb79-c966-429e-8580-1f4388b80ee8 -->

**Put in the values:** stepping at $0.01$ s (runnable check below) gives swing peaks shrinking each half-cycle: $x_1 = -1.27$ at $t = 2$ s, $+0.72$ at $4$ s, $-0.17$ at $6$ s, and $x_1 \approx 0.02$ by $14$ s. In the plane that is the purple spiral: every crossing of the $x_1$ axis smaller than the last, winding clockwise into the origin — asymptotic stability you can read off without solving anything.

![Pendulum phase trajectory from (2,0) spiralling clockwise into the origin with computed points.](images/ct-w33-51-we3-trajectory.svg)

## Runnable check: integrate the pendulum trajectory
<!-- bite: 842982ac-52f1-4f67-87df-9f5cabcbe031 -->

Worked example 3 with plain RK4 steps — no libraries, and the printed states are the points plotted. Save as `pendulum_traj.py` and run `python3 pendulum_traj.py` from the folder containing it:

```python
import math
# Pendulum of WE3 by RK4 steps: print the state every 2 s.
def f(x): return [x[1], -4*math.sin(x[0]) - 0.4*x[1]]
x, h, t = [2.0, 0.0], 0.01, 0.0
for step in range(1401):
    if step % 200 == 0: print(f"t={t:4.1f}  x1={x[0]:+.3f}  x2={x[1]:+.3f}")
    k1 = f(x); k2 = f([a+h/2*b for a,b in zip(x,k1)])
    k3 = f([a+h/2*b for a,b in zip(x,k2)]); k4 = f([a+h*b for a,b in zip(x,k3)])
    x = [a + h/6*(b+2*c+2*d+e) for a,b,c,d,e in zip(x,k1,k2,k3,k4)]; t += h
```

You should see:

```text
t= 0.0  x1=+2.000  x2=+0.000
t= 2.0  x1=-1.271  x2=+0.205
t= 4.0  x1=+0.719  x2=-0.937
t= 6.0  x1=-0.174  x2=+1.062
t= 8.0  x1=-0.166  x2=-0.616
t=10.0  x1=+0.236  x2=+0.091
t=12.0  x1=-0.141  x2=+0.197
t=14.0  x1=+0.022  x2=-0.220
```

The peaks decay exactly as the portrait shows: $-1.27$, $+0.72$, $-0.17$, $\ldots$ towards the origin. Halve the step and the third decimal barely moves.

## Common pitfalls
<!-- bite: 633d83c2-8a1e-4847-9987-dff86f0d7618 -->

1. **Drawing the isocline with slope $\alpha$ itself.** The isocline is a curve of any shape; the *short segments on it* have slope $\alpha$.
2. **Ignoring direction.** The sign of $f_1$ tells you whether the state moves left or right along a segment. With $\dot{x}_1 = x_2$, it moves right in the top half and left in the bottom half.
3. **Reading times off isoclines.** Time is eliminated; only shapes remain.
4. **Applying it to three states.** The method is for second-order systems.

## Common pitfalls continued: crossings and direction
<!-- bite: 0d5fc717-6c71-421a-943a-fcb49a2814e8 -->

5. **Crossing trajectories in a sketch.** For smooth $f$, trajectories never cross (one arrow per point). If your pencil curves intersect, the sketch — not the system — is wrong.
6. **Reading direction from slope alone.** A slope segment has two directions; the signs of $f_1$ and $f_2$ decide which way time runs along it.

## Limits: two states, no time
<!-- bite: ca13706f-c8e3-4ca4-9051-579e3d78ae84 -->

- **Two states only.** A third state needs a volume, not a plane, and the portrait intuition (spirals, separatrices) does not carry over — Lyapunov's method (lessons 90–93) is the higher-dimensional tool.
- **Time is eliminated.** Isoclines and portraits give shapes and stability, never $x_1(t)$: periods and settling times need the equations or a simulation (worked example 3).
- **Hand portraits are sketches.** Isocline spacing trades accuracy for effort; near saddles and separatrices, small errors flip which side of a divide you land on — verify numerically there.

## Check your understanding
<!-- bite: cbae6f0b-19a6-4254-b4bf-f5c51b860b76 -->

Try each one before you open the answer.

1. <!-- q: gap id="b8e2c514" answers="6;3" -->
   For $\dot{x}_1 = 3x_1x_2$, $\dot{x}_2 = x_1 + x_2$, the vector field arrow at the point $(1, 2)$ is $($ ___ $,$ ___ $)$.

   <details><summary>Answer</summary>

   $f_1 = 3 \times 1 \times 2 = 6$ and $f_2 = 1 + 2 = 3$. A unit step along it from $(1, 2)$ reaches $(7, 5)$.

   </details>

2. <!-- q: exact id="5d0f9a37" answer="0.16667" accept="1/6" sigfigs="2" -->
   For $\dot{x}_1 = 3x_1x_2$, $\dot{x}_2 = x_1 + x_2$, what is the slope $dx_2/dx_1$ of the trajectory through the point $(1, -2)$?

   <details><summary>Answer</summary>

   $f_1 = 3(1)(-2) = -6$ and $f_2 = 1 - 2 = -1$, so the slope is $f_2/f_1 = (-1)/(-6) = 1/6 \approx 0.17$.

   </details>

3. <!-- q: mcq id="72c4e0f6" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -4x_1$, what is the isocline for slope $c$?

   - [x] $x_2 = -4x_1/c$
   - [ ] $x_2 = -cx_1/4$
   - [ ] $x_2 = 4cx_1$
   - [ ] $x_1 = -4x_2/c$

   <details><summary>Answer</summary>

   $S = -4x_1/x_2 = c$, so $x_2 = -4x_1/c$: straight lines through the origin.

   </details>

4. <!-- q: mcq id="e5a91b30" -->
   A phase portrait shows every trajectory near the origin as a closed loop. What does that mean?

   - [ ] The origin is asymptotically stable
   - [ ] The origin is unstable
   - [x] The system oscillates for ever: the origin is marginally stable
   - [ ] The system has a limit cycle

   <details><summary>Answer</summary>

   A family of closed loops means sustained oscillation whose size depends on the start: marginal stability. (A limit cycle is a single isolated loop, lesson 87.)

   </details>

5. <!-- q: open id="38f6d2a1" -->
   What is lost when you construct a phase portrait with isoclines, and why?

   <details><summary>Answer</summary>

   Time. Isoclines use the slope $dx_2/dx_1 = f_2/f_1$, in which time has cancelled out, so you get the shapes of the trajectories but not when the state is at each point. You can read stability and oscillation, but not $x_1(t)$ itself.

   </details>

## Check your understanding: worked problems
<!-- bite: 3a32fe36-c1ad-4b06-8b9d-054da741b415 -->

Work each one out on paper first, then type your answer. Draw the last one on paper before opening its answer picture.

1. <!-- q: gap id="12b03103" answers="3;-5" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -x_1 - x_2$, the vector field arrow at $(2, 3)$ is $($ ___ $,$ ___ $)$.

   <details><summary>Answer</summary>

   $f_1 = 3$, $f_2 = -2 - 3 = -5$: arrow $\mathbf{(3, -5)}$.

   </details>

2. <!-- q: exact id="6ed8dc33" answer="2" -->
   For $\dot{x}_1 = x_1x_2$, $\dot{x}_2 = -x_1^2 + x_2$, what is the trajectory slope $f_2/f_1$ at $(1, -1)$?

   <details><summary>Answer</summary>

   $f_1 = -1$, $f_2 = -1 - 1 = -2$, slope $= (-2)/(-1) = \mathbf{2}$.

   </details>

3. <!-- q: exact id="463417ec" answer="-2.667" sigfigs="3" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -4x_1 - 2x_2$, the isocline of slope $c = 1$ is $x_2 = -4x_1/3$. What is $x_2$ on it when $x_1 = 2$?

   <details><summary>Answer</summary>

   $x_2 = -8/3 = \mathbf{-2.67}$.

   </details>

4. <!-- q: sketch id="36e68388" -->
   Sketch the phase portrait near the origin for $\dot{x}_1 = x_2$, $\dot{x}_2 = -x_1 - 0.5x_2$, starting from $(2, 0)$ and $(0, 2)$.

   <details><summary>Answer</summary>

   ![Sketch answer portrait with two spirals winding into the origin marked stable focus.](images/ct-w33-51-sketch-answer.svg)

   What to check:

   - Both starts spiral clockwise into the origin (a stable focus), each swing smaller.
   - The $(2,0)$ start first moves straight down ($x_2$ becomes negative) — direction from the signs of $f$, not the slope alone.
   - No trajectory crosses another, and none closes on itself.

   </details>

## Before moving on
<!-- bite: 0b623cad-bde2-4dea-9e65-64c166d555b3 -->

You can draw a vector field, build isoclines and read a portrait. **Next:** [[control-theory/85-phase-plane-2|85 — Phase Plane 2: The Equilibria of Linear Systems]], which names every shape a linear system's portrait can take.

## Related
<!-- bite: 0afcf3cc-06b5-4892-83ca-814a270b8097 -->
- Previous: [[control-theory/83-nonlinear-systems|83 — Nonlinear Systems]] — its two equilibria and local stability are what these portraits draw.


- [[control-theory/55-state-space-1|55 — State Space 1: States and the State Equation]]: the suspension's trajectory.
- [[mathematics/06-calculus/05-ode|Differential equations]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: ce97af13-71df-4bd3-b9f6-23c50856632c -->

**Level:** Advanced. **Covers:** the phase plane, trajectories and portraits, vector fields, the isocline method, and the pendulum with and without friction.

It carries three formula-first worked examples (one arrow read, isoclines built, a trajectory integrated from computed points), each pictured, plus a runnable RK4 check and a pictured sketch question.

**Where it sits:** lesson 84 of 105, part 1 of 3 on phase plane.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2 ("Phase Plane Analysis"), slides 1 to 11. Portraits computed in `scripts/diagrams/control_theory.py`.
