# Numerical Methods

## What this subject is about

**Numerical methods are ways of getting a close-enough number for a problem that has no exact formula, together with a bound on how far that number can be from the true answer.**

Most equations that describe the real world cannot be solved exactly. There is no formula for the roots of a general fifth-degree polynomial, no antiderivative for $e^{-x^2}$, and no closed-form solution of the Navier–Stokes equations for fluid flow. So we approximate: we take small steps, repeat a guess until it settles, or add up many thin strips.

Anyone can produce a number this way. The hard part is knowing how wrong it is, because a bad numerical answer looks exactly like a good one. That is why every lesson here pairs a method with its error.

These methods run underneath a lot of other work: finite element analysis in [[continuum-mechanics/19-computational-methods-and-fem|continuum mechanics]], [[control-theory/82-digital-control-1|digital control]], [[robotics/08-inverse-kinematics|inverse kinematics]] and [[robotics/14-state-estimation-and-filtering|Kalman filters]] in robotics, and [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|optimisation in machine learning]].

## By the end you'll be able to

- tell rounding error from truncation error, and pick a step size that balances them;
- find roots of equations by bisection, Newton's method, the secant method and fixed-point iteration;
- solve linear systems by elimination with pivoting, LU and iterative methods, and say when the answer can't be trusted;
- find eigenvalues with the power method and the QR algorithm;
- build difference tables and interpolate with Lagrange's and Newton's formulas;
- integrate numerically with the trapezoidal rule, Simpson's rules and Gaussian quadrature;
- step ordinary differential equations forward with Euler, Heun and Runge–Kutta 4, and spot stiffness;
- set up finite-difference schemes for partial differential equations and check them against the stability condition;
- run gradient descent and its relatives, and explain why some problems make them slow.

## Lessons

Lesson 03 is the base for everything after it. The "by hand" lessons work each method through as a table on paper.

1. [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|01 — Why Numerical Methods 1: Two Kinds of Error]]: truncation and rounding error, a forward-difference slope and its error, and the best step size.
2. [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|02 — Why Numerical Methods 2: Conditioning, Stability and Order]]: conditioning and stability, Wilkinson's polynomial, and reading the order of convergence or accuracy from a method's errors.
3. [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|03 — Floating Point and Error 1: Storing Numbers and Cancellation]]: machine epsilon, the gaps between stored numbers, catastrophic cancellation and accurate summation.
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|03 — Floating Point and Error 2: How Error Travels]]: the condition number, forward and backward error, NaN and habits for floating-point code.
4. [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|04 — Root Finding 1: Bisection and Newton's Method]]: bisection and its step count, Newton's method and how fast its error shrinks, and when Newton fails.
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|04 — Root Finding 2: Secant, Hybrids and Systems]]: the secant method, counting cost in evaluations, Brent's method, Newton for systems and stopping tests.
5. [[mathematics/07-applied-and-computational/01-numerical-methods/05-root-finding-by-hand|05 — Root Finding by Hand]]: iteration tables and the four methods side by side.
6. [[mathematics/07-applied-and-computational/01-numerical-methods/06-fixed-point-aitken-and-systems|06 — Fixed-Point Iteration, Aitken and Newton for Systems]]
7. [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|07 — Linear Systems 1: LU, Pivoting and Cholesky]]: why you never invert the matrix, LU and triangular solves, pivoting, Cholesky, QR and SVD.
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|07 — Linear Systems 2: Conditioning, Sparse and Iterative Solvers]]: the condition number, the normal equations, residual versus error, sparse storage, conjugate gradient and preconditioning.
8. [[mathematics/07-applied-and-computational/01-numerical-methods/08-elimination-and-iterative-solvers|08 — Elimination with Pivoting, Jacobi and Gauss–Seidel]]
9. [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|09 — Eigenvalues 1: the Power Method and the QR Algorithm]]: why not the characteristic polynomial, the power method and its speed, and the QR algorithm with shifts.
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-2|09 — Eigenvalues 2: Shifts, Sensitivity, Sparse Problems and the SVD]]: inverse iteration, why `eigh` beats `eig`, Lanczos and Arnoldi, and the SVD.
10. [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|10 — Finite Difference Operators]]: the shift, forward, backward and central difference operators, difference tables, and derivative formulas with their errors.
11. [[mathematics/07-applied-and-computational/01-numerical-methods/11-difference-equations-1|11 — Difference Equations 1: First-Order and Second-Order Homogeneous]]: order, the Δ-to-E rewrite, fixed points, and the auxiliary equation with distinct, repeated and complex roots.
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-difference-equations-2|11 — Difference Equations 2: Non-Homogeneous Equations and Stability]]: particular solutions, resonance, stability from the roots, and parasitic roots of step rules.
12. [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|12 — Interpolation and Approximation 1: Polynomials Through Points]]: interpolating or fitting, Lagrange and barycentric forms, the Runge phenomenon and Chebyshev points.
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2|12 — Interpolation and Approximation 2: Splines, Least Squares and Choosing a Fit]]: cubic splines, least squares by hand, outliers and ridge, and why extrapolation is risky.
13. [[mathematics/07-applied-and-computational/01-numerical-methods/13-lagrange-interpolation-by-hand|13 — Lagrange Interpolation by Hand]]
14. [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|14 — Newton's Divided-Difference Interpolation]]: divided-difference tables, Newton's forward and backward formulas, Aitken's algorithm and inverse interpolation.
15. [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|15 — Numerical Integration]]: Riemann sums, Newton–Cotes and Simpson's rules, Gaussian quadrature, adaptive rules and Monte Carlo.
16. [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|16 — Ordinary Differential Equations 1: Euler, Runge–Kutta and Adaptive Steps]]: first-order systems, Euler, RK4 and adaptive step-size control.
    - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|16 — Ordinary Differential Equations 2: Stiffness, Energy and Boundary Values]]: stability limits and stiff solvers, why orbital mechanics uses Verlet, and shooting.
17. [[mathematics/07-applied-and-computational/01-numerical-methods/17-euler-heun-and-rk4-by-hand|17 — Euler, Heun and Runge–Kutta 4 by Hand]]
18. [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1|18 — Partial Differential Equations 1: Classifying and Finite Differences]]: elliptic, parabolic and hyperbolic equations, the explicit heat scheme, the CFL condition and implicit steps.
    - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2|18 — Partial Differential Equations 2: Finite Volumes, Finite Elements and Checking]]: conservation, the weak form, boundary conditions and manufactured solutions.
19. [[mathematics/07-applied-and-computational/01-numerical-methods/19-finite-differences-for-pdes-by-hand|19 — Finite Differences for PDEs by Hand]]
20. [[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-1|20 — Numerical Optimisation 1: Gradient Descent and Newton's Method]]: gradient descent and conditioning, line search, Newton and quasi-Newton methods.
    - [[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-2|20 — Numerical Optimisation 2: Stochastic, Constrained and Global]]: SGD and Adam, penalties and KKT conditions, convexity and global search.

## Practice

- [[mathematics/07-applied-and-computational/01-numerical-methods/21-practice-exercises|21 — Practice Exercises]]: twelve short scripts, including the finite-difference error curve, catastrophic cancellation, Hilbert-matrix conditioning, Runge's phenomenon and convergence studies.
- [[mathematics/07-applied-and-computational/01-numerical-methods/22-practice-exercises-solutions|22 — Practice Exercises — Solutions]]: worked answers with measured results. Try the exercises first.
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: hand calculations in the style of the GEG 412 papers, with worked answers.

## Ideas to carry away

1. Conditioning belongs to the problem; stability belongs to the method. When an answer is bad, this tells you whether to change the code or restate the problem ([[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|02]]).
2. Smaller steps eventually make things worse: truncation error falls, rounding error rises, and the best step is around $\sqrt{\epsilon}$ ([[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|01]]).
3. Multiplying and dividing never lose relative precision, but subtracting two nearly equal numbers can lose all of it ([[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|03]]).
4. Don't invert a matrix to solve $Ax = b$; solve it directly. That is about three times cheaper, more accurate, and keeps a sparse matrix sparse ([[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|07]]).
5. Don't form the normal equations for least squares, because that squares the condition number. Use QR or SVD ([[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|07]]).
6. A condition number of $\kappa = 10^k$ costs you about $k$ digits, and a small residual doesn't mean a small error ([[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|07]]).
7. Don't fit a high-degree polynomial through equally spaced points: by Runge's phenomenon, more points make it worse ([[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|12]]).
8. An $n$-point Gaussian rule is exact for polynomials up to degree $2n-1$, twice what equal spacing gives ([[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|15]]).
9. In a stiff system the fastest-changing part sets your step size even after it has died away, so switch to an implicit method ([[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|16]]).
10. The CFL condition says information must not travel more than one grid cell per time step, and for the heat equation $\Delta t \propto \Delta x^2$ makes explicit refinement expensive ([[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1|18]]).
11. Slow gradient descent is usually a conditioning problem, not a learning-rate problem, which is why feature scaling matters ([[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-1|20]]).
12. The method of manufactured solutions checks a whole solver: pick the answer, work out the source term that produces it, and test the code against it ([[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-2|18]]).

## About this subject

- **Level:** intermediate to advanced. Lessons 09 and 18 are the hardest.
- **Before you start:** calculus, especially Taylor series (nearly every method and error bound comes from cutting one short), [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|linear algebra]], and [[computer-architecture/02-data-representation|how computers store numbers]].
- **University course:** GEG 412 (formerly GEG 402); the "by hand" lessons and the question bank follow its papers.
- **Not written yet:** lesson 11, complex analysis and contour methods, FFT and spectral methods, interval and arbitrary-precision arithmetic, numerical linear algebra at very large scale, and uncertainty quantification.
- **Further reading:** Trefethen and Bau, *Numerical Linear Algebra*; Press et al., *Numerical Recipes*; LeVeque for finite differences and PDEs; Nocedal and Wright for optimisation.

## Related

- [[continuum-mechanics/index|Continuum mechanics]] and [[control-theory/index|control theory]]: finite elements, fluid flow and discretising controllers.
- [[robotics/index|Robotics]]: inverse kinematics, Kalman filtering and integrating the equations of motion.
- [[gpu-and-parallel-computing/index|GPU and parallel computing]]: where large linear algebra actually runs.
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|Linear algebra, calculus and optimisation for ML]]
