---
id: 9f9684a5-b2c3-40c4-9d75-c2e84a2267af
---

# Limit Cycles 1: Stable, Unstable and Semi-Stable

**Some systems settle into a rhythm of their own, and go back to it when you disturb them.**

## Before you start
<!-- bite: 9251514e-03ca-444d-a8b8-5de3a985def9 -->

Read these first, in this order:

1. [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]], for sine, cosine and radians.
2. [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]], for the rate of change of a square.
3. [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]], for reading a path on the phase plane.
4. [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], for the centre, and for $r$ and $\theta$.
5. [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]], for why a centre is easy to break.

By the end of this lesson you can:

1. say what a periodic solution and a closed orbit are;
2. explain why a linear oscillator is a poor oscillator, and what a nonlinear one fixes;
3. define a limit cycle and its three types;
4. find limit cycles and name their types when a system is written with $r$ and $\theta$.

## What a limit cycle is
<!-- bite: 5612f13a-990f-4702-8bca-c80458815bc3 -->

Your heart beats at its own rhythm. Run up the stairs and it speeds up. Sit down, and it comes back to the same steady beat. The rhythm belongs to the body itself.

On the phase plane, a motion that repeats draws a loop: the state goes round and comes back to exactly where it started. We call that a **closed orbit**, and the motion is called a **periodic solution**:

$$x(t + T) = x(t)$$

In words: wait $T$ seconds, and you are back where you were. $T$ is the **period**, the time for one trip round. (A state that never moves also "repeats", but that is cheating, so a resting point doesn't count.)

The pendulum without friction ([[control-theory/87-phase-plane-1|lesson 87]]) and the centre ([[control-theory/89-phase-plane-3|lesson 89]]) are full of them. But those loops are weak: a tiny change destroys them. A **limit cycle** is a loop that the system keeps by itself.

## Seeing a limit cycle
<!-- bite: 138203ef-3d1f-4755-8e3b-0ca811c15eec -->

This is the Van der Pol oscillator, a famous model of an old radio circuit: $\dot{x}_1 = x_2$ and $\dot{x}_2 = (1 - x_1^2)x_2 - x_1$.

![On the left, a start near the origin spirals out and a start far away comes in. Both end on the same green loop. On the right, x1 against time from the small start: it grows, then repeats every 6.66 seconds.](images/sweep-limit-cycle.svg)

On the left, the purple path starts tiny and grows. The orange path starts far away and shrinks. Both end on the same green loop. That loop is the limit cycle.

On the right is the purple start against time. It grows, and then it repeats every 6.66 seconds, so $T = 6.66$. The final size doesn't depend on where you started.

## Think of it like this
<!-- bite: 67e7648c-f949-4b85-82da-862f3a40f48f -->

Push a playground swing once. A big push gives a big swing, a small push gives a small one, and either way it slowly dies.

Now think of a grandfather clock. Inside it, a small mechanism gives the pendulum a tiny kick on every swing. Start it gently or roughly, and it soon settles to the same swing, and it keeps that swing for years. That is a limit cycle.

**Where the picture stops working.** A clock always pulls you back to its rhythm. Not every limit cycle does. Some push you away, and some pull from one side and push from the other.

## The definition, and what it means
<!-- bite: e4c6a493-fe13-4c3b-b2f1-c1ab13545dc3 -->
> **A limit cycle is an isolated closed orbit on the phase plane: nearby trajectories either converge to it or diverge from it.**

Abeg, don't close the page. There are only four words to unlock:

1. **Orbit**: This is the path the state draws on the phase plane. **Closed** means it joins up with itself, so the motion repeats.
2. **Isolated**: This means it stands alone. There is no other closed orbit right beside it.
3. **Converge**: This means get closer and closer to it.
4. **Diverge**: This means move away from it.

The word that matters most is *isolated*. A centre has loops packed next to each other, one for every size. None of them stands alone, so **none of them is a limit cycle**.

## Terms used in limit cycles
<!-- bite: 9f8dbb39-6071-424e-a9da-9552ad9d5353 -->

1. **Oscillate**: This means to keep going back and forth, or round and round.
2. **Periodic solution**: This is a motion that repeats after a fixed time $T$, called the period. On the phase plane it draws a closed orbit.
3. **Amplitude**: This is the size of the swing.
4. **Harmonic oscillator**: This is a linear oscillator, a centre. It has a closed orbit for every amplitude.
5. **Structurally stable**: This means the behaviour survives small changes to the system. A limit cycle can have this. A linear centre doesn't.

## The trouble with linear oscillators
<!-- bite: bcde9515-d075-4904-9f48-b5f1daebc29d -->

A linear system with eigenvalues $\pm j\beta$ is a centre, and it does oscillate. In the simple coordinates of [[control-theory/89-phase-plane-3|lesson 89]]:

$$z_1(t) = r_0\cos(\beta t + \theta_0), \qquad z_2(t) = r_0\sin(\beta t + \theta_0)$$

Here $r_0 = \sqrt{z_{10}^2 + z_{20}^2}$ is how far from the origin you started, and $\theta_0$ is the angle you started at. The distance never changes, so you go round a circle of size $r_0$ for ever.

A coil joined to a capacitor (an LC circuit) does this: the energy keeps moving from one to the other and back. But it is a bad oscillator, for two reasons:

1. **It is fragile.** [[control-theory/91-phase-plane-5|Lesson 91]] showed that a tiny change can turn a centre into a spiral, and then the rhythm is gone. It is **not structurally stable**.
2. **Its size depends on how you started it.** Nothing pulls it to one particular size.

A good **nonlinear** oscillator fixes both. It survives small changes, and it always settles to the same size. Every clock and every electronic oscillator depends on that.

## Seeing the linear oscillator break
<!-- bite: 6a7927bb-990a-45ea-ab7e-5f1050ff19de -->

![Three portraits. Left, no friction: a closed loop for every size. Middle, friction of minus 0.05: the path slowly spirals out. Right, friction of plus 0.05: the path slowly spirals in.](images/sweep-fragile-centre.svg)

On the left, there is a loop for every size. Start at 1 and you stay at 1. Start at 1.5 and you stay at 1.5.

Now change the friction by just 0.05. One way, the state slowly spirals out (red). The other way, it slowly spirals in (blue). In both, every loop is gone.

A real circuit never has a friction of exactly zero. So you can't trust a linear oscillator to keep going.

## Limit cycles and their three types
<!-- bite: 916c606d-d61b-4021-8814-4d163bef8640 -->

What happens to a path that starts close to the loop? The answer gives three types:

1. **Stable limit cycle**: all nearby paths come to it as time goes on.
2. **Unstable limit cycle**: all nearby paths leave it.
3. **Semi-stable limit cycle**: paths on one side come to it, and paths on the other side leave it. "Semi" means half.

![Three portraits with the limit cycle drawn as an orange ring. Stable: paths from inside and outside wind onto it. Unstable: paths leave it on both sides. Semi-stable: paths from outside wind onto it, and paths from inside leave it for the origin.](images/ct-lc-three-types.svg)

The orange ring is the limit cycle each time. Follow the blue arrows on both sides of it before you read on. The next parts work out all three.

## Describing a point by distance and angle
<!-- bite: 2b9a3fe9-9d3e-4fbc-96b5-06e7ecde7ec9 -->
To study loops, $x_1$ and $x_2$ are awkward. For a ring, it is easier to say how far out you are and which way you are facing. These are called **polar coordinates**.

![The point (3, 4). It is 3 across and 4 up. It is also 5 away from the origin, at the angle theta.](images/ssg531-polar-point.svg)

- $r$ is the distance from the origin. By Pythagoras, $r^2 = x_1^2 + x_2^2$. For $(3, 4)$, $r = 5$.
- $\theta$ ("theta") is the angle, turning anticlockwise from the $x_1$ axis.
- To go back: $x_1 = r\cos\theta$ and $x_2 = r\sin\theta$.

Now a ring is just "$r$ stays the same".

## How fast the distance and the angle change
<!-- bite: 050d73e3-2315-48e5-979b-c022bd8b608f -->
With $r$ and $\theta$, one question decides everything: **is $r$ growing or shrinking?** So we need $\dot{r}$. [[control-theory/89-phase-plane-3|Lesson 89]] worked out how to get it, and $\dot\theta$ too:

$$r\dot{r} = x_1\dot{x}_1 + x_2\dot{x}_2, \qquad \dot\theta = \frac{x_1\dot{x}_2 - x_2\dot{x}_1}{r^2}$$

Try them at $(3, 4)$, for a state moving with $\dot{x}_1 = 1$ and $\dot{x}_2 = 0$, straight to the right. There, $r = 5$.

- $5\dot{r} = 3(1) + 4(0) = 3$, so $\dot{r} = 0.6$. It is positive: the point is moving away from the origin.
- $\dot\theta = \frac{3(0) - 4(1)}{25} = -0.16$. It is negative: the point is turning clockwise.

That is all we need. The sign of $\dot{r}$ says out or in, and the sign of $\dot\theta$ says which way round.

## Example 1a: a stable limit cycle
<!-- bite: 024f1828-6851-4df6-89dd-17162f52bc6f -->

$$\dot{x}_1 = x_2 - x_1(x_1^2 + x_2^2 - 1), \qquad \dot{x}_2 = -x_1 - x_2(x_1^2 + x_2^2 - 1)$$

It looks messy. In polar form it becomes two short rules (shown a little later):

$$\dot{r} = -r(r^2 - 1), \qquad \dot\theta = -1$$

The angle turns steadily, clockwise because of the minus. Now test $r$ on the ring, inside it and outside it.

- **On the ring**, $r = 1$: $\dot{r} = -1(1 - 1) = 0$. The state stays on it.
- **Inside**, $r = 0.5$: $\dot{r} = -0.5(0.25 - 1) = -0.5(-0.75) = +0.375$. It grows.
- **Outside**, $r = 1.5$: $\dot{r} = -1.5(2.25 - 1) = -1.5(1.25) = -1.875$. It shrinks.

Both sides move towards $r = 1$, so **the unit circle is a stable limit cycle**. (The unit circle is the ring with $r = 1$.)

## Seeing example 1a
<!-- bite: af582ea8-f12f-4144-aff7-0d9894bc4b92 -->
Here is the rule $\dot{r} = -r(r^2 - 1)$ as a graph.

![The speed of r plotted against r. Below r = 1 it is positive, so r grows. Above r = 1 it is negative, so r shrinks. Both arrows point at the ring.](images/ssg531-ring-stable.svg)

Where the curve is above the line, $r$ grows. Where it is below, $r$ shrinks. Both arrows point at the ring, so start anywhere except the origin and you end on it.

How long is one trip round? A full turn is $2\pi$ radians, at 1 radian per second. So $T = \frac{2\pi}{1} = \mathbf{6.28}$ seconds.

## Example 1a: where the polar form comes from
<!-- bite: e66bbc7d-b9e0-4527-8ba8-0af95f3107a2 -->
To keep the lines short, call $k = x_1^2 + x_2^2 - 1$, which is $r^2 - 1$. The rules become $\dot{x}_1 = x_2 - kx_1$ and $\dot{x}_2 = -x_1 - kx_2$.

**The distance.**

$$\begin{aligned}
r\dot{r} &= x_1\dot{x}_1 + x_2\dot{x}_2 &&\text{the formula} \\
r\dot{r} &= x_1(x_2 - kx_1) + x_2(-x_1 - kx_2) &&\text{put the two rules in} \\
r\dot{r} &= x_1x_2 - kx_1^2 + x_2(-x_1 - kx_2) &&\text{open the first bracket} \\
r\dot{r} &= x_1x_2 - kx_1^2 - x_1x_2 - kx_2^2 &&\text{open the second bracket} \\
r\dot{r} &= -kx_1^2 - kx_2^2 &&\text{the } x_1x_2 \text{ terms cancel} \\
r\dot{r} &= -k(x_1^2 + x_2^2) &&\text{take out } -k \\
r\dot{r} &= -kr^2 &&\text{since } x_1^2 + x_2^2 = r^2 \\
\dot{r} &= -kr &&\text{divide both sides by } r \\
\dot{r} &= -r(r^2 - 1) &&\text{put } k = r^2 - 1 \text{ back}
\end{aligned}$$

**The angle.**

$$\begin{aligned}
\dot\theta &= \frac{x_1\dot{x}_2 - x_2\dot{x}_1}{r^2} &&\text{the formula} \\
\dot\theta &= \frac{x_1(-x_1 - kx_2) - x_2(x_2 - kx_1)}{r^2} &&\text{put the two rules in} \\
\dot\theta &= \frac{-x_1^2 - kx_1x_2 - x_2(x_2 - kx_1)}{r^2} &&\text{open the first bracket} \\
\dot\theta &= \frac{-x_1^2 - kx_1x_2 - x_2^2 + kx_1x_2}{r^2} &&\text{open the second bracket} \\
\dot\theta &= \frac{-x_1^2 - x_2^2}{r^2} &&\text{the } kx_1x_2 \text{ terms cancel} \\
\dot\theta &= \frac{-(x_1^2 + x_2^2)}{r^2} &&\text{take out the minus} \\
\dot\theta &= \frac{-r^2}{r^2} &&\text{since } x_1^2 + x_2^2 = r^2 \\
\dot\theta &= -1 &&\text{cancel } r^2
\end{aligned}$$

## Examples 1b and 1c: unstable and semi-stable
<!-- bite: fc1f4aa6-770f-4e86-95a1-ce6c545a5fd5 -->

**Example 1b.** Flip the sign: $\dot{r} = r(r^2 - 1)$, $\dot\theta = -1$. The ring is still at $r = 1$.

- **Inside**, $r = 0.5$: $\dot{r} = 0.5(0.25 - 1) = 0.5(-0.75) = -0.375$. It shrinks, away from the ring.
- **Outside**, $r = 1.5$: $\dot{r} = 1.5(2.25 - 1) = 1.5(1.25) = +1.875$. It grows, away from the ring.

Both sides leave: an **unstable limit cycle**. Inside paths fall to the origin, and outside paths run off.

**Example 1c.** Square the bracket: $\dot{r} = -r(r^2 - 1)^2$, $\dot\theta = -1$. A square is never negative, so the minus in front makes $\dot{r}$ negative on both sides.

- **Inside**, $r = 0.5$: $\dot{r} = -0.5(-0.75)^2 = -0.5(0.5625) = -0.28$. It shrinks, away from the ring.
- **Outside**, $r = 1.5$: $\dot{r} = -1.5(1.25)^2 = -1.5(1.5625) = -2.34$. It shrinks, towards the ring.

One side comes and the other leaves: a **semi-stable limit cycle**.

## Seeing examples 1b and 1c
<!-- bite: 3def86ab-f108-4cf0-9179-cdde0623d1d2 -->
![Left, example 1b: both arrows point away from r = 1. Right, example 1c: both arrows point to smaller r, so the outside one comes to r = 1 and the inside one leaves it.](images/ssg531-ring-unstable-semi.svg)

On the left, the curve goes up through the line at $r = 1$, so the arrows point away from each other. On the right, it only touches the line and goes back down, so both arrows point the same way.

That gives you a quick way to remember them. The curve comes down through the line: stable. It goes up through it: unstable. It touches and turns back: semi-stable.

## The recipe for polar systems
<!-- bite: 807b13c0-b442-439c-bde0-f5fe6e8f8c7c -->

All three examples went the same way. For any system $\dot{r} = g(r)$ with $\dot\theta$ constant:

1. Find where $g(r) = 0$, leaving out $r = 0$. Each answer is a ring.
2. Pick one number just inside the ring and one just outside it. Work out the sign of $g$ at each.
3. Read the type from the table.
4. If you need the period, divide a full turn by the turning speed, without its sign: $T = \frac{2\pi}{|\dot\theta|}$.

| Inside | Outside | Type |
| --- | --- | --- |
| $+$ (grows) | $-$ (shrinks) | stable |
| $-$ (shrinks) | $+$ (grows) | unstable |
| same sign | same sign | semi-stable |

If there is more than one ring, keep your two test numbers close, so you don't jump over the next ring. And always test **both** sides: from one side alone, a semi-stable ring can look stable.

## Check your understanding
<!-- bite: 6330b72c-f9f2-4553-88f3-7528c16b56d5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3a6d0f91" -->
   A system in polar form is $\dot{r} = r(r - 1)(r - 2)$, $\dot\theta = 1$. What kind of limit cycle is $r = 1$?

   - [x] Stable
   - [ ] Unstable
   - [ ] Semi-stable
   - [ ] Not a limit cycle

   <details><summary>Answer</summary>

   Inside, at $r = 0.5$: $\dot{r} = 0.5(-0.5)(-1.5) = +0.375$. It grows towards 1.

   Outside, at $r = 1.5$: $\dot{r} = 1.5(0.5)(-0.5) = -0.375$. It shrinks towards 1.

   Both sides come to it: stable.

   </details>

2. <!-- q: mcq id="c50e8b27" -->
   A system in polar form is $\dot{r} = r(r - 1)(r - 2)$, $\dot\theta = 1$. What kind of limit cycle is $r = 2$?

   - [ ] Stable
   - [x] Unstable
   - [ ] Semi-stable
   - [ ] Not a limit cycle

   <details><summary>Answer</summary>

   Inside, at $r = 1.5$: $\dot{r} = 1.5(0.5)(-0.5) = -0.375$. It shrinks, away from 2.

   Outside, at $r = 2.5$: $\dot{r} = 2.5(1.5)(0.5) = +1.875$. It grows, away from 2.

   Both sides leave it: unstable.

   </details>

3. <!-- q: mcq id="9f2c4e60" -->
   $\dot{r} = r(r - 1)^2$, $\dot\theta = 1$. What kind of limit cycle is $r = 1$?

   - [ ] Stable
   - [ ] Unstable
   - [x] Semi-stable
   - [ ] Not a limit cycle

   <details><summary>Answer</summary>

   Inside, at $r = 0.5$: $\dot{r} = 0.5(-0.5)^2 = +0.125$. It grows towards 1.

   Outside, at $r = 1.5$: $\dot{r} = 1.5(0.5)^2 = +0.375$. It grows away from 1.

   One side comes and the other leaves: semi-stable.

   </details>

4. <!-- q: exact id="d17e3b85" answer="2.0944" sigfigs="3" -->
   A circular limit cycle has $\dot\theta = 3$ rad/s. What is its period, in seconds?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T &= \frac{2\pi}{|\dot\theta|} &&\text{a full turn divided by the turning speed} \\
   T &= \frac{2\pi}{3} &&\text{put } \dot\theta \text{ in} \\
   T &= 2.09 \text{ s} &&\text{divide}
   \end{aligned}$$

   </details>

5. <!-- q: open id="64b8a1f3" -->
   Give two reasons a nonlinear oscillator with a stable limit cycle makes a better clock than a linear harmonic oscillator.

   <details><summary>Answer</summary>

   Model answer: First, it always settles to the same amplitude, however you start it. A harmonic oscillator keeps whatever amplitude it started with. Second, it is structurally stable, so small changes in the system don't destroy the rhythm. In a linear centre, any tiny friction or energy gain makes the swing die away or grow.

   </details>

## Before moving on
<!-- bite: 10fc59f0-0bbb-4864-8f49-e37ae0129cbd -->

Find the rings, test the sign of $\dot{r}$ on each side, and read the type.

**Done when** you can do that for a new polar system without looking, and explain why a centre's loops are not limit cycles.

**Next:** [[control-theory/94-limit-cycles-2|94 — Limit Cycles 2: Limit Cycles, Worked]], where you use the recipe on three new systems, including one with two rings.

## Related
<!-- bite: f0b54ed8-06f6-448f-9196-244d357781f8 -->

- Previous: [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]], which ends with a centre that linearising can't judge.
- [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]], an engineer's way to predict limit cycles in a control loop.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: faf190b1-2e0e-433e-8d9e-4a1709886fba -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** rhythms that a system keeps by itself, and their three kinds.

**Where it sits:** lesson 93 of 122, part 1 of 4 on limit cycles. More worked examples are in part 2.

**Source:** F. Abdollahi, *Nonlinear Control*, lecture 2, slides 35 to 41. Pictures and numbers are checked in `scripts/diagrams/control_theory.py`, `control_sweep.py` and `control_ssg531.py`.
