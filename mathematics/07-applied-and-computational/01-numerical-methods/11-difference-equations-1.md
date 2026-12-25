---
id: b9264c7a-9082-44d8-b738-6036865ea5e2
---

# Difference Equations 1: First-Order and Second-Order Homogeneous

**A difference equation gives each term of a sequence from the terms before it, the way a differential equation gives a rate of change from the current value.**

## Before you start
<!-- bite: e26f47fb-a0b9-47d4-ae45-b5844e006bf0 -->

You should know the shift operator $E$ and the forward difference $\Delta$ from [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|10 — Finite Difference Operators]], including $\Delta = E - 1$. You should be able to solve a quadratic equation, including one with complex roots, and write a complex number as a size and an angle ([[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]]). A calculator helps.

After this part you will be able to:

1. say what order a difference equation has and rewrite a $\Delta$ form as a recurrence;
2. solve any first-order equation $y_{k+1} = ay_k + b$ and say whether it settles, swings or runs away;
3. solve a second-order homogeneous equation from its auxiliary equation, whether the roots are distinct, repeated or complex;
4. fit the constants to two starting values.

## What a difference equation is
<!-- bite: 1afb2cea-2ad2-405e-9912-7c886b5ca90d -->

How much is left on a loan after 12 monthly payments, if interest is added every month? You can work it out month by month: this month's balance is last month's balance, plus interest, minus the payment. That rule is a difference equation:

$$B_{k+1} = 1.02\,B_k - 5000.$$

In words: next month's balance is this month's balance times $1.02$, minus $5000$.

A difference equation links terms of a sequence $y_0, y_1, y_2, \dots$ at equal steps. Solving it means finding a formula for $y_k$ that gives any term directly, without stepping through all the ones before it. They turn up wherever something changes in steps:

| Where | The equation |
|---|---|
| Loans and savings ([[engineering-economics/index\|engineering economics]]) | balance $\times (1 + i)$, minus the payment |
| Populations counted once a year | $P_{k+1} = (1 + r)P_k$ |
| Digital filters and [[control-theory/84-digital-control-3\|digital controllers]] | output from past outputs and inputs |
| Step-by-step methods for differential equations | the next value from the last one or two |
| Running times of recursive programs ([[mathematics/02-discrete-math/05-induction-and-recursion\|recurrence relations]]) | $T(n) = T(n - 1) + n$ |

## Think of it like this
<!-- bite: a56699c1-49d9-4c8b-82fc-37d88aeb076c -->

Think of a staircase. A differential equation describes a smooth ramp: at every point it tells you how steep it is. A difference equation describes stairs: it tells you how high the next step is, given the steps you have already climbed. You can always climb the stairs one at a time with a calculator. Solving the equation is finding a formula that says how high step 100 is without climbing the 99 before it.

Where the picture stops working: stairs only go up, but a difference equation's terms can fall, swing from positive to negative, or blow up. Which of these happens is decided by a few numbers you can read off the equation, as this lesson shows.

## Terms used in this part
<!-- bite: edea4918-8648-4c09-810c-006aad9aa06e -->

1. **Order**: The order of a difference equation is the gap between the highest and lowest index in it, so $y_{k+2} - 5y_{k+1} + 6y_k = 0$ has order 2.
2. **Linear with constant coefficients**: A linear difference equation with constant coefficients adds up the terms, each multiplied by a fixed number, with no products or powers of the $y$'s.
3. **Homogeneous**: A homogeneous equation has $0$ on the right-hand side once all the $y$ terms are on the left.
4. **Fixed point**: A fixed point $y^*$ is a value that, once reached, the equation keeps forever: putting $y_k = y^*$ gives $y_{k+1} = y^*$.
5. **General solution**: The general solution is a formula with free constants that covers every sequence obeying the equation; starting values fix the constants.
6. **Auxiliary equation**: The auxiliary (or characteristic) equation is the polynomial equation you get by trying $y_k = r^k$; its roots decide the solution.

## Order and the shift operator
<!-- bite: 1ddd108e-86ed-46b3-ad68-04af0dacda8f -->

An equation of order $n$ needs $n$ starting values: give $y_0$ and $y_1$ to a second-order equation and every later term follows.

Equations are sometimes given with differences instead of shifted terms, such as $\Delta^2 y_k - 3\Delta y_k + 2y_k = 0$. To solve one, turn it into a recurrence. [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|Lesson 10]] showed $\Delta = E - 1$ and $E^n y_k = y_{k+n}$, so:

$$\Delta \to E - 1, \qquad E^n y_k \to y_{k+n}.$$

In words: replace every $\Delta$ by $E - 1$, expand the brackets like ordinary algebra, then read each power of $E$ as a shift forward by that many steps.

## Worked example 1: from Δ form to a recurrence
<!-- bite: 3b2d5220-a910-4e06-ba54-39e00bde1fd9 -->

Write $\Delta^2 y_k - 3\Delta y_k + 2y_k = 0$ as a recurrence and give its order.

What we know: $\Delta = E - 1$, $E^n y_k = y_{k+n}$. What we want: the recurrence $= ?$ and the order $= ?$

$$\begin{aligned}
\big[\Delta^2 - 3\Delta + 2\big]y_k &= 0 \\
\big[(E - 1)^2 - 3(E - 1) + 2\big]y_k &= 0 &&\text{put } \Delta = E - 1 \\
\big[E^2 - 2E + 1 - 3E + 3 + 2\big]y_k &= 0 &&\text{expand} \\
\big[E^2 - 5E + 6\big]y_k &= 0 &&\text{collect} \\
y_{k+2} - 5y_{k+1} + 6y_k &= 0 &&E^n y_k = y_{k+n}
\end{aligned}$$

The highest index is $k + 2$ and the lowest is $k$, so the order is $2$. Worked example 3 solves this very equation.

![Writing Δ²y_k − 3Δy_k + 2y_k = 0 in shift form, one box per step: put Δ = E − 1, expand to E² − 2E + 1 − 3E + 3 + 2, collect to E² − 5E + 6, read as y_(k+2) − 5y_(k+1) + 6y_k = 0](../../images/sweep-de-operator.svg)

## First-order equations
<!-- bite: 7e92ad24-9be2-4284-9911-4cb4e391ce3e -->

The first-order linear equation is

$$y_{k+1} = a\,y_k + b.$$

In words: multiply the last term by $a$, then add $b$.

Its fixed point comes from putting $y_{k+1} = y_k = y^*$: $y^* = ay^* + b$, so

$$y^* = \frac{b}{1 - a} \qquad (a \ne 1).$$

The gap from the fixed point is multiplied by $a$ at every step, because $y_{k+1} - y^* = a(y_k - y^*)$. After $k$ steps it has been multiplied by $a^k$:

$$y_k = y^* + a^k\,(y_0 - y^*).$$

In words: start from the fixed point, and add the starting gap shrunk or stretched by $a^k$. So $a$ alone decides what happens: if $|a| < 1$ the gap dies and $y_k$ settles at $y^*$; if $a < 0$ the gap changes sign every step; if $|a| > 1$ the gap grows. When $a = 1$ there is no fixed point, and $y_k = y_0 + kb$.

## Worked example 2: paying off a loan
<!-- bite: 129ba195-1ea4-46d2-be61-5f028cfd721b -->

A loan of ₦100,000 is charged 2% interest a month, and ₦5,000 is paid at the end of each month, so $B_{k+1} = 1.02B_k - 5000$. Find the balance after 12 months, and how many payments clear it.

What we know: $a = 1.02$, $b = -5000$, $B_0 = 100000$. What we want: $B_{12} = ?$ and the $k$ where $B_k = 0$.

$$\begin{aligned}
B^* &= \frac{b}{1 - a} = \frac{-5000}{1 - 1.02} = \frac{-5000}{-0.02} = 250000 \\
B_k &= B^* + a^k(B_0 - B^*) \\
B_k &= 250000 + 1.02^k(100000 - 250000) = 250000 - 150000 \times 1.02^k \\
B_{12} &= 250000 - 150000 \times 1.268242 = 250000 - 190236.27 = 59763.73
\end{aligned}$$

For the payoff, set $B_k = 0$ and rearrange for $k$:

$$\begin{aligned}
0 &= 250000 - 150000 \times 1.02^k \\
1.02^k &= \frac{250000}{150000} = \frac53 \\
k\ln 1.02 &= \ln\tfrac53 &&\text{take logs} \\
k &= \frac{\ln(5/3)}{\ln 1.02} = \frac{0.510826}{0.019803} = 25.80
\end{aligned}$$

So ₦59,763.73 is left after a year, and the 26th payment clears the loan (it only needs about ₦3,987 of the ₦5,000). The fixed point of ₦250,000 is the loan size whose interest is exactly ₦5,000 a month: a bigger loan would never shrink.

![The loan balance month by month: 100 000, 97 000, 93 940, down to 59 763.73 at month 12, reaching zero at k = 25.80, following the closed form 250 000 − 150 000 × 1.02^k](../../images/sweep-de-loan.svg)

## Seeing the three behaviours
<!-- bite: be7fc178-5ff8-4fbb-8692-8257efc0cf9b -->

![Three first-order equations with fixed point 4. a = 0.5 from 0: 0, 2, 3, 3.5, 3.75, creeping up to 4. a = −0.5 from 0: 0, 6, 3, 4.5, 3.75, zigzagging in to 4. a = 1.1 from 3: 3, 2.9, 2.79, 2.669, running away from 4](../../images/sweep-de-first-order.svg)

All three equations have the same fixed point, $y^* = 4$. With $a = 0.5$ the gap halves each step, so the values creep up to 4 from one side. With $a = -0.5$ the gap halves and flips sign, so they zigzag in. With $a = 1.1$ the gap grows by 10% a step, so the values move away from 4 even though they started close to it. The loan in worked example 2 is the third kind: $a = 1.02$, and the balance falls away from ₦250,000.

## Second-order homogeneous equations
<!-- bite: 47bda8c6-d1f9-4768-a5f6-9e54a733e678 -->

For a second-order homogeneous equation

$$y_{k+2} + p\,y_{k+1} + q\,y_k = 0,$$

try $y_k = r^k$, the shape that worked for first order. Putting it in and dividing by $r^k$ gives the **auxiliary equation**:

$$r^2 + p\,r + q = 0.$$

In words: the same coefficients, with $y_{k+n}$ replaced by $r^n$. In operator form it is the polynomial in $E$ with $E$ renamed $r$. Its two roots give the general solution, with constants $c_1$, $c_2$ fixed by $y_0$ and $y_1$:

| Roots | General solution |
|---|---|
| real and different, $r_1 \ne r_2$ | $y_k = c_1 r_1^k + c_2 r_2^k$ |
| real and equal, $r_1 = r_2 = r$ | $y_k = (c_1 + c_2 k)\,r^k$ |
| complex, $r = \rho(\cos\theta \pm i\sin\theta)$ | $y_k = \rho^k(c_1\cos k\theta + c_2\sin k\theta)$ |

In words: two different roots give two separate powers. A repeated root gives only one power, so the second solution is that power times $k$. Complex roots give a size $\rho$, which grows or shrinks the terms like $\rho^k$, and an angle $\theta$, which makes them swing with $k\theta$.

## Worked example 3: two different roots
<!-- bite: 45c0ab4c-93f0-408f-bc31-5241e98633eb -->

Solve $y_{k+2} - 5y_{k+1} + 6y_k = 0$ with $y_0 = 1$, $y_1 = 4$.

What we know: $p = -5$, $q = 6$, $y_0 = 1$, $y_1 = 4$. What we want: $y_k = ?$

$$\begin{aligned}
r^2 - 5r + 6 &= 0 \\
(r - 2)(r - 3) &= 0 \quad\Rightarrow\quad r_1 = 2,\ r_2 = 3 \\
y_k &= c_1 2^k + c_2 3^k \\
k = 0:\quad c_1 + c_2 &= 1 \\
k = 1:\quad 2c_1 + 3c_2 &= 4 \\
2c_1 + 3(1 - c_1) &= 4 \quad\Rightarrow\quad c_1 = -1,\ c_2 = 2 \\
y_k &= -2^k + 2 \times 3^k
\end{aligned}$$

Check with the equation itself: $y_2 = 5y_1 - 6y_0 = 20 - 6 = 14$, and the formula gives $-4 + 18 = 14$.

## Worked example 4: a repeated root
<!-- bite: c052722f-7b75-4815-a8d0-c7846cf963f2 -->

Solve $y_{k+2} - 4y_{k+1} + 4y_k = 0$ with $y_0 = 1$, $y_1 = 4$.

What we know: $p = -4$, $q = 4$, $y_0 = 1$, $y_1 = 4$. What we want: $y_k = ?$

$$\begin{aligned}
r^2 - 4r + 4 &= 0 \\
(r - 2)^2 &= 0 \quad\Rightarrow\quad r = 2 \text{ twice} \\
y_k &= (c_1 + c_2 k)\,2^k \\
k = 0:\quad c_1 &= 1 \\
k = 1:\quad (c_1 + c_2) \times 2 &= 4 \quad\Rightarrow\quad c_2 = 1 \\
y_k &= (1 + k)\,2^k
\end{aligned}$$

Check: $y_2 = 4y_1 - 4y_0 = 16 - 4 = 12$, and the formula gives $3 \times 4 = 12$.

## Worked example 5: complex roots
<!-- bite: 0ef4a389-2b98-481d-ab3e-be9b4751667f -->

Solve $y_{k+2} - y_{k+1} + 0.5y_k = 0$ with $y_0 = 1$, $y_1 = 1$.

What we know: $p = -1$, $q = 0.5$, $y_0 = y_1 = 1$. What we want: $y_k = ?$

$$\begin{aligned}
r^2 - r + 0.5 &= 0 \\
r &= \frac{1 \pm \sqrt{1 - 2}}{2} = \frac{1 \pm i}{2} = 0.5 \pm 0.5i \\
\rho &= \sqrt{0.5^2 + 0.5^2} = \sqrt{0.5} = \tfrac{1}{\sqrt2} \approx 0.7071 \\
\theta &= \arctan\frac{0.5}{0.5} = \frac{\pi}{4} \\
y_k &= \left(\tfrac{1}{\sqrt2}\right)^k\left(c_1\cos\tfrac{k\pi}{4} + c_2\sin\tfrac{k\pi}{4}\right) \\
k = 0:\quad c_1 &= 1 \\
k = 1:\quad \tfrac{1}{\sqrt2}\left(\tfrac{1}{\sqrt2} + c_2\tfrac{1}{\sqrt2}\right) &= 1 \quad\Rightarrow\quad \tfrac12(1 + c_2) = 1 \quad\Rightarrow\quad c_2 = 1 \\
y_k &= \left(\tfrac{1}{\sqrt2}\right)^k\left(\cos\tfrac{k\pi}{4} + \sin\tfrac{k\pi}{4}\right)
\end{aligned}$$

Check: $y_2 = y_1 - 0.5y_0 = 0.5$, and the formula gives $\tfrac12(0 + 1) = 0.5$. The terms are real even though the roots are not: the $i$'s cancel between the two roots.

## Seeing the three root cases
<!-- bite: 8e81c7e0-6fe4-4380-a7cf-92c139f52ccc -->

![Worked examples 3 to 5. Roots 2 and 3: −2^k + 2·3^k gives 1, 4, 14, 46, 146. Root 2 twice: (1 + k)2^k gives 1, 4, 12, 32, 80. Roots (1 ± i)/2: the terms 1, 1, 0.5, 0, −0.25, −0.25 swing inside an envelope that shrinks like (1/√2)^k](../../images/sweep-de-roots.svg)

Worked example 3 grows like $3^k$, its bigger root. Worked example 4 has the same starting values and a root of 2, but the extra factor $k$ makes it grow faster than $2^k$ alone. Worked example 5 swings between positive and negative, completing a turn every 8 steps because $\theta = \pi/4$, and shrinks like $0.7071^k$ because $\rho < 1$. In every case the root with the biggest size wins in the end.

## Common pitfalls
<!-- bite: 34e0730e-fe2e-4447-998f-6baf2ff4b3e4 -->

1. **Miscounting the order.** It is the highest index minus the lowest: $y_{k+3} - y_{k+1} = 0$ has order 3, even though $y_{k+2}$ is missing.
2. **Writing $c_1 r^k + c_2 r^k$ for a repeated root.** That is only one constant in disguise and can't fit two starting values; use $(c_1 + c_2k)r^k$.
3. **Fitting the constants before the solution is general.** Write the full general solution first, then put in $k = 0$ and $k = 1$.
4. **Forgetting $\rho^k$ with complex roots.** The angle gives the swing; the size gives the growth or decay.
5. **Expanding $(E - 1)^2$ as $E^2 - 1$.** It is $E^2 - 2E + 1$, as in ordinary algebra.

## Check your understanding
<!-- bite: 52c1755e-b524-4b79-9a7d-af5f4a5f6a63 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6f96f266" -->
   What is the order of $y_{k+3} - 2y_{k+1} + y_k = 5$?

   - [ ] 1
   - [ ] 2
   - [x] 3
   - [ ] 4

   <details><summary>Answer</summary>

   3. The highest index is $k + 3$ and the lowest is $k$; the gap is 3, so it needs three starting values.

   </details>

2. <!-- q: mcq id="a22edb94" -->
   What is the fixed point of $y_{k+1} = 0.8y_k + 3$?

   - [ ] 2.4
   - [ ] 3.75
   - [x] 15
   - [ ] −15

   <details><summary>Answer</summary>

   $y^* = \dfrac{b}{1 - a} = \dfrac{3}{1 - 0.8} = \dfrac{3}{0.2} = 15$.

   </details>

3. <!-- q: mcq id="f7b4449f" -->
   How does $y_{k+1} = -1.2y_k + 1$ behave from a start that is not its fixed point?

   - [ ] It creeps up to the fixed point from one side.
   - [ ] It zigzags in to the fixed point.
   - [x] It zigzags further and further from the fixed point.
   - [ ] It grows steadily without changing sign.

   <details><summary>Answer</summary>

   The gap is multiplied by $a = -1.2$ each step: the minus sign flips it, and $|a| > 1$ makes it grow. So it zigzags outwards.

   </details>

4. <!-- q: mcq id="c27b7db7" -->
   The auxiliary equation of a second-order equation has the roots $3$ and $3$. Which is the general solution?

   - [ ] $y_k = c_1 3^k + c_2 3^k$
   - [x] $y_k = (c_1 + c_2k)\,3^k$
   - [ ] $y_k = c_1 3^k + c_2 k$
   - [ ] $y_k = 3^k(c_1\cos k + c_2\sin k)$

   <details><summary>Answer</summary>

   $(c_1 + c_2k)3^k$. A repeated root gives one power, and the second solution is that power times $k$. The first option is really one constant, $c_1 + c_2$, so it can't fit two starting values.

   </details>

5. <!-- q: mcq id="f56b13af" -->
   An auxiliary equation has the roots $0.6 \pm 0.8i$. What do the solutions do?

   - [ ] They die away without swinging.
   - [ ] They grow and swing.
   - [x] They swing forever without growing or shrinking.
   - [ ] They stay constant.

   <details><summary>Answer</summary>

   The size is $\rho = \sqrt{0.6^2 + 0.8^2} = \sqrt{1} = 1$, so $\rho^k = 1$ for every $k$: the terms neither grow nor shrink. Complex roots make them swing.

   </details>

## Check your understanding: worked problems
<!-- bite: 30eb18df-2821-46e1-ac36-b2af94c7c5d2 -->

1. <!-- q: exact id="096b3b82" answer="10.75" tolerance="0.001" -->
   Solve $y_{k+1} = 1.5y_k - 2$ with $y_0 = 6$, and give $y_3$.

   <details><summary>Answer</summary>

   What we know: $a = 1.5$, $b = -2$, $y_0 = 6$. What we want: $y_3 = ?$

   $$\begin{aligned}
   y^* &= \frac{-2}{1 - 1.5} = \frac{-2}{-0.5} = 4 \\
   y_k &= 4 + 1.5^k(6 - 4) = 4 + 2 \times 1.5^k \\
   y_3 &= 4 + 2 \times 3.375 = 10.75
   \end{aligned}$$

   Stepping gives the same: $6 \to 7 \to 8.5 \to 10.75$.

   </details>

2. <!-- q: exact id="b498b3e8" answer="133" tolerance="0" -->
   Solve $y_{k+2} - 7y_{k+1} + 10y_k = 0$ with $y_0 = 2$, $y_1 = 7$, and give $y_3$.

   <details><summary>Answer</summary>

   What we know: $p = -7$, $q = 10$, $y_0 = 2$, $y_1 = 7$. What we want: $y_3 = ?$

   $$\begin{aligned}
   r^2 - 7r + 10 &= (r - 2)(r - 5) = 0 \quad\Rightarrow\quad r = 2,\ 5 \\
   y_k &= c_1 2^k + c_2 5^k \\
   c_1 + c_2 &= 2, \qquad 2c_1 + 5c_2 = 7 \\
   2(2 - c_2) + 5c_2 &= 7 \quad\Rightarrow\quad c_2 = 1,\ c_1 = 1 \\
   y_3 &= 2^3 + 5^3 = 8 + 125 = 133
   \end{aligned}$$

   Check by stepping: $y_2 = 7 \times 7 - 10 \times 2 = 29$, $y_3 = 7 \times 29 - 10 \times 7 = 133$.

   </details>

3. <!-- q: exact id="c4ba6da2" answer="135" tolerance="0" -->
   Solve $y_{k+2} - 6y_{k+1} + 9y_k = 0$ with $y_0 = 2$, $y_1 = 9$, and give $y_3$.

   <details><summary>Answer</summary>

   What we know: $p = -6$, $q = 9$, $y_0 = 2$, $y_1 = 9$. What we want: $y_3 = ?$

   $$\begin{aligned}
   r^2 - 6r + 9 &= (r - 3)^2 = 0 \quad\Rightarrow\quad r = 3 \text{ twice} \\
   y_k &= (c_1 + c_2k)\,3^k \\
   c_1 &= 2, \qquad (2 + c_2) \times 3 = 9 \quad\Rightarrow\quad c_2 = 1 \\
   y_3 &= (2 + 3) \times 27 = 135
   \end{aligned}$$

   Check by stepping: $y_2 = 54 - 18 = 36$, $y_3 = 6 \times 36 - 9 \times 9 = 135$.

   </details>

4. <!-- q: exact id="7abee162" answer="16" tolerance="0" -->
   Write $\Delta y_k + 3y_k = 0$ as a recurrence and give $y_4$ when $y_0 = 1$.

   <details><summary>Answer</summary>

   What we know: $\Delta = E - 1$, $y_0 = 1$. What we want: $y_4 = ?$

   $$\begin{aligned}
   (E - 1 + 3)\,y_k &= 0 \\
   (E + 2)\,y_k &= 0 \quad\Rightarrow\quad y_{k+1} = -2y_k \\
   y_k &= (-2)^k \\
   y_4 &= (-2)^4 = 16
   \end{aligned}$$

   </details>

5. <!-- q: exact id="98e7e209" answer="-1" tolerance="0" -->
   Solve $y_{k+2} + y_k = 0$ with $y_0 = 1$, $y_1 = 0$, and give $y_6$.

   <details><summary>Answer</summary>

   What we know: $p = 0$, $q = 1$, $y_0 = 1$, $y_1 = 0$. What we want: $y_6 = ?$

   $$\begin{aligned}
   r^2 + 1 &= 0 \quad\Rightarrow\quad r = \pm i, \quad \rho = 1,\ \theta = \tfrac{\pi}{2} \\
   y_k &= c_1\cos\tfrac{k\pi}{2} + c_2\sin\tfrac{k\pi}{2} \\
   c_1 &= 1, \qquad c_2 \sin\tfrac{\pi}{2} = 0 \quad\Rightarrow\quad c_2 = 0 \\
   y_6 &= \cos 3\pi = -1
   \end{aligned}$$

   Check by stepping: $y_2 = -1$, $y_4 = 1$, $y_6 = -1$.

   </details>

## Before moving on
<!-- bite: 83f74cc3-e083-49c9-b534-a9e03d779537 -->

You can rewrite a $\Delta$ form as a recurrence, solve first-order equations through their fixed point, and solve second-order homogeneous equations for all three kinds of root. Most real equations have something on the right-hand side, such as a payment, an input or a force, and some step rules hide a root that ruins the answer. The next part handles both.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/11-difference-equations-2|11 — Difference Equations 2: Non-Homogeneous Equations and Stability]]: particular solutions, the case where the forcing matches a root, and when a step rule blows up.

---

## Related
<!-- bite: a032e159-5046-46c4-a30c-3bf99a78c795 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|Finite Difference Operators]]: the $E$ and $\Delta$ used here
- [[mathematics/02-discrete-math/05-induction-and-recursion|Induction and Recursion]]: recurrences for running times
- [[control-theory/84-digital-control-3|Digital Control 3]]: controllers written as difference equations
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 9cb36797-2661-4762-970a-2f3c18ba5ba4 -->

**Level:** Intermediate. **Covers:** order, the $\Delta$-to-$E$ rewrite, first-order linear equations and their fixed points, and second-order homogeneous equations with distinct, repeated and complex roots. Part 1 of 2 on difference equations. **Sources:** Elaydi, *An Introduction to Difference Equations*; Stroud, *Advanced Engineering Mathematics*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
