---
id: 96b5802d-aa25-40f5-985a-718d308e715c
---

# Linear Systems 1: LU, Pivoting and Cholesky

**Solving a linear system means finding the unknowns $x$ that make many linear equations true at once, written $A\mathbf x = \mathbf b$, and a computer does it by factoring $A$ into simple triangular pieces instead of inverting it.**

## Before you start
<!-- bite: 8a8bd3a2-373a-477b-ba10-2438e08bb560 -->

You should be able to multiply matrices and solve a small system by elimination, as in [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]]. [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|Floating Point and Error 2]] explained rounding and backward stability; this part shows them inside elimination. A calculator, or a few lines of Python, will help you check the numbers.

After this part you will be able to:

1. say why a program should never invert $A$ to solve $A\mathbf x = \mathbf b$;
2. factor a matrix into $L$ and $U$ by hand and solve with two triangular solves;
3. count how much "factor once, solve many" saves;
4. show why elimination needs pivoting, and when Cholesky, QR or SVD is the better choice.

## What solving a linear system is
<!-- bite: 8cdeb630-183d-4c80-9f01-1acee05d43a2 -->

What do a weather forecast, a bridge design and a Newton step have in common?

Each one ends in the same job: find $\mathbf x$ so that

$$A\mathbf x = \mathbf b$$

where $A$ is a known square matrix, $\mathbf b$ a known vector, and $\mathbf x$ the unknowns. Almost every big numerical problem comes down to this:

| Problem | The linear system inside |
|---|---|
| [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-2\|Newton's method for systems]] | $J\Delta \mathbf x = -F$ every step |
| [[continuum-mechanics/13-computational-methods-and-fem\|FEM]] | $K\mathbf u = \mathbf f$, often millions of unknowns |
| [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1\|Implicit PDE solvers]] | one solve per time step |
| Least squares and regression | a solve for the best-fit coefficients |
| [[robotics/14-state-estimation-and-filtering\|Kalman filter]] | a solve in the gain |

So when a scientific program is slow, the linear solve is usually where the time goes.

## Think of it like this
<!-- bite: 9415bfb2-0e04-4368-9141-3edde3d90730 -->

A Mama Put has two receipts. Customer 1 paid ₦2,500 for 2 plates of rice and 1 piece of meat. Customer 2 paid ₦6,500 for 4 plates and 3 pieces. To find the prices, take customer 2's order and remove 2 copies of customer 1's: what is left is 1 piece of meat for ₦6,500 − ₦5,000 = ₦1,500. Then 2 plates cost ₦2,500 − ₦1,500 = ₦1,000, so a plate is ₦500.

The step "remove 2 copies of receipt 1" depends only on the quantities, 2, 1, 4 and 3, not on the naira totals. Tomorrow, with new prices and new totals, the same step works again. LU decomposition writes those steps down once so they can be reused for every new set of totals.

Where the picture stops working: real systems have millions of unknowns, and a computer rounds every number, so the order of the steps matters in a way it never does with two receipts.

## Terms used in this part
<!-- bite: 43ca9e2a-093b-4ab7-b2c3-7957471d8df1 -->

1. **Triangular matrix**: This is a matrix with only zeros above the diagonal (lower triangular, $L$) or only zeros below it (upper triangular, $U$).
2. **Forward substitution**: This is solving $L\mathbf y = \mathbf b$ from the top row down, one unknown per row.
3. **Back substitution**: This is solving $U\mathbf x = \mathbf y$ from the bottom row up.
4. **Multiplier**: This is the number you multiply a row by before subtracting it, to make an entry zero.
5. **Pivot**: This is the diagonal entry you divide by when you clear the entries below it.
6. **Partial pivoting**: This is swapping rows so the biggest entry (in size) in the column becomes the pivot.
7. **Symmetric positive definite (SPD)**: This is a symmetric matrix with $\mathbf x^T A\mathbf x > 0$ for every nonzero $\mathbf x$; covariance matrices and stiffness matrices are SPD.

## Never invert the matrix
<!-- bite: fcf8005a-11ee-432a-b70f-d1bf50c60a08 -->

On paper the answer is $\mathbf x = A^{-1}\mathbf b$. In a program you never compute $A^{-1}$; you call a solver.

$$\mathbf x = A^{-1}\mathbf b \quad\text{is how you write it;}\qquad \text{solve}(A, \mathbf b) \quad\text{is how you compute it.}$$

Inverting and multiplying is worse in three ways:

1. **It costs more.** About three times the work of factoring and solving.
2. **It is less accurate.** More operations mean more rounding, and for a badly conditioned $A$ the inverse can be very wrong.
3. **It fills in.** The inverse of a sparse matrix is usually full, as the next picture shows.

In NumPy write `numpy.linalg.solve(A, b)`, not `inv(A) @ b`; in MATLAB, `A\b`. Compute $A^{-1}$ only when you need its entries, such as the inverse of a covariance matrix in statistics.

## Seeing the inverse fill in
<!-- bite: 95b29f07-b432-4f3e-b909-53d20c8047c7 -->

![An 8 × 8 tridiagonal matrix with 2 on the diagonal and −1 beside it has 22 nonzero entries; its inverse has all 64 nonzero, first row 8/9, 7/9, 2/3, 5/9, 4/9, 1/3, 2/9, 1/9](../../images/sweep-ls-inverse-fill.svg)

An $8 \times 8$ tridiagonal matrix, $2$ on the diagonal and $-1$ beside it: $22$ nonzeros. Its exact inverse has all $64$ nonzero (darker is bigger; first row $\tfrac89, \tfrac79, \ldots, \tfrac19$). At $10^6$ unknowns that is $3 \times 10^6$ numbers against $10^{12}$.

## LU decomposition
<!-- bite: cc8dc3ad-fc6b-4626-a065-ceb8fcf6b3d4 -->

LU decomposition is Gaussian elimination with its steps written down. It splits $A$ into two triangular matrices:

$$A = LU$$

$U$ is what elimination leaves: upper triangular. $L$ is lower triangular with $1$s on its diagonal, and it stores each multiplier in the spot it cleared. With row swaps (next bites) it becomes $PA = LU$, where $P$ records the swaps.

Once you have $L$ and $U$, $A\mathbf x = \mathbf b$ is two easy solves:

```text
L y = b     forward substitution, top down
U x = y     back substitution, bottom up
```

**Cost:** factoring takes about $\tfrac23 n^3$ operations; the two solves take about $2n^2$ together. For large $n$ the factoring is nearly all of the work, and it depends only on $A$.

## Worked example 1: factoring a 3 × 3 matrix
<!-- bite: d335c2c4-082c-465d-877a-366ab5e053f1 -->

Find $L$ and $U$ for $A = \begin{pmatrix} 2 & 1 & 1 \\ 4 & 3 & 3 \\ 8 & 7 & 9 \end{pmatrix}$.

What we know: $A$, and the multiplier formula $l_{ij} = \dfrac{a_{ij}}{\text{pivot}}$. What we want: $L = ?$, $U = ?$

$$\begin{aligned}
l_{21} &= \frac{a_{21}}{a_{11}} &&\text{the formula, pivot } a_{11} \\
l_{21} &= \frac{4}{2} = 2 &&\text{put in the values} \\
\text{row 2} &- 2 \times \text{row 1} = (0,\ 1,\ 1) &&\text{clear the 4} \\
l_{31} &= \frac{8}{2} = 4 &&\text{same pivot} \\
\text{row 3} &- 4 \times \text{row 1} = (0,\ 3,\ 5) &&\text{clear the 8} \\
l_{32} &= \frac{3}{1} = 3 &&\text{new pivot is the 1 in row 2} \\
\text{row 3} &- 3 \times \text{row 2} = (0,\ 0,\ 2) &&\text{clear the 3}
\end{aligned}$$

So $U = \begin{pmatrix} 2 & 1 & 1 \\ 0 & 1 & 1 \\ 0 & 0 & 2 \end{pmatrix}$ and $L = \begin{pmatrix} 1 & 0 & 0 \\ 2 & 1 & 0 \\ 4 & 3 & 1 \end{pmatrix}$.

Check one entry: row 3 of $L$ times column 3 of $U$ is $4 \cdot 1 + 3 \cdot 1 + 1 \cdot 2 = 9$, which is $a_{33}$.

## Worked example 2: two triangular solves
<!-- bite: 3b2a81a5-3c77-492a-a8c9-dd2deb98adc5 -->

Use $L$ and $U$ from worked example 1 to solve $A\mathbf x = \mathbf b$ with $\mathbf b = (4, 10, 24)$.

What we know: $L$, $U$, $\mathbf b$. What we want: $\mathbf y = ?$, then $\mathbf x = ?$

$$\begin{aligned}
y_1 &= 4 &&\text{row 1 of } L\mathbf y = \mathbf b \\
y_2 &= 10 - 2y_1 &&\text{row 2, rearranged} \\
y_2 &= 10 - 8 = 2 &&\text{put in } y_1 \\
y_3 &= 24 - 4y_1 - 3y_2 &&\text{row 3, rearranged} \\
y_3 &= 24 - 16 - 6 = 2 &&\text{put in the values} \\
x_3 &= \frac{y_3}{2} = \frac{2}{2} = 1 &&\text{last row of } U\mathbf x = \mathbf y \\
x_2 &= y_2 - x_3 = 2 - 1 = 1 &&\text{row 2, rearranged} \\
x_1 &= \frac{y_1 - x_2 - x_3}{2} &&\text{row 1, rearranged} \\
x_1 &= \frac{4 - 1 - 1}{2} = 1 &&\text{put in the values}
\end{aligned}$$

So $\mathbf x = (1, 1, 1)$. Check: row 1 of $A$ gives $2 + 1 + 1 = 4$.

## Seeing worked examples 1 and 2
<!-- bite: d85f7b80-3437-4888-bd3c-2085ef495f95 -->

![A = [2 1 1; 4 3 3; 8 7 9] = L × U with L = [1 0 0; 2 1 0; 4 3 1] holding the multipliers and U = [2 1 1; 0 1 1; 0 0 2]. For b = (4, 10, 24), Ly = b gives y = (4, 2, 2) and Ux = y gives x = (1, 1, 1)](../../images/sweep-ls-lu.svg)

The multipliers $2, 4, 3$ from worked example 1 sit under $L$'s diagonal (orange); $U$ is what elimination leaves. Worked example 2's two solves run down $L$ to $\mathbf y = (4, 2, 2)$, then up $U$ to $\mathbf x = (1, 1, 1)$.

## Worked example 3: factor once, solve many
<!-- bite: b69557cc-aa44-456a-a35e-b3b6d389fe61 -->

A program solves $A\mathbf x = \mathbf b$ for $100$ different $\mathbf b$ with the same $1000 \times 1000$ matrix $A$. How many times fewer operations does factoring once take than solving each from scratch?

What we know: $n = 1000$, $k = 100$, factor $\approx \tfrac23 n^3$, two solves $\approx 2n^2$. What we want: ratio $= ?$

$$\begin{aligned}
\text{factor} &= \tfrac23 n^3 = \tfrac23 \times 10^9 &&\text{put in } n \\
\text{factor} &= 6.667 \times 10^8 &&\text{work it out} \\
\text{solves} &= 2n^2 = 2 \times 10^6 &&\text{put in } n \\
\text{once} &= \text{factor} + k \times \text{solves} &&\text{factor once} \\
\text{once} &= 6.667 \times 10^8 + 2 \times 10^8 = 8.667 \times 10^8 &&\text{put in the values} \\
\text{each} &= k\,(\text{factor} + \text{solves}) &&\text{from scratch} \\
\text{each} &= 100 \times 6.687 \times 10^8 = 6.687 \times 10^{10} &&\text{put in the values} \\
\text{ratio} &= \frac{6.687 \times 10^{10}}{8.667 \times 10^8} &&\text{divide} \\
\text{ratio} &= 77 &&\text{work it out}
\end{aligned}$$

Factoring once is about $77$ times cheaper. Implicit time-stepping uses the same $A$ every step, so factoring it again each step is a common, expensive mistake.

## Seeing worked example 3
<!-- bite: 8e9a9b61-9b79-486e-8657-13973d9fb847 -->

![Bars drawn to scale for n = 1000 and 100 right-hand sides: solving each from scratch costs 6.69 × 10¹⁰ operations; factoring once and doing two triangular solves per right-hand side costs 8.67 × 10⁸, about 77 times less](../../images/sweep-ls-factor-once.svg)

The long red bar pays for $100$ factorisations. The short green bar pays for one, plus $100$ pairs of triangular solves that together cost less than a third of that one factorisation.

## Pivoting
<!-- bite: 4274ae64-f800-4f96-a529-9a647783bada -->

Elimination divides by the pivot. If the pivot is tiny, the multiplier is huge, and a huge multiplier wipes out the other numbers in the row when the computer rounds.

**Partial pivoting** fixes this: before clearing a column, swap rows so the entry biggest in size becomes the pivot. Then every multiplier is at most $1$ in size.

It costs about $n^2$ comparisons against $\tfrac23 n^3$ arithmetic, so it is almost free, and library solvers such as LAPACK's `dgesv` always do it. It is the reason they are backward stable in practice ([[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|backward stability]]) while a textbook elimination without swaps is not.

**Complete pivoting** swaps columns too. It is a little more stable and rarely worth the extra searching.

## Worked example 4: a tiny pivot in double precision
<!-- bite: a6744a6d-0aaa-47c8-a2fb-ebaab419a415 -->

Solve $10^{-20}x_1 + x_2 = 1$ and $x_1 + x_2 = 2$ in double precision, first without pivoting, then with. The true answer is very close to $(1, 1)$.

What we know: a double keeps about $16$ significant digits. What we want: $\mathbf x = ?$ both ways.

**Without pivoting** (pivot $10^{-20}$):

$$\begin{aligned}
m &= \frac{a_{21}}{a_{11}} = \frac{1}{10^{-20}} = 10^{20} &&\text{the multiplier} \\
a_{22} &= 1 - 10^{20} \to -10^{20} &&\text{the 1 is the 21st digit: rounded away} \\
b_2 &= 2 - 10^{20} \to -10^{20} &&\text{the 2 is rounded away too} \\
x_2 &= \frac{-10^{20}}{-10^{20}} = 1 &&\text{divide} \\
x_1 &= \frac{1 - x_2}{10^{-20}} = \frac{0}{10^{-20}} = 0 &&\text{row 1, rearranged}
\end{aligned}$$

**With pivoting** (swap the rows, pivot $1$):

$$\begin{aligned}
m &= \frac{10^{-20}}{1} = 10^{-20} &&\text{the multiplier} \\
a_{22} &= 1 - 10^{-20} \to 1 &&\text{rounds harmlessly} \\
b_2 &= 1 - 2 \times 10^{-20} \to 1 &&\text{rounds harmlessly} \\
x_2 &= \frac{1}{1} = 1 &&\text{divide} \\
x_1 &= 2 - x_2 = 1 &&\text{the new row 1, rearranged}
\end{aligned}$$

Without pivoting $x_1 = 0$, **100% wrong**, on a system that is perfectly well behaved. With pivoting both answers are right.

## Seeing worked example 4
<!-- bite: ff0dd8a7-f228-41c1-af44-972feb223a4e -->

![For 10⁻²⁰x₁ + x₂ = 1 and x₁ + x₂ = 2: without pivoting the multiplier is 10²⁰, 1 − 10²⁰ and 2 − 10²⁰ both round to −10²⁰, and x = (0, 1), x₁ 100% wrong; with the rows swapped the multiplier is 10⁻²⁰ and x = (1, 1), correct](../../images/sweep-ls-pivot.svg)

Left, the tiny pivot: the multiplier $10^{20}$ swallows the $1$ and the $2$, and $x_1$ comes out $0$. Right, the rows swapped: the multiplier is $10^{-20}$, the rounding loses nothing that matters, and $\mathbf x = (1, 1)$.

## Cholesky: LU for symmetric positive definite matrices
<!-- bite: 97843e91-518d-4346-98ee-e3439fd6da03 -->

When $A$ is symmetric positive definite, $U$ is just $L^T$ scaled, and you can factor

$$A = LL^T$$

with $L$ lower triangular. This is **Cholesky**. It does half the work of LU ($\tfrac13 n^3$), stores half the numbers, needs no pivoting and is always stable. Covariance matrices, FEM stiffness matrices and the matrices of least squares are all SPD, so Cholesky is the usual choice for them.

The entries come one at a time, column by column:

$$l_{jj} = \sqrt{a_{jj} - \sum_{k<j} l_{jk}^2}, \qquad l_{ij} = \frac{a_{ij} - \sum_{k<j} l_{ik}\,l_{jk}}{l_{jj}} \quad (i > j)$$

**Failure is a test.** If a square root meets a negative number, $A$ is not positive definite. That is how programs check that a covariance matrix is valid, or that a Hessian has a minimum and not a saddle.

## Worked example 5: a Cholesky factor by hand
<!-- bite: 723f0306-5f0d-46d6-bd73-d3475bd6a375 -->

Find $L$ with $A = LL^T$ for $A = \begin{pmatrix} 4 & 2 & 2 \\ 2 & 5 & 3 \\ 2 & 3 & 6 \end{pmatrix}$.

What we know: $A$ and the two formulas above. What we want: $L = ?$

$$\begin{aligned}
l_{11} &= \sqrt{a_{11}} = \sqrt{4} = 2 &&\text{column 1, diagonal} \\
l_{21} &= \frac{a_{21}}{l_{11}} = \frac{2}{2} = 1 &&\text{column 1, below} \\
l_{31} &= \frac{a_{31}}{l_{11}} = \frac{2}{2} = 1 &&\text{column 1, below} \\
l_{22} &= \sqrt{a_{22} - l_{21}^2} = \sqrt{5 - 1} = 2 &&\text{column 2, diagonal} \\
l_{32} &= \frac{a_{32} - l_{31}l_{21}}{l_{22}} = \frac{3 - 1}{2} = 1 &&\text{column 2, below} \\
l_{33} &= \sqrt{a_{33} - l_{31}^2 - l_{32}^2} = \sqrt{6 - 1 - 1} = 2 &&\text{column 3, diagonal}
\end{aligned}$$

So $L = \begin{pmatrix} 2 & 0 & 0 \\ 1 & 2 & 0 \\ 1 & 1 & 2 \end{pmatrix}$. Check: row 2 of $L$ times column 2 of $L^T$ is $1 \cdot 1 + 2 \cdot 2 = 5 = a_{22}$.

## Seeing worked example 5
<!-- bite: 4e19c86b-a635-49ac-b05b-8e52639dc9c8 -->

![A = [4 2 2; 2 5 3; 2 3 6] = L Lᵀ with L = [2 0 0; 1 2 0; 1 1 2]. On [1 2; 2 1] the step l₂₂ = √(1 − 2²) = √(−3) fails. Bars for n = 1000: Cholesky 0.33 billion operations, LU 0.67, QR 1.33](../../images/sweep-ls-cholesky.svg)

Top: worked example 5's $L$. Middle: on $\begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$ (eigenvalues $3$ and $-1$, so not positive definite), $l_{22} = \sqrt{1 - 2^2} = \sqrt{-3}$ fails, and the failure is the test. Bars: $\tfrac13 n^3$, $\tfrac23 n^3$ and $\tfrac43 n^3$ for $n = 1000$.

## QR and SVD
<!-- bite: 58df1a68-9959-430e-9995-7fd03199bd79 -->

Two more factorisations cost more than LU and give more back.

1. **QR**: $A = QR$, with $Q$ orthogonal (its columns are perpendicular unit vectors) and $R$ upper triangular. It costs about $\tfrac43 n^3$, twice LU. Multiplying by an orthogonal matrix never magnifies errors, so QR is more stable, and it is the right tool for least squares (part 2 shows why).
2. **SVD**: $A = U\Sigma V^T$, the singular value decomposition. It is the most expensive and the most informative: it gives the rank, the condition number, the best low-rank approximation and the pseudoinverse. When a matrix is singular or nearly so, the SVD is what tells you and what still gives a sensible answer. → [[mathematics/04-linear-algebra/index|Linear Algebra]]

## Common pitfalls with direct solvers
<!-- bite: 580e1176-e6d5-4110-aeaa-9dbe52ff4683 -->

1. **Writing `inv(A) @ b`.** Call a solver; it is cheaper, more accurate and keeps sparse matrices sparse.
2. **Factoring again for every right-hand side.** If $A$ has not changed, reuse $L$ and $U$.
3. **Writing your own elimination without pivoting.** It fails on harmless systems (worked example 4). Use LAPACK, directly or through NumPy, SciPy or Eigen.
4. **Using LU on an SPD matrix.** Cholesky does half the work; tell the library the structure.
5. **Ignoring a Cholesky failure.** It means the matrix is not positive definite, which usually means a bug or bad data upstream.

## Check your understanding
<!-- bite: 72b1708c-4c92-4f1c-a84c-b46b669b4c7d -->

Try each one before you open the answer.

1. <!-- q: mcq id="689743f1" -->
   A program needs $\mathbf x$ with $A\mathbf x = \mathbf b$ for a $5000 \times 5000$ matrix $A$. Which line should it use?

   - [ ] `x = inv(A) @ b`
   - [x] `x = numpy.linalg.solve(A, b)`
   - [ ] `x = b @ inv(A)`
   - [ ] `x = inv(A.T @ A) @ (A.T @ b)`

   <details><summary>Answer</summary>

   `numpy.linalg.solve(A, b)`. It factors $A$ with pivoting and does two triangular solves, which is about three times cheaper and more accurate than forming the inverse.

   </details>

2. <!-- q: mcq id="27e0bb1d" -->
   Which factorisation should you use to solve a system whose matrix is a covariance matrix (symmetric positive definite)?

   - [ ] QR
   - [ ] SVD
   - [x] Cholesky
   - [ ] LU without pivoting

   <details><summary>Answer</summary>

   Cholesky. It needs the matrix to be SPD, which a covariance matrix is, and it does half the work of LU with no pivoting.

   </details>

3. <!-- q: mcq id="1c4a049f" -->
   A Cholesky factorisation stops because it must take the square root of $-0.4$. What does that tell you?

   - [ ] The matrix is too large for Cholesky
   - [ ] Pivoting was switched off
   - [x] The matrix is not positive definite
   - [ ] The right-hand side has an error

   <details><summary>Answer</summary>

   The matrix is not positive definite. A negative number under the square root can only happen when $A$ is not SPD, which is why Cholesky is used as a test.

   </details>

4. <!-- q: mcq id="ac283686" -->
   Elimination with partial pivoting is about to clear column 1, which holds $0.001$, $-7$ and $3$ in rows 1, 2 and 3. Which entry becomes the pivot?

   - [ ] $0.001$, because it is already on the diagonal
   - [ ] $3$, because it is the largest
   - [x] $-7$, because it is the largest in size
   - [ ] none: no swap is needed

   <details><summary>Answer</summary>

   $-7$. Partial pivoting picks the entry with the largest absolute value, so row 2 swaps to the top and every multiplier is at most $1$ in size.

   </details>

## Check your understanding: worked problems
<!-- bite: c3a7db5f-8624-4a1c-a548-4bbcd9a617de -->

1. <!-- q: exact id="19001ecf" answer="2" tolerance="0" -->
   Factor $A = \begin{pmatrix} 2 & 1 \\ 6 & 5 \end{pmatrix}$ into $LU$. What is $u_{22}$, the bottom-right entry of $U$?

   <details><summary>Answer</summary>

   What we know: $a_{11} = 2$, $a_{21} = 6$.

   $$\begin{aligned}
   l_{21} &= \frac{a_{21}}{a_{11}} = \frac{6}{2} = 3 &&\text{the multiplier} \\
   \text{row 2} &- 3 \times \text{row 1} = (6 - 6,\ 5 - 3) &&\text{clear the 6} \\
   \text{row 2} &= (0,\ 2) &&\text{work it out}
   \end{aligned}$$

   So $u_{22} = 2$.

   </details>

2. <!-- q: exact id="765051c2" answer="2" tolerance="0" -->
   A matrix has been factored as $L = \begin{pmatrix} 1 & 0 & 0 \\ 2 & 1 & 0 \\ 4 & 3 & 1 \end{pmatrix}$ and $U = \begin{pmatrix} 2 & 1 & 1 \\ 0 & 1 & 1 \\ 0 & 0 & 2 \end{pmatrix}$. Reuse them to solve $A\mathbf x = \mathbf b$ for $\mathbf b = (5, 13, 33)$. What is $x_3$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   y_1 &= 5 &&\text{row 1 of } L\mathbf y = \mathbf b \\
   y_2 &= 13 - 2 \times 5 = 3 &&\text{row 2} \\
   y_3 &= 33 - 4 \times 5 - 3 \times 3 = 4 &&\text{row 3} \\
   x_3 &= \frac{y_3}{2} = \frac{4}{2} = 2 &&\text{last row of } U\mathbf x = \mathbf y
   \end{aligned}$$

   So $x_3 = 2$ (and then $x_2 = 3 - 2 = 1$, $x_1 = \frac{5 - 1 - 2}{2} = 1$).

   </details>

3. <!-- q: exact id="36199bdb" answer="2" tolerance="0" -->
   Find the Cholesky factor of $A = \begin{pmatrix} 9 & 3 \\ 3 & 5 \end{pmatrix}$. What is $l_{22}$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   l_{11} &= \sqrt{9} = 3 &&\text{diagonal} \\
   l_{21} &= \frac{3}{3} = 1 &&\text{below} \\
   l_{22} &= \sqrt{a_{22} - l_{21}^2} &&\text{the formula} \\
   l_{22} &= \sqrt{5 - 1} = 2 &&\text{put in the values}
   \end{aligned}$$

   So $l_{22} = 2$.

   </details>

4. <!-- q: exact id="47de3f1e" answer="47" tolerance="1" -->
   A program solves $A\mathbf x = \mathbf b$ for $50$ right-hand sides with one $2000 \times 2000$ matrix. Taking factoring as $\tfrac23 n^3$ and the two solves as $2n^2$, about how many times cheaper is factoring once than solving each from scratch?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{factor} &= \tfrac23 \times 2000^3 = 5.333 \times 10^9 &&\text{put in } n \\
   \text{solves} &= 2 \times 2000^2 = 8 \times 10^6 &&\text{put in } n \\
   \text{once} &= 5.333 \times 10^9 + 50 \times 8 \times 10^6 = 5.733 \times 10^9 &&\text{factor once} \\
   \text{each} &= 50 \times (5.333 \times 10^9 + 8 \times 10^6) = 2.671 \times 10^{11} &&\text{from scratch} \\
   \text{ratio} &= \frac{2.671 \times 10^{11}}{5.733 \times 10^9} = 46.6 &&\text{divide}
   \end{aligned}$$

   About $47$ times cheaper.

   </details>

## Before moving on
<!-- bite: e1719442-c173-4bc9-aebe-e5a741e632d0 -->

You can factor a matrix into $L$ and $U$, solve with two triangular solves, reuse the factors, pivot to stay accurate, and use Cholesky on SPD matrices. Even a perfect solver gives a poor answer when the system itself is sensitive, and huge sparse systems are too big to factor. The next part measures that sensitivity and solves the huge systems.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|05 — Linear Systems 2: Conditioning, Sparse and Iterative Solvers]]: the condition number, why residuals mislead, and conjugate gradient with preconditioning.

---

## Related
<!-- bite: a98e87ed-7129-48c4-9d7e-07b0330d311d -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/05a-elimination-and-iterative-solvers|Elimination with Pivoting, Jacobi and Gauss–Seidel]]: the same ideas worked by hand on 3 × 3 systems
- [[mathematics/04-linear-algebra/03-systems-of-linear-equations/01-gaussian-elimination|Gaussian Elimination]]: the hand method LU records
- [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Eigenvalues 1]]: the other big linear-algebra computation
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: f854e51d-35ba-4686-8414-afc00847457f -->

**Level:** Intermediate. **Covers:** why not to invert, LU decomposition and triangular solves, factor once and solve many, partial pivoting, Cholesky, and where QR and SVD fit. Part 1 of 2 on linear systems. **Sources:** Trefethen and Bau, *Numerical Linear Algebra*; Golub and Van Loan, *Matrix Computations*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
