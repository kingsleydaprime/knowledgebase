---
id: 0e0d8c8b-9fcd-4492-a4b0-22d854b1f506
---

# The Theory of Quadratic Equations 1: Solving Them

**A quadratic equation can have two answers, and both of them can be right.**

## Before you start
<!-- bite: f64d7b93-b63b-49a9-9762-afedb436b49c -->

- You can solve an equation such as $3x + 7 = 22$: [[mathematics/01-core/02-algebra/02-linear-equations/01-linear-equations|Linear Equations]].
- You can open brackets and factorise $x^2 + 7x + 12$: [[mathematics/01-core/00-foundations/03-algebraic-manipulation|Algebraic Manipulation]].

**What you will be able to do after this lesson:**

1. Solve a quadratic equation by factorising.
2. Solve one by completing the square.
3. Solve any quadratic equation with the formula.
4. Turn a word problem into a quadratic equation, and pick the answer that makes sense.

## What a quadratic equation is
<!-- bite: 55e8551d-3ea1-4033-9c11-12fa915415f7 -->

In $3x + 7 = 22$ the letter is just $x$. What if the letter is multiplied by itself, as in $x^2 - 4x + 3 = 0$? Then you have a quadratic equation.

> **A quadratic equation is an equation that can be written as $ax^2 + bx + c = 0$, where $a$, $b$ and $c$ are numbers and $a \ne 0$.**

Don't let the letters scare you, they're only holding places for numbers. In $x^2 - 4x + 3 = 0$, $a = 1$, $b = -4$ and $c = 3$. The sign goes with the number. If $a$ were 0, the $x^2$ would disappear, and that is why $a$ can't be 0.

## What a root is
<!-- bite: 5f80862b-9127-4bd5-a148-7169cb7c6a32 -->

A number that makes the equation true is called a **root**. Take $x^2 - 4x + 3 = 0$. Try $x = 1$: $1 - 4 + 3 = 0$ ✓. Try $x = 3$: $9 - 12 + 3 = 0$ ✓. So this equation has two roots, 1 and 3.

![The curve y = x² − 4x + 3 is a U shape. It crosses the x-axis at x = 1 and at x = 3.](../../../images/quad-what.svg)

The graph of a quadratic is a U-shaped curve called a **parabola**. The roots are the places where it crosses the $x$-axis, because that is where $y = 0$.

## Think of it like this
<!-- bite: 3785b0e1-da58-4bf3-9641-77b73a421c55 -->

You want to fence a yard of 40 square metres, and it must be 3 metres longer than it is wide. How wide is it?

![A rectangle with width x and length x + 3. Its area is 40 square metres, so x² + 3x − 40 = 0.](../../../images/quad-yard.svg)

Call the width $x$. The length is $x + 3$, so the area is $x(x + 3) = 40$. Open the bracket and you get $x^2 + 3x = 40$. The $x$ got multiplied by another $x$, because an area is a length times a length. That is where most quadratics come from.

**Where the picture stops matching.** A yard can't be $-8$ metres wide, but $-8$ can still be a root of the equation. The equation doesn't know that it is about a yard. We will finish this one in Worked example 9.

## Way 1: factorising
<!-- bite: bd22fe26-7a5b-4830-813d-101e82aabd58 -->

If two numbers multiply to give 0, one of them must be 0. There is no other way to get 0. So if we can write the equation as two brackets multiplied together, we solve each bracket alone.

For $x^2 + bx + c$, look for two numbers that **multiply to $c$** and **add to $b$**. Those two numbers go in the brackets.

![Two rectangles. x² + 7x + 10 is cut into x², 5x, 2x and 10, so its sides are x + 2 and x + 5. x² + 7x + 12 is cut into x², 4x, 3x and 12, so its sides are x + 3 and x + 4.](../../../images/quad-split.svg)

Look at the left picture. The two orange strips, $2x$ and $5x$, add up to $7x$. The green corner is $2 \times 5 = 10$. So the same two numbers must add to 7 and multiply to 10.

## Worked example 1: the plain case
<!-- bite: 83b2b110-d92e-44ca-a8bb-cc303f0e6b53 -->

**Solve $x^2 + 7x + 10 = 0$.**

Two numbers that multiply to 10 and add to 7: 2 and 5.

$$\begin{aligned}
x^2 + 7x + 10 &= 0 &&\text{write it as two brackets} \\
(x + 2)(x + 5) &= 0 &&\text{one of the brackets must be 0}
\end{aligned}$$

- $x + 2 = 0$ gives $x = -2$.
- $x + 5 = 0$ gives $x = -5$.

So $\mathbf{x = -2}$ **or** $\mathbf{x = -5}$.

**Check.** $(-2)^2 + 7(-2) + 10 = 4 - 14 + 10 = 0$ ✓, and $(-5)^2 + 7(-5) + 10 = 25 - 35 + 10 = 0$ ✓.

![The curve y = x² + 7x + 10 crosses the x-axis at −5 and −2.](../../../images/quad-ex1.svg)

The signs changed: the bracket $(x + 2)$ gives the root $-2$.

## Worked example 2: when c is negative
<!-- bite: 70b60105-9c32-48a6-899a-9882fde6d6a7 -->

**Solve $x^2 - 2x - 15 = 0$.**

The two numbers multiply to $-15$, so one is positive and one is negative. They add to $-2$, so the bigger one is the negative one: $3$ and $-5$.

$$\begin{aligned}
x^2 - 2x - 15 &= 0 &&\text{write it as two brackets} \\
(x + 3)(x - 5) &= 0 &&\text{one of the brackets must be 0}
\end{aligned}$$

- $x + 3 = 0$ gives $x = -3$.
- $x - 5 = 0$ gives $x = 5$.

So $\mathbf{x = -3}$ **or** $\mathbf{x = 5}$.

**Check.** $9 + 6 - 15 = 0$ ✓, and $25 - 10 - 15 = 0$ ✓.

![The curve y = x² − 2x − 15 crosses the x-axis at −3 and 5.](../../../images/quad-ex2.svg)

## Worked example 3: a number in front of x²
<!-- bite: 31839d4e-941c-44a1-abd1-0cbd772f52b6 -->

**Solve $2x^2 + 7x + 3 = 0$.**

Now multiply $a$ by $c$ first: $2 \times 3 = 6$. Find two numbers that multiply to 6 and add to 7: 6 and 1. Use them to split the middle term.

$$\begin{aligned}
2x^2 + 7x + 3 &= 0 &&\text{split } 7x \text{ into } 6x + x \\
2x^2 + 6x + x + 3 &= 0 &&\text{take } 2x \text{ out of the first two terms} \\
2x(x + 3) + x + 3 &= 0 &&\text{put the last two in a bracket} \\
2x(x + 3) + 1(x + 3) &= 0 &&\text{take out the bracket } (x + 3) \\
(x + 3)(2x + 1) &= 0 &&\text{one of the brackets must be 0}
\end{aligned}$$

- $x + 3 = 0$ gives $x = -3$.
- $2x + 1 = 0$ gives $2x = -1$, so $x = -\dfrac12$.

So $\mathbf{x = -3}$ **or** $\mathbf{x = -\dfrac12}$.

**Check.** $2(9) - 21 + 3 = 0$ ✓, and $2\left(\frac14\right) - \frac72 + 3 = 0$ ✓.

![The curve y = 2x² + 7x + 3 crosses the x-axis at −3 and −½.](../../../images/quad-ex3.svg)

## Way 2: completing the square
<!-- bite: b68998b7-6a43-4076-9540-31e756430688 -->

Try to factorise $x^2 + 6x + 4$. Two numbers that multiply to 4 and add to 6? 1 and 4 add to 5. 2 and 2 add to 4. Nothing works, but the equation still has roots. So we need another way.

An equation like $(x + 3)^2 = 5$ is easy, because we just take the square root of both sides. Completing the square turns any quadratic into that shape.

## The missing corner
<!-- bite: 41bc4aa4-a000-4c43-b5dd-8d778ec76335 -->

![A big square of side x + 3 with one corner missing. The pieces are x², 3x and 3x, which make x² + 6x. The missing corner is 3 by 3, which is 9.](../../../images/quad-square.svg)

$x^2 + 6x$ is a square with its corner missing. The strips are $3x$ each, because 3 is half of 6. So the missing corner is $3 \times 3 = 9$.

> **To complete the square on $x^2 + bx$, add $\left(\dfrac b2\right)^2$: half of the number in front of $x$, squared.**

## Worked example 4: an even middle number
<!-- bite: bb1a8313-f699-4133-a4bc-0c7dde76894b -->

**Solve $x^2 + 6x + 4 = 0$ by completing the square.**

Half of 6 is 3, and $3^2 = 9$.

$$\begin{aligned}
x^2 + 6x + 4 &= 0 &&\text{subtract 4 from both sides} \\
x^2 + 6x &= -4 &&\text{add 9 to both sides} \\
x^2 + 6x + 9 &= 5 &&\text{write the left side as a square} \\
(x + 3)^2 &= 5 &&\text{take the square root of both sides} \\
x + 3 &= \pm\sqrt5 &&\text{subtract 3 from both sides} \\
x &= \mathbf{-3 \pm \sqrt5}
\end{aligned}$$

The sign $\pm$ is read "plus or minus". It is there because $\sqrt5$ and $-\sqrt5$ both square to 5. As decimals: $x = -0.76$ or $x = -5.24$.

![The curve y = x² + 6x + 4 crosses the x-axis at −5.24 and −0.76. Its lowest point is at x = −3, halfway between them.](../../../images/quad-ex4.svg)

The lowest point of the curve is at $x = -3$, and the two roots are $\sqrt5$ away from it on each side.

## Worked example 5: an odd middle number
<!-- bite: 255f8ef4-16f0-467b-a91f-d9f93d05ae97 -->

**Solve $x^2 - 5x + 3 = 0$ by completing the square.**

Half of $-5$ is $-\dfrac52$, and $\left(-\dfrac52\right)^2 = \dfrac{25}{4}$. Leave it as a fraction.

$$\begin{aligned}
x^2 - 5x + 3 &= 0 &&\text{subtract 3 from both sides} \\
x^2 - 5x &= -3 &&\text{add } \tfrac{25}{4} \text{ to both sides} \\
x^2 - 5x + \frac{25}{4} &= \frac{25}{4} - 3 &&\text{write 3 as } \tfrac{12}{4} \\
x^2 - 5x + \frac{25}{4} &= \frac{25}{4} - \frac{12}{4} &&\text{subtract} \\
x^2 - 5x + \frac{25}{4} &= \frac{13}{4} &&\text{write the left side as a square} \\
\left(x - \frac52\right)^2 &= \frac{13}{4} &&\text{take the square root of both sides} \\
x - \frac52 &= \pm\frac{\sqrt{13}}{2} &&\text{add } \tfrac52 \text{ to both sides} \\
x &= \mathbf{\frac52 \pm \frac{\sqrt{13}}{2}}
\end{aligned}$$

As decimals: $x = 4.30$ or $x = 0.70$.

![The curve y = x² − 5x + 3 crosses the x-axis at 0.70 and 4.30. Its lowest point is at x = 2.5.](../../../images/quad-ex5.svg)

## Worked example 6: a number in front of x²
<!-- bite: 2e401d76-37bc-4d50-9ba7-1188326d221e -->

**Solve $2x^2 - 8x + 5 = 0$ by completing the square.**

The picture of the square needs $x^2$ alone, so divide by 2 before anything else.

$$\begin{aligned}
2x^2 - 8x + 5 &= 0 &&\text{divide both sides by 2} \\
x^2 - 4x + \frac52 &= 0 &&\text{subtract } \tfrac52 \text{ from both sides} \\
x^2 - 4x &= -\frac52 &&\text{half of } {-4} \text{ is } {-2} \text{, so add 4 to both sides} \\
x^2 - 4x + 4 &= 4 - \frac52 &&\text{subtract} \\
x^2 - 4x + 4 &= \frac32 &&\text{write the left side as a square} \\
(x - 2)^2 &= \frac32 &&\text{take the square root of both sides} \\
x - 2 &= \pm\sqrt{\frac32} &&\text{add 2 to both sides} \\
x &= \mathbf{2 \pm \sqrt{\frac32}}
\end{aligned}$$

As decimals: $x = 3.22$ or $x = 0.78$.

![The curve y = 2x² − 8x + 5 crosses the x-axis at 0.78 and 3.22. Its lowest point is at x = 2.](../../../images/quad-ex6.svg)

## Way 3: the quadratic formula
<!-- bite: f8230cf0-8120-4f0b-8c4a-efe1229fc6b4 -->

The steps in Worked example 6 are always the same, whatever the numbers are. So do them once with letters, and never again.

$$\begin{aligned}
ax^2 + bx + c &= 0 &&\text{divide both sides by } a \\
x^2 + \frac ba x + \frac ca &= 0 &&\text{subtract } \tfrac ca \text{ from both sides} \\
x^2 + \frac ba x &= -\frac ca &&\text{half of } \tfrac ba \text{ is } \tfrac{b}{2a} \text{, so add } \tfrac{b^2}{4a^2} \\
x^2 + \frac ba x + \frac{b^2}{4a^2} &= \frac{b^2}{4a^2} - \frac ca &&\text{write } \tfrac ca \text{ as } \tfrac{4ac}{4a^2} \\
x^2 + \frac ba x + \frac{b^2}{4a^2} &= \frac{b^2}{4a^2} - \frac{4ac}{4a^2} &&\text{subtract} \\
x^2 + \frac ba x + \frac{b^2}{4a^2} &= \frac{b^2 - 4ac}{4a^2} &&\text{write the left side as a square} \\
\left(x + \frac{b}{2a}\right)^2 &= \frac{b^2 - 4ac}{4a^2} &&\text{take the square root of both sides} \\
x + \frac{b}{2a} &= \pm\frac{\sqrt{b^2 - 4ac}}{2a} &&\text{subtract } \tfrac{b}{2a} \text{ from both sides} \\
x &= \mathbf{\frac{-b \pm \sqrt{b^2 - 4ac}}{2a}}
\end{aligned}$$

## What the formula says
<!-- bite: 18a50c41-98f2-4d01-b357-8e8acea6a3a6 -->

The last line of that working is the **quadratic formula**, $x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}$. It works on every quadratic equation.

![A number line. The middle point is −b/2a. The two roots are the same distance from it on each side, √(b² − 4ac) divided by 2a.](../../../images/quad-formula.svg)

It says: stand at the middle, $-\dfrac{b}{2a}$, then walk the same distance to each side.

## Worked example 7: using the formula
<!-- bite: feebbec0-fe03-4087-b854-65da407ba3f4 -->

**Solve $2x^2 + 5x - 4 = 0$, to 2 decimal places.**

What we know: $a = 2$, $b = 5$, $c = -4$. What we want: $x = \;?$

$$\begin{aligned}
x &= \frac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
&= \frac{-5 \pm \sqrt{5^2 - 4(2)(-4)}}{2(2)} &&\text{square, and multiply} \\
&= \frac{-5 \pm \sqrt{25 + 32}}{4} &&\text{add} \\
&= \frac{-5 \pm \sqrt{57}}{4} &&\sqrt{57} = 7.550 \\
&= \frac{-5 \pm 7.550}{4}
\end{aligned}$$

Now do the two signs separately.

- Plus: $\dfrac{-5 + 7.550}{4} = \dfrac{2.550}{4} = \mathbf{0.64}$.
- Minus: $\dfrac{-5 - 7.550}{4} = \dfrac{-12.550}{4} = \mathbf{-3.14}$.

![The curve y = 2x² + 5x − 4 crosses the x-axis at −3.14 and 0.64.](../../../images/quad-ex7.svg)

**Watch the minus:** $-4(2)(-4)$ is $+32$, because minus times minus is plus.

## Worked example 8: a quadratic in disguise
<!-- bite: ff6fe44b-de7b-4c47-ba2b-fc1bfbb631e5 -->

**Solve $\dfrac3x = x - 4$.**

There is no $x^2$ to be seen. But $x$ is at the bottom of a fraction, so multiply it away. ($x$ can't be 0 here, because you can't divide by 0.)

$$\begin{aligned}
\frac3x &= x - 4 &&\text{multiply both sides by } x \\
3 &= x(x - 4) &&\text{open the bracket} \\
3 &= x^2 - 4x &&\text{subtract 3 from both sides} \\
0 &= x^2 - 4x - 3
\end{aligned}$$

What we know: $a = 1$, $b = -4$, $c = -3$. What we want: $x = \;?$

$$\begin{aligned}
x &= \frac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
&= \frac{4 \pm \sqrt{(-4)^2 - 4(1)(-3)}}{2(1)} &&\text{square, and multiply} \\
&= \frac{4 \pm \sqrt{16 + 12}}{2} &&\text{add} \\
&= \frac{4 \pm \sqrt{28}}{2} &&\sqrt{28} = \sqrt{4 \times 7} = 2\sqrt7 \\
&= \frac{4 \pm 2\sqrt7}{2} &&\text{divide both parts by 2} \\
&= \mathbf{2 \pm \sqrt7}
\end{aligned}$$

As decimals: $x = 4.65$ or $x = -0.65$.

![The curve y = 3/x and the line y = x − 4 meet at two points, x = −0.65 and x = 4.65.](../../../images/quad-ex8.svg)

## Worked example 9: the yard
<!-- bite: ecde2313-2539-43ea-b3db-372f634d46e6 -->

**A yard has an area of 40 m² and is 3 m longer than it is wide. How wide is it?**

Let the width be $x$ metres, so the length is $x + 3$.

$$\begin{aligned}
\text{width} \times \text{length} &= \text{area} &&\text{put the values in} \\
x(x + 3) &= 40 &&\text{open the bracket} \\
x^2 + 3x &= 40 &&\text{subtract 40 from both sides} \\
x^2 + 3x - 40 &= 0 &&\text{two numbers that multiply to } {-40} \text{ and add to 3: 8 and } {-5} \\
(x + 8)(x - 5) &= 0
\end{aligned}$$

So $x = -8$ or $x = 5$. A width can't be negative, so the yard is $\mathbf{5 \text{ m}}$ wide (and 8 m long).

**Check.** $5 \times 8 = 40$ ✓.

![A rectangle with width x and length x + 3, and an area of 40 square metres.](../../../images/quad-yard.svg)

In a word problem, always go back to the story at the end, and throw away the root that makes no sense.

## Solving quadratics on one page
<!-- bite: 7e4df4f3-80c2-4d4e-902c-4756f6f315c1 -->

1. **Make one side 0**, and write down $a$, $b$ and $c$ with their signs.
2. **Try to factorise.** Find two numbers that multiply to $ac$ and add to $b$. Give it about a minute.
3. **If that fails, use the formula:** $x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}$.
4. **Complete the square** when the question asks for it, or when it asks for the lowest point: divide by $a$, move $c$ across, add $\left(\frac b2\right)^2$ to both sides.
5. **Check** by putting each root back into the equation.

**Shortcuts and traps:**

- If $c = 0$, take out $x$: $x^2 - 6x = x(x - 6)$, so $x = 0$ or $x = 6$.
- If $b = 0$, take the square root: $x^2 = 49$ gives $x = \pm7$.
- "To 2 decimal places" is a hint to use the formula. "Leave your answer in surd form" means keep the $\sqrt{\phantom{5}}$ sign.

## Common pitfalls and traps
<!-- bite: b68d1acf-6115-49ab-a50d-bcd4a3b920f7 -->

1. **Dividing both sides by $x$.** From $x^2 = 6x$ you get $x = 6$, and the root $x = 0$ is lost. Bring everything to one side and factorise.
2. **Forgetting $\pm$.** $x^2 = 25$ has two answers, 5 and $-5$.
3. **Splitting when the other side isn't 0.** $(x + 2)(x + 5) = 4$ does not mean that $x + 2 = 4$ or $x + 5 = 4$. Only 0 works like that.
4. **Dividing only the root by $2a$.** The whole top, $-b$ included, is over $2a$.
5. **Losing the sign of $b$.** If $b = -4$, then $-b = +4$, and $b^2 = +16$.

## Check your understanding
<!-- bite: 0a1cb5fe-c233-44c3-a170-38235ecd29b8 -->

1. <!-- q: gap id="d1835868" answers="multiply;add" -->
   To factorise $x^2 + bx + c$, find two numbers that ___ to $c$ and ___ to $b$.

   <details><summary>Answer</summary>

   Multiply to $c$, add to $b$. For $x^2 + 7x + 12$ they are 3 and 4.

   </details>

2. <!-- q: mcq id="9f8f094e" -->
   A student solves $x^2 = 9x$ by dividing both sides by $x$, and gets $x = 9$. What went wrong?

   - [ ] Nothing, 9 is the only root
   - [x] The root $x = 0$ was lost
   - [ ] The answer should be $x = 3$
   - [ ] The answer should be $x = -9$

   <details><summary>Answer</summary>

   You can't divide by $x$ if $x$ may be 0. Do this instead: $x^2 - 9x = 0$, so $x(x - 9) = 0$, and $x = 0$ or $x = 9$.

   </details>

3. <!-- q: exact id="ab426646" answer="25" -->
   What number must you add to $x^2 + 10x$ to make it a perfect square?

   <details><summary>Answer</summary>

   Half of 10 is 5, and $5^2 = \mathbf{25}$. Then $x^2 + 10x + 25 = (x + 5)^2$.

   </details>

4. <!-- q: open id="0fe83266" -->
   Why does $(x - 2)(x - 7) = 0$ tell you the roots at once, while $(x - 2)(x - 7) = 6$ does not?

   <details><summary>Answer</summary>

   If two numbers multiply to 0, one of them must be 0. But many pairs multiply to 6: $1 \times 6$, $2 \times 3$, $-1 \times -6$ and more. So you can't say what each bracket is.

   </details>

## Check your understanding: worked problems
<!-- bite: f0e00fe8-fe04-426a-aa32-706a0b6a8765 -->

1. <!-- q: mcq id="f64f1ef6" -->
   Solve $x^2 - 9x + 20 = 0$.

   - [ ] $x = -4$ or $x = -5$
   - [x] $x = 4$ or $x = 5$
   - [ ] $x = 2$ or $x = 10$
   - [ ] $x = -4$ or $x = 5$

   <details><summary>Answer</summary>

   Two numbers that multiply to 20 and add to $-9$: $-4$ and $-5$.

   $$\begin{aligned}
   x^2 - 9x + 20 &= 0 &&\text{write it as two brackets} \\
   (x - 4)(x - 5) &= 0
   \end{aligned}$$

   So $\mathbf{x = 4}$ or $\mathbf{x = 5}$.

   </details>

2. <!-- q: open id="ac64352c" -->
   Solve $3x^2 - 10x - 8 = 0$ by factorising.

   <details><summary>Answer</summary>

   $a \times c = 3 \times (-8) = -24$. Two numbers that multiply to $-24$ and add to $-10$: $-12$ and 2.

   $$\begin{aligned}
   3x^2 - 10x - 8 &= 0 &&\text{split } {-10x} \text{ into } {-12x} + 2x \\
   3x^2 - 12x + 2x - 8 &= 0 &&\text{take } 3x \text{ out of the first two terms} \\
   3x(x - 4) + 2x - 8 &= 0 &&\text{take 2 out of the last two} \\
   3x(x - 4) + 2(x - 4) &= 0 &&\text{take out the bracket } (x - 4) \\
   (x - 4)(3x + 2) &= 0
   \end{aligned}$$

   So $\mathbf{x = 4}$ or $\mathbf{x = -\dfrac23}$.

   </details>

3. <!-- q: open id="d2721c7f" -->
   Solve $x^2 + 8x + 3 = 0$ by completing the square. Leave your answer in surd form.

   <details><summary>Answer</summary>

   Half of 8 is 4, and $4^2 = 16$.

   $$\begin{aligned}
   x^2 + 8x + 3 &= 0 &&\text{subtract 3 from both sides} \\
   x^2 + 8x &= -3 &&\text{add 16 to both sides} \\
   x^2 + 8x + 16 &= 13 &&\text{write the left side as a square} \\
   (x + 4)^2 &= 13 &&\text{take the square root of both sides} \\
   x + 4 &= \pm\sqrt{13} &&\text{subtract 4 from both sides} \\
   x &= \mathbf{-4 \pm \sqrt{13}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="23926332" answer="0.387426" sigfigs="2" -->
   Use the formula on $3x^2 + 4x - 2 = 0$. What is the **positive** root?

   <details><summary>Answer</summary>

   $a = 3$, $b = 4$, $c = -2$.

   $$\begin{aligned}
   x &= \frac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
   &= \frac{-4 \pm \sqrt{4^2 - 4(3)(-2)}}{2(3)} &&\text{square, and multiply} \\
   &= \frac{-4 \pm \sqrt{16 + 24}}{6} &&\text{add} \\
   &= \frac{-4 \pm \sqrt{40}}{6} &&\sqrt{40} = 6.325 \\
   &= \frac{-4 \pm 6.325}{6}
   \end{aligned}$$

   With the plus: $\dfrac{2.325}{6} = \mathbf{0.39}$. (The other root is $-1.72$.)

   </details>

5. <!-- q: exact id="fccdfeaf" answer="5" -->
   A ladder 13 m long leans on a wall. Its top is 7 m higher up the wall than its foot is away from the wall. How many metres is the foot from the wall?

   ![A 13 metre ladder against a wall. Its foot is x from the wall and its top is x + 7 up the wall.](../../../images/quad-ladder.svg)

   <details><summary>Answer</summary>

   Let the foot be $x$ metres from the wall. The wall, the ground and the ladder make a right-angled triangle, so use Pythagoras.

   $$\begin{aligned}
   x^2 + (x + 7)^2 &= 13^2 &&\text{open the bracket, and square 13} \\
   x^2 + x^2 + 14x + 49 &= 169 &&\text{collect like terms} \\
   2x^2 + 14x + 49 &= 169 &&\text{subtract 169 from both sides} \\
   2x^2 + 14x - 120 &= 0 &&\text{divide both sides by 2} \\
   x^2 + 7x - 60 &= 0 &&\text{write it as two brackets} \\
   (x + 12)(x - 5) &= 0
   \end{aligned}$$

   $x = -12$ makes no sense here, so the foot is $\mathbf{5 \text{ m}}$ from the wall.

   </details>

## Flashcards
<!-- bite: 0b3a4ca3-a012-45cb-a4e7-fdcaf40d5741 -->

1. <!-- card: id="310813df" --> What is a quadratic equation?

   <details><summary>Answer</summary>

   One that can be written as $ax^2 + bx + c = 0$, where $a \ne 0$.

   </details>

2. <!-- card: id="e1345072" --> State the quadratic formula.

   <details><summary>Answer</summary>

   $x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}$

   </details>

3. <!-- card: id="c403133c" --> What do you add to $x^2 + bx$ to complete the square?

   <details><summary>Answer</summary>

   $\left(\dfrac b2\right)^2$: half of $b$, squared.

   </details>

4. <!-- card: id="c2378598" --> What does a root look like on the graph?

   <details><summary>Answer</summary>

   A place where the curve crosses or touches the $x$-axis.

   </details>

5. <!-- card: id="426d238f" --> Where is the lowest point of $y = ax^2 + bx + c$ when $a$ is positive?

   <details><summary>Answer</summary>

   At $x = -\dfrac{b}{2a}$, halfway between the two roots.

   </details>

## Before moving on
<!-- bite: c2d36901-0fd0-417a-98d0-b768fd74bf16 -->

You are done when you can, with the lesson closed:

- [ ] Solve $2x^2 + 7x + 3 = 0$ by factorising.
- [ ] Solve $x^2 + 6x + 4 = 0$ by completing the square.
- [ ] Write the quadratic formula from memory and use it on $2x^2 + 5x - 4 = 0$.
- [ ] Say why $x^2 = 6x$ has two roots.

Look at the formula once more. The part under the square root, $b^2 - 4ac$, came out as 57, then as 28. What if it comes out negative? You can't take the square root of a negative number and get an ordinary number. So that one small piece knows what kind of roots you will get, before you solve anything. **Next:** [[mathematics/01-core/02-algebra/04-quadratic-equations/02-the-theory-of-quadratic-equations-2|The Theory of Quadratic Equations 2: Roots Without Solving]].

## Related
<!-- bite: b27471fc-f0e1-42c2-896e-3e5a8dea148d -->

- [[mathematics/01-core/00-foundations/03-algebraic-manipulation|Algebraic Manipulation]]: opening brackets and factorising
- [[mathematics/01-core/02-algebra/06-inequalities/01-inequalities-in-one-unknown|Inequalities 1: One Unknown]]: what to do when the $=$ becomes $<$

## About this lesson
<!-- bite: 9a8f6a60-20dc-4fa4-8c33-8b524277ec73 -->

**Level:** Foundation. Part 1 of 2 on quadratic equations. **Covers:** solving by factorising, by completing the square and by the formula, where the formula comes from, and word problems. Every answer is checked, and every picture drawn, by `scripts/diagrams/algebra_100.py`.
