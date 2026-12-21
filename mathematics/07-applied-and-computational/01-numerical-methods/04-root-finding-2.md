---
id: 20cf7c6a-6b54-474e-a896-ac3d44268a47
---

# Root Finding 2: Secant, Hybrids and Systems

**The secant method is Newton's method with the slope estimated from the last two guesses, so it finds a root of $f(x) = 0$ without ever needing the derivative $f'$.**

## Before you start
<!-- bite: cd635c52-91ec-46ee-bc34-e7e6dc496bd6 -->

You should know bisection and Newton's method from [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]], and be able to solve two linear equations in two unknowns. The part on systems uses partial derivatives.

After this part you will be able to:

1. take secant steps by hand and say when the secant method beats Newton;
2. explain why real solvers mix a fast method with a safe one;
3. take a Newton step for two equations in two unknowns;
4. choose a stopping test that can't be fooled by a badly scaled function.

## What the secant method is
<!-- bite: 03804225-b2ab-4b6d-8cb2-c2dc40460420 -->

What do you do when Newton needs $f'$, but $f'$ is expensive or you have no formula for it?

You estimate the slope from the two most recent points. The line through $(x_{n-1}, f(x_{n-1}))$ and $(x_n, f(x_n))$ is called a secant. Follow it down to the $x$-axis, exactly as Newton follows the tangent:

$$x_{n+1} = x_n - f(x_n)\,\frac{x_n - x_{n-1}}{f(x_n) - f(x_{n-1})}$$

In words: the fraction is one over the slope of the secant, so this is Newton's step with $f'(x_n)$ replaced by that slope.

Each step needs only one new value of $f$, where Newton needs $f$ and $f'$. Its order of convergence is $\phi = \frac{1 + \sqrt5}{2} \approx 1.618$, the golden ratio: each error is about a constant times the previous error to the power $1.618$. That is slower per step than Newton's 2, but often faster per unit of work.

## Think of it like this
<!-- bite: 684c909c-9501-425b-ac37-9f0a4598b89b -->

You are driving to Ibadan and the fuel gauge has no "minutes left" reading. At 2 pm it shows 40 litres; at 3 pm it shows 30. You draw a straight line through those two readings and see it reaches zero at 6 pm. That is one secant step: two readings, a line through them, and where the line hits zero.

At 4 pm you take a new reading and draw a new line through the 3 pm and 4 pm readings. If the engine burns fuel faster uphill, the new line corrects the forecast. Each new reading improves the guess, and you never needed to measure the rate of burning directly.

Where the picture stops working: on a real road you always move forward in time, but the secant method can jump backwards or overshoot, and if the two readings are almost equal the line is nearly flat and the forecast is wild.

## Terms used in this part
<!-- bite: aeb484cf-ef80-48bb-a60a-17abac72a793 -->

1. **Secant**: This is a straight line through two points on a curve.
2. **Order of convergence**: This is written $p$. A method has order $p$ when $|e_{n+1}| \approx C\,|e_n|^p$: bisection has $p = 1$, secant $p \approx 1.618$, Newton $p = 2$.
3. **Function evaluation**: This is one calculation of $f(x)$ or $f'(x)$ at one point. In real problems it is usually the expensive part.
4. **Hybrid method**: This is a method that tries a fast step and falls back to a safe step when the fast one misbehaves.
5. **Jacobian**: This is written $J$. For several functions of several variables, it is the table of all the partial derivatives $\partial F_i / \partial x_j$.
6. **Residual**: This is $f(x)$ at the current guess: how far the equation is from being satisfied.

## Worked example 1: two secant steps
<!-- bite: 06d1d7e1-3082-4445-bc05-5466fd726bf3 -->

Take two secant steps for $f(x) = x^3 - 2x - 5$ from $x_0 = 2$ and $x_1 = 3$.

What we know: $f(2) = 8 - 4 - 5 = -1$ and $f(3) = 27 - 6 - 5 = 16$. What we want: $x_3 = ?$

$$\begin{aligned}
x_2 &= x_1 - f(x_1)\,\frac{x_1 - x_0}{f(x_1) - f(x_0)} &&\text{the formula} \\
x_2 &= 3 - 16 \times \frac{3 - 2}{16 - (-1)} &&\text{put in the values} \\
x_2 &= 3 - 16 \times \frac{1}{17} &&\text{subtract} \\
x_2 &= 3 - 0.9412 &&\text{work out the product} \\
x_2 &= 2.0588 &&\text{subtract}
\end{aligned}$$

$$\begin{aligned}
f(2.0588) &= 8.7268 - 4.1176 - 5 &&\text{put in } x_2 \\
f(2.0588) &= -0.3908 &&\text{work it out} \\
x_3 &= 2.0588 - (-0.3908)\,\frac{2.0588 - 3}{-0.3908 - 16} &&\text{put in the values} \\
x_3 &= 2.0588 - (-0.3908)\,\frac{-0.9412}{-16.3908} &&\text{subtract} \\
x_3 &= 2.0588 - (-0.0224) &&\text{multiply and divide} \\
x_3 &= 2.0813 &&\text{subtract}
\end{aligned}$$

Two steps cost two new values of $f$ and no derivative. The root is $2.0945515$, so the error is now **$0.0133$**.

## Seeing worked example 1
<!-- bite: b1b125bc-3c1a-4a77-9e21-1c093965a80d -->

![Secant method on x³ − 2x − 5 from 2 and 3: the line through (2, −1) and (3, 16) meets the axis at 2.0588; the next line gives 2.0813, then 2.0948, 2.0945494, 2.0945515](../../images/sweep-root-secant.svg)

The orange line through $(2, -1)$ and $(3, 16)$ meets the axis at $x_2 = 2.0588$. The green line through $(3, 16)$ and $(2.0588, -0.39)$ meets it at $x_3 = 2.0813$. The next guesses are $2.0948$, $2.0945494$, $2.0945515$: one new $f$ per step, no $f'$.

As the two points close in, $f(x_n) - f(x_{n-1})$ subtracts two nearly equal numbers, the cancellation from [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]]. Good codes stop before it matters.

## Counting the cost
<!-- bite: 8d45323a-5faa-4249-85fc-4ea6abcaac1e -->

Newton has order 2 and the secant method 1.618, so isn't Newton always faster?

Per step, yes. But a Newton step costs two evaluations ($f$ and $f'$) and a secant step costs one. If $f'$ costs about as much as $f$, the fair comparison is per evaluation. Over $w$ evaluations a method with order $p$ multiplies its correct digits by $p$, so per evaluation it multiplies them by

$$E = p^{1/w}$$

where $w$ is the number of evaluations per step. $E$ is called the efficiency index. The bigger $E$, the less work for the same accuracy.

## Worked example 2: Newton against secant, per evaluation
<!-- bite: f2705221-d914-4c53-8660-05a2f9feab8b -->

Compare Newton and secant by their efficiency index, and estimate how many evaluations each needs to go from 1 correct digit to 16.

What we know: Newton $p = 2$, $w = 2$; secant $p = 1.618$, $w = 1$. What we want: $E = ?$ and evaluations $= ?$ for each.

$$\begin{aligned}
E &= p^{1/w} &&\text{the formula} \\
E_{\text{Newton}} &= 2^{1/2} &&\text{put in } p = 2,\ w = 2 \\
E_{\text{Newton}} &= 1.414 &&\text{square root} \\
E_{\text{secant}} &= 1.618^{1/1} &&\text{put in } p = 1.618,\ w = 1 \\
E_{\text{secant}} &= 1.618 &&\text{work it out}
\end{aligned}$$

The digits grow from 1 to 16 when $E^k = 16$, after $k$ evaluations:

$$\begin{aligned}
E^k &= 16 &&\text{digits multiply by } E \text{ each evaluation} \\
k &= \frac{\ln 16}{\ln E} &&\text{take logs} \\
k_{\text{Newton}} &= \frac{2.773}{0.3466} &&\text{put in } E = 1.414 \\
k_{\text{Newton}} &= 8.0 &&\text{divide} \\
k_{\text{secant}} &= \frac{2.773}{0.4812} &&\text{put in } E = 1.618 \\
k_{\text{secant}} &= 5.8 &&\text{divide}
\end{aligned}$$

So the secant method needs about **6 evaluations** to Newton's **8**. Bisection gains $\log_{10} 2 = 0.3$ digits per evaluation, so it needs about $15 / 0.3 = 50$.

## Seeing worked example 2
<!-- bite: d158c948-8412-47df-8d22-e99cad99461d -->

![Measured: evaluations of f or f′ needed to bring the error on x³ − 2x − 5 below 10⁻¹². Newton from 3: 10. Secant from 2 and 3: 8. Bisection on [2, 3]: 42, its error falling by about half per evaluation](../../images/sweep-root-cost-race.svg)

Measured on $x^3 - 2x - 5$, to an error below $10^{-12}$: the secant method (orange) needs 8 evaluations, Newton (red) 10, bisection (green) 42. The real counts include the start-up steps, while the starting guesses are still far away, but the order is the one worked example 2 predicted. If $f'$ is cheap compared with $f$, Newton wins instead.

## Hybrid methods: what to use in practice
<!-- bite: efd918f3-3fad-4cb2-867a-4cc6f9ef79e0 -->

Can you have the speed of Newton or secant and the safety of bisection?

Yes: keep a bracket at all times, try a fast step, and accept it only if it lands inside the bracket and shrinks it well. Otherwise take a bisection step. This is **Brent's method**. It uses inverse quadratic interpolation or the secant step when they behave and bisection when they don't, so it converges superlinearly and can never diverge.

Brent's method is what `scipy.optimize.brentq`, MATLAB's `fzero` and Boost's `toms748` run. For a root in one variable, call one of them rather than writing your own. If you must write one, **Ridders' method** behaves much the same and is simpler.

The same idea, a fast method that can fail inside a slow method that can't, appears in [[control-theory/48-nyquist-1|robust control]] and in the line searches of optimisation.

## Newton for systems of equations
<!-- bite: d83f072d-4391-4ea0-8046-c193aa1325e6 -->

How do you solve two or more equations at once, like $x^2 + y^2 = 4$ and $xy = 1$?

Put them in the form $\mathbf F(\mathbf x) = \mathbf 0$. Newton replaces each function by its tangent plane, which gives a linear system for the step $\Delta\mathbf x$:

$$J(\mathbf x_n)\,\Delta\mathbf x = -\mathbf F(\mathbf x_n), \qquad \mathbf x_{n+1} = \mathbf x_n + \Delta\mathbf x$$

where $J$ is the Jacobian. Each step solves this linear system; it never inverts $J$. → [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems]]

Several dimensions are harder than one:

1. **There is no bracket.** The intermediate value theorem has no version in several dimensions, so there is no safe method to fall back on.
2. **The Jacobian is expensive.** Approximating it by finite differences takes $n^2$ evaluations for $n$ equations.
3. **$J$ can be nearly singular**, giving huge steps. This is the same problem as [[robotics/07-jacobians-and-singularities|singularities in robotics]].

## Worked example 3: Newton on a circle and a hyperbola
<!-- bite: eaa4c2b9-c6ca-4342-a9fe-588a3fa9fc86 -->

Take two Newton steps for $x^2 + y^2 = 4$ and $xy = 1$ from $(2, 1)$.

What we know: $\mathbf F = \begin{pmatrix} x^2 + y^2 - 4 \\ xy - 1 \end{pmatrix}$, $J = \begin{pmatrix} 2x & 2y \\ y & x \end{pmatrix}$. What we want: $\mathbf x_2 = ?$

$$\begin{aligned}
\mathbf F(2, 1) &= (4 + 1 - 4,\ 2 - 1) &&\text{put in } (2, 1) \\
\mathbf F(2, 1) &= (1,\ 1) &&\text{work it out} \\
J(2, 1) &= \begin{pmatrix} 4 & 2 \\ 1 & 2 \end{pmatrix} &&\text{put in } (2, 1) \\
4\Delta x + 2\Delta y &= -1 &&\text{first row of } J\Delta\mathbf x = -\mathbf F \\
\Delta x + 2\Delta y &= -1 &&\text{second row} \\
3\Delta x &= 0 &&\text{subtract the rows} \\
\Delta x &= 0 &&\text{divide} \\
\Delta y &= -0.5 &&\text{put } \Delta x \text{ into the second row} \\
\mathbf x_1 &= (2,\ 0.5) &&\text{add the step}
\end{aligned}$$

$$\begin{aligned}
\mathbf F(2, 0.5) &= (0.25,\ 0) &&\text{put in } (2, 0.5) \\
4\Delta x + \Delta y &= -0.25 &&\text{first row, } J = \begin{pmatrix} 4 & 1 \\ 0.5 & 2 \end{pmatrix} \\
0.5\Delta x + 2\Delta y &= 0 &&\text{second row} \\
\Delta x &= -4\Delta y &&\text{rearrange the second row} \\
-15\Delta y &= -0.25 &&\text{put into the first row} \\
\Delta y &= 0.01667 &&\text{divide} \\
\Delta x &= -0.06667 &&\text{multiply by } -4 \\
\mathbf x_2 &= (1.93333,\ 0.51667) &&\text{add the step}
\end{aligned}$$

The true crossing is $(1.93185, 0.51764)$, so after two steps both coordinates are right to about $0.0015$.

## Seeing worked example 3
<!-- bite: a01f2879-c0b6-400f-9863-ac4e53c7b545 -->

![The circle x² + y² = 4 and the hyperbola xy = 1 cross at (1.932, 0.518) and (0.518, 1.932). From (2, 1), Newton steps to (2, 0.5), (1.93333, 0.51667), (1.93185, 0.51764)](../../images/sweep-root-newton-2d.svg)

The circle and the hyperbola cross at $(1.932, 0.518)$ and $(0.518, 1.932)$. From $(2, 1)$, worked example 3's steps go straight down to $(2, 0.5)$, then to $(1.93333, 0.51667)$, and the third lands on $(1.93185, 0.51764)$. Which crossing Newton finds depends on where it starts.

## Making Newton safe in several dimensions
<!-- bite: dae5e68b-3d14-476c-a4e0-5bb7ed378ac1 -->

With no bracket to fall back on, solvers protect Newton in other ways:

1. **Line search**: keep Newton's direction but take a shorter step, $\mathbf x_{n+1} = \mathbf x_n + \alpha\,\Delta\mathbf x$, choosing $\alpha$ so that $\|\mathbf F\|$ really gets smaller. It turns many diverging runs into converging ones, for almost no cost.
2. **Trust region**: limit the step to a region where the tangent-plane model is believed, growing or shrinking that region by how well the last step was predicted.
3. **Damping (Levenberg–Marquardt)**: add $\lambda I$ to $J$ so a nearly singular Jacobian can't produce a huge step.
4. **Broyden's method**: the secant method in several dimensions. It updates an estimate of $J$ each step instead of recomputing it, so each step is much cheaper.
5. **Continuation (homotopy)**: start from an easy problem whose answer you know and change it gradually into the hard one, following the solution along the way. It is how hard engineering systems get solved when there is no good first guess.

## When to stop
<!-- bite: ac8d82f8-9967-4f42-83a6-3ec77b4766f2 -->

How does a solver know it has found the root? There are two common tests, and they are not the same:

1. **The residual**: stop when $|f(x_n)| < \epsilon_f$. This is meaningless if $f$ is badly scaled.
2. **The step**: stop when $|x_{n+1} - x_n| < \epsilon_x$. This can stop too early if progress stalls.

Production solvers use both, with relative tolerances. They also cap the number of iterations and return a status saying whether they converged: a solver that quietly returns a wrong answer is worse than one that reports failure. Scale the variables so they are around 1 in size; a solver juggling one unknown near $10^9$ and another near $10^{-6}$ will have trouble with any single tolerance.

## Worked example 4: a residual test fooled by scaling
<!-- bite: ac204602-7a61-48c8-a0e7-7cdfa5b32b31 -->

A solver for $f(x) = 10^{-9}(x - 3)$ stops when $|f(x)| < 10^{-6}$. Which guesses pass the test, and does $x = 100$?

What we know: $f(x) = 10^{-9}(x - 3)$, tolerance $10^{-6}$, the root is $3$. What we want: the $x$ that pass $= ?$

$$\begin{aligned}
|f(x)| &< 10^{-6} &&\text{the test} \\
10^{-9}\,|x - 3| &< 10^{-6} &&\text{put in } f \\
|x - 3| &< \frac{10^{-6}}{10^{-9}} &&\text{divide by } 10^{-9} \\
|x - 3| &< 1000 &&\text{work it out} \\
f(100) &= 10^{-9} \times 97 &&\text{put in } x = 100 \\
f(100) &= 9.7 \times 10^{-8} &&\text{multiply}
\end{aligned}$$

Every $x$ from $-997$ to $1003$ passes, so **$x = 100$ passes** while 97 away from the root. Multiply $f$ by $10^9$ and the same test gives $|x - 3| < 10^{-6}$. Scaled the other way, $f(x) = 10^{12}(x - 3)$ would need $|x - 3| < 10^{-18}$, which is closer than the doubles near 3 are spaced, so the test could never pass.

## Seeing worked example 4
<!-- bite: 0691da3d-9d98-48eb-b82d-2f4b3d194528 -->

![f(x) = 10⁻⁹(x − 3) plotted with f in units of 10⁻⁶: a shallow line through the root at 3. The band |f(x)| < 10⁻⁶ is shaded from x = −997 to 1003; the point x = 100, where f = 9.7 × 10⁻⁸, sits inside it. Rescaled to x − 3, the same test accepts only |x − 3| < 10⁻⁶](../../images/sweep-root-scaled-residual.svg)

The line $f(x) = 10^{-9}(x - 3)$ is so shallow that it stays inside the band $|f| < 10^{-6}$ (shaded) for 2000 units of $x$. The orange point at $x = 100$ passes the test. A step test, $|x_{n+1} - x_n|$ small compared with $|x_n|$, is not fooled by how $f$ is scaled.

## Common pitfalls with secant, hybrids and systems
<!-- bite: 3f043037-9602-468e-af33-80aee44c2f47 -->

1. **Writing your own one-variable solver.** Use `brentq` for a bracketed root, `newton` when you have $f'$ and a good guess, `fsolve` or `root` for systems, and `least_squares` when there are more equations than unknowns.
2. **Not plotting first.** Ten seconds of plotting shows multiple roots, flat stretches, jumps and asymptotes, all of which break solvers without warning.
3. **Inverting the Jacobian.** Solve $J\,\Delta\mathbf x = -\mathbf F$ as a linear system; it is cheaper and more accurate.
4. **Trusting the residual alone.** A badly scaled $f$ makes $|f(x)|$ tiny far from the root (worked example 4). Test the step too.
5. **Running with no iteration cap.** A cycling or diverging run then never stops. Cap the iterations and return a status.

## Check your understanding
<!-- bite: bb2b1d2a-fc53-4da7-aa1c-d96769172604 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a9ed5c0" -->
   Working out $f'(x)$ costs as much as working out $f(x)$. Which method usually reaches 12 correct digits with the fewest evaluations?

   - [ ] Bisection
   - [ ] Newton's method
   - [x] The secant method
   - [ ] They all need the same number

   <details><summary>Answer</summary>

   The secant method. Its efficiency index is $1.618^{1/1} = 1.618$, against Newton's $2^{1/2} = 1.414$, because a Newton step costs two evaluations. Bisection gains only about 0.3 digits per evaluation.

   </details>

2. <!-- q: mcq id="e2eb7af2" -->
   Why is there no bisection method for two equations in two unknowns?

   - [ ] The Jacobian is too expensive to compute
   - [x] A change of sign at the corners of a region does not guarantee a root inside it
   - [ ] Newton's method always works in two dimensions
   - [ ] Two equations always have exactly one solution

   <details><summary>Answer</summary>

   The intermediate value theorem has no version for several equations. In one variable a sign change between $a$ and $b$ forces a root between them; for two functions of two variables, no such check on a region guarantees that both are zero at the same point inside it.

   </details>

3. <!-- q: open id="5f317e07" -->
   You need the root of a function between $x = 0$ and $x = 5$. $f(0) = -3$ and $f(5) = 8$, and you have no formula for $f'$. Which library routine would you choose, and why?

   <details><summary>Answer</summary>

   A bracketed solver using Brent's method, such as `scipy.optimize.brentq` on $[0, 5]$. The signs differ, so $[0, 5]$ is a bracket. Brent's method needs no derivative, is fast like the secant method when the function behaves, and falls back to bisection when it doesn't, so it cannot diverge.

   </details>

## Check your understanding: worked problems
<!-- bite: 229955ac-2742-4e3a-9525-860b101f83de -->

1. <!-- q: exact id="f5720449" answer="2.2" tolerance="0.0001" -->
   Take one secant step for $f(x) = x^2 - 5$ from $x_0 = 2$ and $x_1 = 3$.

   <details><summary>Answer</summary>

   What we know: $f(2) = 4 - 5 = -1$ and $f(3) = 9 - 5 = 4$.

   $$\begin{aligned}
   x_2 &= x_1 - f(x_1)\,\frac{x_1 - x_0}{f(x_1) - f(x_0)} &&\text{the formula} \\
   x_2 &= 3 - 4 \times \frac{3 - 2}{4 - (-1)} &&\text{put in the values} \\
   x_2 &= 3 - 4 \times \frac{1}{5} &&\text{subtract} \\
   x_2 &= 3 - 0.8 &&\text{multiply} \\
   x_2 &= 2.2 &&\text{subtract}
   \end{aligned}$$

   $\sqrt5 = 2.2361$, so the error is now $0.036$.

   </details>

2. <!-- q: exact id="3cfbb1c7" answer="2.25" tolerance="0.0001" -->
   Take one Newton step for the system $x^2 + y^2 = 5$, $y - x = 1$ from $(1, 1)$. Give the new $y$.

   <details><summary>Answer</summary>

   What we know: $\mathbf F = \begin{pmatrix} x^2 + y^2 - 5 \\ y - x - 1 \end{pmatrix}$, $J = \begin{pmatrix} 2x & 2y \\ -1 & 1 \end{pmatrix}$.

   $$\begin{aligned}
   \mathbf F(1, 1) &= (1 + 1 - 5,\ 1 - 1 - 1) &&\text{put in } (1, 1) \\
   \mathbf F(1, 1) &= (-3,\ -1) &&\text{work it out} \\
   2\Delta x + 2\Delta y &= 3 &&\text{first row of } J\Delta\mathbf x = -\mathbf F \\
   -\Delta x + \Delta y &= 1 &&\text{second row} \\
   \Delta y &= 1 + \Delta x &&\text{rearrange the second row} \\
   2\Delta x + 2 + 2\Delta x &= 3 &&\text{put into the first row} \\
   4\Delta x &= 1 &&\text{subtract 2} \\
   \Delta x &= 0.25 &&\text{divide} \\
   \Delta y &= 1.25 &&\text{put back} \\
   \mathbf x_1 &= (1.25,\ 2.25) &&\text{add the step}
   \end{aligned}$$

   So the new $y$ is $2.25$. The root is $(1, 2)$.

   </details>

3. <!-- q: exact id="5364e351" answer="102" tolerance="0" -->
   A solver for $f(x) = 10^{-8}(x - 2)$ stops when $|f(x)| < 10^{-6}$. What is the largest $x$ that passes the test?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   |f(x)| &< 10^{-6} &&\text{the test} \\
   10^{-8}\,|x - 2| &< 10^{-6} &&\text{put in } f \\
   |x - 2| &< \frac{10^{-6}}{10^{-8}} &&\text{divide by } 10^{-8} \\
   |x - 2| &< 100 &&\text{work it out} \\
   x &< 102 &&\text{add 2}
   \end{aligned}$$

   So the answer is $102$ (strictly, anything just below it): the test accepts a guess 100 away from the root.

   </details>

## Before moving on
<!-- bite: b79815d1-9a41-4869-b3a4-6d3fa0f28835 -->

You can take secant steps, compare methods by evaluations rather than steps, take a Newton step for a system, and choose a stopping test that scaling can't fool. Every Newton step for a system solves a linear system $J\,\Delta\mathbf x = -\mathbf F$, so the next lesson is about solving those fast and accurately. First, [[mathematics/07-applied-and-computational/01-numerical-methods/04a-root-finding-by-hand|04a — Root Finding by Hand]] runs every one-variable method as a full iteration table.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/04a-root-finding-by-hand|04a — Root Finding by Hand]]: bisection, regula falsi, Newton and secant worked as iteration tables.

---

## Related
<!-- bite: 68972a53-7d0a-4293-9efc-feb4d1d09d97 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/04b-fixed-point-aitken-and-systems|Fixed-Point Iteration, Aitken and Systems]]: Newton for two equations by hand
- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems]]: solved inside every Newton step for a system
- [[mathematics/07-applied-and-computational/01-numerical-methods/14-numerical-optimisation-1|Numerical Optimisation]]: line searches and trust regions again
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: c46559be-549a-417a-95c7-551a01406e4b -->

**Level:** Intermediate. **Covers:** the secant method and its order, comparing methods by evaluations (the efficiency index), hybrid methods such as Brent's, Newton's method for systems and the ways to make it safe, and stopping tests. Part 2 of 2 on root finding. **Sources:** Burden and Faires, *Numerical Analysis*; Brent, *Algorithms for Minimization without Derivatives* (1973). Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
