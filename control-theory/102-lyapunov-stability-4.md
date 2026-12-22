---
id: 93aee62d-384d-4c37-beb8-60567c0ae8bb
---

# Lyapunov Stability 4: The Direct Method, Worked

**Lyapunov's direct method proves stability by finding an energy-like function $V$ that is positive everywhere except at the equilibrium and never increases along the motion.**

## Before you start
<!-- bite: 1809a80a-7c46-43b6-b11d-3d06a9df8050 -->

You should have read [[control-theory/101-lyapunov-stability-3|101 — Lyapunov Stability 3: The Direct Method]], which covered proving stability with an energy-like function that never increases. This lesson carries straight on from it.

## What the direct method is
<!-- bite: e70f99cd-3afd-4bb3-b971-040f1d2db4ac -->

Lyapunov Stability 3 gave you Lyapunov's theorem and $\dot{V}$. What does it prove on real systems, and where does it say nothing?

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

**Put in the values:** $V(1,2) = \tfrac12(4) + 10(1-\cos 1) = 2 + 4.597 = \mathbf{6.60}$. Frictionless, $\dot{V} = 0$ at _every_ point (the terms cancel exactly): stable i.s.L. only, and a simulated trajectory from $(1,2)$ keeps $V = 6.60$ throughout. With $D = 0.5$, $\dot{V} = -0.5x_2^2 = \mathbf{-2}$ at $(1,2)$ — but $\dot{V} = 0$ whenever $x_2 = 0$, so the theorem alone still gives only stability i.s.L. [[control-theory/103-lyapunov-stability-5|Lesson 103]]'s LaSalle argument finishes that case.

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
- **Where the signs hold is where the verdict lives.** $V$ lpd and $\dot{V}$ negative definite only need to hold in the region you claim; outside it, nothing is promised ([[control-theory/103-lyapunov-stability-5|lesson 103]] estimates that region).
- **Semidefinite $\dot{V}$ is a beginning, not an end.** Mechanical damping often gives $\dot{V} \le 0$ only; LaSalle's principle ([[control-theory/103-lyapunov-stability-5|lesson 103]]) is the standard upgrade.
- **Smoothness is assumed.** The chain-rule computation needs $V$ differentiable (or the argument redone piecewise, as with saturations).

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

   $\dot{V} \le 0$ with zeros away from the origin gives stability i.s.L.; asymptotic stability needs LaSalle's argument ([[control-theory/103-lyapunov-stability-5|lesson 103]]) or a better $V$.

   </details>

## Before moving on
<!-- bite: 5823c06e-3d32-47e9-9cf6-8d10a4186176 -->

You can compute $\dot{V}$ and use Lyapunov's theorem. **Next:** [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]], which goes from "near the origin" to "everywhere", and handles the damped pendulum.

## Related
<!-- bite: 2e0e9207-23b0-438b-9c1a-bbb35f36329c -->

- Previous: [[control-theory/101-lyapunov-stability-3|101 — Lyapunov Stability 3: The Direct Method]] — proving stability with an energy-like function that never increases.
- [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]]: where linearisation fails.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 195f4233-367b-4f8c-b200-24543946fbfa -->

**Level:** Advanced. **Covers:** $\dot{V}$ along a computed trajectory, a sector energy with numbers, and pendulum energy with and without friction.

**Where it sits:** lesson 102 of 122, part 4 of 8 on lyapunov stability.

**Source:** the author's notes from Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (section 13.4, examples 13.2 and 13.6), MIT OpenCourseWare 6.241J. Figure computed in `scripts/diagrams/control_theory.py`.
