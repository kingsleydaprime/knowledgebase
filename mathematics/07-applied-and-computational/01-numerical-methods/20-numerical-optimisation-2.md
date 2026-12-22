---
id: a6ff3a47-01ca-442c-ac3a-207b84e33cee
---

# Numerical Optimisation 2: Stochastic, Constrained and Global

**Stochastic optimisation steps downhill using the gradient of a small random batch of the data; constrained optimisation finds the lowest point that also obeys given limits; global optimisation looks for the lowest point among many valleys.**

## Before you start
<!-- bite: 91b327ea-84dd-44d1-8c8e-2fd3b5397fb9 -->

[[mathematics/07-applied-and-computational/01-numerical-methods/20-numerical-optimisation-1|Numerical Optimisation 1]] gave you gradient descent, momentum, line search and Newton's method. [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-1|Eigenvalues 1]] is needed to test convexity. You should know what an average and a gradient are.

After this part you will be able to:

1. compute a minibatch gradient and explain why SGD's noise is useful;
2. say what AdaGrad, RMSProp and Adam add;
3. solve a constrained problem by a penalty and by the Lagrange (KKT) condition;
4. test whether a function is convex from its Hessian;
5. choose a global method, and say why to be wary of metaheuristics.

## What stochastic, constrained and global optimisation are
<!-- bite: 22f742c6-bbc4-47d7-a8f5-011832163bba -->

How can a language model learn from a trillion words when computing the gradient over all of them even once would take months?

It never computes the full gradient. Each step uses a small random batch of examples, a noisy but cheap estimate, and takes many more steps for the same work. That is stochastic optimisation. Real problems also come with limits, such as a budget or a maximum stress, and with many valleys, of which you want the deepest.

| Situation | Method family |
|---|---|
| The objective is an average over huge data | SGD, Adam |
| The answer must satisfy limits | penalty, augmented Lagrangian, interior point, SQP |
| The problem is convex | a convex solver, which also certifies the answer |
| Many valleys, and you need the deepest | multi-start, Bayesian optimisation, branch and bound |

## Think of it like this
<!-- bite: fddeb160-508a-403a-bc05-0a290c1dfeed -->

You want to know which way a crowd of a million people is drifting. Asking everyone takes all day; asking ten random people takes a minute and gives a rough but useful answer. Asking ten more next minute, and following the rough answers, gets you where the crowd is going far sooner. That is SGD.

Constraints are like a fence across the hillside: the lowest point you may stand on is often against the fence, not at the bottom of the valley. Global optimisation is like dropping hikers by helicopter into many valleys and keeping whichever reaches the lowest ground.

Where the picture stops working: the people you ask in a crowd are independent. Successive SGD batches all follow the same moving estimate, so its noise never fully averages out unless the step size is lowered.

## Terms used in this part
<!-- bite: 70ad5e1d-89f7-42a1-bb68-52e57cc901d0 -->

1. **Minibatch**: A minibatch is a small random subset of the data used to estimate the gradient for one step.
2. **SGD**: Stochastic gradient descent steps along the minibatch gradient instead of the full gradient.
3. **Adaptive method**: An adaptive method, such as AdaGrad, RMSProp or Adam, gives each parameter its own step size from the history of its gradients.
4. **Penalty method**: A penalty method replaces a constraint with a cost $\mu \times$ (violation)² added to the objective.
5. **Lagrange multiplier**: A Lagrange multiplier $\lambda$ measures how much the best value would improve if the constraint were relaxed a little.
6. **KKT conditions**: The KKT (Karush–Kuhn–Tucker) conditions extend "gradient equals zero" to problems with constraints.
7. **Convex function**: A convex function is one whose graph never bends downwards; its Hessian has no negative eigenvalues.
8. **Global minimum**: The global minimum is the lowest value over the whole domain, not just in one valley.

## Stochastic methods
<!-- bite: 18afc2c4-ab20-4edc-b9ef-8ee9ea6b9d88 -->

When $f$ is an average over millions of data points, computing the full gradient each step is wasteful:

$$f(\mathbf x) = \frac1N\sum_{i=1}^{N} f_i(\mathbf x) \quad\Longrightarrow\quad \nabla f \approx \frac{1}{|B|}\sum_{i \in B}\nabla f_i.$$

In words: estimate the gradient from a random minibatch $B$. SGD steps along that estimate. Each step is noisy but vastly cheaper, and the progress per unit of computation is far better.

**The noise is not only a cost.** It helps escape saddle points, which dominate high-dimensional problems, and it acts as a mild regulariser that can help the model generalise.

## Worked example 1: a minibatch gradient
<!-- bite: 5f67b3d1-f60f-4a61-b385-f0b8d1b10db5 -->

Minimise $f(x) = \frac14\sum_{i=1}^{4}\frac12(x - a_i)^2$ with data $a = 1, 2, 3, 6$. At $x = 0$, compare the full gradient with the gradients from the batches $\{1, 2\}$ and $\{3, 6\}$, and take one step of $\alpha = 0.5$ with each.

What we know: $\nabla f_i = x - a_i$, $x = 0$, $\alpha = 0.5$. What we want: the three gradients and steps.

$$\begin{aligned}
\text{full} &= \frac{(0 - 1) + (0 - 2) + (0 - 3) + (0 - 6)}{4} = \frac{-12}{4} = -3 \\
\text{batch } \{1, 2\} &= \frac{-1 - 2}{2} = -1.5 \\
\text{batch } \{3, 6\} &= \frac{-3 - 6}{2} = -4.5 \\
x_1 &= 0 - 0.5 \times (-3) = 1.5 &&\text{full} \\
x_1 &= 0 - 0.5 \times (-1.5) = 0.75 &&\text{batch } \{1, 2\} \\
x_1 &= 0 - 0.5 \times (-4.5) = 2.25 &&\text{batch } \{3, 6\}
\end{aligned}$$

The minimum is the mean, $x = 3$. Both batches step the right way, one too short and one too long, but each costs half the full gradient. The two batch gradients average to the full one, $\frac{-1.5 - 4.5}{2} = -3$: the estimate is right on average, which is what makes SGD work.

## The adaptive methods
<!-- bite: 6f37d582-c80e-4166-9f88-4bd239fc6a56 -->

1. **AdaGrad** divides each parameter's step by the root of its accumulated squared gradients, so rarely-updated parameters take bigger steps. Its rates only ever shrink, so it eventually stalls.
2. **RMSProp** uses a moving average of squared gradients instead of a running total, which fixes the stalling.
3. **Adam** is RMSProp plus momentum, with a correction for the first few steps. It is the default in deep learning, and works well enough that most people never change it.

Adam sometimes generalises worse than well-tuned SGD with momentum, and **AdamW** (decoupled weight decay) fixes a real bug in how Adam combines with L2 regularisation ([[machine-learning/08-deep-learning/index|Deep Learning]]).

**Learning-rate schedules** (warm-up, cosine decay, step decay) are often worth more than the choice of optimiser, and are consistently underrated.

## Seeing SGD win early and stall
<!-- bite: e60c9dbe-54a8-4d12-8448-00b852bbbba3 -->

![Extra loss against single-point gradients worked out, fitting a line to 1,000 points: after 1,000, full batch is at 0.60 and SGD with batches of 10 at 0.0007; later SGD stalls near 10⁻⁴ and full batch passes it](../../images/sweep-opt-sgd.svg)

Fitting a line to 1,000 points, counting gradients of single points. One full-batch step costs 1,000 of them, and after that its extra loss is still $0.60$. SGD with $|B| = 10$ has taken 100 steps for the same cost and is at $0.0007$. Later SGD stalls at its noise floor, about $10^{-4}$, and full batch passes it. That is why schedules lower the learning rate.

## Constrained optimisation
<!-- bite: 8a29ec4b-1ce4-44ea-b9de-ac9175eb7bf2 -->

With constraints, the best point often sits on a boundary, where the gradient is not zero. The **KKT conditions** say what replaces "gradient equals zero": at the best point, the gradient of the objective is a combination of the gradients of the active constraints, $\nabla f = \lambda\,\nabla g$ for one equality constraint, with sign rules on the multipliers for inequalities.

The methods:

1. **Penalty methods** add $\mu\,(\text{violation})^2$ to the objective. Simple, but the problem becomes badly conditioned as $\mu \to \infty$, the classic failure (worked example 2).
2. **Augmented Lagrangian** adds a penalty and an explicit multiplier estimate. It converges without $\mu \to \infty$, so no conditioning blow-up.
3. **Interior point (barrier) methods** add $-\mu\sum\log(-g_i)$ to stay strictly inside the allowed region, and lower $\mu$. They are behind modern linear and convex solvers, and made large-scale linear programming practical.
4. **SQP** (sequential quadratic programming) solves a series of quadratic subproblems; excellent for smooth nonlinear constraints, and what SciPy's `SLSQP` does.
5. **Projection** works for simple constraints (bounds, a ball): take a step, then move back to the nearest allowed point. Cheap whenever the projection is easy.

## Worked example 2: the penalty method and its price
<!-- bite: de7f202e-c704-4c78-87f2-e4592bc752a8 -->

Minimise $x^2$ subject to $x = 1$ by minimising $x^2 + \mu(x - 1)^2$ for $\mu = 1$, $10$ and $100$.

What we know: the penalised function. What we want: its minimum $x^* = ?$ and its curvature for each $\mu$.

$$\begin{aligned}
\frac{d}{dx}\left[x^2 + \mu(x - 1)^2\right] &= 2x + 2\mu(x - 1) = 0 \\
x + \mu x &= \mu \;\Rightarrow\; x^* = \frac{\mu}{1 + \mu} \\
\text{curvature} &= \frac{d^2}{dx^2} = 2 + 2\mu = 2(1 + \mu) \\
\mu = 1: \quad x^* &= \tfrac12 = 0.5, \quad \text{curvature } 4 \\
\mu = 10: \quad x^* &= \tfrac{10}{11} = 0.909, \quad \text{curvature } 22 \\
\mu = 100: \quad x^* &= \tfrac{100}{101} = 0.990, \quad \text{curvature } 202
\end{aligned}$$

The answer only reaches $x = 1$ as $\mu \to \infty$, and the bowl gets steeper all the way. In many variables the constrained direction steepens while the others don't, so the condition number grows with $\mu$, and the slow-descent problem of part 1 returns. The augmented Lagrangian avoids it.

![The penalty method for min x² with x = 1: with μ = 1 the minimum of x² + μ(x − 1)² is at 0.5, with μ = 10 at 0.909, with μ = 100 at 0.990, each bowl steeper than the last](../../images/sweep-opt-penalty.svg)

## Worked example 3: the Lagrange condition by hand
<!-- bite: b5bf3826-75d9-42d6-97ae-351d35a8d07f -->

Minimise $f = x^2 + y^2$ subject to $g = x + y = 2$.

What we know: $\nabla f = (2x, 2y)$, $\nabla g = (1, 1)$. What we want: $(x, y) = ?$, $\lambda = ?$ and $f = ?$

$$\begin{aligned}
\nabla f &= \lambda\,\nabla g \\
(2x,\ 2y) &= \lambda\,(1,\ 1) \;\Rightarrow\; x = y = \tfrac{\lambda}{2} \\
x + y &= 2 \;\Rightarrow\; \tfrac{\lambda}{2} + \tfrac{\lambda}{2} = 2 \;\Rightarrow\; \lambda = 2 \\
x &= y = 1, \qquad f = 1 + 1 = 2
\end{aligned}$$

At $(1, 1)$ the contour circle of $f$ just touches the line, so their directions match. $\lambda = 2$ says that loosening the constraint to $x + y = 2 + \delta$ would change the best $f$ by about $2\delta$.

![Minimising x² + y² on the line x + y = 2: the smallest contour circle touching the line touches it at (1, 1), where f = 2 and ∇f = (2, 2) = 2 × (1, 1), so λ = 2](../../images/sweep-opt-kkt.svg)

## Convexity
<!-- bite: daab9b55-9a68-4bf8-bbee-0a15161c1283 -->

Convexity is the dividing line between "solved" and "hard".

> **For a convex problem, every local minimum is the global minimum.** Gradient methods find the answer, and the duality gap can certify it. **For a non-convex problem you find a local minimum, and generally cannot know how good it is.**

**Convex problems:** least squares, linear and quadratic programming, logistic regression, SVMs, LASSO, semidefinite programming. Use a convex solver (CVXPY, MOSEK, ECOS), which exploits the structure and gives a certificate.

**Non-convex problems:** neural networks, most inverse problems, anything combinatorial.

**The finding that made deep learning work:** in very high dimensions most stationary points are saddles, not bad local minima, and the local minima that exist have similar losses. So "stuck in a local minimum" is mostly the wrong picture of training; the real difficulties are saddles and bad conditioning, which is why momentum and adaptive methods help.

**The test:** a twice-differentiable function is convex exactly when its Hessian has no negative eigenvalues anywhere.

## Worked example 4: testing convexity
<!-- bite: 30354127-eca6-460d-95ef-c5ca08bf3dc8 -->

Is $f = x^2 + xy + y^2$ convex? Is $g = x^2 + 3xy + y^2$?

What we know: the two quadratics. What we want: each Hessian's eigenvalues.

For a matrix $\begin{pmatrix} a & b \\ b & a \end{pmatrix}$ the eigenvalues are $a + b$ and $a - b$.

$$\begin{aligned}
H_f &= \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}, \quad \lambda = 2 + 1 = 3,\ \ 2 - 1 = 1 &&\text{both positive: convex} \\
H_g &= \begin{pmatrix} 2 & 3 \\ 3 & 2 \end{pmatrix}, \quad \lambda = 2 + 3 = 5,\ \ 2 - 3 = -1 &&\text{one negative: not convex}
\end{aligned}$$

$f$ is a bowl with one minimum at $(0, 0)$. $g$ is a saddle: it rises along $x = y$ (eigenvalue $5$) and falls along $x = -y$ (eigenvalue $-1$), so it has no minimum at all.

## Global optimisation
<!-- bite: d1cbeadd-2665-4a4d-9263-7da82194e89b -->

When you need the global minimum of a non-convex function, there is no free lunch.

1. **Multi-start**: run a local method from many starting points. Trivially parallel, and the honest baseline.
2. **Simulated annealing**: accept uphill moves with a probability that shrinks over time.
3. **Genetic and evolutionary algorithms**: evolve a population of candidates. Popular, and often beaten by a good local method with restarts.
4. **Bayesian optimisation**: fit a probabilistic model (usually a Gaussian process) to the points tried so far and sample where the expected improvement is highest. The right tool when each evaluation is expensive: tuning hyperparameters, physical experiments, simulation-based design ([[machine-learning/05-model-evaluation/index|Model Evaluation]]).
5. **Branch and bound**: for problems with structure that lets whole regions be ruled out. The only family that proves it found the global optimum.

> **Be sceptical of metaheuristics.** The literature is full of nature-inspired variants tested against weak baselines. Compare against multi-start L-BFGS before believing a new algorithm is better; very often it isn't.

## Common pitfalls in practice
<!-- bite: c72e02f0-1ca9-4ad9-95b9-29c74fae7c02 -->

1. **Not scaling the variables.** The single most valuable action, because it is the conditioning fix ([[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|Scaling]]).
2. **Finite-difference gradients.** They cost $n + 1$ function evaluations and are accurate only to about $\sqrt{\epsilon}$ ([[mathematics/07-applied-and-computational/01-numerical-methods/15-numerical-integration/02-quadrature-rules-2|numerical differentiation]]). Give analytic gradients or use automatic differentiation.
3. **Never checking the gradient.** Compare your gradient with finite differences at a random point. A gradient bug is the most common cause of an optimiser that won't converge, and the check takes two minutes.
4. **Ignoring structure.** Least squares → `least_squares` (Levenberg–Marquardt), not a general minimiser. Convex → a convex solver. Sparse → say so.
5. **Reporting only the best of several starts.** For non-convex problems, report the spread too.
6. **Celebrating an objective that is too good.** If it falls far below what is physically possible, you have a bug in the objective, not a breakthrough; optimisers are extremely good at finding bugs.

## Check your understanding
<!-- bite: abe63dcf-c401-466d-bb44-aa48e29350f1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="433f66d5" -->
   Why does SGD usually beat full-batch gradient descent early in training on a huge data set?

   - [ ] Its gradient is exact
   - [x] Each step is far cheaper, so it takes many more useful steps for the same computation
   - [ ] It never needs a learning rate
   - [ ] It always finds the global minimum

   <details><summary>Answer</summary>

   Each step is far cheaper. The minibatch gradient is right on average, so many cheap noisy steps make more progress than a few expensive exact ones.

   </details>

2. <!-- q: mcq id="9dbe1fe5" -->
   A penalty method with $\mu = 10^8$ converges very slowly. Why?

   - [ ] The constraint is impossible
   - [x] A huge penalty makes the problem badly conditioned: very steep across the constraint, shallow along it
   - [ ] The penalty pushes the answer away from the constraint
   - [ ] Penalty methods only work for $\mu < 1$

   <details><summary>Answer</summary>

   A huge $\mu$ makes the bowl very steep in the constrained direction only, so the condition number is huge and descent crawls. The augmented Lagrangian reaches the constraint without $\mu \to \infty$.

   </details>

3. <!-- q: mcq id="f4cd54ef" -->
   Logistic regression is convex. What does that guarantee?

   - [ ] Gradient descent finishes in one step
   - [ ] The answer is zero
   - [x] Any local minimum found is the global minimum
   - [ ] The Hessian is the identity

   <details><summary>Answer</summary>

   Any local minimum is the global minimum, so a gradient method that converges has found the best answer.

   </details>

4. <!-- q: mcq id="c5aafe99" -->
   Each evaluation of your objective is a 6-hour simulation. Which global method fits best?

   - [ ] A genetic algorithm with a population of 1,000
   - [ ] Multi-start with 10,000 starts
   - [x] Bayesian optimisation
   - [ ] Plain SGD

   <details><summary>Answer</summary>

   Bayesian optimisation. It is designed for expensive evaluations: it models the results so far and chooses each new point carefully, needing far fewer evaluations.

   </details>

## Check your understanding: worked problems
<!-- bite: f3d90b70-54ff-48e2-ac01-0a2b9cd66105 -->

1. <!-- q: exact id="ae75cad7" answer="-11" tolerance="0.0001" -->
   For $f(x) = \frac1N\sum\frac12(x - a_i)^2$ with data $a = 2, 4, 9, 13$, what is the minibatch gradient at $x = 0$ from the batch $\{9, 13\}$?

   <details><summary>Answer</summary>

   What we know: $\nabla f_i = x - a_i$, $x = 0$, batch $\{9, 13\}$. What we want: the batch gradient $= ?$

   $$\text{batch gradient} = \frac{(0 - 9) + (0 - 13)}{2} = \frac{-22}{2} = -11$$

   So the batch gradient is $-11$, against the full gradient $\frac{-2 - 4 - 9 - 13}{4} = -7$.

   </details>

2. <!-- q: exact id="9c33ce0c" answer="0.8" tolerance="0.0001" -->
   Minimise $x^2 + \mu(x - 1)^2$ with $\mu = 4$. Where is the minimum?

   <details><summary>Answer</summary>

   What we know: $x^* = \frac{\mu}{1 + \mu}$ from worked example 2, $\mu = 4$. What we want: $x^* = ?$

   $$x^* = \frac{4}{1 + 4} = \frac45 = 0.8$$

   So the minimum is at $x = 0.8$, still short of the constraint $x = 1$.

   </details>

3. <!-- q: exact id="35d9959d" answer="8" tolerance="0.0001" -->
   Minimise $x^2 + y^2$ subject to $x + y = 4$. What is the smallest value of $x^2 + y^2$?

   <details><summary>Answer</summary>

   What we know: $\nabla f = (2x, 2y)$, $\nabla g = (1, 1)$. What we want: the minimum of $f$.

   $$\begin{aligned}
   (2x,\ 2y) &= \lambda(1,\ 1) \;\Rightarrow\; x = y \\
   x + y &= 4 \;\Rightarrow\; x = y = 2, \quad \lambda = 4 \\
   f &= 4 + 4 = 8
   \end{aligned}$$

   So the smallest value is $8$, at $(2, 2)$.

   </details>

## Before moving on
<!-- bite: d98a8e70-3277-44ac-adfb-b9ccd2cfd76b -->

You can compute a minibatch gradient, say what Adam adds, solve a constrained problem by a penalty and by the Lagrange condition, test convexity from the Hessian, and choose a global method. The practice exercises next mix the methods of the whole subject.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/21-practice-exercises|21 — Practice Exercises]]: problems that mix the methods of the whole subject.

---

## Related
<!-- bite: de843ab1-a4c0-47fa-a170-dbacc92b2241 -->

- [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|ML Optimisation]]: the same subject from the ML side
- [[operations-research/09-nonlinear-optimisation|Nonlinear Optimisation]]: KKT conditions and constrained methods in operations research
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: e0ba1df6-fd92-4c4e-b211-60ef2f1eb698 -->

**Level:** Advanced. **Covers:** SGD and the adaptive methods, constrained optimisation with penalties, KKT conditions, augmented Lagrangian, interior point and SQP, convexity and its Hessian test, and global optimisation. Part 2 of 2 on numerical optimisation. **Sources:** Nocedal and Wright, *Numerical Optimization*; Boyd and Vandenberghe, *Convex Optimization*; Bottou, Curtis and Nocedal, "Optimization Methods for Large-Scale Machine Learning". Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
