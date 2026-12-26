---
id: 5f779f0a-48f8-440d-8cb4-d2c8af4fa067
---

# The Calculus of Variations

**The calculus of variations finds the best whole path, where ordinary calculus finds the best single point.**

## Before you start
<!-- bite: cc59cbd1-72c9-464b-8006-ff51637b974b -->

- You can differentiate and integrate simple functions, and use the product rule: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You know what a partial derivative is: [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]].

**After this lesson you will be able to:**

1. Say what a functional is, and how it differs from a function.
2. Write the Euler–Lagrange equation for a problem, and solve it.
3. Use the short form when $x$ doesn't appear.
4. Find the motion of a machine from its energies.

## What the calculus of variations is
<!-- bite: ccff5cc4-cb8f-49f1-bfcc-e6cf01401446 -->

You already know how to find the lowest point of a curve: differentiate, and set it to zero. The answer is a number, such as $x = 3$.

But some questions want more. Which **path** from Yaba to Ikeja uses the least fuel? What **shape** should a slide have, so that a child reaches the bottom soonest? The answer isn't a number. It is a whole curve.

> **The calculus of variations is the part of mathematics that finds the function which makes an integral as small or as large as possible.**

The integral takes in a whole function and gives back one number: this route costs 9 litres, that one 7. Something that takes in a function and gives back a number is called a **functional**. (Not a spelling mistake!)

$$J[y] = \int_a^b F(x, y, y')\,dx$$

- $J$ is the total that we want to make small.
- $y(x)$ is the path, and $y'$ is its slope.
- $F$ is the price of each small step. It may depend on where you are, how high you are, and how steep you go.
- $a$ and $b$ are the two ends. The height of the path at both ends is fixed.

## Think of it like this
<!-- bite: 115b3d79-0922-44d3-99b3-04792ba9ba73 -->

Hold a rubber band between two nails. It could lie in many shapes, but it chooses the one with the least stretch. Now push its middle a little to the side with your finger. The stretch grows, whichever way you push. That is how the band "knows" that it was at the best shape: **no small push makes it better**.

Where it stops matching: the band finds its shape by itself, and only the shortest one. We must work with an equation, but we may ask for anything: the cheapest, the quickest, the smoothest.

## Terms used in the calculus of variations
<!-- bite: 4a9c9eb4-86cf-4d7a-8ef7-2eb9df5e594c -->

1. **Functional**: This takes a whole function and gives back one number.
2. **Integrand**: This is $F$, the thing inside the integral.
3. **Variation**: This is a small push of the whole path, which leaves both ends in place.
4. **Extremal**: This is a path that satisfies the Euler–Lagrange equation. It is where the best path must be looked for.
5. **Boundary conditions**: These are the fixed heights at the two ends.

## One nudge, and what it does
<!-- bite: 704800e9-23df-41a6-8613-20f775698d6e -->

Take a path $y$ and push it a little: $y + \varepsilon\eta$. Here $\eta(x)$ ("eta") is any shape of push that is zero at both ends, and $\varepsilon$ is a tiny number that says how hard.

At the best path a tiny push changes nothing yet, just as the ground is flat at the bottom of a valley:

$$\frac{dJ}{d\varepsilon} = \int_a^b\left(\frac{\partial F}{\partial y}\eta + \frac{\partial F}{\partial y'}\eta'\right)dx = 0$$

The second part has $\eta'$ in it. Integrate it by parts, and use that $\eta$ is zero at the ends:

$$\int_a^b\left(\frac{\partial F}{\partial y} - \frac{d}{dx}\frac{\partial F}{\partial y'}\right)\eta\,dx = 0$$

This must hold for **every** push $\eta$: a push on the left, a push on the right. The only way is that the bracket is zero everywhere.

![A best path and two pushed paths between the same two ends. All three meet at the ends.](../../images/cv-nudge.svg)

## The Euler–Lagrange equation
<!-- bite: c06e5b6b-e525-4a2c-b34d-7fc7986e5ee8 -->

> **If a path makes the integral of F(x, y, y′) as small or as large as possible, then along it the Euler–Lagrange equation holds.**

$$\frac{\partial F}{\partial y} - \frac{d}{dx}\left(\frac{\partial F}{\partial y'}\right) = 0$$

Read the two kinds of derivative slowly:

- $\partial F/\partial y$: treat $x$ and $y'$ as if they were plain numbers.
- $\partial F/\partial y'$: treat $x$ and $y$ as plain numbers, and $y'$ as the letter.
- $d/dx$: now $y$ and $y'$ are alive again, and both change with $x$.

**On one page:**

1. Write down $F$.
2. Find $\partial F/\partial y$ and $\partial F/\partial y'$.
3. Put them into the equation. You get a differential equation for $y$.
4. Solve it. There are two unknown constants.
5. Find the constants from the two ends.

## Worked example 1: the shortest way
<!-- bite: 7485af29-1e37-403a-ab03-ca6b404873d9 -->

Which curve from $(0, 1)$ to $(4, 3)$ is the shortest? Everybody knows the answer. Let us see if the equation knows it too.

A small step has the length $\sqrt{1 + y'^2}\,dx$, so $F = \sqrt{1 + y'^2}$. There is no $y$ in it, so $\partial F/\partial y = 0$.

**What we know:** $F = \sqrt{1 + y'^2}$, $y(0) = 1$, $y(4) = 3$. **What we want:** $y = ?$

$$\begin{aligned}
\frac{\partial F}{\partial y} - \frac{d}{dx}\left(\frac{\partial F}{\partial y'}\right) &= 0 &&\text{put the derivatives in} \\
0 - \frac{d}{dx}\left(\frac{y'}{\sqrt{1 + y'^2}}\right) &= 0 &&\text{integrate} \\
\frac{y'}{\sqrt{1 + y'^2}} &= \text{constant} &&\text{so the slope itself never changes} \\
y' &= m &&\text{integrate} \\
y &= mx + c
\end{aligned}$$

A straight line, thank God. The first end gives $c = 1$. The second gives $4m + 1 = 3$, so $m = 0.5$:

$$y = \mathbf{0.5x + 1}$$

Its length is $\sqrt{4^2 + 2^2} = 4.47$.

## Worked example 2: a price that grows
<!-- bite: 7d4017a1-309c-40cc-93ff-bb5ddc17452d -->

Make $J = \int_0^1 (y'^2 + 12xy)\,dx$ as small as possible, with $y(0) = 0$ and $y(1) = 1$.

**What we know:** $F = y'^2 + 12xy$, so $\partial F/\partial y = 12x$ and $\partial F/\partial y' = 2y'$. **What we want:** $y = ?$

$$\begin{aligned}
\frac{\partial F}{\partial y} - \frac{d}{dx}\left(\frac{\partial F}{\partial y'}\right) &= 0 &&\text{put the derivatives in} \\
12x - \frac{d}{dx}(2y') &= 0 &&\text{differentiate} \\
12x - 2y'' &= 0 &&\text{add } 2y'' \text{ to both sides} \\
12x &= 2y'' &&\text{divide both sides by 2} \\
6x &= y'' &&\text{integrate} \\
3x^2 + A &= y' &&\text{integrate again} \\
x^3 + Ax + B &= y
\end{aligned}$$

$y(0) = 0$ gives $B = 0$. $y(1) = 1$ gives $1 + A = 1$, so $A = 0$. The path is

$$y = \mathbf{x^3}$$

## Worked example 2 continued: is it really better?
<!-- bite: 4d8c378e-b707-42c7-bc28-c3e996df314f -->

**What we know:** $y = x^3$, so $y' = 3x^2$. **What we want:** $J = ?$

$$\begin{aligned}
J &= \int_0^1 (y'^2 + 12xy)\,dx &&\text{put the path in} \\
J &= \int_0^1 (9x^4 + 12x^4)\,dx &&\text{add} \\
J &= \int_0^1 21x^4\,dx &&\text{integrate} \\
J &= \frac{21}{5} &&\text{divide} \\
J &= \mathbf{4.2}
\end{aligned}$$

The straight line $y = x$ looks shorter. Its slope is 1:

$$\begin{aligned}
J &= \int_0^1 (y'^2 + 12xy)\,dx &&\text{put the line in} \\
J &= \int_0^1 (1 + 12x^2)\,dx &&\text{integrate} \\
J &= 1 + 4 &&\text{add} \\
J &= \mathbf{5}
\end{aligned}$$

So the lazy curve wins: height is expensive when $x$ is large, and it stays low as long as it can.

![Three paths from (0, 0) to (1, 1). The straight line costs 5, the square of x costs 4.33, and the cube of x costs 4.2, the least.](../../images/cv-paths.svg)

**Your turn.** What does $y = x^2$ cost?

<details><summary>Check</summary>

$y' = 2x$, so $F = 4x^2 + 12x^3$. The integral is $\dfrac{4}{3} + 3 = \mathbf{4.33}$. Better than the line, but not as good as $x^3$.

</details>

## The short form, when there is no x
<!-- bite: 093b0952-0390-43ca-9c17-fdae0f3e7e2d -->

Often the price doesn't care **where** you are, only how high and how steep. Then $x$ doesn't appear in $F$ by itself, and there is a shortcut that saves you one integration:

$$F - y'\,\frac{\partial F}{\partial y'} = C$$

It is called the **Beltrami identity**, and $C$ is a constant.

Why is it true? Differentiate the left side with respect to $x$. When $F$ has no $x$ of its own, all the pieces cancel by the Euler–Lagrange equation, and what doesn't change is a constant.

- The full equation has $y''$ in it. The short form has only $y'$.
- Look for the missing $x$ **before** you begin. In control and mechanics the letter is $t$, and the shortcut is the same.

## Worked example 3: pay for height and for steepness
<!-- bite: 795222c9-0578-4656-890e-40865a026c6b -->

Make $J = \int_0^1 (y'^2 + y^2)\,dx$ small, with $y(0) = 0$ and $y(1) = 2$.

**What we know:** $F = y'^2 + y^2$, so $\partial F/\partial y' = 2y'$. There is no $x$ in $F$. **What we want:** $y = ?$

$$\begin{aligned}
F - y'\frac{\partial F}{\partial y'} &= C &&\text{put the derivative in} \\
y'^2 + y^2 - y' \times 2y' &= C &&\text{multiply} \\
y'^2 + y^2 - 2y'^2 &= C &&\text{put the like terms together} \\
y^2 - y'^2 &= C
\end{aligned}$$

At $x = 0$ the height is 0, so $C = -y'(0)^2$, which is negative. Call it $-c^2$. Then $y'^2 = y^2 + c^2$, and the curve that does this is $y = c\sinh x$, because $\cosh^2 x = \sinh^2 x + 1$.

$$\begin{aligned}
y(1) &= c \sinh 1 &&\text{put the values in} \\
2 &= c \times 1.1752 &&\text{divide both sides by 1.1752} \\
\mathbf{1.702} &= c
\end{aligned}$$

So $y = 1.702 \sinh x$. It costs 5.25. The straight line $y = 2x$ costs $4 + \dfrac{4}{3} = 5.33$.

![The best path, 1.702 sinh x, sags a little below the straight line from (0, 0) to (1, 2).](../../images/cv-sinh.svg)

## Machines follow it too
<!-- bite: 00dbb95d-b2ba-4eda-8b05-71af23e76345 -->

Here is a beautiful thing. A swinging mass doesn't know any calculus, but its motion makes an integral stationary, which means that a tiny push of the path changes nothing. The integrand is

$$L = T - V$$

- $T$ is the energy of motion, $V$ is the stored energy, both in joules (J).
- $L$ is called the **Lagrangian**, and the variable is now the time $t$. A dot means "per second", so $\dot q$ is the speed.

$$\frac{\partial L}{\partial q} - \frac{d}{dt}\left(\frac{\partial L}{\partial \dot q}\right) = 0$$

This is the same equation in other clothes. Robots with six joints are worked out like this, because you add up energies and never have to draw a force.

## Worked example 4: a mass on a spring
<!-- bite: 2e9ac2db-e5b2-4c71-b52a-19b0d2e985ce -->

**What we know:** $m = 2$ kg, $k = 18$ N/m, $T = \dfrac{1}{2}m\dot q^2$, $V = \dfrac{1}{2}kq^2$. **What we want:** the equation of motion $= ?$, and the time of one swing $= ?$

$$\begin{aligned}
\frac{\partial L}{\partial q} - \frac{d}{dt}\left(\frac{\partial L}{\partial \dot q}\right) &= 0 &&\text{put the derivatives in} \\
-kq - \frac{d}{dt}(m\dot q) &= 0 &&\text{differentiate} \\
-kq - m\ddot q &= 0 &&\text{change every sign} \\
m\ddot q + kq &= 0
\end{aligned}$$

That is Newton's law for a spring. Its swings have the angular speed

$$\begin{aligned}
\omega &= \sqrt{\dfrac{k}{m}} &&\text{put the values in} \\
\omega &= \sqrt{\dfrac{18}{2}} &&\text{divide} \\
\omega &= \sqrt{9} &&\text{take the root} \\
\omega &= \mathbf{3 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
\text{time} &= \dfrac{2\pi}{\omega} &&\text{put the value in} \\
\text{time} &= \dfrac{2\pi}{3} &&\text{multiply on top} \\
\text{time} &= \dfrac{6.283}{3} &&\text{divide} \\
\text{time} &= \mathbf{2.09 \text{ s}}
\end{aligned}$$

## Common pitfalls
<!-- bite: 7092c37a-3eda-442c-961b-03a076846974 -->

1. **Mixing up the derivatives.** In $\partial F/\partial y'$ you treat $y'$ as a letter. Only $d/dx$ makes it move.
2. **Forgetting the $d/dx$.** The equation isn't $\partial F/\partial y = \partial F/\partial y'$.
3. **Using the short form when $x$ is in $F$.** In worked example 2 it would give nonsense.
4. **Stopping before the constants.** The two ends are part of the question.
5. **Believing that it is always the least.** The equation finds where nothing changes for a tiny push. It could be a largest one. Compare with one easy path, as we did.

## Check your understanding
<!-- bite: 9147c97a-cb05-4c5b-9195-8d695ea097d6 -->

1. <!-- q: mcq id="3528cd3a" -->
   Which of these is a functional?

   - [ ] The square of a number
   - [x] The length of a road, worked out from its whole shape
   - [ ] The slope of a line at one point

   <details><summary>Answer</summary>

   The length. It takes in a whole curve and gives back one number.

   </details>

2. <!-- q: mcq id="d4800380" -->
   For $F = y'^2 + 5y$, what is $\partial F/\partial y'$?

   - [x] $2y'$
   - [ ] $2y' + 5$
   - [ ] $2y''$

   <details><summary>Answer</summary>

   $2y'$. The letter $y$ counts as a plain number here, so $5y$ gives nothing.

   </details>

3. <!-- q: mcq id="91b205ba" -->
   For which integrand may you use the short form?

   - [ ] $F = y'^2 + xy$
   - [x] $F = y'^2 + y^3$
   - [ ] $F = x^2y'^2$

   <details><summary>Answer</summary>

   $y'^2 + y^3$, because $x$ doesn't appear in it by itself.

   </details>

4. <!-- q: gap id="1f503ed7" answers="Lagrangian" -->
   In mechanics, $T - V$ is called the ___.

   <details><summary>Answer</summary>

   Lagrangian.

   </details>

5. <!-- q: open id="42cebb1f" -->
   In the proof, why must the push $\eta$ be zero at both ends?

   <details><summary>Answer</summary>

   Because the ends of the path are fixed by the question. A push that moved an end would give a path that isn't allowed. It also makes the end terms vanish when we integrate by parts.

   </details>

## Check your understanding: worked problems
<!-- bite: 56a3f9f5-e769-4254-8f4d-01ca5d36863e -->

1. <!-- q: exact id="986eb793" answer="0.25" -->
   Make $\int_0^1 (y'^2 + 24xy)\,dx$ small, with $y(0) = 0$ and $y(1) = 2$. What is $y(0.5)$?

   <details><summary>Answer</summary>

   **What we know:** $\partial F/\partial y = 24x$, $\partial F/\partial y' = 2y'$. **What we want:** $y(0.5) = ?$

   $$\begin{aligned}
   24x - \frac{d}{dx}(2y') &= 0 &&\text{differentiate} \\
   24x - 2y'' &= 0 &&\text{add } 2y'' \text{ to both sides} \\
   24x &= 2y'' &&\text{divide both sides by 2} \\
   12x &= y'' &&\text{integrate twice} \\
   2x^3 + Ax + B &= y
   \end{aligned}$$

   $y(0) = 0$ gives $B = 0$, and $y(1) = 2$ gives $A = 0$. So the path is $y = 2x^3$.

   $$\begin{aligned}
   y(x) &= 2x^3 &&\text{put 0.5 in} \\
   y(0.5) &= 2 \times 0.5^3 &&\text{take the power} \\
   y(0.5) &= 2 \times 0.125 &&\text{multiply} \\
   y(0.5) &= \mathbf{0.25}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="92115a75" answer="-0.25" -->
   Make $\int_0^1 (y'^2 + 4y)\,dx$ small, with $y(0) = 0$ and $y(1) = 0$. What is $y(0.5)$?

   <details><summary>Answer</summary>

   **What we know:** $\partial F/\partial y = 4$, $\partial F/\partial y' = 2y'$. **What we want:** $y(0.5) = ?$

   $$\begin{aligned}
   4 - \frac{d}{dx}(2y') &= 0 &&\text{differentiate} \\
   4 - 2y'' &= 0 &&\text{add } 2y'' \text{ to both sides} \\
   4 &= 2y'' &&\text{divide both sides by 2} \\
   2 &= y'' &&\text{integrate twice} \\
   x^2 + Ax + B &= y
   \end{aligned}$$

   $y(0) = 0$ gives $B = 0$, and $y(1) = 0$ gives $A = -1$. So the path is $y = x^2 - x$.

   $$\begin{aligned}
   y(x) &= x^2 - x &&\text{put 0.5 in} \\
   y(0.5) &= 0.5^2 - 0.5 &&\text{square} \\
   y(0.5) &= 0.25 - 0.5 &&\text{subtract} \\
   y(0.5) &= \mathbf{-0.25}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c84bf20a" answer="4" -->
   A mass of 0.5 kg hangs on a spring with $k = 8$ N/m. With what angular speed does it swing, in rad/s?

   <details><summary>Answer</summary>

   **What we know:** $m = 0.5$ kg, $k = 8$ N/m. **What we want:** $\omega = ?$

   $$\begin{aligned}
   \omega &= \sqrt{\dfrac{k}{m}} &&\text{put the values in} \\
   \omega &= \sqrt{\dfrac{8}{0.5}} &&\text{divide} \\
   \omega &= \sqrt{16} &&\text{take the root} \\
   \omega &= \mathbf{4 \text{ rad/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="e033d167" answer="6.71" sigfigs="3" -->
   How long is the shortest curve from $(0, 2)$ to $(3, 8)$?

   <details><summary>Answer</summary>

   **What we know:** a straight line, 3 across and 6 up. **What we want:** length $= ?$

   $$\begin{aligned}
   \text{length} &= \sqrt{\text{across}^2 + \text{up}^2} &&\text{put the values in} \\
   \text{length} &= \sqrt{3^2 + 6^2} &&\text{square the 3} \\
   \text{length} &= \sqrt{9 + 6^2} &&\text{square the 6} \\
   \text{length} &= \sqrt{9 + 36} &&\text{add} \\
   \text{length} &= \sqrt{45} &&\text{take the root} \\
   \text{length} &= \mathbf{6.71}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: e1110e12-a478-4287-a7f5-427f741836df -->

1. <!-- card: id="16fcd413" --> What does the calculus of variations look for?

   <details><summary>Answer</summary>

   The function that makes an integral as small or as large as possible.

   </details>

2. <!-- card: id="de70a445" --> Write the Euler–Lagrange equation in words.

   <details><summary>Answer</summary>

   The derivative of F by y, minus the rate of change of the derivative of F by y-prime, is zero.

   </details>

3. <!-- card: id="5736df1b" --> When may you use the Beltrami identity, and what does it say?

   <details><summary>Answer</summary>

   When x doesn't appear in F by itself. Then F minus y-prime times the derivative of F by y-prime is constant.

   </details>

4. <!-- card: id="11febc39" --> What is the Lagrangian of a machine?

   <details><summary>Answer</summary>

   Its energy of motion minus its stored energy.

   </details>

## Practice — independent task
<!-- bite: 43843791-2daa-4d10-874c-7eeb2f424eac -->

Find the path that makes $\int_0^2 (y'^2 + 6y)\,dx$ small, with $y(0) = 0$ and $y(2) = 4$.

1. Solve it with the full equation.
2. Work out $J$ for your path, and for the straight line $y = 2x$.
3. Choose a third path of your own through the same two ends, and work out its $J$.
4. Draw all three.

**Done when:** your path has the smallest $J$ of the three, and you can say in one sentence why it sags.

## Before moving on
<!-- bite: 7117bfcf-f2a9-4ce7-b113-0d8bd0c581fb -->

You are done when you can, with the lesson closed:

- [ ] Say what a functional is.
- [ ] Write the Euler–Lagrange equation from memory.
- [ ] Solve one problem from $F$ to the constants.
- [ ] Say when the short form is allowed.

You can now find a best path. When a problem has several numbers to choose instead of a path, you need a test that tells a valley from a hill. **Next:** [[mathematics/06-calculus/04-calculus-3/09-principal-minors-and-the-hessian|Principal Minors and the Hessian]].

## Related
<!-- bite: 97da54d4-8843-462d-a2eb-701da791ff54 -->

- [[control-theory/76-optimal-control-7|Optimal Control 7]]: the same equation, when the path must also obey a machine
- [[mathematics/06-calculus/04-calculus-3/03-optimization|Optimisation]]: finding the best point

## About this lesson
<!-- bite: 5cc8e321-a22d-408e-9ec2-654fbf934750 -->

**Level:** Advanced. **Covers:** functionals, the idea of the proof, the Euler–Lagrange equation, the Beltrami identity, and the Lagrangian of a machine, with four worked examples. Planned from the GEG 311 outline, and used by LAG-SSG 552 and LAG-SSG 457 in the [[unilag-ccmas-systems-engineering/index|UNILAG CCMAS Systems Engineering]] guide. Every number is checked, and every picture drawn, by `scripts/diagrams/calculus_of_variations.py`.
