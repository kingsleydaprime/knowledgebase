---
id: a329f8e8-0474-4c7e-9831-525ce648fbdf
---

# Higher-Order Linear Equations

**Two truly different solutions are enough to build every solution of a second-order linear equation.**

## Before you start
<!-- bite: 9a34724f-2661-46ee-9bbe-3826c4a5f958 -->

- You can put a function into a differential equation and check it, and you know what order and linear mean: [[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]].
- You can differentiate $e^{ax}$, $\sin ax$ and a product: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You can solve two small equations with two unknowns.

**After this lesson you will be able to:**

1. Feed a function to a linear operator.
2. Test whether two solutions are really different, with the Wronskian.
3. Build the general solution, and find its two constants.
4. Add the part that comes from outside.

## What a higher-order linear equation is
<!-- bite: ca4b8aea-d1cc-46c0-8d8b-d8133487b38e -->

You press a doorbell button, and a small spring pushes it back. The spring cares about **where** the button is. The spring's push changes its **acceleration**, and acceleration is a second derivative. So nearly everything that bounces, swings or springs back needs an equation with $\dfrac{d^2y}{dx^2}$ in it.

> **A linear differential equation of order $n$ has the form $a_n(x)\,y^{(n)} + \dots + a_1(x)\,y' + a_0(x)\,y = g(x)$. It is called homogeneous if $g(x) = 0$, and non-homogeneous if it isn't.**

Yh, it looks like a queue at the bank. For us the queue has only three people:

$$y'' + p\,y' + q\,y = g$$

1. $y''$, $y'$ and $y$ each stand alone, with no squares and no $y$ inside a sine. That is **linear**.
2. $p$ and $q$ are numbers, or functions of $x$.
3. $g$ is the push from **outside**. If nobody pushes, $g = 0$, and the equation is **homogeneous**.

![A button on a spring. The spring pushes back with q y, oil slows it with p y prime, and a finger pushes with g.](../../images/ode-button.svg)

## Think of it like this
<!-- bite: 61893ef4-10eb-49ce-b15b-dcbd38e64e13 -->

You have a pot of blue paint and a pot of yellow paint. With two spoons you can mix every green there is, from nearly blue to nearly yellow. You only choose **how much** of each.

Now somebody gives you two pots, and both are blue. One is only a bigger pot. You can mix all day, and you will never see green.

A second-order equation is like that. Find two solutions that are really different, and you can mix all the others from them. Two copies of the same solution are useless.

Where it stops matching: you can't take a *minus* spoon of paint. Here a negative amount is fine.

![Blue and yellow pots give many greens. Two blue pots give only blue.](../../images/ode-paint.svg)

## A machine that eats functions
<!-- bite: f8af00d2-5f1b-4b72-b2fe-dff81971b5df -->

Writing $y'' + 3y' + 2y$ again and again is tiring. So we give the whole left side one name, $L$.

First a small letter: $D$ means "differentiate". So $Dy = y'$, and $D^2y = y''$. Then

$$L = D^2 + 3D + 2 \qquad\text{means}\qquad L[y] = y'' + 3y' + 2y$$

> **An operator is a rule that takes in a function and gives back a function.**

Think of a blender in the kitchen. You put a function in on top, and another function comes out below. A normal function eats a number. An operator eats a whole function.

Solving $L[y] = 0$ now has a simple meaning: **which functions does this blender turn into nothing?**

![A box marked L. The function y goes in on the left, and y double prime + 3 y prime + 2 y comes out on the right.](../../images/ode-operator.svg)

## Worked example 1: feed the machine
<!-- bite: cab046e5-c7d6-4dfa-ab09-19eaa63c35f1 -->

Find $L[x^2]$ for $L = D^2 - 3D + 2$.

**What we know:** $y = x^2$, so $y' = 2x$ and $y'' = 2$. **What we want:** $L[x^2] = ?$

$$\begin{aligned}
L[y] &= y'' - 3y' + 2y &&\text{put } y, y' \text{ and } y'' \text{ in} \\
L[x^2] &= 2 - 3(2x) + 2(x^2) &&\text{multiply} \\
L[x^2] &= \mathbf{2 - 6x + 2x^2}
\end{aligned}$$

That isn't zero for every $x$, so $x^2$ is **not** a solution of $y'' - 3y' + 2y = 0$.

**Your turn.** Feed $e^x$ to the same machine.

<details><summary>Check</summary>

All three of $y$, $y'$ and $y''$ are $e^x$. So $L[e^x] = e^x - 3e^x + 2e^x = \mathbf{0}$. This one is a solution.

</details>

![x squared goes into the machine and 2 - 6x + 2x squared comes out. e to the x goes in, and 0 comes out.](../../images/ode-ex51.svg)

## Why the machine is called linear
<!-- bite: a6464ef9-3c46-4a06-93df-5bc2a242b75e -->

Feed it a mixture. Differentiating is polite: it deals with each term on its own, and it lets a number pass. So

$$L[C_1y_1 + C_2y_2] = C_1L[y_1] + C_2L[y_2]$$

> **An operator is linear if the output for a mixture is the same mixture of the outputs.**

Now suppose that $y_1$ and $y_2$ are both solutions. Then $L[y_1] = 0$ and $L[y_2] = 0$, and the right side is $C_1 \times 0 + C_2 \times 0 = 0$. So the mixture is a solution too!

> **The superposition principle: if $y_1$ and $y_2$ solve a linear homogeneous equation, then $C_1y_1 + C_2y_2$ solves it too, for any numbers $C_1$ and $C_2$.**

![Two roads from the pots to the answer: mix first and then use the machine, or use the machine first and then mix. Both end at the same place.](../../images/ode-super.svg)

## Worked example 2: mix two solutions
<!-- bite: 55e7fa88-8875-4a76-b117-395f26aa12d5 -->

$y_1 = e^{2x}$ and $y_2 = e^{-2x}$ both solve $y'' - 4y = 0$. Check the mixture $y = 3e^{2x} + 5e^{-2x}$.

**What we know:** $y = 3e^{2x} + 5e^{-2x}$. **What we want:** $L[y] = ?$

$$\begin{aligned}
y &= 3e^{2x} + 5e^{-2x} &&\text{differentiate} \\
y' &= 6e^{2x} - 10e^{-2x} &&\text{differentiate again} \\
y'' &= 12e^{2x} + 20e^{-2x}
\end{aligned}$$

$$\begin{aligned}
L[y] &= y'' - 4y &&\text{put } y'' \text{ and } y \text{ in} \\
L[y] &= 12e^{2x} + 20e^{-2x} - 4(3e^{2x} + 5e^{-2x}) &&\text{open the bracket} \\
L[y] &= 12e^{2x} + 20e^{-2x} - 12e^{2x} - 20e^{-2x} &&\text{collect like terms} \\
L[y] &= \mathbf{0}
\end{aligned}$$

It works, and 3 and 5 were nothing special. Any two numbers would do.

![Three curves: 3 e to the 2x, 5 e to the minus 2x, and their sum, which starts at 8.](../../images/ode-ex52.svg)

## When are two solutions really different?
<!-- bite: f99b3261-1382-43df-9c43-9f73a51750ed -->

$e^{2x}$ and $7e^{2x}$ are the two blue pots: one is only a number times the other.

> **Two functions are linearly dependent if one of them is a constant times the other. If not, they are linearly independent.**

So make the quotient $\dfrac{y_2}{y_1}$. If it is a plain number, they're dependent. If there is still an $x$ in it, they're independent.

- $\dfrac{7e^{2x}}{e^{2x}} = 7$. A number, so **dependent**.
- $\dfrac{e^{-2x}}{e^{2x}} = e^{-4x}$. There is an $x$, so **independent**.

Watch out for disguises. $\sin 2x$ and $\sin x\cos x$ look different, but $\sin 2x = 2\sin x\cos x$. Same paint, new label!

For three functions the test is the same idea: they are dependent if one of them can be mixed from the others.

![The quotient of two functions drawn against x. For the dependent pair it is a flat line at 7. For the independent pair it is a falling curve.](../../images/ode-depend.svg)

## The Wronskian
<!-- bite: c798abf6-7597-4bbf-8910-fb3f3e625fb8 -->

There is also a test that needs no luck in spotting disguises. Say "ron-skee-an".

> **The Wronskian of two functions is the determinant $W = \begin{vmatrix} y_1 & y_2 \\ y_1' & y_2' \end{vmatrix} = y_1y_2' - y_1'y_2$.**

A determinant? Relax, it's only a cross: multiply down to the right, then subtract the other diagonal. The functions stand on top, and their slopes stand below.

**Why does it work?** If $y_2 = c\,y_1$, then $y_2' = c\,y_1'$, and $W = y_1 \times c\,y_1' - y_1' \times c\,y_1 = 0$. So copies always give zero.

For two solutions of the same equation $y'' + py' + qy = 0$ (with $p$ and $q$ smooth), only two things can happen:

1. $W$ is **never** zero: the two are independent.
2. $W$ is **always** zero: they are dependent.

So you can test at one easy point, such as $x = 0$.

![A two by two square with y1 and y2 on top and their slopes below. One arrow goes down to the right with a plus, the other goes down to the left with a minus.](../../images/ode-wronskian.svg)

## Worked example 3: two different solutions
<!-- bite: 1effb7eb-1eed-4d72-b2d3-7a0a9193feef -->

Find the Wronskian of $y_1 = e^{2x}$ and $y_2 = e^{-2x}$.

**What we know:** $y_1' = 2e^{2x}$, $y_2' = -2e^{-2x}$. **What we want:** $W = ?$

$$\begin{aligned}
W &= y_1y_2' - y_1'y_2 &&\text{put the functions in} \\
W &= e^{2x}(-2e^{-2x}) - 2e^{2x}e^{-2x} &&\text{multiply the first pair} \\
W &= -2 - 2e^{2x}e^{-2x} &&\text{multiply the second pair} \\
W &= -2 - 2 &&\text{subtract} \\
W &= \mathbf{-4}
\end{aligned}$$

Not zero, so they are independent. (The powers $2x$ and $-2x$ add up to 0, and $e^0 = 1$.)

![At x = 0 the two curves meet at height 1, but one climbs with slope 2 and the other falls with slope -2.](../../images/ode-ex53.svg)

## Worked example 4: the same paint twice
<!-- bite: 00eeba0e-43e8-4e95-b13e-d387eee1b3fa -->

Test $y_1 = \sin 2x$ and $y_2 = \sin x\cos x$.

**What we know:** $\sin x\cos x = \dfrac12\sin 2x$, so $y_2' = \cos 2x$. Also $y_1' = 2\cos 2x$. **What we want:** $W = ?$

$$\begin{aligned}
W &= y_1y_2' - y_1'y_2 &&\text{put the functions in} \\
W &= \sin 2x\cos 2x - 2\cos 2x \times \tfrac12\sin 2x &&\text{multiply 2 by } \tfrac12 \\
W &= \sin 2x\cos 2x - \cos 2x\sin 2x &&\text{subtract} \\
W &= \mathbf{0}
\end{aligned}$$

Zero everywhere, so they are dependent. The second wave is only half as tall as the first.

![Two sine waves that cross the axis at the same places. One is half as tall as the other.](../../images/ode-ex54.svg)

## Worked example 5: an extra x is enough
<!-- bite: 820ab441-1b80-4dad-b204-ed53dba1e189 -->

Test $y_1 = e^{3x}$ and $y_2 = xe^{3x}$.

**What we know:** $y_1' = 3e^{3x}$, and by the product rule $y_2' = e^{3x} + 3xe^{3x}$. **What we want:** $W = ?$

$$\begin{aligned}
W &= y_1y_2' - y_1'y_2 &&\text{put the functions in} \\
W &= e^{3x}(e^{3x} + 3xe^{3x}) - 3e^{3x}\,xe^{3x} &&\text{open the bracket} \\
W &= e^{6x} + 3xe^{6x} - 3e^{3x}\,xe^{3x} &&\text{multiply the last pair} \\
W &= e^{6x} + 3xe^{6x} - 3xe^{6x} &&\text{collect like terms} \\
W &= \mathbf{e^{6x}}
\end{aligned}$$

$e^{6x}$ is never zero, so they are independent. Keep this pair in mind. In the next lesson it saves us when an equation gives only one solution.

![The curves e to the 3x and x times e to the 3x. The second one starts at 0 and crosses the first at x = 1.](../../images/ode-ex55.svg)

## The general solution
<!-- bite: 4bfef329-2145-4e1c-944d-a8a32abfa74c -->

How many different solutions do we need? As many as the **order**. A second-order equation is solved by integrating twice, and each time one constant comes in.

> **If $y_1$ and $y_2$ are two linearly independent solutions of a second-order linear homogeneous equation, then its general solution is $y = C_1y_1 + C_2y_2$.**

*General* means that every solution is in there. None is hiding somewhere else.

Two constants need two facts. Usually we know where the thing starts, $y(0)$, and how fast it starts, $y'(0)$. They give two equations for $C_1$ and $C_2$. And the Wronskian is exactly the number we divide by when we solve them. That is why it must not be zero.

![Several solutions through the same starting point with different slopes. The start point picks a bundle, and the slope picks one curve.](../../images/ode-pick.svg)

## Worked example 6: find both constants
<!-- bite: 9fe21975-c22b-4427-9a5e-8436e32d8ac7 -->

Solve $y'' - 4y = 0$ with $y(0) = 6$ and $y'(0) = 4$.

**What we know:** $y = C_1e^{2x} + C_2e^{-2x}$, from examples 2 and 3. So $y' = 2C_1e^{2x} - 2C_2e^{-2x}$. **What we want:** $C_1 = ?$, $C_2 = ?$

Put $x = 0$ in both, where $e^0 = 1$. The first gives $C_1 + C_2 = 6$, and the second is

$$\begin{aligned}
4 &= 2C_1 - 2C_2 &&\text{divide both sides by 2} \\
2 &= C_1 - C_2
\end{aligned}$$

Now put the two together:

$$\begin{aligned}
C_1 + C_2 &= 6 &&\text{add } C_1 - C_2 = 2 \text{ to it} \\
2C_1 &= 8 &&\text{divide both sides by 2} \\
C_1 &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
C_1 + C_2 &= 6 &&\text{put } C_1 = 4 \text{ in} \\
4 + C_2 &= 6 &&\text{take 4 from both sides} \\
C_2 &= \mathbf{2}
\end{aligned}$$

So $\mathbf{y = 4e^{2x} + 2e^{-2x}}$.

![The curve 4 e to the 2x + 2 e to the minus 2x. It starts at 6 with slope 4.](../../images/ode-ex56.svg)

## When somebody pushes from outside
<!-- bite: 11fa8c5c-d191-4586-b5c6-5a197c5c729b -->

Now $g$ is not zero: $L[y] = g$. Suppose you find **one** function $y_p$ that works. Any one. Then add the solutions of the homogeneous equation, $y_h$:

$$L[y_h + y_p] = L[y_h] + L[y_p] = 0 + g = g$$

It still works! The machine turns $y_h$ into nothing, so adding it costs nothing.

> **The general solution of a non-homogeneous linear equation is $y = y_h + y_p$, where $y_h$ is the general solution of the homogeneous equation and $y_p$ is any one particular solution.**

$y_h$ is also called the **complementary function**, and $y_p$ the **particular integral**.

Careful: two solutions of $L[y] = g$ can **not** be mixed freely. Add them, and the machine gives $2g$.

![Two inputs go into the machine. y h comes out as 0 and y p comes out as g, so together they give g.](../../images/ode-hp.svg)

## Worked example 7: a constant push
<!-- bite: 25313e00-20f4-4806-bd56-5b4dc07368f3 -->

Solve $y'' - 4y = -8$ with $y(0) = 8$ and $y'(0) = 4$.

**What we know:** $y_h = C_1e^{2x} + C_2e^{-2x}$. **What we want:** $y_p = ?$, then $C_1 = ?$, $C_2 = ?$

The right side is a plain number, so try a plain number, $y_p = A$. Its derivatives are 0.

$$\begin{aligned}
y_p'' - 4y_p &= -8 &&\text{put } y_p = A \text{ in} \\
0 - 4A &= -8 &&\text{divide both sides by } -4 \\
A &= \mathbf{2}
\end{aligned}$$

So $y = C_1e^{2x} + C_2e^{-2x} + 2$. At $x = 0$:

$$\begin{aligned}
C_1 + C_2 + 2 &= 8 &&\text{take 2 from both sides} \\
C_1 + C_2 &= 6
\end{aligned}$$

The slope at 0 gives $C_1 - C_2 = 2$, exactly as in example 6. So $C_1 = 4$, $C_2 = 2$, and $\mathbf{y = 4e^{2x} + 2e^{-2x} + 2}$.

Notice the order: first $y_p$, and only **then** the constants.

![The curve of example 6 and the same curve lifted by 2.](../../images/ode-ex57.svg)

## The theory on one page
<!-- bite: 9f659492-0a40-4457-aaa4-4f92eb53ba2a -->

1. **Order 2 needs two** independent solutions. Order $n$ needs $n$.
2. **Test them:** $W = y_1y_2' - y_1'y_2$. Not zero means independent.
3. **Homogeneous:** $y_h = C_1y_1 + C_2y_2$.
4. **With a push:** $y = y_h + y_p$, with any one $y_p$.
5. **Constants last:** use $y(0)$ and $y'(0)$ on the **whole** $y$.

**Is there always an answer?** For $y'' + py' + qy = g$ with $p$, $q$ and $g$ continuous (their graphs have no gaps), there is one and only one solution for each pair $y(0)$, $y'(0)$.

**Three functions** have a $3 \times 3$ Wronskian: the functions, their slopes, and their second derivatives, row by row.

![Five boxes in a row: find two solutions, test W, mix them, add one particular solution, find the constants.](../../images/ode-hlist.svg)

## Common pitfalls
<!-- bite: 3144933c-1efc-4f52-a491-33a7c365792c -->

1. **Using two copies.** $e^{2x}$ and $7e^{2x}$ count as one solution.
2. **Mixing solutions when $g$ is not zero.** Superposition is for $L[y] = 0$.
3. **Finding $C_1$ and $C_2$ before adding $y_p$.** The start belongs to the whole $y$.
4. **Turning the Wronskian round.** It is $y_1y_2' - y_1'y_2$. The other way round, the sign changes.
5. **Reading $D^2y$ as $(Dy)^2$.** It means "differentiate twice", not "square the slope".
6. **Mixing up two meanings of "homogeneous".** Here it means that the right side is 0. It has nothing to do with the $\dfrac{y}{x}$ kind in First-Order ODEs 1. It's only the same name, like two Chinedus in one class.

## Check your understanding
<!-- bite: 7565e1a6-723d-4cee-8fc8-b03e24b41aa2 -->

1. <!-- q: mcq id="67f33911" -->
   Which pair is linearly **dependent**?

   - [ ] $e^x$ and $e^{4x}$
   - [x] $\ln x$ and $\ln x^3$
   - [ ] $x$ and $x^2$

   <details><summary>Answer</summary>

   $\ln x^3 = 3\ln x$, so the second is only 3 times the first. The quotients of the other pairs, $e^{3x}$ and $x$, still have an $x$ in them.

   </details>

2. <!-- q: mcq id="2fdd0f45" -->
   $y_1$ and $y_2$ both solve $y'' + y = 10$. What does the machine $L = D^2 + 1$ give for $y_1 + y_2$?

   - [ ] 0
   - [ ] 10
   - [x] 20

   <details><summary>Answer</summary>

   $L$ is linear, so $L[y_1 + y_2] = L[y_1] + L[y_2]$. Each of the two is 10, and together they make 20. So the sum is not a solution. You can only mix freely when the right side is 0.

   </details>

3. <!-- q: gap id="5ad09e24" answers="homogeneous;particular" -->
   The general solution of $L[y] = g$ is the general solution of the ___ equation plus any one ___ solution.

   <details><summary>Answer</summary>

   Homogeneous, particular.

   </details>

4. <!-- q: open id="f14dd493" -->
   Why does a second-order equation need two starting facts, such as the place and the speed?

   <details><summary>Answer</summary>

   Its general solution has two constants, one for each time we integrate. One fact gives one equation, and that isn't enough to find two unknowns. Two balls can leave the same hand with different speeds and fly on different paths.

   </details>

## Check your understanding: worked problems
<!-- bite: 42e8e99a-5a63-4438-89e1-ce0527db53bf -->

1. <!-- q: exact id="392c0ed8" answer="3" -->
   $L = D^2 + 2D - 3$. Work out $L[x^2]$. What is its value at $x = 1$?

   <details><summary>Answer</summary>

   **What we know:** $y = x^2$, $y' = 2x$, $y'' = 2$. **What we want:** $L[x^2] = ?$ at $x = 1$

   $$\begin{aligned}
   L[y] &= y'' + 2y' - 3y &&\text{put } y, y' \text{ and } y'' \text{ in} \\
   L[x^2] &= 2 + 2(2x) - 3x^2 &&\text{multiply} \\
   L[x^2] &= 2 + 4x - 3x^2 &&\text{put } x = 1 \text{ in} \\
   L[x^2] &= 2 + 4 - 3 &&\text{add 2 and 4} \\
   L[x^2] &= 6 - 3 &&\text{subtract} \\
   L[x^2] &= \mathbf{3}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="38f2b512" answer="4" -->
   What is the Wronskian of $y_1 = e^x$ and $y_2 = e^{5x}$ at $x = 0$?

   <details><summary>Answer</summary>

   **What we know:** at $x = 0$, $y_1 = 1$, $y_1' = 1$, $y_2 = 1$, $y_2' = 5$. **What we want:** $W = ?$

   $$\begin{aligned}
   W &= y_1y_2' - y_1'y_2 &&\text{put the values in} \\
   W &= 1 \times 5 - 1 \times 1 &&\text{multiply the first pair} \\
   W &= 5 - 1 \times 1 &&\text{multiply the second pair} \\
   W &= 5 - 1 &&\text{subtract} \\
   W &= \mathbf{4}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="d873880e" answer="4" -->
   $y'' - 9y = 0$ has the general solution $y = C_1e^{3x} + C_2e^{-3x}$. With $y(0) = 5$ and $y'(0) = 9$, what is $C_1$?

   <details><summary>Answer</summary>

   **What we know:** $C_1 + C_2 = 5$, and $y' = 3C_1e^{3x} - 3C_2e^{-3x}$ is 9 at $x = 0$. **What we want:** $C_1 = ?$

   $$\begin{aligned}
   9 &= 3C_1 - 3C_2 &&\text{divide both sides by 3} \\
   3 &= C_1 - C_2
   \end{aligned}$$

   $$\begin{aligned}
   C_1 + C_2 &= 5 &&\text{add } C_1 - C_2 = 3 \text{ to it} \\
   2C_1 &= 8 &&\text{divide both sides by 2} \\
   C_1 &= \mathbf{4}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="fc01bc9b" answer="3" -->
   $y'' - 9y = -27$ has a particular solution that is a plain number. Which number?

   <details><summary>Answer</summary>

   **What we know:** $y_p = A$, so $y_p'' = 0$. **What we want:** $A = ?$

   $$\begin{aligned}
   y_p'' - 9y_p &= -27 &&\text{put } y_p = A \text{ in} \\
   0 - 9A &= -27 &&\text{divide both sides by } -9 \\
   A &= \mathbf{3}
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="0056f747" -->
   The Wronskian of $\cos 3x$ and $\sin 3x$ is

   - [ ] 0
   - [ ] 1
   - [x] 3

   <details><summary>Answer</summary>

   **What we want:** $W = ?$

   $$\begin{aligned}
   W &= y_1y_2' - y_1'y_2 &&\text{put the functions in} \\
   W &= \cos 3x(3\cos 3x) - (-3\sin 3x)\sin 3x &&\text{multiply} \\
   W &= 3\cos^2 3x + 3\sin^2 3x &&\text{use } \cos^2 + \sin^2 = 1 \\
   W &= \mathbf{3}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 7e2094cb-cda8-4eb3-aa86-436cce506a04 -->

1. <!-- card: id="10896a90" --> What does the letter $D$ stand for in $D^2 + 3D + 2$?

   <details><summary>Answer</summary>

   Differentiate. $Dy = y'$, and $D^2y = y''$.

   </details>

2. <!-- card: id="b5e0c9d1" --> What does the superposition principle say?

   <details><summary>Answer</summary>

   If $y_1$ and $y_2$ solve a linear homogeneous equation, then $C_1y_1 + C_2y_2$ solves it too.

   </details>

3. <!-- card: id="7655386f" --> When are two functions linearly dependent?

   <details><summary>Answer</summary>

   When one of them is a constant times the other.

   </details>

4. <!-- card: id="5f5f461f" --> What is the Wronskian of $y_1$ and $y_2$?

   <details><summary>Answer</summary>

   $W = y_1y_2' - y_1'y_2$. For two solutions of one linear equation, not zero means independent.

   </details>

5. <!-- card: id="40c9ac16" --> What are the other names of $y_h$ and $y_p$?

   <details><summary>Answer</summary>

   The complementary function and the particular integral.

   </details>

## Practice — independent task
<!-- bite: d6ad26d7-4178-4bbd-9a21-2ed2f7328106 -->

1. Take $y'' - 25y = 0$. Show that $e^{5x}$ and $e^{-5x}$ both solve it.
2. Find their Wronskian.
3. Choose your own $y(0)$ and $y'(0)$, and find $C_1$ and $C_2$.
4. Put a number of your choice on the right side, find $y_p$, and find the constants again.

**Done when:** your last $y$ gives both starting values back, and the machine gives your number.

## Before moving on
<!-- bite: d8e9d7f0-635c-43ec-9bc5-40856eb39720 -->

You are done when you can, with the lesson closed:

- [ ] Say what an operator does, and feed it a function.
- [ ] Test two solutions with the Wronskian.
- [ ] Write the general solution, with and without a push.
- [ ] Find both constants from a start.

There is one thing we kept quiet. Every time, somebody handed us $y_1$ and $y_2$. Where do they come from? **Next:** [[mathematics/06-calculus/05-ode/06-constant-coefficients-1|Constant Coefficients 1]], where a quadratic equation from secondary school finds them for us.

## Related
<!-- bite: 3e29432e-7f90-4a91-9eda-6249a149eccc -->

- [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]]: the cross that the Wronskian uses
- [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]]: superposition in real systems

## About this lesson
<!-- bite: 86b8b2bc-4f3e-4598-95c8-6f12b6364cca -->

**Level:** Beginner in higher-order ODEs. **Covers:** linear equations of order $n$, linear operators, superposition, linear dependence, the Wronskian, the general solution, and the homogeneous and particular parts. From the GEG 219 (Ordinary Differential Equations) outline. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
