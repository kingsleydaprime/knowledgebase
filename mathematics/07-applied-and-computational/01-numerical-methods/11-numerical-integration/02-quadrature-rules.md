---
id: 3838d161-c5a2-48c0-8226-a9241e8e6325
---

# Numerical Integration

Quadrature is the name for methods that let a computer work out an integral, the area under a curve, by adding up the function's values at a few carefully chosen points. It is used when there is no formula for the answer, and choosing the points well gives much better accuracy for the same work.

## Why
<!-- bite: 4655e776-d3b9-4cdf-a885-7d890ea6d7a7 -->

**Most integrals have no elementary antiderivative.** $\int e^{-x^2}dx$, $\int \frac{\sin x}{x}dx$, $\int\sqrt{1+x^3}\,dx$ — none of them.

**And in practice $f$ is often not a formula at all** — it's a table of measurements, or the output of a simulation you can only evaluate pointwise.

**Where it appears here:**

- **[[continuum-mechanics/13-computational-methods-and-fem|FEM]]** — every element stiffness matrix is a quadrature. **This is the single biggest consumer**
- **Probability** — expectations, normalising constants, Bayesian evidence → [[machine-learning/04-probability-and-statistics/index|Probability]]
- **[[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations|ODE solvers]]** — each step integrates the derivative
- Areas, volumes, centroids, moments of inertia
- **[[computer-graphics/index|Rendering]]** — the rendering equation is an integral over incoming light

## Newton–Cotes rules
<!-- bite: a8ce73a5-ce9e-49ca-aa89-4124003377b6 -->

**Interpolate $f$ at equally-spaced points, integrate the interpolant exactly.** That's the whole derivation — it's [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation|interpolation]] with an integral on top.

**Rectangle (midpoint):** $\int_a^b f \approx (b-a)f\!\left(\frac{a+b}{2}\right)$ — error $O(h^2)$

**Trapezoid:** $\frac{h}{2}(f_0 + 2f_1 + \cdots + 2f_{n-1} + f_n)$ — error $O(h^2)$

**Simpson's 1/3:** $\frac{h}{3}(f_0 + 4f_1 + 2f_2 + 4f_3 + \cdots + f_n)$ — **error $O(h^4)$**. Fits a **parabola** through each group of three points, so it needs an even number of intervals.

**Simpson's 3/8:** $\frac{3h}{8}(f_0 + 3f_1 + 3f_2 + 2f_3 + 3f_4 + \cdots + f_n)$ — also $O(h^4)$. Fits a **cubic** through each group of four points, so it needs a multiple of three intervals. It is slightly *less* accurate per evaluation than the 1/3 rule, and exists mainly to mop up the leftover intervals when your count is not even — combine one 3/8 panel with the rest as 1/3 panels.

> **Simpson's is free accuracy.** Same number of function evaluations as the trapezoid rule, two orders better. **Halving $h$ cuts the error by 16× instead of 4×.**
>
> And a pleasing detail: Simpson's fits a *quadratic* through three points but integrates **cubics** exactly. The odd-order error terms cancel by symmetry — **you get one degree more than you paid for.** The same cancellation is why the midpoint rule matches the trapezoid rule despite using one point instead of two.

**Don't use high-order Newton–Cotes.** Above about degree 8 the weights go negative and the rule becomes unstable — **Runge's phenomenon again**, in integral form. **Use composite low-order rules or Gaussian quadrature instead.**

## Gaussian quadrature
<!-- bite: db9acc01-57bf-4c06-b638-826d60afc172 -->

**The insight: don't use equally-spaced points. Choose the points too.**

$$\int_{-1}^{1}f(x)dx \approx \sum_{i=1}^{n} w_i f(x_i)$$

**With $n$ points you have $2n$ free parameters** ($n$ nodes and $n$ weights), so you can make the rule exact for polynomials up to degree $2n-1$.

> **An $n$-point Gaussian rule is exact for degree $2n-1$**, versus degree $n$ for Newton–Cotes with the same count. **Twice the accuracy for the same number of evaluations** — and function evaluations are usually the entire cost.

**The nodes are the roots of the Legendre polynomial $P_n$.** Tabulated, or computed via the Golub–Welsch algorithm (an eigenvalue problem — [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2|Eigenvalues 2]] again).

**Two points integrates cubics exactly. Three points integrates quintics exactly.**

**This is why FEM uses Gauss points.** A quadratic element's stiffness integrand is degree 4-ish, so **2×2 Gauss points suffice in 2D** — and that's exactly what FEM codes use. → [[continuum-mechanics/13-computational-methods-and-fem|FEM]]

**Variants for awkward integrands:** Gauss–Chebyshev, Gauss–Laguerre (infinite range with $e^{-x}$ weight), Gauss–Hermite ($e^{-x^2}$ weight — **used for Gaussian expectations in ML and in the [[robotics/14-state-estimation-and-filtering|unscented Kalman filter]]**).

**Gauss–Kronrod** extends an $n$-point Gauss rule with $n+1$ more points, **reusing the originals**, giving a higher-order estimate and therefore an error estimate for free. **This is what adaptive quadrature routines are built on** — `scipy.integrate.quad` is QUADPACK, which is Gauss–Kronrod.

## Seeing Gauss beat the trapezoid
<!-- bite: 8071a823-0360-4d08-a6b7-d108638bcaa7 -->

![f(x) = x³ + x² + 1 on [−1, 1], true area 8/3. Two Gauss points at ±0.577 with weight 1 each give 1.141 + 1.526 = 2.667, exact; the trapezoid through the ends −1 and 1 gives 4](../../../images/sweep-quad-gauss.svg)

Two evaluations each on $\int_{-1}^{1}(x^3 + x^2 + 1)\,dx = \tfrac83$. The trapezoid uses the ends: $\tfrac22\,(1 + 3) = 4$. Gauss uses $x = \pm\tfrac{1}{\sqrt3} = \pm 0.577$ with weights $1$: $1.141 + 1.526 = 2.667$, exact. Two points are exact for this cubic, degree $2n - 1 = 3$.

## Adaptive quadrature
<!-- bite: 22d8c125-64b7-4680-9d59-919303afa2b3 -->

**Put the effort where the function is difficult.**

```text
integrate(f, a, b, tol):
    coarse = rule(f, a, b)
    m = (a+b)/2
    fine = rule(f, a, m) + rule(f, m, b)
    if |fine - coarse| < tol:
        return fine
    else:
        return integrate(f,a,m,tol/2) + integrate(f,m,b,tol/2)
```

**Recursively subdivide where the estimate disagrees.** A function that's smooth over most of its range and sharp in one place gets refined only where it matters.

**This is what you should call.** `scipy.integrate.quad` handles subdivision, error estimation, singularities and infinite ranges. **Writing your own is an exercise, not a plan.**

**Watch the recursion depth** — a genuine singularity subdivides forever. Cap it and return a status.

## Special cases
<!-- bite: a554a6ab-939c-4ad3-b009-4b0b830e07a8 -->

**Singularities** — $\int_0^1 \frac{1}{\sqrt{x}}dx$ converges but the integrand is unbounded. **Fixes:** substitution to remove it ($x = t^2$ here), a rule that avoids the endpoint (Gauss doesn't evaluate at endpoints — a real advantage), or **tanh-sinh (double exponential) quadrature**, which handles endpoint singularities remarkably well.

**Infinite ranges** — substitute ($x = t/(1-t)$), or use Gauss–Laguerre/Hermite, or truncate where the integrand is negligible and bound the tail.

**Oscillatory integrands** — standard rules need many points per oscillation and get expensive. **Filon-type methods and Levin's method** handle high frequency specifically.

**Periodic functions** — the **trapezoid rule is spectrally accurate** on a full period. Error decays faster than any power of $h$. **This is genuinely surprising** and it's why FFT-based spectral methods are so effective on periodic domains.

## Monte Carlo
<!-- bite: e666e1a8-fcb3-489a-9ee9-2bc34d47d4a8 -->

**When dimension defeats everything else.**

$$\int_\Omega f \approx \frac{V}{N}\sum_{i=1}^{N} f(x_i), \qquad x_i \sim \text{Uniform}(\Omega)$$

**Error is $O(N^{-1/2})$** — slow, and **independent of dimension.**

> **That independence is the entire point.** A grid method in $d$ dimensions costs $O(N^{-p/d})$ — it degrades exponentially with dimension. **Monte Carlo doesn't care.**
>
> **Crossover is around $d = 4$–8.** Below that, use quadrature. Above it, Monte Carlo is the only option — which is why it dominates in finance (high-dimensional payoffs), rendering (light paths), and Bayesian inference (posterior integrals over many parameters).

**Variance reduction** is where the practical work is, since $O(N^{-1/2})$ means 100× the samples for 10× the accuracy:

**Importance sampling** — sample where $|f|$ is large, reweight. **The biggest win available.**

**Stratified sampling** — subdivide the domain and sample each region.

**Control variates** — subtract a correlated function you can integrate exactly.

**Quasi-Monte Carlo** — low-discrepancy sequences (Sobol, Halton) instead of random points. **Error approaches $O(N^{-1})$** for smooth integrands. Used heavily in finance and rendering.

**MCMC** for sampling from a distribution you can only evaluate up to a constant — Metropolis–Hastings, HMC, NUTS. **The foundation of practical Bayesian inference.** → [[machine-learning/04-probability-and-statistics/index|Probability]]

## Seeing the N to the minus a half
<!-- bite: d08dd3ae-ca1b-4b75-987c-c95ffbc5fe48 -->

![Left: 400 random points in the unit square, 316 inside the quarter circle, so π ≈ 4 × 316/400 = 3.16. Right: the typical error over 20 runs falls from 0.55 at 10 points to 0.0032 at 100,000, a slope of −1/2 on log scales](../../../images/sweep-quad-monte-carlo.svg)

Estimating $\pi$: here $V = 1$ and $f$ is $4$ inside the quarter circle, $0$ outside. These 400 points give $4 \times \tfrac{316}{400} = 3.16$. On the right, the typical error measured over 20 runs goes from $0.55$ at 10 points to $0.0032$ at 100,000: $100\times$ the points buys $10\times$ the accuracy, the $O(N^{-1/2})$.

## Numerical differentiation, briefly
<!-- bite: e50389fd-bf6a-44c5-a034-42a34b4f465d -->

**The opposite operation, and it's worth contrasting because the error behaviour is reversed.**

$$f'(x) \approx \frac{f(x+h)-f(x-h)}{2h} \qquad O(h^2)\text{, central difference}$$

> **Integration is well-conditioned; differentiation is not.** Integration averages, which **smooths noise**. Differentiation amplifies it — noise of size $\eta$ produces derivative error $\eta/h$.
>
> **So there's an optimal $h$** balancing truncation against rounding — around $\sqrt[3]{\epsilon} \approx 10^{-5}$ for central differences — **and you cannot do better.** → [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|The error U-curve]]

**The better options when you need derivatives:**

**Automatic differentiation** — exact to machine precision, no step size. **This is what every ML framework does**, and it's why gradients in PyTorch are trustworthy in a way finite differences aren't. → [[machine-learning/08-deep-learning/index|Deep Learning]]

**Complex-step differentiation** — $f'(x) \approx \text{Im}[f(x+ih)]/h$. **No subtraction, so no cancellation**, and you can take $h = 10^{-200}$. Requires $f$ to accept complex input, and it's a genuinely elegant trick worth knowing.

**Symbolic differentiation** — SymPy, when the expression is manageable.

## Seeing the central difference
<!-- bite: 1a3ebb11-02b8-4e9d-b496-426d1afcaaf2 -->

![Measured error of the slope of sin x at x = 1 for h = 10⁻¹ to 10⁻¹⁶: the central difference falls twice as steeply and is best at h = 10⁻⁵ with error 1.1 × 10⁻¹¹; the forward difference is best at h = 10⁻⁸; below their best, rounding takes over for both](../../../images/sweep-quad-central-diff.svg)

The slope of $\sin x$ at $x = 1$ again, measured. The central difference (green) falls twice as steeply as the forward one (grey), $O(h^2)$ against $O(h)$, and bottoms out at $h = 10^{-5}$ with an error of $1.1 \times 10^{-11}$, close to $\sqrt[3]{\epsilon} = 6 \times 10^{-6}$. Below that, rounding takes over, just as this bite warns.

## Practical notes
<!-- bite: 88399ef2-7a2c-4b59-a5ae-72d5f9261f1e -->

**Use `scipy.integrate.quad`** for 1-D. It's QUADPACK, it's adaptive, and it returns an error estimate. **Read that estimate** — it's the whole point.

**Check the error estimate**, don't just take the value.

**Transform away singularities and infinite ranges** before integrating, or use a routine that handles them (`quad` accepts `np.inf`).

**Exploit smoothness.** Gaussian quadrature converges spectacularly on smooth integrands and no better than anything else on rough ones. **If $f$ has a kink, split the interval at the kink** — one line of code, and it recovers the full convergence rate.

**Above ~4 dimensions, switch to Monte Carlo** and invest in variance reduction rather than raw sample count.

**Test on something you know.** Integrate a polynomial your rule should handle exactly and confirm you get the exact answer to machine precision. **It catches implementation errors immediately.**

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations|12 — Ordinary Differential Equations]]: integrating a differential equation instead of a function, one step at a time.

---

## Related
<!-- bite: 19287f9a-0735-470d-ada4-87c14d7c6973 -->
- [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation|Interpolation]] — quadrature rules are integrated interpolants
- [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations|ODEs]] — integration in time
- [[continuum-mechanics/13-computational-methods-and-fem|FEM]] — the biggest consumer of Gauss points
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 52172e01-ba40-463d-9185-bab2f047fef3 -->

**Level:** Intermediate. **Covers:** Quadrature. Computing $\int f$ when there's no antiderivative, and why Gaussian rules are twice as good as they look.
