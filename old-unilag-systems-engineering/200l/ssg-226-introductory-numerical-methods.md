---
id: 16b08efd-ef88-4993-8d7a-f45cb67a8a11
kind: guide
---

# SSG 226: Introductory Numerical Methods

**This page is the contents of SSG 226: every topic in the course outline, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 200 Level, second semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Solving algebraic and transcendental equations by iteration]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#What root finding is|What root finding is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#Bisection|Bisection]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#Worked example 1: how many bisection steps|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#Newton's method|Newton's method]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#Worked example 3: two Newton steps|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#When Newton fails|When Newton fails]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1#Worked example 5: a double root slows Newton down|Worked example 5: a double root slows Newton down]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#What the secant method is|What the secant method is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Worked example 1: two secant steps|Worked example 1: two secant steps]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Counting the cost|Counting the cost]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Worked example 2: Newton against secant, per evaluation|Worked example 2: Newton against secant, per evaluation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Hybrid methods: what to use in practice|Hybrid methods: what to use in practice]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Newton for systems of equations|Newton for systems of equations]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Worked example 3: Newton on a circle and a hyperbola|Worked example 3: Newton on a circle and a hyperbola]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Making Newton safe in several dimensions|Making Newton safe in several dimensions]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#When to stop|When to stop]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2#Worked example 4: a residual test fooled by scaling|Worked example 4: a residual test fooled by scaling]]
2. **[[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Solving systems of linear equations]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#What solving a linear system is|What solving a linear system is]]
3. **[[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Iterative methods]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Iterative solvers|Iterative solvers]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Preconditioning|Preconditioning]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Worked example 5: counting CG steps|Worked example 5: counting CG steps]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Choosing a solver|Choosing a solver]]
4. **[[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Ill-conditioning]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#What the condition number is|What the condition number is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Worked example 1: a condition number by hand|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#What makes a system ill-conditioned|What makes a system ill-conditioned]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Worked example 3: the normal equations break|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2#Sparse systems and direct sparse solvers|Sparse systems and direct sparse solvers]]
5. **[[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Methods of matrix inversion]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#Never invert the matrix|Never invert the matrix]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#LU decomposition|LU decomposition]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#Worked example 1: factoring a 3 × 3 matrix|Worked examples]] (3)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#Pivoting|Pivoting]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#Worked example 4: a tiny pivot in double precision|Worked example 4: a tiny pivot in double precision]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#Cholesky: LU for symmetric positive definite matrices|Cholesky: LU for symmetric positive definite matrices]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#Worked example 5: a Cholesky factor by hand|Worked example 5: a Cholesky factor by hand]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1#QR and SVD|QR and SVD]]
6. **[[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Finding eigenvalues numerically]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#What finding eigenvalues numerically is|What finding eigenvalues numerically is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#Why not the characteristic polynomial|Why not the characteristic polynomial]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#Worked example 1: eigenvalues of a 2 × 2 by hand|Worked example 1: eigenvalues of a 2 × 2 by hand]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#The power method|The power method]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#Worked example 2: three power steps by hand|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#The QR algorithm|The QR algorithm]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#Worked example 4: one QR step by hand|Worked example 4: one QR step by hand]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1#Making QR practical|Making QR practical]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#What targeting and trusting eigenvalues is|What targeting and trusting eigenvalues is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#Inverse iteration and shifts|Inverse iteration and shifts]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#Worked example 1: inverse iteration with a shift|Worked example 1: inverse iteration with a shift]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#Symmetric is much easier|Symmetric is much easier]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#Worked example 2: the same nudge, two matrices|Worked example 2: the same nudge, two matrices]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#Large sparse problems|Large sparse problems]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#The SVD|The SVD]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2#Worked example 3: an SVD by hand|Worked examples]] (2)
7. **[[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators|Finite differences]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#What the operators work on|What the operators work on]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#The six operators|The six operators]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#How they relate|How they relate]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#Worked example 1: proving operator relations|Worked example 1: proving operator relations]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#Difference tables|Difference tables]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#Worked example 2: a difference table|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#Derivatives from differences|Derivatives from differences]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#Worked example 4: the formulas on the exponential|Worked example 4: the formulas on the exponential]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators#Your turn: derivatives from a table|Your turn: derivatives from a table]]
8. **[[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1|Difference equations]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#What a difference equation is|What a difference equation is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#Order and the shift operator|Order and the shift operator]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#Worked example 1: from Δ form to a recurrence|Worked example 1: from Δ form to a recurrence]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#First-order equations|First-order equations]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#Worked example 2: paying off a loan|Worked example 2: paying off a loan]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#Second-order homogeneous equations|Second-order homogeneous equations]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-1#Worked example 3: two different roots|Worked examples]] (3)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#What a non-homogeneous equation adds|What a non-homogeneous equation adds]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Choosing the trial|Choosing the trial]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Worked example 1: a constant forcing|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#When the forcing matches a root|When the forcing matches a root]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Worked example 3: resonance|Worked example 3: resonance]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Stability|Stability]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Worked example 4: inside or outside the circle|Worked example 4: inside or outside the circle]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Step rules are difference equations|Step rules are difference equations]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/08-difference-equations-2#Worked example 5: the parasitic root|Worked example 5: the parasitic root]]
9. **[[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1|Interpolation]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#What interpolation is|What interpolation is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#Two different jobs|Two different jobs]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#Worked example 1: linear interpolation|Worked example 1: linear interpolation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#Polynomial interpolation|Polynomial interpolation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#Worked example 2: a Lagrange polynomial by hand|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#The Runge phenomenon|The Runge phenomenon]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-1#Worked example 4: three points that miss the bump|Worked examples]] (2)
10. **[[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2|Splines]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#What splines and least squares are|What splines and least squares are]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Splines|Splines]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Spline variants worth knowing|Spline variants worth knowing]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Worked example 1: a natural spline through three points|Worked example 1: a natural spline through three points]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Least squares|Least squares]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Worked example 2: a least-squares line by hand|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Robust fits and regularisation|Robust fits and regularisation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Worked example 4: ridge by hand|Worked example 4: ridge by hand]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Choosing a fit|Choosing a fit]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#Worked example 5: two models, one data set|Worked example 5: two models, one data set]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/09-interpolation-and-approximation-2#More than one input|More than one input]]
11. **[[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1|Numerical integration of the error function and elliptic integrals]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#What quadrature is|What quadrature is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#Newton–Cotes rules|Newton–Cotes rules]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#Why Simpson's rule is free accuracy|Why Simpson's rule is free accuracy]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#Worked example 1: Simpson against the trapezoid|Worked examples]] (3)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#Gaussian quadrature|Gaussian quadrature]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#Gauss on any interval|Gauss on any interval]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1#Worked example 4: two-point Gauss on [1, 3]|Worked example 4: two-point Gauss on [1, 3]]]

## About this page

The details come from the old UNILAG B.Sc. Systems Engineering curriculum. Where one line of the outline named several topics, each one is listed on its own. The topics are listed in the order you learn them, which is not always the order of the official outline. A topic whose lesson isn't written yet opens its Coming soon page. A topic marked *coming soon* gets its parts listed once its lesson is written.

Back to [[old-unilag-systems-engineering/index|all courses]].
