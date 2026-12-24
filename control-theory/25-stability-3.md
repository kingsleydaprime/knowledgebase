---
id: a176f59b-0648-4e5e-a9e5-3c28cdcc2eeb
---

# Stability 3: Routh's Special Cases and Stability Design

**The Routh array breaks in two ways: a zero in the first column, or a whole row of zeros.**

## Before you start
<!-- bite: 71fa73a0-e8f0-4cec-9076-3235f279f472 -->

You should have read [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]], and be able to build a Routh array.

After this lesson you will be able to:

1. handle a zero in the first column with the epsilon method;
2. handle a row of zeros with the auxiliary polynomial, and find the imaginary-axis poles;
3. find the range of a gain or parameter that keeps a system stable;
4. find the frequency at which a marginally stable system oscillates.

## What the two Routh failures are
<!-- bite: 2f2cc2b5-32c2-4b2f-a22c-cfe06736f414 -->

[[control-theory/23-stability-1|Lesson 23]] built the Routh array as if it never breaks. What happens when it does? Each new row of the Routh array is built by dividing by the first entry of the row above. Two things stop that working:

1. **A zero appears in the first column**, but the rest of its row isn't zero. You can't divide by zero.
2. **A whole row is zero.** There's nothing left to build the next row from.

Both have standard fixes, and the second one turns out to tell you something useful.

## Think of it like this
<!-- bite: 023fd2c2-49cb-4132-994d-129b9b4b8d1d -->

You're building a tower of blocks where each layer is cut to fit the one below. If one block comes out with zero width, you can't cut the next layer from it. Trick one: pretend it's a hair's width instead of zero, and carry on. Trick two: if a whole layer vanishes, rebuild it from the shape of the layer just above, which is secretly telling you about a wobble in the tower.

**Where the analogy stops working.** A real tower with a zero-width block just falls. In Routh's array the "hair's width" really works, because the sign changes don't depend on how tiny it is.

## Terms used in Routh's special cases
<!-- bite: c1a96909-fa86-4d55-b460-caec84fd8728 -->

1. **Epsilon method**: This is also called an **epsilon perturbation**. It replaces a zero first-column entry with a tiny positive $\epsilon$, finishes the array, then reads the signs as $\epsilon \to 0^+$.
2. **Auxiliary polynomial**: This is the polynomial built from the row *above* a zero row. Its roots are exactly the roots symmetric about the origin.
3. **Symmetric roots**: These are root pairs placed symmetrically about the origin, such as $\pm a$ or $\pm j\omega$. They are what make a whole Routh row vanish.
4. **Marginal stability**: This is poles on the imaginary axis and none to their right. It is treated as unstable in practice, for the reasons in [[control-theory/23-stability-1|lesson 23]].

## Case 1: a zero in the first column
<!-- bite: 92eefc65-10d5-46ad-9c0b-ff642275ee8d -->

Replace the zero by a tiny positive number $\epsilon$, carry on building the array, then look at the signs as $\epsilon \to 0^+$.

Worked: $s^5 + 2s^4 + 3s^3 + 6s^2 + 5s + 3 = 0$.

| | | | |
| --- | --- | --- | --- |
| $s^5$ | 1 | 3 | 5 |
| $s^4$ | 2 | 6 | 3 |
| $s^3$ | $0 \to \epsilon$ | 3.5 | |
| $s^2$ | $(6\epsilon - 7)/\epsilon$ | 3 | |
| $s^1$ | positive | | |
| $s^0$ | 3 | | |

As $\epsilon \to 0^+$, the $s^2$ entry tends to $-7/\epsilon$: hugely negative. So the first column goes $+, +, +, -, +, +$: **two sign changes, two right-half-plane poles**. (The roots are $-1.67$, $-0.51 \pm 0.70j$ and $0.34 \pm 1.51j$: two on the right, as predicted.)

## Worked example 1: the epsilon method, with fresh numbers
<!-- bite: 27f6022e-d8aa-4526-ab19-a8bc8c543ba9 -->

**Formula.** Replace the zero first-column entry by $\epsilon > 0$, finish the array, and read signs as $\epsilon \to 0^+$; sign changes count right-half-plane roots.

**Knowns:** $s^4 + 2s^3 + 2s^2 + 4s + 3 = 0$. Rows: $s^4$: 1, 2, 3; $s^3$: 2, 4.

**Want:** the $s^2$ first entry, the completed signs, and the right-half-plane count $= ?$

## Worked example 1 continued: the epsilon method, with fresh numbers
<!-- bite: 873981c7-cbe7-49d6-9d84-d247d1a46887 -->

**Put in the values.** $s^2$ first entry $= (2 \times 2 - 4)/2 = \mathbf{0} \to \epsilon$. The $s^1$ row then starts with $(4\epsilon - 6)/\epsilon \to -\infty$ as $\epsilon \to 0^+$. First column signs: $+, +, +, -, +$ — **two sign changes, two roots in the right half plane** (they are $0.29 \pm 1.35j$; the other two are $-1$ and $-1.57$).

![Pole map for s to the fourth plus 2 s cubed plus 2 s squared plus 4 s plus 3, with two roots on the right at 0.29 plus or minus 1.35j matching the epsilon count.](images/ct-w30-17-we1-epsilon.svg)

## Case 2: a row of zeros
<!-- bite: 6556318f-c8d2-4876-9c37-4455f08cf57a -->

A whole row of zeros happens when the polynomial has roots placed **symmetrically about the origin**: pairs like $\pm a$ or $\pm j\omega$. The fix:

1. Take the row **above** the zero row. Its entries are the coefficients of the **auxiliary polynomial** $P(s)$, using every other power of $s$.
2. Differentiate: $dP/ds$.
3. Use the coefficients of $dP/ds$ as the replacement row, and carry on.
4. The roots of $P(s)$ are the symmetric roots of the original polynomial.

## Case 2 worked
<!-- bite: 35ad698a-5d97-40d1-afd4-4160b694c815 -->

$s^5 + 7s^4 + 6s^3 + 42s^2 + 8s + 56 = 0$. The $s^4$ row is $7, 42, 56$, which divided by 7 is $1, 6, 8$. Then the $s^3$ row comes out $0, 0$.

1. Auxiliary polynomial from the $s^4$ row: $P(s) = s^4 + 6s^2 + 8$.
2. $dP/ds = 4s^3 + 12s$, so the new $s^3$ row is $4, 12$ (or $1, 3$).
3. Continue: $s^2$ row $3, 8$; $s^1$ row $1/3$; $s^0$ row $8$. **No sign changes**: no right-half-plane poles.
4. But $P(s) = (s^2 + 2)(s^2 + 4)$, so there are poles at $\pm j\sqrt2$ and $\pm 2j$, on the imaginary axis.

So the system is **marginally stable**, with oscillations at 1.414 and 2 rad/s. The fifth root is $-7$. That's exactly what happened at $K = 6$ in [[control-theory/24-stability-2|lesson 24]].

## Worked example 2: a zero row, and its oscillation frequency
<!-- bite: 19438564-b380-4043-9746-d8e1ef9bc28d -->

**Formula.** Take the auxiliary polynomial $P(s)$ from the row above the zero row; its roots are the symmetric roots.

**Knowns:** $s^3 + 4s^2 + 8s + 32 = 0$. The $s^1$ row is $(4 \times 8 - 32)/4 = 0$, a whole zero row.

**Want:** $P(s)$, its roots, the third root, and the verdict $= ?$

## Worked example 2 continued: a zero row, and its oscillation frequency
<!-- bite: d6bc11a3-bb29-498b-9499-d927700955b2 -->

**Put in the values.** Row above is $4, 32$, so $P(s) = 4s^2 + 32$. Roots: $s^2 = -8$, $s = \mathbf{\pm 2.83j}$. Dividing the polynomial out, the remaining root is $\mathbf{-4}$ (indeed the polynomial is $(s + 4)(s^2 + 8)$). No right-half-plane roots, but poles on the axis: **marginally stable**, oscillating at $\omega = \mathbf{2.83}$ rad/s — treated as unstable in practice.

![Pole map for s cubed plus 4 s squared plus 8 s plus 32, with one pole at minus 4 and a pair on the imaginary axis at plus or minus 2.83j.](images/ct-w30-17-we2-zerorow.svg)

## Seeing where the roots sit
<!-- bite: 7547e491-f2ff-4199-9825-960e67d96a6a -->

![Left, case 1, s⁵ + 2s⁴ + 3s³ + 6s² + 5s + 3: two roots on the right at 0.34 plus or minus 1.51 j, matching the two sign changes. Right, case 2, s⁵ + 7s⁴ + 6s³ + 42s² + 8s + 56: four roots on the imaginary axis at plus or minus 1.41 j and plus or minus 2 j, mirror images about the origin, plus one at -7.](images/sweep-routh-special-roots.svg)

Both worked polynomials, with their roots found numerically. Left, case 1: the two sign changes were two roots on the right, at $0.34 \pm 1.51j$. Right, case 2: the row of zeros was the four roots on the imaginary axis. They come in mirror pairs about the origin, which is what made the row vanish, and they are exactly the roots of $P(s) = (s^2 + 2)(s^2 + 4)$.

## Stability design with a parameter
<!-- bite: 89c0aca7-4624-452a-b14f-59a81a3b4584 -->

Leave the design parameter as a letter, build the array, and require every first-column entry to be positive. [[control-theory/23-stability-1|Lesson 23]] did it for a gain $K$. The same works for any parameter.

Back to Block Diagrams 2's nested-loop example, whose characteristic equation was $s^3 + (17 + T)s^2 + (17T + 9)s + 153 = 0$. For which $T$ is it stable? For a cubic, all coefficients must be positive and $a_2a_1 > a_0$:

$$(17 + T)(17T + 9) > 153 \quad\Longleftrightarrow\quad 17T^2 + 298T > 0$$

With the coefficients positive ($T > -9/17$), that means **$T > 0$**. At $T = 0$ the loop sits right on the edge: $(17)(9) = 153$. A quick numerical check agrees: at $T = -0.1$ the largest real part of a root is $+0.05$, at $T = 0.01$ it's $-0.005$.

## Worked example 3: designing a parameter range, with fresh numbers
<!-- bite: 0d922eca-555f-499b-bb0f-c4fc35acb7e2 -->

**Formula.** For a cubic, require all coefficients positive and $a_2a_1 > a_0$, with the parameter left as a letter.

**Knowns:** characteristic equation $s^3 + (5 + T)s^2 + (5T + 4)s + 20 = 0$.

**Want:** the values of $T$ that keep the loop stable $= ?$

## Worked example 3 continued: designing a parameter range, with fresh numbers
<!-- bite: edbaea67-9952-4ef1-9098-34c6c03cd601 -->

**Put in the values.** Coefficients positive needs $T > -4/5$. The cubic condition: $(5 + T)(5T + 4) > 20$, i.e. $5T^2 + 29T + 20 > 20$, i.e. $T(5T + 29) > 0$. Intersecting with $T > -0.8$ leaves **$T > 0$**. At $T = 0$ the condition is an equality (marginal); the picture shows the furthest-right root crossing zero exactly there, at $+0.25$ for $T = -0.5$ and $-0.25$ for $T = 0.5$.

![Largest real part of a root against T for s cubed plus (5 plus T) s squared plus (5T plus 4) s plus 20, crossing zero at T equals 0.](images/ct-w30-17-we3-param.svg)

## Seeing T cross the edge
<!-- bite: 650d8766-db78-4ab2-99c8-a72104c3ff93 -->

![For s³ + (17 + T)s² + (17T + 9)s + 153, the largest real part of any root against T. Above zero, unstable, for T below 0; zero exactly at T = 0; below zero, stable, for T above 0: +0.05 at T = -0.1.](images/sweep-param-t.svg)

The numerical check, drawn for every $T$ from $-0.5$ to 1. The curve is the real part of the root furthest to the right. Above the dashed line a root is in the right half plane; below it, all are on the left. It crosses at exactly $T = 0$, the edge Routh found, where $17 \times 9 = 153$.

## Worked example 4: a gain range with an offset (the design slip)
<!-- bite: 0cc5d6df-1cf0-41db-adf7-d67ab310f8f0 -->

**Formula.** Same cubic recipe, but the constant term carries an offset: $a_0 = 5 + K$.

**Knowns:** $s^3 + 5s^2 + 9s + (5 + K) = 0$.

**Want:** the stable range of $K$, and the oscillation frequency at the top of it $= ?$

## Worked example 4 continued: a gain range with an offset (the design slip)
<!-- bite: 3655f73d-b5c0-4c7e-9957-a834cdb9b854 -->

**Put in the values.** Coefficients positive: $5 + K > 0$, so $K > -5$. Cubic condition: $5 \times 9 > 5 + K$, so $K < 40$. Stable for **$-5 < K < 40$** — the slip is to report only the top end and forget the offset shifted the bottom end below zero. At $K = 40$ the auxiliary equation is $5s^2 + 45 = 0$, so $\omega = \sqrt{9} = \mathbf{3}$ rad/s.

![First column entries against K for s cubed plus 5 s squared plus 9 s plus (5 plus K), all positive only between K equals minus 5 and K equals 40.](images/ct-w30-17-we4-design.svg)

## Common pitfalls
<!-- bite: 6dcc5342-85e8-42fd-b6e3-359a3145c0db -->

1. **Using $\epsilon < 0$.** The convention is a small positive number; either works if you're consistent, but positive avoids confusion.
2. **Taking the auxiliary polynomial from the zero row.** Use the row *above* it.
3. **Calling a system with a zero row "stable".** Its symmetric roots may sit on the imaginary axis: marginal at best.
4. **Forgetting the coefficient condition.** Every first-column entry must be positive, including those from the original coefficients.

5. **Forgetting the offset in a design range.** Worked example 4: $a_0 = 5 + K$ moves the lower end to $K = -5$; both ends of the range are answers.
6. **Reading a zero row as "stable".** It means symmetric roots exist; check whether they sit on the axis (marginal) or in mirror pairs off it before saying anything.

## Limits: two fixes, two different reasons
<!-- bite: d29dc62b-e67a-434e-8ce0-85fc04552065 -->

- **Epsilon is a sign-reading device, not a small root.** The $\epsilon$ entry itself tends to a huge number; only the sign pattern survives, and that is all the count needs.

- **An auxiliary polynomial only exists at a zero row.** Using the row above a merely small entry gives you a polynomial whose roots mean nothing.

- **Parameter ranges are cubic-shaped only for cubics.** Worked examples 3 and 4 use $a_2a_1 > a_0$; a quartic design needs its full first column, signs included.

## Check your understanding
<!-- bite: 57ea0d2c-0687-4307-93b1-86bffc96fc45 -->

Try each one before you open the answer.

1. <!-- q: exact id="3b8f0e64" answer="2" -->
   For $s^3 + 2s^2 + 4s + 8$, the $s^1$ row of the Routh array is all zeros. The auxiliary polynomial from the $s^2$ row is $2s^2 + 8$. At what frequency (rad/s) does the system oscillate?

   <details><summary>Answer</summary>

   $2s^2 + 8 = 0$ gives $s = \pm 2j$, so it oscillates at 2 rad/s.

   </details>

2. <!-- q: exact id="d9e15a37" answer="2" -->
   The Routh array of $s^4 + s^3 + 2s^2 + 2s + 3$ has a zero at the start of the $s^2$ row; using $\epsilon$, the first column becomes $1, 1, \epsilon, (2\epsilon - 3)/\epsilon, 3$. How many right-half-plane poles are there?

   <details><summary>Answer</summary>

   As $\epsilon \to 0^+$, the fourth entry tends to $-\infty$. Signs $+, +, +, -, +$: two changes, two right-half-plane poles.

   </details>

3. <!-- q: gap id="6f2a9c81" answers="-6|−6;60" -->
   The characteristic equation $s^3 + 6s^2 + 11s + 6 + K = 0$ is stable for ___ $< K <$ ___.

   <details><summary>Answer</summary>

   Positive coefficients need $K > -6$; the cubic condition $6 \times 11 > 6 + K$ gives $K < 60$.

   </details>

4. <!-- q: exact id="a0c7d3e2" answer="3.3166" sigfigs="3" -->
   For the same system, $s^3 + 6s^2 + 11s + 6 + K = 0$, at $K = 60$ it oscillates. Using the auxiliary polynomial $6s^2 + 66$, at what frequency?

   <details><summary>Answer</summary>

   $s^2 = -11$, so $\omega = \sqrt{11} = 3.32$ rad/s.

   </details>

5. <!-- q: open id="1e8b5f90" -->
   What does a row of zeros in a Routh array tell you about the polynomial's roots, and why is that useful?

   <details><summary>Answer</summary>

   That the polynomial has roots placed symmetrically about the origin, such as $\pm j\omega$ pairs. The auxiliary polynomial (from the row above) contains exactly those roots, so solving it gives any imaginary-axis poles and therefore the frequency of a sustained oscillation, which is how the ultimate period for Ziegler–Nichols is found on paper.

   </details>

## Check your understanding: worked problems
<!-- bite: d3198f8a-1f0d-40d9-aa36-10d823e3754d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="073256de" answer="3.16228" sigfigs="3" -->
   For $s^3 + 5s^2 + 10s + 50$, the $s^1$ row is all zeros and the auxiliary polynomial is $5s^2 + 50$. At what frequency (rad/s) does the system oscillate?

   <details><summary>Answer</summary>

   $5s^2 + 50 = 0$ gives $s^2 = -10$, so $\omega = \sqrt{10} = \mathbf{3.162}$ rad/s.

   </details>

2. <!-- q: exact id="40e613fa" answer="1" -->
   Using $\epsilon$, a first column becomes $1, 4, \epsilon, -2, -6$. How many right-half-plane poles are there?

   <details><summary>Answer</summary>

   Signs as $\epsilon \to 0^+$: $+, +, +, -, -$. One change ($+ \to -$), so **1** right-half-plane pole.

   </details>

3. <!-- q: gap id="8b5272bb" answers="-3;25" -->
   The characteristic equation $s^3 + 4s^2 + 7s + 3 + K = 0$ is stable for ___ $< K <$ ___.

   <details><summary>Answer</summary>

   Coefficients positive: $K > -3$. Cubic condition $4 \times 7 > 3 + K$: $K < 25$.

   </details>

4. <!-- q: exact id="4ca59a67" answer="2.64575" sigfigs="3" -->
   For that same system at $K = 25$ (its top end), the auxiliary polynomial is $4s^2 + 28$. At what frequency does it oscillate, in rad/s?

   <details><summary>Answer</summary>

   $s^2 = -7$, so $\omega = \sqrt{7} = \mathbf{2.646}$ rad/s.

   </details>

5. <!-- q: sketch id="d9082f6e" -->
   On paper, find the poles of $s^3 + 3s^2 + 16s + 48 = 0$ using Routh's zero-row fix, and sketch them in the left half plane and on the imaginary axis.

   <details><summary>Answer</summary>

   ![Answer pole map with poles at minus 3 and plus or minus 4j for s cubed plus 3 s squared plus 16 s plus 48.](images/ct-w30-17-sketch.svg)

   What to check:
   - The $s^1$ row is $(3 \times 16 - 48)/3 = 0$: a zero row, so use the row above.
   - Auxiliary polynomial $3s^2 + 48$ gives poles at $\pm 4j$.
   - The remaining pole is at $-3$ (the polynomial is $(s + 3)(s^2 + 16)$).

   </details>

## Before moving on
<!-- bite: cdf35ad9-ef42-4b68-a2b5-1c2dc1ec8982 -->

You can handle both special cases and design a parameter for stability. **Next:** [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]]. A stable loop settles, but where? It answers the question we've carried since [[control-theory/01-what-control-theory-is-1|lesson 01]]: why did the cruise control settle at 18.18 m/s instead of 20?

## Related
<!-- bite: 3cffb58b-ad7c-4261-afdf-598c4fc6c188 -->
- Previous: [[control-theory/24-stability-2|24 — Stability 2: Routh with the Gain Left In]] — the array whose two failures this lesson fixes.

- [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]: the ultimate gain and period.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: e3e96e76-4f7b-42be-9cf3-8c7204094b46 -->

**Level:** Intermediate. **Covers:** the epsilon method, the auxiliary polynomial, imaginary-axis poles, and stability design with a gain or parameter.

**Where it sits:** lesson 25 of 122, part 3 of 3 on stability, before the root locus.

**Source:** the author's course notes, A. M. Hussein, *Control Engineering*, Benha University, chapter 9 (sections 3 to 6); special-case polynomials after N. S. Nise. Roots checked in `scripts/diagrams/control_theory.py`.
The new worked examples are pictured with `ct-w30-17-` images from `scripts/diagrams/control_wave30.py`, which asserts every epsilon sign pattern, auxiliary root and parameter range before drawing.
