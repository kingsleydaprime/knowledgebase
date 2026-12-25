---
id: e7209fb6-5456-4d14-bd47-8948d50ad32e
---

# Eigenvalues 1: the Power Method and the QR Algorithm

**An eigenvalue of a square matrix $A$ is a number $\lambda$ for which some nonzero vector $\mathbf v$ is only stretched by $A$, never turned: $A\mathbf v = \lambda\mathbf v$. A computer finds eigenvalues by repeating a cheap step until the numbers settle, never by solving the characteristic polynomial.**

## Before you start
<!-- bite: bb984afe-24d7-43fb-8203-0ce06cfe3983 -->

You should know what an eigenvalue and an eigenvector are and how to find them for a $2 \times 2$ matrix by hand, as in [[mathematics/04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues and Eigenvectors]]. [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]] introduced QR, the factorisation this part repeats. A calculator, or a few lines of Python, will help you check the numbers.

After this part you will be able to:

1. say why programs never find eigenvalues from the characteristic polynomial;
2. run the power method by hand and read off the eigenvalue with the Rayleigh quotient;
3. work out how many steps the power method needs from the ratio $\lambda_2/\lambda_1$;
4. do one QR step by hand and say what Hessenberg form, shifts and deflation add.

## What finding eigenvalues numerically is
<!-- bite: 3d0c9ae1-c7af-4e4f-b95c-d87e4cc2dfff -->

Why do a bridge engineer, a control engineer and Google all need the same numbers from a matrix?

Because the eigenvalues say how a system behaves when it is left to run:

| Where | What the eigenvalues are |
|---|---|
| [[control-theory/56-state-space-1\|Control theory]] | the poles of $A$: they decide stability |
| [[continuum-mechanics/02-index-notation-and-tensors-3\|Continuum mechanics]] | principal stresses and strains |
| Structural analysis | natural frequencies of vibration |
| [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index\|PCA]] | the variances along the covariance matrix's eigenvectors |
| [[mathematics/02-discrete-math/07-graph-theory\|Graphs]] | PageRank is the top eigenvector of the link matrix |
| [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-2\|Iterative solvers]] | how fast they converge |

By hand you meet $2 \times 2$ and $3 \times 3$ matrices. In practice $A$ has thousands or millions of rows, so the eigenvalues must come from a method that repeats one step until the answer stops changing.

## Think of it like this
<!-- bite: e0b2a4f1-6c1d-4f63-9a6e-2c5a1f0e7b31 -->

A piece of gist enters a big WhatsApp family group. Each day everybody forwards what they heard to the people they talk to. Whatever the gist was on day one, after a week the same few aunties are holding most of it, because they are the ones everybody talks to. Start the gist anywhere and the same pattern comes out.

That settled pattern is the top eigenvector of the "who talks to whom" matrix, and forwarding once a day is multiplying by that matrix. The power method in this part is exactly this: multiply again and again and watch what the vector settles into.

Where the picture stops working: forwarding only ever shows you the strongest pattern. To get the other eigenvalues you need the QR algorithm, which runs the same idea on every direction at once.

## Terms used in this part
<!-- bite: 7d3f5c2a-1b8e-4e0a-b6d4-93c2e8a1f054 -->

1. **Characteristic polynomial**: This is $p(\lambda) = \det(A - \lambda I)$; its roots are the eigenvalues.
2. **Dominant eigenvalue**: This is the eigenvalue biggest in size, written $\lambda_1$; the next one is $\lambda_2$.
3. **Rayleigh quotient**: This is the number $\dfrac{\mathbf v^T A\mathbf v}{\mathbf v^T\mathbf v}$, which equals $\lambda$ exactly when $\mathbf v$ is an eigenvector and is close to $\lambda$ when $\mathbf v$ is close to one.
4. **Similar matrices**: These are matrices $B = Q^{-1}AQ$; they have the same eigenvalues.
5. **Hessenberg form**: This is a matrix that is upper triangular plus one diagonal just below the main one.
6. **Shift**: This is a number $\sigma$ subtracted from the diagonal, $A - \sigma I$, which moves every eigenvalue by $\sigma$ and leaves the eigenvectors alone.
7. **Deflation**: This is splitting off an eigenvalue once it has converged and carrying on with the smaller matrix that is left.

## Why not the characteristic polynomial
<!-- bite: b9d5d4cf-3b94-4f42-85b6-f8bcdc4faa77 -->

On paper you solve $\det(A - \lambda I) = 0$. A program never does, for two reasons.

1. **Expanding the determinant by cofactors costs $O(n!)$.** At $n = 20$ that is $2.4 \times 10^{18}$ terms.
2. **Polynomial roots are badly conditioned in the coefficients.** [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Wilkinson's polynomial]] shows it: change one coefficient by one part in $10^7$ and roots move by about 3.

So software goes the other way. NumPy's `np.roots()` builds a matrix whose eigenvalues are the polynomial's roots (the companion matrix) and calls an eigenvalue routine, because eigenvalue algorithms are stable and root-finding from coefficients is not.

There is also a hard limit: the Abel–Ruffini theorem says polynomials of degree 5 and above have no general formula for their roots. Eigenvalues are roots of such a polynomial, so every eigenvalue method for $n \ge 5$ has to repeat a step until it converges.

## Worked example 1: eigenvalues of a 2 × 2 by hand
<!-- bite: 2a6c8e15-4f7b-4d39-8c1e-5b0d7a3f9e62 -->

Find the eigenvalues of $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$. This matrix runs through the whole part, so the exact answer is useful for checking.

What we know: $A$, and $\lambda^2 - (\text{trace})\lambda + \det A = 0$ for a $2 \times 2$. What we want: $\lambda_1 = ?$, $\lambda_2 = ?$

$$\begin{aligned}
\text{trace} &= 2 + 3 = 5 &&\text{add the diagonal} \\
\det A &= 2 \times 3 - 1 \times 1 = 5 &&\text{the determinant} \\
p(\lambda) &= \lambda^2 - 5\lambda + 5 &&\text{put in the values} \\
\lambda &= \frac{5 \pm \sqrt{25 - 20}}{2} &&\text{quadratic formula} \\
\lambda &= \frac{5 \pm \sqrt 5}{2} &&\text{work out the root} \\
\lambda_1 &= \frac{5 + 2.236}{2} = 3.618, \quad \lambda_2 = \frac{5 - 2.236}{2} = 1.382 &&\text{the two values}
\end{aligned}$$

Check: $3.618 + 1.382 = 5$, the trace, and $3.618 \times 1.382 = 5.000$, the determinant.

![The parabola p(λ) = λ² − 5λ + 5 crosses zero at λ = 1.382 and λ = 3.618; it starts at 5 and its lowest point is −1.25 at λ = 2.5](../../images/sweep-eig-charpoly.svg)

## The power method
<!-- bite: 670aebbb-8c7a-451a-9b26-d5a0f66fe6eb -->

The simplest method that works, and the seed of every other one:

```text
v ← any starting vector
repeat:
    v ← A v
    v ← v / ‖v‖          rescale, or the numbers overflow
λ ≈ vᵀAv / vᵀv            the Rayleigh quotient
```

**Why it works.** Write the starting vector as a mix of eigenvectors, $\mathbf v_0 = c_1\mathbf x_1 + c_2\mathbf x_2 + \cdots$. Each multiplication by $A$ multiplies the $i$-th piece by $\lambda_i$, so after $k$ steps

$$A^k\mathbf v_0 = \lambda_1^k\left(c_1\mathbf x_1 + c_2\left(\frac{\lambda_2}{\lambda_1}\right)^k\mathbf x_2 + \cdots\right)$$

Every piece except the first shrinks by $|\lambda_2/\lambda_1|$ each step, so the direction settles onto $\mathbf x_1$.

**Limits:** it finds only the dominant eigenvalue; it fails when $|\lambda_1| = |\lambda_2|$; and $\mathbf v_0$ must have some of $\mathbf x_1$ in it ($c_1 \ne 0$), which a random start almost always does.

PageRank is the power method on the web's link matrix; the damping factor makes sure there is a single dominant eigenvector. → [[mathematics/02-discrete-math/07-graph-theory|Graph Theory]]

## Worked example 2: three power steps by hand
<!-- bite: 4b8e1d27-9c3a-4f50-a6e2-7d1c0b5f8a93 -->

Run three steps of the power method on $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$ from $\mathbf v_0 = (1, 0)$, and give the Rayleigh quotient after each step.

What we know: $A$, $\mathbf v_0$, and $\lambda \approx \dfrac{\mathbf v^T A\mathbf v}{\mathbf v^T\mathbf v}$. What we want: $\lambda$ after steps 1, 2 and 3 $= ?$ The quotient does not care about the length of $\mathbf v$, so we scale to whole numbers instead of to length 1.

$$\begin{aligned}
\mathbf v_1 &= A\mathbf v_0 = (2,\ 1) &&\text{step 1} \\
A\mathbf v_1 &= (2 \cdot 2 + 1,\ 2 + 3 \cdot 1) = (5,\ 5) &&\text{multiply for the quotient} \\
\lambda &\approx \frac{2 \cdot 5 + 1 \cdot 5}{2^2 + 1^2} = \frac{15}{5} = 3 &&\text{quotient after step 1} \\
\mathbf v_2 &= (5,\ 5) \to (1,\ 1) &&\text{step 2, divide by 5} \\
A\mathbf v_2 &= (3,\ 4), \quad \lambda \approx \frac{3 + 4}{2} = 3.5 &&\text{quotient after step 2} \\
\mathbf v_3 &= (3,\ 4) &&\text{step 3} \\
A\mathbf v_3 &= (2 \cdot 3 + 4,\ 3 + 3 \cdot 4) = (10,\ 15) &&\text{multiply} \\
\lambda &\approx \frac{3 \cdot 10 + 4 \cdot 15}{3^2 + 4^2} = \frac{90}{25} = 3.6 &&\text{quotient after step 3}
\end{aligned}$$

So the estimates go $3, 3.5, 3.6$ towards $\lambda_1 = 3.618$ from worked example 1.

## Seeing the power method
<!-- bite: b428283f-27e5-4ea5-8131-66b7a372484c -->

![Power method on A = [2 1; 1 3] from v = (1, 0): the arrow turns 0°, 26.6°, 45°, 53.1°, 56.3°, 57.5° towards the eigenvector at 58.3°; the Rayleigh quotient goes 3, 3.5, 3.6, 3.6154, 3.6176 towards λ₁ = 3.6180](../../images/sweep-eig-power.svg)

Worked example 2's vectors $(2, 1)$, $(1, 1)$ and $(3, 4)$ point at $26.6°$, $45°$ and $53.1°$; two more steps reach $56.3°$ and $57.5°$, closing on the eigenvector at $58.3°$. The gap shrinks by about $\lambda_2/\lambda_1 = 0.38$ a step.

## Worked example 3: how many steps?
<!-- bite: 8c1f6a39-2d4e-4b7a-9e05-3f6b1c8d2a74 -->

The direction error after $k$ steps is about $r^k$ with $r = |\lambda_2/\lambda_1|$. How many steps bring it below $10^{-6}$ for $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$, and for a matrix with $r = 0.99$?

What we know: $r = 1.382/3.618 = 0.382$ (worked example 1), the target $10^{-6}$, and $r^k = 10^{-6}$. What we want: $k = ?$

$$\begin{aligned}
r^k &= 10^{-6} &&\text{the condition} \\
k\ln r &= \ln 10^{-6} &&\text{take logs} \\
k &= \frac{\ln 10^{-6}}{\ln r} &&\text{rearrange} \\
k &= \frac{-13.82}{\ln 0.382} = \frac{-13.82}{-0.962} = 14.4 &&\text{put in } r = 0.382 \\
k &= \frac{-13.82}{\ln 0.99} = \frac{-13.82}{-0.01005} = 1375 &&\text{put in } r = 0.99
\end{aligned}$$

So $15$ steps for our matrix, and $1{,}375$ steps when the top two eigenvalues are within 1% of each other.

## Seeing worked example 3
<!-- bite: 5e9a2c40-7b1d-4c86-8f3e-a0d4b6e1c725 -->

![Error (λ₂/λ₁)ᵏ on a log scale: ratio 0.382 falls below 10⁻⁶ at step 15, ratio 0.9 at step 132, and ratio 0.99 has only reached 0.22 by step 150 and needs 1,375](../../images/sweep-eig-rate.svg)

Each line is $r^k$ on a log scale, so it is straight and its slope is $\ln r$. Ratio $0.382$ crosses $10^{-6}$ at step $15$, ratio $0.9$ at step $132$; ratio $0.99$ is still at $0.22$ after $150$ steps. The power method is fast only when $\lambda_1$ stands well clear of $\lambda_2$.

## The QR algorithm
<!-- bite: 387bf8e0-2e85-428b-838a-06af36caed61 -->

The QR algorithm finds every eigenvalue at once. It is the workhorse behind `numpy.linalg.eig`:

```text
A₀ = A
repeat:
    Qₖ Rₖ = Aₖ          QR-factorise
    Aₖ₊₁ = Rₖ Qₖ         multiply back in the REVERSE order
```

Since $R_k = Q_k^T A_k$, the new matrix is $A_{k+1} = Q_k^T A_k Q_k$: similar to $A_k$, so it has the same eigenvalues. Repeating it drives the entries below the diagonal to zero, and the eigenvalues appear on the diagonal.

Why it works: the QR step quietly runs the power method on all the eigenvectors together, keeping them perpendicular with the $Q$. The worked example shows the top-left entry following the same numbers the power method gave.

## Worked example 4: one QR step by hand
<!-- bite: 1d7b3e58-6a2f-4e91-b0c4-8e5f2a7d3c16 -->

Do one QR step on $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$.

What we know: the columns $\mathbf a_1 = (2, 1)$ and $\mathbf a_2 = (1, 3)$, and Gram–Schmidt: $\mathbf q_1 = \mathbf a_1/\|\mathbf a_1\|$, $r_{12} = \mathbf q_1 \cdot \mathbf a_2$. What we want: $Q = ?$, $R = ?$, $A_1 = RQ = ?$

$$\begin{aligned}
r_{11} &= \|\mathbf a_1\| = \sqrt{2^2 + 1^2} = \sqrt 5 &&\text{length of column 1} \\
\mathbf q_1 &= \tfrac{1}{\sqrt 5}(2,\ 1) &&\text{divide by it} \\
r_{12} &= \mathbf q_1 \cdot \mathbf a_2 = \tfrac{1}{\sqrt 5}(2 + 3) = \sqrt 5 &&\text{how much of } \mathbf q_1 \text{ is in } \mathbf a_2 \\
\mathbf a_2 - r_{12}\mathbf q_1 &= (1,\ 3) - (2,\ 1) = (-1,\ 2) &&\text{remove it} \\
r_{22} &= \sqrt{1 + 4} = \sqrt 5, \quad \mathbf q_2 = \tfrac{1}{\sqrt 5}(-1,\ 2) &&\text{length, then divide} \\
A_1 &= RQ = \begin{pmatrix} \sqrt5 & \sqrt5 \\ 0 & \sqrt5 \end{pmatrix}\frac{1}{\sqrt 5}\begin{pmatrix} 2 & -1 \\ 1 & 2 \end{pmatrix} &&\text{reverse order} \\
A_1 &= \begin{pmatrix} 2 + 1 & -1 + 2 \\ 1 & 2 \end{pmatrix} = \begin{pmatrix} 3 & 1 \\ 1 & 2 \end{pmatrix} &&\text{the } \sqrt5 \text{ cancels}
\end{aligned}$$

Check: the trace is still $3 + 2 = 5$ and the determinant still $6 - 1 = 5$, so the eigenvalues have not changed. The diagonal moved from $(2, 3)$ to $(3, 2)$: the big eigenvalue is heading for the top-left corner.

## Seeing worked example 4
<!-- bite: 6f2d8b41-3c7e-4a5d-9b18-c4e0a7f2d593 -->

![Left: unshifted QR on [2 1; 1 3]; the top-left entry goes 2, 3, 3.5, 3.6, 3.6154 towards 3.618, the bottom-right goes to 1.382 and the off-diagonal goes 1, 1, 0.5, 0.2, 0.077 to 0. Right: the bottom off-diagonal of [2 1 0; 1 3 1; 0 1 4] on a log scale; unshifted it reaches 0.066 after 5 steps, shifted it goes 0.75, 0.27, 0.0072, 1.2 × 10⁻⁷, 6.3 × 10⁻²²](../../images/sweep-eig-qr-steps.svg)

Left: after worked example 4's first step, the top-left entry goes $3.5, 3.6, 3.6154$, the same numbers as worked example 2's quotients. The off-diagonal halves, then shrinks by about $0.38$ a step. Right: on a $3 \times 3$, a shift (next bite) turns that slow shrink into $0.0072 \to 1.2 \times 10^{-7} \to 6.3 \times 10^{-22}$, each number roughly the cube of the one before.

## Making QR practical
<!-- bite: 9a4c2e67-8d1f-4b3a-a5e9-2f7c0d8b6e14 -->

Plain QR is too slow for real use. Three refinements make it the method LAPACK uses (`dgeev`, `dsyev`):

1. **Reduce to Hessenberg form first.** One $O(n^3)$ pass makes $A$ upper triangular plus one subdiagonal, and QR keeps that shape. Each QR step then costs $O(n^2)$ instead of $O(n^3)$. A symmetric matrix becomes tridiagonal, and each step costs $O(n)$.
2. **Shift.** Factor $A_k - \sigma I$ and add $\sigma I$ back after multiplying. With $\sigma$ close to an eigenvalue, the bottom off-diagonal collapses: for symmetric matrices each error is roughly the cube of the last, as the picture showed. The Wilkinson shift is the standard choice of $\sigma$.
3. **Deflate.** When an off-diagonal entry is negligible, that eigenvalue is done; split the matrix and carry on with the smaller pieces.

With all three the whole job costs $O(n^3)$, about $10n^3$ operations for a nonsymmetric matrix, and a few steps per eigenvalue.

## Common pitfalls when computing eigenvalues
<!-- bite: 3a671803-9ad8-4706-a169-c39f5aa96fdd -->

1. **Finding the roots of $\det(A - \lambda I)$ in a program.** It is slow and badly conditioned; call an eigenvalue routine.
2. **Forgetting to rescale in the power method.** $A^k\mathbf v$ overflows or underflows within a few hundred steps.
3. **Trusting the power method when $|\lambda_2/\lambda_1|$ is near 1.** It needs thousands of steps (worked example 3), and it fails outright when two eigenvalues have the same size, such as $2$ and $-2$.
4. **Writing your own QR loop for real work.** Without Hessenberg reduction, shifts and deflation it is hopelessly slow; use LAPACK through NumPy, SciPy or Eigen.
5. **Asking for everything when you need one number.** `eigvals` skips the eigenvectors and is much cheaper than `eig`.

## Check your understanding
<!-- bite: 2c8e5a71-4f9b-4d16-8a3c-b7e1d0f6a258 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b2e9c14" -->
   Why does NumPy's `np.roots()` find the roots of a polynomial by computing eigenvalues of a matrix?

   - [ ] Eigenvalue routines are older and better tested
   - [x] Eigenvalue algorithms are stable, and finding roots from the coefficients is badly conditioned
   - [ ] Matrices use less memory than polynomials
   - [ ] There is a formula for eigenvalues but not for roots

   <details><summary>Answer</summary>

   Eigenvalue algorithms are stable, and finding roots from the coefficients is badly conditioned. A tiny change in a coefficient can move the roots a long way, while a stable eigenvalue routine gives the exact eigenvalues of a matrix very close to the companion matrix.

   </details>

2. <!-- q: mcq id="a7d4f031" -->
   A matrix has eigenvalues $10$, $9.9$ and $1$. How will the power method behave?

   - [ ] It converges to $1$, the smallest
   - [ ] It converges to $10$ in a handful of steps
   - [x] It converges to $10$, but slowly, since $9.9/10 = 0.99$
   - [ ] It cannot start, because the eigenvalues are too close

   <details><summary>Answer</summary>

   It converges to $10$, but slowly. The error shrinks by $9.9/10 = 0.99$ a step, so it needs about $1{,}375$ steps for six digits.

   </details>

3. <!-- q: mcq id="e1c6b8a2" -->
   One QR step turns $A_k$ into $A_{k+1} = R_kQ_k$. What stays the same?

   - [ ] Every entry of the matrix
   - [x] The eigenvalues
   - [ ] The diagonal entries
   - [ ] The off-diagonal entries

   <details><summary>Answer</summary>

   The eigenvalues. $A_{k+1} = Q_k^T A_k Q_k$ is similar to $A_k$; the entries change, and the diagonal moves towards the eigenvalues.

   </details>

4. <!-- q: mcq id="3f9a0d57" -->
   Why do practical QR codes reduce the matrix to Hessenberg form first?

   - [ ] It makes the eigenvalues real
   - [ ] It removes the need for shifts
   - [x] Each QR step on a Hessenberg matrix costs $O(n^2)$ instead of $O(n^3)$
   - [ ] It finds the largest eigenvalue directly

   <details><summary>Answer</summary>

   Each QR step costs $O(n^2)$ instead of $O(n^3)$. The reduction costs $O(n^3)$ once, and QR keeps the Hessenberg shape, so every later step is cheap.

   </details>

## Check your understanding: worked problems
<!-- bite: 7e1b4d93-0a6c-4f28-b5d7-1c9e3a8f2b60 -->

1. <!-- q: exact id="c4a8e2f9" answer="4" tolerance="0.001" -->
   Run the power method on $A = \begin{pmatrix} 4 & 1 \\ 2 & 3 \end{pmatrix}$ from $\mathbf v_0 = (0, 1)$ for one step. What is the Rayleigh quotient $\dfrac{\mathbf v_1^T A\mathbf v_1}{\mathbf v_1^T\mathbf v_1}$?

   <details><summary>Answer</summary>

   What we know: $A$, $\mathbf v_0 = (0, 1)$. What we want: the quotient $= ?$

   $$\begin{aligned}
   \mathbf v_1 &= A\mathbf v_0 = (1,\ 3) &&\text{column 2 of } A \\
   A\mathbf v_1 &= (4 + 3,\ 2 + 9) = (7,\ 11) &&\text{multiply again} \\
   \lambda &\approx \frac{1 \cdot 7 + 3 \cdot 11}{1^2 + 3^2} = \frac{40}{10} = 4 &&\text{the quotient}
   \end{aligned}$$

   The quotient is $4$, on its way to $\lambda_1 = 5$ (trace $7$, determinant $10$, so the eigenvalues are $5$ and $2$).

   </details>

2. <!-- q: exact id="8d3b6f1e" answer="46" tolerance="0" -->
   The top two eigenvalues of a matrix are $5$ and $3$. How many power-method steps make the direction error $(3/5)^k$ smaller than $10^{-10}$? Give the smallest whole number.

   <details><summary>Answer</summary>

   What we know: $r = 3/5 = 0.6$, target $10^{-10}$. What we want: $k = ?$

   $$\begin{aligned}
   k &= \frac{\ln 10^{-10}}{\ln r} &&\text{the formula} \\
   k &= \frac{-23.03}{\ln 0.6} = \frac{-23.03}{-0.5108} = 45.1 &&\text{put in the values}
   \end{aligned}$$

   So $46$ steps.

   </details>

3. <!-- q: exact id="f2e7a95c" answer="4.92" tolerance="0.001" -->
   Do one QR step on $A = \begin{pmatrix} 3 & 4 \\ 4 & 0 \end{pmatrix}$ (column 1 has length 5). What is the top-left entry of $A_1 = RQ$?

   <details><summary>Answer</summary>

   What we know: $\mathbf a_1 = (3, 4)$, $\mathbf a_2 = (4, 0)$. What we want: $(A_1)_{11} = ?$

   $$\begin{aligned}
   r_{11} &= 5, \quad \mathbf q_1 = (0.6,\ 0.8) &&\text{length, then divide} \\
   r_{12} &= \mathbf q_1 \cdot \mathbf a_2 = 2.4 &&\text{dot product} \\
   \mathbf a_2 - r_{12}\mathbf q_1 &= (4 - 1.44,\ 0 - 1.92) = (2.56,\ -1.92) &&\text{remove it} \\
   r_{22} &= \sqrt{2.56^2 + 1.92^2} = 3.2, \quad \mathbf q_2 = (0.8,\ -0.6) &&\text{length, then divide} \\
   (A_1)_{11} &= r_{11}q_{11} + r_{12}q_{21} = 5 \times 0.6 + 2.4 \times 0.8 = 4.92 &&\text{row 1 of } R \text{ times column 1 of } Q
   \end{aligned}$$

   So the top-left entry is $4.92$.

   </details>

## Before moving on
<!-- bite: 0f5d9c28-6b3a-4e17-8d4c-a2e6f1b7c390 -->

You can say why the characteristic polynomial is the wrong tool, run the power method and read off $\lambda$ with the Rayleigh quotient, predict its speed from $\lambda_2/\lambda_1$, and do a QR step by hand. The power method only finds the biggest eigenvalue, and some eigenvalues are far more sensitive than others. The next part aims at any eigenvalue you choose, shows which matrices give trustworthy answers, and handles matrices too big for QR.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/09-eigenvalues-2|09 — Eigenvalues 2: Shifts, Sensitivity, Sparse Problems and the SVD]]: inverse iteration, why symmetric matrices are safe, Lanczos and Arnoldi, and the singular value decomposition.

---

## Related
<!-- bite: c98acd74-7cd5-4306-bb58-48cb3f72384b -->

- [[mathematics/04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues and Eigenvectors]]: the definitions and the hand method
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]]: the QR factorisation each step uses
- [[control-theory/56-state-space-1|State Space]]: where eigenvalues are the poles
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 3e8eaafa-6cda-49f3-aa22-474bed278765 -->

**Level:** Advanced. **Covers:** why not the characteristic polynomial, the power method and its speed, the Rayleigh quotient, the QR algorithm, and Hessenberg form, shifts and deflation. Part 1 of 2 on eigenvalues. **Sources:** Trefethen and Bau, *Numerical Linear Algebra*; Golub and Van Loan, *Matrix Computations*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
