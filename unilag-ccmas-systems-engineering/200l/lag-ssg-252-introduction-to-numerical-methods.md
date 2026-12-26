---
id: e99eb775-0e5a-4faf-b003-8ed87e311cf6
kind: guide
---

# LAG-SSG 252: Introduction to Numerical Methods

**This page is the contents of LAG-SSG 252: every topic in the course content, the lessons that teach it, and every part of each lesson you read.**

- **Level:** 200 Level, second semester
- **Units:** 2
- **Status:** Compulsory

## Topics

Read the topics in order. Under each topic is every part you read, in the order the lessons teach it, and each one links straight to it. Where a line says *worked examples*, start at the first one and work through them all.

1. **[[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Why numerical methods; basic concepts]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1#What numerical methods are|What numerical methods are]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1#Where numerical methods are used|Where numerical methods are used]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1#Truncation error|Truncation error]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1#Worked example 1: the slope with a step of 0.5|Worked examples]] (3)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1#Rounding error|Rounding error]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1#Worked example 4: a step too small to see|Worked examples]] (2)
2. **[[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Errors, their propagation and round-off]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#What floating point is|What floating point is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Machine epsilon|Machine epsilon]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Worked example 1: the gap near a million|Worked example 1: the gap near a million]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Comparing two floats|Comparing two floats]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Catastrophic cancellation|Catastrophic cancellation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Worked example 2: the small root on a 4-figure calculator|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Other cancellations and their fixes|Other cancellations and their fixes]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Summation|Summation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Worked example 4: ten small numbers swallowed|Worked example 4: ten small numbers swallowed]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1#Kahan and pairwise summation|Kahan and pairwise summation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#What error propagation is|What error propagation is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#The condition number|The condition number]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Worked example 1: the exponential at x = 10|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Condition numbers worth knowing|Condition numbers worth knowing]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Worked example 3: the logarithm near 1 and near 20|Worked example 3: the logarithm near 1 and near 20]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Forward and backward error|Forward and backward error]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Worked example 4: how far off is ln 1.01|Worked example 4: how far off is ln 1.01]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Special values|Special values]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2#Habits for floating-point code|Habits for floating-point code]]
3. **[[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Solving non-linear equations: bisection, Newton-Raphson and secant methods]]**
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
4. **[[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|Interpolation and polynomial approximation: Lagrange and least squares]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#What interpolation is|What interpolation is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#Two different jobs|Two different jobs]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#Worked example 1: linear interpolation|Worked example 1: linear interpolation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#Polynomial interpolation|Polynomial interpolation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#Worked example 2: a Lagrange polynomial by hand|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#The Runge phenomenon|The Runge phenomenon]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1#Worked example 4: three points that miss the bump|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#What splines and least squares are|What splines and least squares are]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Splines|Splines]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Spline variants worth knowing|Spline variants worth knowing]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Worked example 1: a natural spline through three points|Worked example 1: a natural spline through three points]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Least squares|Least squares]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Worked example 2: a least-squares line by hand|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Robust fits and regularisation|Robust fits and regularisation]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Worked example 4: ridge by hand|Worked example 4: ridge by hand]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Choosing a fit|Choosing a fit]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#Worked example 5: two models, one data set|Worked example 5: two models, one data set]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-2#More than one input|More than one input]]
5. **[[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation|Newton's divided difference interpolation]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#What Newton's form is|What Newton's form is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Divided differences|Divided differences]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Worked example 1: a divided-difference table|Worked example 1: a divided-difference table]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#The next term estimates the error|The next term estimates the error]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Equal steps: Newton's forward and backward formulas|Equal steps: Newton's forward and backward formulas]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Worked examples 2 and 3: forward and backward|Worked examples 2 and 3: forward and backward]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Aitken's algorithm|Aitken's algorithm]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Worked example 4: an Aitken table|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/14-newtons-divided-difference-interpolation#Your turn: one more forward estimate|Your turn: one more forward estimate]]
6. **[[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators|Finite difference approximations and numerical differentiation]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#What the operators work on|What the operators work on]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#The six operators|The six operators]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#How they relate|How they relate]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#Worked example 1: proving operator relations|Worked example 1: proving operator relations]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#Difference tables|Difference tables]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#Worked example 2: a difference table|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#Derivatives from differences|Derivatives from differences]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#Worked example 4: the formulas on the exponential|Worked example 4: the formulas on the exponential]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/10-finite-difference-operators#Your turn: derivatives from a table|Your turn: derivatives from a table]]
7. **[[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1|Numerical integration: Newton-Cotes formulas and Gaussian quadrature]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#What quadrature is|What quadrature is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#Newton–Cotes rules|Newton–Cotes rules]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#Why Simpson's rule is free accuracy|Why Simpson's rule is free accuracy]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#Worked example 1: Simpson against the trapezoid|Worked examples]] (3)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#Gaussian quadrature|Gaussian quadrature]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#Gauss on any interval|Gauss on any interval]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-1#Worked example 4: two-point Gauss on [1, 3]|Worked example 4: two-point Gauss on [1, 3]]]
8. **[[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Numerical solution of ODEs: Euler, Runge-Kutta and predictor-corrector methods]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#What solving an ODE numerically is|What solving an ODE numerically is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Higher-order ODEs as first-order systems|Higher-order ODEs as first-order systems]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 1: a second-order ODE as a system|Worked example 1: a second-order ODE as a system]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Euler's method|Euler's method]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 2: three Euler steps|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Runge–Kutta|Runge–Kutta]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 4: one RK4 step|Worked example 4: one RK4 step]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Adaptive step size|Adaptive step size]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1#Worked example 5: resizing the step|Worked example 5: resizing the step]]
9. **[[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1|Numerical solution of PDEs: finite difference methods]]**
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#What solving a PDE numerically is|What solving a PDE numerically is]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Classification decides everything|Classification decides everything]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Worked example 1: classifying three PDEs|Worked example 1: classifying three PDEs]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Finite differences|Finite differences]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Worked example 2: the three-point second derivative|Worked examples]] (2)
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#The CFL condition|The CFL condition]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Worked example 4: what refining the grid costs|Worked example 4: what refining the grid costs]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Implicit schemes and Crank–Nicolson|Implicit schemes and Crank–Nicolson]]
   - [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1#Worked example 5: one backward Euler step at r = 1|Worked example 5: one backward Euler step at r = 1]]
10. **[[finite-element-method/index|Finite element methods]]**
   - [[finite-element-method/index#What the finite element method is|What the finite element method is]]
   - [[finite-element-method/index#Where to start|Where to start]]
   - [[finite-element-method/index#Test yourself|Test yourself]]
   - [[finite-element-method/index#About this course|About this course]]
11. **[[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2|Stopping criteria, stability and convergence]]**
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
12. **[[languages/11-matlab/03-programming-in-matlab|Programming numerical methods in MATLAB]]**
   - [[languages/11-matlab/03-programming-in-matlab#What programming in MATLAB is|What programming in MATLAB is]]
   - [[languages/11-matlab/03-programming-in-matlab#Where we stopped|Where we stopped]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 1: the matrix is the number — sizes first|Step 1: the matrix is the number — sizes first]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 2: indexing with two numbers, one number, and end|Step 2: indexing with two numbers, one number, and end]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 3: operators — matrix rules, or element by element|Step 3: operators — matrix rules, or element by element]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 3: operators: powers and the two transposes|Step 3: operators: powers and the two transposes]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 4: the colon builds ranges — including empty ones|Step 4: the colon builds ranges — including empty ones]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 5: logical indexing selects by test, in place|Step 5: logical indexing selects by test, in place]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 6: control flow steers the whole-table work|Step 6: control flow steers the whole-table work]]
   - [[languages/11-matlab/03-programming-in-matlab#Step 6: control flow: conditions pick one branch|Step 6: control flow: conditions pick one branch]]
   - [[languages/11-matlab/03-programming-in-matlab#Worked example 1: indexing and end on the thread table|Worked examples]] (5)
   - [[languages/11-matlab/03-programming-in-matlab#The MATLAB in this lesson|The MATLAB in this lesson]]

## About this page

The details come from the University of Lagos Department of Systems Engineering student handbook for the B.Eng. Systems Engineering programme (2024–2026), which follows the CCMAS curriculum. Where one line of the course content named several topics, they are split or grouped so each line stands alone, and the topics are listed in the order you learn them. A topic whose lesson isn't written yet opens its Coming soon page.

Back to [[unilag-ccmas-systems-engineering/index|all courses]].
