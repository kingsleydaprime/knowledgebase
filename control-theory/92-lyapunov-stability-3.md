---
id: 00ca473e-d6bb-4572-9e12-b320da47174e
---

# Lyapunov Stability 3: Global Stability, LaSalle and Discrete Time

Lesson 91 proved stability near the origin. What extra condition on $V$ stretches that to every starting point — and what if $V$ only stops falling instead of always falling? Lyapunov's method extends to every starting state, to energy that only stops falling, and to discrete-time systems.

## Before you start
<!-- bite: a9b044e9-8c50-413d-8914-cbaf38f5e5b0 -->

You should have read [[control-theory/91-lyapunov-stability-2|91 — Lyapunov Stability 2: The Direct Method]], and be able to compute $\dot{V}$.

After this lesson you will be able to:

1. state the conditions for global asymptotic stability, including radial unboundedness;
2. choose a free constant in a quadratic $V$ to cancel a cross term;
3. use LaSalle's argument when $\dot{V}$ is only negative semidefinite;
4. estimate a region of attraction, and apply the direct method to discrete-time systems.

## Terms used in global stability
<!-- bite: b6f3b942-b7d4-42e8-a12b-b899320f3dda -->

1. **Globally asymptotically stable**: This means asymptotically stable from _every_ starting state — the basin of attraction is the whole state space, not just a neighbourhood.
2. **Radially unbounded**: A function $V$ is **radially unbounded** when $V(x) \to \infty$ as $\|x\| \to \infty$ in _every_ direction: no rim for trajectories to spill over. $x_1^2 + x_2^2$ qualifies; $x_1^2 + x_2^2/(1+x_2^2)$ does not, levelling off along the $x_2$ axis.

## More terms used in global stability
<!-- bite: 0c739fce-e504-4cf6-9d8f-2a960717b3eb -->

3. **Region of attraction**: This is also known as the **basin of attraction**. It is the set of starting states whose trajectories converge to the equilibrium; a Lyapunov estimate certifies a subset of it.
4. **LaSalle's invariance principle**: This is the upgrade that handles $\dot{V} \le 0$: trajectories approach the largest _invariant_ set inside $\{\dot{V} = 0\}$ — the part of the zero-slope set where the system can actually stay.

## From local to global
<!-- bite: 37f4841c-3fe0-45c2-a612-4dc0bc563ad9 -->

Lesson 91's theorem was **local**: it held near the origin, wherever $V$ worked as a Lyapunov function. Often we want more: does *every* starting state end at the equilibrium? The set of starting states that do is the **basin of attraction** (or region of attraction), and an equilibrium is **globally asymptotically stable** when its basin is the whole state space.

## Think of it like this
<!-- bite: 8d3fc306-b2e6-4d6c-9daa-fd6f5b6699a9 -->

Lesson 91 said a ball in a bowl rolls to the bottom. But a bowl has a rim: start beyond it and the ball rolls off. To be sure the ball reaches the bottom from *anywhere*, the bowl must keep rising for ever in every direction, with no rim to spill over.

**Where the analogy stops working.** A real bowl's sides rise forever only in a drawing. Here "rising forever" is a precise condition on $V$, called radially unbounded, and some innocent-looking functions fail it.

## The global theorem
<!-- bite: 230af626-4dc2-4425-bc09-e4b2eb51a8fb -->

If $V$ is **positive definite on the whole state space**, its derivative $\dot{V}$ is **negative definite on the whole state space**, and

$$|V(x)| \to \infty \text{ as } \|x\| \to \infty \quad \text{(radially unbounded)}$$

then the origin is **globally asymptotically stable**.

The last condition is the "no rim" one. Without it, the level sets of $V$ may not be closed curves far out, and a trajectory can slide off to infinity while $V$ still decreases. For example $V = x_1^2 + x_2^2/(1 + x_2^2)$ is positive definite but levels off at 1 in the $x_2$ direction, so it isn't radially unbounded.

**A simple family** (MIT example 13.3): $\dot{x} = -C(x)$ with $C(0) = 0$ and $x^TC(x) > 0$ for $x \ne 0$. Take $V = x^Tx$, which is radially unbounded; then $\dot{V} = -2x^TC(x) < 0$. Globally asymptotically stable.

## Seeing radially unbounded
<!-- bite: b07f66f2-559e-419e-87fb-1274c9b4628c -->

![Left: V = x1² + x2² with level curves closed circles at every level, and right: V = x1² + x2²/(1 + x2²) with level 0.5 closed but levels 1 and 2 open, running off to infinity in the x2 direction.](images/sweep-radially-unbounded.svg)

On the left, $V = x_1^2 + x_2^2$: every level curve is a closed circle. A trajectory that keeps lowering $V$ is trapped inside smaller and smaller circles.

On the right is the counter-example, $V = x_1^2 + x_2^2/(1 + x_2^2)$. Level 0.5 (green) is still closed. But levels 1 and 2 are open: they never come back round, and run off up and down for ever. A trajectory can keep lowering $V$ while sliding off along one of those curves towards infinity. Radially unbounded is exactly the condition that rules this out.

## Choosing the constant
<!-- bite: 993a8718-18f7-4edf-9e59-3fca1a143bc2 -->

MIT example 13.4:

$$\dot{x}_1 = -x_1 + 4x_2, \qquad \dot{x}_2 = -x_1 - x_2^3$$

The only equilibrium is the origin. Try $V = x_1^2 + ax_2^2$, with $a > 0$ still to choose. It's positive definite and radially unbounded. Its derivative:

$$\dot{V} = 2x_1(-x_1 + 4x_2) + 2ax_2(-x_1 - x_2^3) = -2x_1^2 + (8 - 2a)x_1x_2 - 2ax_2^4$$

The cross term $x_1x_2$ can take either sign, so it spoils things. Predict before reading on: what $a$ removes it?

$a = 4$. Then $\dot{V} = -2x_1^2 - 8x_2^4$, negative definite everywhere: **globally asymptotically stable**.

## Seeing global stability
<!-- bite: f11aa9bf-d31b-4804-9652-ee524fdd8cd6 -->

Here are trajectories from far out, all crossing the level curves inwards.

![Level curves of V = x1 squared + 4 x2 squared, with trajectories of x1 dot = minus x1 + 4 x2, x2 dot = minus x1 minus x2 cubed starting from several points far out; every trajectory crosses the level curves inwards and ends at the origin.](images/ct-lyap-global.svg)

## The Lorenz system
<!-- bite: a88b9be7-9dea-4206-bcd4-e15fb36a924a -->

A famous example (MIT 13.5): a crude model of a fluid layer heated from below, which under strong heating becomes chaotic:

$$\dot{x} = \sigma(y - x), \qquad \dot{y} = rx - y - xz, \qquad \dot{z} = xy - bz$$

with $\sigma$, $r$, $b$ positive. For $r < 1$ (gentle heating) the origin is globally stable. Take $V = x^2/\sigma + y^2 + z^2$. The $xz$ and $xy$ terms cancel, leaving

$$\dot{V} = -2\left[\left(x - \tfrac{1+r}{2}y\right)^2 + \left(1 - \left(\tfrac{1+r}{2}\right)^2\right)y^2 + bz^2\right]$$

For $0 < r < 1$, $(1+r)/2 < 1$, so every bracket term is non-negative and the sum is zero only at the origin: $\dot{V}$ is negative definite, and the origin is **globally asymptotically stable**. A three-state result the phase plane could never give.

## The damped pendulum and LaSalle
<!-- bite: 9c653fcf-85bb-44d0-882f-8e0098e47014 -->

Add friction to lesson 91's pendulum: $\dot{x}_2 = -Dx_2 - (g/R)\sin x_1$. With the same energy $V$:

$$\dot{V} = -DMR^2x_2^2 \le 0$$

Only semidefinite: $\dot{V} = 0$ whenever the speed $x_2$ is zero, whatever the angle. So the theorem gives just "stable i.s.L.". But think about where $\dot{V} = 0$: at an instant with $x_2 = 0$, the acceleration is $\ddot\theta = -(g/R)\sin\theta$, which isn't zero unless the pendulum is straight down or straight up. So the speed doesn't *stay* zero, and the energy starts falling again. The only places the state can end up are the equilibria.

That argument, made general, is **LaSalle's invariance principle**: if $\dot{V} \le 0$, trajectories approach the largest set inside $\{\dot{V} = 0\}$ that the system can stay in for ever. Here that set is just the equilibria, so near the bottom, the pendulum is asymptotically stable. LaSalle's principle is needed for most mechanical systems, where damping doesn't act in every direction.

## Seeing LaSalle's argument
<!-- bite: f73f4e32-c45a-4f73-a3e9-a3a17bdbf120 -->

![The damped pendulum from 2 rad, whose energy V never rises but has zero slope at every swing-end stop (orange dots), each stop lasting an instant before the energy falls again.](images/sweep-lasalle-flats.svg)

The energy of the damped pendulum ($D = 0.5$, $g/R = 10$) released from 2 rad. It never rises. But it has flat moments, the orange dots, each one at the end of a swing, where $x_2 = 0$ and so $\dot{V} = 0$.

Each flat moment lasts only an instant. Gravity starts the pendulum moving again, and the energy goes on falling. The flat moments are where the theorem alone gives up, and LaSalle's principle is the observation that the state can't stay there.

## Another route: a better V
<!-- bite: 12465041-21e2-4704-a064-0ef9444d5615 -->

Sometimes a cleverer $V$ avoids LaSalle. For the damped pendulum with $D = 1$ and $g/R = 1$, try

$$V = \tfrac12x_2^2 + \tfrac12(x_1 + x_2)^2 + 2(1 - \cos x_1)$$

Then $\dot{V} = -(x_2^2 + x_1\sin x_1)$. Near the origin, $x_1\sin x_1 > 0$ unless $x_1 = 0$, so $\dot{V}$ is negative definite in a small neighbourhood: **asymptotic stability** directly.

## Seeing the better V
<!-- bite: 9a611a99-3655-408b-83f1-0fb845ebf56e -->

![The damped pendulum with D = 1 and g/R = 1 from 1 rad, where the energy has a zero-slope moment at each stop while the better V = x2²/2 + (x1 + x2)²/2 + 2(1 - cos x1) falls at every instant.](images/sweep-better-v.svg)

Both functions along the same motion, from 1 rad. The energy (orange) has a flat moment, marked red, where the pendulum stops. The better $V$ (purple) has no flat moment: its slope, $-(x_2^2 + x_1\sin x_1)$, stays negative right up to the origin.

The extra term $\tfrac12(x_1 + x_2)^2$ is what does it. When the speed is zero, it still changes, as long as the angle isn't zero.

## Estimating the region of attraction
<!-- bite: 34f025ed-ce20-4d5e-abed-eb70a865128e -->

When stability is only local, Lyapunov functions also estimate *how* local. Take $\dot{x} = -x + x^3$, with equilibria at 0 and $\pm1$. With $V = x^2$:

$$\dot{V} = 2x(-x + x^3) = -2x^2(1 - x^2)$$

which is negative for $0 < |x| < 1$. So every level set of $V$ inside $|x| < 1$ is trapped and drains to 0: the region of attraction contains $(-1, 1)$. Here it's exact: beyond $\pm1$, $\dot{x}$ has the sign of $x$ and the state runs away. In general the estimate, the largest level set of $V$ inside the region where $\dot{V} < 0$, is conservative.

## Seeing the region of attraction
<!-- bite: 7a752c2b-6765-41c1-a782-5a59f6c3f17b -->

![Left: the rate f(x) = -x + x³ with equilibria at 0 (stable) and ±1 (unstable) and arrows showing the direction of motion, and right: starts at 0.9, 0.5, -0.5 and -0.95 draining to 0 while starts at 1.05 and -1.05 run away.](images/sweep-region-attraction.svg)

On the left is the rate $\dot{x} = -x + x^3$. Between $-1$ and 1 it pushes towards 0 (the inner arrows). Outside, it pushes away (the outer arrows).

On the right are the motions themselves. Every start inside $(-1, 1)$ drains to 0 (green), with $|x|$ falling all the time, just as $\dot{V} < 0$ promised. Starts at $\pm1.05$ (red) run away, and actually reach infinity in finite time, about 1.19 s. The estimate $(-1, 1)$ is the whole region of attraction here.

## Discrete time
<!-- bite: 39ee5202-c23f-47f6-8937-3286653235cf -->

The same theorems hold for $x(k+1) = f(x(k))$ if $\dot{V}$ is replaced by the change over one step:

$$\Delta V(x) = V(f(x)) - V(x) = V(\text{next state}) - V(\text{present state})$$

MIT example 13.7:

$$x_1(k+1) = \frac{x_2(k)}{1 + x_2(k)^2}, \qquad x_2(k+1) = \frac{x_1(k)}{1 + x_2(k)^2}$$

With $V = x_1^2 + x_2^2$:

$$\Delta V = V(x(k))\left[\frac{1}{(1 + x_2(k)^2)^2} - 1\right] \le 0$$

So the origin is stable i.s.L., and a LaSalle-style argument shows it's in fact globally asymptotically stable.

## Seeing ΔV in discrete time
<!-- bite: bfa7ea17-54a5-40f4-8d94-3939fcf9dda1 -->

![MIT example 13.7 iterated from (1, 0.5), with the states joined in order and jumping back and forth as x1 and x2 trade places on the left, and V = x1² + x2² at each step (1.25, then 0.8, 0.297, 0.265 and on down) on the right.](images/sweep-dt-lyapunov.svg)

The example iterated from $(1, 0.5)$. On the left, the state jumps back and forth as $x_1$ and $x_2$ trade places, each step a little closer to the origin. On the right, $V$ at each step: 1.25, 0.8, 0.297, 0.265, and on down.

Every bar is no taller than the one before, so $\Delta V \le 0$ at every step. The steps get small as the state gets close, because then $x_2^2$ is small and the factor $1/(1 + x_2^2)^2$ is nearly 1. That's why the decrease is slow near the origin.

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

## Check your understanding
<!-- bite: ddccfd43-b89d-4265-a185-707826ae8db9 -->

Try each one before you open the answer.

1. <!-- q: exact id="6d3a0e87" answer="2" -->
   For $\dot{x}_1 = -x_1 + 2x_2$, $\dot{x}_2 = -x_1 - x_2^3$ and $V = x_1^2 + ax_2^2$, $\dot{V} = -2x_1^2 + (4 - 2a)x_1x_2 - 2ax_2^4$. What value of $a$ cancels the cross term?

   <details><summary>Answer</summary>

   $4 - 2a = 0$ gives $a = 2$, leaving $\dot{V} = -2x_1^2 - 4x_2^4$: globally asymptotically stable.

   </details>

2. <!-- q: mcq id="b9f15c24" -->
   Which function is radially unbounded?

   - [ ] $V = x_1^2 + \dfrac{x_2^2}{1 + x_2^2}$
   - [x] $V = x_1^2 + x_2^4$
   - [ ] $V = 1 - e^{-(x_1^2 + x_2^2)}$
   - [ ] $V = x_1^2$

   <details><summary>Answer</summary>

   $x_1^2 + x_2^4$ grows without limit in every direction. The first levels off in $x_2$, the third is bounded by 1, and the last doesn't grow along the $x_2$ axis.

   </details>

3. <!-- q: gap id="0e7c4b51" answers="-2;2" -->
   For $\dot{x} = -x + x^3/4$, the equilibria other than 0 are at ___ and ___, and the region of attraction of 0 is the interval between them.

   <details><summary>Answer</summary>

   $-x + x^3/4 = 0$ gives $x^2 = 4$, so $\pm2$. With $V = x^2$, $\dot{V} = -2x^2(1 - x^2/4) < 0$ for $0 < |x| < 2$.

   </details>

4. <!-- q: mcq id="58a2e6d1" -->
   A damped mechanical system has $\dot{V} = -cx_2^2$ with $c > 0$. What does Lyapunov's theorem alone give, and what does LaSalle add?

   - [x] Alone: stable i.s.L.; LaSalle: asymptotically stable, if the state can't stay at $x_2 = 0$ away from the equilibrium
   - [ ] Alone: asymptotically stable; LaSalle: nothing more
   - [ ] Alone: nothing; LaSalle: stable i.s.L.
   - [ ] Alone: unstable; LaSalle: stable

   <details><summary>Answer</summary>

   $\dot{V} \le 0$ only gives stability i.s.L. LaSalle checks whether trajectories can stay on $\{x_2 = 0\}$; if only the equilibrium can, the system is asymptotically stable.

   </details>

5. <!-- q: open id="d7f04a39" -->
   For the discrete system $x(k+1) = x(k)/(1 + x(k)^2)$, use $V = x^2$ to show the origin is stable.

   <details><summary>Answer</summary>

   $\Delta V = x^2/(1 + x^2)^2 - x^2 = x^2[1/(1 + x^2)^2 - 1] \le 0$, with equality only at $x = 0$. So $V$ never increases, and the origin is stable; in fact $\Delta V < 0$ for $x \ne 0$, which gives asymptotic stability.

   </details>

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
<!-- bite: e2519272-5614-4e6a-aab7-77eb33218495 -->

You can prove global stability, use LaSalle, estimate a region of attraction, and work in discrete time. **Next:** [[control-theory/93-lyapunov-stability-4|93 — Lyapunov Stability 4: The Lyapunov Equation and the Indirect Method]], which finds $V$ automatically for linear systems and uses it to justify linearisation.

## Related
<!-- bite: 5bc94012-5125-4400-a336-d3da6e68ae35 -->

- Previous: [[control-theory/91-lyapunov-stability-2|91 — Lyapunov Stability 2: The Direct Method]] — this lesson globalises its theorem.
- [[control-theory/88-limit-cycles-2|88 — Limit Cycles 2: Proving They Exist or Don't]]: trapping regions, the same idea with $f \cdot \nabla V$.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 53689912-6d48-4ead-b3f0-832246b4dc18 -->

**Level:** Advanced. **Covers:** global asymptotic stability and radial unboundedness, choosing a quadratic $V$, the Lorenz system, the damped pendulum and LaSalle's principle, region-of-attraction estimates, and the discrete-time direct method.

**Where it sits:** lesson 92 of 105, part 3 of 4 on lyapunov stability.

**Source:** the author's notes from Dahleh, Dahleh and Verghese, *Lectures on Dynamic Systems and Control*, chapter 13 (examples 13.3 to 13.7), MIT OpenCourseWare 6.241J. Derivatives and the figure checked in `scripts/diagrams/control_theory.py`.
