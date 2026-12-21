---
id: c5e8f92e-3b18-4934-ba98-d49da8183f9f
---

# Numerical Optimisation

Numerical optimisation is getting a computer to find the lowest point of a function, step by step, when there is no formula for it. It is what happens when a machine learning model trains, and this lesson explains why that training sometimes goes slowly or goes wrong.

## The problem
<!-- bite: e6b7ec4a-2a9b-480d-ad94-8d757c9e505b -->

$$\min_{\mathbf{x}} f(\mathbf{x}) \qquad\text{possibly subject to } g(\mathbf{x}) \leq 0,\ h(\mathbf{x}) = 0$$

**At an unconstrained minimum, $\nabla f = 0$** — so **optimisation is [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|root-finding]] on the gradient**, with the extra requirement that you want a *minimum* rather than any stationary point.

**The second-order condition distinguishes them:** the Hessian $H = \nabla^2 f$ is positive definite at a minimum, negative definite at a maximum, indefinite at a **saddle point.**

## Seeing minima as roots of the gradient
<!-- bite: 59fbfcf3-b00d-4880-a288-394d797104f7 -->

![Top: f(x) = x⁴ − 4x² + x with a low minimum at −1.473, a local maximum at 0.126 and a higher minimum at 1.347. Bottom: f′(x) = 4x³ − 8x + 1 crosses zero at those three x; f″ is positive at the minima and negative at the maximum](../../images/sweep-opt-problem.svg)

$f(x) = x^4 - 4x^2 + x$ (top) and its gradient $f'(x) = 4x^3 - 8x + 1$ (bottom). $f'$ has three roots, $-1.473$, $0.126$ and $1.347$, and $f$ is flat at each. The second derivative $f'' = 12x^2 - 8$ sorts them: positive at $-1.473$ and $1.347$ (minima, $f = -5.44$ and $-2.62$), negative at $0.126$ (a maximum).

## Gradient descent
<!-- bite: 24f357e4-eafe-463b-8397-7244d3173d9d -->

$$\mathbf{x}_{k+1} = \mathbf{x}_k - \alpha\nabla f(\mathbf{x}_k)$$

**Step downhill.** First-order, cheap per step, and **linearly convergent** — which is slow.

**The convergence rate depends on conditioning:**

$$\text{rate} \propto \left(\frac{\kappa - 1}{\kappa + 1}\right)^2, \qquad \kappa = \frac{\lambda_{max}}{\lambda_{min}} \text{ of the Hessian}$$

> **This one formula explains most of what goes wrong in training.**
>
> **$\kappa = 1$** (perfectly spherical bowl) → converges in one step.
> **$\kappa = 1000$** → the classic **zigzag** down a narrow valley, taking thousands of steps.
>
> ```
>    ╭─────────────╮       ill-conditioned valley:
>   ╱  ↘         ╱          steps bounce across the walls
>  │     ↗↘    ╱             and creep along the floor
>   ╲      ↗ ╱
>    ╰──────╯
> ```
>
> **Slow convergence is usually a conditioning problem, not a learning-rate problem** — and no learning rate fixes it, because the same $\alpha$ is too large across the valley and too small along it. → [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Conditioning]]

**Which is why feature scaling matters so much in ML.** Features on wildly different scales produce a badly-conditioned Hessian directly. **Normalising inputs is a conditioning fix**, and it's why it's the first preprocessing step everyone is told to do without always being told why. → [[machine-learning/03-working-with-data/index|Working with Data]]

**Momentum** damps the zigzag by averaging recent directions:

$$\mathbf{v}_{k+1} = \beta\mathbf{v}_k - \alpha\nabla f, \qquad \mathbf{x}_{k+1} = \mathbf{x}_k + \mathbf{v}_{k+1}$$

**Nesterov's accelerated gradient** improves the rate from $O(1/k)$ to $O(1/k^2)$ for convex problems — **provably optimal** for first-order methods.

## Seeing the zigzag
<!-- bite: d9cc1bc1-e757-4022-bc26-b2d07a47b194 -->

![Contours of ½(x² + 10y²), κ = 10, from (10, 1): plain gradient descent zigzags across the valley and needs 69 steps; momentum with β = 0.27 needs 26](../../images/sweep-opt-zigzag.svg)

$f = \tfrac12(x^2 + 10y^2)$, so $\kappa = 10$, from $(10, 1)$ with the best fixed step $\alpha = \tfrac{2}{11}$. Plain descent (red) overshoots across the narrow direction and creeps along the long one: 69 steps to shrink the distance a millionfold. Momentum (green, $\beta = 0.27$) needs 26. On a round bowl, $\kappa = 1$, it takes 1.

## Line search and trust regions
<!-- bite: 962fcba5-a807-477d-885e-835ba8cec484 -->

**Choosing $\alpha$ is the practical difficulty.** Too large diverges; too small crawls.

**Line search** — pick the direction, then search for a good step length along it.

**The Wolfe conditions** are what "good" means: sufficient decrease (Armijo) plus sufficient curvature reduction. **Backtracking line search** — start with $\alpha=1$, halve until Armijo is satisfied — is five lines and dramatically more robust than a fixed step.

**Trust region** — the dual approach. Fix a radius you trust the local model within, minimise the model inside it, then **grow or shrink the radius based on how well the model predicted the actual decrease.**

> **Trust regions handle non-convexity and negative curvature more gracefully than line search**, because they never take an unboundedly large step toward a saddle. **Levenberg–Marquardt is a trust-region method**, and it's the same damping as [[robotics/07-jacobians-and-singularities|damped least squares]] — three fields, one idea.

## Newton and quasi-Newton
<!-- bite: 26539062-d442-48d0-9c35-a44241a85f2e -->

**Newton's method** uses curvature:

$$H\Delta\mathbf{x} = -\nabla f, \qquad \mathbf{x}_{k+1} = \mathbf{x}_k + \Delta\mathbf{x}$$

**Quadratic convergence**, and **it's invariant to linear rescaling** — so the conditioning problem above disappears entirely. Newton doesn't care about your feature scaling.

**The costs:**

**Computing $H$ is $O(n^2)$ entries**; solving is $O(n^3)$. **Impossible for a neural network with $10^9$ parameters.**

**$H$ may be indefinite** away from a minimum, in which case the Newton step heads toward a saddle. **Fixes:** modify $H$ to be positive definite, or use a trust region.

**Quasi-Newton — build up an approximation to $H^{-1}$ from gradients.**

**BFGS** is the standard, and it's excellent for smooth medium-scale problems ($n$ up to thousands). **L-BFGS** stores only the last $m$ updates (typically 5–20) instead of a full matrix — **$O(mn)$ memory**, which makes it viable for large problems.

> **L-BFGS is the default for medium-scale smooth optimisation** and it's what `scipy.optimize.minimize` uses when you don't specify. **It's also why it's *not* used for deep learning** — it needs accurate gradients, and stochastic minibatch gradients are too noisy for the curvature estimate to be meaningful.

## Seeing Newton's step, and its trap
<!-- bite: ccaba17f-f1dc-4b00-ab97-36ed6d3f2635 -->

![Left: on ½(x² + 10y²) the Newton step from (10, 1) lands exactly on the minimum in one step while gradient descent zigzags. Right: on x⁴ − 4x² + x, Newton from 0.3, where f″ < 0, climbs to the local maximum at 0.126](../../images/sweep-opt-newton.svg)

Left: for $\tfrac12(x^2 + 10y^2)$, $H = \begin{pmatrix} 1 & 0 \\ 0 & 10 \end{pmatrix}$ and $\nabla f = (10, 10)$ at $(10, 1)$, so $\Delta\mathbf x = -(10, 1)$: one step to the minimum. Right: on $x^4 - 4x^2 + x$ from $0.3$, where $f'' < 0$, Newton goes straight to the maximum at $0.126$. It finds where $\nabla f = 0$, not which kind.

## Stochastic methods
<!-- bite: 18afc2c4-ab20-4edc-b9ef-8ee9ea6b9d88 -->

**When $f$ is a sum over millions of data points**, computing the full gradient per step is wasteful.

$$f(\mathbf{x}) = \frac{1}{N}\sum_{i=1}^N f_i(\mathbf{x}) \qquad\Longrightarrow\qquad \nabla f \approx \frac{1}{|B|}\sum_{i\in B}\nabla f_i$$

**SGD uses a minibatch estimate.** Noisy, and **vastly cheaper per step** — and progress per unit computation is far better.

**The noise is not purely a cost.** It helps escape saddle points, which dominate high-dimensional non-convex landscapes, and it acts as implicit regularisation.

**The adaptive family:**

**AdaGrad** — per-parameter learning rates scaled by accumulated squared gradients. **The rate decays monotonically and eventually stalls.**

**RMSProp** — exponential moving average instead of a sum, which fixes the stalling.

**Adam** — RMSProp plus momentum, with bias correction. **The default in deep learning**, and it works well enough that most people never change it.

**The honest caveat:** Adam sometimes generalises worse than well-tuned SGD with momentum, and **AdamW** (decoupled weight decay) fixes a genuine bug in how Adam interacts with L2 regularisation. → [[machine-learning/08-deep-learning/index|Deep Learning]]

**Learning rate schedules** — warmup, cosine decay, step decay. **Often worth more than the choice of optimiser**, and consistently underrated.

## Seeing SGD win early and stall
<!-- bite: e60c9dbe-54a8-4d12-8448-00b852bbbba3 -->

![Extra loss against single-point gradients worked out, fitting a line to 1,000 points: after 1,000, full batch is at 0.60 and SGD with batches of 10 at 0.0007; later SGD stalls near 10⁻⁴ and full batch passes it](../../images/sweep-opt-sgd.svg)

Fitting a line to 1,000 points, counting gradients of single points. One full-batch step costs 1,000 of them, and after that its extra loss is still $0.60$. SGD with $|B| = 10$ has taken 100 steps for the same cost and is at $0.0007$. Later SGD stalls at its noise floor, about $10^{-4}$, and full batch passes it. That is why schedules lower the learning rate.

## Constrained optimisation
<!-- bite: 8a29ec4b-1ce4-44ea-b9de-ac9175eb7bf2 -->

**KKT conditions** generalise "gradient is zero" to constrained problems — the gradient of the objective must be a combination of the constraint gradients, with sign conditions on the multipliers.

**The methods:**

**Penalty methods** — add $\mu\|g(\mathbf{x})\|^2$ to the objective. Simple, and **the problem becomes ill-conditioned as $\mu\to\infty$**, which is the classic failure.

**Augmented Lagrangian** — penalty plus explicit multiplier estimates. **Converges without $\mu\to\infty$**, so no conditioning blowup. Much better.

**Interior point / barrier** — add $-\mu\sum\log(-g_i)$ to keep iterates strictly feasible, and reduce $\mu$. **The method behind modern LP and convex solvers**, and it's what made large-scale linear programming practical.

**SQP** — solve a sequence of quadratic subproblems. **Excellent for smooth nonlinear constrained problems**, and what `scipy`'s `SLSQP` implements.

**Projection** — for simple constraints (bounds, a ball, a simplex), just project back after each step. **Cheap and effective when the projection is easy.**

## Convexity
<!-- bite: daab9b55-9a68-4bf8-bbee-0a15161c1283 -->

**The dividing line between "solved" and "hard".**

> **For a convex problem, every local minimum is the global minimum.** Gradient methods find *the* answer, and you can certify optimality via the duality gap.
>
> **For a non-convex problem, you find *a* local minimum and cannot generally know how good it is.**

**Convex problems:** least squares, linear and quadratic programming, logistic regression, SVMs, LASSO, semidefinite programming. **Use a convex solver** (CVXPY, Mosek, ECOS) rather than a general one — it exploits the structure and gives you a certificate.

**Non-convex:** neural networks, most inverse problems, anything combinatorial.

**The empirical result that made deep learning work:** in very high dimensions, **most critical points are saddle points, not bad local minima**, and the local minima that exist tend to have similar loss. **So "stuck in a local minimum" is largely the wrong mental model for neural network training** — the difficulty is saddle points and ill-conditioning, which is why momentum and adaptive methods help.

## Global optimisation
<!-- bite: d1cbeadd-2665-4a4d-9263-7da82194e89b -->

**When you need the global optimum of a non-convex function**, and there's no free lunch here.

**Multi-start** — run a local method from many starting points. **Embarrassingly parallel, and the honest baseline.**

**Simulated annealing** — accept uphill moves with a probability that decreases over time.

**Genetic / evolutionary algorithms** — population-based. Popular, and **frequently outperformed by well-implemented local methods with restarts.**

**Bayesian optimisation** — build a probabilistic surrogate (usually a Gaussian process) and sample where the expected improvement is highest. **The right tool when each evaluation is expensive** — hyperparameter tuning, physical experiments, simulation-based design. → [[machine-learning/05-model-evaluation/index|Model Evaluation]]

**Branch and bound** — for problems with structure that permits pruning. The only family that **proves** global optimality.

> **Be sceptical of metaheuristics.** The literature is full of nature-inspired variants with weak baselines. **Compare against multi-start L-BFGS before believing a new algorithm is better** — it very often isn't.

## Practical notes
<!-- bite: c72e02f0-1ca9-4ad9-95b9-29c74fae7c02 -->

**Scale your variables.** The highest-value single action, and it's the conditioning fix. → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|Scaling]]

**Provide analytic gradients** if you can, or use automatic differentiation. **Finite-difference gradients are $n+1$ function evaluations and inherit the [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|differentiation error floor]]** — accurate to about $\sqrt{\epsilon}$ at best.

**Check your gradient.** Compare against finite differences on a random point. **A gradient bug is the most common cause of an optimiser that mysteriously won't converge**, and this check takes two minutes.

**Exploit structure.** Least squares → use `least_squares` (Levenberg–Marquardt), not a general minimiser. Convex → use a convex solver. Sparse → say so.

**Set sensible convergence criteria** — gradient norm, step size, and function change, with relative tolerances.

**Try several starting points** for non-convex problems, and report the spread rather than the best.

**Watch for the optimiser exploiting a bug.** If the objective goes far below what's physically possible, **you have a bug in the objective, not a great result.** Optimisers are extremely good at finding them.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/15-practice-exercises|15 — Practice Exercises]]: problems that mix the methods of the whole subject.

---

## Related
<!-- bite: b8fcddb0-9206-4de3-b507-9f2d2e4dd998 -->
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|ML Optimisation]] — the same subject from the ML side
- [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]] — minimisation is root-finding on the gradient
- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems]] — solved inside every Newton step
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 4a5733e8-a380-4bb3-b835-6ed5f8fd20be -->

**Level:** Intermediate → Advanced. **Covers:** Finding a minimum. Where numerical methods and machine learning meet, and why conditioning explains most training pathologies.
