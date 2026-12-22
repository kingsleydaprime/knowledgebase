---
id: afa10b1c-d4b9-4080-9693-af9bc12271d9
---

# Lyapunov Stability 2: Stability Definitions, Worked

**Stable, asymptotically stable and unstable are the three precise verdicts on what happens to a start near an equilibrium.**

## Before you start
<!-- bite: 404f756c-c67b-4190-8c3f-e4de793f5038 -->

You should have read [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]], which covered exactly what "stable" means, and why converging isn't enough. This lesson carries straight on from it.

## What the stability definitions are
<!-- bite: 4c3b1159-7a6f-4a23-a738-76397280e869 -->

Lyapunov Stability 1 pinned down stable, asymptotically stable and unstable. Can you apply the definitions to systems right on the borderline?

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

- **Undriven, equilibrium-centred.** The definitions here are for $\dot{x} = f(x, 0, t)$ about an equilibrium (shifted to the origin). Forced responses are a different question (bounded-input stability, [[control-theory/23-stability-1|lesson 23]]).
- **Norms change numbers, not verdicts.** The $\epsilon$–$\delta$ balls depend on the norm chosen, but stability itself does not: equivalent norms give equivalent smallness. Report the norm when quoting a $\delta$.
- **Local by default.** "Asymptotically stable" here means _some_ $\delta_2 > 0$ of starts converge. How large that basin is belongs to [[control-theory/103-lyapunov-stability-5|lesson 103]].
- **Linear tests are exact only for linear systems.** Eigenvalue and Jordan conditions classify $\dot{x} = Ax$ completely; for nonlinear systems they feed [[control-theory/105-lyapunov-stability-7|lesson 105]]'s indirect method, with a centre case it cannot decide.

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
<!-- bite: 94ac86b2-22ba-4a7d-b31b-64bb19509802 -->

You can state the definitions precisely and apply them to linear systems. **Next:** [[control-theory/101-lyapunov-stability-3|101 — Lyapunov Stability 3: The Direct Method]], which proves stability of nonlinear systems without solving them.

## Related
<!-- bite: 3ee4fae5-fe62-4008-8fa2-871fa0377676 -->

- Previous: [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]] — exactly what "stable" means, and why converging isn't enough.
- [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]: BIBO stability for transfer functions.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: d55c4c79-ca9b-4fc7-9705-af55da9ef2e9 -->

**Level:** Advanced. **Covers:** Two decaying modes, one discrete mode too big, escaping epsilon from a Jordan block, and a centre that keeps its radius.

**Where it sits:** lesson 100 of 122, part 2 of 8 on lyapunov stability.

**Source:** the author's notes from M. Dahleh, M. A. Dahleh and G. Verghese, *Lectures on Dynamic Systems and Control*, chapter 13, "Internal (Lyapunov) Stability", MIT OpenCourseWare 6.241J (sections 13.1 to 13.3). Figures computed in `scripts/diagrams/control_theory.py`.
