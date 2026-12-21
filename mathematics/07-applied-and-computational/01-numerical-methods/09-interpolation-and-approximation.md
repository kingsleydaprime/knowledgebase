---
id: 69f0a6a5-86a0-491a-bb61-68d7052444a1
---

# Interpolation and Approximation

Interpolation is drawing a smooth curve that passes exactly through a set of known points, so you can estimate the values in between. Approximation is finding a simpler curve that only comes close to the points. A weather app guessing the temperature at 2 pm from readings at 1 pm and 3 pm is doing this.

## Two different jobs
<!-- bite: b09565dd-2913-4210-86a6-0c453e0b94c2 -->

**Interpolation** — the curve **passes exactly through** every data point. *Use when the data is exact* — a lookup table, geometric control points, values computed from a known function.

**Approximation / fitting** — the curve **gets close** to the points without passing through them. *Use when the data is noisy* — measurements, experiments, anything with error.

> **Interpolating noisy data is a mistake, and a common one.** You force the curve to reproduce the noise, and it oscillates wildly between points. **If your data has error bars, fit — don't interpolate.**

## Polynomial interpolation
<!-- bite: 3c287a19-89c4-4bfc-bc23-14ffcfe8b10c -->

**Through $n+1$ points there is exactly one polynomial of degree $\leq n$.** Unique, guaranteed.

**Lagrange form** is the clean statement:

$$p(x) = \sum_i y_i \prod_{j\neq i}\frac{x-x_j}{x_i-x_j}$$

**Elegant, and numerically poor** — $O(n^2)$ per evaluation and it doesn't update cheaply when you add a point.

**Newton's divided-difference form** builds incrementally and is better conditioned.

**Barycentric form** is what you should actually use: $O(n)$ per evaluation after $O(n^2)$ setup, and **numerically stable.**

### The Runge phenomenon

**The result that kills naive high-degree interpolation.**

Interpolate $f(x) = \frac{1}{1+25x^2}$ at **equally spaced** points on $[-1,1]$:

```text
      │      ╱╲                    ╱╲
      │     ╱  ╲                  ╱  ╲     ← interpolant oscillates
      │    ╱    ╲                ╱    ╲       wildly near the ends
   ───┼───╱──────╲──────────────╱──────╲───
      │  ╱        ╲____________╱        ╲
      │ ╱              f(x)             ╲
```

> **The error grows *without bound* as you add points.** Degree 20 is worse than degree 10, which is worse than degree 5. **More data makes it worse** — which is deeply counterintuitive and is why "just fit a higher-degree polynomial" is bad advice.

**Two fixes, and they're different:**

**Chebyshev nodes** — cluster the points near the ends:

$$x_k = \cos\left(\frac{k\pi}{n}\right)$$

**This makes polynomial interpolation converge**, and Chebyshev interpolation is genuinely excellent — near-optimal in the minimax sense, and the basis of `chebfun` and of spectral methods. **The problem was never polynomials; it was equally-spaced points.**

**Splines** — use many low-degree pieces instead of one high-degree polynomial. **The right answer when you don't control where the data sits.**

## Seeing Lagrange's building blocks
<!-- bite: 64ee34b4-1c75-4b88-8bca-453dfa6b54b2 -->

![Left: three basis polynomials for the points x = 1, 2, 4, each 1 at its own point and 0 at the other two. Right: p = 2L₀ + 3L₁ + 1L₂ passes through (1, 2), (2, 3), (4, 1), with p(3) = 8/3](../../images/sweep-interp-lagrange.svg)

Through $(1, 2)$, $(2, 3)$, $(4, 1)$: each basis polynomial is $1$ at its own point and $0$ at the others (left), so $p = 2L_0 + 3L_1 + 1L_2$ hits all three (right). At $x = 3$: $L_0 = -\tfrac13$, $L_1 = 1$, $L_2 = \tfrac13$, so $p(3) = \tfrac83$.

## Seeing Runge, and the Chebyshev fix
<!-- bite: 1317e95f-3f39-4bb9-9ce6-683fc7187aeb -->

![1/(1 + 25x²) with two degree-10 interpolants: through equally spaced points the curve swings up to about 2 near the ends (worst error 1.92); through Chebyshev points it hugs the function (worst error 0.13). Equally spaced worst errors 0.43, 1.92, 60 at degrees 5, 10, 20; Chebyshev 0.64, 0.13, 0.018](../../images/sweep-interp-runge.svg)

Degree 10 through 11 points. Equally spaced: worst error $1.92$, and $0.43$, $1.92$, $60$ at degrees 5, 10, 20. Chebyshev $x_k = \cos(k\pi/10)$: worst error $0.13$, falling to $0.018$ at degree 20 (at degree 5, $0.64$ is a little worse; the payoff comes with degree).

## Splines
<!-- bite: 0b8e7792-3744-4067-b119-f9d16830d15b -->

**Piecewise polynomials, joined smoothly.**

**Cubic splines** are the standard: cubic on each interval, with continuous value, first and second derivative at every knot.

**That's $4n$ unknowns and $4n-2$ conditions**, so two more are needed:

- **Natural** — second derivative zero at the ends
- **Clamped** — specified first derivatives at the ends
- **Not-a-knot** — third derivative continuous at the second and penultimate knots. **The usual default** (SciPy, MATLAB)

**Why cubic specifically:** it's the lowest degree giving $C^2$ continuity, and **$C^2$ is what the eye perceives as smooth** — a curvature discontinuity is visible. It's also the minimum-curvature interpolant, which is where the name comes from (a draughtsman's flexible spline).

**Solving for a cubic spline is a tridiagonal system** — $O(n)$, trivially fast. → [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems]]

**Variants worth knowing:**

**Monotone / PCHIP** — preserves monotonicity in the data. **Cubic splines overshoot**; if your data is monotone and physically must stay so (a concentration, a probability), PCHIP is the correct choice.

**B-splines** — a basis with local support, so moving one control point affects only a local region. **The foundation of CAD and of font outlines.**

**NURBS** — rational B-splines, which can represent conic sections exactly. **The standard in CAD and 3D modelling.** → [[computer-graphics/index|Computer Graphics]]

**Bézier curves** — the graphics/design form, defined by control points the curve generally doesn't pass through. **Every vector graphics tool and font format uses these.**

## Least squares
<!-- bite: b187a475-1699-4b3e-936a-0005b82fc3a4 -->

**For noisy data — minimise the sum of squared residuals.**

$$\min_\beta \|A\beta - y\|^2$$

**Solve with QR or SVD.** → [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems]]

> **Never form the normal equations $A^TA\beta = A^Ty$.** It squares the condition number and halves your accuracy. **This is the single most common numerical error in statistics and ML code**, and the fix is one function call — `numpy.linalg.lstsq`, not `inv(A.T@A)@A.T@y`.

**Why squared errors specifically:** it has a closed-form solution, it's the maximum-likelihood estimator under Gaussian noise, and it's differentiable. **The cost is sensitivity to outliers** — a single bad point can dominate, because the penalty is quadratic.

**Robust alternatives** when outliers are real: $L_1$ (least absolute deviations), Huber loss (quadratic near zero, linear in the tails), or RANSAC. → [[machine-learning/06-classical-ml/index|Classical ML]]

**Regularisation** when the fit is ill-conditioned or over-fitting:

$$\min_\beta \|A\beta - y\|^2 + \lambda\|\beta\|^2 \qquad\text{(ridge / Tikhonov)}$$

**This is exactly the damping in [[robotics/07-jacobians-and-singularities|damped least squares]]** — adding $\lambda I$ bounds the solution near a singularity. Same mathematics, different field's vocabulary.

## Seeing least squares as squares
<!-- bite: b75915a3-2c82-4b0d-9bef-835c85d5d885 -->

![Left: six readings and the line y = 1.97x + 1.07, whose residual squares total 0.17. Right: the same readings with x = 4 read as 3.0; the line tilts to y = 1.44x + 1.37 and that one square, 17.0, is 70% of the total of 24.2](../../images/sweep-interp-least-squares.svg)

Each orange square's side is a residual; least squares makes the total area smallest. Left: $y = 1.97x + 1.07$, total $0.17$. Right: one reading misread as $3.0$ tilts the line to $y = 1.44x + 1.37$, and its square, $17.0$, is $70\%$ of the $24.2$ total.

## Choosing a fit
<!-- bite: 910ad96f-c1d2-4171-8bac-fa208d75b933 -->

**The question people skip: what should the model be?**

**Polynomials** — fine for low degree over a small range. **Terrible for extrapolation** — they diverge to $\pm\infty$ immediately outside the data.

**Splines** — excellent interpolation and smoothing. **Meaningless for extrapolation.**

**Physically-motivated forms** — exponential decay, power law, logistic. **Fit these when you know the mechanism**, because the parameters mean something and extrapolation is defensible.

**Fourier / trigonometric** — for periodic data, and **spectrally accurate** for smooth periodic functions.

**Radial basis functions** — scattered data in higher dimensions, where splines get awkward.

> **Extrapolation is a different activity from interpolation, and much more dangerous.** Interpolation is bounded by your data; extrapolation is a claim about the world. **A model that fits perfectly inside the data range tells you nothing about outside it** — which is the numerical-methods version of the point made in [[research/09-analyzing-and-interpreting-results-2|Analysing Results]].

## Multidimensional
<!-- bite: e9693f84-f8f0-42c7-a70e-67524f4e2782 -->

**Regular grids:** bilinear/trilinear (fast, $C^0$ — visible faceting), bicubic ($C^1$, smooth, standard for image resizing).

**Scattered data:** Delaunay triangulation plus linear interpolation, radial basis functions, or kriging (Gaussian process regression) when you want uncertainty estimates too.

**The curse of dimensionality bites hard.** A grid with $m$ points per axis has $m^d$ points — **10 points per axis in 10 dimensions is $10^{10}$.** Above ~4 dimensions, grid methods are dead and you need scattered methods, sparse grids, or a learned model. → [[machine-learning/index|ML]]

## Practical notes
<!-- bite: d67c5346-a428-4aea-a66c-08143e67565d -->

**Plot the fit against the data.** Always. **Residual plots reveal structure the $R^2$ hides** — systematic curvature in the residuals means your model form is wrong, regardless of how good the fit statistic looks.

**Never fit a high-degree polynomial to equally-spaced data.** Runge. Use splines.

**Watch for overshoot** near sharp transitions — cubic splines ring. PCHIP if monotonicity matters.

**Normalise your inputs before fitting a polynomial.** Fitting in $x$ ranging over $[1000, 1010]$ produces a Vandermonde matrix with $\kappa \approx 10^{20}$. **Shift and scale to $[-1,1]$ first** — this alone fixes most polynomial-fitting failures.

**Use the library.** `scipy.interpolate` (`CubicSpline`, `PchipInterpolator`, `interp1d`, `RBFInterpolator`), `numpy.polynomial.chebyshev` — and note `numpy.polyfit` warns about conditioning for a reason.

**Count your parameters.** Fitting 10 parameters to 12 points is not a fit, it's memorisation. → [[machine-learning/05-model-evaluation/index|Model Evaluation]]

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/09a-lagrange-interpolation-by-hand|09a — Lagrange Interpolation by Hand]]: the Lagrange formula worked by hand, with its error bound.

---

## Related
<!-- bite: f39ddd29-2de4-4564-a378-a881afe11a77 -->
- [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|Numerical Integration]] — built on interpolation
- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems]] — least squares solved properly
- [[machine-learning/06-classical-ml/index|Classical ML]] — regression as statistical fitting
- [[mathematics/07-applied-and-computational/01-numerical-methods/09a-lagrange-interpolation-by-hand|Lagrange Interpolation by Hand]] and [[mathematics/07-applied-and-computational/01-numerical-methods/10-newtons-divided-difference-interpolation|Newton's Divided-Difference Interpolation]] — the formulas worked by hand
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 4c40c4e8-db48-4d68-99d9-07d1f0f7487a -->

**Level:** Intermediate. **Covers:** Fitting a function through data, why high-degree polynomials fail, and the difference between passing through points and getting close to them.
