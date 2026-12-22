---
id: 341c25f8-d2ba-4852-ae38-7afa9e032052
---

# Practice Exercises

**These exercises turn the numerical methods into short scripts you write and run yourself.**

## What these exercises need
<!-- bite: 6211cdc3-151f-4a6a-8350-fb8a9e79bee7 -->

What do you need?

Each exercise is a short script, a few dozen lines long. Python with `numpy`/`matplotlib` is easiest, but pure Python works for most, and the arithmetic is the same in any language.

Solutions with measured results in [[mathematics/07-applied-and-computational/01-numerical-methods/22-practice-exercises-solutions|22 — Practice Exercises: Solutions]].

## Part A — Error and conditioning (lessons 01–03)
<!-- bite: 939e0b7f-3701-4775-93bb-bf11b39ff4e6 -->

**1. Plot the U-curve.**
Approximate $f'(1)$ for $f(x)=\sin x$ with the forward difference $(f(x+h)-f(x))/h$, for $h = 10^{-1}$ down to $10^{-16}$. Plot absolute error against $h$ on log axes.
**Done when:** you have a clear **V shape**, you can name which error dominates on each arm, and you can predict where the minimum sits from machine epsilon alone — *before* looking at your plot → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]].

**2. Break the quadratic formula.**
Solve $x^2 + 10^8 x + 1 = 0$ with the textbook formula. Compare the small root against the algebraically equivalent stable form $x = -2c/(b + \sqrt{b^2-4ac})$.
**Done when:** the naive small root is visibly wrong, you can quantify the relative error, and you can name the mechanism that destroyed it → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]].

**3. Lose digits to conditioning.**
Build the $n \times n$ Hilbert matrix $H_{ij} = 1/(i+j+1)$. Set $x = (1,1,\dots,1)$, compute $b = Hx$, then solve $Hx' = b$ and measure $\|x' - x\|_\infty$, for $n = 5, 8, 10, 12$.
**Done when:** you can state roughly how many correct digits survive at each $n$, and relate that number to $\log_{10}\kappa(H)$ → [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2|Linear Systems 2]].

**4. Make addition non-associative.**
Sum $10^7$ copies of `0.1` left-to-right, then in reverse, then sorted ascending, then with Kahan summation. Compare all four against the exact answer.
**Done when:** you have four different results, and can order them by accuracy *and explain the ordering* → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]].

---

## Part B — Solving things (lessons 04–09)
<!-- bite: 5cb243a9-c325-47d2-b4b0-cb9ef4d42070 -->

**5. Race the root-finders.**
Find a root of $x^3 - 2x - 5$ with bisection, Newton, and secant from the same bracket. Count iterations to $10^{-12}$.
**Done when:** you can state the convergence order of each from your own iteration counts — the error should roughly *square* each step for Newton → [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]].

**6. Break Newton three ways.**
Make Newton fail: (a) start where $f'(x_0) \approx 0$, (b) find a cycle, (c) use a root of multiplicity 2 and watch convergence degrade.
**Done when:** you have all three failures reproduced, and for (c) you can say what the convergence order dropped to and why → [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]].

**7. Pivot, or don't.**
Implement Gaussian elimination **without** pivoting. Solve a system whose first pivot is tiny but nonzero (e.g. $10^{-20}x + y = 1$, $x + y = 2$). Then add partial pivoting.
**Done when:** the unpivoted version returns a badly wrong answer on a *well-conditioned* system, which is the point — **this is an algorithm failure, not a conditioning failure** → [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]].

---

## Part C — Approximation and integration (lessons 12–15)
<!-- bite: c94e7b28-96a9-446d-ba41-5438b74803c4 -->

**8. Reproduce Runge's phenomenon.**
Interpolate $f(x) = 1/(1+25x^2)$ on $[-1,1]$ with polynomials through 5, 10, and 20 **equally spaced** points. Plot. Then repeat at **Chebyshev** nodes.
**Done when:** the equally-spaced error *grows* with more points while the Chebyshev error shrinks. **More data made it worse — that's the lesson** → [[mathematics/07-applied-and-computational/01-numerical-methods/12-interpolation-and-approximation-1|note 08]].

**9. Do a convergence study.**
Integrate $\int_0^1 e^x dx$ with the trapezoid rule and with Simpson's, halving $h$ five times. Compute the ratio of successive errors.
**Done when:** the ratios sit near 4 (trapezoid, $O(h^2)$) and 16 (Simpson, $O(h^4)$). **This is the single most useful habit in the domain** — if your ratio isn't what the theory promises, your implementation is wrong → [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|note 10]].

**10. Defeat a quadrature rule.**
Integrate something with a singularity ($1/\sqrt{x}$ on $[0,1]$) and something oscillatory ($\sin(100x)$) with your fixed-step rules.
**Done when:** you can say *why* each fails and name the class of method that handles it → [[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/index|note 10]].

---

## Part D — Dynamics and optimisation (lessons 16–20)
<!-- bite: 05ea5c7b-1d50-40e8-b7f2-23fad91dbae1 -->

**11. Hit the stiffness wall.**
Integrate $y' = -1000(y - \cos t) - \sin t$ with explicit RK4 at fixed steps, and with an implicit/adaptive stiff solver. Count steps and compare stability.
**Done when:** the explicit method either explodes or needs orders of magnitude more steps, and you can state the stability condition that forced it → [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|note 11]].

**12. Watch conditioning wreck an optimiser.**
Minimise the Rosenbrock function from $(-1.2, 1)$ with plain gradient descent and with a quasi-Newton method (BFGS). Count iterations.
**Done when:** you have both counts, and can explain the difference in terms of the Hessian's condition number rather than "BFGS is better" → [[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-1|note 13]] · [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|Eigenvalues 1]].

## Seeing exercise 12's valley
<!-- bite: 08b58d5a-f7f4-4b73-84f5-868c918665de -->

![Contour map of the Rosenbrock function (1 − x)² + 100(y − x²)²: a long curved valley along y = x², the start (−1.2, 1) with f = 24.2 and the minimum (1, 1) with f = 0. No paths drawn](../../images/sweep-practice-rosenbrock.svg)

The Rosenbrock function $f = (1 - x)^2 + 100(y - x^2)^2$ for exercise 12. Its minimum, $f = 0$, is at $(1, 1)$, at the end of a long curved valley along $y = x^2$. You start at $(-1.2, 1)$, where $f = 24.2$. The paths are yours to draw.

---

## The habit worth keeping
<!-- bite: 2a01e99b-8a8a-4edb-b1d7-44d7d94c0d4a -->

**Every numerical result deserves the question: how would I know if this were wrong?**

The three cheap answers, and you should reach for one of them by reflex: **a convergence study** (does the error fall at the promised rate?), **a known case** (does it get the analytic answer right?), and **a residual check** (does $\|Ax - b\|$ actually shrink?).

## Related
<!-- bite: 160fd441-3b03-4f0f-974f-e2a0f3e00a1d -->
- [[mathematics/07-applied-and-computational/01-numerical-methods/22-practice-exercises-solutions|Solutions]] — with measured results
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|the course]]
- [[computer-architecture/14-practice-exercises|architecture exercises]] — where the floating point lives

## About this lesson
<!-- bite: fcb46c96-6319-49ef-bbe5-d786dea74284 -->

**Level:** Intermediate. **Covers:** Twelve short scripts. The common failure in numerical work is a plausible number that is wrong, and only practice builds the instinct to catch it.

*Results in the solutions lesson were measured in August 2026.*
