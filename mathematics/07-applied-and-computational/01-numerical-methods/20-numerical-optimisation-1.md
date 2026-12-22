---
id: c5e8f92e-3b18-4934-ba98-d49da8183f9f
---

# Numerical Optimisation 1: Gradient Descent and Newton's Method

**Numerical optimisation is getting a computer to find the lowest point of a function step by step, by repeatedly moving downhill, when there is no formula for where the lowest point is.**

## Before you start
<!-- bite: 26846c21-b3ed-43c2-9c11-273689d0333f -->

[[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]] gave you Newton's method for $f(x) = 0$; here it is used on the gradient. [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Why Numerical Methods 2]] introduced the condition number, and [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|Eigenvalues 1]] the eigenvalues it comes from. You should know what a gradient is.

After this part you will be able to:

1. find and classify the stationary points of a function;
2. take gradient-descent steps by hand and explain the zigzag;
3. predict how many steps gradient descent needs from the condition number;
4. run a backtracking line search;
5. take a Newton step for a minimum, and say when Newton goes wrong.

## What numerical optimisation is
<!-- bite: e6b7ec4a-2a9b-480d-ad94-8d757c9e505b -->

What is a machine learning model actually doing for the hours it trains?

It is minimising a function: the error on its training data, as a function of millions of weights. There is no formula for the best weights, so the computer starts somewhere and keeps stepping downhill. The general problem is

$$\min_{\mathbf x} f(\mathbf x) \qquad\text{possibly subject to } g(\mathbf x) \le 0,\ h(\mathbf x) = 0.$$

| Where | What is minimised |
|---|---|
| Training a neural network | the loss over the training data |
| Fitting a curve to data | the sum of squared residuals |
| Designing a beam | its weight, subject to strength limits |
| Robot motion planning | time or energy along the path |
| Scheduling a factory | cost or late jobs |

## Think of it like this
<!-- bite: 7a36bb45-cd12-48b3-99a5-557a2f64abcf -->

You are lost on a hillside in thick fog and want to reach the valley floor. You can only feel the slope under your feet. So you step in the steepest downhill direction, feel again, and repeat. That is gradient descent.

In a long, narrow valley with steep sides this goes badly: the steepest way down points mostly across the valley, so you stride from one wall to the other and barely move along the floor. A hiker who could feel how the ground curves would turn and walk along the valley instead. That is what Newton's method does with the Hessian.

Where the picture stops working: a hiker in a real valley can't end up on top of a ridge by walking downhill. Newton's method only looks for flat ground, so it can walk you straight up onto a hilltop (worked example 5's warning).

## Terms used in this part
<!-- bite: 8414d9af-fb0e-4099-94bd-b3f18bf1efc4 -->

1. **Stationary point**: A stationary point is where the gradient is zero: a minimum, a maximum or a saddle.
2. **Hessian**: The Hessian $H$ is the matrix of second derivatives of $f$; it describes how the surface curves.
3. **Gradient descent**: Gradient descent repeats $\mathbf x_{k+1} = \mathbf x_k - \alpha\nabla f(\mathbf x_k)$.
4. **Step size (learning rate)**: The step size $\alpha$ is how far each gradient step goes.
5. **Condition number**: The condition number $\kappa = \lambda_{\max}/\lambda_{\min}$ of the Hessian measures how stretched the valley is.
6. **Momentum**: Momentum adds a fraction of the previous step to the new one, averaging out the zigzag.
7. **Line search**: A line search picks the step length along a chosen direction at each iteration.
8. **Quasi-Newton method**: A quasi-Newton method builds an estimate of the Hessian from the gradients it has seen, instead of computing it.

## Minimum, maximum or saddle
<!-- bite: 77a35d96-7c5c-4db4-b665-f87ed75c213e -->

At an unconstrained minimum the gradient is zero, $\nabla f = \mathbf 0$, so optimisation is [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|root finding]] on the gradient, with one extra demand: you want a minimum, not any flat point.

The second derivative tells them apart. In one variable, $f'' > 0$ at a minimum and $f'' < 0$ at a maximum. In several, look at the eigenvalues of the Hessian $H = \nabla^2 f$:

| Eigenvalues of $H$ | Stationary point |
|---|---|
| all positive | minimum |
| all negative | maximum |
| some of each | saddle point |

## Worked example 1: finding and classifying stationary points
<!-- bite: fb797e6e-d1de-4399-a215-c514a26ba406 -->

Find and classify the stationary points of $f(x) = x^3 - 3x$.

What we know: $f$. What we want: where $f' = 0$, and the sign of $f''$ there.

$$\begin{aligned}
f'(x) &= 3x^2 - 3 \\
3x^2 - 3 &= 0 \;\Rightarrow\; x^2 = 1 \;\Rightarrow\; x = 1 \text{ or } x = -1 \\
f''(x) &= 6x \\
f''(1) &= 6 > 0 &&\text{minimum, } f(1) = 1 - 3 = -2 \\
f''(-1) &= -6 < 0 &&\text{maximum, } f(-1) = -1 + 3 = 2
\end{aligned}$$

Both points are roots of $f'$, so a root finder on $f'$ alone cannot tell which is the minimum; the second derivative does.

## Seeing minima as roots of the gradient
<!-- bite: 59fbfcf3-b00d-4880-a288-394d797104f7 -->

![Top: f(x) = x⁴ − 4x² + x with a low minimum at −1.473, a local maximum at 0.126 and a higher minimum at 1.347. Bottom: f′(x) = 4x³ − 8x + 1 crosses zero at those three x; f″ is positive at the minima and negative at the maximum](../../images/sweep-opt-problem.svg)

$f(x) = x^4 - 4x^2 + x$ (top) and its gradient $f'(x) = 4x^3 - 8x + 1$ (bottom). $f'$ has three roots, $-1.473$, $0.126$ and $1.347$, and $f$ is flat at each. The second derivative $f'' = 12x^2 - 8$ sorts them: positive at $-1.473$ and $1.347$ (minima, $f = -5.44$ and $-2.62$), negative at $0.126$ (a maximum).

## Gradient descent
<!-- bite: 24f357e4-eafe-463b-8397-7244d3173d9d -->

$$\mathbf x_{k+1} = \mathbf x_k - \alpha\,\nabla f(\mathbf x_k).$$

In words: step a distance set by $\alpha$ in the downhill direction. Each step is cheap, but progress is only linear, which is slow.

How slow depends on the shape of the valley. Near a minimum, $f$ looks like a bowl with Hessian $H$, and with the best fixed step the error in $f$ shrinks each step by

$$\left(\frac{\kappa - 1}{\kappa + 1}\right)^2, \qquad \kappa = \frac{\lambda_{\max}}{\lambda_{\min}} \text{ of } H.$$

> **This one formula explains most of what goes wrong in training.** With $\kappa = 1$, a round bowl, the factor is $0$: one step. With $\kappa = 1000$, a narrow valley, the factor is $0.996$: thousands of steps of zigzag. **Slow convergence is usually a conditioning problem, not a learning-rate problem**: the same $\alpha$ is too big across the valley and too small along it, so no $\alpha$ fixes it ([[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Conditioning]]).

**That is why feature scaling matters so much in ML.** Inputs on wildly different scales give a badly conditioned Hessian directly; normalising them is a conditioning fix ([[machine-learning/03-working-with-data/index|Working with Data]]).

## Momentum
<!-- bite: 14b772f5-a161-4d4f-84c9-8c077d532c0d -->

Momentum is the cheapest cure for the zigzag.

**Momentum** damps the zigzag by carrying part of the previous step forward:

$$\mathbf v_{k+1} = \beta\,\mathbf v_k - \alpha\,\nabla f(\mathbf x_k), \qquad \mathbf x_{k+1} = \mathbf x_k + \mathbf v_{k+1}.$$

**Nesterov's accelerated gradient** improves the error after $k$ steps on convex problems from $O(1/k)$ to $O(1/k^2)$, which is provably the best any first-order method can do.

## Worked example 2: two gradient steps in a narrow valley
<!-- bite: 4940f934-326e-47b7-abb8-34cbd8115a00 -->

Take two gradient-descent steps on $f = \tfrac12(x^2 + 10y^2)$ from $(10, 1)$ with $\alpha = 0.15$.

What we know: $\nabla f = (x, 10y)$, $\alpha = 0.15$, $\mathbf x_0 = (10, 1)$. What we want: $\mathbf x_1 = ?$, $\mathbf x_2 = ?$

$$\begin{aligned}
x_{k+1} &= x_k - 0.15\,x_k = 0.85\,x_k \\
y_{k+1} &= y_k - 0.15 \times 10\,y_k = (1 - 1.5)\,y_k = -0.5\,y_k \\
\mathbf x_1 &= (0.85 \times 10,\ -0.5 \times 1) = (8.5,\ -0.5) \\
\mathbf x_2 &= (0.85 \times 8.5,\ -0.5 \times (-0.5)) = (7.225,\ 0.25) \\
f(\mathbf x_0), f(\mathbf x_1), f(\mathbf x_2) &= 55,\ 37.375,\ 26.41
\end{aligned}$$

In the steep $y$ direction the step overshoots and flips sign each time; in the shallow $x$ direction it only shrinks by $15\%$. A bigger $\alpha$ would speed up $x$ but make $y$ blow up (above $\alpha = 0.2$, $|1 - 10\alpha| > 1$).

![Two gradient-descent steps with α = 0.15 on ½(x² + 10y²) from (10, 1): (10, 1) → (8.5, −0.5) → (7.225, 0.25), bouncing across the valley in y while creeping along it in x](../../images/sweep-opt-gd-steps.svg)

## Seeing the zigzag
<!-- bite: d9cc1bc1-e757-4022-bc26-b2d07a47b194 -->

![Contours of ½(x² + 10y²), κ = 10, from (10, 1): plain gradient descent zigzags across the valley and needs 69 steps; momentum with β = 0.27 needs 26](../../images/sweep-opt-zigzag.svg)

$f = \tfrac12(x^2 + 10y^2)$, so $\kappa = 10$, from $(10, 1)$ with the best fixed step $\alpha = \tfrac{2}{11}$. Plain descent (red) overshoots across the narrow direction and creeps along the long one: 69 steps to shrink the distance a millionfold. Momentum (green, $\beta = 0.27$) needs 26. On a round bowl, $\kappa = 1$, it takes 1.

## Worked example 3: steps from the condition number
<!-- bite: 494bc26e-4afa-4a5e-bc92-4810266174bd -->

How many gradient-descent steps does it take to cut $f$ by a factor of a million when $\kappa = 10$, and when $\kappa = 1000$?

What we know: the factor per step $q = \left(\frac{\kappa - 1}{\kappa + 1}\right)^2$; target $q^k \le 10^{-6}$. What we want: $k = ?$

Take logarithms of $q^k = 10^{-6}$ and rearrange: $k = \dfrac{\ln 10^{-6}}{\ln q}$.

$$\begin{aligned}
\ln 10^{-6} &= -13.8155 \\
\kappa = 10: \quad q &= \left(\tfrac{9}{11}\right)^2 = 0.6694, \quad \ln q = -0.4014 \\
k &= \frac{-13.8155}{-0.4014} = 34.4 \;\Rightarrow\; 35 \text{ steps} \\
\kappa = 1000: \quad q &= \left(\tfrac{999}{1001}\right)^2 = 0.99601, \quad \ln q = -0.004000 \\
k &= \frac{-13.8155}{-0.004000} = 3453.9 \;\Rightarrow\; 3454 \text{ steps}
\end{aligned}$$

A hundred times the condition number means a hundred times the steps. The steps grow in proportion to $\kappa$.

![Steps to cut f a millionfold: κ = 10 needs 35, κ = 100 needs 346, κ = 1000 needs 3,454, growing in proportion to κ](../../images/sweep-opt-rate.svg)

## Line search and trust regions
<!-- bite: 962fcba5-a807-477d-885e-835ba8cec484 -->

Choosing $\alpha$ is the practical difficulty: too large diverges, too small crawls.

**Line search** chooses a direction, then searches for a good step length along it. "Good" means the **Wolfe conditions**: enough decrease (the Armijo condition) and enough flattening of the slope. **Backtracking** is the simple version, and far more robust than a fixed step:

$$\text{start with } \alpha = 1;\ \text{while } f(\mathbf x - \alpha\nabla f) > f(\mathbf x) - c\,\alpha\,\|\nabla f\|^2,\ \text{halve } \alpha.$$

In words: accept the step only if it lowers $f$ by at least a small fraction $c$ (often $10^{-4}$) of what the slope promised; otherwise halve it and try again.

**Trust regions** turn it round: fix a radius you trust the local model within, find the model's best point inside it, then grow or shrink the radius depending on how well the model predicted the actual decrease.

> **Trust regions handle negative curvature more gracefully than line search**, because they never take a huge step towards a saddle. **Levenberg–Marquardt is a trust-region method**, the same damping as [[robotics/07-jacobians-and-singularities|damped least squares]] and ridge regression: three fields, one idea.

## Worked example 4: backtracking by hand
<!-- bite: 559937da-40cc-44c5-ac27-f529706181c9 -->

Run a backtracking line search on $f(x) = x^2$ from $x = 1$, with $c = 10^{-4}$.

What we know: $f(1) = 1$, $f'(1) = 2$, so the direction is $-2$ and $\|\nabla f\|^2 = 4$. What we want: the accepted $\alpha = ?$

$$\begin{aligned}
\alpha = 1: \quad x &= 1 - 1 \times 2 = -1, \quad f(-1) = 1 \\
\text{needed} &\le 1 - 10^{-4} \times 1 \times 4 = 0.9996 &&1 > 0.9996: \text{ reject, halve} \\
\alpha = 0.5: \quad x &= 1 - 0.5 \times 2 = 0, \quad f(0) = 0 \\
\text{needed} &\le 1 - 10^{-4} \times 0.5 \times 4 = 0.9998 &&0 \le 0.9998: \text{ accept}
\end{aligned}$$

The full step jumped clean over the minimum to the other side, at the same height; half of it landed exactly on the minimum.

![Backtracking on f = x² from x = 1: α = 1 lands at x = −1 where f = 1, not below the Armijo line, so reject; α = 0.5 lands at x = 0 where f = 0, accepted](../../images/sweep-opt-backtrack.svg)

## Newton and quasi-Newton
<!-- bite: 26539062-d442-48d0-9c35-a44241a85f2e -->

**Newton's method** uses the curvature as well as the slope:

$$H\,\Delta\mathbf x = -\nabla f, \qquad \mathbf x_{k+1} = \mathbf x_k + \Delta\mathbf x.$$

In one variable this is $x_{k+1} = x_k - \dfrac{f'(x_k)}{f''(x_k)}$: Newton's root finder applied to $f'$.

It converges quadratically, and it is unaffected by linear rescaling of the variables, so the conditioning problem disappears: Newton does not care about your feature scaling.

The costs:

1. **$H$ has $n^2$ entries and solving costs $O(n^3)$**, impossible for a neural network with $10^9$ weights.
2. **$H$ may have negative eigenvalues** away from a minimum, and then the Newton step heads for a saddle or a maximum. Fixes: shift $H$ to make it positive definite, or use a trust region.

## Quasi-Newton methods
<!-- bite: ffb20c2a-17c4-469b-bb99-560a275a2fe2 -->

Quasi-Newton methods keep most of Newton's speed without ever forming $H$.

**Quasi-Newton methods** build an estimate of $H^{-1}$ from the gradients seen so far. **BFGS** is the standard, excellent for smooth problems with up to thousands of variables. **L-BFGS** keeps only the last 5 to 20 updates, using $O(mn)$ memory, which makes it work for large problems.

> **L-BFGS is the default for medium-scale smooth optimisation**, and what `scipy.optimize.minimize` uses when you don't say. It is *not* used for deep learning, because it needs accurate gradients, and minibatch gradients are too noisy for its curvature estimate.

## Worked example 5: one Newton step for a minimum
<!-- bite: 2df3fa8a-0c34-49de-a6bb-72fce5e5c94a -->

Take one Newton step towards the minimum of $f(x) = x^4 - 4x^2 + x$ from $x = -1.5$.

What we know: $f'(x) = 4x^3 - 8x + 1$, $f''(x) = 12x^2 - 8$, $x_0 = -1.5$. What we want: $x_1 = ?$

$$\begin{aligned}
f'(-1.5) &= 4(-3.375) - 8(-1.5) + 1 = -13.5 + 12 + 1 = -0.5 \\
f''(-1.5) &= 12(2.25) - 8 = 27 - 8 = 19 &&\text{positive: curving up, a minimum nearby} \\
x_1 &= x_0 - \frac{f'(x_0)}{f''(x_0)} = -1.5 - \frac{-0.5}{19} \\
&= -1.5 + 0.026316 = -1.473684
\end{aligned}$$

The true minimum is at $-1.47299$, so one step went from $0.027$ away to $0.0007$ away. Started at $x = 0.3$, where $f'' < 0$, the same formula heads for the maximum at $0.126$: always check the sign of $f''$, or the Hessian's eigenvalues.

## Seeing Newton's step, and its trap
<!-- bite: ccaba17f-f1dc-4b00-ab97-36ed6d3f2635 -->

![Left: on ½(x² + 10y²) the Newton step from (10, 1) lands exactly on the minimum in one step while gradient descent zigzags. Right: on x⁴ − 4x² + x, Newton from 0.3, where f″ < 0, climbs to the local maximum at 0.126](../../images/sweep-opt-newton.svg)

Left: for $\tfrac12(x^2 + 10y^2)$, $H = \begin{pmatrix} 1 & 0 \\ 0 & 10 \end{pmatrix}$ and $\nabla f = (10, 10)$ at $(10, 1)$, so $\Delta\mathbf x = -(10, 1)$: one step to the minimum. Right: on $x^4 - 4x^2 + x$ from $0.3$, where $f'' < 0$, Newton goes straight to the maximum at $0.126$. It finds where $\nabla f = 0$, not which kind.

## Common pitfalls with descent methods
<!-- bite: 1ffe5fc4-4580-410f-8022-5bb92e012d4b -->

1. **Blaming the learning rate for slow progress.** It is usually conditioning; scale the variables first.
2. **A fixed step with no safeguard.** Use backtracking or a trust region; a fixed $\alpha$ either diverges or crawls.
3. **Plain Newton far from a minimum.** Where the Hessian has negative eigenvalues it steps towards saddles and maxima.
4. **Forming the full Hessian for a big problem.** Use L-BFGS or another quasi-Newton method.
5. **Stopping on one test.** Check the gradient norm, the step size and the change in $f$ together.

## Check your understanding
<!-- bite: d21d7097-fdce-4b65-9747-37049d083a5d -->

Try each one before you open the answer.

1. <!-- q: mcq id="526bd215" -->
   Gradient descent on a model is very slow. The inputs are a person's age (around 30) and income (around 3,000,000). What is the most likely fix?

   - [ ] A much smaller learning rate
   - [ ] More training data
   - [x] Scale the inputs to similar sizes, which lowers the condition number
   - [ ] Switch to a maximum instead of a minimum

   <details><summary>Answer</summary>

   Scale the inputs. Wildly different scales give a badly conditioned Hessian, and gradient descent's speed depends on $\kappa$, not on the learning rate alone.

   </details>

2. <!-- q: mcq id="6afa5843" -->
   Why does Newton's method reach the minimum of $\tfrac12(x^2 + 10y^2)$ in one step, while gradient descent zigzags?

   - [ ] Newton uses a larger step size
   - [x] Newton uses the Hessian, which undoes the stretching of the valley
   - [ ] Newton only works in one dimension
   - [ ] Gradient descent uses the wrong gradient

   <details><summary>Answer</summary>

   Newton solves $H\Delta\mathbf x = -\nabla f$, which rescales each direction by its curvature. For a quadratic bowl that lands exactly on the minimum.

   </details>

3. <!-- q: mcq id="5636a5cf" -->
   Why is L-BFGS rarely used to train deep networks?

   - [ ] It needs the full Hessian
   - [ ] It only works on convex problems
   - [x] Its curvature estimate needs accurate gradients, and minibatch gradients are too noisy
   - [ ] It cannot handle more than 100 variables

   <details><summary>Answer</summary>

   Its curvature estimate is built from differences of gradients, and noisy minibatch gradients make those differences meaningless.

   </details>

4. <!-- q: mcq id="f712519e" -->
   What does backtracking line search do when a trial step does not lower $f$ enough?

   - [ ] Doubles the step
   - [x] Halves the step and tries again
   - [ ] Switches to Newton's method
   - [ ] Accepts the step anyway

   <details><summary>Answer</summary>

   It halves the step and tries again, until the Armijo condition, enough decrease, is met.

   </details>

## Check your understanding: worked problems
<!-- bite: 7ecd2dcb-d1e8-4466-bc38-23eb91ddc60a -->

1. <!-- q: exact id="6c0db975" answer="3" tolerance="0.0001" -->
   Where is the minimum of $f(x) = x^2 - 6x + 1$?

   <details><summary>Answer</summary>

   What we know: $f$. What we want: $x$ where $f' = 0$ and $f'' > 0$.

   $$\begin{aligned}
   f'(x) &= 2x - 6 = 0 \;\Rightarrow\; x = 3 \\
   f''(x) &= 2 > 0 &&\text{a minimum}
   \end{aligned}$$

   So the minimum is at $x = 3$, where $f = 9 - 18 + 1 = -8$.

   </details>

2. <!-- q: exact id="cac64d68" answer="1.8" tolerance="0.0001" -->
   Take one gradient-descent step on $f(x) = 2x^2$ from $x = 3$ with $\alpha = 0.1$.

   <details><summary>Answer</summary>

   What we know: $f'(x) = 4x$, $x_0 = 3$, $\alpha = 0.1$. What we want: $x_1 = ?$

   $$\begin{aligned}
   f'(3) &= 12 \\
   x_1 &= 3 - 0.1 \times 12 = 3 - 1.2 = 1.8
   \end{aligned}$$

   So $x_1 = 1.8$.

   </details>

3. <!-- q: exact id="f12200b5" answer="2" tolerance="0.0001" -->
   Take one Newton step on $f(x) = x^2 - 4x + 7$ from $x = 10$.

   <details><summary>Answer</summary>

   What we know: $f'(x) = 2x - 4$, $f''(x) = 2$, $x_0 = 10$. What we want: $x_1 = ?$

   $$\begin{aligned}
   f'(10) &= 16, \qquad f''(10) = 2 \\
   x_1 &= 10 - \frac{16}{2} = 10 - 8 = 2
   \end{aligned}$$

   So $x_1 = 2$, the exact minimum: Newton solves a quadratic in one step.

   </details>

## Before moving on
<!-- bite: aa5a5528-817f-4cab-bb1a-5a171d0bc96e -->

You can find and classify stationary points, take gradient-descent steps and explain the zigzag, predict the step count from $\kappa$, run a backtracking line search, and take a Newton step while checking it heads for a minimum. Real problems add noise from minibatches, constraints, and many local minima. The next part handles each.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-2|20 — Numerical Optimisation 2: Stochastic, Constrained and Global]]: SGD and Adam, penalties and KKT conditions, convexity, and global search.

---

## Related
<!-- bite: b8fcddb0-9206-4de3-b507-9f2d2e4dd998 -->

- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|ML Optimisation]]: the same subject from the ML side
- [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]]: minimisation is root finding on the gradient
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]]: solved inside every Newton step
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 4a5733e8-a380-4bb3-b835-6ed5f8fd20be -->

**Level:** Intermediate. **Covers:** stationary points and the Hessian, gradient descent and its dependence on the condition number, momentum, line search and trust regions, and Newton and quasi-Newton methods. Part 1 of 2 on numerical optimisation. **Sources:** Nocedal and Wright, *Numerical Optimization*; Boyd and Vandenberghe, *Convex Optimization*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
