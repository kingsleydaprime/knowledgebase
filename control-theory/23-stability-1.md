---
id: 8844a418-f95f-4fe1-ae7e-5029138a5078
---

# Stability 1: What Stability Means and the Routh Array

**A stable system settles down after a disturbance, and an unstable one runs away by itself.**

## Before you start
<!-- bite: 131bb161-eecb-433f-860d-f2e5a3f71908 -->

You should have read [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]], and know that the closed-loop poles are the roots of $1 + L(s) = 0$.

After this lesson you will be able to:

1. define BIBO stability and give the pole test for it;
2. say why marginal stability should be treated as unstable;
3. build a Routh array and count the right-half-plane roots;
4. find the range of gain that keeps a loop stable, and the gain and frequency where it starts to oscillate.

## What stability means
<!-- bite: a15f1623-3328-4a5d-8370-65955a83b94c -->

Every response so far has settled down. What does it look like when one doesn't? Hold a microphone too close to its speaker and it squeals, louder and louder. The sound from the speaker goes into the microphone, gets amplified, comes out louder, goes back in... That's an unstable loop: a small disturbance grows by itself.

The formal idea is **BIBO stability**, which stands for bounded input, bounded output: no input that stays within limits can ever make the output grow without limit. For a linear system that's the same as the pole rule from [[control-theory/04-modelling-2|lesson 04]]:

$$\boxed{\text{Stable} \iff \text{every closed-loop pole has a negative real part}}$$

And remember **closed-loop**: the poles that matter are the roots of $1 + L(s) = 0$, not the plant's own poles. Feedback can steady an unstable plant (that's the point of it) and it can also shake a stable plant apart.

## Seeing feedback move the poles
<!-- bite: 897f89d0-07c6-451e-a0c6-c0b62ed5b136 -->

![Left: the plant 1/(s - 1) has a pole at +1, unstable alone; with a gain of 3 in a loop the closed-loop pole is at -2, stable. Right: the plant 1/(s + 1)³ has three poles at -1, stable alone; with a gain of 10 in a loop, two closed-loop poles move to 0.08 plus or minus 1.87 j, unstable. Grey crosses are the plant, dots the closed loop.](images/sweep-feedback-moves-poles.svg)

The grey crosses are the plant's own poles; the dots are the closed loop's, the roots of $1 + L(s) = 0$.

Left: $1/(s - 1)$ has its pole at $+1$ and runs away on its own. Close a loop with a gain of 3 and $s - 1 + 3 = 0$ puts the pole at $-2$: steadied.

Right: $1/(s+1)^3$ is stable on its own, three poles at $-1$. Close a loop with a gain of 10 and $(s+1)^3 + 10 = 0$ sends two poles to $0.08 \pm 1.87j$, across the line: shaken apart. Same idea, feedback, both ways.

## Think of it like this
<!-- bite: 14d10c91-a0c7-423c-ad4c-c068ecd4c06b -->

Put a marble in a bowl and nudge it: it rolls back and settles at the bottom. That's stable. Balance it on an upside-down bowl and nudge it: it rolls off and never comes back. Unstable. Put it on a flat table: nudged, it rolls a little way and stays. That's marginal.

**Where the analogy stops working.** A bowl's shape is fixed. In a feedback loop, turning up the controller's gain can quietly reshape the bowl into a hill, so the same plant goes from stable to unstable as you turn one knob. That's what this lesson and the next measure.

## Terms used in stability testing
<!-- bite: 7d416984-5a0a-4463-8643-88db3fc65256 -->

1. **BIBO stability**: This stands for bounded input, bounded output. It means no input that stays within limits can make the output grow without limit; for linear systems it is exactly "every closed-loop pole has a negative real part".
2. **Routh array**: This is the table built from a characteristic polynomial's coefficients. The number of sign changes down its first column equals the number of roots in the right half plane.
3. **Ultimate gain $K_u$**: This is the gain at which the loop oscillates steadily, poles exactly on the imaginary axis. It is the edge of the stable range.
4. **Gain margin**: This is how much the gain can grow before stability is lost, often quoted as the factor $K_u/K$ at the running gain.

## The three cases
<!-- bite: f9bcdf65-363f-4208-b4ed-9695ac9159ec -->

1. **All poles in the left half plane**: stable. Every term in the response decays.
2. **Any pole in the right half plane**: unstable. Some term grows without bound.
3. **Single poles on the imaginary axis, none on the right**: marginally stable. A wobble that neither grows nor dies.

Remember this one: **marginal stability is not "just barely stable"; treat it as unstable.** Two poles at the same point on the axis actually grow, and any real plant has enough model error that a pole "on" the axis is really somewhere unknown near it, possibly on the wrong side.

## Routh–Hurwitz: the free check first
<!-- bite: d57fac8d-37dd-414c-9d6c-b377c16fa657 -->

You can test stability **without finding the roots**, which matters because a polynomial of degree 5 or more has no formula for its roots. Write the characteristic polynomial as

$$a_n s^n + a_{n-1}s^{n-1} + \cdots + a_1 s + a_0 = 0$$

**The free check:** every coefficient must be present and have the same sign. A missing term or a sign change means unstable, and you can stop. It isn't enough on its own, though: from degree 3 up, all-positive coefficients can still hide a right-half-plane root.

## Seeing the free check's limit
<!-- bite: 5eccd532-a8f7-49bc-ba3e-7c4899541fb8 -->

![Three cubics. s³ + 3s² + 2s + 1: every coefficient positive, and stable, all roots on the left. s³ - s² + 2s + 3: a sign change, unstable at a glance, two roots on the right. s³ + s² + 2s + 8: passes the free check, but two roots sit on the right.](images/sweep-routh-free-check.svg)

Three cubics and where their roots really are. The middle one fails the free check (a minus sign), and sure enough two roots are on the right. The left one passes, and is stable. The right one also passes, every coefficient there and positive, yet two of its roots are on the right. So the free check can only ever say "unstable". When it says nothing, you need the full array below. (For a cubic that array comes down to one test, which the labels already use: $a_2a_1 > a_0$.)

## Worked example 1: the free check, and where it stops
<!-- bite: 8a33491d-85a9-4264-87ee-9178fc2413c3 -->

**Formula.** For a cubic $s^3 + a_2s^2 + a_1s + a_0$, stability needs every coefficient present and positive **and** $a_2a_1 > a_0$.

**Knowns:** (A) $s^3 + 5s^2 + 4s + 12$; (B) $s^3 + 5s^2 + 4s + 24$.

**Want:** stable or not, for each, and the furthest-right root's real part $= ?$

## Worked example 1 continued: the free check, and where it stops
<!-- bite: bafd889d-18c9-42d4-b248-f24a8b26e030 -->

**Put in the values.** Both pass the free check (all coefficients present and positive). A: $a_2a_1 = 20 > 12$, stable — furthest-right roots at $-0.15 \pm 1.59j$. B: $20 < 24$, so the cubic condition fails: roots at $+0.07 \pm 2.16j$, **unstable**. Same coefficients, one number changed by 12, opposite verdicts — which is why the free check alone is never the whole test from degree 3 up.

![Pole maps for s cubed plus 5 s squared plus 4 s plus 12 with all roots on the left, and the same polynomial with 24 instead of 12 with two roots on the right at 0.07 plus or minus 2.16j.](images/ct-w30-16-we1-cubics.svg)

## The Routh array
<!-- bite: 544aac77-2c9a-433e-b362-29c3c7b9ca29 -->

For the full test, build the **Routh array**. The first two rows are the coefficients, taken alternately. Each later row is built from the two rows above it by a cross-multiplication. For a cubic $s^3 + a_2 s^2 + a_1 s + a_0$:

| | first column | second column |
| --- | --- | --- |
| $s^3$ | 1 | $a_1$ |
| $s^2$ | $a_2$ | $a_0$ |
| $s^1$ | $b_1 = (a_2a_1 - a_0)/a_2$ | 0 |
| $s^0$ | $a_0$ | |

Then the rule, in words: **the number of sign changes down the first column equals the number of roots in the right half plane.** No sign changes, stable.

For a cubic that boils down to: stable when all coefficients are positive **and** $a_2a_1 > a_0$.

## Worked example 2: counting right-half-plane roots on a cubic
<!-- bite: 58464b24-5ebd-43fa-89ce-21a72fe667ae -->

**Formula.** First column of a cubic array: $1$, $a_2$, $(a_2a_1 - a_0)/a_2$, $a_0$. Count sign changes down it.

**Knowns:** $s^3 + 2s^2 + 3s + 10 = 0$.

**Want:** the first column, the sign-change count, and the verdict $= ?$

## Worked example 2 continued: counting right-half-plane roots on a cubic
<!-- bite: 8cd47926-6736-43cf-a277-fc1e45eb8dce -->

**Put in the values.** Entries: $1$; $2$; $(2 \times 3 - 10)/2 = -2$; $10$. Signs: $+, +, -, +$ — **two sign changes**, so **two roots in the right half plane** (in fact $0.22 \pm 2.01j$ and $-2.45$). The negative entry is the whole story: $a_2a_1 = 6 < a_0 = 10$.

![Bar chart of the Routh first column 1, 2, minus 2, 10 for s cubed plus 2 s squared plus 3 s plus 10, with two sign changes.](images/ct-w30-16-we2-routh.svg)

## Check your understanding
<!-- bite: 3d111e68-3486-45a4-914a-b38cbb148827 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1a8e5f37" -->
   Which characteristic polynomial is certainly unstable, without building a Routh array?

   - [ ] $s^3 + 4s^2 + 5s + 2$
   - [x] $s^3 + 2s^2 - s + 6$
   - [ ] $s^2 + 3s + 7$
   - [ ] $s^4 + s^3 + 4s^2 + 2s + 1$

   <details><summary>Answer</summary>

   $s^3 + 2s^2 - s + 6$ has a coefficient with a different sign, which is enough to show a right-half-plane root.

   </details>

2. <!-- q: exact id="b3d06c42" answer="2" -->
   A Routh array's first column is $1,\ 4,\ -2,\ 5$. How many poles are in the right half plane?

   <details><summary>Answer</summary>

   Two sign changes: $4 \to -2$ and $-2 \to 5$. So two right-half-plane poles.

   </details>

3. <!-- q: open id="e96b0f24" -->
   A system has a single pair of poles exactly at $\pm 3j$ in the model. Why should an engineer treat it as unstable?

   <details><summary>Answer</summary>

   The model is never exact, so the real poles are somewhere near $\pm 3j$, possibly just inside the right half plane, where the oscillation grows. Even at best it never dies away, so any disturbance leaves a permanent wobble.

   </details>

## Check your understanding: worked problems
<!-- bite: b2062a88-468a-4061-a567-8840be6be282 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="b2b8ba6b" answer="2" -->
   A Routh first column is $1, 5, -3, -1, 4$. How many poles are in the right half plane?

   <details><summary>Answer</summary>

   Signs $+, +, -, -, +$: changes at $+ \to -$ and $- \to +$ only, so **2**.

   </details>

## Before moving on
<!-- bite: 52b585bc-cda7-4550-bed5-9e9466f0c46d -->

You can build a Routh array and count the right-half-plane roots from its first column. **Next:** [[control-theory/24-stability-2|24 — Stability 2: Routh with the Gain Left In]], which leaves the gain in the array to find the range that keeps the loop stable.

## Related
<!-- bite: fee6d490-963c-4a98-9f3a-1e30d6cabe08 -->
- Previous: [[control-theory/22-time-response-4|22 — Time Response 4: Reading a Step Test]] — the responses whose settling this lesson tests for.

- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: the ultimate gain in Ziegler–Nichols.
- [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]]: what stability means for nonlinear systems.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 45978057-05e9-4a73-a753-e41bd38eb103 -->

**Level:** Intermediate. **Covers:** What makes a loop stable, and counting unstable poles with the Routh array without solving for them.

**Where it sits:** lesson 23 of 122, part 1 of 3 on stability.

**Source:** `[reference]`, assembled from standard control texts. The numbers are checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-16-` images from `scripts/diagrams/control_wave30.py`, which asserts every first column, gain range and oscillation frequency before drawing.
