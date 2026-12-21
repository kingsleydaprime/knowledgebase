---
id: 0755f88f-a010-4bef-a46d-86fee8b6bd52
---

# Eigenvalues 2: Shifts, Sensitivity, Sparse Problems and the SVD

**Inverse iteration finds the eigenvalue nearest a chosen number $\sigma$ by running the power method on $(A - \sigma I)^{-1}$. How far you can trust a computed eigenvalue depends on the matrix: symmetric matrices give eigenvalues that barely move under rounding, and some nonsymmetric ones give eigenvalues that move a lot.**

## Before you start
<!-- bite: 6c57fed0-e27b-486d-9d51-be314dc814ba -->

[[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Eigenvalues 1]] gave the power method, the Rayleigh quotient and the QR algorithm, all on $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$ with eigenvalues $3.618$ and $1.382$. This part keeps that matrix. You also need to solve a $2 \times 2$ system, as in [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems 1]].

After this part you will be able to:

1. use inverse iteration with a shift to find the eigenvalue you want;
2. show why symmetric eigenvalues are safe and nonsymmetric ones can be sensitive;
3. say when Lanczos and Arnoldi replace QR;
4. find the SVD of a $2 \times 2$ by hand and use it for rank, condition number and the best low-rank copy.

## What targeting and trusting eigenvalues is
<!-- bite: 4c7a1e93-2b5f-4d08-9e6c-1a3f8d2b7e45 -->

What if the eigenvalue you need is not the biggest one?

A structural engineer wants the lowest natural frequency of a building, not the highest. A physicist wants the energy level nearest a given value. The power method only finds the biggest, so this part first shows how to aim it with a shift.

Then two practical questions. Can you trust the number the computer gives back? That depends on whether the matrix is symmetric. And what if $A$ has a million rows, far too many for QR? Then you build a small matrix that holds the eigenvalues you care about. The part ends with the singular value decomposition, the factorisation to use when $A$ is not square or not symmetric.

## Think of it like this
<!-- bite: 8e3b6d10-5a2c-4f97-b1e4-7c9d0a6f3b28 -->

An old radio picks up every station a little, and the strongest one drowns the rest. Turn the dial to 99.3 and the station nearest 99.3 becomes the loudest, even if it is a weak one. Turn it closer and the others fade even more.

Inverse iteration is that dial. The shift $\sigma$ is where you set it, and the eigenvalue nearest $\sigma$ becomes the "loudest" one, the one the power method finds. Setting the dial closer makes it converge faster.

Where the picture stops working: you have to know roughly where the station is before you can tune to it. If $\sigma$ sits halfway between two eigenvalues, neither one wins.

## Terms used in this part
<!-- bite: 1f9d4b62-7e3a-4c85-a0b8-5d2e6c1a9f37 -->

1. **Inverse iteration**: This is the power method applied to $(A - \sigma I)^{-1}$, done by solving a system each step, never by forming the inverse.
2. **Rayleigh quotient iteration**: This is inverse iteration that updates the shift $\sigma$ to the latest Rayleigh quotient every step.
3. **Symmetric matrix**: This is a matrix with $A = A^T$.
4. **Krylov subspace**: This is the set of all combinations of $\mathbf v, A\mathbf v, A^2\mathbf v, \ldots, A^{m-1}\mathbf v$.
5. **Singular values**: These are the numbers $\sigma_1 \ge \sigma_2 \ge \cdots \ge 0$ on the diagonal of $\Sigma$ in $A = U\Sigma V^T$, the square roots of the eigenvalues of $A^TA$.
6. **Rank-$k$ approximation**: This is the matrix of rank $k$ closest to $A$.

## Inverse iteration and shifts
<!-- bite: 6a2e8f04-3d9b-4e71-8c5a-b0f7d1e4a962 -->

The eigenvalues of $(A - \sigma I)^{-1}$ are $\dfrac{1}{\lambda_i - \sigma}$, with the same eigenvectors as $A$. The eigenvalue of $A$ nearest $\sigma$ gives the biggest of these, so the power method on $(A - \sigma I)^{-1}$ finds it.

```text
factor A − σI once (LU)
repeat:
    solve (A − σI) w = v     two triangular solves, no inverse
    v ← w / ‖w‖
λ ≈ vᵀAv / vᵀv
```

The speed is set by the ratio of the two values nearest $\sigma$: $\dfrac{|\lambda_{\text{nearest}} - \sigma|}{|\lambda_{\text{next}} - \sigma|}$. The closer $\sigma$ is, the faster.

**Rayleigh quotient iteration** sets $\sigma$ to the latest Rayleigh quotient every step. For symmetric matrices the error is then roughly cubed each step, so three or four steps give full accuracy. The price is a fresh factorisation of $A - \sigma I$ each step.

## Worked example 1: inverse iteration with a shift
<!-- bite: 9d5c1a73-8e4f-4b26-a3d9-2e7b0f6c8a15 -->

Find the smaller eigenvalue of $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$ with shift $\sigma = 1$, starting from $\mathbf v_0 = (1, 0)$. Do two steps.

What we know: $A - \sigma I = \begin{pmatrix} 1 & 1 \\ 1 & 2 \end{pmatrix}$, and each step solves $(A - \sigma I)\mathbf w = \mathbf v$. What we want: $\lambda \approx ?$

$$\begin{aligned}
w_1 + w_2 &= 1, \quad w_1 + 2w_2 = 0 &&\text{solve } (A - I)\mathbf w = (1, 0) \\
w_2 &= -1, \quad w_1 = 2 &&\text{subtract the rows} \\
A\mathbf w &= (2 \cdot 2 - 1,\ 2 - 3) = (3,\ -1) &&\text{multiply for the quotient} \\
\lambda &\approx \frac{2 \cdot 3 + (-1)(-1)}{2^2 + 1^2} = \frac{7}{5} = 1.4 &&\text{quotient after step 1} \\
w_1 + w_2 &= 2, \quad w_1 + 2w_2 = -1 &&\text{step 2: solve with } (2, -1) \\
w_2 &= -3, \quad w_1 = 5 &&\text{subtract the rows} \\
A\mathbf w &= (10 - 3,\ 5 - 9) = (7,\ -4) &&\text{multiply} \\
\lambda &\approx \frac{5 \cdot 7 + (-3)(-4)}{25 + 9} = \frac{47}{34} = 1.3824 &&\text{quotient after step 2}
\end{aligned}$$

The true value is $1.3820$. The speed ratio is $\dfrac{|1.382 - 1|}{|3.618 - 1|} = \dfrac{0.382}{2.618} = 0.146$, against $0.382$ for the plain power method.

![Shift σ = 1: A's eigenvalues 1.382 and 3.618 become 1/(λ − 1) = 2.618 and 0.382, so 1.382, the one nearest the shift, becomes the biggest; the speed ratio drops from 0.382 to 0.146](../../images/sweep-eig-inverse-shift.svg)

## Symmetric is much easier
<!-- bite: f6ae55e9-51de-404a-838f-c1907dd84bd1 -->

Many matrices met in practice are symmetric: covariance matrices, Hessians, stiffness matrices, graph Laplacians. For them

$$A = A^T \implies \text{real eigenvalues and perpendicular eigenvectors}$$

and three good things follow.

1. **The eigenvalues are perfectly conditioned.** A change $\delta A$ moves each eigenvalue by at most its own size: $|\delta\lambda| \le \|\delta A\|$. Rounding is never magnified.
2. **About half the work**, with special fast methods: divide-and-conquer, MRRR, Jacobi.
3. **The Rayleigh quotient is accurate to second order.** An eigenvector correct to $10^{-8}$ gives an eigenvalue correct to about $10^{-16}$.

So use `numpy.linalg.eigh` or `scipy.linalg.eigh` for a symmetric matrix, not `eig`. It is faster, more accurate, and returns real numbers instead of complex ones with tiny imaginary parts.

Nonsymmetric eigenvalues have no such guarantee. Their sensitivity is $1/|\mathbf y^T\mathbf x|$, where $\mathbf x$ and $\mathbf y$ are the right and left unit eigenvectors. When the eigenvectors are nearly parallel the matrix is close to defective, and its eigenvalues can move a long way. Control engineers meet this often, because a state matrix is usually nonsymmetric.

## Worked example 2: the same nudge, two matrices
<!-- bite: 3b8f0e26-1c7d-4a59-b4e2-9f6a3d1c7e80 -->

Change one entry by $\delta = 10^{-6}$ in each matrix. How far do the eigenvalues move?

(a) Symmetric $S = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$, both off-diagonals made $1 + \delta$. (b) Nonsymmetric $N = \begin{pmatrix} 1 & 1000 \\ 0 & 1 \end{pmatrix}$, bottom-left made $\delta$.

What we know: $\det(M - \lambda I) = 0$. What we want: the new eigenvalues $= ?$

$$\begin{aligned}
(2 - \lambda)^2 - (1 + \delta)^2 &= 0 &&\text{(a) the determinant} \\
\lambda &= 2 \pm (1 + \delta) = 1 - \delta,\ 3 + \delta &&\text{take square roots} \\
\text{move} &= \delta = 10^{-6} &&\text{(a) no bigger than the nudge} \\
(1 - \lambda)^2 - 1000\delta &= 0 &&\text{(b) the determinant} \\
1 - \lambda &= \pm\sqrt{1000 \times 10^{-6}} = \pm\sqrt{10^{-3}} &&\text{rearrange} \\
\lambda &= 1 \pm 0.0316 &&\text{work it out} \\
\frac{\text{move}}{\delta} &= \frac{0.0316}{10^{-6}} = 31{,}623 &&\text{(b) how much it was magnified}
\end{aligned}$$

The symmetric eigenvalues move by exactly the nudge. The nonsymmetric eigenvalue $1$ splits into $0.968$ and $1.032$, a move $31{,}623$ times the nudge.

## Seeing why symmetric is safer
<!-- bite: 1d8fa9db-5f97-4034-ab0c-d6707b6b3ba8 -->

![Changing one entry by 10⁻⁶: symmetric [2 1; 1 2] eigenvalues 1 and 3 move by 10⁻⁶. Nonsymmetric [1 1000; 0 1] has eigenvalue 1 twice; 10⁻⁶ in the corner splits it into 0.968 and 1.032, a move of 0.0316, 31,623 times the change](../../images/sweep-eig-sensitivity.svg)

Top row: worked example 2(a), the dots sit on the grey rings because a move of $10^{-6}$ is too small to see. Bottom row, on a scale zoomed $15$ times: worked example 2(b), the double eigenvalue $1$ splits to $0.968$ and $1.032$. Rounding error in double precision is about $10^{-16}$ in each entry, so a matrix like $N$ loses about half its digits before any algorithm starts.

## Large sparse problems
<!-- bite: 3ed1de41-6088-4b0c-859b-ab2607a5e41a -->

When $n$ is in the millions and you want a handful of eigenvalues, QR is out of reach: it needs the full matrix and $O(n^3)$ work.

**Krylov methods** build the space spanned by $\mathbf v, A\mathbf v, A^2\mathbf v, \ldots, A^{m-1}\mathbf v$ for $m$ of perhaps $50$, and find the eigenvalues of a small $m \times m$ matrix that represents $A$ on that space. They only ever multiply $A$ by a vector, so $A$ never has to be stored as a full matrix.

1. **Lanczos** for symmetric $A$ (the small matrix is tridiagonal) and **Arnoldi** for general $A$ (the small matrix is Hessenberg).
2. **They find the extreme eigenvalues first**, the largest and smallest, which is usually what is wanted: the dominant mode, the lowest vibration frequency, the spectral gap of a graph.
3. **For eigenvalues in the middle, use shift-and-invert**: run the method on $(A - \sigma I)^{-1}$, as in worked example 1. That needs one sparse factorisation.
4. **Lanczos loses orthogonality in floating point** and produces false repeated eigenvalues. Practical codes reorthogonalise, which is most of what makes ARPACK hard to write.

In practice: `scipy.sparse.linalg.eigsh` (symmetric) and `eigs` (general), both ARPACK; SLEPc for large parallel problems.

## The SVD
<!-- bite: 66d93c2d-c32a-407b-b894-1a80b7075294 -->

Every matrix, square or rectangular, singular or not, has a singular value decomposition:

$$A = U\Sigma V^T$$

$U$ and $V$ are orthogonal, and $\Sigma$ is diagonal with the singular values $\sigma_1 \ge \sigma_2 \ge \cdots \ge 0$. On paper, the $\sigma_i$ are the square roots of the eigenvalues of $A^TA$ and $V$ holds its eigenvectors. Software never forms $A^TA$, because that squares the condition number, the same mistake as the normal equations in [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]]. It reduces $A$ to bidiagonal form (Golub–Kahan) and runs a QR-like iteration.

Use the SVD instead of an eigendecomposition when:

1. $A$ is not square, or not symmetric;
2. you need the **rank**: count the $\sigma_i$ above a tolerance;
3. you need the **condition number**: $\kappa_2 = \sigma_1/\sigma_n$;
4. you need a **pseudoinverse** or a least-squares answer for a rank-deficient $A$;
5. you need the **best rank-$k$ copy** of $A$: keep the top $k$ singular values (the Eckart–Young theorem). This is what PCA, latent semantic analysis and image compression use.

For a few singular values of a huge matrix, randomised SVD (Halko, Martinsson and Tropp) is far faster and comes with error bounds; `sklearn`'s `TruncatedSVD` and `randomized_svd` use it.

## Worked example 3: an SVD by hand
<!-- bite: 7c2a9e51-4d6b-4f38-8a1c-e5b3f0d9a246 -->

Find the SVD of $A = \begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix}$.

What we know: $\sigma_i = \sqrt{\text{eigenvalues of } A^TA}$, $\mathbf v_i$ are its eigenvectors, and $\mathbf u_i = A\mathbf v_i/\sigma_i$. What we want: $\sigma_1, \sigma_2 = ?$, $\mathbf u_1, \mathbf u_2 = ?$

$$\begin{aligned}
A^TA &= \begin{pmatrix} 3 & 4 \\ 0 & 5 \end{pmatrix}\begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix} = \begin{pmatrix} 25 & 20 \\ 20 & 25 \end{pmatrix} &&\text{multiply} \\
\lambda &= 25 \pm 20 = 45,\ 5 &&\text{equal diagonal: } a \pm b \\
\mathbf v_1 &= \tfrac{1}{\sqrt2}(1,\ 1), \quad \mathbf v_2 = \tfrac{1}{\sqrt2}(1,\ -1) &&\text{the eigenvectors} \\
\sigma_1 &= \sqrt{45} = 6.708, \quad \sigma_2 = \sqrt 5 = 2.236 &&\text{square roots} \\
\mathbf u_1 &= \frac{A\mathbf v_1}{\sigma_1} = \frac{(3,\ 9)}{\sqrt2\sqrt{45}} = \tfrac{1}{\sqrt{10}}(1,\ 3) &&\text{the formula, put in} \\
\mathbf u_2 &= \frac{A\mathbf v_2}{\sigma_2} = \frac{(3,\ -1)}{\sqrt2\sqrt5} = \tfrac{1}{\sqrt{10}}(3,\ -1) &&\text{same for } \mathbf v_2
\end{aligned}$$

Checks: $\mathbf u_1 \cdot \mathbf u_2 = \tfrac{1}{10}(3 - 3) = 0$; $\sigma_1\sigma_2 = \sqrt{225} = 15 = |\det A|$; $\kappa_2 = 6.708/2.236 = 3$.

## Seeing the SVD as three moves
<!-- bite: 9773442d-c33a-404b-bf58-710413d28238 -->

![Four panels for A = [3 0; 4 5]: the unit circle with v₁ = (1, 1)/√2 and v₂ = (1, −1)/√2; Vᵀ rotates them onto the axes; Σ stretches by σ₁ = 6.71 and σ₂ = 2.24; U rotates the ellipse into place, the same ellipse A makes. κ = 3](../../images/sweep-eig-svd-stages.svg)

Worked example 3's $\mathbf v_1$ and $\mathbf v_2$ start on the unit circle. $V^T$ turns them onto the axes, $\Sigma$ stretches by $6.71$ and $2.24$, and $U$ turns the ellipse into place: the last panel is what $A$ does to the circle. The ellipse is $3$ times longer than it is wide, which is $\kappa_2 = 3$.

## Worked example 4: the best rank-1 copy
<!-- bite: 2e6d0b84-9f1a-4c73-b5e8-a7c4d2f1e039 -->

Use worked example 3 to find the rank-1 matrix closest to $A = \begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix}$, and how far it is from $A$.

What we know: $A_1 = \sigma_1\mathbf u_1\mathbf v_1^T$ (Eckart–Young), and the error $\|A - A_1\|_2 = \sigma_2$. What we want: $A_1 = ?$, error $= ?$

$$\begin{aligned}
A_1 &= \sigma_1\mathbf u_1\mathbf v_1^T &&\text{the formula} \\
A_1 &= \sqrt{45} \cdot \tfrac{1}{\sqrt{10}}\begin{pmatrix} 1 \\ 3 \end{pmatrix} \cdot \tfrac{1}{\sqrt 2}\begin{pmatrix} 1 & 1 \end{pmatrix} &&\text{put in the values} \\
\frac{\sqrt{45}}{\sqrt{10}\sqrt2} &= \sqrt{\tfrac{45}{20}} = 1.5 &&\text{the number in front} \\
A_1 &= 1.5\begin{pmatrix} 1 & 1 \\ 3 & 3 \end{pmatrix} = \begin{pmatrix} 1.5 & 1.5 \\ 4.5 & 4.5 \end{pmatrix} &&\text{multiply out} \\
A - A_1 &= \begin{pmatrix} 1.5 & -1.5 \\ -0.5 & 0.5 \end{pmatrix} &&\text{what is left} \\
\|A - A_1\|_2 &= \sigma_2 = \sqrt 5 = 2.236 &&\text{the dropped singular value}
\end{aligned}$$

Check the last line directly: $A - A_1 = \begin{pmatrix} 1.5 \\ -0.5 \end{pmatrix}\begin{pmatrix} 1 & -1 \end{pmatrix}$, whose size is $\sqrt{2.5} \times \sqrt 2 = \sqrt 5$. No rank-1 matrix comes closer.

![A = [3 0; 4 5] ≈ A₁ = [1.5 1.5; 4.5 4.5] + A − A₁ = [1.5 −1.5; −0.5 0.5]; the leftover has size 2.236, exactly σ₂](../../images/sweep-eig-rank-one.svg)

## Common pitfalls in practice
<!-- bite: 5f8b2d47-0e9c-4a16-9d3b-c1e7a4f6b820 -->

1. **Calling `eig` on a symmetric matrix.** `eigh` is faster, more accurate and returns real values.
2. **Comparing eigenvectors from two libraries.** An eigenvector is fixed only up to sign (and, for a repeated eigenvalue, up to a rotation in its space). Test $A\mathbf v \approx \lambda\mathbf v$, and fix the sign yourself if you need the same output every run.
3. **Trusting the eigenvalues of a nearly defective matrix.** Nearly parallel eigenvectors mean the eigenvalues can be wrong in their leading digits (worked example 2). Balancing, which `dgeev` does by default, helps with badly scaled matrices.
4. **Computing eigenvalues only to test stability.** You need to know whether any lie in the right half plane; [[control-theory/23-stability-1|Routh–Hurwitz]] answers that without finding them.
5. **Computing $e^{At}$ from the eigendecomposition.** It fails for defective matrices. Use `scipy.linalg.expm` (scaling and squaring with Padé). The classic paper on it is called *Nineteen Dubious Ways to Compute the Exponential of a Matrix*. → [[control-theory/55-state-space-1|State Space]]
6. **Forming $A^TA$ to get singular values.** It squares the condition number; call `numpy.linalg.svd`.

## Check your understanding
<!-- bite: 0a4e7c19-6b2d-4f85-a8e3-d9c1b5f2a764 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7b3d1e60" -->
   You need the eigenvalues of a $3000 \times 3000$ covariance matrix. Which call should you use?

   - [ ] `numpy.linalg.eig`
   - [x] `numpy.linalg.eigh`
   - [ ] `numpy.roots` on the characteristic polynomial
   - [ ] `numpy.linalg.svd` on $A^TA$

   <details><summary>Answer</summary>

   `numpy.linalg.eigh`. A covariance matrix is symmetric, and `eigh` uses that: about half the work, eigenvalues that rounding barely moves, and real output.

   </details>

2. <!-- q: mcq id="d2a9f4c8" -->
   A sparse symmetric matrix has $10^6$ rows, and you need its 10 smallest eigenvalues. What is the usual tool?

   - [ ] The QR algorithm on the full matrix
   - [ ] The plain power method
   - [x] Lanczos (`eigsh`), which only needs matrix–vector products
   - [ ] The characteristic polynomial

   <details><summary>Answer</summary>

   Lanczos through `scipy.sparse.linalg.eigsh`. It only multiplies $A$ by vectors and finds extreme eigenvalues first; QR would need the full $10^6 \times 10^6$ matrix.

   </details>

3. <!-- q: mcq id="61c8e5b3" -->
   A $5 \times 5$ matrix has singular values $8, 3, 10^{-1}, 10^{-14}, 10^{-15}$. What is its numerical rank in double precision?

   - [ ] 5
   - [x] 3
   - [ ] 2
   - [ ] 1

   <details><summary>Answer</summary>

   3. The last two singular values are at rounding level compared with $\sigma_1 = 8$, so the matrix acts like a rank-3 matrix.

   </details>

4. <!-- q: mcq id="f0b4a7d2" -->
   Two libraries return eigenvectors $(0.6, 0.8)$ and $(-0.6, -0.8)$ for the same eigenvalue. What does that mean?

   - [ ] One library has a bug
   - [ ] The matrix is defective
   - [x] Both are correct: eigenvectors are fixed only up to sign
   - [ ] The eigenvalue is complex

   <details><summary>Answer</summary>

   Both are correct. If $A\mathbf v = \lambda\mathbf v$ then $A(-\mathbf v) = \lambda(-\mathbf v)$ too.

   </details>

## Check your understanding: worked problems
<!-- bite: 4d1f8a36-2c7e-4b95-b0a6-e3f9c5d2a817 -->

1. <!-- q: exact id="9e5c2b71" answer="0.2" tolerance="0.001" -->
   A matrix has eigenvalues $1$, $4$ and $10$. Inverse iteration uses shift $\sigma = 3.5$. What is the speed ratio $\dfrac{|\lambda_{\text{nearest}} - \sigma|}{|\lambda_{\text{next}} - \sigma|}$?

   <details><summary>Answer</summary>

   What we know: the distances from $\sigma = 3.5$. What we want: the ratio $= ?$

   $$\begin{aligned}
   |4 - 3.5| &= 0.5, \quad |1 - 3.5| = 2.5, \quad |10 - 3.5| = 6.5 &&\text{distances} \\
   \text{ratio} &= \frac{0.5}{2.5} = 0.2 &&\text{nearest over next nearest}
   \end{aligned}$$

   It finds $\lambda = 4$, gaining about $0.7$ of a digit per step.

   </details>

2. <!-- q: exact id="3a7f0d94" answer="0.1" tolerance="0.001" -->
   The matrix $\begin{pmatrix} 2 & 100 \\ 0 & 2 \end{pmatrix}$ has eigenvalue $2$ twice. Put $10^{-4}$ in the bottom-left corner. How far does each eigenvalue move?

   <details><summary>Answer</summary>

   What we know: $\det(M - \lambda I) = 0$. What we want: the move $= ?$

   $$\begin{aligned}
   (2 - \lambda)^2 - 100 \times 10^{-4} &= 0 &&\text{the determinant} \\
   2 - \lambda &= \pm\sqrt{0.01} = \pm 0.1 &&\text{rearrange} \\
   \lambda &= 1.9,\ 2.1 &&\text{work it out}
   \end{aligned}$$

   Each moves by $0.1$, a thousand times the $10^{-4}$ change.

   </details>

3. <!-- q: exact id="b6e1c8f3" answer="3" tolerance="0.001" -->
   Find the condition number $\kappa_2 = \sigma_1/\sigma_2$ of $A = \begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$ from the eigenvalues of $A^TA$.

   <details><summary>Answer</summary>

   What we know: $\sigma_i = \sqrt{\text{eigenvalues of } A^TA}$. What we want: $\kappa_2 = ?$

   $$\begin{aligned}
   A^TA &= \begin{pmatrix} 1 + 4 & 2 + 2 \\ 2 + 2 & 4 + 1 \end{pmatrix} = \begin{pmatrix} 5 & 4 \\ 4 & 5 \end{pmatrix} &&\text{multiply} \\
   \lambda &= 5 \pm 4 = 9,\ 1 &&\text{equal diagonal: } a \pm b \\
   \sigma_1 &= 3, \quad \sigma_2 = 1 &&\text{square roots} \\
   \kappa_2 &= \frac{3}{1} = 3 &&\text{divide}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="5c9a3e27" answer="4.123" tolerance="0.001" -->
   A matrix has singular values $9$, $4$ and $1$. Its best rank-1 copy keeps only $\sigma_1$. In the Frobenius norm the error is $\sqrt{\sigma_2^2 + \sigma_3^2}$. What is it?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{error} &= \sqrt{\sigma_2^2 + \sigma_3^2} &&\text{the formula} \\
   &= \sqrt{16 + 1} = \sqrt{17} = 4.123 &&\text{put in the values}
   \end{aligned}$$

   In the 2-norm the error would be $\sigma_2 = 4$.

   </details>

## Before moving on
<!-- bite: 8b0c6e52-3f4a-4d19-a7e5-f2d8b1c9e603 -->

You can aim the power method with a shift, tell when a computed eigenvalue can be trusted, choose Lanczos or Arnoldi for huge sparse matrices, and find and use an SVD by hand. Until now every method has worked on a matrix. The next lesson starts the calculus side of the subject: a table of values, and derivatives taken from differences between neighbouring entries.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators|07 — Finite Difference Operators]]: how derivatives turn into differences on a table of values.

---

## Related
<!-- bite: 93cd0b70-1611-4a53-a142-886b69912eb5 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]]: conditioning, and the normal-equations mistake the SVD avoids
- [[control-theory/55-state-space-1|State Space]]: where nonsymmetric eigenvalues are the poles
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]]: PCA from the SVD
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: eecb2181-a2ff-4aac-98b3-a0074f9f0214 -->

**Level:** Advanced. **Covers:** inverse iteration and Rayleigh quotient iteration, why symmetric eigenvalues are safe and nonsymmetric ones can be sensitive, Lanczos and Arnoldi for sparse problems, and the SVD with rank, condition number and low-rank copies. Part 2 of 2 on eigenvalues. **Sources:** Trefethen and Bau, *Numerical Linear Algebra*; Golub and Van Loan, *Matrix Computations*; Halko, Martinsson and Tropp (2011). Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
