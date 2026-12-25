---
id: a503cfdd-f913-46da-9355-3b0e4b3ebbe5
---

# Difference Equations 2: Non-Homogeneous Equations and Stability

**A non-homogeneous difference equation is one with a forcing term on its right-hand side: a known sequence that doesn't involve the unknown $y$.**

## Before you start
<!-- bite: f4e20f2a-f6b1-4f9c-a656-fa3486e47ae9 -->

You need [[mathematics/07-applied-and-computational/01-numerical-methods/11-difference-equations-1|Difference Equations 1]]: the auxiliary equation, its three kinds of root, and fitting $c_1$, $c_2$ to $y_0$ and $y_1$. Worked example 5 uses the central-difference formula for $f'$ from [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|10 — Finite Difference Operators]].

After this part you will be able to:

1. find a particular solution for a constant, polynomial or power forcing term;
2. change the trial when the forcing matches a root of the auxiliary equation;
3. combine the particular and homogeneous solutions and fit the starting values;
4. say from the roots whether every solution dies away;
5. explain why a step rule with an extra root can blow up.

## What a non-homogeneous equation adds
<!-- bite: 618cc3b3-2b6a-4bb1-89c1-9ba6a7fdee03 -->

What happens to the loan in part 1 if the bank keeps charging interest but you also pay a fixed amount every month? The payment is a term that doesn't depend on the balance. Such a term is called the **forcing**, and it sits on the right-hand side:

$$y_{k+2} + p\,y_{k+1} + q\,y_k = f(k).$$

In words: the same left-hand side as before, now equal to a known sequence $f(k)$ instead of $0$.

The solution is built in two pieces:

$$y_k = \underbrace{y_k^{(h)}}_{\text{homogeneous}} + \underbrace{y_k^{(p)}}_{\text{particular}}.$$

In words: any one sequence that fits the forcing (the particular solution), plus the general homogeneous solution from part 1. The particular piece makes the right-hand side come out as $f(k)$. The homogeneous piece adds $0$ to the right-hand side, and its two free constants fit the starting values.

## Think of it like this
<!-- bite: 82886d73-5b49-46f6-8a37-a1ce9745c233 -->

Think of a swing being pushed. The pushes are the forcing: they decide where the swing ends up going in the long run. How the swing was moving before the pushes started is the starting values: that motion adds on top and, on a swing with friction, slowly dies away. The particular solution is the motion the pushes cause; the homogeneous solution is the motion the start left behind.

Where the picture stops working: on a swing without friction, or with a homogeneous root bigger than 1, the starting motion does not die away. Then it can swamp the part you wanted, as the last worked example shows.

## Terms used in this part
<!-- bite: 8afb0aa2-b020-4d05-8f6a-02e59552d850 -->

1. **Forcing term**: The forcing term $f(k)$ is the known sequence on the right-hand side that doesn't involve $y$.
2. **Particular solution**: A particular solution is any single sequence that satisfies the full equation, forcing included.
3. **Trial solution**: A trial solution is a guessed shape for the particular solution, with unknown coefficients found by putting it into the equation.
4. **Resonance**: Resonance is when the forcing has the same shape as a homogeneous solution, so the usual trial gives $0$ on the left and has to be multiplied by $k$.
5. **Stable equation**: A difference equation is stable when every homogeneous solution dies away to $0$, which happens exactly when every root of the auxiliary equation has size less than 1.
6. **Parasitic root**: A parasitic root is an extra root that a step rule adds, which has nothing to do with the problem being solved.

## Choosing the trial
<!-- bite: 2bf75bae-b7ce-4b1e-b732-1e2654799eec -->

The particular solution copies the shape of the forcing. Choose the trial from the forcing, put it in, and match coefficients:

| Forcing $f(k)$ | Trial $y_k^{(p)}$ |
|---|---|
| a constant $c$ | $A$ |
| a polynomial in $k$ of degree $m$ | a polynomial of degree $m$: $A + Bk + \dots$ |
| $c\,b^k$ | $A\,b^k$ |
| $c\cos k\theta$ or $c\sin k\theta$ | $A\cos k\theta + B\sin k\theta$ |

In words: a constant forcing needs a constant trial, a power needs the same power, and so on. If the forcing is a sum, add the trials.

For example, $y_{k+2} - 5y_{k+1} + 6y_k = 4^k$: try $A\,4^k$. Putting it in gives $A\,4^k(16 - 20 + 6) = 2A\,4^k = 4^k$, so $A = \tfrac12$ and $y_k^{(p)} = \tfrac12\,4^k$.

## Worked example 1: a constant forcing
<!-- bite: e7b81028-1521-4eca-86ee-0986d7e8535f -->

Solve $y_{k+2} - y_{k+1} + 0.24y_k = 0.48$ with $y_0 = 0$, $y_1 = 1$.

What we know: $p = -1$, $q = 0.24$, $f(k) = 0.48$, $y_0 = 0$, $y_1 = 1$. What we want: $y_k = ?$

$$\begin{aligned}
\text{trial } A:\quad A - A + 0.24A &= 0.48 \quad\Rightarrow\quad A = 2 \\
r^2 - r + 0.24 &= (r - 0.6)(r - 0.4) = 0 \quad\Rightarrow\quad r = 0.6,\ 0.4 \\
y_k &= c_1 0.6^k + c_2 0.4^k + 2 \\
k = 0:\quad c_1 + c_2 + 2 &= 0 \\
k = 1:\quad 0.6c_1 + 0.4c_2 + 2 &= 1 \\
0.6c_1 + 0.4(-2 - c_1) &= -1 \quad\Rightarrow\quad 0.2c_1 = -0.2 \quad\Rightarrow\quad c_1 = -1,\ c_2 = -1 \\
y_k &= 2 - 0.6^k - 0.4^k
\end{aligned}$$

Check: $y_2 = y_1 - 0.24y_0 + 0.48 = 1.48$, and the formula gives $2 - 0.36 - 0.16 = 1.48$. Both roots are smaller than 1, so the homogeneous part dies and $y_k$ settles at the particular solution, 2.

![y_(k+2) − y_(k+1) + 0.24y_k = 0.48 from 0 and 1: the particular solution is the line at 2, the homogeneous part −0.6^k − 0.4^k starts at −2 and dies away, and their sum goes 0, 1, 1.48, 1.72, 1.8448 and settles at 2](../../images/sweep-de-particular.svg)

## Worked example 2: a polynomial forcing
<!-- bite: 1cf234d1-470d-4439-bf5f-3736930fd5a6 -->

Solve $y_{k+1} - 2y_k = k$ with $y_0 = 0$.

What we know: $a = 2$, $f(k) = k$, $y_0 = 0$. What we want: $y_k = ?$

The forcing has degree 1, so try $Ak + B$:

$$\begin{aligned}
A(k + 1) + B - 2(Ak + B) &= k \\
-Ak + (A - B) &= k \\
k \text{ terms:}\quad -A &= 1 \quad\Rightarrow\quad A = -1 \\
\text{constants:}\quad A - B &= 0 \quad\Rightarrow\quad B = -1 \\
y_k^{(p)} &= -k - 1 \\
y_k &= c\,2^k - k - 1 \\
k = 0:\quad c - 1 &= 0 \quad\Rightarrow\quad c = 1 \\
y_k &= 2^k - k - 1
\end{aligned}$$

Check: $y_2 = 2y_1 + 1 = 2 \times 0 + 1 = 1$, and the formula gives $4 - 2 - 1 = 1$.

![y_(k+1) − 2y_k = k from 0: the particular line −k − 1, the doubling part 2^k, and their sum 0, 0, 1, 4, 11, 26, 57](../../images/sweep-de-polynomial.svg)

## When the forcing matches a root
<!-- bite: 65ff0fea-b6b7-49ef-b3ba-9ef833c7afb1 -->

The table fails when the forcing already solves the homogeneous equation. Take $y_{k+2} - 5y_{k+1} + 6y_k = 2^k$, whose roots are 2 and 3. The trial $A\,2^k$ gives

$$A\,2^k(4 - 10 + 6) = 0,$$

which can never equal $2^k$. The fix is the same as for a repeated root in part 1:

**If the forcing's base is a root of the auxiliary equation, multiply the trial by $k$; if it is a double root, by $k^2$.**

In words: when the plain trial is already used up by the homogeneous solution, take the next shape along. A constant forcing counts as $1^k$, so it resonates when 1 is a root.

## Worked example 3: resonance
<!-- bite: 0360df64-f7eb-4a26-9a29-d0a951083136 -->

Solve $y_{k+2} - 5y_{k+1} + 6y_k = 2^k$ with $y_0 = 0$, $y_1 = 0$.

What we know: roots $2$ and $3$, $f(k) = 2^k$ with base $2$ a root, $y_0 = y_1 = 0$. What we want: $y_k = ?$

$$\begin{aligned}
\text{trial } Ak\,2^k:\quad A(k + 2)2^{k+2} - 5A(k + 1)2^{k+1} + 6Ak\,2^k &= 2^k \\
A\,2^k\big[4(k + 2) - 10(k + 1) + 6k\big] &= 2^k &&\text{take out } 2^k \\
A\,2^k\,(-2) &= 2^k &&\text{the } k \text{ terms cancel} \\
A &= -\tfrac12 \quad\Rightarrow\quad y_k^{(p)} = -k\,2^{k-1} \\
y_k &= c_1 2^k + c_2 3^k - k\,2^{k-1} \\
k = 0:\quad c_1 + c_2 &= 0 \\
k = 1:\quad 2c_1 + 3c_2 - 1 &= 0 \quad\Rightarrow\quad c_2 = 1,\ c_1 = -1 \\
y_k &= 3^k - 2^k - k\,2^{k-1}
\end{aligned}$$

Check: $y_2 = 5y_1 - 6y_0 + 2^0 = 1$, and the formula gives $9 - 4 - 4 = 1$; $y_3 = 5 \times 1 - 0 + 2 = 7$, and $27 - 8 - 12 = 7$.

![When the forcing is a root: the trial A·2^k gives 0 = 2^k, which no A fixes; the trial A·k·2^k gives −2A·2^k = 2^k, so A = −1/2; from 0 and 0 the solution 3^k − 2^k − k·2^(k−1) gives 0, 0, 1, 7, 33, 131](../../images/sweep-de-resonance.svg)

## Stability
<!-- bite: 9d19f705-35f6-4320-88ed-b3b0dbd6aee4 -->

Every homogeneous solution is built from the powers $r^k$ of the roots. A power shrinks to 0 exactly when its root has size less than 1, so:

$$\text{every solution of the homogeneous equation dies away} \iff |r| < 1 \text{ for every root}.$$

In words: draw the circle of radius 1 around 0 in the complex plane; the equation is stable when all the roots are inside it. For a forced equation this means the starting values are forgotten and $y_k$ settles to the particular solution, as in worked example 1. A root of size exactly 1 keeps its part going forever without growing, as the swinging solution in part 1's last worked problem did.

This is why stability matters in practice. A digital controller, a filter, or a step rule for a differential equation is a difference equation. If one of its roots is outside the circle, the tiniest rounding error grows like that root to the power $k$.

## Worked example 4: inside or outside the circle
<!-- bite: 306ae07c-53d5-40b6-a241-9ab4f9a13060 -->

Which of these is stable? A: $y_{k+2} - 1.2y_{k+1} + 0.5y_k = 0$. B: $y_{k+2} - 2.5y_{k+1} + y_k = 0$.

What we know: the coefficients. What we want: the roots, their sizes $|r| = ?$, and stable or not.

$$\begin{aligned}
\text{A:}\quad r &= \frac{1.2 \pm \sqrt{1.44 - 2}}{2} = 0.6 \pm 0.3742i \\
|r| &= \sqrt{0.6^2 + 0.3742^2} = \sqrt{0.5} = 0.7071 < 1 &&\text{stable} \\
\text{B:}\quad r &= \frac{2.5 \pm \sqrt{6.25 - 4}}{2} = \frac{2.5 \pm 1.5}{2} = 2,\ 0.5 \\
|r| &= 2 > 1 &&\text{unstable}
\end{aligned}$$

For complex roots there is a shortcut: the two roots multiply to $q$, so $|r|^2 = q$ and $|r| = \sqrt{0.5}$ straight away. From $y_0 = y_1 = 1$, A has fallen to $0.0210$ by $k = 12$, while B has grown to $1365.33$.

![The two equations' roots on the complex plane with the unit circle. A's roots 0.6 ± 0.374i sit inside, size 0.7071, and A is 0.0210 at k = 12. B's roots are 0.5, inside, and 2, outside, and B is 1365.33 at k = 12](../../images/sweep-de-stability.svg)

## Step rules are difference equations
<!-- bite: 40d8ec69-813c-4235-af4a-cf97665a6823 -->

Any rule that steps a differential equation forward is a difference equation, and its roots tell you whether it can be trusted. Take $y' = -y$, whose true solution $e^{-t}$ dies away. [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|Lesson 10]]'s central difference gives the slope at step $n$ as $(y_{n+1} - y_{n-1})/(2h)$. Setting that equal to $-y_n$ gives a step rule:

$$y_{n+1} = y_{n-1} - 2h\,y_n.$$

In words: the next value is the one two steps back, minus $2h$ times the current one. It is second order, so it has two roots, even though the problem $y' = -y$ has only one solution. One root copies $e^{-h}$. The other is parasitic: it belongs to the rule, not the problem.

## Worked example 5: the parasitic root
<!-- bite: 058ce687-0f75-414e-9e26-09ce3a44d58b -->

For the rule $y_{n+1} = y_{n-1} - 2h\,y_n$ on $y' = -y$ with $h = 0.1$, find both roots and say what happens.

What we know: $h = 0.1$, so $2h = 0.2$. What we want: $r_1 = ?$, $r_2 = ?$, and whether the rule is stable.

$$\begin{aligned}
y_{n+1} + 0.2y_n - y_{n-1} &= 0 \\
r^2 + 0.2r - 1 &= 0 &&\text{shift by one: } y_{n-1} \to r^0 \\
r &= \frac{-0.2 \pm \sqrt{0.04 + 4}}{2} = -0.1 \pm \sqrt{1.01} \\
r_1 &= 0.9050, \qquad r_2 = -1.1050 \\
e^{-0.1} &= 0.9048 &&r_1 \text{ copies the true decay}
\end{aligned}$$

$|r_2| = 1.105 > 1$, so the rule is unstable. Started exactly, with $y_1 = e^{-0.1}$, only a tiny amount of $r_2^k$ is present: about $7.5 \times 10^{-5}$ times. But it grows by 10.5% a step while the true part shrinks, and it flips sign every step. The two roots always multiply to $-1$, so one of them is outside the circle for every $h$: making the step smaller does not save this rule. [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Lesson 16]] meets this again when it chooses step rules for differential equations.

## Seeing the parasite take over
<!-- bite: 6c5ce487-a705-4e1e-b0a4-aafca9a16b68 -->

![The central-difference rule y_(n+1) = y_(n−1) − 0.2y_n on y′ = −y, started exactly. Up to t = 3 the red dots follow e^(−t); after about t = 4 they swing above and below zero with growing size, reaching 0.2201 at t = 8, where the true value is 0.00034](../../images/sweep-de-leapfrog.svg)

Up to $t = 3$ the rule is excellent: at $t = 3$ it gives $0.0515$ against the true $0.0498$. Then the parasitic part, growing like $1.105^n$, catches up with the true part, shrinking like $0.905^n$. By $t = 8$ the computed value is $0.2201$ and swinging in sign at every step, while the true value is $0.00034$. Nothing in the rule was coded wrong. The difference equation simply has a root the differential equation doesn't.

## Common pitfalls
<!-- bite: 06b847ca-b28b-417a-975c-a5174aa7c37e -->

1. **Fitting the constants to the homogeneous part alone.** Fit $y_0$ and $y_1$ to the full solution, particular part included.
2. **Missing resonance.** Before trying $A\,b^k$, check whether $b$ is a root; a constant forcing resonates when 1 is a root.
3. **Using a trial of too low a degree.** Forcing $k^2$ needs $A + Bk + Ck^2$, not just $Ck^2$.
4. **Judging stability from the coefficients.** Check the sizes of the roots: B in worked example 4 has a root of 0.5 inside the circle and is still unstable because of the other one.
5. **Trusting a step rule because it is accurate for a while.** A parasitic root can sit quietly for dozens of steps before it takes over.

## Check your understanding
<!-- bite: 17a35373-6098-4f29-8cf1-fcb9b8bfb442 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8fe4e461" -->
   The roots of the auxiliary equation are 2 and 5. Which trial do you use for the forcing $3k + 1$?

   - [ ] $A$
   - [x] $Ak + B$
   - [ ] $Ak^2 + Bk$
   - [ ] $A\,3^k$

   <details><summary>Answer</summary>

   $Ak + B$. The forcing is a degree-1 polynomial, and 1 is not a root, so there is no resonance.

   </details>

2. <!-- q: mcq id="8fdc4c51" -->
   The roots of the auxiliary equation are 1 and 4. Which trial do you use for the forcing $5 \times 4^k$?

   - [ ] $A\,4^k$
   - [x] $Ak\,4^k$
   - [ ] $Ak^2\,4^k$
   - [ ] $A + B\,4^k$

   <details><summary>Answer</summary>

   $Ak\,4^k$. The base 4 is a single root, so the plain trial $A\,4^k$ gives 0 on the left; multiply it by $k$.

   </details>

3. <!-- q: mcq id="f522cbaa" -->
   An auxiliary equation has the roots $0.9$ and $-1.05$. Is the equation stable?

   - [ ] Yes, because one root is inside the unit circle.
   - [ ] Yes, because the roots add to less than 1 in size.
   - [x] No, because $-1.05$ has size more than 1.
   - [ ] No, because one root is negative.

   <details><summary>Answer</summary>

   No. Stability needs every root inside the circle, and $|-1.05| = 1.05 > 1$. A negative root inside the circle would be fine: it only makes its part swing.

   </details>

4. <!-- q: mcq id="7a11da1a" -->
   Why can't the particular solution alone be the answer to a problem with starting values?

   - [ ] It doesn't satisfy the equation.
   - [x] It has no free constants, so in general it can't match $y_0$ and $y_1$.
   - [ ] It is only valid for large $k$.
   - [ ] It always grows.

   <details><summary>Answer</summary>

   The particular solution is one fixed sequence. Adding the homogeneous solution adds two free constants without changing the right-hand side, and those constants match the starting values.

   </details>

5. <!-- q: mcq id="041856e2" -->
   A two-step rule for $y' = -y$ has the roots $0.95$ and $-1.02$. What do you expect over many steps?

   - [ ] A good answer, since $0.95$ is close to $e^{-h}$.
   - [x] A good answer at first, then a growing swing that takes over.
   - [ ] A swing from the very first step.
   - [ ] A value that settles at a wrong constant.

   <details><summary>Answer</summary>

   The root $-1.02$ is parasitic and outside the circle. It starts tiny, so the answer is good for a while, then it grows and flips sign every step until it swamps the true decay.

   </details>

## Check your understanding: worked problems
<!-- bite: 42407935-3ff5-4510-a7ca-361aad8b64a4 -->

1. <!-- q: exact id="d8a56235" answer="5.25" tolerance="0.001" -->
   Solve $y_{k+1} - 0.5y_k = 3$ with $y_0 = 0$, and give $y_3$.

   <details><summary>Answer</summary>

   What we know: $a = 0.5$, $f(k) = 3$, $y_0 = 0$. What we want: $y_3 = ?$

   $$\begin{aligned}
   \text{trial } A:\quad A - 0.5A &= 3 \quad\Rightarrow\quad A = 6 \\
   y_k &= c\,0.5^k + 6, \qquad c + 6 = 0 \quad\Rightarrow\quad c = -6 \\
   y_3 &= 6 - 6 \times 0.125 = 5.25
   \end{aligned}$$

   Stepping gives the same: $0 \to 3 \to 4.5 \to 5.25$.

   </details>

2. <!-- q: exact id="495b3bcd" answer="0.5" tolerance="0.0001" -->
   Find the constant $A$ in the particular solution $A\,3^k$ of $y_{k+2} - 3y_{k+1} + 2y_k = 3^k$.

   <details><summary>Answer</summary>

   What we know: roots $1$ and $2$, so 3 is not a root. What we want: $A = ?$

   $$\begin{aligned}
   A\,3^{k+2} - 3A\,3^{k+1} + 2A\,3^k &= 3^k \\
   A\,3^k(9 - 9 + 2) &= 3^k &&\text{take out } 3^k \\
   2A &= 1 \quad\Rightarrow\quad A = 0.5
   \end{aligned}$$

   </details>

3. <!-- q: exact id="a7ab9dae" answer="10" tolerance="0" -->
   Solve $y_{k+1} - 3y_k = 2k$ with $y_0 = 0$, and give $y_3$.

   <details><summary>Answer</summary>

   What we know: $a = 3$, $f(k) = 2k$, $y_0 = 0$. What we want: $y_3 = ?$

   $$\begin{aligned}
   \text{trial } Ak + B:\quad A(k + 1) + B - 3Ak - 3B &= 2k \\
   -2Ak + (A - 2B) &= 2k \quad\Rightarrow\quad A = -1,\ B = -\tfrac12 \\
   y_k &= c\,3^k - k - \tfrac12, \qquad c - \tfrac12 = 0 \quad\Rightarrow\quad c = \tfrac12 \\
   y_3 &= \tfrac12 \times 27 - 3 - \tfrac12 = 10
   \end{aligned}$$

   Stepping gives the same: $0 \to 0 \to 2 \to 10$.

   </details>

4. <!-- q: exact id="4600a023" answer="0.5" tolerance="0.0001" -->
   For $y_{k+1} - 2y_k = 2^k$, the trial is $Ak\,2^k$ because 2 is the root. Find $A$.

   <details><summary>Answer</summary>

   What we know: root $2$, $f(k) = 2^k$. What we want: $A = ?$

   $$\begin{aligned}
   A(k + 1)2^{k+1} - 2Ak\,2^k &= 2^k \\
   A\,2^k\big[2(k + 1) - 2k\big] &= 2^k \\
   2A &= 1 \quad\Rightarrow\quad A = 0.5
   \end{aligned}$$

   </details>

5. <!-- q: exact id="cee43a31" answer="0.7" tolerance="0.0001" -->
   Find the size of the larger root of $y_{k+2} - y_{k+1} + 0.21y_k = 0$. Is the equation stable?

   <details><summary>Answer</summary>

   What we know: $p = -1$, $q = 0.21$. What we want: the larger $|r| = ?$

   $$\begin{aligned}
   r &= \frac{1 \pm \sqrt{1 - 0.84}}{2} = \frac{1 \pm 0.4}{2} = 0.7,\ 0.3
   \end{aligned}$$

   The larger size is $0.7 < 1$, so the equation is stable.

   </details>

## Before moving on
<!-- bite: b3608247-8506-4bee-874c-b2a25358ade2 -->

You can solve forced difference equations with constant, polynomial and power forcing, handle resonance, judge stability from the roots, and spot a parasitic root in a step rule. Difference tables come back next, used the other way: instead of turning a table into derivatives, you fit a curve through the table to read off values between its points.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|12 — Interpolation and Approximation 1: Polynomials Through Points]]: interpolating or fitting, Lagrange and barycentric forms, the Runge phenomenon and Chebyshev points.

---

## Related
<!-- bite: 0f96fc3e-743c-4ebc-9b2e-4558ef561141 -->

- [[control-theory/84-digital-control-3|Digital Control 3]]: controllers as difference equations, and their stability
- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|Ordinary Differential Equations 2]]: stability of step rules
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: a3e5b3be-ce99-4050-a149-a9eaac0b57ea -->

**Level:** Intermediate. **Covers:** particular solutions for constant, polynomial, power and trigonometric forcing, resonance, stability from the roots of the auxiliary equation, and parasitic roots of step rules. Part 2 of 2 on difference equations. **Sources:** Elaydi, *An Introduction to Difference Equations*; Stroud, *Advanced Engineering Mathematics*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
