---
id: 5ee990b8-721b-419b-90ec-8f338584f9c8
---

# Phase Plane 1: Trajectories, Vector Fields and Isoclines

**A phase plane is a flat graph where one curve shows a whole motion, with position across and speed up.**

## Before you start
<!-- bite: 9a64570d-0b98-4b4a-9534-a5da2400c698 -->

Read these first, in this order:

1. [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]], for the slope of a line. Slope is also called gradient.
2. [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]], for the sine curve, and for measuring angles in radians.
3. [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]], for what a rate of change is.
4. [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]], for what a state is.
5. [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]], for the pendulum and the places where it can rest.

By the end of this lesson you can:

1. say what a phase plane, a trajectory and a phase portrait are;
2. work out the arrow at any point, and follow the arrows to draw a trajectory;
3. draw a phase portrait by hand with isoclines;
4. look at a portrait and say whether the system settles, swings for ever or runs away.

## What phase plane analysis is
<!-- bite: 73dfd3cb-55fe-4e71-804f-3a08301ce38b -->

[[control-theory/86-nonlinear-systems|Lesson 86]] left us with a question. A pendulum can settle from one starting point and go over the top from another. So how do we see what happens from *every* starting point, without solving a hard equation each time?

We draw it. At any moment, a pendulum has just two numbers we care about: its angle, and how fast the angle is changing. Two numbers make one point on a graph. As the pendulum moves, the two numbers change, so the point moves too, and it leaves a curve behind it.

Draw that curve for many starting points and you can see everything the pendulum can do, on one sheet of paper. That is phase plane analysis. The French mathematician Henri Poincaré developed it in the 19th century.

## Think of it like this
<!-- bite: eda58b75-25eb-4136-9f95-cd24f5bb2ccc -->

Imagine you are looking down at a big tray with dips and bumps in it. You drop a marble on it and it rolls. Wherever you drop it, the shape of the tray decides its path.

Now draw the paths from many drop points. You will see the dips where marbles settle, and the bumps they roll away from. You learn the whole tray from one drawing.

**Where the picture stops working.** A real tray shows places: left, right, front, back. In a phase plane, one direction is a *speed*, not a place. So a point moving upwards isn't going up anywhere. It is getting faster.

## The pendulum we will follow
<!-- bite: 79f575cd-947f-4a0c-aaf2-7852ba8a507d -->

Our example all through is a ball on a rod, about 1 metre long.

![Left: a ball on a rod, swung to the right. x1 is the angle from hanging straight down, x2 is how fast that angle changes, and gravity pulls the ball down. Right: the two places it can rest, hanging down at x1 = 0 and balanced upright at x1 = pi.](images/ssg531-pendulum-states.svg)

It has two states. $x_1$ is the angle, in radians. $x_2$ is the speed of the angle, in radians per second.

## The pendulum's two rules
<!-- bite: 86771dbb-7e68-4f07-9f64-b1ba2a503409 -->

Two rules decide how the pendulum moves. To write them, we need one new sign. A dot on top of a letter means "how fast this is changing". So $\dot{x}_1$, read "x one dot", is how fast $x_1$ is changing. With no friction, the rules are:

$$\dot{x}_1 = x_2, \qquad \dot{x}_2 = -10\sin x_1$$

The first says that the angle changes at the speed $x_2$. The second says that gravity changes the speed. The minus sign is there because gravity pulls the ball back towards the bottom.

## Seeing the two views
<!-- bite: efba078d-5dde-4f3c-812c-87cfb9a5f777 -->

Here is one motion drawn in two ways. We give the pendulum a little friction and let go from 2 radians.

![The pendulum with friction, let go from 2 radians. Left: angle x1 and speed x2 against time, both dying away. Right: the same motion as one curve, speed x2 against angle x1, spiralling into the centre.](images/sweep-two-views.svg)

On the left are the graphs you already know: angle against time, and speed against time. On the right we removed time. We put the angle across and the speed up, and the two graphs became one curve.

Start at the red dot and follow the arrow. The curve circles round and round and ends in the middle, where the angle is 0 and the speed is 0. The pendulum has come to rest.

## What the big definition means
<!-- bite: f862afe2-bcd8-4769-88a0-5434626d8080 -->

This is the definition to write in an exam:

> **Phase plane analysis is a graphical method for studying second-order autonomous systems, by plotting their trajectories in the plane of the two state variables $x_1$ and $x_2$.**

E be like say na plenty grammar, abi? Let's break it.

1. **Graphical method**: This means we get answers by drawing.
2. **Second-order**: This means the system has two states, so two numbers describe it.
3. **Autonomous**: This means the rules don't change with time. The pendulum behaves the same today and tomorrow.
4. **Trajectories**: These are the curves the moving point leaves behind.

In symbols, such a system looks like this:

$$\dot{x}_1 = f_1(x_1, x_2), \qquad \dot{x}_2 = f_2(x_1, x_2)$$

$f_1$ and $f_2$ are just names for the two rules. For our pendulum, $f_1 = x_2$ and $f_2 = -10\sin x_1$. There is no $t$ in them, and that is what makes the system autonomous.

## Why use the phase plane
<!-- bite: b6ad593c-4980-4a63-8804-2804fbb83f93 -->

It is worth learning for four reasons:

1. **You can see the behaviour.** With two states, every motion is a curve on paper.
2. **You don't have to solve the equations.** The pendulum's equations are hard to solve, but its picture is easy to draw.
3. **It works even when the rules have sharp corners.** [[control-theory/86-nonlinear-systems|Lesson 86]] called these hard nonlinearities, like a motor that reaches its limit, or dry friction.
4. **Many real systems behave almost like two-state ones.**

It has one big limit: **it only works for two states.** Three states would need a drawing in space, and it quickly becomes a mess.

## Terms used in the phase plane
<!-- bite: 647c9711-eb4a-4f0d-a2a2-1a78eacee05c -->

1. **Phase plane**: This is also known as the **state plane**. It is the graph with $x_1$ across and $x_2$ up.
2. **Trajectory**: This is also known as an **orbit**. It is the curve the state follows from one starting point, as time goes on.
3. **Phase portrait**: This is many trajectories, from many starting points, on one drawing.
4. **Vector field**: This is an arrow at every point. It shows which way the state moves from there, and how fast.

## More terms used in the phase plane
<!-- bite: a2b5812c-2829-4e6c-8cac-129664272d5b -->

5. **Isocline**: This is a line or curve where every trajectory that crosses it has the same slope there. "Iso" means same and "cline" means slope.
6. **Equilibrium point**: This is a point where nothing changes: $f_1 = 0$ and $f_2 = 0$ together. Put the state exactly there and it stays there.

## The vector field
<!-- bite: 0acf2d32-9250-463d-9917-b0d9c8674b86 -->

How do we know which way the curve goes? The two rules tell us. Pick any point. $f_1$ says how fast it moves to the right, and $f_2$ says how fast it moves up. Put the two together and you have an arrow, $(f_1, f_2)$.

If $f_1$ is negative, it moves left. If $f_2$ is negative, it moves down.

Draw an arrow at many points and you have the **vector field**:

> **The vector field of a system assigns to each point $x$ of the plane the vector $f(x) = (f_1(x), f_2(x))$, which is tangent to the trajectory through that point.**

"Tangent" means it touches the curve and points the same way as the curve at that spot. A **vector** is an arrow: it has a direction and a length.

## Worked example 1: the arrow at (1, 1)
<!-- bite: d8166b19-afd9-47fb-8602-58896a02c568 -->

**Question.** A system has $\dot{x}_1 = 2x_1^2$ and $\dot{x}_2 = x_2$. Find the arrow at $(1, 1)$, and where it points to.

**The formula.** Arrow $= (f_1, f_2)$

**What we know:** $f_1 = 2x_1^2$, $f_2 = x_2$, $x_1 = 1$, $x_2 = 1$. **What we want:** $(f_1, f_2) = \ ?$

$$\begin{aligned}
f_1 &= 2(1)^2 &&\text{put } x_1 = 1 \text{ in} \\
f_1 &= 2(1) &&\text{square the 1} \\
f_1 &= 2 &&\text{multiply} \\
f_2 &= 1 &&\text{put } x_2 = 1 \text{ in}
\end{aligned}$$

So the arrow is $\mathbf{(2, 1)}$: 2 to the right and 1 up. Start at $(1, 1)$ and go along it, and you reach $(1 + 2,\ 1 + 1) = \mathbf{(3, 2)}$.

![The arrow (2, 1) drawn from (1, 1) to (3, 2), 2 to the right and 1 up. The real path through (1, 1) runs along the arrow at that point, then bends away below it.](images/ssg531-one-arrow.svg)

The real path leaves $(1, 1)$ in the direction of the arrow, then bends, because the arrow changes from point to point.

## Why the arrow gives the slope
<!-- bite: 83113f49-8629-409b-a2f7-2eb7e5a6e3d0 -->

Now we find the slope of a trajectory. Slope is how far up, divided by how far right. Let a tiny time $\Delta t$ pass. ($\Delta$ is read "delta" and means "a small change in".) Distance is speed times time, so the state moves $f_1\Delta t$ to the right and $f_2\Delta t$ up.

$$\begin{aligned}
\text{slope} &= \frac{\text{up}}{\text{right}} &&\text{what slope means} \\
\text{slope} &= \frac{f_2\,\Delta t}{f_1\,\Delta t} &&\text{put the two distances in} \\
\text{slope} &= \frac{f_2}{f_1} &&\text{cancel } \Delta t
\end{aligned}$$

As the step gets smaller and smaller, up over right becomes the exact slope of the curve, written $\frac{dx_2}{dx_1}$:

$$\frac{dx_2}{dx_1} = \frac{f_2}{f_1}$$

![A tiny step along a trajectory: f1 times delta t to the right and f2 times delta t up, so the slope is f2 divided by f1.](images/ssg531-small-step.svg)

Remember this one, because the rest of the lesson uses it. And look at what cancelled: time.

## The pendulum's vector field
<!-- bite: 925e70fc-e45d-44da-b18a-d78ba8151048 -->

Back to the pendulum with no friction. Before you look, guess: what will the curves look like around hanging straight down?

![Arrows of the pendulum with no friction, for angles from minus 2 pi to 2 pi. Blue closed loops circle the green points, where the pendulum hangs down. Around the red points, at plus and minus pi, arrows come in from one direction and leave in another. Orange wavy curves at the top and bottom show it going over the top again and again.](images/ct-pp-vector-field.svg)

- **Blue, around the green dots:** closed loops. The pendulum swings to and fro for ever, since nothing slows it down.
- **Around the red dots:** the arrows come in one way and leave another way. The pendulum is upright there, and the smallest push makes it fall.
- **Orange:** it is moving so fast that it goes over the top, again and again.

## The isocline method
<!-- bite: 03e37092-791e-4db5-a880-8b7eb51c486d -->

Working out hundreds of arrows by hand will tire you. So here is a shortcut: find all the points that have the *same* slope, and do them together.

> **An isocline is the set of points in the phase plane at which every trajectory has the same slope $\alpha$.**

"Set of points" here just means a line or curve. $\alpha$, read "alpha", is the slope we chose. We already know the slope is $\frac{f_2}{f_1}$, so for one isocline we set it equal to $\alpha$:

$$\begin{aligned}
\frac{f_2(x_1, x_2)}{f_1(x_1, x_2)} &= \alpha &&\text{the slope equals } \alpha \\
f_2(x_1, x_2) &= \alpha f_1(x_1, x_2) &&\text{multiply both sides by } f_1
\end{aligned}$$

Many books write the slope as $S(x)$, so you will also see the isocline written as $S(x) = \alpha$. The next pages draw some.

## The isocline method: the four steps
<!-- bite: 6a09f485-e869-4bf3-88d6-5dba89d8b062 -->

To draw a phase portrait with isoclines:

1. **Choose a slope $\alpha$ and draw its isocline**, the curve $f_2 = \alpha f_1$.
2. **Draw short lines along it, each with slope $\alpha$.** The signs of $f_1$ and $f_2$ tell you which way to put the arrowhead. If $f_1$ is positive, it goes right.
3. **Repeat with other slopes** until the page is well covered.
4. **Pick a starting point and sketch the curve.** Each time it crosses an isocline, it must have that isocline's slope.

Be careful: the isocline is not the trajectory. It is only a guide line. The short lines on it are what the trajectory follows.

You also lose something. **Time is gone**, since $\Delta t$ cancelled. The drawing tells you the *shape* of the motion: whether it settles, swings or runs away. It doesn't tell you *when* the state gets anywhere.

## Isoclines of the pendulum
<!-- bite: 34535fdb-be45-4bc7-bc06-d871c552ef58 -->

Let's do the pendulum with no friction. To keep the numbers small, change the 10 to 1: $f_1 = x_2$ and $f_2 = -\sin x_1$. Call the slope $c$.

$$\begin{aligned}
f_2 &= c f_1 &&\text{the isocline formula} \\
-\sin x_1 &= c\,x_2 &&\text{put } f_1 \text{ and } f_2 \text{ in} \\
-\frac{\sin x_1}{c} &= x_2 &&\text{divide both sides by } c \\
x_2 &= -\frac{1}{c}\sin x_1 &&\text{write it the other way round}
\end{aligned}$$

So every isocline is a sine curve, stretched or squashed by $-\frac{1}{c}$. Two slopes need their own look:

- **Slope 0 (flat).** We can't divide by 0, so go back to $-\sin x_1 = 0$. That is true at $x_1 = 0$ and $x_1 = \pm\pi$. Trajectories cross those upright lines flat.
- **Straight up and down.** This happens when $f_1 = 0$, so $x_2 = 0$. Trajectories cross the $x_1$ axis upright.

## Seeing the isoclines
<!-- bite: 8f71af63-fc65-4891-98cd-cd334ea549fb -->

Here are six isoclines (grey dashes) with their short slope lines (black), and one trajectory (blue).

![Six isoclines of the pendulum with no friction, sine curves for slopes 0.5, 1, 2, minus 0.5, minus 1 and minus 2, each with short lines at its slope. The blue trajectory from (pi over 2, 0) crosses each one at that slope and joins up with itself: an oval through plus and minus pi over 2 on the angle axis and plus and minus 1.41 on the speed axis.](images/ct-pp-isoclines.svg)

We let go of the pendulum from $\frac{\pi}{2}$, with the rod straight out to the side. Follow the blue curve. Its slope matches every short line it crosses, and it comes back to where it started.

**A closed curve means the motion repeats for ever.** The pendulum never settles and never runs away. We say it is only **marginally stable**: right on the edge between the two.

## Adding friction
<!-- bite: 0a590a13-104c-42dd-a436-b52855206c7e -->

A real pendulum has friction, which works against the speed. So we take away $0.5x_2$: now $f_1 = x_2$ and $f_2 = -0.5x_2 - \sin x_1$.

$$\begin{aligned}
f_2 &= c f_1 &&\text{the isocline formula} \\
-0.5x_2 - \sin x_1 &= c\,x_2 &&\text{put } f_1 \text{ and } f_2 \text{ in} \\
-\sin x_1 &= c\,x_2 + 0.5x_2 &&\text{add } 0.5x_2 \text{ to both sides} \\
-\sin x_1 &= (c + 0.5)x_2 &&\text{take out the common } x_2 \\
-\frac{\sin x_1}{c + 0.5} &= x_2 &&\text{divide both sides by } (c + 0.5) \\
x_2 &= -\frac{\sin x_1}{0.5 + c} &&\text{write it the other way round}
\end{aligned}$$

They are still sine curves. But each curve now carries a different slope from before: the curve that had slope 1 now has slope $0.5$. Every slope went down by $0.5$, and that is enough to stop the trajectory from closing.

## The spiral with friction
<!-- bite: d11490aa-14fe-4e02-84eb-83eaa1b242cb -->

Here is the new trajectory, from the same start.

![The pendulum with friction, let go from (pi over 2, 0). The curve winds clockwise into the origin, crossing the angle axis at minus 0.61, then 0.27, then minus 0.12.](images/ct-pp-friction.svg)

It starts at 1.57 ($\frac{\pi}{2}$), swings to $-0.61$, back to $0.27$, then to $-0.12$. Each swing is smaller, until it rests at the bottom.

A resting point like this is **asymptotically stable**: start near it, and you stay near it and end up at it.

The shapes have names. Closed loops around a point make it a **centre**. A spiral going in makes it a **stable focus**.

## Check your understanding
<!-- bite: cbae6f0b-19a6-4254-b4bf-f5c51b860b76 -->

Try each one before you open the answer.

1. <!-- q: gap id="b8e2c514" answers="6;3" -->
   For $\dot{x}_1 = 3x_1x_2$, $\dot{x}_2 = x_1 + x_2$, the vector field arrow at the point $(1, 2)$ is $($ ___ $,$ ___ $)$.

   <details><summary>Answer</summary>

   The formula: arrow $= (f_1, f_2)$. We know $x_1 = 1$ and $x_2 = 2$.

   $$\begin{aligned}
   f_1 &= 3(1)(2) &&\text{put the values in} \\
   f_1 &= 6 &&\text{multiply} \\
   f_2 &= 1 + 2 &&\text{put the values in} \\
   f_2 &= 3 &&\text{add}
   \end{aligned}$$

   The arrow is $(6, 3)$. From $(1, 2)$ it points to $(7, 5)$.

   </details>

2. <!-- q: exact id="5d0f9a37" answer="0.16667" accept="1/6" sigfigs="2" -->
   For $\dot{x}_1 = 3x_1x_2$, $\dot{x}_2 = x_1 + x_2$, what is the slope $dx_2/dx_1$ of the trajectory through the point $(1, -2)$?

   <details><summary>Answer</summary>

   The formula: slope $= \frac{f_2}{f_1}$. We know $x_1 = 1$ and $x_2 = -2$.

   $$\begin{aligned}
   f_1 &= 3(1)(-2) &&\text{put the values in} \\
   f_1 &= -6 &&\text{multiply} \\
   f_2 &= 1 + (-2) &&\text{put the values in} \\
   f_2 &= -1 &&\text{add} \\
   \text{slope} &= \frac{-1}{-6} &&\text{put } f_1 \text{ and } f_2 \text{ in the formula} \\
   \text{slope} &= \frac{1}{6} \approx 0.17 &&\text{minus over minus is plus}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="72c4e0f6" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -4x_1$, what is the isocline for slope $c$?

   - [x] $x_2 = -4x_1/c$
   - [ ] $x_2 = -cx_1/4$
   - [ ] $x_2 = 4cx_1$
   - [ ] $x_1 = -4x_2/c$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   f_2 &= c f_1 &&\text{the isocline formula} \\
   -4x_1 &= c\,x_2 &&\text{put } f_1 \text{ and } f_2 \text{ in} \\
   x_2 &= -\frac{4x_1}{c} &&\text{divide both sides by } c
   \end{aligned}$$

   These are straight lines through the origin.

   </details>

4. <!-- q: mcq id="e5a91b30" -->
   A phase portrait shows every trajectory near the origin as a closed loop. What does that mean?

   - [ ] The origin is asymptotically stable
   - [ ] The origin is unstable
   - [x] The system oscillates for ever: the origin is marginally stable
   - [ ] The system has a limit cycle

   <details><summary>Answer</summary>

   A closed loop means the motion repeats for ever. It never settles at the origin and never runs away, so the origin is marginally stable. (A limit cycle is different. It is one loop standing alone, with no other loops next to it. [[control-theory/93-limit-cycles-1|Lesson 93]] teaches it.)

   </details>

5. <!-- q: open id="38f6d2a1" -->
   What is lost when you construct a phase portrait with isoclines, and why?

   <details><summary>Answer</summary>

   Model answer: Time is lost. Isoclines use the slope $\frac{dx_2}{dx_1} = \frac{f_2}{f_1}$, and time cancels out of it. So you get the shape of each trajectory, but not when the state reaches each point. You can still read stability and oscillation from the shape, but not $x_1(t)$.

   </details>

## Before moving on
<!-- bite: 0b623cad-bde2-4dea-9e65-64c166d555b3 -->

The state is a moving point. The two rules give an arrow at each point, and the slope there is $\frac{f_2}{f_1}$. Isoclines join the points that share a slope, so you can sketch the curves by hand.

**Done when** you can work out an arrow and an isocline without looking, and say what a closed loop and an inward spiral mean.

**Next:** [[control-theory/88-phase-plane-2|88 — Phase Plane 2: Vector Fields and Isoclines, Worked]], where you build whole portraits by hand, because reading a method is not the same as doing it.

## Related
<!-- bite: 0afcf3cc-06b5-4892-83ca-814a270b8097 -->

- Previous: [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]], where the pendulum's two resting places come from.
- [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]], where a car's suspension draws its own trajectory.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: ce97af13-71df-4bd3-b9f6-23c50856632c -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** the phase plane, vector fields and isoclines.

**Where it sits:** lesson 87 of 122, part 1 of 6 on the phase plane. More worked examples are in part 2.

**Source:** F. Abdollahi, *Nonlinear Control*, lecture 2 ("Phase Plane Analysis"), slides 1 to 11. Pictures and numbers are checked in `scripts/diagrams/control_theory.py`, `control_sweep.py` and `control_ssg531.py`.
