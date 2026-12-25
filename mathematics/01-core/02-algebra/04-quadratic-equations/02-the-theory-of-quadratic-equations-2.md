---
id: 0ae6ed81-a918-4ad2-88a3-4adf06c71078
---

# The Theory of Quadratic Equations 2: Roots Without Solving

**The three numbers in a quadratic equation already tell you what kind of roots it has, what they add up to and what they multiply to.**

## Before you start
<!-- bite: 6dab0d65-d449-44ef-a101-a7fa5cc18dda -->

- You can solve a quadratic equation with the formula: [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]].

**What you will be able to do after this lesson:**

1. Say what kind of roots an equation has without solving it.
2. Find the sum and the product of the roots by looking.
3. Work out things like $\alpha^2 + \beta^2$ without finding $\alpha$ or $\beta$.
4. Build an equation when you are given its roots.

## What the discriminant is
<!-- bite: b1900c1d-63da-4174-9b7d-d4e51e34a102 -->

Remember the formula from the last lesson?

$$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$$

Everything depends on the piece under the square root sign. If it is positive, you can take the root, and $\pm$ gives two answers. If it is 0, adding 0 and subtracting 0 give the same answer. If it is negative, no ordinary number will do, because no real number has a negative square.

> **The discriminant of $ax^2 + bx + c = 0$ is $D = b^2 - 4ac$. It decides the nature of the roots.**

Big word, small job. To "discriminate" is to tell things apart, and this number tells equations apart. The **nature** of the roots just means what kind they are.

## Think of it like this
<!-- bite: 0fde36f2-525f-467e-982d-0fa295a96230 -->

You press the doorbell at a friend's house. From the sound you already know whether somebody is home, before the door opens. $D$ is the doorbell. You press it, listen for positive, zero or negative, and you know what is behind the door.

**Where the picture stops matching.** The doorbell can't tell you who is at home. But $D$ goes a bit further: it also tells you how far apart the roots are, because the formula walks $\dfrac{\sqrt D}{2a}$ to each side of the middle.

## The three cases
<!-- bite: df82b754-be3c-4e38-995e-1e6c7700bed4 -->

| $D = b^2 - 4ac$ | Nature of the roots | The curve |
| :--- | :--- | :--- |
| $D > 0$ | two different real roots | crosses the $x$-axis twice |
| $D = 0$ | one repeated root, also called equal roots | touches the $x$-axis |
| $D < 0$ | no real roots (two complex roots) | never meets the $x$-axis |

![Three curves. With D above 0 the curve crosses the axis twice. With D equal to 0 it touches the axis once. With D below 0 it stays above the axis and never reaches it.](../../../images/quad-three.svg)

## Two more things D tells you
<!-- bite: 2ffdd56d-e526-4909-97b6-a296136d5c83 -->

Exams ask for these too:

- If $D$ is a perfect square, such as 25 or 49, and $a$, $b$ and $c$ are whole numbers, the roots are **rational** (fractions or whole numbers). It would have factorised.
- "Real roots" with nothing else said means $D \ge 0$, because equal roots are real too.

A **real** number is any number on the number line. The complex roots of the last row live off that line, and they have [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|their own lesson]].

## Worked example 1: three equations, three answers
<!-- bite: b37f593a-9e27-4794-ad3b-54337d76d299 -->

**Find the nature of the roots of (a) $2x^2 - 3x - 1 = 0$, (b) $4x^2 - 12x + 9 = 0$, (c) $x^2 + 2x + 5 = 0$.**

**(a)** $a = 2$, $b = -3$, $c = -1$.

$$\begin{aligned}
D &= b^2 - 4ac &&\text{put the values in} \\
&= (-3)^2 - 4(2)(-1) &&\text{square, and multiply} \\
&= 9 + 8 &&\text{add} \\
&= \mathbf{17}
\end{aligned}$$

$17 > 0$: **two different real roots**. 17 is not a perfect square, so they are irrational.

**(b)** $a = 4$, $b = -12$, $c = 9$.

$$\begin{aligned}
D &= b^2 - 4ac &&\text{put the values in} \\
&= (-12)^2 - 4(4)(9) &&\text{square, and multiply} \\
&= 144 - 144 &&\text{subtract} \\
&= \mathbf{0}
\end{aligned}$$

**One repeated root.** It is $x = -\dfrac{b}{2a} = \dfrac{12}{8} = \dfrac32$.

**(c)** $a = 1$, $b = 2$, $c = 5$.

$$\begin{aligned}
D &= b^2 - 4ac &&\text{put the values in} \\
&= 2^2 - 4(1)(5) &&\text{square, and multiply} \\
&= 4 - 20 &&\text{subtract} \\
&= \mathbf{-16}
\end{aligned}$$

$-16 < 0$: **no real roots**.

![Three curves. 2x² − 3x − 1 crosses the axis twice, 4x² − 12x + 9 touches it at 1.5, and x² + 2x + 5 stays above it.](../../../images/quad-nature.svg)

## Worked example 2: make the roots equal
<!-- bite: e24e146a-80e6-4d09-a889-69bf6d6242a2 -->

**For which values of $k$ does $x^2 + kx + 9 = 0$ have equal roots?**

What we know: $a = 1$, $b = k$, $c = 9$, and equal roots mean $D = 0$. What we want: $k = \;?$

$$\begin{aligned}
b^2 - 4ac &= 0 &&\text{put the values in} \\
k^2 - 4(1)(9) &= 0 &&\text{multiply} \\
k^2 - 36 &= 0 &&\text{add 36 to both sides} \\
k^2 &= 36 &&\text{take the square root of both sides} \\
k &= \mathbf{\pm 6}
\end{aligned}$$

**Check.** $k = 6$: $x^2 + 6x + 9 = (x + 3)^2$, a repeated root ✓. $k = -6$: $x^2 - 6x + 9 = (x - 3)^2$ ✓.

![Two curves that each touch the axis once: x² + 6x + 9 at −3, and x² − 6x + 9 at 3.](../../../images/quad-equal.svg)

## Worked example 3: a whole range of values
<!-- bite: b650652d-d148-49ab-be1a-ae17daceb0fd -->

**For which values of $k$ does $x^2 + kx + (k + 3) = 0$ have two different real roots?**

What we know: $a = 1$, $b = k$, $c = k + 3$, and we need $D > 0$.

$$\begin{aligned}
b^2 - 4ac &> 0 &&\text{put the values in} \\
k^2 - 4(1)(k + 3) &> 0 &&\text{open the bracket} \\
k^2 - 4k - 12 &> 0 &&\text{factorise} \\
(k - 6)(k + 2) &> 0
\end{aligned}$$

The two brackets are 0 at $k = 6$ and $k = -2$. The answer can only change from positive to negative at those two places. So they cut the number line into three stretches, and we test one number in each:

- $k = -3$: $(-9)(-1) = 9$, positive ✓
- $k = 0$: $(-6)(2) = -12$, negative ✗
- $k = 7$: $(1)(9) = 9$, positive ✓

So $\mathbf{k < -2}$ **or** $\mathbf{k > 6}$.

![The curve k² − 4k − 12 is above 0 to the left of k = −2 and to the right of k = 6, and below 0 in between.](../../../images/quad-range.svg)

## The sum and the product of the roots
<!-- bite: ae916666-4ea7-4891-99e4-5f35e118d4fc -->

The Greek letters $\alpha$ (alpha) and $\beta$ (beta) are the usual names for the two roots. If $\alpha$ and $\beta$ are the roots, then the equation must be $(x - \alpha)(x - \beta) = 0$. Open it, and put it next to the original divided by $a$:

$$\begin{aligned}
(x - \alpha)(x - \beta) &= 0 &&\text{open the brackets} \\
x^2 - \alpha x - \beta x + \alpha\beta &= 0 &&\text{collect the two } x \text{ terms} \\
x^2 - (\alpha + \beta)x + \alpha\beta &= 0 &&\text{compare with } x^2 + \tfrac ba x + \tfrac ca = 0
\end{aligned}$$

## Reading them off the equation
<!-- bite: 7d1710f6-e8be-46b0-b4c6-9877256137ab -->

The two equations are the same, so the parts must match: $-(\alpha + \beta) = \dfrac ba$ and $\alpha\beta = \dfrac ca$.

> **If $\alpha$ and $\beta$ are the roots of $ax^2 + bx + c = 0$, then $\alpha + \beta = -\dfrac ba$ and $\alpha\beta = \dfrac ca$.**

![In ax² + bx + c = 0, b gives the sum of the roots, −b/a, and c gives the product, c/a.](../../../images/quad-sumprod.svg)

The minus belongs to the **sum** only.

## Worked example 4: read them off
<!-- bite: 6decfa4a-6dc3-42d3-be5c-9423f2fffa99 -->

**$\alpha$ and $\beta$ are the roots of $2x^2 + 5x - 6 = 0$. Find $\alpha + \beta$ and $\alpha\beta$.**

What we know: $a = 2$, $b = 5$, $c = -6$.

$$\begin{aligned}
\alpha + \beta &= -\frac ba &&\text{put the values in} \\
&= \mathbf{-\frac52}
\end{aligned}$$

$$\begin{aligned}
\alpha\beta &= \frac ca &&\text{put the values in} \\
&= \frac{-6}{2} &&\text{divide} \\
&= \mathbf{-3}
\end{aligned}$$

The product is negative, so one root is positive and the other is negative. We know that without solving anything.

![The curve y = 2x² + 5x − 6. One root is on each side of 0, and the point halfway between them is −5/4, half of the sum.](../../../images/quad-ex4b.svg)

## Turning everything into sums and products
<!-- bite: 0805bfc4-1548-4cbe-9401-1ba42fad53e4 -->

Questions ask for things like $\alpha^2 + \beta^2$. The trick is to rewrite it using only $\alpha + \beta$ and $\alpha\beta$, because those two we know.

![A square with side α + β, cut into α², β² and two pieces of αβ. Taking the two αβ pieces away leaves α² + β².](../../../images/quad-alpha.svg)

- $\alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta$. That is the picture.
- $\dfrac1\alpha + \dfrac1\beta = \dfrac{\alpha + \beta}{\alpha\beta}$, by using one bottom.
- $(\alpha - \beta)^2 = (\alpha + \beta)^2 - 4\alpha\beta$.
- $\alpha^3 + \beta^3 = (\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta)$.

All of these are **symmetric**: if you swap $\alpha$ and $\beta$, nothing changes. Only symmetric things can be found this way.

## Worked example 5: squares and fractions
<!-- bite: 10b9ce11-d0b9-4645-8ab2-042defbfe1d8 -->

**$\alpha$ and $\beta$ are the roots of $x^2 - 6x + 4 = 0$. Find $\alpha^2 + \beta^2$ and $\dfrac1\alpha + \dfrac1\beta$.**

First the sum and the product: $\alpha + \beta = -\dfrac{-6}{1} = 6$ and $\alpha\beta = \dfrac41 = 4$.

$$\begin{aligned}
\alpha^2 + \beta^2 &= (\alpha + \beta)^2 - 2\alpha\beta &&\text{put the values in} \\
&= 6^2 - 2(4) &&\text{square, and multiply} \\
&= 36 - 8 &&\text{subtract} \\
&= \mathbf{28}
\end{aligned}$$

$$\begin{aligned}
\frac1\alpha + \frac1\beta &= \frac{\alpha + \beta}{\alpha\beta} &&\text{put the values in} \\
&= \frac64 &&\text{divide top and bottom by 2} \\
&= \mathbf{\frac32}
\end{aligned}$$

The roots themselves are the ugly $3 \pm \sqrt5$, and we never needed them.

![A square with side α + β, cut into α², β² and two pieces of αβ.](../../../images/quad-alpha.svg)

## Worked example 6: cubes and the gap
<!-- bite: 6a3d6961-80da-4cc6-bcda-5aaeb5cdb551 -->

**$\alpha$ and $\beta$ are the roots of $x^2 - 6x + 4 = 0$, with $\beta > \alpha$. Find $\alpha^3 + \beta^3$ and $\beta - \alpha$.**

The sum is 6 and the product is 4.

$$\begin{aligned}
\alpha^3 + \beta^3 &= (\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta) &&\text{put the values in} \\
&= 6^3 - 3(4)(6) &&\text{cube, and multiply} \\
&= 216 - 72 &&\text{subtract} \\
&= \mathbf{144}
\end{aligned}$$

$$\begin{aligned}
(\beta - \alpha)^2 &= (\alpha + \beta)^2 - 4\alpha\beta &&\text{put the values in} \\
&= 6^2 - 4(4) &&\text{square, and multiply} \\
&= 36 - 16 &&\text{subtract} \\
&= 20
\end{aligned}$$

So $\beta - \alpha = \sqrt{20} = \sqrt{4 \times 5} = \mathbf{2\sqrt5}$. It is the positive one, because $\beta$ is bigger.

![The curve y = x² − 6x + 4 with its roots marked α and β. The gap between them is 2√5.](../../../images/quad-ex5b.svg)

## Building an equation from its roots
<!-- bite: 4f06a35e-1e50-4ce0-8665-f5e9e9c39d5d -->

> **$x^2 - (\text{sum of roots})\,x + (\text{product of roots}) = 0$**

This is $x^2 - (\alpha + \beta)x + \alpha\beta = 0$ in words. So to build an equation you need only the sum and the product of its roots. If there are fractions, multiply through by the bottom to clear them. The equation still has the same roots, because 0 times anything is still 0.

The favourite exam question gives you an equation with roots $\alpha$ and $\beta$, and asks for the equation whose roots are something new, such as $\alpha + 2$ and $\beta + 2$. The method is always the same: find the **new sum**, find the **new product**, and put them in that line.

## Worked example 7: from two known roots
<!-- bite: 4754a182-fef9-466f-974e-178ccdaa2e6d -->

**Find the equation with roots 3 and $-\dfrac52$, using whole numbers only.**

$$\text{Sum} = 3 + \left(-\frac52\right) = \frac12, \qquad \text{Product} = 3 \times \left(-\frac52\right) = -\frac{15}{2}$$

$$\begin{aligned}
x^2 - (\text{sum})\,x + (\text{product}) &= 0 &&\text{put the values in} \\
x^2 - \frac12x - \frac{15}{2} &= 0 &&\text{multiply both sides by 2} \\
\mathbf{2x^2 - x - 15} &\;\mathbf{= 0}
\end{aligned}$$

**Check** with $x = 3$: $18 - 3 - 15 = 0$ ✓.

![The curve y = 2x² − x − 15 crosses the axis at −2.5 and 3.](../../../images/quad-ex7b.svg)

## Worked example 8: every root moved by 2
<!-- bite: 4255d34a-5c5d-4a6b-9e78-86e858bb3278 -->

**$\alpha$ and $\beta$ are the roots of $x^2 - 5x + 2 = 0$. Find the equation with roots $\alpha + 2$ and $\beta + 2$.**

The old sum is $\alpha + \beta = 5$ and the old product is $\alpha\beta = 2$.

$$\begin{aligned}
\text{New sum} &= (\alpha + 2) + (\beta + 2) &&\text{collect the numbers} \\
&= (\alpha + \beta) + 4 &&\text{put the value in} \\
&= 5 + 4 &&\text{add} \\
&= 9
\end{aligned}$$

$$\begin{aligned}
\text{New product} &= (\alpha + 2)(\beta + 2) &&\text{open the brackets} \\
&= \alpha\beta + 2\alpha + 2\beta + 4 &&\text{take 2 out of the middle terms} \\
&= \alpha\beta + 2(\alpha + \beta) + 4 &&\text{put the values in} \\
&= 2 + 2(5) + 4 &&\text{multiply, then add} \\
&= 16
\end{aligned}$$

So the equation is $\mathbf{x^2 - 9x + 16 = 0}$.

![Two copies of the same curve. The second is moved 2 to the right, so its roots are α + 2 and β + 2.](../../../images/quad-shift.svg)

## Worked example 9: every root turned upside down
<!-- bite: ab6c0cf9-f96c-4492-94e4-2a79b8d63ebf -->

**$\alpha$ and $\beta$ are the roots of $x^2 - 5x + 2 = 0$. Find the equation with roots $\dfrac1\alpha$ and $\dfrac1\beta$.**

The old sum is 5 and the old product is 2.

$$\begin{aligned}
\text{New sum} &= \frac1\alpha + \frac1\beta &&\text{use one bottom} \\
&= \frac{\alpha + \beta}{\alpha\beta} &&\text{put the values in} \\
&= \frac52
\end{aligned}$$

$$\begin{aligned}
\text{New product} &= \frac1\alpha \times \frac1\beta &&\text{multiply} \\
&= \frac{1}{\alpha\beta} &&\text{put the value in} \\
&= \frac12
\end{aligned}$$

$$\begin{aligned}
x^2 - (\text{sum})\,x + (\text{product}) &= 0 &&\text{put the values in} \\
x^2 - \frac52x + \frac12 &= 0 &&\text{multiply both sides by 2} \\
\mathbf{2x^2 - 5x + 1} &\;\mathbf{= 0}
\end{aligned}$$

Look: the old numbers were 1, $-5$, 2, and the new ones are 2, $-5$, 1. Turning the roots upside down reverses the numbers.

![Two curves. x² − 5x + 2 has roots 0.44 and 4.56. 2x² − 5x + 1 has roots 0.22 and 2.28.](../../../images/quad-recip.svg)

## Worked example 10: one root is three times the other
<!-- bite: 21c1fee0-d77b-4af1-b73f-230d46ddc485 -->

**One root of $x^2 - 8x + k = 0$ is three times the other. Find $k$.**

Call the roots $\alpha$ and $3\alpha$. The sum of the roots must be 8.

$$\begin{aligned}
\alpha + 3\alpha &= 8 &&\text{collect like terms} \\
4\alpha &= 8 &&\text{divide both sides by 4} \\
\alpha &= 2
\end{aligned}$$

So the roots are 2 and 6. The product of the roots is $k$:

$$\begin{aligned}
k &= \alpha \times 3\alpha &&\text{put the value in} \\
&= 2 \times 6 &&\text{multiply} \\
&= \mathbf{12}
\end{aligned}$$

**Check.** $x^2 - 8x + 12 = (x - 2)(x - 6)$ ✓.

![The curve y = x² − 8x + 12 crosses the axis at 2 and at 6, which is three times 2.](../../../images/quad-ex10.svg)

## The theory on one page
<!-- bite: 06d7bb81-d075-4215-83dc-4577fc0e3ef1 -->

1. **Nature of the roots:** find $D = b^2 - 4ac$. Positive: two different real roots. Zero: equal roots. Negative: no real roots.
2. **"Find $k$" questions:** turn the words into $D = 0$, $D > 0$, $D \ge 0$ or $D < 0$, then solve for $k$.
3. **Sum and product:** $\alpha + \beta = -\dfrac ba$ and $\alpha\beta = \dfrac ca$.
4. **Rewrite, then put in:** $\alpha^2 + \beta^2 = (\alpha + \beta)^2 - 2\alpha\beta$, and $\alpha^3 + \beta^3 = (\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta)$.
5. **New equation:** $x^2 - (\text{new sum})\,x + (\text{new product}) = 0$.

**Common traps:**

- $\alpha^2 + \beta^2$ is **not** $(\alpha + \beta)^2$. You must take away $2\alpha\beta$.
- "Real roots" is $D \ge 0$. "Real and different" is $D > 0$.
- Don't forget to divide by $a$. In $2x^2 + 5x - 6 = 0$ the sum is $-\frac52$, not $-5$.

## Check your understanding
<!-- bite: ac7242b4-b39e-4594-a0e8-7ea1f3204fb5 -->

1. <!-- q: mcq id="bc86b50a" -->
   The discriminant of a quadratic equation is 0. What does its curve do?

   - [ ] It crosses the $x$-axis twice
   - [x] It touches the $x$-axis at one point
   - [ ] It never meets the $x$-axis
   - [ ] It is a straight line

   <details><summary>Answer</summary>

   $D = 0$ means one repeated root, so the curve just touches the axis there.

   </details>

2. <!-- q: gap id="2fd58cd2" answers="7;10" -->
   The equation $x^2 - 7x + 10 = 0$ has roots that add up to ___ and multiply to ___.

   <details><summary>Answer</summary>

   Sum $= -\dfrac{-7}{1} = 7$, and product $= \dfrac{10}{1} = 10$. (The roots are 2 and 5.)

   </details>

3. <!-- q: open id="c135ec36" -->
   Without solving it, explain why $3x^2 + 4x - 9 = 0$ must have one positive root and one negative root.

   <details><summary>Answer</summary>

   The product of the roots is $\dfrac ca = \dfrac{-9}{3} = -3$. Two numbers with a negative product must have different signs.

   </details>

4. <!-- q: mcq id="1a208d27" -->
   Which of these is always equal to $\alpha^2 + \beta^2$?

   - [ ] $(\alpha + \beta)^2$
   - [ ] $(\alpha + \beta)^2 + 2\alpha\beta$
   - [x] $(\alpha + \beta)^2 - 2\alpha\beta$
   - [ ] $(\alpha + \beta)^2 - 4\alpha\beta$

   <details><summary>Answer</summary>

   $(\alpha + \beta)^2 = \alpha^2 + 2\alpha\beta + \beta^2$, so take away $2\alpha\beta$. (The last one is $(\alpha - \beta)^2$.)

   </details>

## Check your understanding: worked problems
<!-- bite: 9313dc97-e8f1-48c3-8a5e-b6eeb419b8a3 -->

1. <!-- q: exact id="a3245c6d" answer="-8" -->
   Find the discriminant of $3x^2 + 2x + 1 = 0$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   D &= b^2 - 4ac &&\text{put the values in} \\
   &= 2^2 - 4(3)(1) &&\text{square, and multiply} \\
   &= 4 - 12 &&\text{subtract} \\
   &= \mathbf{-8}
   \end{aligned}$$

   It is negative, so there are no real roots.

   </details>

2. <!-- q: mcq id="6884b54f" -->
   For which values of $m$ does $x^2 + 4x + m = 0$ have real roots?

   - [ ] $m < 4$
   - [x] $m \le 4$
   - [ ] $m \ge 4$
   - [ ] $m \le 16$

   <details><summary>Answer</summary>

   $$\begin{aligned}
   b^2 - 4ac &\ge 0 &&\text{put the values in} \\
   16 - 4m &\ge 0 &&\text{add } 4m \text{ to both sides} \\
   16 &\ge 4m &&\text{divide both sides by 4} \\
   4 &\ge m
   \end{aligned}$$

   So $\mathbf{m \le 4}$. Equal roots ($m = 4$) are real too.

   </details>

3. <!-- q: exact id="47d5e350" answer="43" -->
   $\alpha$ and $\beta$ are the roots of $x^2 - 7x + 3 = 0$. Find $\alpha^2 + \beta^2$.

   <details><summary>Answer</summary>

   $\alpha + \beta = 7$ and $\alpha\beta = 3$.

   $$\begin{aligned}
   \alpha^2 + \beta^2 &= (\alpha + \beta)^2 - 2\alpha\beta &&\text{put the values in} \\
   &= 7^2 - 2(3) &&\text{square, and multiply} \\
   &= 49 - 6 &&\text{subtract} \\
   &= \mathbf{43}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="42e9d1cb" -->
   $\alpha$ and $\beta$ are the roots of $x^2 - 7x + 3 = 0$. Which equation has roots $2\alpha$ and $2\beta$?

   - [ ] $x^2 - 14x + 6 = 0$
   - [x] $x^2 - 14x + 12 = 0$
   - [ ] $x^2 + 14x + 12 = 0$
   - [ ] $2x^2 - 14x + 6 = 0$

   <details><summary>Answer</summary>

   $\alpha + \beta = 7$ and $\alpha\beta = 3$.

   - New sum: $2\alpha + 2\beta = 2(7) = 14$.
   - New product: $2\alpha \times 2\beta = 4\alpha\beta = 4(3) = 12$.

   So the equation is $\mathbf{x^2 - 14x + 12 = 0}$.

   </details>

5. <!-- q: exact id="988d6a67" answer="16" -->
   One root of $x^2 - 10x + k = 0$ is four times the other. Find $k$.

   <details><summary>Answer</summary>

   Call the roots $\alpha$ and $4\alpha$.

   $$\begin{aligned}
   \alpha + 4\alpha &= 10 &&\text{collect like terms} \\
   5\alpha &= 10 &&\text{divide both sides by 5} \\
   \alpha &= 2
   \end{aligned}$$

   The roots are 2 and 8, so $k = 2 \times 8 = \mathbf{16}$.

   </details>

6. <!-- q: open id="c3b41ad5" -->
   $\alpha$ and $\beta$ are the roots of $x^2 - 5x + 2 = 0$. Find the equation with roots $\alpha^2$ and $\beta^2$.

   <details><summary>Answer</summary>

   $\alpha + \beta = 5$ and $\alpha\beta = 2$.

   $$\begin{aligned}
   \text{New sum} &= \alpha^2 + \beta^2 &&\text{rewrite it} \\
   &= (\alpha + \beta)^2 - 2\alpha\beta &&\text{put the values in} \\
   &= 5^2 - 2(2) &&\text{square, and multiply} \\
   &= 25 - 4 &&\text{subtract} \\
   &= 21
   \end{aligned}$$

   New product: $\alpha^2\beta^2 = (\alpha\beta)^2 = 2^2 = 4$.

   So the equation is $\mathbf{x^2 - 21x + 4 = 0}$.

   </details>

## Flashcards
<!-- bite: 093e9e2d-873a-40eb-8a97-a95ec9d47c12 -->

1. <!-- card: id="0c2d9546" --> What is the discriminant?

   <details><summary>Answer</summary>

   $D = b^2 - 4ac$, the part under the square root in the quadratic formula.

   </details>

2. <!-- card: id="5bec4b59" --> What do $D > 0$, $D = 0$ and $D < 0$ mean?

   <details><summary>Answer</summary>

   Two different real roots, one repeated root, and no real roots.

   </details>

3. <!-- card: id="d1fc57a9" --> What are the sum and the product of the roots of $ax^2 + bx + c = 0$?

   <details><summary>Answer</summary>

   Sum $= -\dfrac ba$, product $= \dfrac ca$.

   </details>

4. <!-- card: id="39ee1288" --> How do you build an equation from the sum and product of its roots?

   <details><summary>Answer</summary>

   $x^2 - (\text{sum})\,x + (\text{product}) = 0$

   </details>

5. <!-- card: id="52191f1c" --> Write $\alpha^3 + \beta^3$ using $\alpha + \beta$ and $\alpha\beta$.

   <details><summary>Answer</summary>

   $(\alpha + \beta)^3 - 3\alpha\beta(\alpha + \beta)$

   </details>

## Before moving on
<!-- bite: 4febd386-3c7d-4673-908a-ca49a8af8f84 -->

You are done when you can, with the lesson closed:

- [ ] Say what kind of roots $x^2 + 2x + 5 = 0$ has, without solving it.
- [ ] Find $k$ so that $x^2 + kx + 9 = 0$ has equal roots.
- [ ] Find $\alpha^2 + \beta^2$ for $x^2 - 6x + 4 = 0$.
- [ ] Build the equation with roots $\alpha + 2$ and $\beta + 2$ from $x^2 - 5x + 2 = 0$.

Worked example 3 turned into an inequality, $(k - 6)(k + 2) > 0$, and we tested one number in each stretch. **Next:** [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]], which shows why that works and what to do with every other kind.

## Related
<!-- bite: adb8ed81-6b15-42a7-9c93-a4af04019554 -->

- [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]]: the first part
- [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]]: what the roots are when $D$ is negative

## About this lesson
<!-- bite: 17e9a02d-62c5-48cb-821c-55348da57011 -->

**Level:** Foundation. Part 2 of 2 on quadratic equations. **Covers:** the discriminant and the nature of the roots, the sum and product of the roots, symmetric expressions, and forming an equation from its roots. Every answer is checked, and every picture drawn, by `scripts/diagrams/algebra_100.py`.
