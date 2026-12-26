---
id: df077253-59fe-4f7c-8ad1-a3fdc07ee62b
---

# First-Order ODEs 2: Linear and Exact Equations

**One clever multiplication turns every linear first-order equation into something you can integrate.**

## Before you start
<!-- bite: b36cd442-e071-44b5-9aea-6ca666022b1b -->

- You can separate variables, and you put $C$ in at the right moment: [[mathematics/06-calculus/05-ode/02-first-order-odes-1|First-Order ODEs 1]].
- You know the product rule: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- For the second half, you know what $\dfrac{\partial F}{\partial x}$ means: [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]].

**After this lesson you will be able to:**

1. Put a linear equation in standard form.
2. Find its integrating factor and solve it.
3. Test whether an equation is exact, and solve it if it is.
4. Choose the right method for a first-order equation.

## What a linear first-order equation is
<!-- bite: 72d3b7c7-c6c9-49f6-9fef-f23769dd45ca -->

A bucket has a small hole, and a tap runs into it. The tap brings water at its own rate. The hole loses more water when the bucket is fuller. So the change has two parts: one that depends on **how much is there**, and one that comes from **outside**.

$$\dfrac{dy}{dx} + P(x)\,y = Q(x)$$

> **A first-order linear differential equation is one that can be written as $\dfrac{dy}{dx} + P(x)\,y = Q(x)$, where $P$ and $Q$ depend on $x$ only.**

Don't run, it is the bucket again:

1. $\dfrac{dy}{dx}$ is how fast the water changes.
2. $P(x)\,y$ is the hole. $P$ says how leaky the bucket is.
3. $Q(x)$ is the tap, the push from outside.

This is called the **standard form**. Nothing may stand in front of $\dfrac{dy}{dx}$.

![A bucket with a tap above it marked Q and a hole below it marked P times y. The water inside is marked y.](../../images/ode-bucket.svg)

## Think of it like this
<!-- bite: 59f47991-907b-423b-a2ec-f60319c5d897 -->

You have $\dfrac{x}{2} + \dfrac{x}{3} = 5$. The two halves of the left side don't want to join. Then you multiply everything by 6, and suddenly you have $3x + 2x = 30$. The 6 wasn't part of the question. You brought it because it makes the left side come together.

An **integrating factor** is that 6. We multiply the whole equation by a well-chosen function, and the two terms on the left become **one single derivative**.

Where it stops matching: for fractions you look for a number. Here you look for a function of $x$, and you find it with an integral.

## Why the factor works
<!-- bite: 1071abd2-956b-4d83-b9d8-4e5cc0c93881 -->

Take any function $\mu$ (say "mew", like a cat) and multiply the equation by it:

$$\mu\,\dfrac{dy}{dx} + \mu P\,y = \mu Q$$

Now remember the product rule for $\mu y$:

$$\dfrac{d}{dx}(\mu y) = \mu\,\dfrac{dy}{dx} + \dfrac{d\mu}{dx}\,y$$

Put the two next to each other. They are the same, if $\dfrac{d\mu}{dx} = \mu P$. And that one separates:

$$\begin{aligned}
\dfrac{d\mu}{dx} &= \mu P &&\text{divide both sides by } \mu \\
\dfrac{1}{\mu}\,\dfrac{d\mu}{dx} &= P &&\text{integrate both sides} \\
\ln \mu &= \int P\,dx &&\text{raise } e \text{ to both sides} \\
\mu &= \mathbf{e^{\int P\,dx}}
\end{aligned}$$

We only need one factor that works, so we leave out $C$ here.

![The equation times mu above the product rule for mu times y. The first terms match, and the second terms match if the slope of mu is mu times P.](../../images/ode-factor.svg)

## Linear equations on one page
<!-- bite: 52e4da5c-bff0-44d4-acbc-83ccff1d8b86 -->

1. **Standard form.** Divide so that $\dfrac{dy}{dx}$ stands alone. Read off $P$, **with its sign**.
2. **Factor:** $\mu = e^{\int P\,dx}$.
3. **Multiply everything** by $\mu$, the right side too.
4. **The left side is now** $\dfrac{d}{dx}(\mu y)$. Always. Don't prove it again.
5. **Integrate both sides**, with $+\,C$ on the right.
6. **Divide by $\mu$**, and find $C$.

**Shortcuts for step 2:**

| $P$ | $\mu$ |
| :---: | :---: |
| a number $a$ | $e^{ax}$ |
| $\dfrac{1}{x}$ | $x$ |
| $\dfrac{n}{x}$ | $x^n$ |

The last two come from $e^{\ln x} = x$.

![Six boxes in a row: standard form, factor, multiply, one derivative, integrate, divide.](../../images/ode-linlist.svg)

## Worked example 1: a bucket that levels off
<!-- bite: ad2c870a-a028-4b69-a2c2-917efad48003 -->

Solve $\dfrac{dy}{dx} + 2y = 6$, with $y = 0$ at $x = 0$.

**What we know:** $P = 2$, $Q = 6$, $y(0) = 0$. **What we want:** $\mu = ?$, $C = ?$, and $y = ?$

$P$ is the number 2, so $\mu = e^{2x}$.

$$\begin{aligned}
\dfrac{dy}{dx} + 2y &= 6 &&\text{multiply everything by } e^{2x} \\
e^{2x}\,\dfrac{dy}{dx} + 2e^{2x}y &= 6e^{2x} &&\text{write the left side as one derivative} \\
\dfrac{d}{dx}\left(e^{2x}y\right) &= 6e^{2x} &&\text{integrate both sides} \\
e^{2x}y &= \dfrac{6e^{2x}}{2} + C &&\text{divide 6 by 2} \\
e^{2x}y &= 3e^{2x} + C &&\text{divide both sides by } e^{2x} \\
y &= 3 + Ce^{-2x}
\end{aligned}$$

$$\begin{aligned}
y &= 3 + Ce^{-2x} &&\text{put } x = 0 \text{ and } y = 0 \text{ in} \\
0 &= 3 + C &&\text{take 3 from both sides} \\
\mathbf{-3} &= C
\end{aligned}$$

So $\mathbf{y = 3 - 3e^{-2x}}$. The second part dies away, and $y$ settles at 3. There the hole loses exactly what the tap brings: $2 \times 3 = 6$.

![The curve 3 minus 3 e to the minus 2x rises from 0 through 2.594 at 1 and levels off at the dashed line 3.](../../images/ode-ex31.svg)

## Worked example 2: a factor of x
<!-- bite: 7896a282-500c-414c-aef0-dffea01becfb -->

Solve $\dfrac{dy}{dx} + \dfrac{y}{x} = 3x$, with $y = 4$ at $x = 1$.

**What we know:** $P = \dfrac1x$, $Q = 3x$, $y(1) = 4$. **What we want:** $\mu = ?$, $C = ?$, and $y = ?$

By the shortcut, $\mu = x$.

$$\begin{aligned}
\dfrac{dy}{dx} + \dfrac{y}{x} &= 3x &&\text{multiply everything by } x \\
x\,\dfrac{dy}{dx} + y &= 3x^2 &&\text{write the left side as one derivative} \\
\dfrac{d}{dx}(xy) &= 3x^2 &&\text{integrate both sides} \\
xy &= x^3 + C &&\text{put } x = 1 \text{ and } y = 4 \text{ in} \\
4 &= 1 + C &&\text{take 1 from both sides} \\
\mathbf{3} &= C
\end{aligned}$$

$$\begin{aligned}
xy &= x^3 + 3 &&\text{divide both sides by } x \\
y &= \mathbf{x^2 + \dfrac{3}{x}}
\end{aligned}$$

At $x = 2$ that is $4 + 1.5 = 5.5$. Did you see that $C$ was also divided by $x$? Everything on the right is divided, $C$ included.

![The curve x squared plus 3 over x. It starts at 1, 4, dips a little, and passes through 2, 5.5.](../../images/ode-ex32.svg)

## Worked example 3: not yet in standard form
<!-- bite: 4087d514-a6b4-47ed-8b7f-8e14836b7fe6 -->

Solve $x\dfrac{dy}{dx} - 2y = x^3$, with $y = 3$ at $x = 1$.

There is an $x$ in front of $\dfrac{dy}{dx}$, so divide first. And look at the minus.

$$\begin{aligned}
x\,\dfrac{dy}{dx} - 2y &= x^3 &&\text{divide everything by } x \\
\dfrac{dy}{dx} - \dfrac{2}{x}\,y &= x^2
\end{aligned}$$

**What we know:** $P = -\dfrac2x$, $Q = x^2$, $y(1) = 3$. **What we want:** $\mu = ?$, $C = ?$, and $y = ?$

By the shortcut with $n = -2$, $\mu = x^{-2} = \dfrac{1}{x^2}$.

$$\begin{aligned}
\dfrac{dy}{dx} - \dfrac{2}{x}\,y &= x^2 &&\text{multiply everything by } \dfrac{1}{x^2} \\
\dfrac{1}{x^2}\,\dfrac{dy}{dx} - \dfrac{2}{x^3}\,y &= 1 &&\text{write the left side as one derivative} \\
\dfrac{d}{dx}\left(\dfrac{y}{x^2}\right) &= 1 &&\text{integrate both sides} \\
\dfrac{y}{x^2} &= x + C &&\text{put } x = 1 \text{ and } y = 3 \text{ in} \\
3 &= 1 + C &&\text{take 1 from both sides} \\
\mathbf{2} &= C
\end{aligned}$$

$$\begin{aligned}
\dfrac{y}{x^2} &= x + 2 &&\text{multiply both sides by } x^2 \\
y &= x^2(x + 2) &&\text{open the bracket} \\
y &= \mathbf{x^3 + 2x^2}
\end{aligned}$$

At $x = 2$ it gives 16.

**Your turn.** What is $\mu$ for $x\dfrac{dy}{dx} + 3y = x$?

<details><summary>Check</summary>

Divide by $x$ first: $\dfrac{dy}{dx} + \dfrac3x y = 1$. So $P = \dfrac3x$, and $\mu = \mathbf{x^3}$. If you said $e^{3x}$, you forgot to divide.

</details>

![The curve x cubed plus 2 x squared from 1, 3 to 2, 16.](../../images/ode-ex33.svg)

## Worked example 4: a push that grows
<!-- bite: 76f2e06d-2cf3-465a-ae2c-86d73b3f3674 -->

Solve $\dfrac{dy}{dx} + y = e^x$, with $y = 1$ at $x = 0$.

**What we know:** $P = 1$, $Q = e^x$, $y(0) = 1$. **What we want:** $\mu = ?$, $C = ?$, and $y = ?$

$P$ is the number 1, so $\mu = e^x$.

$$\begin{aligned}
\dfrac{dy}{dx} + y &= e^x &&\text{multiply everything by } e^x \\
e^x\,\dfrac{dy}{dx} + e^xy &= e^{2x} &&\text{write the left side as one derivative} \\
\dfrac{d}{dx}(e^xy) &= e^{2x} &&\text{integrate both sides} \\
e^xy &= \dfrac{e^{2x}}{2} + C &&\text{put } x = 0 \text{ and } y = 1 \text{ in} \\
1 &= 0.5 + C &&\text{take 0.5 from both sides} \\
\mathbf{0.5} &= C
\end{aligned}$$

$$\begin{aligned}
e^xy &= 0.5e^{2x} + 0.5 &&\text{divide both sides by } e^x \\
y &= \mathbf{0.5e^x + 0.5e^{-x}}
\end{aligned}$$

At $x = 1$ this is $1.359 + 0.184 = 1.543$. The first half follows the push. The second half is what is left of the start, and it fades.

![The answer is drawn as the sum of a growing curve and a fading one. At x = 1 it is 1.543.](../../images/ode-ex34.svg)

## What an exact equation is
<!-- bite: f6675be1-7f94-4e5a-b151-6920738afc9f -->

You are walking round a hill, and you decide never to go up or down. Your path is a line of equal height. Let $F(x, y)$ be the height at each place. On your path $F = C$.

A small step $dx$ changes the height by $\dfrac{\partial F}{\partial x}\,dx$, and a small step $dy$ by $\dfrac{\partial F}{\partial y}\,dy$. Together they must give nothing:

$$\dfrac{\partial F}{\partial x}\,dx + \dfrac{\partial F}{\partial y}\,dy = 0$$

Now imagine that somebody gives you such an equation, written as $M\,dx + N\,dy = 0$, and says nothing about the hill.

> **The equation $M(x, y)\,dx + N(x, y)\,dy = 0$ is exact if there is a function $F(x, y)$ with $\dfrac{\partial F}{\partial x} = M$ and $\dfrac{\partial F}{\partial y} = N$. Its solution is $F(x, y) = C$.**

So solving it means finding the hidden hill. After that there is nothing left to do.

![Rings of equal height round a hill. A walker stays on one of them, and a small step dx is balanced by a small step dy.](../../images/ode-hill.svg)

## Is there a hill at all?
<!-- bite: 49c0f487-b2b5-4175-886f-9c2e60454550 -->

Not every $M$ and $N$ come from a hill, so test first:

$$\dfrac{\partial M}{\partial y} = \dfrac{\partial N}{\partial x}$$

**Why?** If there is a hill, $M$ is $F$ differentiated along $x$, and $N$ is $F$ differentiated along $y$. Differentiate each one the other way, and both have been done once along $x$ and once along $y$. The order doesn't matter, so the two are equal.

Mind the crossing: $M$ stands with $dx$, but you differentiate it by $y$.

**Exact equations on one page:**

1. Write $M\,dx + N\,dy = 0$ and do the test.
2. **Integrate $M$ along $x$**, and treat $y$ as a number. The "constant" may hide some $y$, so call it $g(y)$.
3. **Differentiate that by $y$**, and make it equal to $N$. This gives $g'(y)$.
4. **Integrate $g'(y)$** to get $g$.
5. Write $F = C$, and find $C$ from the starting point.

![F at the top. Going down on the left by x gives M, on the right by y gives N. Crossing over, both reach the same mixed derivative.](../../images/ode-exacttest.svg)

## Worked example 5: a ring round the hill
<!-- bite: abbf59ca-ac0d-47bc-9277-df98ba767a70 -->

Solve $(2x + y)\,dx + (x + 2y)\,dy = 0$, through the point $(1, 1)$.

**What we know:** $M = 2x + y$, $N = x + 2y$. **What we want:** $g(y) = ?$, $F = ?$, and $C = ?$

**Test:** $\dfrac{\partial M}{\partial y} = 1$ and $\dfrac{\partial N}{\partial x} = 1$. They are equal, so it is exact.

$$\begin{aligned}
\dfrac{\partial F}{\partial x} &= 2x + y &&\text{integrate along } x \\
F &= x^2 + xy + g(y) &&\text{differentiate by } y \\
\dfrac{\partial F}{\partial y} &= x + g'(y) &&\text{make it equal to } N \\
x + 2y &= x + g'(y) &&\text{take } x \text{ from both sides} \\
2y &= g'(y) &&\text{integrate} \\
\mathbf{y^2} &= g(y)
\end{aligned}$$

$$\begin{aligned}
F &= x^2 + xy + y^2 &&\text{put } x = 1 \text{ and } y = 1 \text{ in} \\
F &= 1 + 1 + 1 &&\text{add} \\
F &= \mathbf{3}
\end{aligned}$$

The solution is $\mathbf{x^2 + xy + y^2 = 3}$. We leave it implicit, and nobody will complain.

![A tilted ellipse through 1, 1, with other rings of the same hill drawn thin.](../../images/ode-ex35.svg)

## Worked example 6: when the leftover matters
<!-- bite: affbbdcb-9121-42b8-a0c7-25069de032c8 -->

Solve $(2xy + 3)\,dx + (x^2 + 4y)\,dy = 0$, through the point $(1, 1)$.

**What we know:** $M = 2xy + 3$, $N = x^2 + 4y$. **What we want:** $g(y) = ?$, $F = ?$, and $C = ?$

**Test:** $\dfrac{\partial M}{\partial y} = 2x$ and $\dfrac{\partial N}{\partial x} = 2x$. Exact.

$$\begin{aligned}
\dfrac{\partial F}{\partial x} &= 2xy + 3 &&\text{integrate along } x \\
F &= x^2y + 3x + g(y) &&\text{differentiate by } y \\
\dfrac{\partial F}{\partial y} &= x^2 + g'(y) &&\text{make it equal to } N \\
x^2 + 4y &= x^2 + g'(y) &&\text{take } x^2 \text{ from both sides} \\
4y &= g'(y) &&\text{integrate} \\
\mathbf{2y^2} &= g(y)
\end{aligned}$$

$$\begin{aligned}
F &= x^2y + 3x + 2y^2 &&\text{put } x = 1 \text{ and } y = 1 \text{ in} \\
F &= 1 + 3 + 2 &&\text{add} \\
F &= \mathbf{6}
\end{aligned}$$

The solution is $\mathbf{x^2y + 3x + 2y^2 = 6}$. In step 3 the $x$ must disappear, as $x^2$ did here. If an $x$ stays in $g'(y)$, something went wrong before.

![The curve x squared y plus 3x plus 2 y squared = 6 through 1, 1. It crosses the y axis at 1.732.](../../images/ode-ex36.svg)

## Worked example 7: nearly exact
<!-- bite: a6e57fc4-3177-4671-99ed-cdc469b347b1 -->

Solve $2y\,dx + x\,dy = 0$, with $y = 3$ at $x = 1$.

**What we know:** $M = 2y$, $N = x$. **What we want:** a factor $\mu = ?$, then $C = ?$, and $y = ?$

**Test:** $\dfrac{\partial M}{\partial y} = 2$ and $\dfrac{\partial N}{\partial x} = 1$. Not equal, so it is **not** exact.

But an integrating factor can repair it. Work out this quotient:

$$\begin{aligned}
R &= \dfrac{1}{N}\left(\dfrac{\partial M}{\partial y} - \dfrac{\partial N}{\partial x}\right) &&\text{put the values in} \\
R &= \dfrac{1}{x}(2 - 1) &&\text{subtract in the bracket} \\
R &= \dfrac{1}{x} \times 1 &&\text{multiply} \\
R &= \mathbf{\dfrac{1}{x}}
\end{aligned}$$

If $R$ has only $x$ in it, the factor is $\mu = e^{\int R\,dx}$, as before. Here $\mu = x$. Multiply, and we get $2xy\,dx + x^2\,dy = 0$. The test now gives $2x$ and $2x$. Exact!

$$\begin{aligned}
\dfrac{\partial F}{\partial x} &= 2xy &&\text{integrate along } x \\
F &= x^2y + g(y) &&\text{differentiate by } y \\
\dfrac{\partial F}{\partial y} &= x^2 + g'(y) &&\text{make it equal to the new } N \\
x^2 &= x^2 + g'(y) &&\text{take } x^2 \text{ from both sides} \\
0 &= g'(y)
\end{aligned}$$

So $g$ is only a number, and the solution is $x^2y = C$. At $(1, 3)$, $C = 3$, and $\mathbf{y = \dfrac{3}{x^2}}$.

![The test before and after the factor. Before: 2 and 1. After multiplying by x: 2x and 2x. Beside it the curve 3 over x squared.](../../images/ode-ex37.svg)

## Which method?
<!-- bite: d99ef236-b1dd-453e-b2cc-a8550f3837df -->

Go down the list, and stop at the first yes:

1. **Is it something of $x$ times something of $y$?** Separate.
2. **Can it be written $y' + P(x)y = Q(x)$?** Integrating factor.
3. **Is it homogeneous, the same total power everywhere?** Put $y = vx$.
4. **Write $M\,dx + N\,dy = 0$. Is it exact?** Find $F$.
5. **Not exact, but $R$ has only $x$ in it?** Multiply by $e^{\int R\,dx}$, and go to 4.
6. **Nothing works?** Then we guess and improve, or let a computer do it.

Some equations say yes more than once. Example 7 also separates. Take the easiest way: the marks are the same.

![A path of questions from separable to linear to homogeneous to exact, with the method beside each one.](../../images/ode-which.svg)

## Common pitfalls
<!-- bite: e8686932-4927-4425-a55d-db5bc2e7ab81 -->

1. **Reading $P$ too early.** Divide first, so that $\dfrac{dy}{dx}$ stands alone.
2. **Dropping the sign of $P$.** In $y' - 2y = 1$, $P$ is $-2$.
3. **Forgetting to multiply the right side** by $\mu$.
4. **Forgetting to divide $C$ by $\mu$.** It is $Ce^{-2x}$, not $C$.
5. **Differentiating the wrong way in the test.** $M$ by $y$, $N$ by $x$.
6. **Writing $F$ as the answer.** The answer is an equation: $F = C$.

## Check your understanding
<!-- bite: 5b34f195-9cc9-4972-be88-b5cb7cbde31c -->

1. <!-- q: mcq id="b489f9ad" -->
   What is $P(x)$ in $x^2\dfrac{dy}{dx} - 5xy = 1$?

   - [ ] $-5x$
   - [x] $-\dfrac{5}{x}$
   - [ ] $\dfrac{5}{x}$

   <details><summary>Answer</summary>

   Divide everything by $x^2$ first: $\dfrac{dy}{dx} - \dfrac{5}{x}y = \dfrac{1}{x^2}$. So $P = -\dfrac5x$, with its minus.

   </details>

2. <!-- q: mcq id="1e51a94d" -->
   Which equation is exact?

   - [ ] $y\,dx + 3x\,dy = 0$
   - [x] $(3x^2 + y)\,dx + (x + 1)\,dy = 0$
   - [ ] $xy\,dx + xy\,dy = 0$

   <details><summary>Answer</summary>

   The second: $\dfrac{\partial M}{\partial y} = 1$ and $\dfrac{\partial N}{\partial x} = 1$. The first gives 1 and 3. The third gives $x$ and $y$.

   </details>

3. <!-- q: gap id="19215ca0" answers="integrating;derivative" -->
   Multiplying a linear equation by its ___ factor turns the left side into one single ___.

   <details><summary>Answer</summary>

   Integrating, derivative.

   </details>

4. <!-- q: open id="72567122" -->
   Why is the "constant" in step 2 of the exact method written $g(y)$, and not $C$?

   <details><summary>Answer</summary>

   We integrated along $x$ only, and treated $y$ as a fixed number. Anything made only of $y$ disappears when we differentiate by $x$. So a whole function of $y$ may be missing, not just a number.

   </details>

## Check your understanding: worked problems
<!-- bite: 9b2085a0-71f4-4773-87ff-fecb495dff58 -->

1. <!-- q: exact id="e0b5d4ea" answer="4.323324" sigfigs="3" -->
   Solve $\dfrac{dy}{dx} + 2y = 10$ with $y = 0$ at $x = 0$. What is $y$ at $x = 1$? Use $e^{-2} = 0.1353$, and give 3 significant figures or more.

   <details><summary>Answer</summary>

   **What we know:** $P = 2$, $Q = 10$, so $\mu = e^{2x}$; $y(0) = 0$. **What we want:** $C = ?$, and $y = ?$ at $x = 1$

   $$\begin{aligned}
   \dfrac{d}{dx}\left(e^{2x}y\right) &= 10e^{2x} &&\text{integrate both sides} \\
   e^{2x}y &= 5e^{2x} + C &&\text{divide both sides by } e^{2x} \\
   y &= 5 + Ce^{-2x} &&\text{put } x = 0 \text{ and } y = 0 \text{ in} \\
   0 &= 5 + C &&\text{take 5 from both sides} \\
   -5 &= C
   \end{aligned}$$

   $$\begin{aligned}
   y &= 5 - 5e^{-2x} &&\text{put } x = 1 \text{ in} \\
   y &= 5 - 5 \times 0.1353 &&\text{multiply} \\
   y &= 5 - 0.677 &&\text{subtract} \\
   y &= \mathbf{4.32}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="baade56c" answer="11" -->
   Solve $\dfrac{dy}{dx} + \dfrac{y}{x} = 6x$ with $y = 8$ at $x = 1$. What is $y$ at $x = 2$?

   <details><summary>Answer</summary>

   **What we know:** $P = \dfrac1x$, so $\mu = x$; $y(1) = 8$. **What we want:** $C = ?$, and $y = ?$ at $x = 2$

   $$\begin{aligned}
   \dfrac{d}{dx}(xy) &= 6x^2 &&\text{integrate both sides} \\
   xy &= 2x^3 + C &&\text{put } x = 1 \text{ and } y = 8 \text{ in} \\
   8 &= 2 + C &&\text{take 2 from both sides} \\
   6 &= C
   \end{aligned}$$

   $$\begin{aligned}
   xy &= 2x^3 + 6 &&\text{put } x = 2 \text{ in} \\
   2y &= 2 \times 2^3 + 6 &&\text{work out the power} \\
   2y &= 2 \times 8 + 6 &&\text{multiply} \\
   2y &= 16 + 6 &&\text{add} \\
   2y &= 22 &&\text{divide both sides by 2} \\
   y &= \mathbf{11}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="7f260f25" -->
   What is the integrating factor of $x\dfrac{dy}{dx} + 4y = x^2$?

   - [ ] $e^{4x}$
   - [x] $x^4$
   - [ ] $4x$

   <details><summary>Answer</summary>

   Divide by $x$ first, and $P = \dfrac4x$. Then $\mu = e^{4\ln x} = x^4$.

   </details>

4. <!-- q: exact id="c8e9b58a" answer="5" -->
   $(2x + 3y)\,dx + (3x + 2y)\,dy = 0$ is exact. Its solution is $F(x, y) = C$. Take the $F$ that has no loose number in it. What is $C$ for the solution through the point $(1, 1)$?

   <details><summary>Answer</summary>

   **What we know:** $M = 2x + 3y$, $N = 3x + 2y$. **What we want:** $g(y) = ?$, and $C = F(1, 1) = ?$

   $$\begin{aligned}
   \dfrac{\partial F}{\partial x} &= 2x + 3y &&\text{integrate along } x \\
   F &= x^2 + 3xy + g(y) &&\text{differentiate by } y \\
   \dfrac{\partial F}{\partial y} &= 3x + g'(y) &&\text{make it equal to } N \\
   3x + 2y &= 3x + g'(y) &&\text{take } 3x \text{ from both sides} \\
   2y &= g'(y) &&\text{integrate} \\
   y^2 &= g(y)
   \end{aligned}$$

   $$\begin{aligned}
   F &= x^2 + 3xy + y^2 &&\text{put } x = 1 \text{ and } y = 1 \text{ in} \\
   F &= 1 + 3 + 1 &&\text{add} \\
   F &= \mathbf{5}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="d85b40fc" answer="2" -->
   $3y\,dx + x\,dy = 0$ is not exact. The quotient $R = \dfrac{1}{N}\left(\dfrac{\partial M}{\partial y} - \dfrac{\partial N}{\partial x}\right)$ is $\dfrac{n}{x}$, so the factor is $x^n$. What is $n$?

   <details><summary>Answer</summary>

   **What we know:** $M = 3y$, $N = x$, $\dfrac{\partial M}{\partial y} = 3$, $\dfrac{\partial N}{\partial x} = 1$. **What we want:** $R = ?$

   $$\begin{aligned}
   R &= \dfrac{1}{N}\left(\dfrac{\partial M}{\partial y} - \dfrac{\partial N}{\partial x}\right) &&\text{put the values in} \\
   R &= \dfrac{1}{x}(3 - 1) &&\text{subtract in the bracket} \\
   R &= \dfrac{1}{x} \times 2 &&\text{multiply} \\
   R &= \dfrac{2}{x}
   \end{aligned}$$

   So $n = \mathbf{2}$.

   </details>

## Flashcards
<!-- bite: 1989326a-9d9e-473c-ace8-d2f6409ef404 -->

1. <!-- card: id="8702976b" --> What is the standard form of a linear first-order equation?

   <details><summary>Answer</summary>

   $\dfrac{dy}{dx} + P(x)\,y = Q(x)$, with nothing in front of $\dfrac{dy}{dx}$.

   </details>

2. <!-- card: id="49308102" --> What is its integrating factor?

   <details><summary>Answer</summary>

   $\mu = e^{\int P\,dx}$.

   </details>

3. <!-- card: id="f9fd5d83" --> What does the left side become after multiplying by $\mu$?

   <details><summary>Answer</summary>

   $\dfrac{d}{dx}(\mu y)$, because of the product rule.

   </details>

4. <!-- card: id="91b3e937" --> What is the test for an exact equation?

   <details><summary>Answer</summary>

   $\dfrac{\partial M}{\partial y} = \dfrac{\partial N}{\partial x}$ for $M\,dx + N\,dy = 0$.

   </details>

5. <!-- card: id="538eb90d" --> What is the solution of an exact equation?

   <details><summary>Answer</summary>

   $F(x, y) = C$, where $\dfrac{\partial F}{\partial x} = M$ and $\dfrac{\partial F}{\partial y} = N$.

   </details>

## Practice — independent task
<!-- bite: 70a165c9-f7c4-4690-bf6c-865757c02cba -->

1. Write six first-order equations on six pieces of paper. Take two from each lesson and make up two.
2. Mix them, and turn them over one by one.
3. For each one, say the method out loud within ten seconds, before you write anything.
4. Solve two of them, and check each answer by putting it back in.

**Done when:** you named all six correctly, and both checks came out equal on the two sides.

## Before moving on
<!-- bite: ca472615-fa37-492b-a057-f3daf58e9e60 -->

You are done when you can, with the lesson closed:

- [ ] Put a linear equation in standard form, and find $\mu$.
- [ ] Solve it without losing $C$.
- [ ] Test for exactness, and find $F$.
- [ ] Choose a method for a new equation.

Sometimes nothing on the list works. And we have still not used any of this on a real thing, like hot tea. **Next:** [[mathematics/06-calculus/05-ode/04-first-order-odes-3|First-Order ODEs 3]], a way to creep up on a solution, and then the cooling, filling, charging and growing world.

## Related
<!-- bite: bfed291b-efb5-490f-800e-5dcdaf83e821 -->

- [[control-theory/76-optimal-control-7|Optimal Control 7]]: solves an equation like example 4 on the way to the best control
- [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]]: slopes along $x$ and along $y$

## About this lesson
<!-- bite: e0a4ab7d-e97a-4ceb-851b-f446eaf7fc65 -->

**Level:** Beginner in ODEs. **Covers:** linear first-order equations, the integrating factor, exact equations, the exactness test, repairing an equation that isn't exact, and choosing a method. Part 2 of 3 on first-order ODEs, from the GEG 219 (Ordinary Differential Equations) outline. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
