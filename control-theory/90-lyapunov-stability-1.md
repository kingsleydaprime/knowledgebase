---
id: aef9b08d-c908-4ce8-b16f-4bf0f07a8f75
---

# Lyapunov Stability 1: What Stable Means

What does it mean, precisely, for a start near an equilibrium to stay near it — and what else besides staying near could go wrong? Stable in the sense of Lyapunov means starting close keeps you close, and asymptotically stable means you also come back.

## Before you start
<!-- bite: f999ebe3-dc5a-437c-8ba1-52cc95d128e3 -->

You should have read [[control-theory/83-nonlinear-systems|83 — Nonlinear Systems]], and know the eigenvalue stability tests for continuous and discrete linear systems ([[control-theory/56-state-space-2|56 — State Space 2: Solution, Eigenvalues and Conversions]]).

After this lesson you will be able to:

1. state the definitions of stable (in the sense of Lyapunov), asymptotically stable, marginally stable and unstable;
2. explain, with an example, why "every trajectory converges" doesn't mean stable;
3. give the stability conditions for linear systems in continuous and discrete time, including the Jordan-block subtlety;
4. state the conditions for a linear time-varying system.

## Terms used in Lyapunov stability 1
<!-- bite: 9c072ff5-4565-4941-b1d9-d4c7207ff918 -->

1. **Equilibrium**: This is also known as a **steady state**. It is a point $\bar{x}$ where the system, left alone, stays put: $f(\bar{x}, 0, t) = 0$ in continuous time. This lesson shifts coordinates so the equilibrium of interest is the origin.
2. **Stable in the sense of Lyapunov**: This is also known as **stable i.s.L.** It means small starts stay small for ever: for every $\epsilon > 0$ there is a $\delta > 0$ such that starting within $\delta$ of the origin keeps the state within $\epsilon$ for all future time.
3. **Asymptotically stable**: This means stable i.s.L. and, in addition, small starts actually converge to the equilibrium. The basin of starts that converge is the region of attraction.

## More terms used in Lyapunov stability 1
<!-- bite: 4f6f6734-cb7f-4b4b-a6cd-70f6a59269ad -->

4. **Marginally stable**: This means stable i.s.L. but not asymptotically stable — small starts stay near but need not come back, like the frictionless pendulum.
5. **Unstable**: This is simply **not stable i.s.L.** Some arbitrarily small starts escape any given neighbourhood.
6. **State transition matrix $\Phi(t, t_0)$**: This is the matrix that carries a start $x(t_0)$ to $x(t)$ in a time-varying linear system, $x(t) = \Phi(t, t_0)x(t_0)$. Its boundedness (or decay to zero) is the time-varying stability test below.

## Why we need a careful definition
<!-- bite: 24d8926b-4b50-4bab-8cdc-050c7d7ee9b1 -->

The phase plane (lessons 84 to 86) drew stability. That works for two states. For three or more, and to *prove* stability rather than eyeball it, we need a precise definition, and that's what the Russian mathematician Aleksandr Lyapunov gave in 1892. This lesson and the next three follow the MIT course notes on Lyapunov stability that the author studied.

Consider an undriven system, in continuous time (CT) or discrete time (DT):

$$\dot{x}(t) = f(x(t), 0, t) \qquad\text{or}\qquad x(k+1) = f(x(k), 0, k)$$

A point $\bar{x}$ is an **equilibrium** from time $t_0$ if $f(\bar{x}, 0, t) = 0$ for all $t \ge t_0$ (in DT: $f(\bar{x}, 0, k) = \bar{x}$). Start there and you stay there. We always shift coordinates so the equilibrium of interest is at the origin.

## Seeing equilibria in both kinds of time
<!-- bite: e58c75a7-0def-49a7-b70c-faa07483bf54 -->

![Left: x dot = -0.7x, a smooth curve from 1 into 0 and staying at 0 when started there, and right: x(k+1) = 0.5 x(k), dots halving from 1 towards 0 and staying at 0 when started there.](images/sweep-ct-dt-equilibrium.svg)

The two kinds of system side by side. On the left, continuous time, $\dot{x} = -0.7x$: a smooth curve from 1 into 0. On the right, discrete time, $x(k+1) = 0.5x(k)$: dots halving from 1 towards 0.

In both, the green line is a start at the equilibrium 0, and it stays there. In continuous time that's because $f(0) = 0$: no rate of change. In discrete time it's because the next state, $f(0)$, is 0 again. The definitions below ask what happens to starts *near* that line.

## Think of it like this
<!-- bite: ada98aab-7b85-4f19-8e91-4c1ecabcf391 -->

You're balancing a ball in a bowl. "Stable" means: if I promise to only nudge it a tiny bit, you can promise it'll never roll further than some distance you choose, however small. "Asymptotically stable" adds: and it rolls back to the bottom. "Unstable" means no promise is possible: some tiny nudges, eventually, send it far away.

**Where the analogy stops working.** A bowl is simple: things that come back also stay close. The surprising example in this lesson comes back from *everywhere*, yet still counts as unstable, because it takes a long trip on the way.

## The definitions
<!-- bite: 7e43fda9-2b8b-4ea3-bd64-38d9a756a71d -->

**Stable in the sense of Lyapunov** (written "stable i.s.L."): for every $\epsilon > 0$, there's a $\delta_1 > 0$ such that

$$\|x(t_0)\| < \delta_1 \implies \|x(t)\| < \epsilon \quad \text{for all } t \ge t_0$$

In words: you can keep the state inside any small ball of radius $\epsilon$ you like, just by starting inside a small enough ball of radius $\delta_1$.

## Asymptotic, marginal and unstable
<!-- bite: 83ca5e05-7f2c-4341-b791-512731407363 -->

Three more definitions build on the first.

**Asymptotically stable**: stable i.s.L., **and** there's a $\delta_2 > 0$ such that starting within $\delta_2$ makes $x(t) \to 0$.

**Marginally stable**: stable i.s.L. but not asymptotically stable. The frictionless pendulum (lesson 84) is one: small swings stay small, but never die.

**Unstable**: not stable i.s.L.

![Stability in the sense of Lyapunov drawn as two circles around the equilibrium: a trajectory starting inside the small circle of radius delta never leaves the larger circle of radius epsilon; an asymptotically stable one also spirals into the centre.](images/ct-lyap-eps-delta.svg)

## Converging isn't enough
<!-- bite: f3c83a13-6d89-4fe8-9d09-e3cc3534f77b -->

Why does the definition need the first condition at all? Wouldn't "every trajectory goes to the equilibrium" be enough? The MIT notes give a system that shows it isn't. In polar coordinates:

$$\dot{r} = r(1 - r), \qquad \dot\theta = \sin^2(\theta/2)$$

It has two equilibria: the origin, and the point $r = 1$, $\theta = 0$. Every trajectory (except the one sitting at the origin) ends up at $r = 1$, $\theta = 0$.

But that point is **not stable i.s.L.** Start a tiny distance above it, at $r = 1$, $\theta = 0.02$. The radius stays 1, and the angle creeps, then speeds up, all the way round the circle, before slowly settling back. On the way it goes to the far side, a distance 2 from where it ended up. No small starting ball keeps it within a small $\epsilon$.

## Seeing the long trip
<!-- bite: edbca3c8-047c-46fa-92a4-31491c8acb8a -->

Here are the trajectories, including the one that starts just above the equilibrium.

![The system r dot = r(1 minus r), theta dot = sin squared of theta over 2, with trajectories settling onto the unit circle and then travelling round it to (1, 0), including one started at angle 0.02 that goes all the way round through (minus 1, 0) before returning.](images/ct-lyap-attractive-unstable.svg)

Remember this one: **attracting everything is not the same as stable.** That's why asymptotic stability asks for both conditions.

## Linear systems
<!-- bite: 5c8b3d5c-e736-4a09-92ed-e8a2425abbfb -->

For $\dot{x} = Ax$ with diagonalisable $A$, and no input, the solutions are sums of $e^{\lambda_it}$ terms (CT) or $\lambda_i^k$ terms (DT). The origin is the unique equilibrium as long as $A$ has no eigenvalue at 0 (CT) or at 1 (DT); otherwise there's a whole subspace of equilibria. So:

1. **CT asymptotically stable** exactly when $\text{Re}(\lambda_i) < 0$ for every eigenvalue.
2. **DT asymptotically stable** exactly when $|\lambda_i| < 1$ for every eigenvalue.

If some eigenvalue sits on the boundary ($\text{Re} = 0$ in CT, $|\lambda| = 1$ in DT) and the rest are inside, the system is **marginally stable**, with one catch.

## The Jordan-block catch
<!-- bite: b4a93da6-3dcd-42dd-b834-c186028c3adb -->

The same conditions hold for asymptotic stability even when $A$ isn't diagonalisable. But **marginal stability** needs more: every eigenvalue on the boundary must have **Jordan blocks of size 1** (its geometric multiplicity must equal its algebraic multiplicity).

Why: a Jordan block of size 2 on the boundary produces terms like $te^{\lambda t}$. With $\text{Re}(\lambda) = 0$ that's $t$ times something of constant size, which grows without limit. Example: $A = \begin{bmatrix}0 & 1 \\ 0 & 0\end{bmatrix}$ has a double eigenvalue 0 in one block; from $x(0) = [0, 1]^T$ the solution is $x_1 = t$. Unstable, although every eigenvalue has zero real part.

## Linear time-varying systems
<!-- bite: 3e0e7e2a-0ada-4ed4-927d-401fed442a2b -->

When $A$ changes with time, eigenvalues stop telling the story. The solution is $x(t) = \Phi(t, t_0)x(t_0)$, where $\Phi$ is the **state transition matrix**. Straight from the definitions:

1. **Stable i.s.L.** at 0 if $\sup_t\|\Phi(t, t_0)\| = m(t_0) < \infty$: the transition matrix stays bounded.
2. **Asymptotically stable** at 0 if $\|\Phi(t, t_0)\| \to 0$ as $t \to \infty$, for every $t_0$.

## Worked example 1: two decaying modes
<!-- bite: 92d9a484-5f7c-4044-a5d9-bf355cd12550 -->

**Formula.** Modes $e^{\lambda_i t}$ (continuous time) or $\lambda_i^k$ (discrete time); classify by the boundary $\mathrm{Re}\,\lambda_i = 0$ (continuous) or $|\lambda_i| = 1$ (discrete).

**Knowns:** $\dot{x} = Ax$ diagonal with eigenvalues $-2$ and $-0.5$; start $(3, 4)$.

**Want:** the classification, and each mode's value at $t = 1$ s $= ?$

## Worked example 1 continued: both modes decay
<!-- bite: 5663bd06-8b7c-45d0-b611-7b582de03042 -->

**Put in the values:** both eigenvalues sit left of the axis, so the origin is **asymptotically stable**. At $t = 1$: mode 1 is $3e^{-2} = \mathbf{0.41}$, mode 2 is $4e^{-0.5} = \mathbf{2.43}$. The norm falls from $5$ to about $2.46$ — the slow mode ($-0.5$) dominates late, as always.

![Two modes from amplitudes 3 and 4 decaying at rates 2 and 0.5: 3 exp(-2t) is 0.41 at t equals 1 and 4 exp(-0.5t) is 2.43 at t equals 1.](images/ct-w34-57-modes.svg)

## Worked example 2: one discrete mode too big
<!-- bite: cbea5380-6689-4284-b35b-571dd9719de3 -->

**Formula.** Discrete stability needs $|\lambda_i| < 1$ for _every_ mode; the size after $k$ steps is $|\lambda_i|^k$ times the starting amplitude.

**Knowns:** eigenvalues $0.8$ and $-1.2$; both modes start with amplitude 1.

**Want:** the classification, and both mode sizes at step $k = 10$ $= ?$

## Worked example 2 continued: the verdict is unstable
<!-- bite: 9adb9e72-9d19-4e24-b4b5-43440b140627 -->

**Put in the values:** $0.8^{10} = \mathbf{0.107}$ (shrinking inside the unit circle) but $|-1.2|^{10} = 1.2^{10} = \mathbf{6.19}$ (growing, alternating in sign). One mode outside the unit disc makes the whole system **unstable** in discrete time, however tame the other mode is. The negative sign only alternates the growth; the size decides.

![Discrete mode sizes against step k: 0.8 to the k shrinking below the size-1 boundary while minus 1.2 to the k grows to 6.19 at k equals 10.](images/ct-w34-57-dt-modes.svg)

## Worked example 3: escaping epsilon from a Jordan block
<!-- bite: 36319a5a-c47d-4db8-8171-7f7c0e771099 -->

**Formula.** For $A = \begin{bmatrix}0 & 1 \ 0 & 0\end{bmatrix}$ from $x(0) = [0, 0.1]^T$: $x_2 = 0.1$ constant and $x_1(t) = 0.1t$.

**Knowns:** start distance $0.1$ from the origin; demand $\epsilon = 1$.

**Want:** the time this arbitrarily small start spends leaving the $\epsilon$-ball $= ?$

## Worked example 3 continued: no delta saves it
<!-- bite: 860eb81b-8557-415c-a101-8b533a333cf2 -->

**Put in the values:** $x_1 = 1$ at $t = 1/0.1 = \mathbf{10}$ **s**. Halve the start to $0.05$ and the escape merely doubles to 20 s — it still happens. So no $\delta$ keeps starts within $\epsilon = 1$ for ever: **unstable**, even though both eigenvalues are 0. That is the size-2 Jordan block on the boundary doing its $te^{\lambda t}$ damage.

![A straight growth line x1 equals 0.1 t crossing the dashed epsilon equals 1 band at t equals 10 seconds, from a start only 0.1 away.](images/ct-w34-57-jordan.svg)

## Worked example 4: a centre keeps its radius
<!-- bite: 278ef45d-0442-4ec6-99df-35b9363b456b -->

**Formula.** Eigenvalues $\pm 2j$ (blocks of size 1) give $x(t) = (\cos 2t, \sin 2t)$ from $(1, 0)$; the norm is $\sqrt{\cos^2 2t + \sin^2 2t}$.

**Knowns:** start $(1, 0)$, radius demanded small.

**Want:** the norm at $t = \pi/4$ and the classification $= ?$

## Worked example 4 continued: marginal, honestly
<!-- bite: 1dc9f91e-1dfb-4eba-b5bd-548c2151442a -->

**Put in the values:** at $t = \pi/4$, $x = (0, 1)$ and the norm is still $\mathbf{1}$ — and at every other time too. Small starts stay at their own size for ever but never converge: **marginally stable**. Contrast worked example 3: same "on the boundary" eigenvalues, opposite verdict, decided entirely by the Jordan block size.

![A circular orbit of radius 1 for eigenvalues plus or minus 2j, with the norm against time flat at 1.](images/ct-w34-57-centre.svg)

## Common pitfalls
<!-- bite: 84936b62-be04-46b0-ba32-4bbe494de17c -->

1. **Treating "all trajectories converge" as stability.** It also needs staying close.
2. **Calling repeated eigenvalues on the axis marginally stable.** Only if their Jordan blocks are size 1.
3. **Using the CT test on DT systems.** DT uses $|\lambda| < 1$.
4. **Using eigenvalues for a time-varying $A$.** Use the transition matrix.

## Common pitfalls continued: definitions bite back
<!-- bite: d58a98da-3604-49f8-8965-303e1b1957a9 -->

5. **Forgetting that $\epsilon$ is _every_ radius you name.** Stability is a promise for each $\epsilon > 0$ with its own $\delta$; checking one convenient $\epsilon$ (worked example 3 used 1) proves nothing by itself.
6. **Calling boundedness asymptotic stability.** A centre's orbits are bounded and stay close, but the norm never falls (worked example 4): marginally stable, not asymptotically.

## Limits: definitions are local and norm-aware
<!-- bite: c392462b-af10-47e4-b040-fd5409f6eaeb -->

- **Undriven, equilibrium-centred.** The definitions here are for $\dot{x} = f(x, 0, t)$ about an equilibrium (shifted to the origin). Forced responses are a different question (bounded-input stability, lesson 23).
- **Norms change numbers, not verdicts.** The $\epsilon$–$\delta$ balls depend on the norm chosen, but stability itself does not: equivalent norms give equivalent smallness. Report the norm when quoting a $\delta$.
- **Local by default.** "Asymptotically stable" here means _some_ $\delta_2 > 0$ of starts converge. How large that basin is belongs to lesson 92.
- **Linear tests are exact only for linear systems.** Eigenvalue and Jordan conditions classify $\dot{x} = Ax$ completely; for nonlinear systems they feed lesson 93's indirect method, with a centre case it cannot decide.

## Check your understanding
<!-- bite: 9d49edec-693e-41af-a2a0-9bdbadb3f78c -->

Try each one before you open the answer.

1. <!-- q: mcq id="2c7b9e04" -->
   $\dot{x} = Ax$ with $A = \begin{bmatrix}-1 & 0 \\ 0 & 0\end{bmatrix}$. What is the origin?

   - [ ] Asymptotically stable
   - [x] Marginally stable
   - [ ] Unstable
   - [ ] Not an equilibrium

   <details><summary>Answer</summary>

   Eigenvalues $-1$ and $0$; the zero eigenvalue has a block of size 1, so $x_2$ just stays constant. Stable i.s.L. but not asymptotically: marginal. (In fact every point on the $x_2$ axis is an equilibrium.)

   </details>

2. <!-- q: mcq id="8e1f4a39" -->
   $\dot{x} = Ax$ with $A = \begin{bmatrix}0 & 1 \\ 0 & 0\end{bmatrix}$. What is the origin?

   - [ ] Asymptotically stable
   - [ ] Marginally stable
   - [x] Unstable
   - [ ] It can't be decided

   <details><summary>Answer</summary>

   A double eigenvalue 0 in one Jordan block of size 2: solutions grow like $t$. Unstable.

   </details>

3. <!-- q: mcq id="d5c03b72" -->
   A discrete-time system has eigenvalues 0.5 and −0.9. What is it?

   - [x] Asymptotically stable
   - [ ] Marginally stable
   - [ ] Unstable, because one eigenvalue is negative
   - [ ] Unstable, because one eigenvalue is near 1 in size

   <details><summary>Answer</summary>

   Both have size less than 1, so asymptotically stable. A negative eigenvalue just makes that mode alternate in sign.

   </details>

4. <!-- q: gap id="6a9e2f15" answers="epsilon|ε;delta|δ" -->
   Stable in the sense of Lyapunov means: for every ___ $> 0$ there is a ___ $> 0$ such that starting within the second keeps the state within the first for ever.

   <details><summary>Answer</summary>

   For every $\epsilon$ there is a $\delta$.

   </details>

5. <!-- q: open id="b30d7c68" -->
   In the system $\dot{r} = r(1 - r)$, $\dot\theta = \sin^2(\theta/2)$, every trajectory ends at $(1, 0)$. Explain why that point is still called unstable.

   <details><summary>Answer</summary>

   Stability i.s.L. needs small starts to stay close. A start just above $(1, 0)$, at angle 0.02, travels all the way round the unit circle, reaching $(-1, 0)$, distance 2 away, before coming back. However small the starting ball, some trajectory from it goes that far, so no $\delta$ works for a small $\epsilon$.

   </details>

## Check your understanding: worked problems
<!-- bite: e8e827de-2c61-47bf-8d8c-e7b21ac4c253 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="2e80dca6" answer="0.0996" sigfigs="2" -->
   A mode $2e^{-3t}$ starts with amplitude 2. What is its value at $t = 1$ s?

   <details><summary>Answer</summary>

   $2e^{-3} = \mathbf{0.0996} \approx 0.10$.

   </details>

2. <!-- q: exact id="3fc31d5c" answer="0.3487" sigfigs="3" -->
   A discrete mode multiplies by $-0.9$ each step from amplitude 1. What is its size after 10 steps?

   <details><summary>Answer</summary>

   $0.9^{10} = \mathbf{0.349}$ (the sign alternates; the size is what matters).

   </details>

3. <!-- q: mcq id="754d135e" -->
   $A$ has a boundary eigenvalue 0 in a single Jordan block of size 3, all other eigenvalues left of the axis. The origin is:

   - [ ] Marginally stable
   - [x] Unstable: $t^2 e^{0\cdot t}$ terms grow without limit
   - [ ] Asymptotically stable
   - [ ] Undecidable without $A$ itself

   <details><summary>Answer</summary>

   Blocks larger than size 1 on the boundary produce polynomial growth ($t$, $t^2$ terms). Only size-1 boundary blocks give marginal stability.

   </details>

4. <!-- q: sketch id="ea932391" -->
   Sketch the $\epsilon$–$\delta$ picture for stability in the sense of Lyapunov: two circles around the equilibrium and a trajectory that starts inside the small one.

   <details><summary>Answer</summary>

   ![Answer sketch: an inner circle of radius delta and an outer circle of radius epsilon around the equilibrium, with a trajectory starting inside the inner circle and spiralling to the centre without leaving the outer one.](images/ct-lyap-eps-delta.svg)

   What to check:
   - Two concentric circles: the start must lie in the small ($\delta$) one.
   - The trajectory never leaves the large ($\epsilon$) one.
   - For asymptotic stability it also ends at the centre.

   </details>

## Before moving on
<!-- bite: 6bdbba04-d3df-4fae-9f81-f6308a5a5e2b -->

You can state the definitions precisely and apply them to linear systems. **Next:** [[control-theory/91-lyapunov-stability-2|91 — Lyapunov Stability 2: The Direct Method]], which proves stability of nonlinear systems without solving them.

## Related
<!-- bite: 095fc662-42d6-4696-b125-8fd11f02f5ae -->

- Previous: [[control-theory/89-lienards-equation-and-relaxation-oscillations|89 — Liénard's Equation and Relaxation Oscillations]] — the cycles whose stability these definitions make precise.
- [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]: BIBO stability for transfer functions.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: ec2d04cc-09eb-4dcb-ba9e-ba11b395c60c -->

**Level:** Advanced. **Covers:** equilibria in CT and DT, stability i.s.L., asymptotic and marginal stability, the unstable-but-attracting example, linear stability tests and the Jordan-block condition, and time-varying systems.

**Where it sits:** lesson 90 of 105, part 1 of 4 on lyapunov stability.

**Source:** the author's notes from M. Dahleh, M. A. Dahleh and G. Verghese, *Lectures on Dynamic Systems and Control*, chapter 13, "Internal (Lyapunov) Stability", MIT OpenCourseWare 6.241J (sections 13.1 to 13.3). Figures computed in `scripts/diagrams/control_theory.py`.
