---
id: 0702cc16-b3cf-493d-8a55-819850d3f129
---

# Lyapunov Stability 2: The Direct Method

How can stability be proved for a system whose solution cannot be written down? Lyapunov's direct method proves an equilibrium stable by finding an energy-like function that never increases along the system's motion, without ever solving the equations.

## Before you start
<!-- bite: 2ceb80e5-6b52-4e39-8748-fb04900eb869 -->

You should have read [[control-theory/90-lyapunov-stability-1|90 — Lyapunov Stability 1: What Stable Means]], and be able to differentiate a function of several variables with the chain rule.

After this lesson you will be able to:

1. define locally positive definite and semidefinite functions;
2. compute $\dot{V}$, the rate of change of $V$ along trajectories, without solving the system;
3. state Lyapunov's theorem and use it to prove stability or asymptotic stability;
4. explain why failing to find a Lyapunov function proves nothing.

## What the direct method is
<!-- bite: 2858065f-2d07-4dc8-947a-246bd52dff9f -->

For a nonlinear system $\dot{x} = f(x)$ with an equilibrium at the origin, there's usually no formula for the trajectories, so we can't check the definitions of lesson 90 directly. Lyapunov's idea: **don't follow the trajectories; watch one number change along them.**

Take a scalar function $V(x)$ that's zero at the origin and positive everywhere else nearby: think of it as an **energy**. Work out how fast $V$ changes as the state moves. If it always decreases, the energy is draining away, and since it can't go below zero, it must drain to zero: the state goes to the origin.

It's called the **direct** method to contrast it with Lyapunov's **indirect** method, which looks at the linearisation instead (lesson 93).

## Think of it like this
<!-- bite: 3f0bd99a-dd63-43e6-84d9-cb062a601b5c -->

A ball rolls inside a bowl with a little friction. You don't need to calculate its path to know where it ends up: its height can only go down, the bottom is the lowest point, so it ends at the bottom. Lyapunov's method is exactly that argument, with "height" replaced by any function shaped like a bowl.

**Where the analogy stops working.** For a real ball, the bowl's shape is its actual height. For a system, *you* choose the bowl, and choosing a shape that works is the hard part: a bad choice proves nothing, even if the system is perfectly stable.

## Terms used in the direct method
<!-- bite: 1365f6ce-fa0c-4844-944e-03acaf471f11 -->

1. **Lyapunov function $V(x)$**: This is also known as a **Lyapunov candidate** before it is verified. It is a scalar, energy-like function, zero at the equilibrium and positive near it, whose rate of change along trajectories you can check for sign.
2. **Positive definite**: A function is **locally positive definite (lpd)** near the origin when $V(0) = 0$ and $V(x) > 0$ for small nonzero $x$: a bowl shape. **Locally positive semidefinite (lpsd)** allows flat parts where $V = 0$ away from the origin.
3. **$\dot{V}$ along trajectories**: This is the derivative of $V$ computed from the state and the vector field, $\dot{V} = \sum_i \frac{\partial V}{\partial x_i} f_i(x)$, without solving for the trajectory. It is **negative definite** when $\dot{V} < 0$ away from the origin, and only **negative semidefinite** when $\dot{V} \le 0$ with equality somewhere away from it.

## Positive definite functions
<!-- bite: 3657d10b-710a-4606-8d86-c46bf426db4b -->

Let $V$ be a continuous function from $\mathbb{R}^n$ to $\mathbb{R}$.

1. **Locally positive definite (lpd)**: $V(0) = 0$, and $V(x) > 0$ for $0 < \|x\| < r$, for some $r$. Near the origin it looks like a bowl.
2. **Locally positive semidefinite (lpsd)**: the same with $V(x) \ge 0$: a bowl that may have flat parts.
3. **Locally negative definite (lnd)** and **negative semidefinite (lnsd)**: $-V$ is lpd or lpsd.

A good mental picture: near the origin, the contours $V(x) = c$ of an lpd function are a nested set of closed curves around the origin, smaller $c$ inside.

For example, $x_1^2 + x_2^2$ is lpd; $x_1^2$ alone is only lpsd (it's zero all along the $x_2$ axis); $x_1^2 - x_2^2$ is neither.

## The derivative along trajectories
<!-- bite: baa08223-82a0-4d43-827f-b437edc3ff2e -->

Here's the trick that avoids solving anything. By the chain rule, the rate of change of $V$ along a trajectory is

$$\dot{V}(x) = \frac{dV}{dx}\dot{x} = \frac{dV}{dx}f(x) = \frac{\partial V}{\partial x_1}f_1(x) + \cdots + \frac{\partial V}{\partial x_n}f_n(x)$$

Everything on the right is known at every point $x$. So $\dot{V}$ is just a function of $x$, which you can check for sign.

**A Lyapunov function** for the system is an lpd function $V$ whose $\dot{V}$ is lnsd: the energy never increases.

## Seeing V fall along a trajectory
<!-- bite: c3d27031-1f45-40c1-91b4-7dff5178256e -->

![The damped pendulum with V = x2²/2 + 10(1 - cos x1), level curves and the trajectory from (2, 0) crossing them inwards on the left, and V along the trajectory falling from 14.16 with its measured slope matching V dot = -0.5 x2² on the right.](images/sweep-vdot-along.svg)

The damped pendulum, with $V = \tfrac12x_2^2 + 10(1 - \cos x_1)$, its energy. On the left, the trajectory from $(2, 0)$ crosses the level curves of $V$, always inwards.

On the right, purple is $V$ along that trajectory, falling from 14.16. The dots are its slope, measured from the purple curve. The grey line is $\dot{V} = -0.5x_2^2$, worked out at each state from the formula, without ever knowing the trajectory in advance. They match. That's the point of the trick: the sign of $\dot{V}$ is read straight off the state.

## Lyapunov's theorem
<!-- bite: af02ce24-4d0c-4fa5-be75-f255900c6cfd -->

**Theorem.** If the system $\dot{x} = f(x)$ has a Lyapunov function, then $x = 0$ is **stable in the sense of Lyapunov**. If in addition $\dot{V}$ is **locally negative definite**, then $x = 0$ is **asymptotically stable**.

The ideas behind the proof:

1. **Stable.** Given $\epsilon$, let $m$ be the smallest value of $V$ on the sphere $\|x\| = \epsilon$. Pick $\delta$ so small that $V < m$ inside the ball of radius $\delta$. A trajectory starting there has $V < m$ for ever (since $V$ never increases), so it can never reach the sphere where $V \ge m$.
2. **Asymptotically stable.** $V$ decreases and is bounded below, so it tends to some $c \ge 0$. If $c > 0$, the state stays outside a small ball where $\dot{V} \le -\gamma < 0$, so $V$ would fall by at least $\gamma t$, eventually below zero: a contradiction. So $c = 0$, and the state goes to the origin.

## Seeing V fall
<!-- bite: 076ecece-d96c-4bfe-9d3c-6479cfb758e0 -->

Here is the picture behind the theorem: a trajectory crossing the level curves of $V$ inwards.

![Level curves of V = x1 squared + x2 squared around the origin, with a trajectory of x1 dot = minus x1 + x2, x2 dot = minus x1 minus x2 crossing each curve inwards as it spirals to the origin, so V keeps falling.](images/ct-lyap-level-sets.svg)

## Example: a sector nonlinearity
<!-- bite: 21273774-ce37-46f1-804b-70143803967a -->

From the MIT notes: $\dot{x} = -g(x)$, where $g$ is any function with the same sign as $x$ (like a saturation curve through the origin). Take the area under $g$ as the energy:

$$V(x) = \int_0^xg(y)\,dy$$

Since $g$ has the sign of $x$, $V$ is lpd. And $\dot{V} = g(x)\dot{x} = -g(x)^2$, which is lnd. So the origin is **asymptotically stable**, for *every* such $g$, without knowing its formula.

## Example: the pendulum's energy
<!-- bite: da3a0397-ed30-4b1e-aff6-351ca8bf71da -->

The frictionless pendulum, mass $M$ on a rod of length $R$: $\dot{x}_1 = x_2$, $\dot{x}_2 = -(g/R)\sin x_1$. Take the total energy, kinetic plus potential:

$$V(x) = \tfrac12MR^2x_2^2 + MgR(1 - \cos x_1)$$

It's zero at the bottom and positive nearby, so lpd. Its derivative:

$$\dot{V} = MgR\sin x_1 \cdot x_2 + MR^2x_2 \cdot \left(-\frac{g}{R}\sin x_1\right) = 0$$

Energy is conserved, so $\dot{V} = 0$, which is lnsd. Conclusion: **stable i.s.L.**, but we can't conclude asymptotic stability. That's right: without friction it swings for ever (lesson 84). Lesson 92 adds friction.

## Seeing energy conserved
<!-- bite: 4721d811-2bc2-4e08-9e78-dc0e52ad7b14 -->

![The frictionless pendulum and its energy V, with level curves and a simulated trajectory from (1.5, 0) running exactly along the level V = 9.29 on the left, and V staying at 9.29 to within a millionth on the right.](images/sweep-energy-levels.svg)

The frictionless pendulum from $(1.5, 0)$, drawn on the level curves of its energy (with $MR^2 = 1$ and $g/R = 10$). The trajectory doesn't cross the level curves at all. It runs along the one at $V = 9.29$ and closes up.

On the right, $V$ stays at 9.29 to within a millionth for the whole run. $\dot{V} = 0$ means the state never goes down to a lower level, so it never settles. It's stable, but not asymptotically stable.

## What the method can and can't do
<!-- bite: 5b012928-5b53-46e7-8400-f56221526ec4 -->

1. **It needs no solution.** For nonlinear systems, where closed-form solutions rarely exist, that's the whole value.
2. **It's sufficient, not necessary.** Failing to find a $V$ proves nothing: the system may be stable and you just haven't found the right function. Finding $V$ is an art. For mechanical systems, energy is the first thing to try. For polynomial systems, **sum-of-squares programming** now searches for $V$ automatically.
3. **It gives regions, not just yes or no.** A level set of $V$ inside the region where $\dot{V} < 0$ is a proven estimate of the region of attraction (lesson 92).

## Worked example 1: V-dot along a computed trajectory
<!-- bite: a4516ccd-8ce4-411f-b95f-47993e9bbe64 -->

**Formula.** $\dot{V} = \frac{\partial V}{\partial x_1}f_1 + \frac{\partial V}{\partial x_2}f_2$ with $V = x_1^2 + x_2^2$.

**Knowns:** $\dot{x}_1 = -x_1 + x_2$, $\dot{x}_2 = -x_1 - x_2$; start $(2, 1)$.

**Want:** $V$ and $\dot{V}$ at the start, and the verdict $= ?$

## Worked example 1 continued: energy draining at rate 10 initially
<!-- bite: 2366fb14-5244-4c64-95bf-db7d6048c109 -->

**Put in the values:** $V(2,1) = 4 + 1 = \mathbf{5}$ and $\dot{V} = 2x_1(-x_1+x_2) + 2x_2(-x_1-x_2) = -2x_1^2 - 2x_2^2 = \mathbf{-10}$ at the start. Since $\dot{V} = -2\|x\|^2 < 0$ everywhere away from the origin, $V$ is a Lyapunov function with locally negative definite derivative: **asymptotically stable**. Simulating from $(2,1)$, $V$ falls from 5 to below 0.05 within 3 s, crossing its level curves inwards throughout.

![Left: the trajectory from (2, 1) spiralling to the origin, and right: V against time falling from 5 with V dot at the start equal to -10.](images/ct-w34-58-vdot-traj.svg)

## Worked example 2: a sector energy with numbers
<!-- bite: 1d74951a-ac8d-42d1-973e-1578020aa7ab -->

**Formula.** For $\dot{x} = -g(x)$ take $V(x) = \int_0^x g(y)\,dy$; then $\dot{V} = -g(x)^2$.

**Knowns:** $g$ is the saturation $g(x) = x$ for $|x| \le 1$, $g(x) = \mathrm{sign}(x)$ beyond.

**Want:** $V$ and $\dot{V}$ at $x = 0.5$ and at $x = 2$, and the verdict $= ?$

## Worked example 2 continued: areas under the saturation
<!-- bite: 07af2670-8afa-420e-a898-784013a8f095 -->

**Put in the values:** $V(0.5) = \int_0^{0.5} y\,dy = \mathbf{0.125}$, with $\dot{V} = -0.5^2 = \mathbf{-0.25}$. And $V(2) = \int_0^1 y\,dy + \int_1^2 1\,dy = 0.5 + 1 = \mathbf{1.5}$, with $\dot{V} = -1^2 = \mathbf{-1}$. $V$ is positive definite and $\dot{V} < 0$ for all $x 
e 0$: **asymptotically stable** for this saturation — and, by the same integral, for every $g$ with the sign of $x$, known or not.

![Left: the saturation curve g rising with slope 1 then flat at 1, and right: its integral V with V(0.5) equals 0.125 and V(2) equals 1.5 marked.](images/ct-w34-58-sector.svg)

## Worked example 3: pendulum energy, with and without friction
<!-- bite: 8e21c7f5-596e-4dce-b629-0f47fba33a60 -->

**Formula.** $V = \tfrac12 x_2^2 + 10(1 - \cos x_1)$ for $\dot{x}_1 = x_2$, $\dot{x}_2 = -10\sin x_1 - Dx_2$.

**Knowns:** the point $(1, 2)$; first $D = 0$, then $D = 0.5$.

**Want:** $V(1,2)$, and $\dot{V}$ there in each case $= ?$

## Worked example 3 continued: zero, then negative semidefinite
<!-- bite: 1f0962bd-71e5-4887-83f0-aead87d202b3 -->

**Put in the values:** $V(1,2) = \tfrac12(4) + 10(1-\cos 1) = 2 + 4.597 = \mathbf{6.60}$. Frictionless, $\dot{V} = 0$ at _every_ point (the terms cancel exactly): stable i.s.L. only, and a simulated trajectory from $(1,2)$ keeps $V = 6.60$ throughout. With $D = 0.5$, $\dot{V} = -0.5x_2^2 = \mathbf{-2}$ at $(1,2)$ — but $\dot{V} = 0$ whenever $x_2 = 0$, so the theorem alone still gives only stability i.s.L. Lesson 92's LaSalle argument finishes that case.

![Energy against time for the frictionless pendulum from (1, 2): the trace stays flat at 6.60, so V dot equals 0 and the motion never settles.](images/ct-w34-58-pendulum-energy.svg)

## Common pitfalls
<!-- bite: 50dc10d7-bf33-460f-93d6-c607424f3cff -->

1. **Forgetting to check that $V$ is positive definite.** $\dot{V} < 0$ means nothing if $V$ isn't a bowl.
2. **Concluding asymptotic stability from $\dot{V} \le 0$.** That only gives stability i.s.L.
3. **Concluding instability because one $V$ failed.** Try another; the method is only sufficient.
4. **Sign slips in $\dot{V}$.** Write out $\partial V/\partial x_i \cdot f_i$ term by term.

## Common pitfalls continued: choosing $V$
<!-- bite: 094cf0c0-e4b7-4c61-a7cb-cf8aa250d4f0 -->

5. **Dropping a chain-rule term.** $\dot{V}$ has one $\frac{\partial V}{\partial x_i} f_i$ summand per state; a missing term routinely flips a sign. Write them out (worked example 1 does).
6. **Demanding $V$ be physical energy.** Any locally positive definite $V$ with the right $\dot{V}$ sign works — worked example 2's integral is energy only by analogy.

## Limits: sufficient, local, and only as good as $V$
<!-- bite: d3dcfabc-bd02-4d10-891d-66a2248a5a2e -->

- **Sufficient, never necessary.** A failed candidate $V$ proves nothing about the system (quiz question 5); instability needs its own argument. What the theorem _does_ give, when it works, is a proof with no trajectory solved.
- **Where the signs hold is where the verdict lives.** $V$ lpd and $\dot{V}$ negative definite only need to hold in the region you claim; outside it, nothing is promised (lesson 92 estimates that region).
- **Semidefinite $\dot{V}$ is a beginning, not an end.** Mechanical damping often gives $\dot{V} \le 0$ only; LaSalle's principle (lesson 92) is the standard upgrade.
- **Smoothness is assumed.** The chain-rule computation needs $V$ differentiable (or the argument redone piecewise, as with saturations).

## Check your understanding
<!-- bite: 043a5537-366a-4f8d-85f8-33d261608c7f -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a1e8c93" -->
   Which function is locally positive definite around the origin of $\mathbb{R}^2$?

   - [ ] $V = x_1^2$
   - [ ] $V = x_1^2 - x_2^2$
   - [x] $V = x_1^2 + 3x_2^2$
   - [ ] $V = x_1 + x_2$

   <details><summary>Answer</summary>

   $x_1^2 + 3x_2^2$ is zero only at the origin and positive elsewhere. $x_1^2$ is zero on the whole $x_2$ axis; the other two take negative values.

   </details>

2. <!-- q: exact id="c2d97f50" answer="-4" accept="−4" -->
   For $\dot{x}_1 = -x_1 + x_2$, $\dot{x}_2 = -x_1 - x_2$ and $V = x_1^2 + x_2^2$, what is $\dot{V}$ at the point $(1, 1)$?

   <details><summary>Answer</summary>

   $\dot{V} = 2x_1(-x_1 + x_2) + 2x_2(-x_1 - x_2) = -2x_1^2 - 2x_2^2$, which is $-4$ at $(1, 1)$.

   </details>

3. <!-- q: mcq id="f8b0e216" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = -x_1 - x_2^3$ with $V = x_1^2 + x_2^2$, $\dot{V} = -2x_2^4$. What does Lyapunov's theorem conclude, on its own?

   - [ ] Asymptotically stable
   - [x] Stable in the sense of Lyapunov
   - [ ] Unstable
   - [ ] Nothing

   <details><summary>Answer</summary>

   $\dot{V} = -2x_2^4$ is only negative semidefinite (zero on the $x_1$ axis), so the theorem gives stability i.s.L. (LaSalle's principle, in lesson 92, upgrades it to asymptotic stability.)

   </details>

4. <!-- q: mcq id="1b7d4f05" -->
   $\dot{x} = -x^3$. With $V = x^2$, what can you conclude?

   - [x] Asymptotically stable, since $\dot{V} = -2x^4$ is negative definite
   - [ ] Only stable i.s.L.
   - [ ] Unstable
   - [ ] Nothing, since the linearisation is zero

   <details><summary>Answer</summary>

   $\dot{V} = 2x(-x^3) = -2x^4 < 0$ for $x \ne 0$: asymptotically stable. The linearisation ($\dot{x} = 0$) can't decide, but the direct method can.

   </details>

5. <!-- q: open id="7e5a02c4" -->
   An engineer tries $V = x_1^2 + x_2^2$ on a system, finds $\dot{V}$ positive at some points near the origin, and declares the system unstable. What's wrong?

   <details><summary>Answer</summary>

   Lyapunov's theorem is only sufficient. One failed candidate shows nothing about the system; a different $V$ might work. To prove instability you'd need a separate instability theorem or another argument.

   </details>

## Check your understanding: worked problems
<!-- bite: f84a172a-94b5-4398-a874-06a75975b394 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="e5ffd9c4" answer="-14" -->
   For $\dot{x}_1 = -2x_1 + x_2$, $\dot{x}_2 = -x_1 - 2x_2$ and $V = x_1^2 + 2x_2^2$, what is $\dot{V}$ at $(1, 1)$?

   <details><summary>Answer</summary>

   $\dot{V} = 2x_1(-2x_1+x_2) + 4x_2(-x_1-2x_2) = -4x_1^2 - 2x_1x_2 - 8x_2^2$, which is $-4 - 2 - 8 = \mathbf{-14}$ at $(1,1)$.

   </details>

2. <!-- q: exact id="052e7594" answer="2" -->
   $g(x) = 2x$ for $|x| \le 1$ and $g(x) = 2\,\mathrm{sign}(x)$ beyond. With $V(x) = \int_0^x g$, what is $V(1.5)$?

   <details><summary>Answer</summary>

   $V(1.5) = \int_0^1 2y\,dy + \int_1^{1.5} 2\,dy = 1 + 1 = \mathbf{2}$.

   </details>

3. <!-- q: exact id="e153bfc5" answer="1.224" sigfigs="3" -->
   For $V = \tfrac12 x_2^2 + 10(1 - \cos x_1)$, what is $V$ at $(0.5, 0)$?

   <details><summary>Answer</summary>

   $V = 0 + 10(1 - \cos 0.5) = 10 \times 0.1224 = \mathbf{1.22}$.

   </details>

4. <!-- q: mcq id="909d8225" -->
   A candidate $V$ is positive definite with $\dot{V} = -x_2^2$ near the origin. Lyapunov's theorem alone concludes:

   - [ ] Asymptotically stable
   - [x] Stable in the sense of Lyapunov only ($\dot{V}$ is merely negative semidefinite)
   - [ ] Unstable
   - [ ] Nothing, since $\dot{V}$ vanishes somewhere

   <details><summary>Answer</summary>

   $\dot{V} \le 0$ with zeros away from the origin gives stability i.s.L.; asymptotic stability needs LaSalle's argument (lesson 92) or a better $V$.

   </details>

## Before moving on
<!-- bite: 0446e795-5c46-439b-8984-dec643e59503 -->

You can compute $\dot{V}$ and use Lyapunov's theorem. **Next:** [[control-theory/92-lyapunov-stability-3|92 — Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time]], which goes from "near the origin" to "everywhere", and handles the damped pendulum.

## Related
<!-- bite: afa4fb02-f5ff-45b4-8f58-8cbb98f5aac9 -->

- Previous: [[control-theory/90-lyapunov-stability-1|90 — Lyapunov Stability 1: What Stable Means]] — the definitions this theorem proves.
- [[control-theory/86-phase-plane-3|86 — Phase Plane 3: Linearising Around an Equilibrium]]: where linearisation fails.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 62f63084-948a-430c-997e-fdd2da71957e -->

**Level:** Advanced. **Covers:** the energy idea, positive definite functions, the derivative along trajectories, Lyapunov's stability theorem and its proof idea, the sector and pendulum examples, and the method's limits.

**Where it sits:** lesson 91 of 105, part 2 of 4 on lyapunov stability.

**Source:** the author's notes from Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (section 13.4, examples 13.2 and 13.6), MIT OpenCourseWare 6.241J. Figure computed in `scripts/diagrams/control_theory.py`.
