---
id: 52c8b35f-e909-49fd-a5a0-cc6d08bbcaac
---

# Stability 2: Routh with the Gain Left In

**Routh's test with the gain left in finds the range of gain for which a closed loop stays stable.**

## Before you start
<!-- bite: 6158bc66-94cf-4a94-9b88-a01b25f72b10 -->

You should have read [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]], which covered what makes a loop stable, and counting unstable poles with the Routh array without solving for them. This lesson carries straight on from it.

## What Routh with a gain is
<!-- bite: 0f94b8cf-0f92-4d7e-9502-da2e4af0170a -->

Stability 1 counted unstable poles for fixed numbers. What if the gain is still yours to choose?

## Routh with the gain left in
<!-- bite: aea6bdf4-f9e2-418e-b428-25f45707564d -->

What makes Routh genuinely useful is leaving the gain $K$ as a letter. Take a motor position loop with a two-stage drive, $L(s) = K/(s(s+1)(s+2))$. Its characteristic equation is $s(s+1)(s+2) + K = 0$:

$$s^3 + 3s^2 + 2s + K = 0$$

| | first column | second column |
| --- | --- | --- |
| $s^3$ | 1 | 2 |
| $s^2$ | 3 | $K$ |
| $s^1$ | $(6 - K)/3$ | 0 |
| $s^0$ | $K$ | |

Before reading on, predict: for which $K$ are there no sign changes?

## Seeing the first column change sign
<!-- bite: 1a2f64c3-d3a2-4cca-b20b-004f8da5fce3 -->

![The Routh first column for s³ + 3s² + 2s + K as K grows: 1 and 3 stay put, K rises, and (6 - K)/3 falls, crossing zero at K = 6. All four are positive only for 0 < K < 6, the green band. K = 6 is the ultimate gain.](images/sweep-routh-column-k.svg)

Here is the answer, drawn. Each line is one entry of the first column as $K$ grows. Two of them don't care about $K$. The $s^0$ entry, $K$ itself, needs $K > 0$. The $s^1$ entry, $(6 - K)/3$, starts at 2 and falls, and goes negative past $K = 6$. Every line is above zero only in the green band.

## The stable range and the ultimate gain
<!-- bite: ba1b7d65-9fd8-431d-913e-d9b94e9ae9ad -->

The first column is $1,\ 3,\ (6-K)/3,\ K$. All positive needs $K > 0$ and $6 - K > 0$:

$$0 < K < 6$$

At $K = 6$ the $s^1$ row is all zero: the poles sit on the imaginary axis and the loop oscillates steadily. That gain is called the **ultimate gain** $K_u$. Remember it: Ziegler–Nichols tuning in [[control-theory/34-pid-control-3|lesson 34]] starts from exactly this number. The row above gives the **auxiliary equation** $3s^2 + K = 0$, so $3s^2 + 6 = 0$ and $s = \pm j\sqrt{2}$. The loop oscillates at $\omega = 1.414$ rad/s, a period $T_u = 2\pi/1.414 = 4.44$ s.

So Routh gives these numbers on paper, without having to drive a real plant into oscillation. In [[control-theory/34-pid-control-3|lesson 34]] you'll see that this is exactly what a PID tuning recipe needs.

## Seeing the three gains
<!-- bite: 057ee994-4d9f-4193-8d03-6e4f79b22ee4 -->

![The loop K/(s(s + 1)(s + 2)) after a unit step at three gains. K = 2: settles at 1. K = 6, the ultimate gain: rings for ever with a period of 4.44 s. K = 7: the swings grow.](images/sweep-routh-k-responses.svg)

The same loop at three gains, after a step. $K = 2$, inside the range, wobbles and settles at 1. $K = 6$, the ultimate gain, rings for ever: one swing every 4.44 s, the period Routh found on paper. $K = 7$, just past the edge, swings wider every time.

## Worked example 3: a stable gain range, with fresh numbers
<!-- bite: 9d7ac0a4-3aee-4a1b-8855-c62f326901de -->

**Formula.** For a cubic, keep every first-column entry positive: coefficients positive, and $a_2a_1 > a_0$ with the gain left as $K$.

**Knowns:** loop $L(s) = K/[s(s+2)(s+4)]$, characteristic equation $s(s+2)(s+4) + K = s^3 + 6s^2 + 8s + K = 0$.

**Want:** the stable range of $K$, the ultimate gain, and the oscillation frequency and period at the edge $= ?$

## Worked example 3 continued: a stable gain range, with fresh numbers
<!-- bite: cc88fee5-77e0-466f-b03e-2f301dd20c3a -->

**Put in the values.** First column: $1$, $6$, $(48 - K)/6$, $K$. All positive needs $K > 0$ and $K < 48$: **stable for $0 < K < 48$**. At $K_u = 48$ the $s^1$ row vanishes; the auxiliary row above, $6s^2 + 48 = 0$, gives $s = \pm j\sqrt{8}$, so $\omega = \mathbf{2.83}$ rad/s and period $T_u = 2\pi/2.83 = \mathbf{2.22}$ s. The picture shows all three regimes: $K = 24$ settles, $K = 48$ rings forever at that period, $K = 80$ grows.

![Step responses of K over s(s plus 2)(s plus 4) at K equals 24 settling, K equals 48 ringing steadily with period 2.22 seconds, and K equals 80 with growing swings leaving the frame.](images/ct-w30-16-we3-gain.svg)

## Stability isn't yes or no
<!-- bite: 29f90074-cf10-4207-a329-12dfe9963f45 -->

Knowing a loop is stable tells you surprisingly little. A pole at $-0.001$ is stable and takes over an hour to settle. A design that goes unstable if the plant gain rises 5% is stable *and useless*.

What you need is a **margin**: how much can the plant change before stability is lost? With the loop above, running at $K = 2$ leaves a factor of 3 before $K_u = 6$. That factor is called the **gain margin**.

[[control-theory/36-root-locus-1|Lesson 36]] shows the poles moving as $K$ grows, which lets you see how close the loop is to the edge. The systematic answer, gain and phase margin read off a frequency plot, comes in [[control-theory/45-frequency-response-3|lesson 45]] and [[control-theory/49-nyquist-1|lesson 49]], and that's what working engineers design against.

## Runnable check: the first column as K grows
<!-- bite: de73294a-b207-40fd-a77e-e772fc8687ba -->

The cubic test of worked example 3 as a few lines of arithmetic. Save as `routh_k.py` and run `python3 routh_k.py` from its folder — no imports needed:

```python
# routh_k.py — run: python3 routh_k.py
for K in (24, 48, 80):
    first = [1, 6, (6 * 8 - K) / 6, K]   # s3, s2, s1, s0 entries
    signs = "".join("+" if v > 0 else ("-" if v < 0 else "0") for v in first)
    print(f"K={K:3d}  first column {first}  signs {signs}")
```

You should see:

```text
K= 24  first column [1, 6, 4.0, 24]  signs ++++
K= 48  first column [1, 6, 0.0, 48]  signs ++0+
K= 80  first column [1, 6, -5.333333333333333, 80]  signs ++-+
```

No sign changes at 24 (stable), a zero row at 48 (the ultimate gain), one sign change pair-hop at 80 (two roots on the right) — the array predicts the three curves in worked example 3 without solving anything.

## Worked example 4: reading a first column's signs (the counting slip)
<!-- bite: 2f76ce28-abb2-4a9a-a8cf-11c8858ee522 -->

**Formula.** Number of right-half-plane roots equals the number of sign *changes* down the first column.

**Knowns:** a first column reads $1, 3, -1, 4, -2$.

**Want:** how many roots are in the right half plane $= ?$

## Worked example 4 continued: reading a first column's signs (the counting slip)
<!-- bite: 8089bd6a-d58b-4280-9a95-bb04a94c9593 -->

**Put in the values.** Signs: $+, +, -, +, -$. Changes: $+ \to -$ (1), $- \to +$ (2), $+ \to -$ (3). So **3 roots in the right half plane**. Counting *negative entries* instead gives 2 — the slip this example exists for. Count the flips between neighbours, not the minus signs.

![Bar chart of a Routh first column 1, 3, minus 1, 4, minus 2 with red negative bars, showing three sign changes between neighbours.](images/ct-w30-16-we4-signs.svg)

## Common pitfalls
<!-- bite: 113f9774-960d-404b-b73a-710565c3f4b2 -->

1. **Testing the plant's poles instead of the closed loop's.** Stability is about the roots of $1 + L = 0$.
2. **Stopping at "all coefficients positive".** That's necessary, not sufficient, from degree 3 up.
3. **Calling marginal stability safe.** It isn't.
4. **Forgetting that an all-zero row means poles on the axis.** Use the row above it to find where.

5. **Counting minus signs instead of sign changes.** Worked example 4: $+, +, -, +, -$ has two minus signs but three changes, and changes are what count.
6. **Designing right up to $K_u$.** At the ultimate gain the loop rings forever; a working gain needs margin below it, which is the gain-margin idea at the end of this lesson.

## Limits: Routh counts, it does not locate (except at the edge)
<!-- bite: 386f6aee-9fc8-47da-919f-7024713811fc -->

- **Sign changes count roots, but do not locate them.** For root *positions* you still need the auxiliary polynomial (only at a zero row) or another method entirely, such as the root locus in [[control-theory/36-root-locus-1|lesson 36]].

- **All-positive coefficients are necessary, not sufficient,** from degree 3 up — worked example 1's polynomial B passes that check and is unstable.

- **Marginal is a model statement, not a promise.** Poles "on" the axis in a model sit near it in the plant, possibly on the wrong side.

## Check your understanding
<!-- bite: 389ff081-f720-4997-a5e7-aa1bfb97ce11 -->

Try each one before you open the answer.

1. <!-- q: exact id="7f2c91e0" answer="20" -->
   A loop has characteristic equation $s^3 + 4s^2 + 5s + K = 0$. What is the largest $K$ for which it is stable (the ultimate gain)?

   <details><summary>Answer</summary>

   For a cubic, stable needs $a_2a_1 > a_0$: $4 \times 5 > K$, so $K < 20$. The ultimate gain is 20.

   </details>

2. <!-- q: exact id="c5a8e2d1" answer="2.236" sigfigs="3" -->
   Same loop, $s^3 + 4s^2 + 5s + K = 0$, at $K = 20$. At what frequency $\omega$ (rad/s) does it oscillate?

   <details><summary>Answer</summary>

   Auxiliary equation from the $s^2$ row: $4s^2 + 20 = 0$, so $s = \pm j\sqrt{5}$ and $\omega = 2.24$ rad/s.

   </details>

## Check your understanding: worked problems
<!-- bite: 4cb5bf37-fecf-4130-a154-2054b451cc1f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="00aadde3" answer="21" -->
   A loop has characteristic equation $s^3 + 3s^2 + 7s + K = 0$. What is its ultimate gain (the largest stable $K$)?

   <details><summary>Answer</summary>

   Cubic condition $a_2a_1 > a_0$: $3 \times 7 > K$, so $K_u = \mathbf{21}$.

   </details>

2. <!-- q: exact id="a7ff8c22" answer="2.44949" sigfigs="3" -->
   For $s^3 + 4s^2 + 6s + K = 0$ at its ultimate gain $K = 24$, the auxiliary equation is $4s^2 + 24 = 0$. At what frequency does it oscillate, in rad/s?

   <details><summary>Answer</summary>

   $s^2 = -6$, so $\omega = \sqrt{6} = \mathbf{2.449}$ rad/s.

   </details>

3. <!-- q: exact id="0e83f9c1" answer="3" -->
   A loop's ultimate gain is $K_u = 48$ and it runs at $K = 16$. By what factor can the gain grow before stability is lost?

   <details><summary>Answer</summary>

   Factor $= K_u/K = 48/16 = \mathbf{3}$.

   </details>

4. <!-- q: sketch id="0ff07cdd" -->
   A loop has characteristic equation $s^3 + 7s^2 + 10s + K = 0$. Find its ultimate gain, then sketch its unit step response at that gain, marking the oscillation period.

   <details><summary>Answer</summary>

   ![Answer step response at the ultimate gain 70 ringing steadily with period 1.99 seconds and amplitude reaching about 1.9.](images/ct-w30-16-sketch.svg)

   What to check:
   - Ultimate gain: $7 \times 10 = 70$, so $K_u = 70$ (the $s^1$ row vanishes there).
   - Auxiliary equation $7s^2 + 70 = 0$ gives $\omega = \sqrt{10} \approx 3.16$ rad/s.
   - Period $T_u = 2\pi/3.16 \approx 1.99$ s: a steady ring that neither grows nor dies, at unit-step size.

   </details>

## Before moving on
<!-- bite: 579991c2-a2db-433d-a8ed-f254d5c66e54 -->

You can test stability with Routh and find the stable gain range and the ultimate gain. **Next:** [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]], which handles the two ways the Routh table can break, and uses it to design.

## Related
<!-- bite: 89115c66-775b-451f-90e3-3462f387c4d9 -->
- Previous: [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]] — what makes a loop stable, and counting unstable poles with the Routh array without solving for them.

- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: the ultimate gain in Ziegler–Nichols.
- [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]]: what stability means for nonlinear systems.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: 432abc77-b1ba-4082-b8ce-3e9c61388c5d -->

**Level:** Intermediate. **Covers:** Keeping the gain as a letter in the Routh array to find the stable range, the ultimate gain and the frequency of oscillation.

**Where it sits:** lesson 24 of 122, part 2 of 3 on stability.

**Source:** `[reference]`, assembled from standard control texts. The numbers are checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-16-` images from `scripts/diagrams/control_wave30.py`, which asserts every first column, gain range and oscillation frequency before drawing.
