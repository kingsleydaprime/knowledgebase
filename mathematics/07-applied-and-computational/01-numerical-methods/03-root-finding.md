---
id: fb009f3c-bcb1-45c0-b768-9f3654b962b8
---

# Root Finding

Root finding is finding the input that makes a function equal zero when there is no formula to solve it directly. The computer starts with a guess and improves it step by step, which is how calculators and software solve many equations you could not do by hand.

## The problem
<!-- bite: f05f317c-bb78-4d8f-95fd-b50372d92692 -->

$$\text{Find } x \text{ such that } f(x) = 0$$

**Enormously more general than it looks**, because *any* equation rearranges into this form. $x = \cos x$ becomes $x - \cos x = 0$.

**Where it shows up in this vault:**

- **[[robotics/08-inverse-kinematics|Inverse kinematics]]** — find joint angles where the pose error is zero
- **[[control-theory/23-stability-1|Root locus]]** — roots of the characteristic equation
- **Implicit ODE solvers** — each step solves a nonlinear equation → [[mathematics/07-applied-and-computational/01-numerical-methods/11-ordinary-differential-equations|ODEs]]
- **[[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|Optimisation]]** — minimising $f$ means finding a root of $f'$
- Internal rate of return, equilibrium points, break-even analysis

## Seeing a root
<!-- bite: 8632ef98-69b6-4dc3-a4b6-fa95370589c8 -->

![Left: the line y = x and the curve y = cos x cross at x = 0.739. Right: f(x) = x − cos x crosses zero at the same x = 0.739](../../images/sweep-root-problem.svg)

$x = \cos x$ is where $y = x$ meets $y = \cos x$ (left). Rearranged, it is where $f(x) = x - \cos x$ crosses zero (right). Same answer, $x = 0.739$; every method here works on the right-hand picture.

## Bisection
<!-- bite: f707f78f-58bf-442a-b1d0-b4f9ef15f49b -->

**The one that always works.**

**Requires a bracket:** $f(a)$ and $f(b)$ with opposite signs. By the intermediate value theorem, a root lies between them.

```python
while (b - a) > tol:
    c = (a + b) / 2
    if sign(f(c)) == sign(f(a)):  a = c
    else:                          b = c
```

**Each iteration halves the interval.** Error after $n$ steps: $(b-a)/2^n$.

**Guaranteed convergence, linear rate.** To reach $10^{-15}$ from an interval of 1 takes ~50 iterations.

| | |
|---|---|
| **Good** | **cannot fail** if bracketed; needs only sign evaluations; no derivative |
| **Bad** | **slow**; needs a bracket; can't find even-multiplicity roots (no sign change); doesn't generalise to higher dimensions |

> **Use `c = a + (b-a)/2`, not `(a+b)/2`.** The second can overflow for large values and is less accurate. **Same bug as [[computer-architecture/02-data-representation|binary search]]** — and it's the same fix.

## Seeing bisection close in
<!-- bite: 3e886a34-4091-46c8-b046-476695d6c875 -->

![Bisection on x − cos x from [0, 1]: five rows, the bracket halving each time (width 1, 1/2, 1/4, 1/8, 1/16), with midpoints 0.5, 0.75, 0.625, 0.6875, 0.71875 and the root 0.739 always inside](../../images/sweep-root-bisection.svg)

$f(x) = x - \cos x$ on $[0, 1]$: $f(0) = -1$, $f(1) = 0.46$. The midpoints $0.5, 0.75, 0.625, 0.6875, 0.71875$ each keep the half where the sign changes. The width halves every time, $(b - a)/2^n$, and the root $0.739$ never leaves the bar.

## Newton's method
<!-- bite: 8efd64fc-5f71-43ae-a263-6e14f439950f -->

**The one everybody uses.**

$$x_{n+1} = x_n - \frac{f(x_n)}{f'(x_n)}$$

**The geometry:** follow the tangent line at $x_n$ down to the $x$-axis. That's your next guess.

```text
        │    ╱ f(x)
        │   ╱
        │  ╱ ●  ← x_n
        │ ╱ ╱ tangent
   ─────┼────●──────  x_{n+1}
        │
```

**Quadratic convergence** near a simple root:

$$|e_{n+1}| \approx \frac{|f''|}{2|f'|}|e_n|^2$$

**Digits double every iteration.** $10^{-2} \to 10^{-4} \to 10^{-8} \to 10^{-16}$ — **four steps from a rough guess to machine precision**, which is why it dominates.

**And why it fails, which matters just as much:**

**Bad initial guess** → divergence, or convergence to a different root than you wanted.

**$f'(x_n) \approx 0$** → the tangent is nearly flat, the step is enormous, and you're thrown across the number line.

**Cycling** — $f(x) = x^3 - 2x + 2$ from $x_0 = 0$ oscillates between 0 and 1 forever.

**Multiple roots** degrade it to *linear* convergence. (Fixable: $x_{n+1} = x_n - m f/f'$ if you know the multiplicity $m$.)

**Needs $f'$** — analytically, or by automatic differentiation, or approximated.

> **Newton is fast and unreliable. Bisection is slow and certain.** That trade is the whole design space, and **the practical answer is to combine them** — which is what every production root-finder does.

**Newton's fractal** is the vivid demonstration: colour each starting point in the complex plane by which root it converges to, and you get a fractal boundary. **Arbitrarily close starting points converge to different roots.** Sensitivity to the initial guess isn't a rough edge; it's structural.

## Seeing Newton's tangents
<!-- bite: 9f940228-3eb7-4b5a-959b-99e4d2c082f3 -->

![Left: f(x) = x³ − 2x − 5 from x₀ = 3; the tangent at 3 meets the axis at 2.36, the next at 2.127; then 2.0951360 and 2.0945517 with errors 5.8 × 10⁻⁴ and 1.9 × 10⁻⁷. Right: x³ − 2x + 2 from 0; the tangent at 0 points to 1 and the tangent at 1 points back to 0](../../images/sweep-root-newton.svg)

Left: $x^3 - 2x - 5$ from $3$: $f(3) = 16$, $f'(3) = 25$, so $x_1 = 3 - \tfrac{16}{25} = 2.36$. Then $2.127$, $2.0951$, $2.0945517$, errors $0.033$, $0.00058$, $0.00000019$. Right: $x^3 - 2x + 2$ from $0$: $x_1 = 0 - \tfrac{2}{-2} = 1$, then $x_2 = 1 - \tfrac11 = 0$, round for ever.

## Secant method
<!-- bite: a9343aee-c09a-462b-8a8d-f5ee727902a7 -->

**Newton without the derivative** — approximate it from the last two points:

$$x_{n+1} = x_n - f(x_n)\frac{x_n - x_{n-1}}{f(x_n) - f(x_{n-1})}$$

**Superlinear convergence**, order $\phi \approx 1.618$ — the golden ratio, which is a pleasing bit of trivia and follows from the error recurrence.

**One function evaluation per step instead of two** (Newton needs $f$ and $f'$), so **in evaluations-per-digit it often beats Newton** when derivatives are expensive.

**Watch for cancellation** in the denominator as the points converge — $f(x_n) - f(x_{n-1})$ is exactly the near-equal subtraction from [[mathematics/07-applied-and-computational/01-numerical-methods/02-floating-point-and-error|note 02]].

## Seeing the secant
<!-- bite: b1b125bc-3c1a-4a77-9e21-1c093965a80d -->

![Secant method on x³ − 2x − 5 from 2 and 3: the line through (2, −1) and (3, 16) meets the axis at 2.0588; the next line gives 2.0813, then 2.0948, 2.0945494, 2.0945515](../../images/sweep-root-secant.svg)

$x^3 - 2x - 5$ from $2$ and $3$, where $f$ is $-1$ and $16$. The first line gives $x_2 = 3 - 16 \cdot \tfrac{3 - 2}{16 - (-1)} = 2.0588$, the next $2.0813$, then $2.0948$, $2.0945494$, $2.0945515$: one new $f$ per step, no $f'$.

## Hybrid methods — what to actually use
<!-- bite: efd918f3-3fad-4cb2-867a-4cc6f9ef79e0 -->

> **Brent's method is the answer for one-dimensional root finding.** It maintains a bracket (so it **cannot diverge**), and uses inverse quadratic interpolation or the secant method when they're behaving, falling back to bisection when they aren't.
>
> **Superlinear convergence with a guarantee.** This is what `scipy.optimize.brentq`, MATLAB's `fzero`, and Boost's `toms748` implement, and **you should call one of them rather than writing your own.**

**Ridders' method** is a simpler alternative with similar behaviour and is easier to implement if you must.

**The general principle worth carrying beyond this note:** a fast method that can fail, wrapped in a slow method that can't, gives you both. **The same pattern appears in [[control-theory/48-nyquist-1|robust control]] and in optimisation line searches.**

## Systems of equations
<!-- bite: d83f072d-4391-4ea0-8046-c193aa1325e6 -->

**In $n$ dimensions**, $\mathbf{F}(\mathbf{x}) = \mathbf{0}$, Newton becomes:

$$J(\mathbf{x}_n)\,\Delta\mathbf{x} = -\mathbf{F}(\mathbf{x}_n), \qquad \mathbf{x}_{n+1} = \mathbf{x}_n + \Delta\mathbf{x}$$

**with $J$ the Jacobian.** Note you **solve a linear system each iteration** — you don't invert $J$. → [[mathematics/07-applied-and-computational/01-numerical-methods/04-linear-systems|Linear Systems]]

**Everything gets harder:**

**No bracketing exists in $n$ dimensions.** The intermediate value theorem doesn't generalise, so **there's no safety net** — this is the fundamental reason multidimensional root finding is harder than 1-D.

**The Jacobian is $n^2$ evaluations** if approximated by finite differences.

**Near-singular $J$** — the same problem as [[robotics/07-jacobians-and-singularities|singularities in robotics]], and the same fix: **damped least squares / Levenberg–Marquardt**, adding $\lambda I$ to keep the step bounded.

**The practical variants:**

**Line search** — take the Newton *direction* but a shorter step: $\mathbf{x}_{n+1} = \mathbf{x}_n + \alpha\Delta\mathbf{x}$, choosing $\alpha$ so the residual actually decreases. **Turns divergent Newton into convergent Newton**, and costs almost nothing.

**Trust region** — restrict the step to a region where the linear model is believed, adapting the radius based on how well it predicted.

**Broyden's method** — the multidimensional secant: update an approximate Jacobian rather than recomputing it. **Much cheaper per step**, superlinear.

**Continuation / homotopy** — solve an easy problem and deform it into the hard one, tracking the solution. **Genuinely useful when you have no good initial guess**, and it's how hard nonlinear systems in engineering get solved.

## Seeing Newton in two dimensions
<!-- bite: a01f2879-c0b6-400f-9863-ac4e53c7b545 -->

![The circle x² + y² = 4 and the hyperbola xy = 1 cross at (1.932, 0.518) and (0.518, 1.932). From (2, 1), Newton steps to (2, 0.5), (1.93333, 0.51667), (1.93185, 0.51764)](../../images/sweep-root-newton-2d.svg)

$x^2 + y^2 = 4$ and $xy = 1$ cross at $(1.932, 0.518)$ and $(0.518, 1.932)$. From $(2, 1)$: $\mathbf F = (1, 1)$, $J = \begin{pmatrix} 4 & 2 \\ 1 & 2 \end{pmatrix}$, and $J\,\Delta\mathbf x = -\mathbf F$ gives $\Delta\mathbf x = (0, -0.5)$. Then $(1.93333, 0.51667)$, $(1.93185, 0.51764)$.

## Practical notes
<!-- bite: ac8d82f8-9967-4f42-83a6-3ec77b4766f2 -->

**Bracket if you possibly can.** A guaranteed method is worth a lot, and in 1-D you usually can — plot the function, or scan a grid for sign changes.

**Plot it first.** Ten seconds of plotting reveals multiple roots, flat regions, discontinuities and asymptotes — all things that break solvers silently.

**Set a sensible convergence test.** Three options, and they're not equivalent:
- $|f(x)| < \epsilon_f$ — the residual. **Meaningless if $f$ is badly scaled**
- $|x_{n+1}-x_n| < \epsilon_x$ — the step. Can trigger early if convergence stalls
- **Both**, with relative tolerances. What production solvers do

**Always cap the iterations**, and **return a status.** A solver that silently returns garbage on failure is worse than one that errors.

**Scale your variables** so they're $O(1)$. A solver working on a variable of magnitude $10^9$ and one of $10^{-6}$ simultaneously will have tolerance problems.

**Watch for multiple roots** — convergence degrades to linear and the achievable accuracy drops to about $\sqrt{\epsilon}$, because the function is flat near the root. **You cannot do better; the problem is ill-conditioned.** → [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods|Conditioning]]

**Use the library.** `brentq` for bracketed 1-D, `newton` when you have a derivative and a good guess, `fsolve`/`root` for systems, `least_squares` for over-determined problems.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/03a-root-finding-by-hand|03a — Root Finding by Hand]]: every method above run by hand as an iteration table.

---

## Related
<!-- bite: 2c51a2dd-62ae-492f-80a5-dfd3cf52610c -->
- [[mathematics/07-applied-and-computational/01-numerical-methods/04-linear-systems|Linear Systems]] — solved inside every Newton step
- [[mathematics/07-applied-and-computational/01-numerical-methods/13-numerical-optimisation|Numerical Optimisation]] — minimisation is root-finding on the gradient
- [[robotics/08-inverse-kinematics|Inverse Kinematics]] — this, applied
- [[mathematics/07-applied-and-computational/01-numerical-methods/03a-root-finding-by-hand|Root Finding by Hand]] and [[mathematics/07-applied-and-computational/01-numerical-methods/03b-fixed-point-aitken-and-systems|Fixed-Point Iteration, Aitken and Systems]] — every method worked as an iteration table
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 9c1e9df6-2f16-43a2-a934-28e294644502 -->

**Level:** Intermediate. **Covers:** Solving $f(x)=0$ when there's no formula, and why Newton's method is everywhere despite being unreliable.
