---
id: fc2aa663-0e86-4492-9423-16d3508221a3
---

# Liénard's Equation 1: The Transformation and When a Cycle Exists

[[control-theory/93-limit-cycles-1|Lesson 93]] and [[control-theory/95-limit-cycles-3|lesson 95]] asked whether a limit cycle exists. What does that cycle actually look like, and what happens when the middle of the swing actively feeds energy in? Liénard's equation is the standard second-order oscillator with a position-dependent damping term, and the Van der Pol circuit is its famous example: gentle settings give a near-sine wave, strong settings give a slow drift punctuated by sudden jumps.

## Before you start
<!-- bite: 9571abb3-8e78-4d1f-8e4d-bb0d0fec410e -->

You should have read [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]] (what a limit cycle is) and [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]] (Bendixson's and Poincaré–Bendixson's tests), and be comfortable with phase-plane trajectories from [[control-theory/87-phase-plane-1|lesson 87]].

After this lesson you will be able to:

1. write a second-order oscillator in Liénard's form and transform it to the Liénard plane;
2. say when Liénard's theorem guarantees a limit cycle;
3. read a relaxation oscillation as slow motion along a cubic plus fast jumps off its folds;
4. measure a limit cycle's amplitude and period from a simulation you ran yourself.

## What Liénard's equation is
<!-- bite: b137d513-c54a-4bde-bc6d-9e8bdb57c6bb -->

In words first: a mass on a spring whose friction depends on where the mass is. Near the middle the "friction" is actually negative — it pushes the swing bigger — while far out it is strongly positive and wastes energy. That balance is what fixes the swing size.

$$\ddot{x} + f(x)\dot{x} + g(x) = 0$$

Here $x$ is the displacement, $f(x)$ is the damping function, and $g(x)$ is the restoring term (for a spring, $g(x) = x$). The Van der Pol oscillator of [[control-theory/93-limit-cycles-1|lesson 93]] is

$$\ddot{x} - \mu(1 - x^2)\dot{x} + x = 0, \qquad \mu > 0$$

so $f(x) = \mu(x^2 - 1)$ and $g(x) = x$. Small $\mu$ means weak nonlinear damping; large $\mu$ means the negative damping near the middle is strong.

## Seeing the damping curve
<!-- bite: 8c244904-333d-48f7-9eb6-f53f86f7a512 -->

![The damping curve f of x equals 5 times x squared minus 1, negative between -1 and 1 and positive outside.](images/ct-w34-56-fcurve.svg)

## Think of it like this
<!-- bite: fb76fa1c-dbec-42f2-a5b5-cef32b9ef035 -->

A cistern that fills slowly through a thin pipe, then empties quickly through the flush valve. Most of the time nothing dramatic happens — the water creeps up — and then, suddenly, it all goes. A relaxation oscillator does the same thing in phase space: a long slow creep along a curve, then a near-instant jump to the other side, over and over.

**Where the analogy stops working.** A cistern's jump is triggered by a float reaching a level. Here there is no switch: the jump happens because the slow curve simply ends (it folds back), so the state has nowhere slow left to be.

## Terms used in Liénard's equation
<!-- bite: 9528beb6-5a2c-4211-a129-0abb6d57a4d7 -->

1. **Liénard's equation**: This is also known as the **Liénard oscillation equation**. It is the second-order equation $\ddot{x} + f(x)\dot{x} + g(x) = 0$ above, with the damping depending on position rather than being a constant.
2. **Damping function $f(x)$**: This is how much friction (or energy gain, when negative) the system applies at displacement $x$. For Van der Pol, $f(x) = \mu(x^2-1)$: negative between $-1$ and $1$, positive outside.
3. **Restoring term $g(x)$**: This is the spring-like pull back towards the middle. In most of this lesson $g(x) = x$.

## More terms used in Liénard's equation
<!-- bite: 1c93c11e-ff5d-48eb-a904-25b795d679ee -->

4. **Integral curve $F(x)$**: This is the accumulated damping, $F(x) = \int_0^x f(y)\,dy$. For Van der Pol, $F(x) = \mu(x^3/3 - x)$, a cubic.
5. **Relaxation oscillation**: This is also known as a **slow-fast oscillation**. It is a periodic motion made of long slow phases and short fast jumps, produced when $\mu$ is large.
6. **Slow manifold and fold**: The slow manifold is the cubic curve $y = F(x)$ in the Liénard plane, where the motion creeps. A fold is a local maximum or minimum of that cubic, where the slow motion runs out of road and jumps.

## The Liénard transformation
<!-- bite: 4d9b554c-3572-4269-af47-abd77e034ccf -->

Why transform at all? Because the $x$–$\dot{x}$ plane hides the structure. Set $y = \dot{x} + F(x)$, where $F'(x) = f(x)$. Differentiating and using the equation gives the Liénard plane system:

$$\dot{x} = y - F(x), \qquad \dot{y} = -g(x)$$

For Van der Pol with $g(x) = x$ this is $\dot{x} = y - \mu(x^3/3 - x)$, $\dot{y} = -x$. Now the cubic $y = F(x)$ is the $x$-nullcline: where $\dot{x} = 0$. When $\mu$ is large, trajectories hug this cubic (the slow manifold) and jump horizontally off its folds — worked example 3 draws exactly that. Seeing the cubic and its cycle: ![The cubic slow manifold for mu equals 5 with folds at (1, -3.33) and (-1, 3.33) and the computed cycle creeping along it.](images/ct-w34-56-cubic-cycle.svg)

## When a limit cycle exists
<!-- bite: 46e9a8bc-bdb6-4a1a-8e0f-a2d5419e86fd -->

Liénard's theorem, in the form this lesson uses: suppose $f$ is even, $g(x) = x$, and $F(x) = \int_0^x f$ is odd, negative just right of the origin, and eventually increasing without bound, crossing the axis exactly once for $x > 0$. Then the equation has a limit cycle, and for the Van der Pol-shaped $F$ it is the unique one — every starting point except the origin is drawn to it.

Read the conditions physically: negative $F$ near the middle means energy is fed in there; $F$ growing without bound far out means energy is wasted there. Small swings grow, large swings shrink, so a self-sustained swing sits in between. [[control-theory/95-limit-cycles-3|Lesson 95]]'s Poincaré–Bendixson test would also apply here, but it only promises *a* cycle somewhere in a trap; Liénard's shape conditions pin down the Van der Pol case completely.

## Check your understanding
<!-- bite: 61e45664-2e1c-4108-ae3a-3737f05b00d6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8396eb9f" -->
   For Van der Pol with $\mu = 5$ in Liénard form $\ddot{x} + f(x)\dot{x} + g(x) = 0$, what are $f$ and $g$?

   - [ ] $f(x) = 5(1-x^2)$, $g(x) = x$
   - [x] $f(x) = 5(x^2-1)$, $g(x) = x$
   - [ ] $f(x) = 5(x^2-1)$, $g(x) = 5x$
   - [ ] $f(x) = x^2-1$, $g(x) = x$

   <details><summary>Answer</summary>

   $\ddot{x} - \mu(1-x^2)\dot{x} + x = 0$ moves to $\ddot{x} + \mu(x^2-1)\dot{x} + x = 0$, so $f(x) = \mu(x^2-1)$ and $g(x) = x$.

   </details>

2. <!-- q: exact id="0edbe115" answer="15" -->
   For $\mu = 5$, what is $f(2) = 5(2^2-1)$?

   <details><summary>Answer</summary>

   $f(2) = 5 \times 3 = \mathbf{15}$: strongly positive damping far from the middle.

   </details>

3. <!-- q: mcq id="de934537" -->
   What happens to the Van der Pol limit cycle as $\mu$ grows from 1 to 5?

   - [ ] Amplitude roughly doubles, period stays near 6.66 s
   - [x] Amplitude stays near 2, period grows from 6.66 s to 11.61 s and the waveform develops fast jumps
   - [ ] Amplitude shrinks to 1, period halves
   - [ ] The cycle disappears

   <details><summary>Answer</summary>

   Amplitude 2.01 to 2.02, period 6.66 s to 11.61 s, and slow drift plus fast jumps replace the near-sine.

   </details>

4. <!-- q: open id="c243d80b" -->
   On the Liénard cubic for $\mu = 5$, a trajectory reaches the fold $(1, -3.33)$. What happens next, and why?

   <details><summary>Answer</summary>

   It jumps fast, at almost constant $y$, to the other (left) branch of the cubic, then creeps slowly along it. At the fold the cubic turns back, so there is no nearby slow motion to continue with; the fast dynamics carry the state across until it meets the cubic again.

   </details>

5. <!-- q: open id="d4d11e30" -->
   Why does Liénard's theorem give a limit cycle for Van der Pol, in one sentence about energy?

   <details><summary>Answer</summary>

   $F$ is negative near the middle (small swings gain energy) and grows without bound outside (large swings lose energy), so small and large swings are both pushed towards a middle size, which is the cycle.

   </details>

## Before moving on
<!-- bite: c2c22159-afaa-4cdf-a644-766fcf40d058 -->

You can write Liénard's equation, put it in Liénard form and state when a limit cycle exists. **Next:** [[control-theory/98-lienards-equation-2|98 — Liénard's Equation 2: Relaxation Oscillations, Worked]], which watches the Van der Pol cycle turn into a relaxation oscillation and checks the theorem's conditions by hand.

## Related
<!-- bite: 43da4f68-329d-469c-bff3-1c0e1cdd3555 -->

- Previous: [[control-theory/96-limit-cycles-4|96 — Limit Cycles 4: Existence Tests, Worked]] — its trapping test is the general tool behind this lesson's special-case theorem.
- [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]]: the same oscillator introduced.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: ed4a6733-d629-47cb-a1b9-314fa581ae68 -->

**Level:** Advanced. **Covers:** Liénard's equation, the Liénard transformation, and the theorem that says when it has a limit cycle.

**Where it sits:** lesson 97 of 122, part 1 of 2 on liénard's equation, the last of the phase-plane lessons, before Lyapunov stability (57).

Planned from the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Numbers checked in `scripts/diagrams/control_wave34.py`; the runnable check was extracted and run with the output shown.
