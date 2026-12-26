---
id: c1c39449-f107-44aa-842a-f6a37de1809c
---

# Constant Coefficients 1: Undetermined Coefficients

**Guess $e^{rx}$, and a differential equation turns into a quadratic equation.**

## Before you start
<!-- bite: a04fbd71-8903-4370-8689-e6f2b9eacd46 -->

- You know that $y = y_h + y_p$, and that two different solutions build $y_h$: [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations|Higher-Order Linear Equations]].
- You can solve a quadratic equation: [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]].
- For one part, you know that $i^2 = -1$: [[mathematics/01-core/01-numbers/06-complex-numbers/01-complex-numbers|Complex Numbers]].

**After this lesson you will be able to:**

1. Write the characteristic equation, and read the solution off its roots.
2. Handle two roots, one repeated root, and complex roots.
3. Choose the right guess for $y_p$, and find its numbers.
4. Repair a guess that clashes with $y_h$.

## What constant coefficients are
<!-- bite: b4c97f0b-55e8-46f6-8162-3941e7687188 -->

A door closer has a spring and some oil in it. The spring is as strong on Tuesday as it was on Monday, and the oil is as thick. So the numbers in its equation never change:

$$a\,y'' + b\,y' + c\,y = g(x)$$

> **A linear differential equation has constant coefficients if $a$, $b$ and $c$ are plain numbers, not functions of $x$.**

A **coefficient** is only the number that stands in front. These are the friendliest equations of all, and also the most useful: springs, circuits, buildings and cars all give them. The solution always comes in two jobs:

1. **Job 1:** find $y_h$, with the right side put to 0.
2. **Job 2:** find $y_p$, for the right side you really have.

![A door with a closer. The spring gives c y, the oil gives b y prime, and the weight of the door gives a y double prime.](../../images/ode-door.svg)

## Think of it like this
<!-- bite: 06cf2dfa-bc10-4dc9-8f12-588b224d04e2 -->

A good tailor looks at you once and knows the **shape** of the cloth: a shirt, long sleeves. That part is a guess from experience. Then the tape comes out, and the **numbers** are measured on you.

We do the same, twice. We guess the shape of the solution, put it into the equation, and let the equation tell us the numbers.

Where it stops matching: if the tailor guesses wrong, you get a bad shirt. If we guess wrong, the equation says so at once, because no number fits.

![A shirt drawn as a shape without sizes, then a tape measure, then the shirt with its sizes.](../../images/ode-tailor.svg)

## Why we guess an exponential
<!-- bite: b41bd0c3-af6a-446a-93ae-d1cf10c65be2 -->

In $ay'' + by' + cy = 0$, the function and its slopes must cancel. So they should all be the same kind of thing. Which function stays itself when you differentiate it? $e^{rx}$. Only a number $r$ falls out each time:

$$y = e^{rx} \qquad y' = r\,e^{rx} \qquad y'' = r^2e^{rx}$$

$$\begin{aligned}
ay'' + by' + cy &= 0 &&\text{put } y, y' \text{ and } y'' \text{ in} \\
ar^2e^{rx} + br\,e^{rx} + c\,e^{rx} &= 0 &&\text{take } e^{rx} \text{ out as a factor} \\
(ar^2 + br + c)\,e^{rx} &= 0 &&\text{divide both sides by } e^{rx} \\
ar^2 + br + c &= \mathbf{0}
\end{aligned}$$

We may divide, because $e^{rx}$ is never 0.

> **The characteristic equation of $ay'' + by' + cy = 0$ is $ar^2 + br + c = 0$.**

It is also called the **auxiliary equation**. You can write it down straight from the question: $y''$ becomes $r^2$, $y'$ becomes $r$, and $y$ becomes 1.

![e to the rx goes into the machine, and the same e to the rx comes out, multiplied by a r squared + b r + c.](../../images/ode-char.svg)

## Three kinds of roots, on one page
<!-- bite: e5486e21-724a-4edd-8d56-1470ccb89da9 -->

A quadratic can end in three ways, and so can our equation:

| Roots of $ar^2 + br + c = 0$ | $y_h$ | What it does |
| :--- | :--- | :--- |
| two different real roots $r_1$, $r_2$ | $C_1e^{r_1x} + C_2e^{r_2x}$ | creeps or grows |
| one repeated root $r$ | $(C_1 + C_2x)\,e^{rx}$ | just doesn't swing |
| complex roots $\alpha \pm \beta i$ | $e^{\alpha x}(C_1\cos\beta x + C_2\sin\beta x)$ | swings |

**The steps:** write the characteristic equation, solve it, pick the row, then use the start to find $C_1$ and $C_2$.

**Which row?** Look at $b^2 - 4ac$. Positive: the first row. Zero: the second. Negative: the third.

**Dies away or explodes?** A negative $r$, or a negative $\alpha$, dies away. A positive one grows without end.

![Three curves from the same start: one creeps down, one comes down quickly without swinging, and one swings.](../../images/ode-roots.svg)

## Worked example 1: two different roots
<!-- bite: ab944c18-f037-41af-be28-3b0858d04843 -->

Solve $y'' + 5y' + 6y = 0$ with $y(0) = 3$ and $y'(0) = -7$.

**What we know:** $a = 1$, $b = 5$, $c = 6$. **What we want:** $r = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
r^2 + 5r + 6 &= 0 &&\text{factorise} \\
(r + 2)(r + 3) &= 0
\end{aligned}$$

So $r = \mathbf{-2}$ or $r = \mathbf{-3}$. That is the first row: $y = C_1e^{-2x} + C_2e^{-3x}$, with $y' = -2C_1e^{-2x} - 3C_2e^{-3x}$. At $x = 0$ they give $C_1 + C_2 = 3$ and $-2C_1 - 3C_2 = -7$.

$$\begin{aligned}
C_1 + C_2 &= 3 &&\text{multiply both sides by 2} \\
2C_1 + 2C_2 &= 6 &&\text{add } -2C_1 - 3C_2 = -7 \text{ to it} \\
-C_2 &= -1 &&\text{change both signs} \\
C_2 &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= 3 &&\text{put } C_2 = 1 \text{ in} \\
C_1 + 1 &= 3 &&\text{take 1 from both sides} \\
C_1 &= \mathbf{2}
\end{aligned}$$

So $\mathbf{y = 2e^{-2x} + e^{-3x}}$. Both parts die away.

![The curve 2 e to the minus 2x + e to the minus 3x. It starts at 3 and falls to 0.321 at x = 1.](../../images/ode-ex61.svg)

## Where the extra x comes from
<!-- bite: 5f170a78-89ce-4ff1-8ad4-c2393e91be33 -->

If the root is repeated, we get only one solution, $e^{rx}$. But order 2 needs two! So try the old one with an $x$ in front, $y = xe^{rx}$:

$$y' = e^{rx} + rxe^{rx} \qquad y'' = 2re^{rx} + r^2xe^{rx}$$

Put them into $ay'' + by' + cy$, and collect:

$$\underbrace{(ar^2 + br + c)}_{0}\,xe^{rx} + \underbrace{(2ar + b)}_{0}\,e^{rx}$$

The first bracket is 0, because $r$ is a root. The second is 0 only for a **repeated** root: there $b^2 - 4ac = 0$, so the quadratic formula leaves $r = -\dfrac{b}{2a}$, and that says $2ar + b = 0$.

Both gone! So $xe^{rx}$ is a solution. And we saw in the last lesson that $e^{rx}$ and $xe^{rx}$ are independent.

![The parabola a r squared + b r + c touches the axis at the repeated root, so its height and its slope are both 0 there.](../../images/ode-extrax.svg)

## Worked example 2: one repeated root
<!-- bite: 7363d2fe-2790-4e59-aaee-8338d41b085f -->

Solve $y'' + 4y' + 4y = 0$ with $y(0) = 1$ and $y'(0) = 3$.

**What we know:** $a = 1$, $b = 4$, $c = 4$. **What we want:** $r = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
r^2 + 4r + 4 &= 0 &&\text{factorise} \\
(r + 2)^2 &= 0
\end{aligned}$$

So $r = \mathbf{-2}$, twice. The second row gives $y = (C_1 + C_2x)e^{-2x}$. At $x = 0$ this is $C_1$, so $C_1 = \mathbf{1}$. For the slope, use the product rule:

$$\begin{aligned}
y' &= C_2e^{-2x} - 2(C_1 + C_2x)e^{-2x} &&\text{put } x = 0 \text{ and } y' = 3 \text{ in} \\
3 &= C_2 - 2C_1 &&\text{put } C_1 = 1 \text{ in} \\
3 &= C_2 - 2 &&\text{add 2 to both sides} \\
\mathbf{5} &= C_2
\end{aligned}$$

So $\mathbf{y = (1 + 5x)e^{-2x}}$. It first climbs, because it started with a good speed, and then the $e^{-2x}$ wins.

![The curve (1 + 5x) e to the minus 2x. It starts at 1, climbs to 1.372 at x = 0.3, and dies away.](../../images/ode-ex62.svg)

## Where the cos and sin come from
<!-- bite: 53912439-ea23-4320-b55c-71871e66f4e6 -->

Now a root such as $-1 + 2i$. What on earth is $e^{(-1 + 2i)x}$? Don't close the page. Split the power first:

$$e^{(\alpha + \beta i)x} = e^{\alpha x} \times e^{i\beta x}$$

The first piece is ordinary. For the second there is a famous rule:

> **Euler's formula: $e^{i\theta} = \cos\theta + i\sin\theta$.**

It says that $e^{i\theta}$ walks round a circle of radius 1. Seen from the side, a walk round a circle is a **swing**. That is the $\cos$ and the $\sin$.

The two roots $\alpha + \beta i$ and $\alpha - \beta i$ give two complex solutions. Add them, and the $i$ parts cancel. Subtract them, and the real parts cancel. So we can build two real solutions:

$$y_1 = e^{\alpha x}\cos\beta x \qquad y_2 = e^{\alpha x}\sin\beta x$$

You never write an $i$ in the answer. $\alpha$ tells how fast it dies, and $\beta$ tells how fast it swings.

![A point on a circle at the angle theta. Its shadow on the floor is cos theta and its height is sin theta.](../../images/ode-euler.svg)

## Worked example 3: complex roots
<!-- bite: 1ef0b5b1-1233-4c8c-a0c8-3763d6b8ba7c -->

Solve $y'' + 2y' + 5y = 0$ with $y(0) = 2$ and $y'(0) = 0$.

**What we know:** $a = 1$, $b = 2$, $c = 5$. **What we want:** $r = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
r &= \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
r &= \dfrac{-2 \pm \sqrt{2^2 - 4 \times 1 \times 5}}{2 \times 1} &&\text{square the 2} \\
r &= \dfrac{-2 \pm \sqrt{4 - 4 \times 1 \times 5}}{2 \times 1} &&\text{multiply under the root} \\
r &= \dfrac{-2 \pm \sqrt{4 - 20}}{2 \times 1} &&\text{subtract under the root} \\
r &= \dfrac{-2 \pm \sqrt{-16}}{2 \times 1} &&\text{take the root, with } \sqrt{-1} = i \\
r &= \dfrac{-2 \pm 4i}{2 \times 1} &&\text{divide both terms by 2} \\
r &= \mathbf{-1 \pm 2i}
\end{aligned}$$

So $\alpha = -1$ and $\beta = 2$: $y = e^{-x}(C_1\cos 2x + C_2\sin 2x)$. At $x = 0$ this is $C_1$, so $C_1 = \mathbf{2}$. The slope at $x = 0$ is $-C_1 + 2C_2$:

$$\begin{aligned}
y'(0) &= -C_1 + 2C_2 &&\text{put the values in} \\
0 &= -2 + 2C_2 &&\text{add 2 to both sides} \\
2 &= 2C_2 &&\text{divide both sides by 2} \\
\mathbf{1} &= C_2
\end{aligned}$$

So $\mathbf{y = e^{-x}(2\cos 2x + \sin 2x)}$.

![The curve swings between two dashed envelopes that shrink like e to the minus x. It starts at 2.](../../images/ode-ex63.svg)

## Job 2: the guess table
<!-- bite: 0a096e7a-9fca-407c-bb56-1e65b09a2c9d -->

Now $y_p$. Look at the right side, and guess the same shape with unknown numbers in it. Those numbers are the **undetermined coefficients**.

| $g(x)$ | Guess for $y_p$ |
| :--- | :--- |
| a number | $A$ |
| $4x + 8$, or any straight line | $Ax + B$ |
| a quadratic | $Ax^2 + Bx + C$ |
| $5e^{kx}$ | $Ae^{kx}$ |
| $\sin kx$, or $\cos kx$, or both | $A\cos kx + B\sin kx$ |
| two of these added | add the two guesses |
| two of these multiplied | multiply the two guesses |

![Four right sides on the left, each joined to its guess: a line, an exponential, a sine, and a clash that gets an extra x.](../../images/ode-guess.svg)

For anything outside this table, such as $\tan x$ or $\dfrac1x$, use the next lesson.

## Job 2: the steps
<!-- bite: 3a8fddc2-222a-462c-b56e-70e4e12698eb -->

1. **Find $y_h$ first.** You need it for step 3.
2. **Guess** from the table, all the lower powers too.
3. **Clash?** If a term of your guess is already in $y_h$, multiply the guess by $x$. If it still clashes, by $x$ again.
4. **Put the guess in**, and match the two sides, term by term.
5. **Constants last**, on $y = y_h + y_p$.

**Why does a clash fail?** Everything in $y_h$ is something that the left side turns into 0. So a guess made from $y_h$ gives 0, never $g$. The extra $x$ makes a new function, just as it did for the repeated root.

## Worked example 4: a straight line on the right
<!-- bite: 994b4eb2-cf72-4704-be35-bf9ff2ea7fa5 -->

Find a $y_p$ for $y'' + 3y' + 2y = 4x + 8$.

**What we know:** the characteristic equation $(r + 1)(r + 2) = 0$ gives $y_h = C_1e^{-x} + C_2e^{-2x}$, so nothing clashes. Guess $y_p = Ax + B$, with $y_p' = A$ and $y_p'' = 0$. **What we want:** $A = ?$, $B = ?$

$$\begin{aligned}
y_p'' + 3y_p' + 2y_p &= 4x + 8 &&\text{put the guess in} \\
0 + 3A + 2(Ax + B) &= 4x + 8 &&\text{open the bracket} \\
3A + 2Ax + 2B &= 4x + 8
\end{aligned}$$

The two sides must agree for every $x$. So the $x$ terms match, and the plain numbers match:

$$\begin{aligned}
2A &= 4 &&\text{divide both sides by 2} \\
A &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
3A + 2B &= 8 &&\text{put } A = 2 \text{ in} \\
6 + 2B &= 8 &&\text{take 6 from both sides} \\
2B &= 2 &&\text{divide both sides by 2} \\
B &= \mathbf{1}
\end{aligned}$$

So $\mathbf{y_p = 2x + 1}$, and $y = C_1e^{-x} + C_2e^{-2x} + 2x + 1$. Did you see the 3A? That is why you must also guess a $B$.

![Several solutions with different starts. All of them come down onto the straight line 2x + 1.](../../images/ode-ex64.svg)

## Worked example 5: an exponential, with a start
<!-- bite: 1fb1ae46-14da-45b7-8ea8-a3bc5780e452 -->

Solve $y'' + 3y' + 2y = 12e^x$ with $y(0) = 5$ and $y'(0) = -2$.

**What we know:** $y_h = C_1e^{-x} + C_2e^{-2x}$ as before. Guess $y_p = Ae^x$; its slopes are $Ae^x$ too. **What we want:** $A = ?$, then $C_1 = ?$, $C_2 = ?$

$$\begin{aligned}
y_p'' + 3y_p' + 2y_p &= 12e^x &&\text{put the guess in} \\
Ae^x + 3Ae^x + 2Ae^x &= 12e^x &&\text{collect like terms} \\
6Ae^x &= 12e^x &&\text{divide both sides by } 6e^x \\
A &= \mathbf{2}
\end{aligned}$$

So $y = C_1e^{-x} + C_2e^{-2x} + 2e^x$. At $x = 0$, $C_1 + C_2 + 2 = 5$, which is $C_1 + C_2 = 3$. The slope gives

$$\begin{aligned}
-C_1 - 2C_2 + 2 &= -2 &&\text{take 2 from both sides} \\
-C_1 - 2C_2 &= -4 &&\text{add } C_1 + C_2 = 3 \text{ to it} \\
-C_2 &= -1 &&\text{change both signs} \\
C_2 &= \mathbf{1}
\end{aligned}$$

From $C_1 + C_2 = 3$ we get $C_1 = \mathbf{2}$. So $\mathbf{y = 2e^{-x} + e^{-2x} + 2e^x}$.

![The solution starts at 5, dips, and then climbs onto the curve 2 e to the x.](../../images/ode-ex65.svg)

## Worked example 6: a sine on the right
<!-- bite: a571e1ab-a605-4a32-8572-d4ceb7c83475 -->

Find a $y_p$ for $y'' + 3y' + 2y = 10\sin x$.

A sine turns into a cosine when you differentiate it. So guess both.

**What we know:** $y_p = A\cos x + B\sin x$, $y_p' = -A\sin x + B\cos x$, $y_p'' = -A\cos x - B\sin x$. **What we want:** $A = ?$, $B = ?$

Put them in, and collect the cosines and the sines:

- **Cosines:** $-A + 3B + 2A = 0$, because there is no cosine on the right. So $A + 3B = 0$, and $A = -3B$.
- **Sines:** $-B - 3A + 2B = 10$, so $B - 3A = 10$.

$$\begin{aligned}
B - 3A &= 10 &&\text{put } A = -3B \text{ in} \\
B - 3(-3B) &= 10 &&\text{multiply} \\
B + 9B &= 10 &&\text{collect like terms} \\
10B &= 10 &&\text{divide both sides by 10} \\
B &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
A &= -3B &&\text{put } B = 1 \text{ in} \\
A &= \mathbf{-3}
\end{aligned}$$

So $\mathbf{y_p = -3\cos x + \sin x}$. The question had no cosine, and the biggest part of the answer is a cosine!

![The push 10 sin x and the answer minus 3 cos x + sin x. The answer is smaller and comes later.](../../images/ode-ex66.svg)

## Worked example 7: when the guess clashes
<!-- bite: c149dd34-abfe-426a-a8a5-33151e7fb6ad -->

Find a $y_p$ for $y'' + 3y' + 2y = 5e^{-x}$.

The table says $Ae^{-x}$. But $e^{-x}$ is already in $y_h = C_1e^{-x} + C_2e^{-2x}$. The machine turns it into 0, and 0 can never be $5e^{-x}$. So multiply by $x$:

**What we know:** $y_p = Axe^{-x}$. By the product rule, $y_p' = Ae^{-x} - Axe^{-x}$, and $y_p'' = -2Ae^{-x} + Axe^{-x}$. **What we want:** $A = ?$

$$\begin{aligned}
y_p'' + 3y_p' + 2y_p &= 5e^{-x} &&\text{put the guess in} \\
-2Ae^{-x} + Axe^{-x} + 3(Ae^{-x} - Axe^{-x}) + 2Axe^{-x} &= 5e^{-x} &&\text{open the bracket} \\
-2Ae^{-x} + Axe^{-x} + 3Ae^{-x} - 3Axe^{-x} + 2Axe^{-x} &= 5e^{-x} &&\text{collect the } xe^{-x} \text{ terms} \\
-2Ae^{-x} + 3Ae^{-x} &= 5e^{-x} &&\text{collect the } e^{-x} \text{ terms} \\
Ae^{-x} &= 5e^{-x} &&\text{divide both sides by } e^{-x} \\
A &= \mathbf{5}
\end{aligned}$$

So $\mathbf{y_p = 5xe^{-x}}$. The $xe^{-x}$ terms must all cancel. If they don't, you made a slip.

**Your turn.** What is the right guess for $y'' + 4y' + 4y = e^{-2x}$?

<details><summary>Check</summary>

$r = -2$ twice, so $y_h = (C_1 + C_2x)e^{-2x}$. It holds both $e^{-2x}$ and $xe^{-2x}$. Multiply by $x$ two times: $\mathbf{Ax^2e^{-2x}}$.

</details>

![The curve 5x e to the minus x. It starts at 0, reaches 1.839 at x = 1, and dies away.](../../images/ode-ex67.svg)

## Worked example 8: order three
<!-- bite: d4a74fa9-1548-4e94-a807-2c3b31c5af26 -->

Solve $y''' - 2y'' - y' + 2y = 0$.

Nothing new: the characteristic equation is a cubic, and it has three roots.

**What we know:** $y'''$ becomes $r^3$. **What we want:** the three roots, $r = ?$

$$\begin{aligned}
r^3 - 2r^2 - r + 2 &= 0 &&\text{take } r^2 \text{ out of the first pair} \\
r^2(r - 2) - r + 2 &= 0 &&\text{take } -1 \text{ out of the second pair} \\
r^2(r - 2) - 1(r - 2) &= 0 &&\text{take } (r - 2) \text{ out} \\
(r^2 - 1)(r - 2) &= 0 &&\text{factorise } r^2 - 1 \\
(r - 1)(r + 1)(r - 2) &= 0
\end{aligned}$$

So $r = \mathbf{1, -1, 2}$, and $\mathbf{y = C_1e^x + C_2e^{-x} + C_3e^{2x}}$. Three roots, three constants.

If you can't see the factors, try small numbers such as 1, −1, 2 and −2 until one gives 0.

![The cubic crosses the axis at -1, 1 and 2, and each crossing gives one exponential.](../../images/ode-ex68.svg)

## Common pitfalls
<!-- bite: 735fbd06-532f-41c2-97a4-602f05fced6a -->

1. **Forgetting that $y$ becomes 1.** $y'' + 9y = 0$ gives $r^2 + 9 = 0$, and $y'' + 9y' = 0$ gives $r^2 + 9r = 0$.
2. **Writing $C_1e^{rx} + C_2e^{rx}$ for a repeated root.** Same paint twice. Put the $x$ in.
3. **Guessing only a sine.** You need the cosine too.
4. **Not checking for a clash.** If everything on the left cancels, that is the sign.
5. **Finding $C_1$ and $C_2$ from $y_h$ alone.** First add $y_p$.
6. **Leaving $A$ and $B$ in the answer.** Only the $C$'s may stay unknown.

## Check your understanding
<!-- bite: 1e62ecfb-3073-4785-8d89-74b81d6ce012 -->

1. <!-- q: mcq id="9a3ea719" -->
   What is the characteristic equation of $2y'' - 7y' = 0$?

   - [x] $2r^2 - 7r = 0$
   - [ ] $2r^2 - 7 = 0$
   - [ ] $2r - 7 = 0$

   <details><summary>Answer</summary>

   $y''$ becomes $r^2$ and $y'$ becomes $r$. There is no $y$ term, so no plain number. The roots are 0 and 3.5.

   </details>

2. <!-- q: mcq id="33959e1b" -->
   An equation has the roots $r = -3 \pm 7i$. What does its solution do?

   - [ ] it creeps down without swinging
   - [x] it swings, and dies away
   - [ ] it swings, and grows

   <details><summary>Answer</summary>

   There is an $i$, so it swings: $\cos 7x$ and $\sin 7x$. The real part is $-3$, so $e^{-3x}$ kills it.

   </details>

3. <!-- q: mcq id="71d5d37f" -->
   Which guess fits $y'' - 9y = 6e^{3x}$?

   - [ ] $Ae^{3x}$
   - [x] $Axe^{3x}$
   - [ ] $Ax^2e^{3x}$

   <details><summary>Answer</summary>

   $r^2 - 9 = 0$ gives $r = \pm3$, so $e^{3x}$ is already in $y_h$. Multiply by $x$ once. $xe^{3x}$ isn't in $y_h$, so once is enough.

   </details>

4. <!-- q: open id="ddd09cc1" -->
   Why do we guess $e^{rx}$ for a homogeneous equation with constant coefficients, and not a power such as $x^r$?

   <details><summary>Answer</summary>

   The function and its slopes must cancel for every $x$, so they must be of the same kind. $e^{rx}$ stays $e^{rx}$ when we differentiate it, and only a number comes out. A power changes: $x^3$ becomes $3x^2$ and then $6x$, and these can't cancel each other for every $x$.

   </details>

## Check your understanding: worked problems
<!-- bite: 4b513a7f-9995-4487-9802-71e43338fd42 -->

1. <!-- q: exact id="e97d1428" answer="5" -->
   $y'' - 8y' + 15y = 0$ has the solution $C_1e^{3x} + C_2e^{kx}$. What is $k$?

   <details><summary>Answer</summary>

   **What we know:** $a = 1$, $b = -8$, $c = 15$. **What we want:** the second root, $k = ?$

   $$\begin{aligned}
   r^2 - 8r + 15 &= 0 &&\text{factorise} \\
   (r - 3)(r - 5) &= 0
   \end{aligned}$$

   So $r = 3$ or $r = 5$, and $k = \mathbf{5}$.

   </details>

2. <!-- q: exact id="74116041" answer="8" -->
   Solve $y'' + 6y' + 9y = 0$ with $y(0) = 2$ and $y'(0) = 2$. The answer is $(C_1 + C_2x)e^{-3x}$. What is $C_2$?

   <details><summary>Answer</summary>

   **What we know:** $r = -3$ twice, and $y(0) = C_1 = 2$. **What we want:** $C_2 = ?$

   $$\begin{aligned}
   y'(0) &= C_2 - 3C_1 &&\text{put the values in} \\
   2 &= C_2 - 3 \times 2 &&\text{multiply} \\
   2 &= C_2 - 6 &&\text{add 6 to both sides} \\
   \mathbf{8} &= C_2
   \end{aligned}$$

   </details>

3. <!-- q: exact id="58ab280b" answer="3" -->
   The roots of $r^2 + 8r + 25 = 0$ are $-4 \pm \beta i$. What is $\beta$?

   <details><summary>Answer</summary>

   **What we know:** $a = 1$, $b = 8$, $c = 25$. **What we want:** $\beta = ?$

   $$\begin{aligned}
   r &= \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a} &&\text{put the values in} \\
   r &= \dfrac{-8 \pm \sqrt{8^2 - 4 \times 1 \times 25}}{2 \times 1} &&\text{square the 8} \\
   r &= \dfrac{-8 \pm \sqrt{64 - 4 \times 1 \times 25}}{2 \times 1} &&\text{multiply under the root} \\
   r &= \dfrac{-8 \pm \sqrt{64 - 100}}{2 \times 1} &&\text{subtract under the root} \\
   r &= \dfrac{-8 \pm \sqrt{-36}}{2 \times 1} &&\text{take the root} \\
   r &= \dfrac{-8 \pm 6i}{2 \times 1} &&\text{divide both terms by 2} \\
   r &= -4 \pm 3i
   \end{aligned}$$

   So $\beta = \mathbf{3}$.

   </details>

4. <!-- q: exact id="f26c9653" answer="4" -->
   $y'' + y' + 4y = 24e^x$ has a particular solution $Ae^x$. What is $A$?

   <details><summary>Answer</summary>

   **What we know:** $y_p$, $y_p'$ and $y_p''$ are all $Ae^x$. **What we want:** $A = ?$

   $$\begin{aligned}
   y_p'' + y_p' + 4y_p &= 24e^x &&\text{put the guess in} \\
   Ae^x + Ae^x + 4Ae^x &= 24e^x &&\text{collect like terms} \\
   6Ae^x &= 24e^x &&\text{divide both sides by } 6e^x \\
   A &= \mathbf{4}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="4c99a6ec" answer="-7" -->
   $y'' + 2y' + y = 3x - 1$ has a particular solution $Ax + B$. What is $B$?

   <details><summary>Answer</summary>

   **What we know:** $y_p = Ax + B$, $y_p' = A$, $y_p'' = 0$. **What we want:** $B = ?$

   $$\begin{aligned}
   y_p'' + 2y_p' + y_p &= 3x - 1 &&\text{put the guess in} \\
   0 + 2A + Ax + B &= 3x - 1
   \end{aligned}$$

   The $x$ terms give $A = 3$. The plain numbers give

   $$\begin{aligned}
   2A + B &= -1 &&\text{put } A = 3 \text{ in} \\
   6 + B &= -1 &&\text{take 6 from both sides} \\
   B &= \mathbf{-7}
   \end{aligned}$$

   </details>

6. <!-- q: exact id="15cf5560" answer="2" -->
   $y'' - 5y' + 4y = 6e^{4x}$ needs the guess $Axe^{4x}$. What is $A$?

   <details><summary>Answer</summary>

   **What we know:** $y_p = Axe^{4x}$, $y_p' = Ae^{4x} + 4Axe^{4x}$, $y_p'' = 8Ae^{4x} + 16Axe^{4x}$. **What we want:** $A = ?$

   The $xe^{4x}$ terms cancel: $16A - 20A + 4A = 0$. The $e^{4x}$ terms give

   $$\begin{aligned}
   8Ae^{4x} - 5Ae^{4x} &= 6e^{4x} &&\text{collect like terms} \\
   3Ae^{4x} &= 6e^{4x} &&\text{divide both sides by } 3e^{4x} \\
   A &= \mathbf{2}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: e5a8baa3-c02f-43dd-b0b0-994a52d67303 -->

1. <!-- card: id="814e85cc" --> What is the characteristic equation of $ay'' + by' + cy = 0$?

   <details><summary>Answer</summary>

   $ar^2 + br + c = 0$. It is also called the auxiliary equation.

   </details>

2. <!-- card: id="620babed" --> What is $y_h$ for two different real roots?

   <details><summary>Answer</summary>

   $C_1e^{r_1x} + C_2e^{r_2x}$.

   </details>

3. <!-- card: id="da0fbfe9" --> What is $y_h$ for one repeated root?

   <details><summary>Answer</summary>

   $(C_1 + C_2x)e^{rx}$.

   </details>

4. <!-- card: id="0722c171" --> What is $y_h$ for the roots $\alpha \pm \beta i$?

   <details><summary>Answer</summary>

   $e^{\alpha x}(C_1\cos\beta x + C_2\sin\beta x)$.

   </details>

5. <!-- card: id="52c28a06" --> What do you guess when the right side is $\sin kx$?

   <details><summary>Answer</summary>

   $A\cos kx + B\sin kx$, with both terms.

   </details>

6. <!-- card: id="36003bad" --> What do you do when your guess is already in $y_h$?

   <details><summary>Answer</summary>

   Multiply it by $x$, and again by $x$ if it still clashes.

   </details>

## Practice — independent task
<!-- bite: 7e2dda7b-aafe-4b55-b8fd-c50d15da6eb4 -->

1. Write down three quadratics: one with two real roots, one with a repeated root, and one with complex roots.
2. Turn each one into a differential equation, and write its $y_h$.
3. For the first, put $2x + 1$ on the right side, and find $y_p$.
4. Then put on the right one of its own exponentials, and find $y_p$ again.
5. Check both by putting them back.

**Done when:** you have three $y_h$'s of three different shapes, and both checks came out equal.

## Before moving on
<!-- bite: 16831e15-07e2-4a07-a063-b16a2bb4e65c -->

You are done when you can, with the lesson closed:

- [ ] Write the characteristic equation, and solve it.
- [ ] Say the three shapes of $y_h$.
- [ ] Guess $y_p$ from the table, and spot a clash.
- [ ] Solve a whole question, with a start.

Guessing works for a short list of right sides. What if the right side is $\dfrac{1}{\cos x}$, and nobody has a guess? **Next:** [[mathematics/06-calculus/05-ode/07-constant-coefficients-2|Constant Coefficients 2]], a method that never guesses, and one that hardly writes anything.

## Related
<!-- bite: c9ee095a-01e3-4aaf-a82a-4616b1fd5772 -->

- [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]]: the three kinds of roots as three kinds of swing
- [[mathematics/01-core/02-algebra/04-quadratic-equations/01-the-theory-of-quadratic-equations-1|The Theory of Quadratic Equations 1]]: what $b^2 - 4ac$ tells you

## About this lesson
<!-- bite: a7bb288c-14c6-4594-bb7a-238a1f081e64 -->

**Level:** Beginner in higher-order ODEs. **Covers:** the characteristic equation, distinct, repeated and complex roots, Euler's formula, the method of undetermined coefficients, clashes, and an equation of order three. Part 1 of 2 on constant coefficients, from the GEG 219 (Ordinary Differential Equations) outline. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
