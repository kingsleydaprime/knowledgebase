---
id: 95b63e6f-9a3a-44a7-8419-7ae378a71683
---

# Lyapunov Stability 6: Global Stability and LaSalle, Worked

**A region of attraction is the set of starting points from which a system is guaranteed to return to its equilibrium.**

## Before you start
<!-- bite: 9196f105-3878-4ca3-94c2-fab8166c263e -->

You should have read [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]], which covered stability for every starting state, LaSalle's idea, and discrete time. This lesson carries straight on from it.

## What a region of attraction is
<!-- bite: a9a893f5-84d4-41bb-9f8d-5ddbb229bbec -->

Lyapunov Stability 5 went from local to global, added LaSalle and discrete time. Can you pick the constants, size a region of attraction and step a discrete $V$?

## Worked example 1: choosing the constant afresh
<!-- bite: c92c0f8c-b5cd-45ab-a38b-401768e62f43 -->

**Formula.** Try $V = x_1^2 + ax_2^2$ on $\dot{x}_1 = -x_1 + 6x_2$, $\dot{x}_2 = -x_1 - x_2^3$, and pick $a$ to cancel the cross term in $\dot{V}$.

**Knowns:** $a > 0$ free; the only equilibrium is the origin.

**Want:** $a$, the resulting $\dot{V}$, its value at $(1, 1)$, and the verdict $= ?$

## Worked example 1 continued: a = 6 cancels what a = 2 cannot
<!-- bite: 6e2017f4-4d42-4196-bccc-685bcf72a005 -->

**Put in the values:** $\dot{V} = -2x_1^2 + (12 - 2a)x_1x_2 - 2ax_2^4$. The cross term vanishes at $a = \mathbf{6}$, leaving $\dot{V} = -2x_1^2 - 6x_2^4$, which is $\mathbf{-8}$ at $(1,1)$ and negative definite everywhere. $V$ is also radially unbounded ($a = 6 > 0$): **globally asymptotically stable**. With $a = 2$ instead, along $x_1 = x_2 = t$ the derivative is $6t^2 - 4t^4 = +1.25$ at $t = 0.5$ — positive, so that $V$ proves nothing. The constant was the whole proof.

![V dot along the line x1 equals x2 equals t: positive at t equals 0.5 for a equals 2, and always negative for a equals 6.](images/ct-w34-59-cross-term.svg)

## Worked example 2: exact region of attraction at plus or minus 3
<!-- bite: 9a06204b-2648-4b1b-8fd5-f93d3c03ac6d -->

**Formula.** With $V = x^2$: $\dot{V} = 2x\dot{x}$; negative where $\dot{x}$ opposes $x$.

**Knowns:** $\dot{x} = -x + x^3/9$, equilibria at $0$ and $\pm 3$.

**Want:** $\dot{V}$ at $x = 0.5$, the certified region, and the fate of starts at $2.9$ and $3.1$ $= ?$

## Worked example 2 continued: inside drains, outside escapes
<!-- bite: 9fca72b1-d9c3-432e-a9ef-5500b06cf8ba -->

**Put in the values:** $\dot{V} = -2x^2(1 - x^2/9) = \mathbf{-0.486}$ at $x = 0.5$, and negative for all $0 < |x| < 3$: every start in $(-3, 3)$ drains to 0, exactly the certified region. Simulating, $2.9$ converges to 0 while $3.1$ (where $\dot{x} = -3.1 + 3.1^3/9 > 0$) runs away. Here the estimate is exact because the boundary equilibria at $\pm 3$ are themselves the fence.

![The rate -x plus x cubed over 9 against x, with starts at 2.9 inside the attraction region and 3.1 outside it marked.](images/ct-w34-59-region3.svg)

## Worked example 3: discrete Lyapunov steps from (2, 1)
<!-- bite: aa85e922-3dec-4c5a-b14c-0baa6c869c22 -->

**Formula.** $\Delta V(x) = V(x(k+1)) - V(x(k))$ with $V = x_1^2 + x_2^2$ on $x_1(k+1) = x_2/(1+x_2^2)$, $x_2(k+1) = x_1/(1+x_2^2)$.

**Knowns:** start $(2, 1)$.

**Want:** $V$ at steps $k = 0, 1, 2$ and the verdict $= ?$

## Worked example 3 continued: 5, then 1.25, then 0.3125
<!-- bite: caf19402-c55f-42d0-b26d-fb2b724e66bd -->

**Put in the values:** step 0: $V = 4 + 1 = \mathbf{5}$. The denominator is $1 + 1^2 = 2$, so the next state is $(0.5, 1.0)$ and $V = 0.25 + 1 = \mathbf{1.25}$. Next denominator again 2: state $(0.5, 0.25)$, $V = \mathbf{0.3125}$. Every step lowers $V$ (the $\Delta V \le 0$ formula of the lesson body), so the origin is stable i.s.L. — and a LaSalle-style argument upgrades it to asymptotic stability, as the body shows.

![Bars of V at steps 0 to 4 from (2, 1): 5, 1.25, 0.3125 and falling thereafter, each step lower than the last.](images/ct-w34-59-dt-steps.svg)

## Common pitfalls
<!-- bite: e33cf741-e265-4ec4-8919-e2efcf13a957 -->

1. **Claiming global stability without radial unboundedness.** Check $V \to \infty$ in every direction.
2. **Stopping at "stable i.s.L." when $\dot{V} \le 0$.** Try LaSalle: can the state stay where $\dot{V} = 0$?
3. **Using LaSalle without checking the invariant set.** If the system can stay in $\{\dot{V} = 0\}$ away from the equilibrium, there's no asymptotic stability.
4. **Using $\dot{V}$ in discrete time.** Use $\Delta V = V(f(x)) - V(x)$.

## Common pitfalls continued: global and invariant
<!-- bite: b0b7102b-307e-416d-9f94-c2b9b124bda5 -->

5. **Checking radial unboundedness in one direction only.** $V \to \infty$ must hold along _every_ ray; a single levelling direction (as in the body's counter-example) breaks the global claim.
6. **Confusing $\{\dot{V} = 0\}$ with the invariant set.** LaSalle needs the largest set trajectories can _stay_ in. Points where $\dot{V} = 0$ only instantaneously (the pendulum's swing ends) are not in it — that distinction is the whole argument.

## Limits: global claims need global checks
<!-- bite: c73f3419-38db-417e-abef-1920bac74941 -->

- **Global means everywhere, checked everywhere.** Positive definiteness and $\dot{V} < 0$ on the whole state space, plus radial unboundedness — a local $V$ with a far-away rim certifies nothing global.
- **LaSalle needs trapped trajectories.** The invariance argument assumes trajectories stay in a bounded set (from $V$ non-increasing and, for the global form, radially unbounded level sets). Unbounded escapes void it.
- **Estimates are usually conservative.** Worked example 2's estimate is exact only because one-dimensional fences coincide with equilibria; in higher dimensions the largest certified level set is typically strictly inside the true basin.
- **Discrete time has its own sign test.** $\Delta V < 0$ gives asymptotic stability in the discrete theorem; importing continuous-time $\dot{V}$ reasoning step-by-step needs the $\Delta V$ computation, as worked example 3 shows.

## Check your understanding: worked problems
<!-- bite: 83e4cbb8-a5c7-4e67-8775-ec01932ea232 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="305230a4" answer="8" -->
   For $\dot{x}_1 = -x_1 + 8x_2$, $\dot{x}_2 = -x_1 - x_2^3$ and $V = x_1^2 + ax_2^2$, $\dot{V} = -2x_1^2 + (16 - 2a)x_1x_2 - 2ax_2^4$. What $a$ cancels the cross term?

   <details><summary>Answer</summary>

   $16 - 2a = 0$ gives $a = \mathbf{8}$, leaving $\dot{V} = -2x_1^2 - 8x_2^4$: globally asymptotically stable.

   </details>

2. <!-- q: exact id="531135e5" answer="4" -->
   For $\dot{x} = -x + x^3/16$ with $V = x^2$, the nonzero equilibria are at $\pm$ what value, and with them the region of attraction of 0?

   <details><summary>Answer</summary>

   $-x + x^3/16 = 0$ gives $x^2 = 16$, so $\mathbf{\pm 4}$; $\dot{V} = -2x^2(1 - x^2/16) < 0$ for $0 < |x| < 4$.

   </details>

3. <!-- q: exact id="f88a7138" answer="-6" -->
   For $x(k+1) = 0.5x(k)$ with $V = 2x^2$, what is $\Delta V$ at $x(k) = 2$?

   <details><summary>Answer</summary>

   $V(2) = 8$; next state $1$, $V = 2$; $\Delta V = 2 - 8 = \mathbf{-6}$.

   </details>

4. <!-- q: sketch id="fe469cd3" -->
   Sketch the rate $f(x) = -x + x^3/9$ against $x$ for $-4.5 \le x \le 4.5$. Mark the equilibria and where trajectories go from $x = 2.9$ and $x = 3.1$.

   <details><summary>Answer</summary>

   ![Answer sketch: the cubic rate with equilibria at -3, 0, 3, arrows pointing in between -3 and 3 and out beyond; 2.9 drains to 0 and 3.1 runs away.](images/ct-w34-59-region3.svg)

   What to check:
   - Zeros at $-3$, $0$, $3$; the middle zero is stable, the outer two unstable.
   - Between $-3$ and $3$ the rate pushes towards 0; outside, away.
   - $2.9$ drains in; $3.1$ escapes — the region of attraction is exactly $(-3, 3)$.

   </details>

## Before moving on
<!-- bite: b096c54c-b08f-4b2a-a4a3-f09568dd32a4 -->

You can prove global stability, use LaSalle, estimate a region of attraction, and work in discrete time. **Next:** [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], which finds $V$ automatically for linear systems and uses it to justify linearisation.

## Related
<!-- bite: 0742ad09-d186-42af-8c1e-9b2ea12b17d8 -->

- Previous: [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]] — stability for every starting state, LaSalle's idea, and discrete time.
- [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]]: trapping regions, the same idea with $f \cdot \nabla V$.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 51dfa987-6de8-4441-a849-99ec36d726b6 -->

**Level:** Advanced. **Covers:** A constant chosen afresh, an exact region of attraction, and discrete Lyapunov steps.

**Where it sits:** lesson 104 of 122, part 6 of 8 on lyapunov stability.

**Source:** the author's notes from Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (examples 13.3 to 13.7), MIT OpenCourseWare 6.241J. Derivatives and the figure checked in `scripts/diagrams/control_theory.py`.
