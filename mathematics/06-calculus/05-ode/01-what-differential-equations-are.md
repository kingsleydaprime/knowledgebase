---
id: aae2143b-3432-4241-9a89-c74885c2faa4
---

# What Differential Equations Are

**A differential equation tells you how fast something is changing, and your job is to find the thing itself.**

## Before you start
<!-- bite: 6d3dca26-474d-4aa3-81b4-ac84a98b7030 -->

- You know that a derivative is a rate of change, such as speed: [[mathematics/06-calculus/02-calculus-1/06-defining-derivative/01-definition|Defining the Derivative]].
- You can differentiate $x^n$ and $e^{ax}$: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You know that integrating undoes differentiating: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**After this lesson you will be able to:**

1. Say what a differential equation is, and what counts as a solution.
2. Check whether a function solves a given equation.
3. Find the one solution that starts from a given place.
4. Name the order and the degree of an equation, and say whether it is linear.

## What a differential equation is
<!-- bite: 7d0af895-2e09-454f-a1b4-a9c21f3ded0a -->

The water tank behind your house is filling from a borehole. You climb up and look: 50 litres. The pump brings 20 litres every minute. Nobody has told you how much water there will be at 4 o'clock. You only know **how fast it is changing**. But that is enough, and you would work it out without stress.

If $y$ is the water in litres and $t$ is the time in minutes, what you know is

$$\dfrac{dy}{dt} = 20$$

That is a differential equation. You wrote one before you knew its name.

> **A differential equation is an equation that contains an unknown function and one or more of its derivatives.**

Big grammar, small matter. Take it piece by piece:

1. **Unknown function**: the thing you are looking for. It isn't one number like the $x$ in $2x = 6$. It is a whole rule, "the water at every minute".
2. **Derivative**: how fast that thing changes.
3. **Equation**: the two are tied together by an equals sign.

![A tank with 50 litres in it and a pipe that brings 20 litres a minute, beside a straight line that climbs from 50.](../../images/ode-tank.svg)

## Think of it like this
<!-- bite: c9c1ddf7-d108-4396-84ea-b20f5f9732fe -->

Your friend is driving from Lagos to Ibadan and calls you. "Where are you?" The network is bad, and you only hear the speed: "I'm doing 80!" Every few minutes you hear another speed, and never a place.

Can you still find them on the map? Yes, if you know two things: the speed at every moment, and **where they started**. The speed is the differential equation. The starting place picks out the one journey that is theirs.

Where it stops matching: your friend's speed is whatever they like. In most differential equations the speed depends on **the thing itself**. Hot tea cools quickly because it is hot, and slows down as it gets cooler. That is what makes these equations interesting.

## Terms used in differential equations
<!-- bite: c42bf41c-9b1a-4679-a19d-e62127fb9fee -->

1. **Independent variable**: This is what you move along, usually the time $t$ or a distance $x$.
2. **Dependent variable**: This is the thing that changes with it, usually $y$. It is the unknown function.
3. **Ordinary differential equation (ODE)**: This is a differential equation with only one independent variable. All the lessons in this section are about ODEs.
4. **Partial differential equation (PDE)**: This is one with two or more, such as the heat at each place **and** each time.
5. **Solution**: This is a function that makes the equation true for every value of $x$ in its range.
6. **Initial condition**: This is the starting value, such as "50 litres at time 0". We write it $y(0) = 50$.

## Four ways to write one derivative
<!-- bite: c2caffa5-9281-4751-b355-b2cedc9c4437 -->

Books don't agree on how to write a derivative. All of these say "how fast $y$ changes":

| You see | You read | Used when |
| :--- | :--- | :--- |
| $\dfrac{dy}{dx}$ | "dee y by dee x" | you want to see both letters |
| $y'$ | "y prime" | you want to write quickly |
| $\dot y$ | "y dot" | the change is with time |
| $\dfrac{d^2y}{dx^2}$, $y''$, $\ddot y$ | the same, twice | the rate of the rate |

The last row is the **second derivative**. If $y$ is where a car is, $\dot y$ is its speed, and $\ddot y$ is how quickly the speed changes, which is its acceleration.

![Three curves under each other for one car: its place, its speed below it, and its acceleration below that.](../../images/ode-notation.svg)

## How do you know it is a solution?
<!-- bite: 9be3c3b6-bcd1-4115-ad00-8c7437446403 -->

You don't need to know where a solution came from in order to check it. It is like checking $x = 3$ in $2x = 6$: put it in, and see whether the two sides agree. Here there is one more step, because the equation also wants the derivative.

1. Take the function that somebody gives you.
2. Differentiate it as many times as the equation asks.
3. Put it into the left side. Put it into the right side.
4. If the two sides are the same **for every** $x$, it is a solution.

"For every $x$" matters. If they agree at one place only, that is an accident.

![A flow of four boxes: take the function, differentiate it, put it in both sides, compare them.](../../images/ode-check.svg)

## Worked example 1: a function that works
<!-- bite: 238fcfb5-8589-42b5-9bc7-017d8e0786ee -->

Is $y = 5e^{-2x}$ a solution of $\dfrac{dy}{dx} = -2y$?

**What we know:** $y = 5e^{-2x}$. **What we want:** $\dfrac{dy}{dx} = ?$ and $-2y = ?$

The left side:

$$\begin{aligned}
y &= 5e^{-2x} &&\text{differentiate: the } -2 \text{ comes down} \\
\dfrac{dy}{dx} &= 5 \times (-2)e^{-2x} &&\text{multiply} \\
\dfrac{dy}{dx} &= \mathbf{-10e^{-2x}}
\end{aligned}$$

The right side:

$$\begin{aligned}
-2y &= -2 \times y &&\text{put } y \text{ in} \\
-2y &= -2 \times 5e^{-2x} &&\text{multiply} \\
-2y &= \mathbf{-10e^{-2x}}
\end{aligned}$$

The two sides are the same, so **yes, it is a solution**. In words, this curve always falls at twice its own height.

![The curve 5 e to the minus 2x. At a height of 5 its slope is minus 10, and at a height of 2.5 its slope is minus 5.](../../images/ode-ex1.svg)

## Worked example 2: a function that doesn't
<!-- bite: 63fc0000-058d-4163-9fdf-c79fe692cdfe -->

Is $y = x^2$ a solution of $x\dfrac{dy}{dx} = 3y$?

**What we know:** $y = x^2$. **What we want:** $x\dfrac{dy}{dx} = ?$ and $3y = ?$

The left side needs the derivative first:

$$\begin{aligned}
y &= x^2 &&\text{differentiate} \\
\dfrac{dy}{dx} &= 2x &&\text{multiply both sides by } x \\
x\dfrac{dy}{dx} &= x \times 2x &&\text{multiply} \\
x\dfrac{dy}{dx} &= \mathbf{2x^2}
\end{aligned}$$

The right side:

$$\begin{aligned}
3y &= 3 \times y &&\text{put } y \text{ in} \\
3y &= \mathbf{3x^2}
\end{aligned}$$

$2x^2$ and $3x^2$ are equal at $x = 0$ and nowhere else. So **no, it is not a solution**.

**Your turn.** Try $y = x^3$ in the same equation.

<details><summary>Check</summary>

**What we know:** $y = x^3$. **What we want:** $x\dfrac{dy}{dx} = ?$ and $3y = ?$

$$\begin{aligned}
y &= x^3 &&\text{differentiate} \\
\dfrac{dy}{dx} &= 3x^2 &&\text{multiply both sides by } x \\
x\dfrac{dy}{dx} &= x \times 3x^2 &&\text{multiply} \\
x\dfrac{dy}{dx} &= \mathbf{3x^3}
\end{aligned}$$

And $3y$ is $3x^3$ too. Yes, it is a solution.

</details>

![Two curves, 2 x squared and 3 x squared, which touch at zero and then move apart.](../../images/ode-ex2.svg)

## One equation, many solutions
<!-- bite: 9bdd99d1-932a-4c0f-b1e0-d599a10ce45c -->

Go back to the tank. "20 litres every minute" is true for a tank that started empty. It is also true for one that started with 50 litres, or with 200. So one differential equation has a whole **family** of solutions:

$$y = 20t + C$$

$C$ is any number you like. It comes in when you integrate, and it stands for the one thing that the rate can't tell you: where you started.

> **The general solution of a differential equation is the family of all its solutions, written with arbitrary constants. A particular solution is the one member of the family that satisfies the given conditions.**

"Arbitrary" only means "you may choose it". Everybody in the family has the same rate, and the starting value picks out one of them.

![Four parallel lines with the same slope of 20, starting from 0, 50, 100 and 150. The one from 50 is thick.](../../images/ode-family.svg)

## Worked example 3: finding your own curve
<!-- bite: 9baef4c8-0232-4f3b-b836-a6a7098266b2 -->

Find the solution of $\dfrac{dy}{dx} = 6x$ that passes through $y = 5$ at $x = 1$.

There is no $y$ on the right side, so we only need to integrate.

**What we know:** $\dfrac{dy}{dx} = 6x$, and $y = 5$ when $x = 1$. **What we want:** $C = ?$, and $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= 6x &&\text{integrate both sides} \\
y &= \dfrac{6x^2}{2} + C &&\text{divide} \\
y &= 3x^2 + C
\end{aligned}$$

That is the general solution. Now use the starting place:

$$\begin{aligned}
y &= 3x^2 + C &&\text{put } x = 1 \text{ and } y = 5 \text{ in} \\
5 &= 3 \times 1^2 + C &&\text{square} \\
5 &= 3 \times 1 + C &&\text{multiply} \\
5 &= 3 + C &&\text{take 3 from both sides} \\
\mathbf{2} &= C
\end{aligned}$$

So the particular solution is $\mathbf{y = 3x^2 + 2}$.

![A family of parabolas. The one that passes through the point 1, 5 is thick, and it crosses the y axis at 2.](../../images/ode-ex3.svg)

## The order of an equation
<!-- bite: 837e610f-7bd2-4a4b-a233-fd25b3829c56 -->

Doctors sort patients before they treat them, and we do the same with equations, because each kind has its own medicine. The first question is: how many times was $y$ differentiated?

> **The order of a differential equation is the order of the highest derivative in it.**

- $\dfrac{dy}{dx} = 6x$ has only a first derivative. It is **first order**.
- $\dfrac{d^2y}{dx^2} + 4y = 0$ has a second derivative. It is **second order**.

The order also tells you how many constants to expect. A first-order equation needs one starting value. A second-order equation needs two, because you integrate twice. For a thrown ball they are where it starts and how fast it leaves your hand.

![Two balls that leave the same hand with different speeds follow two different paths.](../../images/ode-order.svg)

## The degree of an equation
<!-- bite: 5e497690-9773-48ea-98eb-691790448e7b -->

The second question is about powers.

> **The degree of a differential equation is the power of its highest derivative, after the equation has been cleared of roots and fractions in the derivatives.**

1. Find the highest derivative. **Forget all the others.**
2. If any derivative is under a root, or below a fraction line, remove that first.
3. Read off its power.

In $\left(\dfrac{d^2y}{dx^2}\right)^3 + \left(\dfrac{dy}{dx}\right)^5 = x$ the highest derivative is the second one, and its power is 3. So the order is 2 and the degree is 3. The 5 is shouting, but nobody asked it: it stands on a lower derivative.

![The equation with its second derivative cubed. The 2 is marked order, the 3 is marked degree, and the 5 is crossed out.](../../images/ode-degree.svg)

## Worked example 4: a root in the way
<!-- bite: 11e346db-8246-4dc3-9d1e-156ffbf05ab3 -->

Find the order and the degree of $\dfrac{d^2y}{dx^2} = \sqrt{1 + \dfrac{dy}{dx}}$.

**What we know:** the equation; it has a derivative under a root. **What we want:** $\text{order} = ?$, $\text{degree} = ?$

The highest derivative is $\dfrac{d^2y}{dx^2}$, so the order is 2. For the degree we must first clear the root:

$$\begin{aligned}
\dfrac{d^2y}{dx^2} &= \sqrt{1 + \dfrac{dy}{dx}} &&\text{square both sides} \\
\left(\dfrac{d^2y}{dx^2}\right)^2 &= 1 + \dfrac{dy}{dx}
\end{aligned}$$

Now the highest derivative has the power 2. So the **order is 2** and the **degree is 2**.

If you had answered "degree 1" before you squared, the examiner would be smiling at you, and not in a good way.

![Before: the second derivative equals a square root. After squaring: the second derivative has a power of 2.](../../images/ode-ex4.svg)

## Linear or not?
<!-- bite: 33a43867-411d-45c5-b593-5850a9e49a26 -->

This is the question that matters most, because linear equations can nearly always be solved, and the others often can't.

> **A differential equation is linear if the unknown function and all its derivatives appear only to the first power, are not multiplied together, and are not inside any other function.**

Look only at $y$ and its derivatives. The $x$ can do whatever it wants. These things **break** linearity:

1. A power: $y^2$ or $(y')^3$.
2. Two of them multiplied: $y\,y'$.
3. One of them inside a function: $\sin y$, $e^y$, $\sqrt{y}$, $\dfrac{1}{y}$.

These don't: $x^2y$, $y\sin x$, $e^x y'$. There the wild part belongs to $x$.

Why "linear"? Double a solution of $y' = 3y$ and it is still a solution. Add two solutions, and the sum is one too. Straight and simple, like a line.

![Two lists. Fine: x squared times y, y times sine x, e to the x times y prime. Not linear: y squared, y times y prime, sine of y.](../../images/ode-linear.svg)

## Worked example 5: sorting five equations
<!-- bite: 32e3161f-6f82-408c-94d2-fa9937faa45f -->

**What we know:** the five equations below. **What we want:** order $= ?$, degree $= ?$, linear $= ?$

| Equation | Highest derivative | Order | Degree | Linear? |
| :--- | :--- | :---: | :---: | :--- |
| $y' + 3y = x^2$ | $y'$ | 1 | 1 | **Yes.** The square is on $x$. |
| $y' = y^2$ | $y'$ | 1 | 1 | **No.** $y$ is squared. |
| $y'' + 5y' + 6y = \sin x$ | $y''$ | 2 | 1 | **Yes.** The sine holds only $x$. |
| $y'' + \sin y = 0$ | $y''$ | 2 | 1 | **No.** $y$ is inside the sine. |
| $(y')^2 + y = x$ | $y'$ | 1 | 2 | **No.** $y'$ is squared. |

Look at the second row again. Its degree is 1 and it is still not linear. The degree only looks at the highest derivative, but linearity looks at **every** $y$ in the house.

The fourth row is a swinging pendulum. For small swings $\sin y$ is nearly $y$, and then the equation becomes linear. That is why physics lessons always say "for small angles".

![The curves of sine y and of y lie on each other near zero and part after about half a radian.](../../images/ode-ex5.svg)

## Classifying on one page
<!-- bite: 3bd9646d-5bcb-49d9-8f81-90a9b70b7524 -->

1. **Ordinary or partial?** One independent variable: ordinary.
2. **Order:** the highest derivative. It is also the number of constants.
3. **Degree:** clear roots and fractions first, then read the power of the highest derivative.
4. **Linear?** No powers of $y$, no $y$ multiplied by $y$, no $y$ inside a function.
5. **If it is linear, is the right side zero?** Put every term with $y$ on the left. If 0 is left on the right, the equation is called **homogeneous**, and the system is left alone. If not, it is **non-homogeneous**, and something from outside is pushing it.

**Traps:**

- $y' = \dfrac{x}{y}$ is not linear, because it hides $\dfrac1y$.
- A squared $x$ breaks nothing.
- A big power on a small derivative isn't the degree.

![A path of four questions: one variable or more, the highest derivative, its power, and whether y stands alone.](../../images/ode-classify.svg)

## Worked example 6: from the family to the equation
<!-- bite: 6b512773-a2f5-47ce-9509-79509369786a -->

You can also go backwards. Somebody gives you the family $y = Cx^2$, and you find the one equation that they all obey. The trick is to get rid of $C$.

**What we know:** $y = Cx^2$. **What we want:** an equation without $C$, so $\dfrac{dy}{dx} = ?$

$$\begin{aligned}
y &= Cx^2 &&\text{divide both sides by } x^2 \\
\dfrac{y}{x^2} &= C
\end{aligned}$$

$$\begin{aligned}
y &= Cx^2 &&\text{differentiate} \\
\dfrac{dy}{dx} &= 2Cx &&\text{put } C = \dfrac{y}{x^2} \text{ in} \\
\dfrac{dy}{dx} &= 2 \times \dfrac{y}{x^2} \times x &&\text{cancel one } x \\
\dfrac{dy}{dx} &= \mathbf{\dfrac{2y}{x}}
\end{aligned}$$

One constant went away, and one derivative came in. With two constants you would differentiate twice.

![A family of parabolas through zero. At the point 1, 2 on one of them the slope is 4.](../../images/ode-ex6.svg)

## Common pitfalls
<!-- bite: 5e458575-5c7e-4c96-ba21-4ff574558874 -->

1. **Forgetting $+\,C$.** Without it you have one solution, and it is probably not yours.
2. **Adding $C$ at the end.** It comes in at the moment you integrate. Later is too late, as you will see in the next lesson.
3. **Reading the degree before clearing the root.**
4. **Thinking that $x^2$ makes an equation non-linear.** Only $y$ can do that.
5. **Checking a solution at one point.** It must work for every $x$.

## Check your understanding
<!-- bite: 6bf4cd53-12b7-431e-bc7a-44bf77eb4ee8 -->

1. <!-- q: mcq id="22d6a036" -->
   What does it mean to solve a differential equation?

   - [ ] To find the number $x$ that makes it true
   - [x] To find the function $y$ that makes it true for every $x$
   - [ ] To find the derivative of $y$ at one point

   <details><summary>Answer</summary>

   To find the function. The unknown is a whole rule, not one number.

   </details>

2. <!-- q: gap id="e407ed1d" answers="general;particular" -->
   A family of solutions with a constant $C$ in it is the ___ solution. The one member that starts from the given place is the ___ solution.

   <details><summary>Answer</summary>

   General, particular.

   </details>

3. <!-- q: mcq id="cfa844e8" -->
   Which of these equations are linear? Choose all that apply.

   - [x] $y' + x^3y = 1$
   - [ ] $y\,y' = x$
   - [x] $y'' + 9y = e^x$
   - [ ] $y' = \cos y$

   <details><summary>Answer</summary>

   The first and the third. In the second, $y$ is multiplied by $y'$. In the fourth, $y$ is inside a cosine.

   </details>

4. <!-- q: open id="83e8b2cf" -->
   Why does a second-order equation need two starting values?

   <details><summary>Answer</summary>

   To get back from the second derivative to $y$ you integrate twice, and each time brings in one unknown constant. Two constants need two facts. For a thrown ball these are its starting place and its starting speed.

   </details>

## Check your understanding: worked problems
<!-- bite: 91ecce61-5899-4c7e-939f-63ce2fc21019 -->

1. <!-- q: exact id="4cdd37d7" answer="3" -->
   What is the order of $\left(\dfrac{d^3y}{dx^3}\right)^2 + \left(\dfrac{dy}{dx}\right)^4 = y$?

   <details><summary>Answer</summary>

   The highest derivative is the third one, so the order is **3**.

   </details>

2. <!-- q: exact id="24668fb0" answer="3" -->
   What is the degree of $\left(\dfrac{d^2y}{dx^2}\right)^3 + 7\left(\dfrac{dy}{dx}\right)^4 + y = 0$?

   <details><summary>Answer</summary>

   The highest derivative is the second one, and its power is **3**. The power 4 is on a lower derivative.

   </details>

3. <!-- q: exact id="66fab876" answer="19" -->
   $\dfrac{dy}{dx} = 4x$, and $y = 3$ when $x = 1$. Find $y$ when $x = 3$.

   <details><summary>Answer</summary>

   **What we know:** $\dfrac{dy}{dx} = 4x$, $y = 3$ when $x = 1$. **What we want:** $C = ?$, then $y = ?$

   $$\begin{aligned}
   \dfrac{dy}{dx} &= 4x &&\text{integrate both sides} \\
   y &= \dfrac{4x^2}{2} + C &&\text{divide} \\
   y &= 2x^2 + C &&\text{put } x = 1 \text{ and } y = 3 \text{ in} \\
   3 &= 2 \times 1 + C &&\text{multiply} \\
   3 &= 2 + C &&\text{take 2 from both sides} \\
   1 &= C
   \end{aligned}$$

   $$\begin{aligned}
   y &= 2x^2 + 1 &&\text{put } x = 3 \text{ in} \\
   y &= 2 \times 3^2 + 1 &&\text{square} \\
   y &= 2 \times 9 + 1 &&\text{multiply} \\
   y &= 18 + 1 &&\text{add} \\
   y &= \mathbf{19}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="2ed25b79" answer="-4" -->
   The function $y = 7e^{kx}$ solves $\dfrac{dy}{dx} = -4y$. What is $k$?

   <details><summary>Answer</summary>

   **What we know:** $y = 7e^{kx}$, $\dfrac{dy}{dx} = -4y$. **What we want:** $k = ?$

   $$\begin{aligned}
   y &= 7e^{kx} &&\text{differentiate: the } k \text{ comes down} \\
   \dfrac{dy}{dx} &= k \times 7e^{kx} &&\text{write } y \text{ for } 7e^{kx} \\
   \dfrac{dy}{dx} &= ky &&\text{put } \dfrac{dy}{dx} = -4y \text{ in} \\
   -4y &= ky &&\text{divide both sides by } y \\
   \mathbf{-4} &= k
   \end{aligned}$$

   </details>

5. <!-- q: mcq id="f11f3678" -->
   Which equation does every curve in the family $y = Cx^3$ obey?

   - [ ] $y' = 3x^2$
   - [x] $y' = \dfrac{3y}{x}$
   - [ ] $y' = \dfrac{y}{3x}$

   <details><summary>Answer</summary>

   **What we know:** $y = Cx^3$, so $C = \dfrac{y}{x^3}$. **What we want:** $\dfrac{dy}{dx} = ?$

   $$\begin{aligned}
   y &= Cx^3 &&\text{differentiate} \\
   \dfrac{dy}{dx} &= 3Cx^2 &&\text{put } C = \dfrac{y}{x^3} \text{ in} \\
   \dfrac{dy}{dx} &= 3 \times \dfrac{y}{x^3} \times x^2 &&\text{cancel } x^2 \\
   \dfrac{dy}{dx} &= \mathbf{\dfrac{3y}{x}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: f0be6cd0-5ede-4cd1-9810-4525847c3da1 -->

1. <!-- card: id="f8949206" --> What is a differential equation?

   <details><summary>Answer</summary>

   An equation that contains an unknown function and one or more of its derivatives.

   </details>

2. <!-- card: id="40b336dc" --> What is the order of a differential equation?

   <details><summary>Answer</summary>

   The order of the highest derivative in it. It is also the number of constants in the general solution.

   </details>

3. <!-- card: id="a8b55c6e" --> What is the degree of a differential equation?

   <details><summary>Answer</summary>

   The power of its highest derivative, after roots and fractions in the derivatives have been cleared.

   </details>

4. <!-- card: id="b7491073" --> What three things stop an equation from being linear?

   <details><summary>Answer</summary>

   A power of $y$ or of a derivative; two of them multiplied; one of them inside a function such as $\sin y$.

   </details>

5. <!-- card: id="638b452f" --> What is an initial condition for?

   <details><summary>Answer</summary>

   It gives the starting value, which fixes the constant and picks one solution out of the family.

   </details>

## Practice — independent task
<!-- bite: 6979c766-a093-4168-b90b-f8ecb31095c5 -->

Use a kettle, a pot or a bucket.

1. Choose something at home that changes: tea that cools, a bucket that fills, a phone that charges.
2. Write down its value every two minutes, six times.
3. Write one sentence about the **rate**: is it steady, or does it depend on the value itself?
4. Turn the sentence into a differential equation, with a letter for each number that you don't know.
5. Give its order, its degree, and whether it is linear.

**Done when:** you have six readings, one equation, and its three labels.

## Before moving on
<!-- bite: dad782df-4198-420b-b870-3da54b9dae2d -->

You are done when you can, with the lesson closed:

- [ ] Say what a differential equation is.
- [ ] Check a solution by putting it in.
- [ ] Find $C$ from a starting value.
- [ ] Give the order and degree, and say whether the equation is linear.

In example 3 the right side had only $x$, so we just integrated. What if the $y$ is there too? **Next:** [[mathematics/06-calculus/05-ode/02-first-order-odes-1|First-Order ODEs 1]], where we put all the $y$ on one side and all the $x$ on the other.

## Related
<!-- bite: 2cdf1d20-43c5-4517-8c9b-170619cf3d08 -->

- [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]]: a differential equation that you can feel on a swing
- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Solving ODEs with Numbers]]: what to do when no formula exists

## About this lesson
<!-- bite: 12c1dcb8-766b-428f-bc52-fd38aa5dd33a -->

**Level:** Beginner in ODEs. **Covers:** what an ODE is, notation, checking a solution, general and particular solutions, order, degree, linearity, and forming an equation from a family. Part of the GEG 219 (Ordinary Differential Equations) outline, and the ground under LAG-SSG 555 (Control Theory II). Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
