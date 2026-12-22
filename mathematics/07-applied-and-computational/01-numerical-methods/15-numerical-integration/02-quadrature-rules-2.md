---
id: abd8a409-6448-46a3-a6c3-20037cadf616
---

# Quadrature Rules 2: Adaptive, Monte Carlo and Numerical Differentiation

**Adaptive quadrature splits an integral into smaller pieces only where the estimate is still uncertain; Monte Carlo integration averages the function at random points, which keeps working in many dimensions.**

## Before you start
<!-- bite: 592886e9-b1a4-4ef4-8a3e-fc4cd716d2d6 -->

[[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Quadrature Rules 1]] gave you Simpson's rule and Gaussian quadrature, both with the same spacing everywhere. [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Why Numerical Methods 1]] showed the U-shaped error curve for derivatives, which this part comes back to. A calculator in radians mode helps.

After this part you will be able to:

1. run one level of adaptive Simpson by hand and use the difference as an error estimate;
2. remove an endpoint singularity by substitution;
3. estimate an integral by Monte Carlo and say how its error depends on the number of points;
4. compute a central difference by hand and explain why noise ruins small steps.

## What adaptive and Monte Carlo integration are
<!-- bite: 806b07e3-8702-4c80-88c5-2ff04794760b -->

Why does `scipy.integrate.quad` sometimes use ten function values and sometimes a thousand, for integrals over the same interval?

Because it adapts. It compares a coarse and a fine estimate on each piece, accepts the piece when they agree, and splits it when they don't, so effort goes only where the function is hard. When the integral is over many dimensions, as in pricing a financial option that depends on fifty share prices, even adaptive grids are hopeless, and averaging over random points is the only method that still works.

| Situation | Method |
|---|---|
| Smooth in most places, sharp in one | adaptive quadrature |
| The integrand is infinite at an end | substitution, or a rule that never evaluates the end |
| Infinite range | substitution, or Gauss–Laguerre or Gauss–Hermite |
| More than about 4 to 8 dimensions | Monte Carlo |

## Think of it like this
<!-- bite: bd208f5a-de14-4020-b2d5-b5653adc6554 -->

Proofreading a long document, you read every page quickly once. Where the quick read finds nothing odd, you move on; where something looks wrong, you slow down and read that page line by line. Adaptive quadrature reads the integrand the same way, slowing down only where the quick and careful readings disagree.

Monte Carlo is a different plan: open the document at random pages and count the errors on each. With enough random pages you can estimate the total, however long and complicated the document is.

Where the picture stops working: a proofreader can tell an error when she sees one. Adaptive quadrature only sees that two estimates disagree, and a function with a spike narrow enough to fall between all the first sample points can fool it completely.

## Terms used in this part
<!-- bite: b6bf999c-9f54-47c4-be6d-db2fc95b43ee -->

1. **Adaptive quadrature**: Adaptive quadrature repeatedly splits the interval where a coarse and a fine estimate disagree, until they agree to the tolerance.
2. **Tolerance**: The tolerance is the error you are willing to accept.
3. **Singularity**: A singularity is a point where the integrand becomes infinite, such as $\frac{1}{\sqrt x}$ at $x = 0$.
4. **Monte Carlo integration**: Monte Carlo integration estimates an integral as the region's size times the average of $f$ at random points.
5. **Variance reduction**: Variance reduction is any trick that makes a Monte Carlo estimate less spread out for the same number of points.
6. **Central difference**: The central difference $\dfrac{f(x + h) - f(x - h)}{2h}$ estimates the slope $f'(x)$ from values on both sides.
7. **Automatic differentiation**: Automatic differentiation computes exact derivatives by applying the chain rule to every operation in a program.

## Adaptive quadrature
<!-- bite: 22d8c125-64b7-4680-9d59-919303afa2b3 -->

Put the effort where the function is difficult.

```text
integrate(f, a, b, tol):
    coarse = rule(f, a, b)
    m = (a + b) / 2
    fine = rule(f, a, m) + rule(f, m, b)
    if |fine - coarse| < tol:
        return fine
    else:
        return integrate(f, a, m, tol/2) + integrate(f, m, b, tol/2)
```

In words: estimate the piece once coarsely and once as two halves. If the two agree, the piece is done; if not, split it and give each half half the tolerance. A function that is smooth over most of its range and sharp in one place gets refined only there.

**This is what you should call.** `scipy.integrate.quad` handles splitting, error estimates, singularities and infinite ranges. Writing your own is an exercise, not a plan.

**Cap the recursion depth.** A real singularity can make it split for ever; stop at a limit and report that the tolerance was not met.

## Worked example 1: one level of adaptive Simpson
<!-- bite: d1c5759d-5d03-4704-8dcd-861556ab5bdf -->

Apply one level of adaptive Simpson to $\int_0^1 \sqrt{x}\,dx$. The exact value is $\frac23 = 0.66667$.

What we know: $f = \sqrt x$, $[a, b] = [0, 1]$, $m = 0.5$. What we want: coarse $= ?$, fine $= ?$ and their difference.

One Simpson panel on $[a, b]$ is $\frac{b - a}{6}\left(f(a) + 4f(m) + f(b)\right)$.

$$\begin{aligned}
\text{coarse} &= \frac{1}{6}\left(\sqrt0 + 4\sqrt{0.5} + \sqrt1\right) = \frac16(0 + 2.82843 + 1) = 0.63807 \\
\text{left half} &= \frac{0.5}{6}\left(\sqrt0 + 4\sqrt{0.25} + \sqrt{0.5}\right) = \frac{1}{12}(0 + 2 + 0.70711) = 0.22559 \\
\text{right half} &= \frac{0.5}{6}\left(\sqrt{0.5} + 4\sqrt{0.75} + \sqrt1\right) = \frac{1}{12}(0.70711 + 3.46410 + 1) = 0.43093 \\
\text{fine} &= 0.22559 + 0.43093 = 0.65652 \\
|\text{fine} - \text{coarse}| &= 0.65652 - 0.63807 = 0.01845
\end{aligned}$$

The difference, $0.018$, is a fair guide to the coarse error ($0.0286$) and an overestimate of the fine error ($0.0101$). With a tolerance of $0.0001$ the piece is not done, so both halves are split again. The right half settles quickly; the left half, where $\sqrt x$ rises steeply from $0$, keeps splitting.

## Seeing adaptive Simpson at work
<!-- bite: 7da79f35-a42d-4d3d-aec8-f51074b809c5 -->

![Adaptive Simpson on √x from 0 to 1 with tolerance 0.0001: 17 pieces, crowded towards 0, where the piece next to 0 is 1/65,536 wide, while 0.5 to 1 stays one piece](../../../images/sweep-quad-adaptive.svg)

The full run with tolerance $0.0001$ ends with 17 pieces. The piece next to $0$ is $\frac{1}{65{,}536}$ wide, because $\sqrt x$ is infinitely steep there; the whole right half, $0.5$ to $1$, is one piece. The answer is within $0.000004$ of $\frac23$.

## Special cases
<!-- bite: a554a6ab-939c-4ad3-b009-4b0b830e07a8 -->

Four kinds of integral need more than a standard rule.

1. **Singularities.** $\int_0^1 \frac{1}{\sqrt x}\,dx = 2$ is finite, but the integrand is infinite at $0$. Remove it by substitution (worked example 2), use a rule that never evaluates the end (Gauss never does, a real advantage), or use tanh-sinh (double exponential) quadrature, which handles end singularities very well.
2. **Infinite ranges.** Substitute, for example $x = \frac{t}{1 - t}$, use Gauss–Laguerre or Gauss–Hermite, or stop where the integrand is negligible and bound the tail.
3. **Fast oscillations.** Standard rules need several points per wiggle and get expensive; Filon-type and Levin methods are built for high frequencies.
4. **Periodic functions over a full period.** The plain trapezoidal rule is astonishingly accurate here: the error falls faster than any power of $h$. This is why FFT-based spectral methods work so well on periodic problems.

## Worked example 2: removing a singularity
<!-- bite: 280a41d6-937c-49b8-a9bc-9653b8bf3cca -->

Turn $\int_0^1 \frac{1}{\sqrt x}\,dx$ into an integral with no infinity in it, and evaluate it.

What we know: $f = x^{-1/2}$, which is infinite at $x = 0$. What we want: a substitution, and the value $= ?$

$$\begin{aligned}
x &= t^2 &&\text{so } t = 0 \text{ when } x = 0, \text{ and } t = 1 \text{ when } x = 1 \\
dx &= 2t\,dt \\
\frac{1}{\sqrt x} &= \frac{1}{\sqrt{t^2}} = \frac{1}{t} \\
\int_0^1 \frac{1}{\sqrt x}\,dx &= \int_0^1 \frac{1}{t}\,2t\,dt \\
&= \int_0^1 2\,dt = 2
\end{aligned}$$

The new integrand is the constant $2$, which any rule, even one trapezoid, gets exactly. The infinity was in the variable, not the area.

![Removing a singularity: 1/√x on 0 to 1 shoots to infinity at x = 0; with x = t² the integrand becomes 2t × 1/t = 2, a flat line with area 2](../../../images/sweep-quad-substitution.svg)

## Monte Carlo
<!-- bite: e666e1a8-fcb3-489a-9ee9-2bc34d47d4a8 -->

When the dimension defeats every grid, average at random points:

$$\int_\Omega f \approx \frac{V}{N}\sum_{i=1}^{N} f(x_i), \qquad x_i \text{ spread uniformly over } \Omega.$$

In words: the region's size $V$ times the average height of $f$ at $N$ random points.

**The error is $O(N^{-1/2})$**: slow, and the same in any dimension. A grid rule of order $p$ in $d$ dimensions has error $O(N^{-p/d})$, which collapses as $d$ grows. Monte Carlo does not care about $d$.

The crossover is around 4 to 8 dimensions. Below it, use quadrature; above it, Monte Carlo is the only option. That is why it rules finance (payoffs depending on many prices), rendering (paths of light) and Bayesian statistics (integrals over many parameters).

## Worked example 3: Monte Carlo by hand
<!-- bite: 65c9a3a3-9c38-45bf-a5be-406f898f1f9b -->

Estimate $\int_0^1 x^2\,dx$ by Monte Carlo, using the four "random" points $0.1, 0.4, 0.7, 0.9$. The exact value is $\frac13$.

What we know: $V = 1 - 0 = 1$, $N = 4$, the points. What we want: the estimate $= ?$

$$\begin{aligned}
f(0.1), f(0.4), f(0.7), f(0.9) &= 0.01,\ 0.16,\ 0.49,\ 0.81 \\
\text{sum} &= 0.01 + 0.16 + 0.49 + 0.81 = 1.47 \\
\text{estimate} &= \frac{V}{N} \times \text{sum} = \frac14 \times 1.47 = 0.3675 \\
\text{error} &= 0.3675 - 0.3333 = 0.0342
\end{aligned}$$

To make the typical error 10 times smaller, Monte Carlo needs $10^2 = 100$ times as many points, 400 here, because the error goes as $N^{-1/2}$.

![Monte Carlo by hand on x² from 0 to 1: heights 0.01, 0.16, 0.49, 0.81 at x = 0.1, 0.4, 0.7, 0.9 average to 0.3675 (dashed), against the true average height 1/3](../../../images/sweep-quad-mc-hand.svg)

## Seeing the N to the minus a half
<!-- bite: d08dd3ae-ca1b-4b75-987c-c95ffbc5fe48 -->

![Left: 400 random points in the unit square, 316 inside the quarter circle, so π ≈ 4 × 316/400 = 3.16. Right: the typical error over 20 runs falls from 0.55 at 10 points to 0.0032 at 100,000, a slope of −1/2 on log scales](../../../images/sweep-quad-monte-carlo.svg)

Estimating $\pi$: here $V = 1$ and $f$ is $4$ inside the quarter circle, $0$ outside. These 400 points give $4 \times \tfrac{316}{400} = 3.16$. On the right, the typical error measured over 20 runs goes from $0.55$ at 10 points to $0.0032$ at 100,000: $100\times$ the points buys $10\times$ the accuracy, the $O(N^{-1/2})$.

## Making Monte Carlo cheaper
<!-- bite: be670874-f573-4158-9d84-ee0e0eac69fd -->

Since 100 times the points buys only 10 times the accuracy, the practical work is in making each point count:

1. **Importance sampling**: put more points where $|f|$ is large and reweight them. Usually the biggest win available.
2. **Stratified sampling**: split the region into parts and sample each one.
3. **Control variates**: subtract a similar function whose integral you know exactly, and estimate only the difference.
4. **Quasi-Monte Carlo**: use evenly spread sequences (Sobol, Halton) instead of random points; for smooth integrands the error approaches $O(N^{-1})$. Used heavily in finance and rendering.
5. **Markov chain Monte Carlo (MCMC)**: Metropolis–Hastings, HMC and NUTS draw samples from a distribution you can only evaluate up to a constant, the basis of practical Bayesian inference ([[machine-learning/04-probability-and-statistics/index|Probability]]).

## Numerical differentiation, briefly
<!-- bite: e50389fd-bf6a-44c5-a034-42a34b4f465d -->

Differentiation is the opposite operation, and its error behaves the opposite way.

$$f'(x) \approx \frac{f(x + h) - f(x - h)}{2h} \qquad\text{central difference, error } O(h^2).$$

> **Integration is well-conditioned; differentiation is not.** Integration averages, which smooths out noise. Differentiation divides a small difference by a small $h$, which magnifies noise: noise of size $\eta$ in the values gives an error of about $\eta/h$ in the slope.

So there is a best $h$, balancing the formula's error against rounding, about $\sqrt[3]{\epsilon} \approx 10^{-5}$ for central differences in double precision, and you cannot do better than that ([[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|the error U-curve]]).

When you need derivatives, there are better options:

1. **Automatic differentiation**: exact to machine precision with no step size. Every ML framework does this, which is why gradients in PyTorch can be trusted in a way finite differences can't ([[machine-learning/08-deep-learning/index|Deep Learning]]).
2. **Complex step**: $f'(x) \approx \operatorname{Im}[f(x + ih)]/h$. There is no subtraction, so no cancellation, and $h = 10^{-200}$ works. $f$ must accept complex inputs.
3. **Symbolic differentiation**: SymPy, when the expression is small enough.

## Worked example 4: a central difference by hand
<!-- bite: da3c57b0-cf9a-4005-8f50-f6143a811029 -->

Estimate the slope of $\sin x$ at $x = 1$ with $h = 0.1$, by the forward and the central difference. The exact slope is $\cos 1 = 0.540302$.

What we know: $f = \sin x$, $x = 1$, $h = 0.1$. What we want: both estimates $= ?$ and their errors.

$$\begin{aligned}
\sin 0.9 &= 0.783327, \quad \sin 1 = 0.841471, \quad \sin 1.1 = 0.891207 \\
\text{forward} &= \frac{\sin 1.1 - \sin 1}{0.1} = \frac{0.049736}{0.1} = 0.497364 \\
\text{forward error} &= 0.497364 - 0.540302 = -0.042938 \\
\text{central} &= \frac{\sin 1.1 - \sin 0.9}{0.2} = \frac{0.107880}{0.2} = 0.539402 \\
\text{central error} &= 0.539402 - 0.540302 = -0.000900
\end{aligned}$$

One extra function value, and the central difference is about 48 times closer. Its $O(h^2)$ error falls twice as steeply as the forward difference's $O(h)$.

## Worked example 5: noise and the step size
<!-- bite: 646f92d0-1c83-458f-b0dc-5fa13ff11cdd -->

Your values of $f$ come from a sensor, each wrong by up to $\eta = 0.001$. How big can the noise make a central-difference slope with $h = 0.01$, and with $h = 0.1$?

What we know: $\eta = 0.001$. What we want: the worst noise error in the slope $= ?$ for each $h$.

The two values can be wrong by $+\eta$ and $-\eta$, so their difference can be wrong by $2\eta$:

$$\begin{aligned}
\text{noise error} &\le \frac{2\eta}{2h} = \frac{\eta}{h} \\
h = 0.01: \quad \frac{0.001}{0.01} &= 0.1 \\
h = 0.1: \quad \frac{0.001}{0.1} &= 0.01
\end{aligned}$$

With noisy data the smaller step is ten times worse. For $\sin x$ at $h = 0.1$ the formula's own error was only $0.0009$ (worked example 4), so here the bigger step wins on both counts.

## Seeing the central difference
<!-- bite: 1a3ebb11-02b8-4e9d-b496-426d1afcaaf2 -->

![Measured error of the slope of sin x at x = 1 for h = 10⁻¹ to 10⁻¹⁶: the central difference falls twice as steeply and is best at h = 10⁻⁵ with error 1.1 × 10⁻¹¹; the forward difference is best at h = 10⁻⁸; below their best, rounding takes over for both](../../../images/sweep-quad-central-diff.svg)

The slope of $\sin x$ at $x = 1$ again, measured for every step from $10^{-1}$ down to $10^{-16}$. The central difference (green) falls twice as steeply as the forward one (grey), $O(h^2)$ against $O(h)$, and bottoms out at $h = 10^{-5}$ with an error of $1.1 \times 10^{-11}$, close to $\sqrt[3]{\epsilon} = 6 \times 10^{-6}$. Below that, rounding takes over, the same effect as the sensor noise in worked example 5.

## Common pitfalls when integrating in practice
<!-- bite: 88399ef2-7a2c-4b59-a5ae-72d5f9261f1e -->

1. **Ignoring the error estimate.** `scipy.integrate.quad` returns one; read it, it is the point.
2. **Integrating straight across a singularity or to infinity.** Transform it away first, or use a routine that handles it (`quad` accepts `np.inf`).
3. **Using a high-order rule across a kink.** Gauss is superb on smooth integrands and no better than anything else on rough ones. Split the interval at the kink; it is one line of code and recovers the full rate.
4. **Grids in high dimensions.** Above about 4 dimensions, switch to Monte Carlo and spend your effort on variance reduction, not raw sample count.
5. **Shrinking $h$ in a finite difference to get more accuracy.** Below the best $h$ the answer gets worse; with noisy data, much worse.

## Check your understanding
<!-- bite: 07b604af-109a-4f2a-8a7d-1f6439bea068 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f630f743" -->
   An adaptive routine integrates a function that is smooth except for a sharp peak near $x = 0.3$. Where will it put most of its function evaluations?

   - [ ] Evenly across the interval
   - [x] Around $x = 0.3$
   - [ ] At the two ends
   - [ ] At random points

   <details><summary>Answer</summary>

   Around $x = 0.3$. Pieces where the coarse and fine estimates agree are accepted at once; only pieces near the peak keep splitting.

   </details>

2. <!-- q: mcq id="88265970" -->
   A Monte Carlo estimate with 10,000 points has a typical error of $0.02$. About how many points would bring it to $0.002$?

   - [ ] 20,000
   - [ ] 100,000
   - [x] 1,000,000
   - [ ] 100,000,000

   <details><summary>Answer</summary>

   About 1,000,000. The error goes as $N^{-1/2}$, so 10 times more accuracy needs $10^2 = 100$ times more points.

   </details>

3. <!-- q: mcq id="7ed5d0af" -->
   Why does Monte Carlo beat grid-based quadrature for an integral over 20 variables?

   - [ ] Random numbers are cheaper than grid points
   - [x] Its error, $O(N^{-1/2})$, does not depend on the dimension, while a grid rule's error collapses as the dimension grows
   - [ ] Monte Carlo is exact for polynomials
   - [ ] Grid methods cannot handle more than 3 variables at all

   <details><summary>Answer</summary>

   Its error does not depend on the dimension. A grid needs $m^{20}$ points for $m$ per axis, so its accuracy for a given budget collapses; Monte Carlo's $O(N^{-1/2})$ stays the same.

   </details>

4. <!-- q: mcq id="7fd42ecc" -->
   Why do ML frameworks compute gradients by automatic differentiation rather than by finite differences?

   - [ ] Finite differences only work in one dimension
   - [ ] Automatic differentiation uses less memory in every case
   - [x] Automatic differentiation is exact to machine precision, with no step size to trade off against rounding
   - [ ] Finite differences cannot be computed on a GPU

   <details><summary>Answer</summary>

   Automatic differentiation is exact to machine precision, with no step size. A finite difference always trades the formula's error against rounding, and the best it can do is about $10^{-5}$ to $10^{-11}$ relative error.

   </details>

## Check your understanding: worked problems
<!-- bite: 1f5625c0-90c8-4be7-8f79-76df74d145b6 -->

1. <!-- q: exact id="b0df08a0" answer="1.7" tolerance="0.0001" -->
   Estimate $\int_0^2 x\,dx$ by Monte Carlo with the points $0.2, 0.5, 1.3, 1.4$. (Remember $V = 2$.)

   <details><summary>Answer</summary>

   What we know: $V = 2 - 0 = 2$, $N = 4$, the points. What we want: the estimate $= ?$

   $$\begin{aligned}
   \text{sum} &= 0.2 + 0.5 + 1.3 + 1.4 = 3.4 \\
   \text{estimate} &= \frac{V}{N} \times \text{sum} = \frac24 \times 3.4 = 1.7
   \end{aligned}$$

   So the estimate is $1.7$, against the exact $2$.

   </details>

2. <!-- q: exact id="ea3d6601" answer="4.01" tolerance="0.0001" -->
   Estimate the slope of $f(x) = x^2$ at $x = 2$ with the forward difference and $h = 0.01$.

   <details><summary>Answer</summary>

   What we know: $f = x^2$, $x = 2$, $h = 0.01$. What we want: the forward difference $= ?$

   $$\begin{aligned}
   f(2.01) &= 4.0401, \qquad f(2) = 4 \\
   \text{forward} &= \frac{4.0401 - 4}{0.01} = \frac{0.0401}{0.01} = 4.01
   \end{aligned}$$

   So the estimate is $4.01$, against the exact $f'(2) = 4$: the forward difference's error is $h = 0.01$ here.

   </details>

3. <!-- q: exact id="7ffe426d" answer="4" tolerance="0.0001" -->
   Estimate the slope of $f(x) = x^2$ at $x = 2$ with the central difference and $h = 0.01$.

   <details><summary>Answer</summary>

   What we know: $f = x^2$, $x = 2$, $h = 0.01$. What we want: the central difference $= ?$

   $$\begin{aligned}
   f(2.01) &= 4.0401, \qquad f(1.99) = 3.9601 \\
   \text{central} &= \frac{4.0401 - 3.9601}{0.02} = \frac{0.08}{0.02} = 4
   \end{aligned}$$

   So the estimate is exactly $4$. For a quadratic the central difference has no error at all, because its error term involves $f'''$, which is $0$.

   </details>

## Before moving on
<!-- bite: dfb71082-709f-4b36-8cab-69ea8c1699a4 -->

You can run adaptive Simpson by hand and read the difference as an error estimate, remove a singularity by substitution, estimate an integral by Monte Carlo and say how many points more accuracy costs, and work a central difference while explaining why noise punishes small steps. Each step of an ODE solver is a small integral, and the next lesson builds solvers from exactly these rules.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|16 — Ordinary Differential Equations 1]]: integrating a differential equation instead of a function, one step at a time.

---

## Related
<!-- bite: 52be6b79-083d-4785-b67b-2d8061cb2b88 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|Finite Difference Operators]]: forward, backward and central differences as operators
- [[machine-learning/04-probability-and-statistics/index|Probability]]: where Monte Carlo and MCMC are used
- [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|Numerical Integration]]

## About this lesson
<!-- bite: c01dadc3-3d6e-4b81-9b59-a5b476ca3fff -->

**Level:** Intermediate. **Covers:** adaptive quadrature, singularities, infinite ranges and periodic integrands, Monte Carlo and variance reduction, and numerical differentiation with its noise problem. Part 2 of 2 on quadrature rules. **Sources:** Press et al., *Numerical Recipes*; Owen, *Monte Carlo Theory, Methods and Examples*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
