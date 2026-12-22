---
id: fc2aa663-0e86-4492-9423-16d3508221a3
---

# Liénard's Equation 1: The Transformation and When a Cycle Exists

**An oscillator that is pushed in the middle and braked at the ends always settles into a swing of one size.**

## Before you start
<!-- bite: 9571abb3-8e78-4d1f-8e4d-bb0d0fec410e -->

Read these first, in this order:

1. [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]], for the slope of $x^3$ and the chain rule.
2. [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]], for reading a path on the phase plane.
3. [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], for what a limit cycle is.
4. [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]], for tests that say whether there is one.

By the end of this lesson you can:

1. write an oscillator in Liénard's form and move it to the Liénard plane;
2. say when Liénard's theorem guarantees a limit cycle, and explain why with energy;
3. explain what a relaxation oscillation is, and why it creeps and then jumps.

## What Liénard's equation is
<!-- bite: b137d513-c54a-4bde-bc6d-9e8bdb57c6bb -->

Push a child on a swing. Your push adds energy. The air and the ropes take energy away. If the swing is small, your push wins and it grows. If it is big, the losses win and it shrinks. So it ends up at one size.

Ordinary friction only takes energy away. Here we need friction that depends on *where* you are: a push in the middle, a brake at the ends.

![A ball swinging left and right. Between minus 1 and 1 it is pushed and gains energy. Outside it is braked and loses energy.](images/ssg531-push-and-brake.svg)

## The definition, and what it means
<!-- bite: 7695e4b8-4722-4aa1-aec3-d9e740d1f217 -->

Here is the equation of that swing:

> **Liénard's equation is $\ddot{x} + f(x)\dot{x} + g(x) = 0$, where $f(x)$ is a damping that depends on position and $g(x)$ is a restoring force.**

Dots everywhere, I know. Take it one piece at a time:

1. $x$ is the position, $\dot{x}$ is the speed, and $\ddot{x}$ is the acceleration (how fast the speed changes).
2. **Damping** is what friction does: it acts on the speed. Here its size is $f(x)$, so it changes with position.
3. A **restoring force** pulls you back to the middle, as a spring does. For a simple spring, $g(x) = x$.

## Terms used in Liénard's equation
<!-- bite: 9528beb6-5a2c-4211-a129-0abb6d57a4d7 -->

1. **Damping function**, $f(x)$: This says how strong the friction is at position $x$. When it is positive, it brakes. When it is negative, it pushes.
2. **Restoring term**, $g(x)$: This is the pull back to the middle. In this lesson $g(x) = x$.
3. **Van der Pol oscillator**: This is the most famous example of Liénard's equation. It came from an old radio circuit.
4. **$\mu$** (a Greek letter, read "mew"): This is a positive number that says how strong the pushing and braking are.

## Think of it like this
<!-- bite: fb76fa1c-dbec-42f2-a5b5-cef32b9ef035 -->

With a strong push and a strong brake, the swing stops looking like a swing. Think of a toilet cistern. It fills slowly through a thin pipe. For a long time nothing exciting happens, the water just creeps up. Then it is flushed, and it empties at once. Then it starts to fill again.

A strong Liénard oscillator moves like that: a long slow creep, then a sudden jump, again and again.

**Where the picture stops working.** Somebody has to press the handle of a cistern. Here nobody presses anything. The slow road simply ends, and the state has nowhere slow left to be. So it jumps.

## The Van der Pol oscillator in Liénard's form
<!-- bite: 4f34348c-a1d9-443b-bd8f-1b122487d3b0 -->

The Van der Pol oscillator from [[control-theory/93-limit-cycles-1|lesson 93]] had $\mu = 1$. For any $\mu > 0$ it is:

$$\ddot{x} - \mu(1 - x^2)\dot{x} + x = 0$$

**What we want:** $f(x) = \ ?$ and $g(x) = \ ?$

Liénard's form has a *plus* in front of $f(x)\dot{x}$, so we must turn the minus into a plus:

$$\begin{aligned}
\ddot{x} - \mu(1 - x^2)\dot{x} + x &= 0 &&\text{the equation} \\
\ddot{x} + \mu(-1)(1 - x^2)\dot{x} + x &= 0 &&\text{write the minus as } +(-1) \\
\ddot{x} + \mu(-1 + x^2)\dot{x} + x &= 0 &&\text{multiply the bracket by } -1 \\
\ddot{x} + \mu(x^2 - 1)\dot{x} + x &= 0 &&\text{write } x^2 \text{ first}
\end{aligned}$$

Compare it with $\ddot{x} + f(x)\dot{x} + g(x) = 0$, one place at a time:

$$f(x) = \mathbf{\mu(x^2 - 1)}, \qquad g(x) = \mathbf{x}$$

## Seeing the damping curve
<!-- bite: 8c244904-333d-48f7-9eb6-f53f86f7a512 -->

Here is $f(x) = \mu(x^2 - 1)$ for $\mu = 5$.

![The damping curve f = 5(x squared minus 1). It is negative between minus 1 and 1, where it pushes, and positive outside, where it brakes.](images/ct-w34-56-fcurve.svg)

Check three places:

- In the middle, $x = 0$: $f = 5(0 - 1) = -5$. Negative, so it **pushes**.
- At $x = 1$: $f = 5(1 - 1) = 0$. It does nothing.
- At $x = 1.5$: $f = 5(2.25 - 1) = 5(1.25) = 6.25$. Positive, so it **brakes**.

The curve looks the same on the left as on the right: $f(-x) = f(x)$. A function like that is called **even**.

## Adding up the damping: F(x)
<!-- bite: 1f16e681-7fae-481f-b983-892aa2230cb3 -->

$f(x)$ is the damping at one place. We also need the **total** damping collected on the way from 0 to $x$. We call it $F(x)$:

$$F(x) = \int_0^x f(s)\,ds$$

The long S means "add up". It is the area between the curve $f$ and the line, where area *below* the line counts as negative.

![Left: the area under the damping curve, negative from 0 to 1 and positive after. Right: the total F, which falls to minus 3.33 at x = 1, comes back to 0 at 1.73 and then keeps rising.](images/ssg531-adding-damping.svg)

## The formula for F(x)
<!-- bite: 8b492498-d53a-479a-9d08-60ccee5af133 -->

Adding up is the opposite of finding a slope. So ask: whose slope is $f$? The slope of $\frac{x^3}{3}$ is $x^2$, and the slope of $x$ is 1. So for $f(x) = \mu(x^2 - 1)$:

$$F(x) = \mu\left(\frac{x^3}{3} - x\right)$$

For $\mu = 5$, this is the purple curve in the last picture. At $x = 0$ it is 0, as it should be: nothing has been collected yet.

## More terms used in Liénard's equation
<!-- bite: 1c93c11e-ff5d-48eb-a904-25b795d679ee -->

These three are about $F$ and its shape.

4. **Integral curve**, $F(x)$: This is the total damping collected from 0 to $x$. For Van der Pol it is a **cubic**, a curve whose highest power is $x^3$.
5. **Fold**: This is a place where the curve $F$ turns round, from rising to falling or from falling to rising. Its slope is 0 there. The slope of $F$ is $f$, so folds are where $f(x) = 0$: at $x = -1$ and $x = 1$.
6. **Slow manifold**: This is the curve $y = F(x)$, when $\mu$ is big. "Manifold" is a grand word for a smooth curve or surface. The state creeps along it.

![The curve F for mu = 5. It has a fold at (minus 1, 3.33) and another at (1, minus 3.33), and it is 0 at minus 1.73, 0 and 1.73.](images/ssg531-folds.svg)

## Where F turns and where it crosses zero
<!-- bite: e032548c-f434-4e8d-b271-ec495b9bcd25 -->

**What we know:** $F(x) = \mu\left(\frac{x^3}{3} - x\right)$ and $\mu = 5$. **What we want:** $F(1) = \ ?$ and the positive $x$ where $F(x) = 0$.

**At the fold, $x = 1$:**

$$\begin{aligned}
F(1) &= 5\left(\frac{1^3}{3} - 1\right) &&\text{put the values in} \\
F(1) &= 5\left(\frac{1}{3} - 1\right) &&\text{cube} \\
F(1) &= 5\left(-\frac{2}{3}\right) &&\text{subtract} \\
F(1) &= -\frac{10}{3} &&\text{multiply} \\
F(1) &= \mathbf{-3.33} &&\text{divide}
\end{aligned}$$

The other fold is the same with the sign turned round: $F(-1) = +3.33$. (When $F(-x) = -F(x)$, the function is called **odd**.)

**Where it crosses zero, for $x > 0$:**

$$\begin{aligned}
5\left(\frac{x^3}{3} - x\right) &= 0 &&F(x) = 0 \\
\frac{x^3}{3} - x &= 0 &&\text{divide both sides by 5} \\
\frac{x^2}{3} - 1 &= 0 &&\text{divide both sides by } x, \text{ which is not 0} \\
\frac{x^2}{3} &= 1 &&\text{add 1 to both sides} \\
x^2 &= 3 &&\text{multiply both sides by 3} \\
x &= \mathbf{1.73} &&\text{the square root of 3}
\end{aligned}$$

We divided $\mu$ away in the second line, so the answer is 1.73 for every $\mu$.

## The Liénard transformation
<!-- bite: 4d9b554c-3572-4269-af47-abd77e034ccf -->

We could draw $x$ against the speed $\dot{x}$, as before. But there is a cleverer choice for the second state: the speed *plus* the damping collected so far.

$$y = \dot{x} + F(x)$$

**The first rule.** We want $\dot{x}$ alone:

$$\begin{aligned}
\dot{x} + F(x) &= y &&\text{the choice we made} \\
\dot{x} &= y - F(x) &&\text{subtract } F(x) \text{ from both sides}
\end{aligned}$$

**The second rule.** We want $\dot{y}$, how fast $y$ changes:

$$\begin{aligned}
\dot{y} &= \ddot{x} + \frac{d}{dt}F(x) &&\text{take the rate of change of each term} \\
\dot{y} &= \ddot{x} + F'(x)\dot{x} &&\text{the chain rule} \\
\dot{y} &= \ddot{x} + f(x)\dot{x} &&\text{the slope of } F \text{ is } f
\end{aligned}$$

Now look at Liénard's equation itself:

$$\begin{aligned}
\ddot{x} + f(x)\dot{x} + g(x) &= 0 &&\text{the equation} \\
\ddot{x} + f(x)\dot{x} &= -g(x) &&\text{subtract } g(x) \text{ from both sides}
\end{aligned}$$

The left side is exactly $\dot{y}$. So:

$$\boxed{\dot{x} = y - F(x), \qquad \dot{y} = -g(x)}$$

The plane with $x$ across and $y$ up is called the **Liénard plane**. For Van der Pol the rules are $\dot{x} = y - \mu\left(\frac{x^3}{3} - x\right)$ and $\dot{y} = -x$.

## Seeing the Liénard plane
<!-- bite: 9fbbd0b1-2c1f-4d07-a144-0010d318461b -->

Why was that choice clever? Because now one curve explains the whole motion. On the curve $y = F(x)$, the first rule gives $\dot{x} = 0$. (A curve where $\dot{x} = 0$ is called the **$x$-nullcline**.) Above it, $x$ grows. Below it, $x$ shrinks.

![The Liénard plane for mu = 5. The limit cycle creeps along the two outer sides of the cubic curve and jumps across at the folds, (1, minus 3.33) and (minus 1, 3.33).](images/ct-w34-56-cubic-cycle.svg)

Follow the purple loop. On the right it creeps down, close to the grey curve. At the fold $(1, -3.33)$ the curve turns back, and the state jumps to the left side. It creeps up, reaches the other fold, and jumps back to the right.

## Relaxation oscillations: what a big μ does
<!-- bite: 406475d6-55ef-4bdc-8836-9d5317420ce0 -->

Only $\mu$ changes here, from 1 to 5.

![Van der Pol for two values of mu. With mu = 1 it is a smooth wave with period 6.66 seconds. With mu = 5 it creeps and jumps, with period 11.61 seconds. The amplitude is about 2 in both.](images/ssg531-mu-compare.svg)

The amplitude (how far it swings) hardly moves: 2.01, then 2.02. The period (the time for one full trip) grows from 6.66 s to 11.61 s, and the smooth wave turns into creep and jump.

> **A relaxation oscillation is a periodic motion made of long, slow phases separated by short, fast jumps.**

It is also called a **slow-fast oscillation**.

## Why it creeps and then jumps
<!-- bite: d372fbe3-256b-4e85-ba3e-0a98726bfc0e -->

Why are there two speeds? Look at the Liénard rules again: $\dot{x} = y - F(x)$ and $\dot{y} = -x$.

For a big $\mu$, $F(x)$ is made of big numbers. So where you are matters a lot:

- **Away from the curve** $y = F(x)$, the difference $y - F(x)$ is big. So $\dot{x}$ is big, and $x$ jumps. $\dot{y} = -x$ stays small, so $y$ hardly changes during the jump.
- **Close to the curve**, $y - F(x)$ is nearly 0. So $\dot{x}$ is small, and the state can only creep.

Try it with $\mu = 5$ at the point $x = 0$, $y = 4$, which is away from the curve. $F(0) = 0$, so $\dot{x} = 4 - 0 = 4$, and $\dot{y} = 0$. It moves straight across: a jump.

At a fold, the curve turns back under the state's feet. The creep is over, and the next jump begins.

## When a limit cycle exists
<!-- bite: 46e9a8bc-bdb6-4a1a-8e0f-a2d5419e86fd -->

You don't need to solve anything to know that the loop is there. You only look at $f$ and $F$.

> **Liénard's theorem: let $g(x) = x$, and let $f$ be continuous and even. Suppose $F(x) = \int_0^x f(s)\,ds$ is negative for $0 < x < p$, zero at $x = p$, and for $x > p$ is positive, never decreasing, and grows without bound. Then the equation has exactly one limit cycle, and it is stable.**

Don't run. It is asking three simple questions:

1. **Is $f$ even?** Is the damping the same on the left and on the right? **Continuous** means its curve has no breaks.
2. **Is $F$ negative at first?** Then small swings get pushed.
3. **Does $F$ cross zero once, at $p$, and then keep rising for ever?** Then big swings get braked, more and more.

Three yeses, and you have one limit cycle that every start is drawn to, except a start exactly at the origin. (The theorem also works for other restoring forces: $g$ must be odd, with the same sign as $x$.)

## Why the theorem works: follow the energy
<!-- bite: f72a3d2a-a752-4f9a-828f-42dfbea26863 -->

Use the energy $E = \frac{1}{2}x^2 + \frac{1}{2}y^2$. It is 0 at the origin and bigger further out. How fast does it change?

$$\begin{aligned}
\dot{E} &= x\dot{x} + y\dot{y} &&\text{the chain rule} \\
\dot{E} &= x(y - F(x)) + y\dot{y} &&\text{put } \dot{x} \text{ in} \\
\dot{E} &= x(y - F(x)) + y(-x) &&\text{put } \dot{y} = -x \text{ in} \\
\dot{E} &= xy - xF(x) + y(-x) &&\text{open the first bracket} \\
\dot{E} &= xy - xF(x) - xy &&\text{multiply the last term} \\
\dot{E} &= -xF(x) &&\text{the } xy \text{ terms cancel}
\end{aligned}$$

![The rate of change of energy for mu = 5. Between minus 1.73 and 1.73 it is positive, so energy goes in. Outside it is negative, so energy goes out.](images/ssg531-energy-in-out.svg)

- **A small swing** stays between $-1.73$ and $1.73$. There $\dot{E}$ is positive (or 0), so energy goes in and the swing grows.
- **A very big swing** spends part of its trip far outside, where it loses a lot of energy. It shrinks.

Somewhere between them, the energy gained in one trip equals the energy lost. That swing repeats itself: it is the limit cycle.

## Worked example: a new Liénard equation
<!-- bite: b6f8fad0-6cc0-45fd-8925-a2f170cac07b -->

**The question.** Does $\ddot{x} + (3x^2 - 2)\dot{x} + x = 0$ have a limit cycle?

**The formula.** $F(x) = \int_0^x f(s)\,ds$, then the three questions.

**What we know:** $f(x) = 3x^2 - 2$ and $g(x) = x$. **What we want:** $F(x) = \ ?$, $p = \ ?$, and the verdict.

**Step 1: find $F$.** The slope of $x^3$ is $3x^2$, and the slope of $2x$ is 2. So $F(x) = x^3 - 2x$, and $F(0) = 0$.

**Step 2: find $p$, where $F$ crosses zero.**

$$\begin{aligned}
x^3 - 2x &= 0 &&F(x) = 0 \\
x^2 - 2 &= 0 &&\text{divide both sides by } x, \text{ which is not 0} \\
x^2 &= 2 &&\text{add 2 to both sides} \\
x &= \mathbf{1.41} &&\text{the square root of 2}
\end{aligned}$$

So $p = 1.41$, and there is only one positive answer.

**Step 3: ask the three questions.**

1. Is $f$ even? $f(-x) = 3(-x)^2 - 2 = 3x^2 - 2 = f(x)$. **Yes.**
2. Is $F$ negative before $p$? Try $x = 1$: $F(1) = 1 - 2 = -1$. It can't change sign before 1.41, because it only crosses there. **Yes.**
3. Does $F$ keep rising after $p$? Try $x = 2$: $F(2) = 8 - 4 = 4$, positive. Its slope is $3x^2 - 2$, which is positive for every $x > 1.41$, and $x^3$ grows without end. **Yes.**

**The verdict: exactly one limit cycle, and it is stable.**

**The Liénard plane rules** are $\dot{x} = y - (x^3 - 2x)$ and $\dot{y} = -x$.

## Seeing the worked example
<!-- bite: ee970a26-53c4-4e91-b21e-73fc137ed00a -->

![Left: F = x cubed minus 2x, negative up to 1.41 and rising after. Right: a path from near the middle and a path from far out both end on the same black loop.](images/ssg531-lienard-example.svg)

On the left, $F$ dips below zero, crosses once at 1.41, and keeps climbing. That is the shape to look for.

On the right, a computer follows two starts. The blue one begins near the middle and grows. The orange one begins far out and shrinks. They end on the same black loop, just as the theorem says.

[[control-theory/95-limit-cycles-3|Lesson 95]]'s Poincaré–Bendixson theorem only promises *at least one* loop. This one promises exactly one, and says it is stable.

## Check your understanding
<!-- bite: 61e45664-2e1c-4108-ae3a-3737f05b00d6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8396eb9f" -->
   The Van der Pol oscillator is $\ddot{x} - \mu(1 - x^2)\dot{x} + x = 0$. With $\mu = 5$, in Liénard form $\ddot{x} + f(x)\dot{x} + g(x) = 0$, what are $f$ and $g$?

   - [ ] $f(x) = 5(1-x^2)$, $g(x) = x$
   - [x] $f(x) = 5(x^2-1)$, $g(x) = x$
   - [ ] $f(x) = 5(x^2-1)$, $g(x) = 5x$
   - [ ] $f(x) = x^2-1$, $g(x) = x$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \ddot{x} - 5(1 - x^2)\dot{x} + x &= 0 &&\text{Van der Pol with } \mu = 5 \\
   \ddot{x} + 5(x^2 - 1)\dot{x} + x &= 0 &&\text{take the minus into the bracket}
   \end{aligned}$$

   Compare it with $\ddot{x} + f(x)\dot{x} + g(x) = 0$: $f(x) = 5(x^2 - 1)$ and $g(x) = x$.

   </details>

2. <!-- q: exact id="0edbe115" answer="15" -->
   An oscillator has the damping $f(x) = 5(x^2 - 1)$. What is $f(2)$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   f(2) &= 5(2^2 - 1) &&\text{put } x = 2 \text{ in} \\
   f(2) &= 5(4 - 1) &&\text{square} \\
   f(2) &= 5(3) &&\text{subtract} \\
   f(2) &= \mathbf{15} &&\text{multiply}
   \end{aligned}$$

   It is positive, so at $x = 2$ the motion is braked hard.

   </details>

3. <!-- q: mcq id="de934537" -->
   What happens to the Van der Pol limit cycle as $\mu$ grows from 1 to 5?

   - [ ] Amplitude roughly doubles, period stays near 6.66 s
   - [x] Amplitude stays near 2, period grows from 6.66 s to 11.61 s, and fast jumps appear
   - [ ] Amplitude shrinks to 1, period halves
   - [ ] The cycle disappears

   <details><summary>Answer</summary>

   The amplitude goes from 2.01 to 2.02, which is almost no change. The period goes from 6.66 s to 11.61 s. The smooth wave becomes a slow creep with fast jumps: a relaxation oscillation.

   </details>

4. <!-- q: open id="c243d80b" -->
   On the Liénard plane, the Van der Pol oscillator with $\mu = 5$ creeps down the right side of the curve $y = F(x)$ and reaches the fold $(1, -3.33)$. What happens next, and why?

   <details><summary>Answer</summary>

   Model answer: it jumps quickly to the left side of the curve, with $y$ hardly changing, and then creeps up that side. At the fold the curve turns back, so there is no slow road left to follow. Away from the curve $\dot{x} = y - F(x)$ is big, so the state is carried across fast until it meets the curve again.

   </details>

5. <!-- q: open id="d4d11e30" -->
   For the Van der Pol oscillator, $F(x) = \mu\left(\frac{x^3}{3} - x\right)$ is negative for $0 < x < 1.73$ and grows without bound after that. In one sentence about energy, why does that give a limit cycle?

   <details><summary>Answer</summary>

   Model answer: small swings gain energy because $F$ is negative near the middle, and big swings lose energy because $F$ is large and positive far out, so both are pushed towards one size in between, and that is the limit cycle.

   </details>

## Before moving on
<!-- bite: c2c22159-afaa-4cdf-a644-766fcf40d058 -->

Find $f$, add it up to get $F$, and look at the shape: below zero first, one crossing, then up for ever. That shape means one stable limit cycle.

**Done when** you can do the worked example without looking, and explain to a friend why the state jumps at a fold.

**Next:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]], where you measure the creep and the jumps yourself.

## Related
<!-- bite: 43da4f68-329d-469c-bff3-1c0e1cdd3555 -->

- Previous: [[control-theory/96-limit-cycles-4|96 — Limit Cycles 4: Existence Tests, Worked]], with the general tests for a loop.
- [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], where the Van der Pol oscillator first appears.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: ed4a6733-d629-47cb-a1b9-314fa581ae68 -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** Liénard's equation, the Liénard transformation, relaxation oscillations, and the theorem that says when there is a limit cycle.

**Where it sits:** lesson 97 of 122, part 1 of 2 on Liénard's equation, and the last topic before Lyapunov stability. More worked examples are in part 2.

**Source:** the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Pictures and numbers are checked in `scripts/diagrams/control_wave34.py` and `control_ssg531.py`.
