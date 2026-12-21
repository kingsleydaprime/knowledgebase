---
id: 96b5802d-aa25-40f5-985a-718d308e715c
---

# Linear Systems

A linear system is a set of equations that must all be true at once, and this lesson is about how computers solve very large ones quickly and accurately. Weather forecasts, engineering software and many other programs spend most of their time solving systems like these.

## Why linear systems matter most
<!-- bite: 8cdeb630-183d-4c80-9f01-1acee05d43a2 -->

**Almost everything reduces to a linear solve:**

| Problem | Reduces to |
|---|---|
| [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding\|Newton's method]] | $J\Delta x = -F$ each iteration |
| [[continuum-mechanics/13-computational-methods-and-fem\|FEM]] | $Ku = f$ — often millions of unknowns |
| [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations\|Implicit PDE solvers]] | a linear solve per time step |
| Least squares / regression | the normal equations |
| [[robotics/14-state-estimation-and-filtering\|Kalman filter]] | a solve in the gain computation |
| [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization\|Second-order optimisation]] | $H\Delta x = -\nabla f$ |

**If you optimise one thing in a scientific code, it's usually the linear solve.**

## Never invert the matrix
<!-- bite: fcf8005a-11ee-432a-b70f-d1bf50c60a08 -->

> **The single most important practical rule in numerical computing:**
>
> $$x = A^{-1}b \quad\text{is how you *write* it}$$
> $$\text{solve}(A, b) \quad\text{is how you *compute* it}$$

**Computing $A^{-1}$ and multiplying is:**

**~3× more expensive** — inversion is $O(n^3)$ with a larger constant than a factor-and-solve.

**Less accurate** — more operations, more rounding, and the explicit inverse can be catastrophically inaccurate for ill-conditioned $A$.

**Destroys sparsity** — **the inverse of a sparse matrix is generally dense.** A tridiagonal $10^6\times10^6$ matrix is cheap to factor and its inverse would not fit in memory.

**In code:** `numpy.linalg.solve(A, b)`, **not** `inv(A) @ b`. `scipy.linalg.solve_triangular`, `cho_solve`, `lu_solve`. MATLAB's `A\b`. **The only legitimate uses of an explicit inverse are when you genuinely need the entries** — a covariance matrix's inverse for a statistical quantity, for instance.

## Seeing the inverse fill in
<!-- bite: 95b29f07-b432-4f3e-b909-53d20c8047c7 -->

![An 8 × 8 tridiagonal matrix with 2 on the diagonal and −1 beside it has 22 nonzero entries; its inverse has all 64 nonzero, first row 8/9, 7/9, 2/3, 5/9, 4/9, 1/3, 2/9, 1/9](../../images/sweep-ls-inverse-fill.svg)

An $8 \times 8$ tridiagonal matrix, $2$ on the diagonal and $-1$ beside it: $22$ nonzeros. Its exact inverse has all $64$ nonzero (darker is bigger; first row $\tfrac89, \tfrac79, \ldots, \tfrac19$). At $10^6$ unknowns that is $3 \times 10^6$ numbers against $10^{12}$.

## LU decomposition
<!-- bite: cc8dc3ad-fc6b-4626-a065-ceb8fcf6b3d4 -->

**Gaussian elimination, recorded.**

$$PA = LU$$

with $L$ unit lower triangular, $U$ upper triangular, $P$ a permutation.

**Then solving is two cheap triangular solves:**

```text
Ly = Pb     forward substitution   O(n²)
Ux = y      back substitution      O(n²)
```

**Cost:** factorisation $O(\frac{2}{3}n^3)$, each solve $O(n^2)$.

> **Which is why you factor once and solve many times.** With 100 right-hand sides, factor-then-solve is ~100× faster than solving from scratch each time. **This comes up constantly** — implicit time-stepping reuses the same $A$ every step, and re-factorising it each time is a common and expensive mistake.

### Pivoting

**Partial pivoting** swaps rows to put the largest available entry on the diagonal.

**Without it, Gaussian elimination is unstable.** The classic demonstration:

$$\begin{bmatrix}10^{-20} & 1\\ 1 & 1\end{bmatrix}$$

**Eliminating with the tiny pivot multiplies the second row by $10^{20}$**, and the original entry is lost to rounding entirely. **The computed answer is wrong by 100%.** Swap the rows first and it's fine.

> **Partial pivoting is why LAPACK's `dgesv` is backward stable in practice and your textbook implementation isn't.** It costs almost nothing — $O(n^2)$ comparisons against $O(n^3)$ arithmetic — and it's not optional. → [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|Backward stability]]

**Complete pivoting** (rows and columns) is more stable and rarely worth the cost.

## Seeing LU
<!-- bite: d85f7b80-3437-4888-bd3c-2085ef495f95 -->

![A = [2 1 1; 4 3 3; 8 7 9] = L × U with L = [1 0 0; 2 1 0; 4 3 1] holding the multipliers and U = [2 1 1; 0 1 1; 0 0 2]. For b = (4, 10, 24), Ly = b gives y = (4, 2, 2) and Ux = y gives x = (1, 1, 1)](../../images/sweep-ls-lu.svg)

The multipliers $2, 4, 3$ from eliminating $A$ go under $L$'s diagonal (orange); $U$ is what elimination leaves. For $\mathbf b = (4, 10, 24)$: $L\mathbf y = \mathbf b$ top down gives $\mathbf y = (4, 2, 2)$, then $U\mathbf x = \mathbf y$ bottom up gives $\mathbf x = (1, 1, 1)$.

## Seeing why pivoting matters
<!-- bite: ff0dd8a7-f228-41c1-af44-972feb223a4e -->

![For 10⁻²⁰x₁ + x₂ = 1 and x₁ + x₂ = 2: without pivoting the multiplier is 10²⁰, 1 − 10²⁰ and 2 − 10²⁰ both round to −10²⁰, and x = (0, 1), x₁ 100% wrong; with the rows swapped the multiplier is 10⁻²⁰ and x = (1, 1), correct](../../images/sweep-ls-pivot.svg)

Right-hand side $(1, 2)$, true answer about $(1, 1)$, run in double. No pivoting: the multiplier is $10^{20}$, and $1 - 10^{20}$ and $2 - 10^{20}$ both round to $-10^{20}$, so $x = (0, 1)$. Rows swapped: the multiplier is $10^{-20}$, and $x = (1, 1)$.

## Specialised factorisations
<!-- bite: 97843e91-518d-4346-98ee-e3439fd6da03 -->

**Exploit structure — often a 2× or better win, and better stability.**

**Cholesky** — for symmetric positive definite $A$:

$$A = LL^T$$

**Half the work ($\frac{1}{3}n^3$), half the storage, no pivoting needed**, and unconditionally stable. **Use it whenever $A$ is SPD** — covariance matrices, FEM stiffness matrices, and the normal equations all are.

**Bonus: Cholesky failing is a *test*.** If the factorisation breaks down, $A$ isn't positive definite — which is exactly how you check that a covariance matrix is valid or that a Hessian is at a minimum rather than a saddle.

**QR** — $A = QR$ with $Q$ orthogonal, $R$ upper triangular.

**More expensive than LU ($\frac{4}{3}n^3$) and more stable**, because orthogonal transformations don't amplify error — $\kappa(Q) = 1$. **The right tool for least squares.**

**SVD** — $A = U\Sigma V^T$.

**The most expensive and the most informative.** Gives you rank, condition number, null space, pseudoinverse, and the best low-rank approximation. **When a problem is rank-deficient or nearly so, SVD is what tells you and what handles it.** → [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]]

## Seeing Cholesky
<!-- bite: 4e19c86b-a635-49ac-b05b-8e52639dc9c8 -->

![A = [4 2 2; 2 5 3; 2 3 6] = L Lᵀ with L = [2 0 0; 1 2 0; 1 1 2]. On [1 2; 2 1] the step l₂₂ = √(1 − 2²) = √(−3) fails. Bars for n = 1000: Cholesky 0.33 billion operations, LU 0.67, QR 1.33](../../images/sweep-ls-cholesky.svg)

Check one entry: row 2 of $L$ times column 2 of $L^T$ is $1 \cdot 1 + 2 \cdot 2 = 5$. On $\begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$ (eigenvalues $3$, $-1$), $l_{22} = \sqrt{1 - 2^2} = \sqrt{-3}$: the failure is the test. Bars: $\tfrac13 n^3$, $\tfrac23 n^3$, $\tfrac43 n^3$ for $n = 1000$.

## Conditioning
<!-- bite: df490e11-94cc-4380-b000-c718a3ddeee2 -->

$$\kappa(A) = \|A\|\,\|A^{-1}\| = \frac{\sigma_{max}}{\sigma_{min}}$$

**The error bound:**

$$\frac{\|\delta x\|}{\|x\|} \leq \kappa(A)\frac{\|\delta b\|}{\|b\|}$$

> **Rule of thumb: $\kappa = 10^k$ means you lose about $k$ digits.**
>
> With a `double`'s 16 digits: $\kappa = 10^8$ leaves you 8 good digits. **$\kappa = 10^{16}$ leaves you none** — the computed answer is uncorrelated with the true one.

**This is a property of the problem, not the algorithm.** A perfectly stable solver on an ill-conditioned system still gives you a bad answer, **and that's not a bug to fix.** → [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Conditioning vs stability]]

**What causes ill-conditioning:**

**Badly scaled variables** — mixing metres and micrometres. **Fix by non-dimensionalising**, and this is the most common and most fixable cause.

**Nearly-dependent columns** — two nearly-identical features in a regression. **This is multicollinearity**, and it's why regularisation exists.

**The normal equations.** Solving least squares via $A^TAx = A^Tb$ **squares the condition number**: $\kappa(A^TA) = \kappa(A)^2$. **Use QR or SVD instead** — this is the single most common numerical mistake in statistics and ML code, and it silently halves your accuracy.

**Estimating it:** `numpy.linalg.cond(A)`, or `LAPACK`'s condition estimator which is $O(n^2)$ rather than requiring a full SVD.

**A residual is not an error.** A small $\|Ax - b\|$ does **not** imply $x$ is close to the true solution when $\kappa$ is large. **Check the condition number, not just the residual.**

## Seeing κ as a shape
<!-- bite: 1eb73b6e-e501-4c4a-89a2-37386bfc6e6a -->

![A = [1 0.9; 0.9 1] turns the unit circle into an ellipse stretched 1.9 along (1, 1) and squashed to 0.1 along (1, −1), so κ = 19. Nudging b = (1.9, 1.9) by (0.01, −0.01), 0.53%, moves x = (1, 1) by (0.1, −0.1), 10%: 19 times as much](../../images/sweep-ls-condition-ellipse.svg)

$A$ stretches $(1, 1)$ by $1.9$ and squashes $(1, -1)$ to $0.1$: $\kappa = 19$. $A\mathbf x = (1.9, 1.9)$ has $\mathbf x = (1, 1)$. Nudge $\mathbf b$ by $(0.01, -0.01)$, $0.53\%$, along the squash, and $\mathbf x$ moves $(0.1, -0.1)$, $10\%$: $19$ times, the bound exactly.

## Sparse systems
<!-- bite: d74bedb9-b084-48b8-8b7b-47f2fe4514c4 -->

**Most large real systems are sparse** — FEM, circuit simulation, PDEs, graphs. A million unknowns with ten nonzeros per row.

**Dense storage would be $10^{12}$ entries. Sparse is $10^7$.**

**Formats:** CSR (row-wise, good for $Ax$), CSC (column-wise), COO (easy to build, convert before computing).

## Direct sparse solvers
<!-- bite: 3b3fa535-c8e1-40aa-9f99-665b62f530c7 -->

**Sparse LU or Cholesky, with reordering.**

**The problem is fill-in** — factorisation creates nonzeros where $A$ had none, and a bad ordering can fill the matrix completely.

**Reordering algorithms** — AMD (approximate minimum degree), METIS nested dissection — **permute rows and columns to minimise fill.** The difference between a good and bad ordering is frequently orders of magnitude in memory and time. **This is what makes sparse direct solvers viable**, and it's why UMFPACK/CHOLMOD/MUMPS are non-trivial software.

## Iterative solvers
<!-- bite: ca4a745b-097f-45e3-9c5d-cce6b5798a31 -->

**For very large systems where even sparse factorisation is too expensive.**

**They only need $Ax$ products** — never the matrix explicitly, which enables matrix-free methods.

| Method | For |
|---|---|
| **Conjugate Gradient (CG)** | **symmetric positive definite** — the workhorse |
| MINRES | symmetric indefinite |
| **GMRES** | general nonsymmetric |
| BiCGSTAB | nonsymmetric, cheaper than GMRES |

**CG converges in at most $n$ steps in exact arithmetic**, and in practice in far fewer — with error contracting like:

$$\left(\frac{\sqrt{\kappa}-1}{\sqrt{\kappa}+1}\right)^k$$

**Note the $\sqrt{\kappa}$** — CG's convergence depends on the *square root* of the condition number, which is much better than it sounds.

## Preconditioning
<!-- bite: 49e8bfd9-ac6a-4bb0-8488-9369d71cf0ce -->

**Preconditioning is what makes iterative methods work.** Solve $M^{-1}Ax = M^{-1}b$ where $M \approx A$ but is cheap to invert:

- **Jacobi** — diagonal. Trivial, weak
- **Incomplete LU/Cholesky (ILU/IC)** — factorise approximately, dropping small fill
- **Multigrid** — **$O(n)$ for elliptic PDEs, which is optimal.** The best preconditioner there is for the right problem
- **Domain decomposition** — parallel-friendly

> **An unpreconditioned iterative solver on a real problem usually doesn't converge in useful time.** **The preconditioner is not an optimisation — it's the algorithm.** Most of the research effort in this area is about preconditioners, not the Krylov methods themselves.

## Seeing the √κ
<!-- bite: e34c029d-d733-4f3d-a2e6-2dc4691df765 -->

![For κ = 100, the error bound per step: CG shrinks by (√κ − 1)/(√κ + 1) = 0.818 and reaches 10⁻⁶ in 69 steps; a rate of (κ − 1)/(κ + 1) = 0.980 needs 691 steps](../../images/sweep-ls-cg-rate.svg)

At $\kappa = 100$, CG shrinks the bound by $\tfrac{10 - 1}{10 + 1} = 0.818$ a step and reaches $10^{-6}$ in $69$ steps. A rate built on $\kappa$ itself, $\tfrac{99}{101} = 0.980$ (steepest descent), needs $691$.

## Choosing
<!-- bite: 0166ca7a-eb9d-4353-9387-1875aeb9c27d -->

```text
Is A small (n < ~1000) and dense?
├── symmetric positive definite? → CHOLESKY
├── general?                     → LU with partial pivoting
├── least squares?               → QR  (never the normal equations)
└── rank-deficient / uncertain?  → SVD

Is A large and sparse?
├── moderately large, direct feasible? → sparse Cholesky/LU + reordering
└── very large?                        → CG (SPD) or GMRES + a preconditioner
```

## Practical notes
<!-- bite: e5f4363d-7b5a-4881-9a7c-89558b9b5615 -->

**Use LAPACK.** Directly, or through NumPy/SciPy/Eigen/Armadillo. **Forty years of numerical care that you will not reproduce.** Your hand-written elimination will be slower *and* less accurate.

**Factor once, solve many.** Cache the factorisation whenever $A$ is reused.

**Exploit structure.** Symmetric, positive definite, banded, triangular, Toeplitz — **each has a specialised routine that's substantially faster.** Telling the library about structure is free performance.

**Never form the normal equations** for least squares.

**Check $\kappa$** before trusting a result. And check the residual — but know it isn't sufficient.

**Scale your variables** to comparable magnitudes. It's the cheapest conditioning fix available.

**Watch memory on sparse direct solvers.** Fill-in can exceed RAM without warning; that's the signal to switch to iterative.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/05a-elimination-and-iterative-solvers|05a — Elimination with Pivoting, Jacobi and Gauss–Seidel]]: elimination and the two classic iterations, worked by hand.

---

## Related
<!-- bite: a98e87ed-7129-48c4-9d7e-07b0330d311d -->
- [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues|Eigenvalues]] — the other big linear-algebra computation
- [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations|PDEs]] — where the huge sparse systems come from
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]] — the theory
- [[mathematics/07-applied-and-computational/01-numerical-methods/05a-elimination-and-iterative-solvers|Elimination with Pivoting, Jacobi and Gauss–Seidel]] — the same ideas worked by hand on 3 × 3 systems
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: f854e51d-35ba-4686-8414-afc00847457f -->

**Level:** Intermediate → Advanced. **Covers:** Solving $Ax = b$. The most-used algorithm in scientific computing, and the one where conditioning bites hardest.
