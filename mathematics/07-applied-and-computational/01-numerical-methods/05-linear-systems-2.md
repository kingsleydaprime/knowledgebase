---
id: 8a37d65b-0dab-4d66-b9d6-0e762c74580d
---

# Linear Systems 2: Conditioning, Sparse and Iterative Solvers

**The condition number $\kappa(A)$ measures how much a linear system magnifies small changes in its data, and it decides how many correct digits any solver, however good, can give you; for systems too big to factor, iterative solvers such as conjugate gradient trade exactness for speed.**

## Before you start
<!-- bite: 80d647bf-1d58-4a81-9c82-f416422bf3d0 -->

You should have read [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems 1]] (LU, pivoting, Cholesky, QR), and be able to find the eigenvalues of a $2 \times 2$ matrix, as in [[mathematics/04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues and Eigenvectors]]. [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-1|Floating Point and Error 1]] gave the gap between $1$ and the next double, $2.2 \times 10^{-16}$; it comes back here.

After this part you will be able to:

1. work out the condition number of a small matrix and say how many digits it costs;
2. explain why the normal equations fail and why a small residual can hide a wrong answer;
3. say how sparse systems are stored and solved;
4. count conjugate gradient steps from $\kappa$, and choose a solver for a given matrix.

## What the condition number is
<!-- bite: df490e11-94cc-4380-b000-c718a3ddeee2 -->

If the numbers in $\mathbf b$ are off by $0.1\%$, how far off can $\mathbf x$ be?

The condition number answers it:

$$\kappa(A) = \|A\|\,\|A^{-1}\| = \frac{\sigma_{\max}}{\sigma_{\min}}$$

where $\sigma_{\max}$ and $\sigma_{\min}$ are the largest and smallest singular values of $A$. For a symmetric matrix with positive eigenvalues they are just the largest and smallest eigenvalues. The error bound is

$$\frac{\|\delta\mathbf x\|}{\|\mathbf x\|} \leq \kappa(A)\,\frac{\|\delta\mathbf b\|}{\|\mathbf b\|}$$

**Rule of thumb: $\kappa = 10^k$ costs about $k$ digits.** A double holds about $16$, so $\kappa = 10^8$ leaves $8$ good digits and $\kappa = 10^{16}$ leaves none.

$\kappa$ belongs to the problem, not the method. A perfectly stable solver on a system with large $\kappa$ still gives a poor answer, and no change of solver fixes that. → [[mathematics/07-applied-and-computational/01-numerical-methods/02-why-numerical-methods-2|Conditioning vs stability]]

## Think of it like this
<!-- bite: fe87e7da-7aa8-4415-be7e-988a554cbfc2 -->

Two straight roads cross at a sharp angle, like a T junction: move one road a metre and the crossing point moves about a metre. Now picture two roads that run side by side and meet at a very shallow angle, the way two lanes merge on a long bridge. Shift one road by the width of your hand and the point where they meet slides tens of metres along.

Each equation of a $2 \times 2$ system is a line, and the answer is where the lines cross. A well conditioned system is the T junction; an ill-conditioned one is the shallow merge, where a tiny change in the data moves the answer a long way.

Where the picture stops working: with many unknowns the "lines" are planes in many dimensions, and the system can be sensitive in one direction and calm in all the others.

## Terms used in this part
<!-- bite: 745a775e-b018-450a-bdfe-692f67ea80a4 -->

1. **Norm**: This is a measure of the size of a vector, written $\|\mathbf v\|$; here it is the ordinary length $\sqrt{v_1^2 + v_2^2 + \cdots}$.
2. **Condition number**: This is $\kappa(A)$, the largest factor by which $A\mathbf x = \mathbf b$ can magnify a relative change in $\mathbf b$.
3. **Ill-conditioned**: This describes a system with a large $\kappa$, where small changes in the data cause large changes in the answer.
4. **Residual**: This is $\mathbf r = A\tilde{\mathbf x} - \mathbf b$, how far a computed answer $\tilde{\mathbf x}$ is from satisfying the equations.
5. **Sparse matrix**: This is a matrix that is mostly zeros, stored by keeping only the nonzero entries.
6. **Fill-in**: This is the new nonzeros that factoring a sparse matrix creates where $A$ had zeros.
7. **Iterative solver**: This is a method that improves a guess step by step and only needs products $A\mathbf v$, never a factorisation.
8. **Preconditioner**: This is a matrix $M \approx A$ that is cheap to solve with, used to make an iterative solver converge in far fewer steps.

## Worked example 1: a condition number by hand
<!-- bite: f44ce1a2-e779-4320-96cb-9dc6b3e1735d -->

Find $\kappa(A)$ for $A = \begin{pmatrix} 1 & 0.9 \\ 0.9 & 1 \end{pmatrix}$, and say how many digits it costs.

What we know: $A$ is symmetric, so $\kappa = \lambda_{\max} / \lambda_{\min}$ if both eigenvalues are positive. What we want: $\kappa = ?$

$$\begin{aligned}
\det(A - \lambda I) &= 0 &&\text{the eigenvalue equation} \\
(1 - \lambda)^2 - 0.9^2 &= 0 &&\text{expand the determinant} \\
(1 - \lambda)^2 &= 0.81 &&\text{rearrange} \\
1 - \lambda &= \pm 0.9 &&\text{square root} \\
\lambda &= 1.9 \text{ or } 0.1 &&\text{rearrange} \\
\kappa &= \frac{\lambda_{\max}}{\lambda_{\min}} &&\text{the formula} \\
\kappa &= \frac{1.9}{0.1} = 19 &&\text{put in the values} \\
\text{digits lost} &\approx \log_{10} 19 = 1.3 &&\text{the rule of thumb}
\end{aligned}$$

So $\kappa = 19$, and you lose only about one digit: this system is mildly sensitive.

## Worked example 2: the error bound reached
<!-- bite: 739a8375-72d9-4cc1-97de-edb867840d5d -->

For the same $A$, $\mathbf b = (1.9, 1.9)$ gives $\mathbf x = (1, 1)$. Change $\mathbf b$ by $\delta\mathbf b = (0.01, -0.01)$. How big is the change in $\mathbf x$, against the bound?

What we know: $\kappa = 19$; $(1, -1)$ is the eigenvector with $\lambda = 0.1$. What we want: the relative change in $\mathbf x = ?$

$$\begin{aligned}
\frac{\|\delta\mathbf b\|}{\|\mathbf b\|} &= \frac{0.01\sqrt2}{1.9\sqrt2} &&\text{the two lengths} \\
\frac{\|\delta\mathbf b\|}{\|\mathbf b\|} &= 0.00526 = 0.53\% &&\text{divide} \\
\text{bound} &= \kappa \times 0.53\% = 19 \times 0.53\% &&\text{the error bound} \\
\text{bound} &= 10\% &&\text{multiply} \\
\delta\mathbf x &= \frac{\delta\mathbf b}{0.1} = (0.1,\ -0.1) &&\delta\mathbf b \text{ is an eigenvector, } \lambda = 0.1 \\
\frac{\|\delta\mathbf x\|}{\|\mathbf x\|} &= \frac{0.1\sqrt2}{\sqrt2} = 10\% &&\text{divide}
\end{aligned}$$

A $0.53\%$ change in $\mathbf b$ moved $\mathbf x$ by $10\%$, exactly $19$ times as much: the bound is reached, because $\delta\mathbf b$ points along the direction $A$ squashes most.

## Seeing worked examples 1 and 2
<!-- bite: 1eb73b6e-e501-4c4a-89a2-37386bfc6e6a -->

![A = [1 0.9; 0.9 1] turns the unit circle into an ellipse stretched 1.9 along (1, 1) and squashed to 0.1 along (1, −1), so κ = 19. Nudging b = (1.9, 1.9) by (0.01, −0.01), 0.53%, moves x = (1, 1) by (0.1, −0.1), 10%: 19 times as much](../../images/sweep-ls-condition-ellipse.svg)

$A$ stretches $(1, 1)$ by $1.9$ and squashes $(1, -1)$ to $0.1$: that is worked example 1's $\kappa = 19$. Worked example 2's nudge lies along the squashed direction, so undoing $A$ blows it up by $10$, and the $0.53\%$ becomes $10\%$.

## What makes a system ill-conditioned
<!-- bite: 6a6080c8-aa5b-4f2c-a799-989b88d1679c -->

1. **Badly scaled variables.** Mixing metres with micrometres, or naira with kobo, makes $\kappa$ huge for no real reason. Rescale so the variables have similar sizes. This is the most common cause and the easiest to fix.
2. **Nearly dependent columns.** Two almost identical features in a regression make two columns of $A$ almost parallel. This is called multicollinearity, and it is why regularisation exists.
3. **The normal equations.** Least squares can be solved through $A^T A\mathbf x = A^T\mathbf b$, but forming $A^T A$ squares the condition number:

$$\kappa(A^T A) = \kappa(A)^2$$

Use QR or SVD on $A$ itself instead. Using the normal equations is one of the most common numerical mistakes in statistics and machine learning code.

To estimate $\kappa$ in practice, use `numpy.linalg.cond(A)`, or LAPACK's condition estimators, which cost about $n^2$ once you have the factors.

## Worked example 3: the normal equations break
<!-- bite: 12a4374d-64ec-4843-8571-165b243e1ea3 -->

Least squares with $A = \begin{pmatrix} 1 & 1 \\ \varepsilon & 0 \\ 0 & \varepsilon \end{pmatrix}$ and $\varepsilon = 10^{-8}$, in double precision. Form $A^T A$ and see what happens.

What we know: the gap between $1$ and the next double is $2.2 \times 10^{-16}$, so anything smaller than half of it added to $1$ is lost. What we want: $A^T A = ?$

$$\begin{aligned}
(A^T A)_{11} &= 1 \cdot 1 + \varepsilon \cdot \varepsilon + 0 \cdot 0 &&\text{column 1 dotted with column 1} \\
(A^T A)_{11} &= 1 + 10^{-16} &&\text{put in } \varepsilon \\
(A^T A)_{11} &\to 1 &&10^{-16} < 1.1 \times 10^{-16}\text{: rounded away} \\
(A^T A)_{12} &= 1 \cdot 1 + \varepsilon \cdot 0 + 0 \cdot \varepsilon = 1 &&\text{column 1 dotted with column 2} \\
A^T A &= \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix} &&\text{the same for } (A^T A)_{22} \\
\det(A^T A) &= 1 \cdot 1 - 1 \cdot 1 = 0 &&\text{singular}
\end{aligned}$$

The computed $A^T A$ is singular, so the normal equations have no answer at all, while $A$ itself has two clearly independent columns. Here $\kappa(A) = \sqrt{2 + \varepsilon^2}/\varepsilon \approx 1.4 \times 10^8$, and squaring it gives $2 \times 10^{16}$, beyond what a double can hold. QR works on $A$ directly and never squares anything.

## Seeing worked example 3
<!-- bite: a40dd641-f951-43ec-8752-6eedaf45e67d -->

![Least squares on A = [1 1; ε 0; 0 ε] with true answer x = (1, 2), run in double. At ε = 10⁻⁷ QR gives (1, 2) to 15 digits and the normal equations give x₁ = 1.0222, 2.2% wrong. At ε = 10⁻⁸ AᵀA rounds to [1 1; 1 1], singular, and the normal equations give no answer; QR still gives (1, 2)](../../images/sweep-ls-normal-equations.svg)

A real run, with $\mathbf b$ chosen so the true answer is $(1, 2)$. At $\varepsilon = 10^{-7}$ the normal equations already miss by $2.2\%$; at $\varepsilon = 10^{-8}$ (worked example 3) they collapse. QR is right to $15$ digits both times.

## Worked example 4: a small residual, a wrong answer
<!-- bite: 8406bb1b-57f6-48c2-a398-8a32e192af66 -->

The system $x_1 + x_2 = 2$, $x_1 + 1.0001x_2 = 2.0001$ has the answer $\mathbf x = (1, 1)$. A solver returns $\tilde{\mathbf x} = (2, 0)$. Find the residual and the error.

What we know: $A = \begin{pmatrix} 1 & 1 \\ 1 & 1.0001 \end{pmatrix}$, $\mathbf b = (2, 2.0001)$. What we want: $\mathbf r = ?$, the error $= ?$, $\kappa = ?$

$$\begin{aligned}
\mathbf r &= A\tilde{\mathbf x} - \mathbf b &&\text{the formula} \\
\mathbf r &= (2 + 0 - 2,\ 2 + 0 - 2.0001) &&\text{put in } \tilde{\mathbf x} \\
\mathbf r &= (0,\ -0.0001) &&\text{subtract} \\
\frac{\|\mathbf r\|}{\|\mathbf b\|} &= \frac{0.0001}{2.828} = 3.5 \times 10^{-5} &&\text{relative residual} \\
\tilde{\mathbf x} - \mathbf x &= (1,\ -1) &&\text{the error} \\
\frac{\|\tilde{\mathbf x} - \mathbf x\|}{\|\mathbf x\|} &= \frac{\sqrt2}{\sqrt2} = 1 = 100\% &&\text{relative error} \\
\lambda &= 2.00005 \text{ and } 0.00005 &&\text{eigenvalues of } A \\
\kappa &= \frac{2.00005}{0.00005} \approx 4 \times 10^4 &&\text{divide}
\end{aligned}$$

The residual is tiny and the answer is completely wrong. The bound allows it: $4 \times 10^4 \times 3.5 \times 10^{-5} = 1.4$, an error of up to $140\%$. **A small residual does not mean a small error when $\kappa$ is large.**

## Seeing worked example 4
<!-- bite: 925f8340-0e9a-43ed-aa11-11ad446ece1c -->

![The lines x₁ + x₂ = 2 and x₁ + 1.0001x₂ = 2.0001 are almost the same line and cross at (1, 1). The guess (2, 0) lies on the first line and misses the second by 0.0001: residual (0, −0.0001), error 100%. κ ≈ 40,000](../../images/sweep-ls-residual-error.svg)

The two lines are the shallow merge from "Think of it like this": they differ by at most $0.0002$ across the whole picture, so they look like one line. Every point along it nearly satisfies both equations, which is why $(2, 0)$ has a tiny residual.

## Sparse systems and direct sparse solvers
<!-- bite: d74bedb9-b084-48b8-8b7b-47f2fe4514c4 -->

Most large real systems are sparse: FEM, circuit simulation, PDEs and networks. A million unknowns with about ten nonzeros per row needs $10^7$ stored numbers, against $10^{12}$ for the full matrix.

**Storage formats:** CSR stores row by row and is fast for $A\mathbf x$; CSC stores column by column; COO stores (row, column, value) triples and is easy to build, then converted before computing.

**Direct sparse solvers** are sparse LU or Cholesky. Their enemy is fill-in. Reordering the rows and columns first, with AMD (approximate minimum degree) or METIS nested dissection, keeps the fill small, and a good ordering against a bad one often differs by orders of magnitude in memory and time. Libraries such as UMFPACK, CHOLMOD and MUMPS do this for you.

## Iterative solvers
<!-- bite: ca4a745b-097f-45e3-9c5d-cce6b5798a31 -->

When even a sparse factorisation is too big, iterative solvers start from a guess and improve it. They only need products $A\mathbf v$, so the matrix never has to be stored ("matrix-free").

| Method | Use it for |
|---|---|
| **Conjugate gradient (CG)** | symmetric positive definite matrices: the workhorse |
| MINRES | symmetric matrices that are not positive definite |
| **GMRES** | general nonsymmetric matrices |
| BiCGSTAB | nonsymmetric, cheaper per step than GMRES |

CG reaches the exact answer in at most $n$ steps in exact arithmetic, and usually gets close far sooner. Its error bound shrinks every step by

$$\frac{\sqrt{\kappa} - 1}{\sqrt{\kappa} + 1}$$

It depends on $\sqrt\kappa$, not $\kappa$, which makes a large difference (worked example 5). The classic Jacobi and Gauss–Seidel iterations are worked by hand in [[mathematics/07-applied-and-computational/01-numerical-methods/05a-elimination-and-iterative-solvers|05a]].

## Preconditioning
<!-- bite: 49e8bfd9-ac6a-4bb0-8488-9369d71cf0ce -->

On real problems an iterative solver without help often fails to converge in useful time. A preconditioner $M \approx A$, cheap to solve with, turns the system into

$$M^{-1}A\mathbf x = M^{-1}\mathbf b$$

whose $\kappa$ is much smaller. Common choices:

1. **Jacobi**: $M$ is the diagonal of $A$. Trivial and weak.
2. **Incomplete LU or Cholesky (ILU, IC)**: factor $A$ roughly, dropping small fill-in.
3. **Multigrid**: about $n$ operations for elliptic PDEs, which is the best possible.
4. **Domain decomposition**: splits the problem into pieces that run in parallel.

The preconditioner is not an extra: it is most of the method, and most research in this area is about preconditioners.

## Worked example 5: counting CG steps
<!-- bite: 8f3b6131-42c9-4a11-b581-b765e6193f05 -->

For $\kappa = 100$, how many steps does CG's bound take to reach $10^{-6}$, against a method whose rate uses $\kappa$ itself, $\frac{\kappa - 1}{\kappa + 1}$ (steepest descent)?

What we know: $\kappa = 100$, target $10^{-6}$. What we want: $k = ?$ for each.

$$\begin{aligned}
\rho &= \frac{\sqrt\kappa - 1}{\sqrt\kappa + 1} = \frac{10 - 1}{10 + 1} &&\text{CG's rate, put in } \sqrt{100} = 10 \\
\rho &= 0.818 &&\text{divide} \\
\rho^k &\leq 10^{-6} &&\text{the target} \\
k &\geq \frac{\ln 10^{-6}}{\ln \rho} &&\text{take logs (both negative)} \\
k &\geq \frac{-13.816}{-0.2007} = 68.8 &&\text{put in the values} \\
\rho_{\text{SD}} &= \frac{99}{101} = 0.9802 &&\text{the rate using } \kappa \\
k &\geq \frac{-13.816}{-0.0200} = 690.8 &&\text{put in the values}
\end{aligned}$$

CG needs $69$ steps; the method using $\kappa$ needs $691$, ten times as many. A preconditioner that cut $\kappa$ to $4$ would make CG's rate $\frac{1}{3}$, and about $13$ steps.

## Seeing worked example 5
<!-- bite: e34c029d-d733-4f3d-a2e6-2dc4691df765 -->

![For κ = 100, the error bound per step: CG shrinks by (√κ − 1)/(√κ + 1) = 0.818 and reaches 10⁻⁶ in 69 steps; a rate of (κ − 1)/(κ + 1) = 0.980 needs 691 steps](../../images/sweep-ls-cg-rate.svg)

Both lines fall straight on a log scale, because the bound shrinks by the same factor each step. The green CG line is steeper, $0.818$ a step, and reaches $10^{-6}$ at step $69$; the red line, $0.980$ a step, takes $691$.

## Choosing a solver
<!-- bite: 0166ca7a-eb9d-4353-9387-1875aeb9c27d -->

```text
Is A small (n under about 1000) and dense?
├── symmetric positive definite? → Cholesky
├── general?                     → LU with partial pivoting
├── least squares?               → QR  (never the normal equations)
└── singular or nearly so?       → SVD

Is A large and sparse?
├── direct still fits in memory? → sparse Cholesky or LU, with reordering
└── too big?                     → CG (SPD) or GMRES, with a preconditioner
```

## Common pitfalls and practical rules
<!-- bite: e5f4363d-7b5a-4881-9a7c-89558b9b5615 -->

1. **Trusting a small residual.** Check $\kappa$ too; worked example 4 had a tiny residual and a $100\%$ error.
2. **Forming the normal equations.** They square $\kappa$; use QR or SVD.
3. **Blaming the solver for ill-conditioning.** A large $\kappa$ is the problem's; rescale the variables or reformulate.
4. **Running an iterative solver with no preconditioner** on a real problem and waiting forever.
5. **Running out of memory in a sparse direct solver.** Fill-in can exceed RAM with no warning; that is the moment to switch to an iterative solver.
6. **Writing your own.** Use LAPACK, SuiteSparse or PETSc, directly or through NumPy and SciPy, and tell the library the matrix's structure (symmetric, banded, triangular): it is free speed.

## Check your understanding
<!-- bite: 68d12758-8298-4500-b354-155598878fb9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4ac9c326" -->
   A system has $\kappa(A) = 10^{10}$ and is solved in double precision (about $16$ digits) by a stable solver. About how many digits of the answer can you trust?

   - [ ] $16$
   - [ ] $10$
   - [x] $6$
   - [ ] none

   <details><summary>Answer</summary>

   About $6$. The rule of thumb says $\kappa = 10^k$ costs $k$ digits, and $16 - 10 = 6$.

   </details>

2. <!-- q: mcq id="d937a5ca" -->
   A solver returns an answer whose relative residual is $10^{-14}$, for a matrix with $\kappa = 10^{12}$. What can you say about the answer?

   - [ ] It is correct to about $14$ digits
   - [x] It may be wrong in every digit after the second
   - [ ] It is exact
   - [ ] The solver must have failed

   <details><summary>Answer</summary>

   The relative error can be up to $\kappa$ times the relative residual: $10^{12} \times 10^{-14} = 10^{-2}$. So only about two digits are guaranteed, however small the residual looks.

   </details>

3. <!-- q: mcq id="7192f913" -->
   You must solve a $10^7 \times 10^7$ sparse, nonsymmetric system whose factors would not fit in memory. What should you use?

   - [ ] Dense LU with partial pivoting
   - [ ] Conjugate gradient with no preconditioner
   - [x] GMRES with a preconditioner
   - [ ] Cholesky

   <details><summary>Answer</summary>

   GMRES with a preconditioner. The matrix is too big to factor, so the solver must be iterative; it is nonsymmetric, which rules out CG and Cholesky; and on a real problem the preconditioner is what makes it converge.

   </details>

4. <!-- q: mcq id="62c2a7b8" -->
   A least squares fit has $\kappa(A) = 10^7$. What happens if you solve it through the normal equations $A^T A\mathbf x = A^T\mathbf b$ in double precision?

   - [ ] Nothing: the normal equations are exact
   - [ ] You lose $7$ digits, the same as QR
   - [x] $\kappa$ becomes $10^{14}$, leaving about $2$ good digits
   - [ ] The answer becomes more accurate

   <details><summary>Answer</summary>

   Forming $A^T A$ squares the condition number to $10^{14}$, so about $16 - 14 = 2$ digits survive. QR on $A$ keeps about $16 - 7 = 9$.

   </details>

## Check your understanding: worked problems
<!-- bite: 871b5194-4b8f-41b1-871c-e64bf39c515a -->

1. <!-- q: exact id="e9ce7c75" answer="9" tolerance="0" -->
   Find $\kappa(A)$ for the symmetric matrix $A = \begin{pmatrix} 5 & 4 \\ 4 & 5 \end{pmatrix}$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   (5 - \lambda)^2 - 4^2 &= 0 &&\text{the eigenvalue equation} \\
   5 - \lambda &= \pm 4 &&\text{square root} \\
   \lambda &= 9 \text{ or } 1 &&\text{rearrange} \\
   \kappa &= \frac{9}{1} = 9 &&\lambda_{\max} / \lambda_{\min}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="f048792c" answer="50" tolerance="0" -->
   A system has $\kappa(A) = 500$. The right-hand side $\mathbf b$ is measured with a relative error of $0.1\%$. What is the largest possible relative error in $\mathbf x$, in percent?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{\|\delta\mathbf x\|}{\|\mathbf x\|} &\leq \kappa\,\frac{\|\delta\mathbf b\|}{\|\mathbf b\|} &&\text{the bound} \\
   \frac{\|\delta\mathbf x\|}{\|\mathbf x\|} &\leq 500 \times 0.1\% &&\text{put in the values} \\
   \frac{\|\delta\mathbf x\|}{\|\mathbf x\|} &\leq 50\% &&\text{multiply}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c71e2e48" answer="4" tolerance="0" -->
   A least squares problem has $\kappa(A) = 10^6$ and is solved through the normal equations in double precision (about $16$ digits). About how many correct digits are left?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \kappa(A^T A) &= \kappa(A)^2 = (10^6)^2 = 10^{12} &&\text{squaring} \\
   \text{digits left} &\approx 16 - 12 = 4 &&\text{the rule of thumb}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="bea48948" answer="139" tolerance="0" -->
   How many conjugate gradient steps does the error bound need to fall below $10^{-6}$ when $\kappa = 400$? Give a whole number of steps.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \rho &= \frac{\sqrt{400} - 1}{\sqrt{400} + 1} = \frac{19}{21} = 0.9048 &&\text{CG's rate} \\
   k &\geq \frac{\ln 10^{-6}}{\ln 0.9048} &&\text{rearrange } \rho^k \leq 10^{-6} \\
   k &\geq \frac{-13.816}{-0.1001} = 138.04 &&\text{put in the values}
   \end{aligned}$$

   So $139$ steps.

   </details>

## Before moving on
<!-- bite: 1b7d2871-886f-4a2b-8411-708b88f12d41 -->

You can compute $\kappa$ for a small matrix and turn it into lost digits, explain why the normal equations and small residuals mislead, and pick between direct and iterative solvers. The next lesson works elimination with pivoting, Jacobi and Gauss–Seidel by hand on small systems, so you can see each step these solvers take.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/05a-elimination-and-iterative-solvers|05a — Elimination with Pivoting, Jacobi and Gauss–Seidel]]: elimination and the two classic iterations, worked by hand.

---

## Related
<!-- bite: 64bdcc22-e567-4c3b-96a8-c4894bad7493 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Eigenvalues 1]]: the other big linear-algebra computation
- [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|PDEs]]: where the huge sparse systems come from
- [[mathematics/07-applied-and-computational/01-numerical-methods/14-numerical-optimisation-1|Numerical Optimisation]]: a linear solve inside every Newton step
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 9e8d8d2d-9685-46f8-9dd4-a808fa829278 -->

**Level:** Intermediate → Advanced. **Covers:** the condition number and the digits it costs, what makes systems ill-conditioned, the normal equations, residual versus error, sparse storage and direct sparse solvers, Krylov methods (CG, MINRES, GMRES, BiCGSTAB), preconditioning, and choosing a solver. Part 2 of 2 on linear systems. **Sources:** Trefethen and Bau, *Numerical Linear Algebra*; Golub and Van Loan, *Matrix Computations*; Saad, *Iterative Methods for Sparse Linear Systems*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
