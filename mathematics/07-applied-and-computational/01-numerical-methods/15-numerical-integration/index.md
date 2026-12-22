# Numerical Integration

**Working out an area when you cannot do the integral by hand** — which is the normal case, not the exception.

## Reading order

1. [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/01-riemann-sums|Riemann Sums]]: how a continuous integral becomes a finite sum you can actually loop over: step width, sample points, and the left, right, midpoint and trapezoidal rules
2. [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Quadrature Rules 1: Simpson's Rules and Gaussian Quadrature]]: Newton–Cotes rules, Simpson's 1/3 and 3/8 rules, and Gaussian quadrature on any interval
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-2|Quadrature Rules 2: Adaptive, Monte Carlo and Numerical Differentiation]]: adaptive Simpson, singularities, Monte Carlo and the central difference

## The methods, at a glance

| Rule | Where it samples | Error shrinks like |
| :--- | :--- | :--- |
| Left / right rectangle | one end of each strip | $O(h)$ |
| Midpoint | the centre of each strip | $O(h^2)$ |
| Trapezoidal | average of both ends | $O(h^2)$ |
| Simpson's 1/3 | a parabola through three points | $O(h^4)$ |
| Simpson's 3/8 | a cubic through four points | $O(h^4)$ |
| Gauss–Legendre | points chosen to be optimal | exact for degree $2n-1$ |

Riemann Sums covers the first three rows and why the choice of sample point is the whole story; Quadrature Rules 1 covers the rest.

## Related

- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods]]: the whole subject
- [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]]: where the limit definition comes from
- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|ODE solvers]]: each step of which is an integration
