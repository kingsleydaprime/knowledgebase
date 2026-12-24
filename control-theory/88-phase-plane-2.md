---
id: 5f791c00-c8d8-451b-97ff-cc9c59e75cef
---

# Phase Plane 2: Vector Fields and Isoclines, Worked

**A phase portrait is a picture of the trajectories of a two-state system; vector fields and isoclines are the tools for drawing one by hand.**

## Before you start
<!-- bite: 524ed842-6b8c-4f5f-8561-32d489223054 -->

You should have read [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]], which covered drawing every motion of a two-state system as curves in one picture. This lesson carries straight on from it.

## What a phase portrait is
<!-- bite: a7761901-44ec-44b8-a358-c9ea365207f8 -->

Phase Plane 1 drew vector fields and isoclines. Can you build a portrait yourself, arrow by arrow and point by point?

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

- **Two states only.** A third state needs a volume, not a plane, and the portrait intuition (spirals, separatrices) does not carry over — Lyapunov's method ([[control-theory/99-lyapunov-stability-1|lesson 99]]–[[control-theory/106-lyapunov-stability-8|lesson 106]]) is the higher-dimensional tool.
- **Time is eliminated.** Isoclines and portraits give shapes and stability, never $x_1(t)$: periods and settling times need the equations or a simulation (worked example 3).
- **Hand portraits are sketches.** Isocline spacing trades accuracy for effort; near saddles and separatrices, small errors flip which side of a divide you land on — verify numerically there.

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
<!-- bite: b13a54b7-706e-4b6d-95a5-04d01ec0507f -->

You can draw a vector field, build isoclines and read a portrait. **Next:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], which names every shape a linear system's portrait can take.

## Related
<!-- bite: 31324c6a-438b-4de8-9dca-a82625aafdcb -->
- Previous: [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]] — drawing every motion of a two-state system as curves in one picture.


- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]]: the suspension's trajectory.
- [[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]]
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 625105b2-8996-430e-be37-af8ba6646598 -->

**Level:** Advanced. **Covers:** One arrow read properly, isoclines for a damped oscillator, and a trajectory from computed points.

It carries three formula-first worked examples (one arrow read, isoclines built, a trajectory integrated from computed points), each pictured, plus a runnable RK4 check and a pictured sketch question.

**Where it sits:** lesson 88 of 122, part 2 of 6 on phase plane.

**Source:** the author's nonlinear-control lecture notes, F. Abdollahi, *Nonlinear Control*, lecture 2 ("Phase Plane Analysis"), slides 1 to 11. Portraits computed in `scripts/diagrams/control_theory.py`.
